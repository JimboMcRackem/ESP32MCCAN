#include <unity.h>
#include "domain/behavior_engine.h"

void setUp(void) {}
void tearDown(void) {}

// nowMs = 0 is inside the first ON half of the blink cycle, so a requested
// indicator reads as lit. PHASE_OFF lands in the dark half.
static const uint32_t PHASE_ON  = 0;
static const uint32_t PHASE_OFF = 400;   // > 340 ms, < 680 ms

static uint16_t run(LogicalState s, uint32_t nowMs) {
  Config cfg = defaultConfig();
  EngineState est;
  return computeOutputs(s, cfg, nowMs, est).on;
}

void test_default_lights_four_drl() {
  LogicalState s; s.run = true;
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FL_DRL, OUT_FR_DRL, OUT_RL_DRL, OUT_RR_DRL),
    run(s, PHASE_ON));
}

void test_left_indicator_drops_left_drl_and_flashes_both_left_corners() {
  LogicalState s; s.run = true; s.leftInd = true;
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FR_DRL, OUT_RR_DRL, OUT_FL_IND, OUT_RL_IND),
    run(s, PHASE_ON));
}

void test_left_indicator_dark_phase_leaves_left_corners_fully_dark() {
  // The generated phase starts at the request, so request at 0 first.
  Config cfg = defaultConfig();
  cfg.flashSource = FlashSource::Generate;
  EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  computeOutputs(s, cfg, 0, est);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_FR_DRL, OUT_RR_DRL),
                            computeOutputs(s, cfg, PHASE_OFF, est).on);
}

void test_right_indicator_mirrors_left() {
  LogicalState s; s.run = true; s.rightInd = true;
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FL_DRL, OUT_RL_DRL, OUT_FR_IND, OUT_RR_IND),
    run(s, PHASE_ON));
}

void test_hazards_flash_all_four_and_kill_every_drl() {
  LogicalState s; s.run = true; s.leftInd = true; s.rightInd = true;
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FL_IND, OUT_FR_IND, OUT_RL_IND, OUT_RR_IND),
    run(s, PHASE_ON));
}

void test_brake_adds_both_rear_brakes_to_the_drls() {
  LogicalState s; s.run = true; s.frontBrake = true;
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FL_DRL, OUT_FR_DRL, OUT_RL_DRL, OUT_RR_DRL,
            OUT_RL_BRK, OUT_RR_BRK),
    run(s, PHASE_ON));
}

void test_rear_brake_also_counts_as_brake() {
  LogicalState s; s.run = true; s.rearBrake = true;
  TEST_ASSERT_TRUE((run(s, PHASE_ON) & outMask(OUT_RL_BRK, OUT_RR_BRK)) != 0);
}

void test_brake_plus_left_indicator_kills_the_indicating_corners_brake() {
  LogicalState s; s.run = true; s.frontBrake = true; s.leftInd = true;
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FR_DRL, OUT_RR_DRL, OUT_RR_BRK, OUT_FL_IND, OUT_RL_IND),
    run(s, PHASE_ON));
}

void test_brake_plus_left_indicator_dark_phase_keeps_the_rear_brake_dropped() {
  // An indicating corner shows amber only (user's choice, spec 5.3), so the
  // brake must stay off through the dark half too, not blink back on. The
  // generated phase starts at the request, so request at 0 and sample the
  // dark half at PHASE_OFF.
  Config cfg = defaultConfig();
  cfg.flashSource = FlashSource::Generate;
  EngineState est;
  LogicalState s; s.run = true; s.frontBrake = true; s.leftInd = true;
  computeOutputs(s, cfg, 0, est);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_FR_DRL, OUT_RR_DRL, OUT_RR_BRK),
                            computeOutputs(s, cfg, PHASE_OFF, est).on);
}

void test_brake_plus_right_indicator_mirrors_it() {
  LogicalState s; s.run = true; s.rearBrake = true; s.rightInd = true;
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FL_DRL, OUT_RL_DRL, OUT_RL_BRK, OUT_FR_IND, OUT_RR_IND),
    run(s, PHASE_ON));
}

void test_brake_plus_hazards_is_indicators_only() {
  LogicalState s;
  s.run = true; s.frontBrake = true; s.leftInd = true; s.rightInd = true;
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FL_IND, OUT_FR_IND, OUT_RL_IND, OUT_RR_IND),
    run(s, PHASE_ON));
}

void test_run_clear_keeps_indicators_and_drops_everything_else() {
  LogicalState s; s.leftInd = true; s.frontBrake = true; s.highBeam = true;
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_FL_IND, OUT_RL_IND), run(s, PHASE_ON));
}

void test_aux_follows_high_beam_and_is_gated_by_run() {
  LogicalState s; s.run = true; s.highBeam = true;
  Config cfg = defaultConfig(); EngineState est;   // the right pod staggers in
  computeOutputs(s, cfg, 0, est);
  TEST_ASSERT_TRUE((computeOutputs(s, cfg, 200, est).on & outMask(OUT_AUX_L, OUT_AUX_R))
                   == outMask(OUT_AUX_L, OUT_AUX_R));
  s.run = false;
  TEST_ASSERT_EQUAL_UINT16(0, run(s, PHASE_ON) & outMask(OUT_AUX_L, OUT_AUX_R));
}

