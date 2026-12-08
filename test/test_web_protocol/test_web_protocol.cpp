#include <unity.h>
#include "domain/web_protocol.h"
#include "domain/config_json.h"
#include "domain/config.h"
#include "domain/can_state.h"
#include "domain/wifi_settings.h"
#include "domain/channel_faults.h"
#include <ArduinoJson.h>
#include <cstring>
#include <cstdio>

void setUp(void) {}
void tearDown(void) {}

void test_get_config_requests_send(void) {
  ProtocolAction a = handleRequest("{\"type\":\"get_config\"}");
  TEST_ASSERT_TRUE(a.sendConfig);
  TEST_ASSERT_FALSE(a.applyConfig);
  TEST_ASSERT_TRUE(a.error.empty());
}

void test_set_config_applies_and_parses(void) {
  // Build a valid config doc and wrap it in a set_config envelope.
  Config c = defaultConfig();
  c.blinkPeriodMs = 500;
  std::string body = configToJson(c);
  std::string req = std::string("{\"type\":\"set_config\",\"config\":") + body + "}";

  ProtocolAction a = handleRequest(req);
  TEST_ASSERT_TRUE(a.applyConfig);
  TEST_ASSERT_TRUE(a.error.empty());
  TEST_ASSERT_EQUAL_UINT32(500, a.cfgOut.blinkPeriodMs);
}

void test_set_config_missing_body_is_error(void) {
  ProtocolAction a = handleRequest("{\"type\":\"set_config\"}");
  TEST_ASSERT_FALSE(a.applyConfig);
  TEST_ASSERT_FALSE(a.error.empty());
}

void test_malformed_json_is_error(void) {
  ProtocolAction a = handleRequest("not json");
  TEST_ASSERT_FALSE(a.error.empty());
}

void test_unknown_type_is_error(void) {
  ProtocolAction a = handleRequest("{\"type\":\"bogus\"}");
  TEST_ASSERT_FALSE(a.error.empty());
}

void test_discovery_enable_and_disable(void) {
  ProtocolAction on = handleRequest("{\"type\":\"discovery\",\"enable\":true}");
  TEST_ASSERT_TRUE(on.setDiscovery);
  TEST_ASSERT_TRUE(on.discoveryOut);

  ProtocolAction off = handleRequest("{\"type\":\"discovery\",\"enable\":false}");
  TEST_ASSERT_TRUE(off.setDiscovery);
  TEST_ASSERT_FALSE(off.discoveryOut);
}

void test_config_message_round_trips(void) {
  Config c = defaultConfig();
  c.nightHoldMs = 1234;
  c.auxLowDuty = 33;
  std::string msg = configMessage(c);

  // Envelope has type=config; nested config re-parses to the same value.
  JsonDocument doc;
  TEST_ASSERT_TRUE(deserializeJson(doc, msg) == DeserializationError::Ok);
  TEST_ASSERT_EQUAL_STRING("config", doc["type"].as<const char*>());

  std::string inner;
  serializeJson(doc["config"], inner);
  bool ok = false;
  Config back = configFromJson(inner, ok);
  TEST_ASSERT_TRUE(ok);
  TEST_ASSERT_EQUAL_UINT32(1234, back.nightHoldMs);
  TEST_ASSERT_EQUAL_UINT8(33, back.auxLowDuty);
}

void test_frames_message_serializes_ids_and_bytes(void) {
  CanFrameSnapshot fr[2];
  fr[0].id = 0x102; for (int i = 0; i < 8; ++i) fr[0].data[i] = 0; fr[0].data[0] = 0xAB;
  fr[1].id = 0x400; for (int i = 0; i < 8; ++i) fr[1].data[i] = 0; fr[1].data[7] = 0x0F;

  std::string msg = framesMessage(fr, 2, LogicalState{});
  JsonDocument doc;
  TEST_ASSERT_TRUE(deserializeJson(doc, msg) == DeserializationError::Ok);
  TEST_ASSERT_EQUAL_STRING("frames", doc["type"].as<const char*>());
  JsonArray arr = doc["frames"].as<JsonArray>();
  TEST_ASSERT_EQUAL_INT(2, arr.size());
  TEST_ASSERT_EQUAL_UINT32(0x102, arr[0]["id"].as<uint32_t>());
  TEST_ASSERT_EQUAL_UINT8(0xAB, arr[0]["data"][0].as<uint8_t>());
  TEST_ASSERT_EQUAL_UINT8(0x0F, arr[1]["data"][7].as<uint8_t>());
}

