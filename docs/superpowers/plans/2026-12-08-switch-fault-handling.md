# Switch Fault Handling Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A shorted TPS4HC120 signal output is detected from its SNS line, forced off, retried on a 1-2-4-8-16 s backoff, latched off after 5 failed retries until power cycle, and shown in a red bar in the web app.

**Architecture:** A pure `ChannelFaults` state machine (domain) masks the output word after `resolveOutputs`/`withResetFeedback`. A pure `DiagScan` sequencer (domain) drives the shared DIAG_EN/DIAG_SEL lines through an `ISwitchDiag` HAL interface and feeds SNS readings to `ChannelFaults`. `web_protocol` gains a `faults` message; the app shows it.

**Tech Stack:** C++17, Arduino-ESP32, PlatformIO, Unity (native tests), ArduinoJson 7, vanilla JS app in `data/`.

**Spec:** `docs/superpowers/specs/2026-12-08-switch-fault-handling-design.md`

## Global Constraints

- Fault threshold: reading **> 2800 mV** on a channel driven on.
- Turn-on grace: a reading counts only if the channel has been driven on continuously for **≥ 20 ms**.
- Confirm: **2 consecutive** counted fault readings. A counted clean reading resets the count.
- Retry k waits `min(2^(k-1) s, 60 s)` → 1, 2, 4, 8, 16 s. **N = 5**: a fault confirmed during retry 5 → `Latched` until power cycle.
- Failed-retry count resets after **60 s** continuously in `Ok`.
- Settle: sample **≥ 1000 µs** after any DIAG_SEL or DIAG_EN change (datasheet need ≥ 600 µs).
- DIAG_EN high only while CAN is not stale.
- Pins: DIAG_EN 2, DIAG_SEL0 5, DIAG_SEL1 15, SNS_A 34, SNS_B 36, SNS_C 39 (ADC1, 11 dB).
- All time comparisons wrap-safe: `(int32_t)(now - at) >= 0` or unsigned `now - since >= span`.
- Do not modify `behavior_engine.*`. AUX_L / AUX_R are never masked.
- `kProtocolVersion` 8 → 9 with a history line; `PROTOCOL_VERSION` in `data/app.js` → 9.
- Owner rule: tests first. **No commits, pushes or PRs unless the owner asks** — the "commit" step at the end of each task is replaced by "leave the change staged-free in the worktree".
- Native tests: `python -m platformio test -e native`. ESP32 build: `py -3.13 -m platformio run -e esp32`.

## Review Focus

1. **Flash off-edge between select and sample** — the channel turns off after SEL changed but before the read; the reading must be ignored (driven state checked at sample time). Test in Task 1: `test_reading_while_driven_off_is_ignored`.
2. **Retry while the logic doesn't want the channel** (indicator not active when the retry comes due) — it stays `Retrying`, no fault counted, never latches from time alone. Task 1: `test_retry_waits_for_channel_to_be_wanted`.
3. **Spare U13 CH3/CH4 read at fault level** (unloaded, open-load pull-up) — must never fault anything. Task 2: `test_spare_slots_feed_nothing`.
4. **CAN goes stale mid-fault** — DIAG_EN low, no readings, but the mask and backoff keep running. Task 2: `test_disabled_drops_diag_en_and_reads_nothing`; Task 1 backoff tests run with no readings.
5. **Two channels shorted at once** (hazards with both indicators shorted) — independent state per channel. Task 1: `test_two_channels_fault_independently`.

---

### Task 1: `ChannelFaults` state machine

**Files:**
- Create: `src/domain/channel_faults.h`, `src/domain/channel_faults.cpp`
- Test: `test/test_channel_faults/test_channel_faults.cpp`

**Interfaces:**
- Produces:
```cpp
enum class FaultState : uint8_t { Ok, Masked, Retrying, Latched };
constexpr uint16_t kFaultThresholdMv   = 2800;
constexpr uint32_t kFaultGraceMs       = 20;
constexpr uint8_t  kFaultConfirmReads  = 2;
constexpr uint8_t  kFaultMaxRetries    = 5;
constexpr uint32_t kFaultBackoffCapMs  = 60000;
constexpr uint32_t kFaultCleanResetMs  = 60000;
uint32_t faultBackoffMs(uint8_t retry);   // retry >= 1: min(1000 << (retry-1), 60000)

class ChannelFaults {
public:
  // Moves due Masked channels to Retrying, resets failed-retry counts after
  // 60 s in Ok, records the driven word and each output's on-since time,
  // and returns `wanted` with Masked/Latched bits cleared.
  uint16_t apply(uint16_t wanted, uint32_t nowMs);
  // One SNS reading for `out`. Ignored unless `out` is in the last driven
  // word and has been driven on for >= kFaultGraceMs.
  void onReading(OutputIndex out, uint16_t mV, uint32_t nowMs);
  FaultState state(OutputIndex out) const;
  uint32_t   retryInMs(OutputIndex out, uint32_t nowMs) const; // 0 unless Masked
  uint8_t    failedRetries(OutputIndex out) const;
  uint16_t   lastFaultMv(OutputIndex out) const;   // reading that confirmed the last fault
  bool       anyFault() const;                       // any output not Ok
  bool       takeChanged();                          // true once after any state change
};
```

