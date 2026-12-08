#pragma once
#include <cstdint>
#include "domain/outputs.h"

// Shorted-channel handling for the TPS4HC120 signal switches (spec 6.3; design
// docs/superpowers/specs/2026-12-08-switch-fault-handling-design.md).
//
// Pure state machine. It sees the word the lighting logic wants, returns the
// word to drive with faulted channels forced off, and takes SNS readings in
// millivolts. A reading counts only if its channel is driven on right now and
// has been for kFaultGraceMs, so a lamp's turn-on surge and a flasher's
// off-phase are never judged. Nothing upstream can override the mask.
//
//   Ok --2 fault reads--> Masked --backoff--> Retrying --2 clean reads--> Ok
//                            ^                   |
//                            +----2 fault reads--+--(6th fault)--> Latched
//
// Every confirmed fault counts, whether it came from Retrying or from Ok, so
// an intermittent short that passes each retry and comes back still latches.
// The count clears after kFaultCleanResetMs continuously Ok. Latched lasts
// until power cycle.

enum class FaultState : uint8_t { Ok, Masked, Retrying, Latched };

constexpr uint16_t kFaultThresholdMv  = 2800;   // TPS4HC120 VSNSFH ~3.0-3.3 V here; 0.19 A lamp = 0.93 V
constexpr uint32_t kFaultGraceMs      = 20;
constexpr uint8_t  kFaultConfirmReads = 2;
constexpr uint8_t  kFaultMaxRetries   = 5;      // the 6th confirmed fault latches
constexpr uint32_t kFaultBackoffCapMs = 60000;
constexpr uint32_t kFaultCleanResetMs = 60000;

// Wait before retry `retry` (1-based): 1, 2, 4, 8, 16, 32 s, then 60 s.
uint32_t faultBackoffMs(uint8_t retry);

class ChannelFaults {
public:
  // Moves due Masked channels to Retrying, clears fault counts after 60 s Ok,
  // records the driven word, and returns `wanted` with Masked/Latched cleared.
  uint16_t apply(uint16_t wanted, uint32_t nowMs);
  void onReading(OutputIndex out, uint16_t mV, uint32_t nowMs);

  FaultState state(OutputIndex out) const;
  uint32_t   retryInMs(OutputIndex out, uint32_t nowMs) const;  // 0 unless Masked
  uint8_t    faultCount(OutputIndex out) const;   // confirmed faults since the last clean minute
  uint16_t   lastFaultMv(OutputIndex out) const;
  bool       anyFault() const;
  bool       takeChanged();                       // true once after any state change
  uint16_t   driven() const { return driven_; }   // the word last returned by apply()

private:
  struct Channel {
    FaultState state = FaultState::Ok;
    uint8_t  faults = 0;
    uint8_t  faultReads = 0;
    uint8_t  cleanReads = 0;
    uint16_t lastFaultMv = 0;
    uint32_t onSince = 0;
    uint32_t retryAt = 0;
    uint32_t okSince = 0;
  };
  void confirmFault(uint8_t i, uint16_t mV, uint32_t nowMs);

  Channel  ch_[OUT_COUNT];
  uint16_t driven_ = 0;
  bool     changed_ = false;
};