void test_frames_carry_signals(void) {
  CanFrameSnapshot fr[1];
  fr[0].id = 0x102; for (int i = 0; i < 8; ++i) fr[0].data[i] = 0;
  LogicalState live;
  live.leanDeg = -23.5f; live.leanValid = true;
  std::string msg = framesMessage(fr, 1, live);
  JsonDocument doc;
  TEST_ASSERT_TRUE(deserializeJson(doc, msg) == DeserializationError::Ok);
  JsonObject sig = doc["signals"];
  TEST_ASSERT_FALSE(sig.isNull());
  TEST_ASSERT_FLOAT_WITHIN(1e-3f, -23.5f, sig["lean"].as<float>());
  TEST_ASSERT_TRUE(sig["leanValid"].as<bool>());
  TEST_ASSERT_FALSE(sig["speedValid"].as<bool>());
  TEST_ASSERT_FLOAT_WITHIN(1e-3f, 0.0f, sig["speed"].as<float>());
}

void test_error_message_shape(void) {
  std::string msg = errorMessage("boom");
  JsonDocument doc;
  TEST_ASSERT_TRUE(deserializeJson(doc, msg) == DeserializationError::Ok);
  TEST_ASSERT_EQUAL_STRING("error", doc["type"].as<const char*>());
  TEST_ASSERT_EQUAL_STRING("boom", doc["message"].as<const char*>());
}

void test_test_off_is_accepted(void) {
  ProtocolAction a = handleRequest("{\"type\":\"test\",\"mode\":\"off\"}");
  TEST_ASSERT_TRUE(a.setTest);
  TEST_ASSERT_TRUE(a.error.empty());
  TEST_ASSERT_TRUE(a.testOut.kind == TestKind::Off);
}

void test_test_scenario_resolves_the_preset(void) {
  ProtocolAction a = handleRequest(
      "{\"type\":\"test\",\"mode\":\"scenario\",\"scenario\":\"hazards\"}");
  TEST_ASSERT_TRUE(a.setTest);
  TEST_ASSERT_TRUE(a.error.empty());
  TEST_ASSERT_TRUE(a.testOut.kind == TestKind::Scenario);
  TEST_ASSERT_TRUE(a.testOut.scenario.leftInd);
  TEST_ASSERT_TRUE(a.testOut.scenario.rightInd);
}

void test_unknown_scenario_is_an_error(void) {
  ProtocolAction a = handleRequest(
      "{\"type\":\"test\",\"mode\":\"scenario\",\"scenario\":\"disco\"}");
  TEST_ASSERT_FALSE(a.setTest);
  TEST_ASSERT_FALSE(a.error.empty());
}

// NOTE: the zones wire format moved from 4 rgb corner triples to a 12-bit
// output mask when OutputIntent's shape changed underneath TestMode::zones.
// The old corner-triple tests that lived here are gone because that shape no
// longer exists; full mask-format coverage (and the protocol version bump)
// belongs to the task that finishes the wire protocol rework.

void test_zones_request_parses_a_twelve_bit_mask() {
  const unsigned want = (unsigned)outMask(OUT_RL_BRK, OUT_AUX_L);
  char buf[128];
  snprintf(buf, sizeof buf,
           "{\"type\":\"test\",\"mode\":\"zones\",\"zones\":%u}", want);
  ProtocolAction a = handleRequest(buf);
  TEST_ASSERT_TRUE(a.setTest);
  TEST_ASSERT_TRUE(a.error.empty());
  TEST_ASSERT_EQUAL_INT((int)TestKind::Zones, (int)a.testOut.kind);
  TEST_ASSERT_EQUAL_UINT16((uint16_t)want, a.testOut.zones.on);
}