void test_zero_blink_period_falls_back_to_340ms() {
  Config cfg = defaultConfig();
  cfg.blinkPeriodMs = 0;
  // Pin flashSource to Generate: see the comment on the dark-phase test above.
  cfg.flashSource = FlashSource::Generate;
  EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 0, est).isOn(OUT_FL_IND));
  TEST_ASSERT_FALSE(computeOutputs(s, cfg, 400, est).isOn(OUT_FL_IND));
}

void test_follow_mirrors_the_bit_regardless_of_phase() {
  Config cfg = defaultConfig();
  cfg.flashSource = FlashSource::Follow;
  EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  // Both sampled in what would be the generated dark half: follow ignores it.
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, PHASE_OFF, est).isOn(OUT_FL_IND));
  s.leftInd = false;
  TEST_ASSERT_FALSE(computeOutputs(s, cfg, PHASE_ON, est).isOn(OUT_FL_IND));
}

void test_generate_ignores_a_steady_bit_and_blinks() {
  Config cfg = defaultConfig();
  cfg.flashSource = FlashSource::Generate;
  EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, PHASE_ON, est).isOn(OUT_FL_IND));
  TEST_ASSERT_FALSE(computeOutputs(s, cfg, PHASE_OFF, est).isOn(OUT_FL_IND));
}

void test_auto_follows_a_toggling_bit() {
  Config cfg = defaultConfig();
  cfg.flashSource = FlashSource::Auto;
  EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  // A toggling bit never stays true for 1.2 s, so auto stays in follow and
  // the lamp tracks the bit even in the generated dark half.
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, PHASE_OFF, est).isOn(OUT_FL_IND));
}

void test_auto_falls_back_to_generating_when_the_bit_sticks() {
  Config cfg = defaultConfig();
  cfg.flashSource = FlashSource::Auto;
  EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  computeOutputs(s, cfg, 1000, est);            // rising edge at t=1000
  // Still inside the 1.2 s window: following.
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 1000 + 400, est).isOn(OUT_FL_IND));
  // Past it: generating, and t=2600 lands in a dark half (2600 % 680 = 560).
  TEST_ASSERT_FALSE(computeOutputs(s, cfg, 2600, est).isOn(OUT_FL_IND));
}

void test_auto_restarts_its_window_on_each_rising_edge() {
  Config cfg = defaultConfig();
  cfg.flashSource = FlashSource::Auto;
  EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  computeOutputs(s, cfg, 0, est);
  s.leftInd = false;
  computeOutputs(s, cfg, 2000, est);            // falling edge clears the hold
  s.leftInd = true;
  computeOutputs(s, cfg, 3000, est);            // new rising edge at t=3000
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 3400, est).isOn(OUT_FL_IND));
}

void test_auto_watchdog_survives_millis_rollover() {
  Config cfg = defaultConfig();            // 1200 ms window, 340 ms blink
  cfg.flashSource = FlashSource::Auto;
  EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  const uint32_t nearWrap = 0xFFFFFF00u;
  computeOutputs(s, cfg, nearWrap, est);   // rising edge, pre-wrap
  // 768 ms held: inside the window, so still following a (notionally) toggling
  // bit, and lit even though 0x200 % 680 == 512 is a generated dark half.
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 0x200u, est).isOn(OUT_FL_IND));
  // 0x500 - 0xFFFFFF00 == 0x600 == 1536 ms held: past the window, so
  // generating. 1280 % 680 == 600 >= 340, so this is a dark half.
  TEST_ASSERT_FALSE(computeOutputs(s, cfg, 0x500u, est).isOn(OUT_FL_IND));
}

// The watchdog test's post-wrap samples catch a `nowMs > t.sinceMs` sanity
// guard, but NOT the other banned rollover form, `now >= then + threshold`:
// both forms answer "generate" at 0x200 and at 0x500. Only a PRE-wrap sample
// separates them, and only one whose generated phase is dark -- a pre-wrap
// sample in the lit half reads the same either way, which is why this test
// does not reuse the watchdog test's 0xFFFFFF00 (phase 0, so every pre-wrap
// offset lands in the lit half).
//
// 0xFFFFFB60 is 1184 ms short of the wrap, so `since + 1200` overflows to 16
// and the banned form compares against that. At since + 0x50 only 80 ms have
// elapsed, so Auto is still following and the lamp is lit; the banned form
// reads 0xFFFFFBB0 >= 16, falls through to generating, and
// 0xFFFFFBB0 % 680 == 512 >= 340 is a dark half, so it answers dark.
void test_auto_watchdog_does_not_fire_early_just_before_rollover() {
  Config cfg = defaultConfig();            // 1200 ms window, 340 ms blink
  cfg.flashSource = FlashSource::Auto;
  EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  const uint32_t since = 0xFFFFFB60u;
  computeOutputs(s, cfg, since, est);      // rising edge, pre-wrap
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, since + 0x50u, est).isOn(OUT_FL_IND));
}

void test_generate_first_on_phase_is_full_from_any_start_time() {
  // 500 % 680 is a dark half under a free-running phase, so it must not matter.
  Config cfg = defaultConfig(); EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 500, est).isOn(OUT_FL_IND));
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 500 + 339, est).isOn(OUT_FL_IND));
  TEST_ASSERT_FALSE(computeOutputs(s, cfg, 500 + 340, est).isOn(OUT_FL_IND));
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 500 + 680, est).isOn(OUT_FL_IND));
}

void test_reapplied_indicator_gets_a_new_full_on_phase() {
  Config cfg = defaultConfig(); EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  computeOutputs(s, cfg, 0, est);
  s.leftInd = false; computeOutputs(s, cfg, 400, est);
  s.leftInd = true;                        // elapsed from 0 would be dark
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 410, est).isOn(OUT_FL_IND));
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 410 + 339, est).isOn(OUT_FL_IND));
}

