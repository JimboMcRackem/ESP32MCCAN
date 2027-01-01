# Bring-Up Procedure

**Board:** the plan4 board, 140 × 100 mm, 8 layers, fully assembled by JLCPCB (README "Board
status"). **Rewritten 2026-11-15** against `output/netlist.net`, the redesign spec
(`docs/superpowers/specs/2026-10-17-emarked-module-redesign-design.md`), the aux-stage spec
(`2026-11-13-aux-stage-design.md`) and `harness.md`. The earlier version described the retired
plan3 board (RGB MOSFETs, analog mux, 24 V boost, Denali pods) and is in git history.
**Revised 2026-12-11 for the single feed** (redesign spec §4.1.1): feed A, its LTC4380 and the
net tie NT1 are gone; stages 1, 2, 4, 5 and 8 changed.

Work the stages **in order**. A failed stage stops the process: do not move on with an
unexplained result. Every expected value is written down before the board exists. Fill in
"Measured" at the bench; a number written first is what stops "close enough" afterwards.

## What this board is

- **One feed** (J1), on the bike's 15 A aux 3 behind a 10 A slow-blow harness fuse (both
  owner-confirmed 2026-12-11). The parallel P-FETs Q13/Q14 block reverse polarity and the SMBJ18A
  D25 clamps surge; that node is `VBAT_PROT`. The two Oxford pods run straight from it through U14.
  The logic and the ten signal lamps take it through **F1 (3 A slow-blow)**, the common-mode
  choke L2 and the pi filter L1 to `VBAT`. There is no eFuse. The feed's return and the pod
  returns are `GND_IN`; it meets the logic `GND` only through L2's second winding.
- **Two rails.** `+3V3_ALW` (U1, always on, from `VLOGIC_IN` = `VBAT` through Schottky D3) and
  `+5V` (U2, enabled by `EN_5V` on GPIO4, 100 k pull-down R19). `+5V` feeds the CAN
  transceiver and the pod PWM buffers.
- **Ten signal outputs** on three TPS4HC120A quad switches (U11–U13; U13 has two spare channels).
  Each channel limits at **0.5 A** (R62–R64, 43.2 k) and latches off after a thermal fault until its
  input toggles. Each chip's current-sense line reaches the ADC (`SNS_A/B/C` on GPIO 34/36/39),
  but the firmware holds `DIAG_EN` low and does not read them yet.
- **Two pod outputs** on U14, a BTS7008-2EPA dual switch on `VBAT_PROT`. Each pod's brightness
  input (its **blue** wire) is a 5 V, 150 Hz PWM from GPIO13 through U15/U16 (74AHCT1G126), enabled only while that
  pod's output is on.
- **CAN is listen-only in hardware.** The TJA1042's TXD is pulled up by R24 and no GPIO reaches it.
  The 120 Ω terminator R26 is not fitted.
- **Fail-safe defaults.** Every switch input has a 47 k pull-down, `DIAG_EN` and `EN_5V` pull down,
  and `CAN_STB` pulls up (transceiver in standby). A blank or resetting MCU lights nothing.
- **No sleep current to measure.** The feed is ignition-switched and the bus is dead when the bike
  is off (spec §6, item 2), so the board is unpowered when parked. Ignition sense was deleted.

**Test pads:** TP1 `VBAT`, TP2 `VBAT_PROT`, TP3 `GND_IN`, TP4 `+3V3_ALW`, TP5 `+5V`, TP6 `GND`,
TP7 `AUX_PWM`, TP8/TP9 `POD_L_PWM`/`POD_R_PWM`, TP10/TP11 `POD_L_P`/`POD_R_P`, TP12–TP14 `SNS_A`–`SNS_C`,
TP15/TP16 `CANH`/`CANL`, TP17–TP26 the ten lamp outputs (`FL_DRL` … `RR_BRK`), TP27 `VLOGIC_IN`,
TP28 `EN_5V`, TP29 `CAN_RXD`. Each label is on the silkscreen. (TP30 went with the single feed.)

