#pragma once
#include "domain/config.h"
#include "domain/can_state.h"
#include "domain/test_mode.h"
#include "domain/channel_faults.h"
#include <cstdint>
#include <string>

// Bumped whenever a message shape changes incompatibly. The app is now
// embedded in the firmware, so the two normally ship together and a mismatch
// only shows for a stale cached page; the app compares this and refuses
// rather than half-working. Version 1 did not send the field, so a missing
// value reads as 1. Version 3 removed the colour and denali blocks entirely
// and changed `zones` from four per-corner colour triples to a single 12-bit
// output mask. Version 4 added set_wifi_password and device_info. Version 5
// renamed spotHoldMs to nightHoldMs and added auxDarkenOnIndicate. Version 6
// added auxLowDuty and auxFullDuty. Version 7 replaced auxDarkenOnIndicate
// with auxOffOnIndicateHighBeam (the indicating pod is always off at Low).
// Version 8 added the speed and lean number signals (maps.speed, maps.lean),
// the high-beam-by-speed and cornering settings, and `signals` on `frames`.
// Version 9 added the outbound `faults` message (shorted signal channels).
constexpr int kProtocolVersion = 9;

// Wire-name asymmetry, deliberate and load-bearing: an INBOUND test request
// names its mode in "mode" (read at web_protocol.cpp:47), while the OUTBOUND
// test_state names the same concept in "kind" (written at :131). Both sides
// are in step with the app today; renaming either is a wire break for no
// functional gain, so leave them. Separately, "zones" (the key),
// TestKind::Zones and TestMode::zones all now mean one 12-bit output mask --
// the name predates the per-corner colour triples it used to carry.

struct DeviceInfo {
  std::string version;
  uint32_t    build;
  std::string ssid;
  bool        defaultPassword;
};

struct ProtocolAction {
  bool        sendConfig   = false;
  bool        applyConfig  = false;
  bool        setDiscovery = false;
  bool        discoveryOut = false;
  bool        setTest      = false;
  bool        setWifiPassword = false;
  std::string wifiPasswordOut;
  Config      cfgOut;
  TestMode    testOut;
  std::string error;
};

// Parse one inbound WebSocket text message into an action. Never throws.
ProtocolAction handleRequest(const std::string& json);

// Outbound message builders.
std::string configMessage(const Config& c);
// `live` supplies the decoded speed and lean for the Mapping tab's readout.
std::string framesMessage(const CanFrameSnapshot* frames, int count,
                          const LogicalState& live);
std::string deviceInfoMessage(const DeviceInfo& d);
std::string errorMessage(const std::string& msg);
std::string testStateMessage(const TestMode& t, const Config& cfg, uint32_t nowMs);
// Every output not Ok, in index order:
// {"type":"faults","channels":[{"index":5,"state":"masked","retryInS":8},
//                              {"index":8,"state":"latched"}]}
// retryInS (whole seconds, rounded up) only for "masked"; "retrying" and
// "latched" carry none. `channels` is [] when everything is Ok.
std::string faultsMessage(const ChannelFaults& f, uint32_t nowMs);
