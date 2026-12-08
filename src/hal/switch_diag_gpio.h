#pragma once
#include "hal/iswitch_diag.h"

// DIAG_EN, DIAG_SEL0/1 as GPIO outputs and SNS_A/B/C on ADC1 at 11 dB.
// readMv uses the eFuse-calibrated analogReadMilliVolts. A fault reads
// ~3.0-3.3 V, near the 11 dB range's top, which is fine: the decision is a
// threshold at 2.8 V, not a measurement.
class SwitchDiagGpio : public ISwitchDiag {
public:
  SwitchDiagGpio(int en, int sel0, int sel1, int snsA, int snsB, int snsC);
  // DIAG_EN and both SELs driven LOW as outputs, SNS pins set to 11 dB.
  void begin();
  void setEnable(bool on) override;
  void select(uint8_t sel) override;
  uint16_t readMv(uint8_t line) override;
private:
  int en_, sel0_, sel1_;
  int sns_[3];
};