Measure every rail against TP6 (`GND`) unless the row says otherwise.

---

## Stage 0: Before ordering, and on arrival

| Check | Expected | Measured | Pass |
|---|---|---|---|
| **Before ordering:** current of each EL360 function (running light, indicator, brake) at 14.4 V on the bench, steady and peak | **DONE 2026-12-08:** at ~12.3 V all on 0.17 A, indicator 0.12 A, brake 0.03 A; **at 14.4 V the indicator peaks at 0.19 A** (it is sequential and climbs as it lights). That is the 56.2 k band's minimum, so R62–R64 went **back to 43.2 k (0.5 A)**. See `part-selection.md`, "ILIM back to 43.2 k" | 0.19 A peak at 14.4 V | Decided |
| JLCPCB placement preview: every row of `output/jlcpcb/rotation-review.txt` (30 parts) | Pin 1 and polarity match the assembly drawing (`fabrication.md` §8) | | |
| On arrival, under a loupe: D25 (SMB clamp), D3, D24, D26/D27 | Cathode bands as on `assembly.pdf` | | |
| F1 fitted (Nano2 fuse, 0452003.MRL, 3 A) | Continuity across it, < 0.1 Ω | | |
| J2 and L2 fitted (THT); R26 not fitted | As stated | | |
| Resistance `VBAT` (TP1) to `GND`, unpowered | Not a short (> 1 kΩ once the capacitors charge from the meter) | | |
| Resistance `VBAT_PROT` (TP2) to `GND_IN` (TP3), and `+3V3_ALW` / `+5V` to `GND` | Not a short | | |

## Stage 1: Feed only, blank module, no pods

The WROOM module arrives unflashed, so this stage proves the passive safe state with no firmware.
No pods or loads. Set the bench supply on J1 to 12.0 V, **current limit 200 mA**.

