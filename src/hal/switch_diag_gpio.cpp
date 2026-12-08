#include "hal/switch_diag_gpio.h"
#include <Arduino.h>

SwitchDiagGpio::SwitchDiagGpio(int en, int sel0, int sel1, int snsA, int snsB, int snsC)
  : en_(en), sel0_(sel0), sel1_(sel1), sns_{snsA, snsB, snsC} {}

void SwitchDiagGpio::begin() {
  pinMode(en_, OUTPUT);
  digitalWrite(en_, LOW);       // GPIO 2 strap: low, and diagnostics off until DiagScan raises it
  pinMode(sel0_, OUTPUT);
  digitalWrite(sel0_, LOW);
  pinMode(sel1_, OUTPUT);
  digitalWrite(sel1_, LOW);
  for (int pin : sns_) analogSetPinAttenuation(pin, ADC_11db);
}

void SwitchDiagGpio::setEnable(bool on) { digitalWrite(en_, on ? HIGH : LOW); }

void SwitchDiagGpio::select(uint8_t sel) {
  if (sel > 3) return;
  digitalWrite(sel0_, (sel & 1) ? HIGH : LOW);
  digitalWrite(sel1_, (sel & 2) ? HIGH : LOW);
}

uint16_t SwitchDiagGpio::readMv(uint8_t line) {
  if (line >= 3) return 0;
  return (uint16_t)analogReadMilliVolts(sns_[line]);
}
