# Staged Pod Start-up Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Start every pod with its DRL only, then ramp the main beam to its target, and never cold-start both pods at once.

**Architecture:** Staging lives in `computeOutputs` (`src/domain/behavior_engine.cpp`).
- Per-pod state goes in `EngineState`.
- A stagger gate decides whether each pod may be powered this tick.
- A ramp fraction scales the target duty until the start-up is done.
- After that, the existing glide (slew) runs unchanged.
- There are no HAL, protocol or web changes.

**Tech Stack:** C++17, PlatformIO, Unity native tests.

**Spec:** `docs/superpowers/specs/2026-12-08-pod-staged-start-design.md`

## Global Constraints

- Constants in `behavior_engine.h`:
  - `kPodDrlHoldMs = 200`
  - `kPodRampMs = 300`
  - `kPodStaggerMs = 150`
- No protocol bump, no new Config fields.
- All elapsed times use unsigned subtraction, so they stay correct across a `millis()` wrap.
- A pod that is already powered changes level instantly (Low and Full). Off is immediate.
- Native tests: `python -m platformio test -e native`. ESP32 build: `py -3.13 -m platformio run -e esp32`.
- Commit only on the owner's word.

## Review Focus

1. **Indicator rejoin at night.** A pod coming back after an indicator is a cold start: DRL for 200 ms, then a ramp to Low. The other pod, which stayed lit, must not be disturbed.
2. **Stagger with one pod already lit.** A pod may start as soon as the other has been powered for 150 ms or more. A lit pod never blocks the other forever.
3. **Ramp across a `millis()` wrap.** A start-up that straddles the wrap ramps correctly. Anchor the test so that naive (signed) arithmetic would give a different duty.
4. **Low to Full during the ramp.** The ramp continues from the same start time toward the new target. It does not restart.
5. **Test-mode scenarios.** Scenarios run through the engine, so they are staged too. A scenario test reads the settled duties.

---

### Task 1: Staging, stagger and test migration

**Files:**
- Modify: `src/domain/behavior_engine.h` (constants; `EngineState` gains `bool podOnL=false, podOnR=false; uint32_t podStartL=0, podStartR=0; bool rampDoneL=false, rampDoneR=false;`)
- Modify: `src/domain/behavior_engine.cpp`
- Test: `test/test_behavior_engine/test_behavior_engine.cpp`, `test/test_test_mode/test_test_mode.cpp`, and any other suite that reads first-tick duties or pod outputs

**Interfaces:**
- Produces: `constexpr uint32_t kPodDrlHoldMs, kPodRampMs, kPodStaggerMs`.
- The `computeOutputs` signature is unchanged.

- [ ] **Step 1: Migrate existing tests.** Add the helper `static OutputIntent settled(const LogicalState&, const Config&, EngineState&)`. It ticks at 0, then returns the tick at 1000 ms. Switch every existing duty or pod-output assertion that reads a first tick to `settled`. Each test keeps what it asserts. Slew tests start their timing after settling.
- [ ] **Step 2: Write the new failing tests.**
  - `test_cold_start_drl_only`: night, both pods, t=0. Left: `OUT_AUX_L` on, duty 0. Right: held, with `OUT_AUX_R` off and duty 0.
  - `test_cold_start_holds_then_ramps`: left at t=199 has duty 0. At t=350 the duty is 50 % of 15, so 8 (7.5 rounds up). At t=500 it is 15.
  - `test_stagger_right_waits`: right powers on at t=150, and not at t=149. Its ramp counts from t=150, so at t=500 its duty is 7.5, which rounds to 8.
  - `test_stagger_lit_pod_does_not_block`: left lit and settled. Right rejoins after an indicator at t=T and powers on at T straight away. Left's duty is unchanged throughout.
  - `test_high_beam_from_cold_is_staged`: day, high beam at t=0. Left duty is 0 at t=0 and 100 at t=500.
  - `test_low_to_full_when_lit_is_instant`: night, settled, then high beam. Duty is 100 on the same tick.
  - `test_level_change_mid_ramp_keeps_ramp`: night, start at t=0, high beam at t=350. Duty is 50 at t=350 and 100 at t=500.
  - `test_off_mid_ramp_restarts`: start at t=0, off at t=300, on again at t=400. Duty is 0 at t=550 and ramps from t=600.
  - `test_ramp_across_millis_wrap`: start at `0xFFFFFF00` (256 ms before the wrap). At `0xFFFFFF00 + 350`, past the wrap, the duty is 8.
  - `test_ramp_follows_live_target`: high beam with the speed curve, starting at 15 km/h (target 50). At t=350 the speed jumps to 90 km/h (target 100). The duty is 50 at t=350.
- [ ] **Step 3: Run the tests and watch them fail.** Expected: the new tests FAIL. The migrated tests pass, because settling does not change their values.
- [ ] **Step 4: Implement it in `computeOutputs`.** After `o.auxL` and `o.auxR` are decided:
  1. Apply the stagger gate, left first. A pod that wants power and is not yet on may start only if the other pod is not on, or has been on for at least `kPodStaggerMs`. A pod that has just started this tick counts as on.
  2. A pod that is held gets `auxX = Off` and its output off.
  3. Ramp fraction: 0 before the hold ends; `(elapsed − hold)/ramp` during the ramp; 1 after it.
  4. While the ramp is not done, `cur = target × fraction` and `prev = lvl`. When the fraction reaches 1, set `rampDone`. After that, use the existing glide.
- [ ] **Step 5: Run the tests and see them pass.** Expected: the full native suite PASSES.
- [ ] **Step 6: ESP32 build.** Expected: SUCCESS.