void test_hazards_starting_one_tick_apart_stay_in_phase() {
  Config cfg = defaultConfig(); EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  computeOutputs(s, cfg, 500, est);
  s.rightInd = true;
  computeOutputs(s, cfg, 510, est);
  OutputIntent o = computeOutputs(s, cfg, 500 + 345, est);  // both dark
  TEST_ASSERT_FALSE(o.isOn(OUT_FL_IND));
  TEST_ASSERT_FALSE(o.isOn(OUT_FR_IND));
  o = computeOutputs(s, cfg, 500 + 680, est);               // both lit
  TEST_ASSERT_TRUE(o.isOn(OUT_FL_IND));
  TEST_ASSERT_TRUE(o.isOn(OUT_FR_IND));
}

void test_adding_a_side_does_not_disturb_the_running_side() {
  Config cfg = defaultConfig(); EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  computeOutputs(s, cfg, 0, est);
  s.rightInd = true;
  computeOutputs(s, cfg, 400, est);        // joins during the dark half
  TEST_ASSERT_FALSE(computeOutputs(s, cfg, 500, est).isOn(OUT_FL_IND));
  TEST_ASSERT_FALSE(computeOutputs(s, cfg, 500, est).isOn(OUT_FR_IND));
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 680, est).isOn(OUT_FL_IND));
}

void test_generate_phase_survives_millis_rollover() {
  // Elapsed 768 -> lit. A free-running 0x200 % 680 == 512 would read dark.
  Config cfg = defaultConfig(); EngineState est;
  LogicalState s; s.run = true; s.leftInd = true;
  computeOutputs(s, cfg, 0xFFFFFF00u, est);
  TEST_ASSERT_TRUE(computeOutputs(s, cfg, 0x200u, est).isOn(OUT_FL_IND));
}

static Config mappedNight() {
  Config c = defaultConfig();
  mapFor(c, Function::DayNight).count = 1;
  return c;
}
static void hold(LogicalState s, const Config& c, uint32_t from, uint32_t ms, EngineState& e) {
  for (uint32_t t = 0; t <= ms; t += 10) computeOutputs(s, c, from + t, e);
}
static int lvl(AuxLevel a) { return (int)a; }
static const int OFF = (int)AuxLevel::Off;
static const int LOW = (int)AuxLevel::Low;
static const int FULL = (int)AuxLevel::Full;

// Pods start staged (DRL, then a ramp) and the right pod waits out the
// stagger, so a duty is read once both pods have finished starting.
static OutputIntent settled(const LogicalState& s, const Config& c, EngineState& e) {
  computeOutputs(s, c, 0, e);
  computeOutputs(s, c, 200, e);
  return computeOutputs(s, c, 1000, e);
}
// Same, for a test whose own first tick is at `at`: start both pods 1000 ms
// earlier so they are settled by then.
static void warm(const LogicalState& s, const Config& c, EngineState& e, uint32_t at) {
  computeOutputs(s, c, at - 1000, e);
  computeOutputs(s, c, at - 800, e);
}

static void assertDuties(int left, int right, const OutputIntent& o) {
  TEST_ASSERT_EQUAL_UINT8_MESSAGE(left, o.auxDutyL, "left duty");
  TEST_ASSERT_EQUAL_UINT8_MESSAGE(right, o.auxDutyR, "right duty");
}

void test_night_drops_front_white_and_puts_pods_at_low() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true; s.night = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_RL_DRL, OUT_RR_DRL, OUT_AUX_L, OUT_AUX_R), o.on);
  TEST_ASSERT_EQUAL_INT(LOW, lvl(o.auxL));
  TEST_ASSERT_EQUAL_INT(LOW, lvl(o.auxR));
  assertDuties(15, 15, o);
}

void test_day_has_pods_off() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_FL_DRL, OUT_FR_DRL, OUT_RL_DRL, OUT_RR_DRL), o.on);
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxL));
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxR));
  assertDuties(0, 0, o);
}

void test_high_beam_day_is_full_with_front_white() {
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.highBeam = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_FL_DRL, OUT_FR_DRL, OUT_RL_DRL, OUT_RR_DRL,
                                   OUT_AUX_L, OUT_AUX_R), o.on);
  TEST_ASSERT_EQUAL_INT(FULL, lvl(o.auxL));
  TEST_ASSERT_EQUAL_INT(FULL, lvl(o.auxR));
  assertDuties(100, 100, o);
}

void test_high_beam_night_is_full_without_front_white() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true; s.night = true; s.highBeam = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_RL_DRL, OUT_RR_DRL, OUT_AUX_L, OUT_AUX_R), o.on);
  TEST_ASSERT_EQUAL_INT(FULL, lvl(o.auxL));
  TEST_ASSERT_EQUAL_INT(FULL, lvl(o.auxR));
  assertDuties(100, 100, o);
}

// Low powers the pods; the brightness comes from the duty on yellow.
void test_night_low_powers_both_pods_at_low_duty() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true; s.night = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_AUX_L, OUT_AUX_R),
                           o.on & outMask(OUT_AUX_L, OUT_AUX_R));
  assertDuties(15, 15, o);
}

void test_high_beam_full_duty() {
  Config c = defaultConfig(); c.auxFullDuty = 70; EngineState e;
  LogicalState s; s.run = true; s.highBeam = true;
  assertDuties(70, 70, settled(s, c, e));
}

