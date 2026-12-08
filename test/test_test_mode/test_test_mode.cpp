#include <unity.h>
#include "domain/test_mode.h"

static Config cfg;
static EngineState est;
static EngineState testEst;

void setUp(void) {
  cfg = defaultConfig();
  est = EngineState{};
  testEst = EngineState{};
}
void tearDown(void) {}

// Time at which the blink phase is ON (nowMs % (2*period) < period).
static const uint32_t kOn = 0;

void test_off_passes_the_real_state_through(void) {
  LogicalState real; real.run = true;
  TestMode t;                                  // kind defaults to Off
  OutputIntent got  = resolveOutputs(real, t, cfg, kOn, est, testEst);
  EngineState ref;
  OutputIntent want = computeOutputs(real, cfg, kOn, ref);
  TEST_ASSERT_EQUAL_UINT16(want.on, got.on);
}

void test_scenario_ignores_the_real_state(void) {
  LogicalState real;                            // bike is off
  TestMode t;
  t.kind = TestKind::Scenario;
  TEST_ASSERT_TRUE(scenarioByName("brake", t.scenario));

  OutputIntent o = resolveOutputs(real, t, cfg, kOn, est, testEst);
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FL_DRL, OUT_FR_DRL, OUT_RL_DRL, OUT_RR_DRL,
            OUT_RL_BRK, OUT_RR_BRK),
    o.on);
}

void test_scenario_blinks_at_the_configured_rate(void) {
  LogicalState real;
  TestMode t;
  t.kind = TestKind::Scenario;
  TEST_ASSERT_TRUE(scenarioByName("hazards", t.scenario));
  // Generate's phase starts at the request, so the first sample is a full
  // on-phase and the second lands in the dark half.
  cfg.flashSource = FlashSource::Generate;

  // On-phase and off-phase of one blink cycle at the configured period.
  OutputIntent on  = resolveOutputs(real, t, cfg, 0, est, testEst);
  OutputIntent off = resolveOutputs(real, t, cfg, cfg.blinkPeriodMs, est, testEst);
  TEST_ASSERT_EQUAL_UINT16(
    outMask(OUT_FL_IND, OUT_FR_IND, OUT_RL_IND, OUT_RR_IND), on.on);
  TEST_ASSERT_EQUAL_UINT16(0, off.on);
}

void test_zones_pass_through_verbatim(void) {
  LogicalState real; real.run = true; real.rearBrake = true;
  TestMode t;
  t.kind = TestKind::Zones;
  t.zones.on = outMask(OUT_RL_BRK, OUT_AUX_L);

  OutputIntent o = resolveOutputs(real, t, cfg, kOn, est, testEst);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_RL_BRK, OUT_AUX_L), o.on);
}

void test_a_stale_bus_does_not_disturb_a_held_test_session(void) {
  // CAN stale: every logical input reads false (Task 4's staleness rule).
  // A held zones override must survive that, or the lights drop out mid-test
  // for no reason the rider can see.
  TestMode t;
  t.kind = TestKind::Zones;
  t.zones.on = outMask(OUT_AUX_L, OUT_AUX_R);
  LogicalState stale;                           // bus-stale: all false
  OutputIntent o = resolveOutputs(stale, t, cfg, 5000, est, testEst);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_AUX_L, OUT_AUX_R), o.on);
}