| Check | Expected | Measured | Pass |
|---|---|---|---|
| Feed current, steady | Record. Tens of mA: the module's ROM boot loop plus U1, plus U14 standby | | |
| `VBAT_PROT` (TP2) to `GND_IN` (TP3) | Supply minus a few mV (Q13/Q14 on) | | |
| `VBAT` (TP1) | Supply minus the drop across Q13/Q14, F1 and L2 (well under 0.1 V) | | |
| `VLOGIC_IN` (TP27) | `VBAT` minus one Schottky drop (~0.2–0.4 V) | | |
| `+3V3_ALW` (TP4) | 3.30 V ± 3 % | | |
| `EN_5V` (TP28) | 0 V (R19 pull-down) | | |
| `+5V` (TP5) | 0 V: U2 is disabled until firmware enables it | | |
| `GND_IN` (TP3) to `GND` (TP6) | ~0 mV (joined through L2's return winding) | | |
| All ten lamp outputs (TP17–TP26) | 0 V | | |
| `POD_L_P`, `POD_R_P` (TP10/TP11) | 0 V: U14 inputs pulled down | | |
| `SNS_A`–`SNS_C` (TP12–TP14) | ~0 V | | |
| `AUX_PWM`, `POD_L_PWM`, `POD_R_PWM` (TP7–TP9) | 0 V | | |
| GPIO12 at R36 | 0 V (strap pull-down: 3.3 V flash) | | |
| Supply at 10.5 V, then 14.4 V | `+3V3_ALW` stays 3.30 V ± 3 % | | |

## Stage 2: Reverse polarity (bench test 1 of 3)

The single feed's only reverse-polarity protection is Q13/Q14. This is the one reversal there is
now: the harness, J1, wired backwards.

| Check | Expected | Measured | Pass |
|---|---|---|---|
| **Reverse J1**, supply 12 V, limit 100 mA, 10 s | No current beyond leakage (< 1 mA), no heat at Q13/Q14 or D25 | | |
| Same, limit raised to 5 A, 10 s | Still no current: Q13/Q14 hold it off; D25 does not conduct (it would draw the full limit) | | |
| Correct the polarity | The board runs as in Stage 1; F1 intact | | |

## Stage 3: Flash and first boot

| Check | Expected | Measured | Pass |
|---|---|---|---|
| Flash over J2 with the MCCAN programmer board (or a plain USB-UART adapter with its DTR and RTS **swapped**: adapter DTR → J2.6, adapter RTS → J2.5) | Succeeds with **no manual BOOT hold** (DTR/RTS auto-reset pair Q2/Q3) | | |
| J2 cable | MCCAN programmer only. J2 is 3V3 GND TX RX DTR RTS, **not** the FTDI order (a generic FTDI cable puts GND on 3V3 and 5 V on TXD0) | | |
| Module identifies as 8 MB flash | 8 MB | | |
| After boot: `EN_5V` (TP28) | 3.3 V (firmware drives GPIO4 high) | | |
| After boot: `+5V` (TP5) | 5.0 V ± 3 % | | |
| GPIO12 (`AUX_PWM_R`, R36) with the firmware running and CAN started | ~0 V with the right pod off; the pod's 150 Hz PWM at U16.2 with it on; CAN frames still received; a reset while the pod is on still boots (GPIO12 low at reset) | | |
| `SNS_A`–`SNS_C` | ~0 V (firmware holds `DIAG_EN` low) | | |
| All lamp outputs and pod outputs, no CAN connected | 0 V: a dead bus is "everything off" (spec §6, item 2) | | |
| Press SW2 (EN) and watch TP17–TP26 on a scope | No output pulses high during reset or boot | | |
| WiFi access point and web app | Reachable; the Status screen loads | | |
| Feed current with firmware running, WiFi up, no loads | Record (logic budget ≈ 0.1 A) | | |

The DTR/RTS pair exists because the dev board's auto-reset was unreliable. If this stage needs a
manual BOOT hold, re-check the auto-reset circuit: that is a regression, not a quirk.

**J2's `DTR`/`RTS` are named for the transistor pair, not for an adapter.** Q2 (EN) has its
emitter on `DTR`, the reverse of Espressif's dev-board circuit. esptool's reset step drives an
adapter's DTR *pin* high and RTS *pin* low (the modem lines are active low), so a straight
adapter pulses IO0 when esptool means to reset, and flashing fails without the buttons. The
programmer board (`hardware/programmer/`) crosses the pair on its own copper; any other adapter
needs adapter DTR → J2.6 and adapter RTS → J2.5.

## Stage 4: Signal outputs into dummy loads

Load each of the ten lamp tails with a **150 Ω, 2 W** resistor to its return (≈ 80 mA at 12 V).
Use the web app's **test mode** to walk the outputs one at a time.

| Check | Expected | Measured | Pass |
|---|---|---|---|
| Each output, one at a time | Only that tail goes to `VBAT`; every other stays at 0 V | | |
| Output-to-tail mapping | Front trunk: J3 1 `FL_DRL`, 2 `FL_IND`, 3 `FR_DRL`, 4 `FR_IND`; J12 return (2.0 mm²). Rear trunk: J4 1 `RL_DRL`, 2 `RL_IND`, 3 `RL_BRK`; J5 1 `RR_DRL`, 2 `RR_IND`, 3 `RR_BRK`; J13 return (2.0 mm²). Also check J12 and J13 to `GND` (< 1 Ω) | | |
| All ten on: feed current | Record. Under 1.0 A, well below F1's 3 A | | |
| Feed current at switch-on (scope, all ten commanded on together) | Record the peak. Far below what F1 (3 A slow-blow) would notice | | |
| `SNS_x` with `DIAG_EN` low | ~0 V; diagnostics are off by design | | |
| **Short one lamp output to its return, all others on** | The board keeps running (WiFi stays up, no reboot), only the shorted channel goes dark, F1 does not open | | |
| Remove the short and toggle that output | It recovers: version A latches off until its input toggles | | |

Each channel limits at 0.5 A, so on top of the ≈ 1 A normal load, up to three shorted outputs stay under F1's 3 A (four would reach it, and a slow-blow at 100 % still holds for hours). (Until
2026-12-11 two shorts at once could trip feed A's eFuse and reset the board.)

## Stage 5: Pods

First with dummy loads, then with the real pods. Raise the supply limit to 10 A. Two of the three
single-feed bench tests are here: inrush with the logic running, and a pod short plus a partial
overload.

| Check | Expected | Measured | Pass |
|---|---|---|---|
| `POD_L_P` / `POD_R_P` with a 4.7 Ω, 50 W load (≈ 2.6 A) | Output follows its command; `VBAT_PROT` minus under 0.1 V | | |
| `POD_L_PWM` / `POD_R_PWM` (TP8/TP9) while that pod is **off** | 0 V: the buffer is disabled and R86/R87 hold it low | | |
| `POD_x_PWM` while that pod is **on**, pod connected | PWM at **150 Hz ± 5 %**, duty as commanded (night Low default 15 %); high level ≈ **4.1 V** into the pod's 2.4 kΩ input (≈ 5 V unloaded) | | |
| `AUX_PWM` (TP7, left pod) and `AUX_PWM_R` (GPIO12, right pod; no test pad, probe U16.2) | 3.3 V PWM at 150 Hz, each at its own pod's duty | | |
| Real pod inrush (`docs/bench/2026-11-13-pod-inrush-procedure.md`, with U14 switching) | U14 does not trip (overload trip 77–99 A); record the peak | | |
| Pod PWM input (blue), loaded | High ≈ 4.07 V (5 V × 2.4 k / 2.95 k), ≈ 1.7 mA. Main LEDs follow the duty | | |
| Both pods at full beam: feed current | ≈ 6.4 A for the pods (3.2 A per pod, measured 2026-11-12) plus the logic and any lamps; under 7.5 A | | |
| Pod yellow | Fed by the leg's split red (its own cavity), so it reads `POD_x_P`, the same as pod red | | |
| Pod trunk (2026-12-28) | J10.1 `POD_L_P`, J10.2 `GND_IN` (< 1 Ω to J1.2), J10.3 `POD_L_PWM`, J11.1 `POD_R_P`, J11.2 `POD_R_PWM`. Every tail's silk label matches `docs/wiring-guide.md`. (J10.2 to `GND` reads the L2 winding, a few mΩ: check J10.2 to J1.2 instead). On the harness: the white return continuous from J10.2 to both pods' black; the pod PWM bench check at the real trunk length (harness.md §2) | | |

**Bench test 2 of 3: pod inrush with the logic running.** The pods' surge now lands on the same
feed as the logic. The firmware already staggers the pods' start (PR #20: DRL first, then the main
beam ramps); this test confirms the stagger holds the logic up. Supply the board from a 12 V
battery (or a supply that will not current-limit below 30 A) through the **10 A slow-blow**, as
in the harness. Scope `VBAT` (TP1) and `+3V3_ALW` (TP4), triggered on the pod command.