void test_low_never_brighter_than_full() {
  Config c = mappedNight(); c.auxLowDuty = 90; c.auxFullDuty = 60; EngineState e;
  LogicalState s; s.run = true; s.night = true;
  assertDuties(60, 60, settled(s, c, e));
}

void test_not_run_pods_off_duty_zero() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.night = true; s.highBeam = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(0, o.on & outMask(OUT_AUX_L, OUT_AUX_R));
  assertDuties(0, 0, o);
}



void test_run_clear_at_night_turns_pods_off() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.night = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxL));
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxR));
}

void test_short_flash_leaves_pods_alone() {
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  OutputIntent o = computeOutputs(s, c, 0, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_FL_DRL, OUT_FR_DRL, OUT_RL_DRL, OUT_RR_DRL), o.on);
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxL));
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxR));
  assertDuties(0, 0, o);
}






// The pods' DRL LEDs light whenever a pod is powered, and a DRL must be off
// beside an indicating corner, so the indicating side's pod goes dark.
void test_night_indicating_side_pod_off() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true; s.night = true; s.leftInd = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_RR_DRL, OUT_FL_IND, OUT_RL_IND, OUT_AUX_R), o.on);
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxL));
  TEST_ASSERT_EQUAL_INT(LOW, lvl(o.auxR));
  assertDuties(0, 15, o);
}

void test_night_hazards_turn_both_pods_off() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true; s.night = true; s.leftInd = true; s.rightInd = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_FL_IND, OUT_FR_IND, OUT_RL_IND, OUT_RR_IND), o.on);
  assertDuties(0, 0, o);
}

void test_pod_off_follows_the_request_not_the_phase() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true; s.night = true; s.leftInd = true;
  computeOutputs(s, c, 0, e);
  OutputIntent o = computeOutputs(s, c, 345, e);   // dark half of the flash
  TEST_ASSERT_FALSE(o.isOn(OUT_FL_IND));
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxL));
}

void test_high_beam_indicating_keeps_both_pods_by_default() {
  Config c = mappedNight(); EngineState e;
  TEST_ASSERT_FALSE(c.auxOffOnIndicateHighBeam);
  LogicalState s; s.run = true; s.night = true; s.leftInd = true; s.highBeam = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_RR_DRL, OUT_FL_IND, OUT_RL_IND, OUT_AUX_L, OUT_AUX_R), o.on);
  assertDuties(100, 100, o);
}

void test_high_beam_indicating_side_pod_off_when_set() {
  Config c = mappedNight(); c.auxOffOnIndicateHighBeam = true; EngineState e;
  LogicalState s; s.run = true; s.night = true; s.leftInd = true; s.highBeam = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_RR_DRL, OUT_FL_IND, OUT_RL_IND, OUT_AUX_R), o.on);
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxL));
  TEST_ASSERT_EQUAL_INT(FULL, lvl(o.auxR));
  assertDuties(0, 100, o);
}

void test_high_beam_hazards_both_pods_off_when_set() {
  Config c = mappedNight(); c.auxOffOnIndicateHighBeam = true; EngineState e;
  LogicalState s; s.run = true; s.leftInd = true; s.rightInd = true; s.highBeam = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_UINT16(0, o.on & outMask(OUT_AUX_L, OUT_AUX_R));
  assertDuties(0, 0, o);
}

void test_long_flash_toggles_night_once_per_press() {
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  hold(s, c, 0, 790, e);
  TEST_ASSERT_FALSE(e.nightToggled);
  hold(s, c, 800, 3000, e);                // still held: exactly one toggle
  TEST_ASSERT_TRUE(e.nightToggled);
  s.flash = false; computeOutputs(s, c, 4000, e);
  s.flash = true;  hold(s, c, 4010, 800, e);
  TEST_ASSERT_FALSE(e.nightToggled);
}

void test_toggle_sets_low_pods_on_the_same_tick() {
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  computeOutputs(s, c, 0, e);
  TEST_ASSERT_EQUAL_INT(LOW, lvl(computeOutputs(s, c, 800, e).auxL));
}

void test_steady_high_beam_never_toggles() {
  // HighBeam = bit 6 AND bit 16, HighBeamFlash = bit 16: flash reads true too.
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.flash = true; s.highBeam = true;
  hold(s, c, 0, 120000, e);
  TEST_ASSERT_FALSE(e.nightToggled);
}

void test_high_beam_at_any_point_cancels_the_press() {
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  hold(s, c, 0, 400, e);
  s.highBeam = true;  computeOutputs(s, c, 410, e);
  s.highBeam = false; hold(s, c, 420, 2000, e);  // flash never released
  TEST_ASSERT_FALSE(e.nightToggled);
}

void test_toggled_press_moving_to_high_beam_does_not_toggle_back() {
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  hold(s, c, 0, 800, e);
  TEST_ASSERT_TRUE(e.nightToggled);
  s.highBeam = true; hold(s, c, 810, 2000, e);
  TEST_ASSERT_TRUE(e.nightToggled);
}

void test_mapped_daynight_ignores_the_long_press() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  hold(s, c, 0, 2000, e);
  TEST_ASSERT_FALSE(e.nightToggled);
  TEST_ASSERT_EQUAL_INT(OFF, lvl(computeOutputs(s, c, 2010, e).auxL));
}

