#include <unity.h>
#include "domain/channel_faults.h"

void setUp(void) {}
void tearDown(void) {}

static const OutputIndex IND = OUT_RL_IND;
static const uint16_t ON = outMask(OUT_RL_IND);

// Drive `o` on at t (alone), then two fault readings once the 20 ms grace has passed.
// The fault is confirmed at t + 21.
static void confirmAt(ChannelFaults& f, OutputIndex o, uint32_t t) {
  f.apply(outMask(o), t);
  f.onReading(o, 3300, t + 20);
  f.onReading(o, 3300, t + 21);
}

void test_backoff_sequence_and_cap(void) {
  TEST_ASSERT_EQUAL_UINT32(1000, faultBackoffMs(1));
  TEST_ASSERT_EQUAL_UINT32(2000, faultBackoffMs(2));
  TEST_ASSERT_EQUAL_UINT32(4000, faultBackoffMs(3));
  TEST_ASSERT_EQUAL_UINT32(8000, faultBackoffMs(4));
  TEST_ASSERT_EQUAL_UINT32(16000, faultBackoffMs(5));
  TEST_ASSERT_EQUAL_UINT32(32000, faultBackoffMs(6));
  TEST_ASSERT_EQUAL_UINT32(60000, faultBackoffMs(7));
  TEST_ASSERT_EQUAL_UINT32(60000, faultBackoffMs(40));   // no shift overflow
}

void test_single_fault_reading_does_not_mask(void) {
  ChannelFaults f;
  f.apply(ON, 0);
  f.onReading(IND, 3300, 20);
  TEST_ASSERT_EQUAL(FaultState::Ok, f.state(IND));
  TEST_ASSERT_EQUAL_HEX16(ON, f.apply(ON, 21));
}

void test_two_fault_readings_mask(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0);
  TEST_ASSERT_EQUAL(FaultState::Masked, f.state(IND));
  TEST_ASSERT_EQUAL_HEX16(0, f.apply(ON, 22));
  TEST_ASSERT_EQUAL_UINT16(3300, f.lastFaultMv(IND));
  TEST_ASSERT_EQUAL_UINT8(1, f.faultCount(IND));
}

void test_clean_reading_resets_confirm_count(void) {
  ChannelFaults f;
  f.apply(ON, 0);
  f.onReading(IND, 3300, 20);
  f.onReading(IND, 900, 21);
  f.onReading(IND, 3300, 22);
  TEST_ASSERT_EQUAL(FaultState::Ok, f.state(IND));
}

void test_threshold_is_exclusive(void) {
  ChannelFaults f;
  f.apply(ON, 0);
  f.onReading(IND, 2800, 20);
  f.onReading(IND, 2800, 21);
  TEST_ASSERT_EQUAL(FaultState::Ok, f.state(IND));
  f.onReading(IND, 2801, 22);
  f.onReading(IND, 2801, 23);
  TEST_ASSERT_EQUAL(FaultState::Masked, f.state(IND));
}

void test_reading_inside_grace_ignored(void) {
  ChannelFaults f;
  f.apply(ON, 0);
  f.onReading(IND, 3300, 10);
  f.onReading(IND, 3300, 19);
  TEST_ASSERT_EQUAL(FaultState::Ok, f.state(IND));
  f.onReading(IND, 3300, 20);
  f.onReading(IND, 3300, 21);
  TEST_ASSERT_EQUAL(FaultState::Masked, f.state(IND));
}

void test_reading_while_driven_off_is_ignored(void) {
  ChannelFaults f;
  f.apply(ON, 0);
  f.apply(0, 30);              // flash off-edge after SEL changed, before the read
  f.onReading(IND, 3300, 40);
  f.onReading(IND, 3300, 41);
  TEST_ASSERT_EQUAL(FaultState::Ok, f.state(IND));
}

void test_masked_channel_stays_dark_under_flasher(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0);
  bool on = true;
  for (uint32_t t = 100; t <= 900; t += 250, on = !on)
    TEST_ASSERT_EQUAL_HEX16(0, f.apply(on ? ON : 0, t));
  TEST_ASSERT_EQUAL(FaultState::Masked, f.state(IND));
}

