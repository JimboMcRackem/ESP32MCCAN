#pragma once
#include <cstdint>
#include "domain/channel_faults.h"
#include "domain/outputs.h"
#include "hal/iswitch_diag.h"

// Steps the shared DIAG_SEL lines through the four channels of every signal
// switch and hands each SNS reading to ChannelFaults. One select reads all
// three chips at once, so a full sweep is four steps.
//
// The SNS path's RC (4.7 k + 5.11 k, 10 nF: tau 98 us) needs >= 600 us after
// any DIAG_SEL or DIAG_EN change; kDiagSettleUs keeps a margin over that.

constexpr uint32_t kDiagSettleUs = 1000;
constexpr uint8_t  kSenseLines = 3;
constexpr uint8_t  kSenseSels = 4;

// [select][line] -> the output on that switch channel; OUT_COUNT = spare.
// hardware/scripts/gen_outputs.py CHIPS: U11 -> SNS_A, U12 -> SNS_B, U13 -> SNS_C.
extern const OutputIndex kSenseMap[kSenseSels][kSenseLines];

// The ten outputs on U11-U13 (every output but the pods).
constexpr uint16_t kSensedOutputs = (uint16_t)(((1u << OUT_COUNT) - 1u) &
                                               ~outMask(OUT_AUX_L, OUT_AUX_R));

// Diagnostics run while CAN is live, and also whenever a sensed output is
// driven with CAN stale (test mode lights outputs without a bus). Only a
// stale bus with every sensed output dark drops DIAG_EN, so the chips idle in
// low-power mode with no open-load pull-ups on the lamps.
bool diagWanted(bool canLive, const ChannelFaults& faults);

class DiagScan {
public:
  // Call often (every loop pass). `enabled` false drives DIAG_EN low and reads
  // nothing; going true raises DIAG_EN, selects CH1 and waits to settle.
  void service(ISwitchDiag& hw, ChannelFaults& faults, bool enabled,
               uint32_t nowUs, uint32_t nowMs);

private:
  enum class En : uint8_t { Unknown, Off, On };
  En       en_ = En::Unknown;
  uint8_t  sel_ = 0;
  uint32_t stampUs_ = 0;
};