void test_bus_dropout_restarts_the_press() {
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  hold(s, c, 0, 700, e);
  computeOutputs(LogicalState{}, c, 710, e);  // stale bus reads all false
  hold(s, c, 720, 700, e);                    // 700 ms since the restart
  TEST_ASSERT_FALSE(e.nightToggled);
}

void test_zero_hold_falls_back_to_800ms() {
  Config c = defaultConfig(); c.nightHoldMs = 0; EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  hold(s, c, 0, 790, e);
  TEST_ASSERT_FALSE(e.nightToggled);
  hold(s, c, 800, 0, e);
  TEST_ASSERT_TRUE(e.nightToggled);
}

void test_night_hold_survives_millis_rollover() {
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  computeOutputs(s, c, 0xFFFFFF00u, e);
  // `now >= then + 800` compares with 0x220 and fires here, 16 ms in.
  computeOutputs(s, c, 0xFFFFFF10u, e);
  TEST_ASSERT_FALSE(e.nightToggled);
  computeOutputs(s, c, 0x200u, e);            // 768 ms
  TEST_ASSERT_FALSE(e.nightToggled);
  computeOutputs(s, c, 0x220u, e);            // 800 ms
  TEST_ASSERT_TRUE(e.nightToggled);
}

void test_hold_below_400ms_falls_back_to_800ms() {
  // A 100 ms hold (what an old config import produced) would let an ordinary
  // flash-to-pass toggle night mode and drop the daytime front light.
  Config c = defaultConfig(); c.nightHoldMs = 100; EngineState e;
  LogicalState s; s.run = true; s.flash = true;
  hold(s, c, 0, 790, e);
  TEST_ASSERT_FALSE(e.nightToggled);
  hold(s, c, 800, 0, e);
  TEST_ASSERT_TRUE(e.nightToggled);
}

// --- High beam by speed, cornering boost/dim, smoothing -------------------

static Config speedCfg() {
  Config c = defaultConfig();
  c.speedScaleEnable = true;
  return c;
}
static Config leanCfg() {
  Config c = mappedNight();
  c.leanEnable = true;
  return c;
}
static LogicalState highBeamAt(float kmh, bool valid = true) {
  LogicalState s; s.run = true; s.highBeam = true;
  s.speedKmh = kmh; s.speedValid = valid;
  return s;
}
// Riding at 60 km/h unless told otherwise, above the 40 km/h cornering gate.
static LogicalState nightLean(float deg, bool valid = true, float kmh = 60,
                              bool speedValid = true) {
  LogicalState s; s.run = true; s.night = true;
  s.leanDeg = deg; s.leanValid = valid;
  s.speedKmh = kmh; s.speedValid = speedValid;
  return s;
}

void test_speed_off_is_today() {
  Config c = defaultConfig(); EngineState e;
  assertDuties(100, 100, settled(highBeamAt(10), c, e));
}

void test_speed_invalid_is_full() {
  Config c = speedCfg(); EngineState e;
  assertDuties(100, 100, settled(highBeamAt(10, false), c, e));
}

void test_speed_slow_end() {
  Config c = speedCfg(); EngineState e;
  assertDuties(50, 50, settled(highBeamAt(15), c, e));
}

void test_speed_full_end() {
  Config c = speedCfg(); EngineState e;
  assertDuties(100, 100, settled(highBeamAt(90), c, e));
}

void test_speed_middle() {
  Config c = speedCfg(); EngineState e;
  assertDuties(75, 75, settled(highBeamAt(50), c, e));
}

void test_speed_slow_capped_by_full() {
  Config c = speedCfg(); c.auxFullDuty = 40; EngineState e;
  assertDuties(40, 40, settled(highBeamAt(10), c, e));
}

void test_speed_inverted_range_is_a_step() {
  Config c = speedCfg(); c.hbSlowKmh = 60; c.hbFullKmh = 30;
  EngineState e1, e2;
  assertDuties(50, 50, settled(highBeamAt(59), c, e1));
  assertDuties(100, 100, settled(highBeamAt(61), c, e2));
}

void test_lean_off_is_today() {
  Config c = mappedNight(); EngineState e;
  assertDuties(15, 15, settled(nightLean(30), c, e));
}

// Review focus 2: leaning right (+) boosts the RIGHT pod.
void test_lean_right_night() {
  Config c = leanCfg(); EngineState e;
  assertDuties(5, 60, settled(nightLean(30), c, e));
}

void test_lean_left_night() {
  Config c = leanCfg(); EngineState e;
  assertDuties(60, 5, settled(nightLean(-30), c, e));
}

void test_lean_middle_night() {
  Config c = leanCfg(); EngineState e;
  assertDuties(10, 38, settled(nightLean(20), c, e));   // 37.5 rounds up
}

void test_lean_below_start() {
  Config c = leanCfg(); EngineState e;
  assertDuties(15, 15, settled(nightLean(9), c, e));
}

void test_lean_high_beam_inside_full() {
  Config c = speedCfg(); c.leanEnable = true; c.leanMinKmh = 0; EngineState e;
  LogicalState s = highBeamAt(15);
  s.leanDeg = 30; s.leanValid = true;
  assertDuties(5, 100, settled(s, c, e));
}

void test_boost_never_below_base() {
  Config c = leanCfg(); c.leanBoostDuty = 10; EngineState e;
  assertDuties(5, 15, settled(nightLean(30), c, e));
}

void test_dim_never_above_base() {
  Config c = leanCfg(); c.leanDimDuty = 40; EngineState e;
  assertDuties(15, 60, settled(nightLean(30), c, e));
}