void test_other_bits_pass_through_mask(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0);
  TEST_ASSERT_EQUAL_HEX16(outMask(OUT_RR_IND, OUT_AUX_L),
                          f.apply(outMask(OUT_RL_IND, OUT_RR_IND, OUT_AUX_L), 100));
}

void test_retry_after_one_second(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0);                       // fault at 21, retry due at 1021
  TEST_ASSERT_EQUAL_UINT32(500, f.retryInMs(IND, 521));
  TEST_ASSERT_EQUAL_HEX16(0, f.apply(ON, 1020));
  TEST_ASSERT_EQUAL_HEX16(ON, f.apply(ON, 1021));
  TEST_ASSERT_EQUAL(FaultState::Retrying, f.state(IND));
  TEST_ASSERT_EQUAL_UINT32(0, f.retryInMs(IND, 1021));
}

void test_retry_waits_for_channel_to_be_wanted(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0);
  for (uint32_t t = 1021; t <= 100000; t += 1000) f.apply(0, t);
  TEST_ASSERT_EQUAL(FaultState::Retrying, f.state(IND));
  TEST_ASSERT_EQUAL_UINT8(1, f.faultCount(IND));
}

void test_retry_recovers_after_two_clean_reads(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0);
  f.apply(ON, 1021);
  f.onReading(IND, 900, 1041);
  TEST_ASSERT_EQUAL(FaultState::Retrying, f.state(IND));
  f.onReading(IND, 900, 1042);
  TEST_ASSERT_EQUAL(FaultState::Ok, f.state(IND));
  TEST_ASSERT_EQUAL_HEX16(ON, f.apply(ON, 1050));
}

// Retry k is due faultBackoffMs(k) after the fault before it; each retry fails.
static uint32_t failRetries(ChannelFaults& f, int count) {
  uint32_t fault = 21;
  for (int k = 1; k <= count; ++k) {
    const uint32_t due = fault + faultBackoffMs((uint8_t)k);
    TEST_ASSERT_EQUAL_HEX16(0, f.apply(ON, due - 1));
    confirmAt(f, IND, due);
    fault = due + 21;
  }
  return fault;
}

void test_backoff_doubles_on_failed_retries(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0);
  uint32_t fault = 21;
  for (int k = 1; k <= 4; ++k) {
    const uint32_t due = fault + faultBackoffMs((uint8_t)k);
    confirmAt(f, IND, due);
    fault = due + 21;
    TEST_ASSERT_EQUAL(FaultState::Masked, f.state(IND));
    TEST_ASSERT_EQUAL_UINT8(k + 1, f.faultCount(IND));
    TEST_ASSERT_EQUAL_UINT32(faultBackoffMs((uint8_t)(k + 1)), f.retryInMs(IND, fault));
  }
  TEST_ASSERT_EQUAL_UINT32(16000, f.retryInMs(IND, fault));
}

void test_latches_after_five_failed_retries(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0);
  const uint32_t fault = failRetries(f, 4);
  TEST_ASSERT_EQUAL(FaultState::Masked, f.state(IND));
  confirmAt(f, IND, fault + 16000);            // retry 5 fails
  TEST_ASSERT_EQUAL(FaultState::Latched, f.state(IND));
  TEST_ASSERT_EQUAL_HEX16(0, f.apply(ON, fault + 16000 + 600000));
  TEST_ASSERT_EQUAL_UINT32(0, f.retryInMs(IND, fault + 16000 + 600000));
}

void test_intermittent_short_still_latches(void) {
  // Every retry passes, but the short comes back each time within 60 s.
  ChannelFaults f;
  uint32_t t = 0;
  for (int k = 1; k <= 6; ++k) {
    confirmAt(f, IND, t);                       // confirmed at t + 21
    if (k == 6) break;
    const uint32_t due = t + 21 + faultBackoffMs((uint8_t)k);
    f.apply(ON, due);
    f.onReading(IND, 900, due + 20);
    f.onReading(IND, 900, due + 21);
    TEST_ASSERT_EQUAL(FaultState::Ok, f.state(IND));
    t = due + 1000;                             // short returns 1 s later
  }
  TEST_ASSERT_EQUAL(FaultState::Latched, f.state(IND));
}