Transitions: `Ok` + confirmed fault → `Masked`, retryAt = now + `faultBackoffMs(failed+1)`. `Masked` at retryAt → `Retrying` (in `apply`, before computing the mask). `Retrying` + 2 consecutive counted clean reads → `Ok` (record okSince). `Retrying` + confirmed fault → `failed++`; if `failed >= 5` → `Latched`, else `Masked` with `faultBackoffMs(failed+1)`. In `Ok` with `failed > 0` and `now - okSince >= 60000` → `failed = 0`. A newly driven-on edge resets that output's consecutive-read counters.

Test helper (in the test file): `driveOn(f, out, t)` = `f.apply(outMask(out), t)`; `confirm(f, out, t)` = drive on at t, two readings of 3300 mV at t+20 and t+21.

- [ ] **Step 1: Write the failing tests**

```cpp
test_backoff_sequence_and_cap:   faultBackoffMs(1..7) == 1000,2000,4000,8000,16000,32000,60000
test_single_fault_reading_does_not_mask: drive RL_IND on at 0, reading 3300 @20 → state Ok, apply(mask,21) keeps bit
test_two_fault_readings_mask:     confirm RL_IND @0 → state Masked, apply(outMask(RL_IND),22) == 0, lastFaultMv == 3300
test_clean_reading_resets_confirm_count: 3300 @20, 900 @21, 3300 @22 → Ok
test_threshold_is_exclusive:      two readings of 2800 → Ok; two of 2801 → Masked
test_reading_inside_grace_ignored: on @0, readings 3300 @10, @19 → Ok; @20, @21 → Masked
test_reading_while_driven_off_is_ignored: on @0, apply(0,30), readings 3300 @40,41 → Ok
test_masked_channel_stays_dark_under_flasher: confirm @0; then apply(outMask(RL_IND), t) and apply(0,t) alternating every 250 ms until t=900 → every return == 0, state Masked
test_other_bits_pass_through_mask: confirm RL_IND; apply(outMask(RL_IND, RR_IND, AUX_L), 100) == outMask(RR_IND, AUX_L)
test_retry_after_one_second:      confirm @0 (fault at 21) → retryInMs(…,521)==500; apply @1020 still masks; apply @1021 returns the bit, state Retrying
test_retry_waits_for_channel_to_be_wanted: confirm; apply(0, 1021..100000 step 1000) → state Retrying, failedRetries 0, never Latched
test_retry_recovers_after_two_clean_reads: retry due; apply(on, 1021); readings 900 @1041, @1042 → Ok, failedRetries 0... (stays 0 because fault was from Ok)
test_backoff_doubles_on_failed_retries: confirm; at each retry drive on and confirm again → retryInMs right after each = 2000, 4000, 8000, 16000; failedRetries 1..4
test_latches_after_five_failed_retries: as above, fifth retry fault → Latched; apply(on, +10 min) == 0; retryInMs == 0
test_failed_count_resets_after_60s_ok: fail retry 1 (failed=1), recover; apply(on, okSince+59999) → failedRetries 1; +60000 → 0
test_two_channels_fault_independently: confirm RL_IND and RR_IND at different times → each own retryAt; recover one, other still Masked
test_take_changed_reports_once:   confirm → takeChanged true then false; retry due → true once
test_retry_due_across_millis_rollover: fault confirmed at t0 = 0xFFFFFF00 (drive on 0xFFFFFEEC, reads at +20,+21 → confirm at 0xFFFFFF01)
    → apply(on, 0xFFFFFFF0) returns 0 and state Masked   // naive `now >= retryAt` (retryAt = 0x2E9) would say Retrying
    → apply(on, 0x000002E9) returns the bit, state Retrying  // both arithmetics agree here; the first assert is the discriminating one
```

- [ ] **Step 2: Run to verify they fail**
Run: `python -m platformio test -e native -f test_channel_faults` — Expected: compile failure (`channel_faults.h` not found).

- [ ] **Step 3: Implement `ChannelFaults` in `src/domain/channel_faults.{h,cpp}`** per the interface and transitions above. Per-output arrays sized `OUT_COUNT`; `onSince` updated only on a 0→1 edge of the *driven* (post-mask) bit.

