# Shorted-channel fault handling for the signal switches — design

Date: 2026-12-08. Implements spec §6.3 item 3 (`2026-10-17-emarked-module-redesign-design.md`).

## Why

Feed A's surge stopper U10 (LTC4380) has a 1.36 A minimum limit. With R62–R64 back at 43.2 k
(ILIM 0.5 A, PR #19), hazards on and every tolerance at its worst, one shorted indicator takes
feed A to about 1.39 A. That can trip U10 and reset the board. The TPS4HC120A latches a shorted
channel off by itself once it overheats, but its IN is toggled by the flasher twice a second, and
every toggle re-arms it into the short. Today the firmware holds DIAG_EN low and reads nothing.

**Goal:** a shorted signal output goes dark within tens of milliseconds and stays dark. Nothing
in the lighting logic can turn it back on. It retries on a backoff, gives up until the next power
cycle after 5 failed retries, and the web app shows it.

**Non-goals:** lamp-out (open-load) reporting (§6.3 item 4); the pods (U14, BTS7008, which has no
diagnostic line); measuring load current for display.

**Anti-goals:** a healthy lamp's turn-on surge mistaken for a short; any change to
`behavior_engine` (pod logic included).

## Hardware facts (from the schematic scripts and the datasheet)

- DIAG_EN = GPIO 2, DIAG_SEL0 = GPIO 5, DIAG_SEL1 = GPIO 15 (shared by U11–U13).
  SNS_A = GPIO 34 (U11), SNS_B = GPIO 36 (U12), SNS_C = GPIO 39 (U13), all ADC1.
- Channel map (`gen_outputs.py` CHIPS; SEL 00 = CH1 … 11 = CH4):

  | SEL | SNS_A (U11) | SNS_B (U12) | SNS_C (U13) |
  |-----|-------------|-------------|-------------|
  | 0   | FL_DRL      | FR_DRL      | RL_BRK      |
  | 1   | FL_IND      | FR_IND      | RR_BRK      |
  | 2   | RL_DRL      | RR_DRL      | spare       |
  | 3   | RL_IND      | RR_IND      | spare       |

  AUX_L / AUX_R are not on these chips and are never masked by this feature.
- Sense path: CS → 5.11 k → 4.7 k → SNS_x, with 10 nF and a BAT54 clamp to 3V3 at the ADC.
  Tau ≈ 98 µs, so a reading is valid ≥ 600 µs after any DIAG_SEL or DIAG_EN change.

### 2.8 V threshold, checked against TPS4HC120-Q1 (SLVSH18C, rev. Oct 2026)

- §6.5: VSNSFH (fault level) = 3.2 / 3.55 / 3.9 V min/typ/max at VDIAG_EN = 3.3 V.
- §7.3.5: with DIAG_EN between VIH and 3.3 V the SNS clamp is "approximately 3.3 V"; above
  3.3 V, VSNSFH tracks DIAG_EN. Our DIAG_EN pin sees 3.3 × (47 k ∥ 1 M) / (4.7 k + 44.9 k) ≈ 3.0 V,
  so expect the fault level at roughly 3.0–3.3 V. That is below the datasheet's tested minimum,
  so it is an estimate, not a guarantee.
- Table 7-3: SNS sits at VSNSFH both while the channel is in current limit and after its
  thermal shutdown (a Version A part stays latched until EN toggles). So a short reads as a
  fault before and after the chip protects itself.
- §7.3.5 / Fig. 7-7: in linear sensing, VSNS = I × 5.11 k / 1040. EL360 indicator 0.19 A → 0.93 V.
  2.8 V corresponds to about 0.57 A, above the 0.5 A limit, so no healthy load reaches it.
  tFAULT_SNS = 60 µs.
- **Verdict:** 2.8 V is correct, with about 0.2 V margin under the expected fault level. The
  bench test logs the real fault reading (see below). The threshold is one constant.

### Side effects of DIAG_EN high

- §7.3.7.2.2: the chip connects RPU (100–175 kΩ) from battery to the selected channel when that
  channel is OFF. §7.3.7.2 warns that this can make LED loads flicker. ~0.1 mA. The bench test
  checks for glow.
- §7.3.2: the chip no longer enters low-power mode. The upside is that the 0.5 A limit and
  thermal shutdown are always active (in LPM a short is only caught at 3.5 A).
- **DIAG_EN is driven high while CAN is live, or while any signal output is driven with CAN
  stale** (test mode lights outputs without a bus; review finding 2026-12-08). It goes low only
  when CAN is stale and every signal output is dark, so the chips idle in LPM with no pull-ups.

## Approaches considered

1. One select step per 10 ms lighting tick: simplest, 40 ms per sweep, ~100 ms to detect.
2. **Chosen:** step from `loop()` when ≥ 1 ms has passed since the last select change (or the
   DIAG_EN rising edge): ~4 ms per sweep, a short is confirmed ~30 ms after the channel turns on.
3. Use the FLT pin: not possible, as FLT is unconnected (no GPIO left).

The owner picked the red bar (below). The scan pacing was left to the builder.

## Behaviour

**Detection.** A reading counts only if its channel is *driven* on at the moment of sampling
and has been driven on continuously for ≥ 20 ms (turn-on grace period, covering a lamp's start-up
surge). Readings from channels that are off, masked, spare, or inside the grace period are ignored.
This is what makes flashing outputs sample only during their on-phase, with no knowledge of
which outputs flash. **Two consecutive fault readings (> 2800 mV)** confirm a fault. A clean
reading resets the count.

**States, per channel:**

- `Ok` — follows the lighting logic.
- `Masked` — forced off. Entered on a confirmed fault. Leaves at the retry time.
- `Retrying` — unmasked again, following the lighting logic, on probation. A confirmed fault
  goes back to `Masked` with the next backoff. Two clean counted readings → `Ok`. If the
  logic doesn't want the channel on, it simply waits; a retry is only judged while the channel
  is on.
- `Latched` — forced off until power cycle (no web or button reset).

**Backoff:** retry k (k = 1…N) waits min(2^(k−1), 60) s from the fault that preceded it:
1, 2, 4, 8, 16 s. **N = 5**: a fault confirmed during the 5th retry → `Latched` (~31 s after
the first fault, while the channel is wanted). The 60 s cap is in the code but unreachable at N = 5.
The failed-retry count resets to 0 after 60 s in `Ok` with no fault (an intermittent short
that keeps coming back still ends in `Latched`).

**Mask placement.** `serviceLighting()`: `resolveOutputs` → `withResetFeedback` →
`faults.apply(wanted, now)` → `applyIntent`. The behaviour engine, test mode and the reset
feedback stay unchanged and cannot override the mask (test mode included, on purpose).

**Web app (owner: "a, red bar across every tab").** New outbound message
`{"type":"faults","channels":[{"index":5,"state":"retrying","retryInS":8}, {"index":8,"state":"latched"}]}`,
listing only channels not in `Ok` (`masked` has `retryInS`; `retrying` shows as "retrying").
Sent on connect, on every state change, and once a second while any is listed (countdown).
The app shows a red bar above the tabs on every tab, one line per channel, with the name taken
from `OUTPUT_NAMES`, e.g. "RL_IND shorted — off, retrying in 8 s" / "RL_IND shorted — off until
power cycle". The bar is hidden when the list is empty. `kProtocolVersion` 8 → 9, with a history line;
`PROTOCOL_VERSION` in `app.js` likewise; `scripts/check_app_mirrors.py` stays green.
Serial logs every transition.

## Structure

- `src/domain/channel_faults.{h,cpp}` — pure state machine: `apply(wanted, nowMs) → driven`,
  `onReading(output, mV, nowMs)`, `state(output)`, `retryInS(output, nowMs)`, `changed()` flag.
  All times wrap-safe (`(int32_t)(now - at)`).
- `src/domain/diag_scan.{h,cpp}` — the select sequencer and channel map. `service(ISwitchDiag&,
  ChannelFaults&, nowUs, nowMs, enabled)` sets DIAG_EN/SEL, waits ≥ 1000 µs after a change,
  reads the three lines, feeds the readings, then advances SEL.
- `src/hal/iswitch_diag.h` — `setEnable(bool)`, `select(uint8_t)`, `readMv(uint8_t line)`;
  `src/hal/switch_diag_gpio.{h,cpp}` — GPIO + `analogReadMilliVolts` (11 dB).
- `web_protocol`: `faultsMessage(const ChannelFaults&, nowMs)`.
- Tests: `test/test_channel_faults` (detect, two-read confirm, grace period, mask, each backoff
  step, latch after 5, the flasher toggling a masked channel stays dark, recovery, count reset,
  rollover with the anchor chosen so asserted values differ under wrapped and unwrapped
  arithmetic), `test/test_diag_scan` (600 µs settle, SEL order, mapping, DIAG_EN low when
  disabled), `test/test_web_protocol` additions.

## Left to the builder

Exact names, serial wording, and the app bar's CSS.

## Bench test (for the Coordinator)

Current-limited bench supply on feed A (~14 V, limit set above normal load). Bike CAN simulated
or hazards forced via test mode, so both indicators flash. Short one indicator output (e.g.
RL_IND) to GND at the harness connector.

**Pass:** the board stays up (no reboot in serial, Wi-Fi stays connected); U10 does not trip
(feed A never drops); only that channel goes dark and the other indicator keeps flashing; the web
app's red bar reads "RL_IND shorted — off, retrying in N s" and counts down; serial shows the
fault reading in mV (record it: expect ≥ 3000 mV). Remove the short: the channel flashes again on
its next retry and the bar clears. Leave the short in for ~35 s: the bar shows "off until power
cycle", and it recovers only after a power cycle. Also look at the dark lamps with DIAG_EN active
(bike awake, lamps off) for any faint glow from the chip's open-load pull-up.