void test_zones_request_rejects_bits_above_the_output_count() {
  ProtocolAction a = handleRequest(
    "{\"type\":\"test\",\"mode\":\"zones\",\"zones\":65535}");
  TEST_ASSERT_FALSE(a.error.empty());   // must not silently truncate
}

void test_test_state_message_reports_the_zone_mask() {
  TestMode t;
  t.kind = TestKind::Zones;
  t.zones.on = outMask(OUT_FR_IND);
  char want[64];
  snprintf(want, sizeof want, "\"zones\":%u", (unsigned)outMask(OUT_FR_IND));
  const std::string m = testStateMessage(t, defaultConfig(), 0);
  TEST_ASSERT_NOT_NULL(strstr(m.c_str(), want));
}

void test_zones_request_rejects_a_missing_zones_field() {
  // No "zones" key at all: must error, not default to mask 0 and report
  // success for a request that never said what to energise.
  ProtocolAction a = handleRequest("{\"type\":\"test\",\"mode\":\"zones\"}");
  TEST_ASSERT_FALSE(a.setTest);
  TEST_ASSERT_FALSE(a.error.empty());
}

void test_config_message_carries_the_night_settings() {
  const std::string m = configMessage(defaultConfig());
  TEST_ASSERT_NOT_NULL(strstr(m.c_str(), "\"nightHoldMs\":800"));
  TEST_ASSERT_NOT_NULL(strstr(m.c_str(), "\"auxOffOnIndicateHighBeam\":false"));
  TEST_ASSERT_NOT_NULL(strstr(m.c_str(), "\"auxLowDuty\":15"));
  TEST_ASSERT_NOT_NULL(strstr(m.c_str(), "\"auxFullDuty\":100"));
}

void test_protocol_version_is_nine() {
  TEST_ASSERT_EQUAL_INT(9, kProtocolVersion);
}

void test_set_wifi_password_valid() {
  ProtocolAction a = handleRequest("{\"type\":\"set_wifi_password\",\"password\":\"newpass99\"}");
  TEST_ASSERT_TRUE(a.setWifiPassword);
  TEST_ASSERT_EQUAL_STRING("newpass99", a.wifiPasswordOut.c_str());
  TEST_ASSERT_TRUE(a.error.empty());
}

void test_set_wifi_password_short_refused() {
  ProtocolAction a = handleRequest("{\"type\":\"set_wifi_password\",\"password\":\"short\"}");
  TEST_ASSERT_FALSE(a.setWifiPassword);
  TEST_ASSERT_EQUAL_STRING(passwordCheckText(PasswordCheck::TooShort), a.error.c_str());
}

void test_set_wifi_password_missing_field() {
  ProtocolAction a = handleRequest("{\"type\":\"set_wifi_password\"}");
  TEST_ASSERT_FALSE(a.setWifiPassword);
  TEST_ASSERT_FALSE(a.error.empty());
  ProtocolAction b = handleRequest("{\"type\":\"set_wifi_password\",\"password\":12345678}");
  TEST_ASSERT_FALSE(b.setWifiPassword);
  TEST_ASSERT_EQUAL_STRING(passwordCheckText(PasswordCheck::TooShort), b.error.c_str());
}

void test_device_info_message() {
  DeviceInfo d{"1.0.0", 1u, "MCCAN-3F2A", true};
  JsonDocument doc;
  TEST_ASSERT_TRUE(deserializeJson(doc, deviceInfoMessage(d)) == DeserializationError::Ok);
  TEST_ASSERT_EQUAL_STRING("device_info", doc["type"].as<const char*>());
  TEST_ASSERT_EQUAL_INT(9, doc["protocolVersion"].as<int>());
  TEST_ASSERT_EQUAL_STRING("1.0.0", doc["version"].as<const char*>());
  TEST_ASSERT_EQUAL_UINT32(1u, doc["build"].as<uint32_t>());
  TEST_ASSERT_EQUAL_STRING("MCCAN-3F2A", doc["ssid"].as<const char*>());
  TEST_ASSERT_TRUE(doc["defaultPassword"].as<bool>());
}