- [ ] **Step 4: Run to verify they pass**
Run: `python -m platformio test -e native -f test_channel_faults` — Expected: all PASS.

---

### Task 2: `ISwitchDiag` interface and `DiagScan` sequencer

**Files:**
- Create: `src/hal/iswitch_diag.h`, `src/domain/diag_scan.h`, `src/domain/diag_scan.cpp`
- Test: `test/test_diag_scan/test_diag_scan.cpp`

**Interfaces:**
- Consumes: `ChannelFaults::onReading` (Task 1).
- Produces:
```cpp
// src/hal/iswitch_diag.h
class ISwitchDiag {
public:
  virtual ~ISwitchDiag() = default;
  virtual void setEnable(bool on) = 0;        // DIAG_EN
  virtual void select(uint8_t sel) = 0;       // 0..3 -> SEL1:SEL0
  virtual uint16_t readMv(uint8_t line) = 0;  // 0 = SNS_A, 1 = SNS_B, 2 = SNS_C
};
// src/domain/diag_scan.h
constexpr uint32_t kDiagSettleUs = 1000;
constexpr uint8_t  kSenseLines = 3, kSenseSels = 4;
extern const OutputIndex kSenseMap[kSenseSels][kSenseLines]; // OUT_COUNT = spare
class DiagScan {
public:
  void service(ISwitchDiag& hw, ChannelFaults& faults, bool enabled,
               uint32_t nowUs, uint32_t nowMs);
};
```
`kSenseMap` = `{{FL_DRL, FR_DRL, RL_BRK}, {FL_IND, FR_IND, RR_BRK}, {RL_DRL, RR_DRL, spare}, {RL_IND, RR_IND, spare}}` (spec table).

`service`: first call always writes the enable state. Disabled → `setEnable(false)` on the transition only, no reads. Enabled edge → `setEnable(true)`, `select(0)`, stamp the time. Enabled and `nowUs - stamp >= 1000` → read lines 0..2, pass each mapped non-spare output's mV to `faults.onReading(out, mV, nowMs)`, then `select((sel+1) & 3)` and re-stamp. Wrap-safe unsigned µs arithmetic.

- [ ] **Step 1: Write the failing tests** (a `FakeDiag` recording calls into a log string and returning per-line mV; a real `ChannelFaults` with all channels driven on since t=0 so readings count at nowMs ≥ 20)

```cpp
test_sense_map_matches_schematic: kSenseMap entries == the table above
test_enable_selects_zero_and_waits: service(enabled) @us 0 → log "E1 S0", no reads; @999 → no reads; @1000 → reads 3 lines, then "S1"
test_steps_through_all_four_sels: services at 0,1000,2000,3000,4000 → selects 0,1,2,3,0
test_reading_goes_to_mapped_output: line 1 returns 3300 at sel 1 → two sweeps → FR_IND Masked, nothing else
test_spare_slots_feed_nothing:   line 2 returns 3300 always; full sweeps → RL_BRK and RR_BRK Masked only (sel 0,1), no other output changes, and no reading from sel 2/3 reaches anything
test_disabled_drops_diag_en_and_reads_nothing: enabled then disabled → "E0" once; further services → no reads, no selects
test_reenable_resettles: disabled then enabled @t → "E1 S0", no read before t+1000
test_settle_across_micros_rollover: enable at nowUs 0xFFFFFE00 → no read at 0x000001E7 (999 µs later); read at 0x000001E8 (1000 µs later)
```

- [ ] **Step 2: Run to verify they fail**
Run: `python -m platformio test -e native -f test_diag_scan` — Expected: compile failure.

- [ ] **Step 3: Implement `iswitch_diag.h`, `diag_scan.{h,cpp}`** per the interface.

- [ ] **Step 4: Run to verify they pass**
Run: `python -m platformio test -e native -f test_diag_scan` — Expected: all PASS.

---

### Task 3: `faults` protocol message (v9)

**Files:**
- Modify: `src/domain/web_protocol.h` (history line + `kProtocolVersion = 9`, declaration), `src/domain/web_protocol.cpp`
- Test: `test/test_web_protocol/test_web_protocol.cpp` (add tests + register in `main`)

**Interfaces:**
- Consumes: `ChannelFaults::state`, `retryInMs` (Task 1).
- Produces: `std::string faultsMessage(const ChannelFaults& f, uint32_t nowMs);`
  Shape: `{"type":"faults","channels":[{"index":5,"state":"masked","retryInS":8},{"index":8,"state":"latched"},{"index":1,"state":"retrying"}]}`. Only non-Ok outputs, in index order. `retryInS` only for `masked`, = `ceil(retryInMs / 1000)`. `channels` is `[]` when none.

