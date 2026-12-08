#include <unity.h>
#include "domain/diag_scan.h"
#include <string>

void setUp(void) {}
void tearDown(void) {}

// Records every hardware call as "E1 ", "S2 ", "R0 " ... and returns the
// millivolts set per line (optionally only at one select).
class FakeDiag : public ISwitchDiag {
public:
  std::string log;
  uint8_t  sel = 0;
  uint16_t mv[kSenseLines] = {900, 900, 900};
  int      onlySel = -1;       // -1: mv applies at every select
  int      reads = 0;
  void setEnable(bool on) override { log += on ? "E1 " : "E0 "; }
  void select(uint8_t s) override { sel = s; log += "S" + std::to_string(s) + " "; }
  uint16_t readMv(uint8_t line) override {
    ++reads;
    log += "R" + std::to_string(line) + " ";
    if (onlySel >= 0 && onlySel != sel) return 900;
    return mv[line];
  }
};

// Every output driven on since t = 0, so readings count from nowMs >= 20.
static ChannelFaults allOn() {
  ChannelFaults f;
  f.apply(0x0FFF, 0);
  return f;
}

// Run `sweeps` full four-select sweeps starting at nowUs = 0, 1 ms apart.
static void sweep(DiagScan& s, FakeDiag& hw, ChannelFaults& f, int sweeps) {
  for (uint32_t k = 0; k <= (uint32_t)(4 * sweeps); ++k)
    s.service(hw, f, true, k * 1000u, 100 + k);
}

void test_sense_map_matches_schematic(void) {
  const OutputIndex x = OUT_COUNT;
  const OutputIndex want[4][3] = {
    {OUT_FL_DRL, OUT_FR_DRL, OUT_RL_BRK},
    {OUT_FL_IND, OUT_FR_IND, OUT_RR_BRK},
    {OUT_RL_DRL, OUT_RR_DRL, x},
    {OUT_RL_IND, OUT_RR_IND, x},
  };
  for (int s = 0; s < 4; ++s)
    for (int l = 0; l < 3; ++l) TEST_ASSERT_EQUAL(want[s][l], kSenseMap[s][l]);
}

void test_enable_selects_zero_and_waits(void) {
  DiagScan s; FakeDiag hw; ChannelFaults f = allOn();
  s.service(hw, f, true, 0, 100);
  TEST_ASSERT_EQUAL_STRING("E1 S0 ", hw.log.c_str());
  s.service(hw, f, true, 999, 100);
  TEST_ASSERT_EQUAL_INT(0, hw.reads);
  s.service(hw, f, true, 1000, 101);
  TEST_ASSERT_EQUAL_STRING("E1 S0 R0 R1 R2 S1 ", hw.log.c_str());
}

void test_steps_through_all_four_sels(void) {
  DiagScan s; FakeDiag hw; ChannelFaults f = allOn();
  sweep(s, hw, f, 1);
  TEST_ASSERT_EQUAL_STRING(
      "E1 S0 R0 R1 R2 S1 R0 R1 R2 S2 R0 R1 R2 S3 R0 R1 R2 S0 ", hw.log.c_str());
}

void test_reading_goes_to_mapped_output(void) {
  DiagScan s; FakeDiag hw; ChannelFaults f = allOn();
  hw.mv[1] = 3300; hw.onlySel = 1;
  sweep(s, hw, f, 2);
  for (uint8_t i = 0; i < OUT_COUNT; ++i)
    TEST_ASSERT_EQUAL(i == OUT_FR_IND ? FaultState::Masked : FaultState::Ok,
                      f.state((OutputIndex)i));
}

void test_spare_slots_feed_nothing(void) {
  DiagScan s; FakeDiag hw; ChannelFaults f = allOn();
  hw.mv[2] = 3300; hw.onlySel = 2;              // U13 CH3: spare, unloaded
  sweep(s, hw, f, 3);
  hw.onlySel = 3;                               // U13 CH4: spare
  sweep(s, hw, f, 3);
  TEST_ASSERT_FALSE(f.anyFault());
}

void test_disabled_drops_diag_en_and_reads_nothing(void) {
  DiagScan s; FakeDiag hw; ChannelFaults f = allOn();
  s.service(hw, f, true, 0, 100);
  s.service(hw, f, false, 500, 100);
  s.service(hw, f, false, 5000, 105);
  s.service(hw, f, false, 9000, 109);
  TEST_ASSERT_EQUAL_STRING("E1 S0 E0 ", hw.log.c_str());
}

void test_first_call_disabled_still_drives_diag_en_low(void) {
  DiagScan s; FakeDiag hw; ChannelFaults f = allOn();
  s.service(hw, f, false, 0, 100);
  s.service(hw, f, false, 2000, 102);
  TEST_ASSERT_EQUAL_STRING("E0 ", hw.log.c_str());
}

void test_reenable_resettles(void) {
  DiagScan s; FakeDiag hw; ChannelFaults f = allOn();
  sweep(s, hw, f, 1);                           // ends with SEL back at 0
  s.service(hw, f, false, 20000, 120);
  hw.log.clear(); hw.reads = 0;
  s.service(hw, f, true, 30000, 130);
  s.service(hw, f, true, 30999, 130);
  TEST_ASSERT_EQUAL_INT(0, hw.reads);
  TEST_ASSERT_EQUAL_STRING("E1 S0 ", hw.log.c_str());
  s.service(hw, f, true, 31000, 131);
  TEST_ASSERT_EQUAL_INT(3, hw.reads);
}

void test_settle_across_micros_rollover(void) {
  DiagScan s; FakeDiag hw; ChannelFaults f = allOn();
  s.service(hw, f, true, 0xFFFFFE00u, 100);
  s.service(hw, f, true, 0x000001E7u, 100);    // 999 us later
  TEST_ASSERT_EQUAL_INT(0, hw.reads);
  s.service(hw, f, true, 0x000001E8u, 101);    // 1000 us later
  TEST_ASSERT_EQUAL_INT(3, hw.reads);
}

void test_diag_wanted_with_live_can(void) {
  ChannelFaults f;                              // nothing driven
  TEST_ASSERT_TRUE(diagWanted(true, f));
}

void test_diag_not_wanted_when_stale_and_dark(void) {
  ChannelFaults f;
  f.apply(outMask(OUT_AUX_L, OUT_AUX_R), 0);   // pods are not on these chips
  TEST_ASSERT_FALSE(diagWanted(false, f));
}

void test_diag_wanted_when_stale_but_a_signal_output_is_driven(void) {
  // Test mode drives outputs with CAN stale: a short there must still be caught.
  ChannelFaults f;
  f.apply(outMask(OUT_RL_IND), 0);
  TEST_ASSERT_TRUE(diagWanted(false, f));
  f.apply(0, 10);
  TEST_ASSERT_FALSE(diagWanted(false, f));
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_sense_map_matches_schematic);
  RUN_TEST(test_enable_selects_zero_and_waits);
  RUN_TEST(test_steps_through_all_four_sels);
  RUN_TEST(test_reading_goes_to_mapped_output);
  RUN_TEST(test_spare_slots_feed_nothing);
  RUN_TEST(test_disabled_drops_diag_en_and_reads_nothing);
  RUN_TEST(test_first_call_disabled_still_drives_diag_en_low);
  RUN_TEST(test_reenable_resettles);
  RUN_TEST(test_settle_across_micros_rollover);
  RUN_TEST(test_diag_wanted_with_live_can);
  RUN_TEST(test_diag_not_wanted_when_stale_and_dark);
  RUN_TEST(test_diag_wanted_when_stale_but_a_signal_output_is_driven);
  return UNITY_END();
}
