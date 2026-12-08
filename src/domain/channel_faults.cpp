#include "domain/channel_faults.h"

uint32_t faultBackoffMs(uint8_t retry) {
  if (retry < 1) retry = 1;
  if (retry > 7) return kFaultBackoffCapMs;       // 1000 << 6 already exceeds the cap
  const uint32_t ms = 1000u << (retry - 1);
  return ms > kFaultBackoffCapMs ? kFaultBackoffCapMs : ms;
}

static bool reached(uint32_t now, uint32_t at) {
  return (int32_t)(now - at) >= 0;                // wrap-safe
}

uint16_t ChannelFaults::apply(uint16_t wanted, uint32_t nowMs) {
  uint16_t mask = 0;
  for (uint8_t i = 0; i < OUT_COUNT; ++i) {
    Channel& c = ch_[i];
    if (c.state == FaultState::Masked && reached(nowMs, c.retryAt)) {
      c.state = FaultState::Retrying;
      changed_ = true;
    }
    if (c.state == FaultState::Ok && c.faults > 0 &&
        nowMs - c.okSince >= kFaultCleanResetMs) {
      c.faults = 0;
    }
    if (c.state == FaultState::Masked || c.state == FaultState::Latched)
      mask |= (uint16_t)(1u << i);
  }
  const uint16_t driven = (uint16_t)(wanted & ~mask);
  const uint16_t rising = (uint16_t)(driven & ~driven_);
  for (uint8_t i = 0; i < OUT_COUNT; ++i) {
    if (rising & (1u << i)) {
      ch_[i].onSince = nowMs;
      ch_[i].faultReads = 0;
      ch_[i].cleanReads = 0;
    }
  }
  driven_ = driven;
  return driven;
}

void ChannelFaults::onReading(OutputIndex out, uint16_t mV, uint32_t nowMs) {
  if (out >= OUT_COUNT) return;
  if (!(driven_ & (1u << out))) return;
  Channel& c = ch_[out];
  if (nowMs - c.onSince < kFaultGraceMs) return;
  if (mV > kFaultThresholdMv) {
    c.cleanReads = 0;
    if (++c.faultReads >= kFaultConfirmReads) confirmFault(out, mV, nowMs);
  } else {
    c.faultReads = 0;
    if (c.state == FaultState::Retrying && ++c.cleanReads >= kFaultConfirmReads) {
      c.state = FaultState::Ok;
      c.okSince = nowMs;
      c.cleanReads = 0;
      changed_ = true;
    }
  }
}

void ChannelFaults::confirmFault(uint8_t i, uint16_t mV, uint32_t nowMs) {
  Channel& c = ch_[i];
  c.faultReads = 0;
  c.cleanReads = 0;
  c.lastFaultMv = mV;
  if (c.faults < 255) ++c.faults;
  if (c.faults > kFaultMaxRetries) {
    c.state = FaultState::Latched;
  } else {
    c.state = FaultState::Masked;
    c.retryAt = nowMs + faultBackoffMs(c.faults);
  }
  // Forced off from here: clear the driven bit so no further reading counts
  // until the channel is driven on again.
  driven_ = (uint16_t)(driven_ & ~(1u << i));
  changed_ = true;
}

FaultState ChannelFaults::state(OutputIndex out) const {
  return out < OUT_COUNT ? ch_[out].state : FaultState::Ok;
}

uint32_t ChannelFaults::retryInMs(OutputIndex out, uint32_t nowMs) const {
  if (out >= OUT_COUNT || ch_[out].state != FaultState::Masked) return 0;
  const int32_t left = (int32_t)(ch_[out].retryAt - nowMs);
  return left > 0 ? (uint32_t)left : 0u;
}

uint8_t ChannelFaults::faultCount(OutputIndex out) const {
  return out < OUT_COUNT ? ch_[out].faults : 0;
}

uint16_t ChannelFaults::lastFaultMv(OutputIndex out) const {
  return out < OUT_COUNT ? ch_[out].lastFaultMv : 0;
}

bool ChannelFaults::anyFault() const {
  for (const Channel& c : ch_)
    if (c.state != FaultState::Ok) return true;
  return false;
}

bool ChannelFaults::takeChanged() {
  const bool was = changed_;
  changed_ = false;
  return was;
}