void test_fault_count_resets_after_60s_ok(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0);                         // fault 1 at 21
  confirmAt(f, IND, 1021);                      // retry 1 fails at 1042
  TEST_ASSERT_EQUAL_UINT8(2, f.faultCount(IND));
  f.apply(ON, 3042);                            // retry 2
  f.onReading(IND, 900, 3062);
  f.onReading(IND, 900, 3063);                  // Ok from 3063
  TEST_ASSERT_EQUAL(FaultState::Ok, f.state(IND));
  f.apply(ON, 3063 + 59999);
  TEST_ASSERT_EQUAL_UINT8(2, f.faultCount(IND));
  f.apply(ON, 3063 + 60000);
  TEST_ASSERT_EQUAL_UINT8(0, f.faultCount(IND));
}

void test_two_channels_fault_independently(void) {
  ChannelFaults f;
  const uint16_t both = outMask(OUT_RL_IND, OUT_RR_IND);
  confirmAt(f, OUT_RL_IND, 0);                  // retry due 1021
  f.apply(both, 500);
  f.onReading(OUT_RR_IND, 3300, 520);
  f.onReading(OUT_RR_IND, 3300, 521);           // retry due 1521
  TEST_ASSERT_EQUAL_HEX16(outMask(OUT_RL_IND), f.apply(both, 1021));
  f.onReading(OUT_RL_IND, 900, 1041);
  f.onReading(OUT_RL_IND, 900, 1042);
  TEST_ASSERT_EQUAL(FaultState::Ok, f.state(OUT_RL_IND));
  TEST_ASSERT_EQUAL(FaultState::Masked, f.state(OUT_RR_IND));
  TEST_ASSERT_EQUAL_HEX16(both, f.apply(both, 1521));
}

void test_take_changed_reports_once(void) {
  ChannelFaults f;
  TEST_ASSERT_FALSE(f.takeChanged());
  confirmAt(f, IND, 0);
  TEST_ASSERT_TRUE(f.takeChanged());
  TEST_ASSERT_FALSE(f.takeChanged());
  TEST_ASSERT_TRUE(f.anyFault());
  f.apply(ON, 1021);
  TEST_ASSERT_TRUE(f.takeChanged());
  TEST_ASSERT_FALSE(f.takeChanged());
}

void test_retry_due_across_millis_rollover(void) {
  ChannelFaults f;
  confirmAt(f, IND, 0xFFFFFEECu);               // confirmed at 0xFFFFFF01; due 0x000002E9
  // Discriminating sample: a naive `now >= retryAt` says due here.
  TEST_ASSERT_EQUAL_HEX16(0, f.apply(ON, 0xFFFFFFF0u));
  TEST_ASSERT_EQUAL(FaultState::Masked, f.state(IND));
  TEST_ASSERT_EQUAL_UINT32(1000 - 0xEF, f.retryInMs(IND, 0xFFFFFFF0u));
  TEST_ASSERT_EQUAL_HEX16(ON, f.apply(ON, 0x000002E9u));
  TEST_ASSERT_EQUAL(FaultState::Retrying, f.state(IND));
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_backoff_sequence_and_cap);
  RUN_TEST(test_single_fault_reading_does_not_mask);
  RUN_TEST(test_two_fault_readings_mask);
  RUN_TEST(test_clean_reading_resets_confirm_count);
  RUN_TEST(test_threshold_is_exclusive);
  RUN_TEST(test_reading_inside_grace_ignored);
  RUN_TEST(test_reading_while_driven_off_is_ignored);
  RUN_TEST(test_masked_channel_stays_dark_under_flasher);
  RUN_TEST(test_other_bits_pass_through_mask);
  RUN_TEST(test_retry_after_one_second);
  RUN_TEST(test_retry_waits_for_channel_to_be_wanted);
  RUN_TEST(test_retry_recovers_after_two_clean_reads);
  RUN_TEST(test_backoff_doubles_on_failed_retries);
  RUN_TEST(test_latches_after_five_failed_retries);
  RUN_TEST(test_intermittent_short_still_latches);
  RUN_TEST(test_fault_count_resets_after_60s_ok);
  RUN_TEST(test_two_channels_fault_independently);
  RUN_TEST(test_take_changed_reports_once);
  RUN_TEST(test_retry_due_across_millis_rollover);
  return UNITY_END();
}