| Check | Expected | Measured | Pass |
|---|---|---|---|
| Both real pods commanded on together, firmware running, WiFi up, ten lamps on | No reset, WiFi stays up; `+3V3_ALW` stays 3.30 V ± 3 % throughout; record `VBAT`'s minimum | | |
| Same, at 10.5 V | As above | | |
| 20 on/off cycles | Neither fuse opens; no reset | | |

**Bench test 3 of 3: pod short and a partial overload.** A hard short is what U14's overload trip
(77–99 A) is for; a partial overload of 15–30 A sits below that trip and above the 10 A harness
fuse, and is the case nothing on the board is sized for. Same battery and 10 A slow-blow. Run each
on one pod output with the other pod and the lamps on. Keep the run short and stand clear: this
is a fault test.

| Check | Expected | Measured | Pass |
|---|---|---|---|
| **Hard short** on `POD_L_P` to `GND_IN` | U14 shuts that channel off; the other pod, the lamps and the logic keep running; F1 and the harness fuse intact | | |
| **Partial overload, 15–30 A** on `POD_L_P` (e.g. 0.5 Ω, then 0.8 Ω, rated for the pulse) | Record what acts first and when: U14 (limit or thermal shutdown) or the 10 A slow-blow. **F1 must not open** (it is not in the pod path). If the harness fuse opens first, the whole board goes down: record the time and report it | | |
| After each fault, clear it and re-command the pod | It runs again (or after a power cycle if U14 latched); record which | | |