void test_lean_capped_by_full() {
  Config c = leanCfg(); c.auxFullDuty = 50; EngineState e;
  assertDuties(5, 50, settled(nightLean(30), c, e));
}

// Review focus 4.
void test_hazards_lean_night_both_off() {
  Config c = leanCfg(); EngineState e;
  LogicalState s = nightLean(30); s.leftInd = true; s.rightInd = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxL));
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxR));
  assertDuties(0, 0, o);
}

void test_indicate_inside_off() {
  Config c = leanCfg(); EngineState e;
  LogicalState s = nightLean(30); s.rightInd = true;
  OutputIntent o = settled(s, c, e);
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxR));
  assertDuties(5, 0, o);
}

void test_lean_invalid_is_today() {
  Config c = leanCfg(); EngineState e;
  assertDuties(15, 15, settled(nightLean(30, false), c, e));
}

// Walking the bike or parked on the side stand: no cornering effect.
void test_lean_below_min_speed_is_today() {
  Config c = leanCfg(); EngineState e;
  assertDuties(15, 15, settled(nightLean(30, true, 39), c, e));
}

void test_lean_at_min_speed_applies() {
  Config c = leanCfg(); EngineState e;
  assertDuties(5, 60, settled(nightLean(30, true, 40), c, e));
}

void test_lean_speed_unknown_is_today() {
  Config c = leanCfg(); EngineState e;
  assertDuties(15, 15, settled(nightLean(30, true, 60, false), c, e));
}

void test_lean_min_speed_zero_needs_no_speed() {
  Config c = leanCfg(); c.leanMinKmh = 0; EngineState e;
  assertDuties(5, 60, settled(nightLean(30, true, 0, false), c, e));
}

void test_lean_inverted_range_is_a_step() {
  Config c = leanCfg(); c.leanStartDeg = 25; c.leanFullDeg = 20;
  EngineState e1, e2;
  assertDuties(15, 15, settled(nightLean(24), c, e1));
  assertDuties(5, 60, settled(nightLean(26), c, e2));
}

void test_slew_limits_step() {
  Config c = leanCfg(); EngineState e;
  warm(nightLean(0), c, e, 1000);
  assertDuties(15, 15, computeOutputs(nightLean(0), c, 1000, e));
  assertDuties(5, 40, computeOutputs(nightLean(30), c, 1100, e));   // max step 25
}

void test_slew_reaches_target() {
  Config c = leanCfg(); EngineState e;
  warm(nightLean(0), c, e, 1000);
  computeOutputs(nightLean(0), c, 1000, e);
  computeOutputs(nightLean(30), c, 1100, e);
  assertDuties(5, 60, computeOutputs(nightLean(30), c, 1300, e));
}

void test_slew_small_ticks_accumulate() {
  Config c = leanCfg(); EngineState e;
  warm(nightLean(0), c, e, 1000);
  computeOutputs(nightLean(0), c, 1000, e);
  for (uint32_t t = 1010; t <= 1100; t += 10) computeOutputs(nightLean(30), c, t, e);
  assertDuties(5, 40, computeOutputs(nightLean(30), c, 1100, e));   // ten 2.5 % steps
}


void test_pod_off_immediate() {
  Config c = leanCfg(); EngineState e;
  warm(nightLean(30), c, e, 1000);
  assertDuties(5, 60, computeOutputs(nightLean(30), c, 1000, e));
  LogicalState s = nightLean(30); s.rightInd = true;
  assertDuties(5, 0, computeOutputs(s, c, 1010, e));
}

// Review focus 5. dt across the wrap is 100 ms, so the right pod moves one
// 25 % step to 40. Arithmetic that mishandles the wrap gives a huge or
// negative dt and lands on 60 or stays at 15 -- either fails this.
void test_slew_across_millis_wrap() {
  Config c = leanCfg(); EngineState e;
  warm(nightLean(0), c, e, 0xFFFFFFF6u);
  assertDuties(15, 15, computeOutputs(nightLean(0), c, 0xFFFFFFF6u, e));
  assertDuties(5, 40, computeOutputs(nightLean(30), c, 90, e));
}


// Review fix: smoothing is for speed and lean only. A beam change (a level
// change) is as instant as it was before these features.
void test_low_to_high_beam_is_instant() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true; s.night = true;
  warm(s, c, e, 1000);
  assertDuties(15, 15, computeOutputs(s, c, 1000, e));
  s.highBeam = true;
  assertDuties(100, 100, computeOutputs(s, c, 1010, e));
}

void test_high_to_low_beam_is_instant() {
  Config c = mappedNight(); EngineState e;
  LogicalState s; s.run = true; s.night = true; s.highBeam = true;
  warm(s, c, e, 1000);
  assertDuties(100, 100, computeOutputs(s, c, 1000, e));
  s.highBeam = false;
  assertDuties(15, 15, computeOutputs(s, c, 1010, e));
}

// --- Staged pod start-up: DRL first, then the main beam ramps ------------

static LogicalState nightLow() { LogicalState s; s.run = true; s.night = true; return s; }

void test_cold_start_drl_only() {
  Config c = mappedNight(); EngineState e;
  OutputIntent o = computeOutputs(nightLow(), c, 0, e);
  TEST_ASSERT_TRUE(o.isOn(OUT_AUX_L));          // powered: DRL lights
  TEST_ASSERT_FALSE(o.isOn(OUT_AUX_R));         // waits out the stagger
  TEST_ASSERT_EQUAL_INT(OFF, lvl(o.auxR));
  assertDuties(0, 0, o);
}

