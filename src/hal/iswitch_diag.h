#pragma once
#include <cstdint>

// The signal switches' shared diagnostic lines (TPS4HC120 U11-U13): DIAG_EN,
// DIAG_SEL1:SEL0, and one SNS line per chip. Implementations must ignore an
// out-of-range select or line rather than fault (a bad line reads 0 mV).
class ISwitchDiag {
public:
  virtual ~ISwitchDiag() = default;
  virtual void setEnable(bool on) = 0;        // DIAG_EN
  virtual void select(uint8_t sel) = 0;       // 0..3 = CH1..CH4 on every chip
  virtual uint16_t readMv(uint8_t line) = 0;  // 0 = SNS_A (U11), 1 = SNS_B (U12), 2 = SNS_C (U13)
};