History line to add: `// Version 9 added the outbound faults message (shorted signal channels).`

- [ ] **Step 1: Write the failing tests**
```cpp
test_faults_message_empty:   parse faultsMessage(fresh, 0) → type "faults", channels is array of size 0
test_faults_message_masked_has_countdown: confirm RL_IND (index 5) → entry {index 5, state "masked", retryInS 1}; at 500 ms before due → retryInS 1; at 1500 ms before due (after 2nd fault) → 2
test_faults_message_latched_and_retrying: one latched, one retrying → states "latched"/"retrying", neither has retryInS
test_protocol_version_is_9:  kProtocolVersion == 9
```
- [ ] **Step 2: Run to verify they fail** — `python -m platformio test -e native -f test_web_protocol`: compile failure.
- [ ] **Step 3: Implement `faultsMessage`** with ArduinoJson like `testStateMessage`.
- [ ] **Step 4: Run to verify they pass** — same command, all PASS.

---

### Task 4: Web app red bar

**Files:**
- Modify: `data/index.html` (header), `data/app.js`

- [ ] **Step 1:** Add `<div id="faultBanner" class="banner danger" hidden></div>` in `<header>` after `testBanner`.
- [ ] **Step 2:** In `app.js`: `PROTOCOL_VERSION = 9`; handle `msg.type === "faults"` → `renderFaultBanner(msg.channels)`. One line per channel using `OUTPUT_NAMES[c.index]`: masked → `"<name> shorted — off, retrying in <retryInS> s"`; retrying → `"<name> shorted — retrying"`; latched → `"<name> shorted — off until power cycle"`. Hidden when empty, and hidden on `ws.onclose` (stale data must not stay on screen).
- [ ] **Step 3:** Run `python scripts/check_app_mirrors.py` — Expected: `app.js mirrors OK: PROTOCOL_VERSION=9, 12 outputs`.

---

### Task 5: GPIO HAL and `main.cpp` wiring

**Files:**
- Create: `src/hal/switch_diag_gpio.h`, `src/hal/switch_diag_gpio.cpp`
- Modify: `src/main.cpp`

**Interfaces:**
- Consumes: Tasks 1–3.
- Produces: `class SwitchDiagGpio : public ISwitchDiag { SwitchDiagGpio(int en, int sel0, int sel1, int snsA, int snsB, int snsC); void begin(); ... }`. `begin()` drives DIAG_EN low and both SEL pins low as outputs and sets the three SNS pins to `ADC_11db` (`analogSetPinAttenuation`). `readMv` = `analogReadMilliVolts(pin)`.

- [ ] **Step 1:** Implement `SwitchDiagGpio`.
- [ ] **Step 2:** In `main.cpp`: pin constants `kDiagSel0Pin = 5`, `kDiagSel1Pin = 15`, `kSnsAPin = 34`, `kSnsBPin = 36`, `kSnsCPin = 39`; globals `g_diag`, `g_faults`, `g_scan`. Replace the `pinMode/digitalWrite(kDiagEnPin…)` lines in `setup()` with `g_diag.begin()`, keeping its position (before CAN starts). Update the `kDiagEnPin` comment.
- [ ] **Step 3:** In `serviceLighting()`: inside the 10 ms block, `o.on = g_faults.apply(o.on, now)` on the intent returned by `withResetFeedback` before `applyIntent`. Outside the 10 ms gate (so it also runs during uploads): `g_scan.service(g_diag, g_faults, !g_can.stale(now), micros(), now)`.
- [ ] **Step 4:** In `loop()`: if `g_faults.takeChanged()` → serial line per non-Ok output (name, state, `lastFaultMv`, `failedRetries`, retry seconds) and `g_web.broadcast(faultsMessage(g_faults, now))`; additionally broadcast once per second while `g_faults.anyFault()`. In the `act.sendConfig` handler also `sendTo(client, faultsMessage(g_faults, millis()))`.
- [ ] **Step 5:** Run `py -3.13 -m platformio run -e esp32` — Expected: `SUCCESS`.

---

### Task 6: Full verification and hand-over

- [ ] **Step 1:** `python -m platformio test -e native` — Expected: all suites PASS, including the existing ones.
- [ ] **Step 2:** `py -3.13 -m platformio run -e esp32` — Expected: SUCCESS.
- [ ] **Step 3:** `python scripts/check_app_mirrors.py` — Expected: OK, version 9.
- [ ] **Step 4:** Owner review of the diff. The bench-test wording (spec, last section) goes to the Coordinator session. No commit unless the owner asks.