// The output walk lights a pod at the Low duty, never at Full.
void test_zones_aux_bit_lights_at_low_duty(void) {
  LogicalState real;
  TestMode t;
  t.kind = TestKind::Zones;
  t.zones.on = outMask(OUT_AUX_L);
  OutputIntent o = resolveOutputs(real, t, cfg, 0, est, testEst);
  TEST_ASSERT_EQUAL_UINT8(15, o.auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(0, o.auxDutyR);
  t.zones.on = outMask(OUT_AUX_R);
  o = resolveOutputs(real, t, cfg, 0, est, testEst);
  TEST_ASSERT_EQUAL_UINT8(0, o.auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(15, o.auxDutyR);
  t.zones.on = outMask(OUT_FL_DRL);
  o = resolveOutputs(real, t, cfg, 0, est, testEst);
  TEST_ASSERT_EQUAL_UINT8(0, o.auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(0, o.auxDutyR);
}

void test_scenario_cannot_corrupt_the_real_engine_state(void) {
  LogicalState real;
  TestMode t;
  TEST_ASSERT_TRUE(scenarioByName("lowBeam", t.scenario));   // night scenario
  t.kind = TestKind::Scenario;
  t.scenario.flash = true;
  for (uint32_t ms = 0; ms <= cfg.nightHoldMs + 100; ms += 10) {
    resolveOutputs(real, t, cfg, ms, est, testEst);
  }
  TEST_ASSERT_TRUE_MESSAGE(testEst.nightToggled, "the scenario runs at night");
  TEST_ASSERT_FALSE_MESSAGE(est.nightToggled, "the real engine must stay in day");
  TEST_ASSERT_FALSE(est.flashPrev);
}

// Pods start staged and the right pod staggers in, so read once both are up.
static OutputIntent settledTest(const LogicalState& real, const TestMode& t) {
  resolveOutputs(real, t, cfg, 0, est, testEst);
  resolveOutputs(real, t, cfg, 200, est, testEst);
  return resolveOutputs(real, t, cfg, 1000, est, testEst);
}

void test_night_scenario_shows_night_with_daynight_unassigned(void) {
  LogicalState real;
  TestMode t;
  TEST_ASSERT_TRUE(scenarioByName("lowBeam", t.scenario));
  t.kind = TestKind::Scenario;
  OutputIntent o = settledTest(real, t);
  TEST_ASSERT_EQUAL_UINT16(outMask(OUT_RL_DRL, OUT_RR_DRL, OUT_AUX_L, OUT_AUX_R), o.on);
  TEST_ASSERT_EQUAL_INT((int)AuxLevel::Low, (int)o.auxL);
  TEST_ASSERT_EQUAL_UINT8(15, o.auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(15, o.auxDutyR);
}

void test_expiry_is_false_when_off(void) {
  TestMode t;                                   // Off
  TEST_ASSERT_FALSE(testExpired(t, cfg, 0xFFFFFFFFu));
}

void test_expiry_at_the_cap(void) {
  TestMode t;
  t.kind = TestKind::Zones;
  t.startedMs = 1000;
  TEST_ASSERT_FALSE(testExpired(t, cfg, 1000 + cfg.testMaxMs - 1));
  TEST_ASSERT_TRUE(testExpired(t, cfg, 1000 + cfg.testMaxMs));
}

void test_expiry_survives_millis_rollover(void) {
  TestMode t;
  t.kind = TestKind::Zones;
  t.startedMs = 0xFFFFF000u;                    // ~4 s before rollover
  TEST_ASSERT_FALSE(testExpired(t, cfg, 0x00000100u));   // 4352 ms elapsed
  TEST_ASSERT_TRUE(testExpired(t, cfg, 0xFFFFF000u + cfg.testMaxMs));
}

void test_scenario_lookup_rejects_unknown_names(void) {
  LogicalState s;
  TEST_ASSERT_FALSE(scenarioByName("nope", s));
  TEST_ASSERT_FALSE(scenarioByName("", s));
}

void test_every_advertised_scenario_name_resolves(void) {
  // kScenarioNames is what the UI mirrors; a name in the list that does not
  // resolve would be a dead button.
  TEST_ASSERT_EQUAL_INT(10, kScenarioCount);
  LogicalState s;
  for (int i = 0; i < kScenarioCount; ++i) {
    TEST_ASSERT_TRUE_MESSAGE(scenarioByName(kScenarioNames[i], s),
                             "an advertised scenario name did not resolve");
  }
}

void test_lean_scenarios_resolve(void) {
  LogicalState s;
  TEST_ASSERT_TRUE(scenarioByName("leanRightNight", s));
  TEST_ASSERT_TRUE(s.run);
  TEST_ASSERT_TRUE(s.night);
  TEST_ASSERT_TRUE(s.lowBeam);
  TEST_ASSERT_TRUE(s.leanValid);
  TEST_ASSERT_FLOAT_WITHIN(1e-6f, 30.0f, s.leanDeg);
  TEST_ASSERT_TRUE(s.speedValid);                       // above the cornering gate
  TEST_ASSERT_TRUE(s.speedKmh >= 40.0f);
  TEST_ASSERT_TRUE(scenarioByName("leanLeftNight", s));
  TEST_ASSERT_FLOAT_WITHIN(1e-6f, -30.0f, s.leanDeg);
}

void test_lean_scenario_obeys_setting(void) {
  LogicalState real;
  TestMode t;
  TEST_ASSERT_TRUE(scenarioByName("leanRightNight", t.scenario));
  t.kind = TestKind::Scenario;
  OutputIntent o = settledTest(real, t);
  TEST_ASSERT_EQUAL_UINT8(15, o.auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(15, o.auxDutyR);
  cfg.leanEnable = true;
  testEst = EngineState{};
  o = settledTest(real, t);
  TEST_ASSERT_EQUAL_UINT8(5, o.auxDutyL);
  TEST_ASSERT_EQUAL_UINT8(60, o.auxDutyR);
}

// Review fix: while a test runs the real engine is frozen with its pods
// marked on, but the test has switched them off. Leaving the test is a cold
// start: DRL only, and the right pod staggers in, not both at full at once.
static void assertLeavingTestIsStaged(TestMode& t) {
  mapFor(cfg, Function::DayNight).count = 1;
  LogicalState real; real.run = true; real.night = true;
  TestMode off;
  resolveOutputs(real, off, cfg, 0, est, testEst);
  resolveOutputs(real, off, cfg, 200, est, testEst);
  TEST_ASSERT_EQUAL_UINT8(15, resolveOutputs(real, off, cfg, 1000, est, testEst).auxDutyR);
  resolveOutputs(real, t, cfg, 10000, est, testEst);
  resolveOutputs(real, t, cfg, 20000, est, testEst);
  OutputIntent o = resolveOutputs(real, off, cfg, 40000, est, testEst);
  TEST_ASSERT_TRUE(o.isOn(OUT_AUX_L));
  TEST_ASSERT_EQUAL_UINT8(0, o.auxDutyL);
  TEST_ASSERT_FALSE(o.isOn(OUT_AUX_R));
  TEST_ASSERT_TRUE(resolveOutputs(real, off, cfg, 40150, est, testEst).isOn(OUT_AUX_R));
}

void test_leaving_a_scenario_restarts_pods_staged(void) {
  TestMode t;
  TEST_ASSERT_TRUE(scenarioByName("allOff", t.scenario));
  t.kind = TestKind::Scenario;
  assertLeavingTestIsStaged(t);
}

void test_leaving_zones_restarts_pods_staged(void) {
  TestMode t;
  t.kind = TestKind::Zones;          // zones all off
  assertLeavingTestIsStaged(t);
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_off_passes_the_real_state_through);
  RUN_TEST(test_scenario_ignores_the_real_state);
  RUN_TEST(test_scenario_blinks_at_the_configured_rate);
  RUN_TEST(test_zones_pass_through_verbatim);
  RUN_TEST(test_a_stale_bus_does_not_disturb_a_held_test_session);
  RUN_TEST(test_zones_aux_bit_lights_at_low_duty);
  RUN_TEST(test_scenario_cannot_corrupt_the_real_engine_state);
  RUN_TEST(test_night_scenario_shows_night_with_daynight_unassigned);
  RUN_TEST(test_expiry_is_false_when_off);
  RUN_TEST(test_expiry_at_the_cap);
  RUN_TEST(test_expiry_survives_millis_rollover);
  RUN_TEST(test_scenario_lookup_rejects_unknown_names);
  RUN_TEST(test_every_advertised_scenario_name_resolves);
  RUN_TEST(test_lean_scenarios_resolve);
  RUN_TEST(test_lean_scenario_obeys_setting);
  RUN_TEST(test_leaving_a_scenario_restarts_pods_staged);
  RUN_TEST(test_leaving_zones_restarts_pods_staged);
  return UNITY_END();
}