void test_config_message_carries_flash_source_and_no_colours() {
  Config c = defaultConfig();
  c.flashSource = FlashSource::Follow;
  const std::string m = configMessage(c);
  TEST_ASSERT_NOT_NULL(strstr(m.c_str(), "\"flashSource\":\"follow\""));
  TEST_ASSERT_NULL(strstr(m.c_str(), "colors"));
  TEST_ASSERT_NULL(strstr(m.c_str(), "denali"));
}

void test_test_rejects_an_unknown_mode(void) {
  ProtocolAction a = handleRequest("{\"type\":\"test\",\"mode\":\"strobe\"}");
  TEST_ASSERT_FALSE(a.setTest);
  TEST_ASSERT_FALSE(a.error.empty());
}

void test_config_message_carries_the_protocol_version(void) {
  std::string msg = configMessage(defaultConfig());
  JsonDocument doc;
  TEST_ASSERT_TRUE(deserializeJson(doc, msg) == DeserializationError::Ok);
  TEST_ASSERT_EQUAL_INT(kProtocolVersion, doc["protocolVersion"].as<int>());
  TEST_ASSERT_EQUAL_INT(9, kProtocolVersion);
}

void test_test_state_message_shape(void) {
  Config cfg = defaultConfig();
  TestMode t;
  t.kind = TestKind::Zones;
  t.startedMs = 1000;

  JsonDocument doc;
  std::string msg = testStateMessage(t, cfg, 1000 + 11000);
  TEST_ASSERT_TRUE(deserializeJson(doc, msg) == DeserializationError::Ok);
  TEST_ASSERT_EQUAL_STRING("test_state", doc["type"].as<const char*>());
  TEST_ASSERT_TRUE(doc["active"].as<bool>());
  TEST_ASSERT_EQUAL_STRING("zones", doc["kind"].as<const char*>());
  TEST_ASSERT_EQUAL_UINT32(cfg.testMaxMs - 11000, doc["remainingMs"].as<uint32_t>());
}

void test_test_state_message_when_off(void) {
  Config cfg = defaultConfig();
  TestMode t;                                   // Off
  JsonDocument doc;
  std::string msg = testStateMessage(t, cfg, 500000);
  TEST_ASSERT_TRUE(deserializeJson(doc, msg) == DeserializationError::Ok);
  TEST_ASSERT_FALSE(doc["active"].as<bool>());
  TEST_ASSERT_EQUAL_STRING("off", doc["kind"].as<const char*>());
  TEST_ASSERT_EQUAL_UINT32(0, doc["remainingMs"].as<uint32_t>());
}

void test_test_state_remaining_clamps_at_zero(void) {
  Config cfg = defaultConfig();
  TestMode t;
  t.kind = TestKind::Scenario;
  t.startedMs = 0;
  JsonDocument doc;
  std::string msg = testStateMessage(t, cfg, cfg.testMaxMs + 5000);
  TEST_ASSERT_TRUE(deserializeJson(doc, msg) == DeserializationError::Ok);
  TEST_ASSERT_EQUAL_UINT32(0, doc["remainingMs"].as<uint32_t>());
}

// Drive `o` on at t and confirm a fault at t + 21 (see test_channel_faults).
static void faultAt(ChannelFaults& f, OutputIndex o, uint32_t t) {
  f.apply(outMask(o), t);
  f.onReading(o, 3300, t + 20);
  f.onReading(o, 3300, t + 21);
}

void test_faults_message_empty(void) {
  ChannelFaults f;
  JsonDocument doc;
  TEST_ASSERT_TRUE(deserializeJson(doc, faultsMessage(f, 0)) == DeserializationError::Ok);
  TEST_ASSERT_EQUAL_STRING("faults", doc["type"].as<const char*>());
  TEST_ASSERT_TRUE(doc["channels"].is<JsonArray>());
  TEST_ASSERT_EQUAL_UINT32(0, doc["channels"].as<JsonArray>().size());
}