## Stage 6: CAN on the bench

Use a bench CAN tool at **500 kbps** on J8, with the tool's own 120 Ω termination fitted (R26 is
not).

| Check | Expected | Measured | Pass |
|---|---|---|---|
| `CAN_STB` with firmware running | 0 V (normal mode; R25 pulls it up only when undriven) | | |
| Frames from the tool | Decoded; the web app's CAN discovery shows them | | |
| **Two-node bus: the tool and the board only** | The tool reports **ACK errors**: the board never drives the bus, not even an ACK bit. This is the proof that firmware cannot transmit | | |
| `CANH`/`CANL` (TP15/TP16), bus idle | ~2.5 V each | | |
| Stop the tool | Every output goes dark within ~0.5 s (CAN stale, `kStaleMs`) | | |
| Mapped indicator bit toggling | The matching `*_IND` outputs flash in phase with the bit (`flashSource` = auto) | | |

## Stage 7: Soak

All ten lamp channels on dummy loads and both pods at full beam, 30 min, the board in its box with
the lid on.

| Check | Expected | Measured | Pass |
|---|---|---|---|
| Q13 and Q14 temperature rise above ambient | Record. Predicted ≈ 23 K each (0.36 W × 65 °C/W at 3.75 A each, `enclosure.md` §9); at 85 °C ambient that is ≈ 108 °C | | |
| U14 temperature rise | Record. Predicted ≈ 10 K | | |
| U1 temperature rise | Record. Predicted under 18 K | | |
| No output drops out, no reset | None | | |

## Stage 8: On the bike

| Check | Expected | Measured | Pass |
|---|---|---|---|
| The feed with the bike off | **0 V**: the feed is ignition-switched, so the board is unpowered when parked. If it stays live, stop: the board would drain the battery (it has no sleep mode in use) | | |
| Bus bit rate | 500 kbps; frames decode | | |
| Cold boot to lights-on, from ignition-on | Record. Topology A pays a full boot every ride | | |
| Ignition on and off 20 times | No fuse trip, board boots every time | | |
| Installation self-test (test mode) | Every corner and function lights where expected (`harness.md` §3) | | |
| Feed current on a night ride, both pods at full beam | Record, against the 7.5 A worst case and the 10 A slow-blow harness fuse | | |
| Box temperature after a long ride on a warm day | Record, against the 85 °C design ambient | | |
| Harness fuse fitted | The 10 A slow-blow on aux 3 (15 A circuit; both owner-confirmed 2026-12-11, `harness.md` §4) | | |

---

## Open questions to close during bring-up

Bring-up is the first point live bus access exists, so resolve these against the real vehicle:

1. The Run bit at `0x102`: not yet identified.
2. The day/night bit: exists but is unidentified.
3. "Back" at `0x400` bit 16: confirm what it actually drives.
4. Brake OR-logic: confirm front OR rear.
5. The canonical bit-numbering convention (byte order and bit order within a frame).
6. The duplicate "Run" entries (bit 14 vs bit 11).
7. Whether the Experia has a key-on-but-not-ready state, and what Run reads in it (spec §6).
