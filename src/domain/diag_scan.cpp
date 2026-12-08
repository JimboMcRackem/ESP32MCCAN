#include "domain/diag_scan.h"

const OutputIndex kSenseMap[kSenseSels][kSenseLines] = {
  //  SNS_A (U11)   SNS_B (U12)   SNS_C (U13)
  {OUT_FL_DRL,   OUT_FR_DRL,   OUT_RL_BRK},   // CH1
  {OUT_FL_IND,   OUT_FR_IND,   OUT_RR_BRK},   // CH2
  {OUT_RL_DRL,   OUT_RR_DRL,   OUT_COUNT},    // CH3 (U13 spare)
  {OUT_RL_IND,   OUT_RR_IND,   OUT_COUNT},    // CH4 (U13 spare)
};

bool diagWanted(bool canLive, const ChannelFaults& faults) {
  return canLive || (faults.driven() & kSensedOutputs) != 0;
}

void DiagScan::service(ISwitchDiag& hw, ChannelFaults& faults, bool enabled,
                       uint32_t nowUs, uint32_t nowMs) {
  if (!enabled) {
    if (en_ != En::Off) {
      hw.setEnable(false);
      en_ = En::Off;
    }
    return;
  }
  if (en_ != En::On) {
    hw.setEnable(true);
    sel_ = 0;
    hw.select(sel_);
    stampUs_ = nowUs;
    en_ = En::On;
    return;
  }
  if (nowUs - stampUs_ < kDiagSettleUs) return;     // unsigned: wrap-safe
  for (uint8_t line = 0; line < kSenseLines; ++line) {
    const uint16_t mV = hw.readMv(line);
    const OutputIndex out = kSenseMap[sel_][line];
    if (out != OUT_COUNT) faults.onReading(out, mV, nowMs);
  }
  sel_ = (uint8_t)((sel_ + 1) % kSenseSels);
  hw.select(sel_);
  stampUs_ = nowUs;
}