void test_faults_message_masked_has_countdown(void) {
  ChannelFaults f;
  faultAt(f, OUT_RL_IND, 0);                  // retry due at 1021
  JsonDocument doc;
  deserializeJson(doc, faultsMessage(f, 521));  // 500 ms left -> rounds up to 1 s
  JsonArray ch = doc["channels"].as<JsonArray>();
  TEST_ASSERT_EQUAL_UINT32(1, ch.size());
  TEST_ASSERT_EQUAL_INT(5, ch[0]["index"].as<int>());
  TEST_ASSERT_EQUAL_STRING("masked", ch[0]["state"].as<const char*>());
  TEST_ASSERT_EQUAL_INT(1, ch[0]["retryInS"].as<int>());
  faultAt(f, OUT_RL_IND, 1021);               // retry 1 fails at 1042, due 3042
  deserializeJson(doc, faultsMessage(f, 1042));
  TEST_ASSERT_EQUAL_INT(2, doc["channels"][0]["retryInS"].as<int>());
  deserializeJson(doc, faultsMessage(f, 1043));
  TEST_ASSERT_EQUAL_INT(2, doc["channels"][0]["retryInS"].as<int>());  // 1999 ms -> 2
}

void test_faults_message_latched_and_retrying(void) {
  ChannelFaults f;
  faultAt(f, OUT_FL_IND, 0);
  f.apply(0, 1021);                           // FL_IND now retrying
  uint32_t t = 2000;
  for (int k = 1; k <= 6; ++k) {              // RR_IND: six faults -> latched
    faultAt(f, OUT_RR_IND, t);
    t += 21 + faultBackoffMs((uint8_t)k);
  }
  JsonDocument doc;
  deserializeJson(doc, faultsMessage(f, t));
  JsonArray ch = doc["channels"].as<JsonArray>();
  TEST_ASSERT_EQUAL_UINT32(2, ch.size());
  TEST_ASSERT_EQUAL_INT(OUT_FL_IND, ch[0]["index"].as<int>());
  TEST_ASSERT_EQUAL_STRING("retrying", ch[0]["state"].as<const char*>());
  TEST_ASSERT_FALSE(ch[0]["retryInS"].is<int>());
  TEST_ASSERT_EQUAL_INT(OUT_RR_IND, ch[1]["index"].as<int>());
  TEST_ASSERT_EQUAL_STRING("latched", ch[1]["state"].as<const char*>());
  TEST_ASSERT_FALSE(ch[1]["retryInS"].is<int>());
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_faults_message_empty);
  RUN_TEST(test_faults_message_masked_has_countdown);
  RUN_TEST(test_faults_message_latched_and_retrying);
  RUN_TEST(test_get_config_requests_send);
  RUN_TEST(test_set_config_applies_and_parses);
  RUN_TEST(test_set_config_missing_body_is_error);
  RUN_TEST(test_malformed_json_is_error);
  RUN_TEST(test_unknown_type_is_error);
  RUN_TEST(test_discovery_enable_and_disable);
  RUN_TEST(test_config_message_round_trips);
  RUN_TEST(test_frames_message_serializes_ids_and_bytes);
  RUN_TEST(test_error_message_shape);
  RUN_TEST(test_test_off_is_accepted);
  RUN_TEST(test_test_scenario_resolves_the_preset);
  RUN_TEST(test_unknown_scenario_is_an_error);
  RUN_TEST(test_zones_request_parses_a_twelve_bit_mask);
  RUN_TEST(test_zones_request_rejects_bits_above_the_output_count);
  RUN_TEST(test_zones_request_rejects_a_missing_zones_field);
  RUN_TEST(test_test_state_message_reports_the_zone_mask);
  RUN_TEST(test_test_rejects_an_unknown_mode);
  RUN_TEST(test_config_message_carries_the_protocol_version);
  RUN_TEST(test_protocol_version_is_nine);
  RUN_TEST(test_config_message_carries_the_night_settings);
  RUN_TEST(test_set_wifi_password_valid);
  RUN_TEST(test_set_wifi_password_short_refused);
  RUN_TEST(test_set_wifi_password_missing_field);
  RUN_TEST(test_device_info_message);
  RUN_TEST(test_config_message_carries_flash_source_and_no_colours);
  RUN_TEST(test_test_state_message_shape);
  RUN_TEST(test_test_state_message_when_off);
  RUN_TEST(test_test_state_remaining_clamps_at_zero);
  RUN_TEST(test_frames_carry_signals);
  return UNITY_END();
}