void test_cold_start_holds_then_ramps() {
  Config c = mappedNight(); EngineState e;
  computeOutputs(nightLow(), c, 0, e);
  TEST_ASSERT_EQUAL_UINT8(0, computeOutputs(nightLow(), c, 199, e).auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(8, computeOutputs(nightLow(), c, 350, e).auxDutyL);  // 7.5
  TEST_ASSERT_EQUAL_UINT8(15, computeOutputs(nightLow(), c, 500, e).auxDutyL);
}

void test_stagger_right_waits() {
  Config c = mappedNight(); EngineState e;
  computeOutputs(nightLow(), c, 0, e);
  TEST_ASSERT_FALSE(computeOutputs(nightLow(), c, 149, e).isOn(OUT_AUX_R));
  OutputIntent o = computeOutputs(nightLow(), c, 150, e);
  TEST_ASSERT_TRUE(o.isOn(OUT_AUX_R));
  TEST_ASSERT_EQUAL_INT(LOW, lvl(o.auxR));
  TEST_ASSERT_EQUAL_UINT8(0, o.auxDutyR);
  TEST_ASSERT_EQUAL_UINT8(8, computeOutputs(nightLow(), c, 500, e).auxDutyR);  // 7.5
}

// Review focus 1 and 2: a pod rejoining after an indicator starts at once
// (the other pod has long been on) and the other pod is not disturbed.
void test_stagger_lit_pod_does_not_block() {
  Config c = mappedNight(); EngineState e;
  LogicalState s = nightLow(); s.rightInd = true;
  computeOutputs(s, c, 0, e);
  assertDuties(15, 0, computeOutputs(s, c, 1000, e));
  s.rightInd = false;
  OutputIntent o = computeOutputs(s, c, 1010, e);
  TEST_ASSERT_TRUE(o.isOn(OUT_AUX_R));
  assertDuties(15, 0, o);
  assertDuties(15, 8, computeOutputs(s, c, 1360, e));
  assertDuties(15, 15, computeOutputs(s, c, 1510, e));
}

void test_high_beam_from_cold_is_staged() {
  Config c = defaultConfig(); EngineState e;
  LogicalState s; s.run = true; s.highBeam = true;
  TEST_ASSERT_EQUAL_UINT8(0, computeOutputs(s, c, 0, e).auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(100, computeOutputs(s, c, 500, e).auxDutyL);
}

void test_low_to_full_when_lit_is_instant() {
  Config c = mappedNight(); EngineState e;
  LogicalState s = nightLow();
  settled(s, c, e);
  s.highBeam = true;
  assertDuties(100, 100, computeOutputs(s, c, 1010, e));
}

// Review focus 4: the ramp keeps its start time across a level change.
void test_level_change_mid_ramp_keeps_ramp() {
  Config c = mappedNight(); EngineState e;
  LogicalState s = nightLow();
  computeOutputs(s, c, 0, e);
  s.highBeam = true;
  TEST_ASSERT_EQUAL_UINT8(50, computeOutputs(s, c, 350, e).auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(100, computeOutputs(s, c, 500, e).auxDutyL);
}

void test_off_mid_ramp_restarts() {
  Config c = mappedNight(); EngineState e;
  LogicalState on = nightLow(), off; off.run = true;
  computeOutputs(on, c, 0, e);
  computeOutputs(off, c, 300, e);
  computeOutputs(on, c, 400, e);
  TEST_ASSERT_EQUAL_UINT8(0, computeOutputs(on, c, 550, e).auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(8, computeOutputs(on, c, 750, e).auxDutyL);   // 7.5
}

// Review focus 3. Started 256 ms before the wrap, read 350 ms after the start:
// 7.5 -> 8. Signed or naive arithmetic sees a huge elapsed time and reads 15,
// or a negative one and reads 0.
void test_ramp_across_millis_wrap() {
  Config c = mappedNight(); EngineState e;
  computeOutputs(nightLow(), c, 0xFFFFFF00u, e);
  TEST_ASSERT_EQUAL_UINT8(8, computeOutputs(nightLow(), c, 0xFFFFFF00u + 350u, e).auxDutyL);
}

void test_ramp_follows_live_target() {
  Config c = speedCfg(); EngineState e;
  computeOutputs(highBeamAt(15), c, 0, e);
  TEST_ASSERT_EQUAL_UINT8(50, computeOutputs(highBeamAt(90), c, 350, e).auxDutyL);
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_night_drops_front_white_and_puts_pods_at_low);
  RUN_TEST(test_day_has_pods_off);
  RUN_TEST(test_high_beam_day_is_full_with_front_white);
  RUN_TEST(test_high_beam_night_is_full_without_front_white);
  RUN_TEST(test_night_low_powers_both_pods_at_low_duty);
  RUN_TEST(test_high_beam_full_duty);
  RUN_TEST(test_low_never_brighter_than_full);
  RUN_TEST(test_not_run_pods_off_duty_zero);
  RUN_TEST(test_run_clear_at_night_turns_pods_off);
  RUN_TEST(test_short_flash_leaves_pods_alone);
  RUN_TEST(test_night_indicating_side_pod_off);
  RUN_TEST(test_night_hazards_turn_both_pods_off);
  RUN_TEST(test_pod_off_follows_the_request_not_the_phase);
  RUN_TEST(test_high_beam_indicating_keeps_both_pods_by_default);
  RUN_TEST(test_high_beam_indicating_side_pod_off_when_set);
  RUN_TEST(test_high_beam_hazards_both_pods_off_when_set);
  RUN_TEST(test_long_flash_toggles_night_once_per_press);
  RUN_TEST(test_toggle_sets_low_pods_on_the_same_tick);
  RUN_TEST(test_steady_high_beam_never_toggles);
  RUN_TEST(test_high_beam_at_any_point_cancels_the_press);
  RUN_TEST(test_toggled_press_moving_to_high_beam_does_not_toggle_back);
  RUN_TEST(test_mapped_daynight_ignores_the_long_press);
  RUN_TEST(test_bus_dropout_restarts_the_press);
  RUN_TEST(test_zero_hold_falls_back_to_800ms);
  RUN_TEST(test_hold_below_400ms_falls_back_to_800ms);
  RUN_TEST(test_night_hold_survives_millis_rollover);
  RUN_TEST(test_generate_first_on_phase_is_full_from_any_start_time);
  RUN_TEST(test_reapplied_indicator_gets_a_new_full_on_phase);
  RUN_TEST(test_hazards_starting_one_tick_apart_stay_in_phase);
  RUN_TEST(test_adding_a_side_does_not_disturb_the_running_side);
  RUN_TEST(test_generate_phase_survives_millis_rollover);
  RUN_TEST(test_default_lights_four_drl);
  RUN_TEST(test_left_indicator_drops_left_drl_and_flashes_both_left_corners);
  RUN_TEST(test_left_indicator_dark_phase_leaves_left_corners_fully_dark);
  RUN_TEST(test_right_indicator_mirrors_left);
  RUN_TEST(test_hazards_flash_all_four_and_kill_every_drl);
  RUN_TEST(test_brake_adds_both_rear_brakes_to_the_drls);
  RUN_TEST(test_rear_brake_also_counts_as_brake);
  RUN_TEST(test_brake_plus_left_indicator_kills_the_indicating_corners_brake);
  RUN_TEST(test_brake_plus_left_indicator_dark_phase_keeps_the_rear_brake_dropped);
  RUN_TEST(test_brake_plus_right_indicator_mirrors_it);
  RUN_TEST(test_brake_plus_hazards_is_indicators_only);
  RUN_TEST(test_run_clear_keeps_indicators_and_drops_everything_else);
  RUN_TEST(test_aux_follows_high_beam_and_is_gated_by_run);
  RUN_TEST(test_zero_blink_period_falls_back_to_340ms);
  RUN_TEST(test_follow_mirrors_the_bit_regardless_of_phase);
  RUN_TEST(test_generate_ignores_a_steady_bit_and_blinks);
  RUN_TEST(test_auto_follows_a_toggling_bit);
  RUN_TEST(test_auto_falls_back_to_generating_when_the_bit_sticks);
  RUN_TEST(test_auto_restarts_its_window_on_each_rising_edge);
  RUN_TEST(test_auto_watchdog_survives_millis_rollover);
  RUN_TEST(test_auto_watchdog_does_not_fire_early_just_before_rollover);
  RUN_TEST(test_speed_off_is_today);
  RUN_TEST(test_speed_invalid_is_full);
  RUN_TEST(test_speed_slow_end);
  RUN_TEST(test_speed_full_end);
  RUN_TEST(test_speed_middle);
  RUN_TEST(test_speed_slow_capped_by_full);
  RUN_TEST(test_speed_inverted_range_is_a_step);
  RUN_TEST(test_lean_off_is_today);
  RUN_TEST(test_lean_right_night);
  RUN_TEST(test_lean_left_night);
  RUN_TEST(test_lean_middle_night);
  RUN_TEST(test_lean_below_start);
  RUN_TEST(test_lean_high_beam_inside_full);
  RUN_TEST(test_boost_never_below_base);
  RUN_TEST(test_dim_never_above_base);
  RUN_TEST(test_lean_capped_by_full);
  RUN_TEST(test_hazards_lean_night_both_off);
  RUN_TEST(test_indicate_inside_off);
  RUN_TEST(test_lean_invalid_is_today);
  RUN_TEST(test_lean_below_min_speed_is_today);
  RUN_TEST(test_lean_at_min_speed_applies);
  RUN_TEST(test_lean_speed_unknown_is_today);
  RUN_TEST(test_lean_min_speed_zero_needs_no_speed);
  RUN_TEST(test_lean_inverted_range_is_a_step);
  RUN_TEST(test_slew_limits_step);
  RUN_TEST(test_slew_reaches_target);
  RUN_TEST(test_slew_small_ticks_accumulate);
  RUN_TEST(test_pod_off_immediate);
  RUN_TEST(test_slew_across_millis_wrap);
  RUN_TEST(test_low_to_high_beam_is_instant);
  RUN_TEST(test_high_to_low_beam_is_instant);
  RUN_TEST(test_cold_start_drl_only);
  RUN_TEST(test_cold_start_holds_then_ramps);
  RUN_TEST(test_stagger_right_waits);
  RUN_TEST(test_stagger_lit_pod_does_not_block);
  RUN_TEST(test_high_beam_from_cold_is_staged);
  RUN_TEST(test_low_to_full_when_lit_is_instant);
  RUN_TEST(test_level_change_mid_ramp_keeps_ramp);
  RUN_TEST(test_off_mid_ramp_restarts);
  RUN_TEST(test_ramp_across_millis_wrap);
  RUN_TEST(test_ramp_follows_live_target);
  return UNITY_END();
}
