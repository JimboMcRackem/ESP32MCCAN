# Aux stage: pod switch, pod PWM buffer, pod tails

**Date:** 2026-11-13. **Status:** drawn on `plan4-emarked-modules`. ERC is clean and every
`check_netlist.py` group passes.
**Approved by the user:** 2026-11-13.
**Builds on:** the redesign spec `2026-10-17-emarked-module-redesign-design.md`, using main's
copy, which holds the 2026-11-12 pod measurements in §2.2.1 and the feed arrangement in §4.1.1.
It also builds on the night-mode spec `2026-11-01-aux-night-mode-design.md`, §6.1 Branch A.

## 1. What the pods need

The bench measurements from 2026-11-12 are in redesign §2.2.1. The pod plug has four wires:

| Wire | Carries |
|---|---|
| Red | Supply. It also lights the DRL LEDs. |
| Black | Return |
| Yellow | **Corrected 2026-12-02:** a second +12 V input, separate from red inside the pod. Oxford's harness ties it to red; ours feeds both from one core, split into two wires just before the 4-way pod plug (2027-01-01; `harness.md` §2). It likely carries the main-beam current. |
| Blue | **Corrected 2026-12-02:** the PWM brightness input, 2.4 kΩ to black. About 150 Hz (measured 2026-11-15, then recorded as "yellow" by a labelling slip). Oxford drives it at ~4.2 V (DC average at full). |

**Bench, 2026-12-02 (owner):** multimeter DC volts, black lead on black, under Oxford's harness
and dial with the pod connected:

| Wire | DRL only | Full | Min |
|---|---|---|---|
| Red | 12.2 V | 11.6 V | 12.1 V |
| Yellow | 12.2 V | 11.7 V | 12.1 V |
| Blue | 0.6 V | 4.2 V | 0.9 V |

- Pod unpowered: blue to black 2.4 kΩ, both polarities, unchanged after a 5-minute run (a fixed
  pull-down). Blue is open to red and to yellow.
- Red-to-yellow continuity: beeps through Oxford's harness; **open** at the pod's own plug.
- Lead colours match across Oxford's plug, so the harness follows the pod's colours.
- Both pods at full, direct on the supply: 6.3 A at 12.3 V (3.2 A per pod, unchanged).
- Blue's readings are averages of the PWM; a scope gives its true high level.

- At worst case, each pod draws **3.2 A**: 12 V at full beam. The supply current comes in
  pulses at the PWM rate.
- Both pods run from the board's single feed (feed B until 2026-12-11), which goes to the bike's
  15 A aux 3 through a 10 A slow-blow harness fuse. **Both confirmed by the owner on 2026-12-11.**
  The logic and signal lamps now share that feed behind the board's own 3 A fuse F1 (redesign
  spec §4.1.1).

## 2. Decisions

| # | Decision | Reason |
|---|---|---|
| A1 | **U14 Infineon BTS7008-2EPA**: one dual switch for both pods. OUT0 drives pod L and OUT1 drives pod R. VS (the exposed pad) is on `VBAT_B` (`VBAT_PROT` since 2026-12-11). | Each channel handles 7.5 A nominal. The part is rated for capacitive loads. Its overload trip `IL(OVL0)` is **77–99 A** (Rev. 1.21, p.33), so the pods' input-capacitor inrush cannot trip it. Its inputs switch at 2.0 V maximum, so a 3.3 V GPIO drives them. The project already had this part's symbol, verified on 2026-09-15. |
| A2 | Inputs: `OUT_AUX_x` → 4.7 k series (R76/R77) → `IN_AUX_x`, with a 47 k pull-down (R74/R75). | This is the same pattern as the signal quads. A driven input sits at 3.0 V, and the input is low at reset. |
| A3 | DEN and DSEL are pulled down (R78/R79). IS has only RSENSE R80 (1.2 k). | No GPIO is free for pod diagnosis. **Changed from what was proposed:** the proposal had a DNP link from IS to `SNS_C`. It was dropped because DEN has no control line, and borrowing `DIAG_EN_Q` would put IS and U13's CS on `SNS_C` at the same time. Pod lamp-out needs a pin first. |
| A4 | **U15 Nexperia 74AHCT2G126DC** (VSSOP-8, SOT765-1), powered from `+5V`. `AUX_PWM` (GPIO 13) drives both A inputs and has a 47 k pull-down (R81). Each **active-high enable** is that pod's `OUT_AUX_x`. | The PWM goes through one shared LEDC channel, as the firmware already does. The pod's own power-on signal gates its yellow line, so yellow is never driven into an unpowered pod. This closes the earlier back-feed concern with no extra GPIO. The TTL inputs (VIH 2.0 V) accept 3.3 V. Pinout verified against Nexperia Rev. 9. Only the AHCT part works here: the TSSOP-8 "DP" is AHC, with CMOS input levels. |
| A5 | Pod PWM chain: Y → 330 Ω (R82/R83) → clamp node → 220 Ω 1206 (R84/R85) → wire. The clamp node has a BZT52C5V6 to GND (D26/D27) and a 100 k pull-down (R86/R87). | If yellow shorts to 12 V, the Zener takes 29 mA and the 1206 takes 0.19 W. The 330 Ω keeps the buffer's output clamp current within its 20 mA `IOK` limit, even with `+5V` off: (6 − 0.6) V / 330 Ω = 16 mA. (It was 100 Ω, changed on 2026-11-13 after the datasheet was read.) The PWM idles low. **Checked 2026-12-02:** into the pod's 2.4 kΩ input, 550 Ω in series gives 5 V × 2.4 k / 2.95 k ≈ 4.07 V high at 1.7 mA, against Oxford's ~4.2 V. Values kept. The clamp also covers the old mis-wire (pod yellow, 12 V, on pad 3). |
| A6 | Supply parts on `VBAT_B` (`VBAT_PROT` since 2026-12-11): C67 is 100 nF 100 V; C68 is 220 µF 63 V aluminium (10×10.5). Each output has a 10 nF 100 V capacitor (C69/C70). All of them return to `GND_B` (`GND_IN` since 2026-12-11). | These carry the 150 Hz pulse current. They are 63 V or more because the SMBJ24A clamped at 50.6 V; since 2026-12-11 only the SMBJ18A (29.2 V) is on this rail, so they have more margin. |
| A7 | **Superseded 2026-12-28 by the pod trunk:** one 5-core 1.0 mm² cable (6.3 mm OD) for both pods, one core per net: J10.1 red `POD_L_P`, J10.2 white `GND_IN` (the shared return), J10.3 green `POD_L_PWM`, J11.1 yellow `POD_R_P`, J11.2 brown `POD_R_PWM`; `hardware/docs/harness.md` §2. Was: Pod tails **J10/J11**: soldered 4-core tails (`SolderWire-1sqmm_1x04_P5.4mm`, relief). Pin 1 is red **and yellow, spliced at the plug** (`POD_x_P`), 2 is black (`GND_B`, `GND_IN` since 2026-12-11), 3 is **blue** (`POD_x_PWM`, renamed from `YEL_x` 2026-12-02), 4 is **not connected**. | This follows the D5 tail convention. 1.0 mm² copes with 3.2 A. Make the splice a crimp or solder + heatshrink, no tap connectors. |
| A8 | `GND_B` leaves the power_input sheet as the pods' return. U14's own GND pin goes to `GND`. **Since 2026-12-11** the return is `GND_IN`, the single feed's return, joined to it on the connector side of L2. | Pod current stays on the feed's return, while the logic levels are referenced to the MCU's ground. |
| A9 | GPIO 13 (module pad 16) changes from `LED_STAT` to `AUX_PWM`. D5 and R27 are deleted. | The user approved this on 2026-11-12. There is no status LED any more. |
| A10 | ~~**R100 changes from 5.6 mΩ to 33 mΩ**, which sets feed A's limit at 1.36–1.67 A.~~ **Withdrawn 2026-12-11:** feed A, its LTC4380 eFuse and R100 are gone with the single feed. The logic branch is protected by F1, a 3 A slow-blow (Littelfuse 0452003.MRL; 4 A 0452004.MRL until 2026-12-25), between `VBAT_PROT` and L2. | The single feed carries pods and logic together (redesign spec §4.1.1). F1 protects L2 (5 A) and the branch copper; a pod fault is held by U14. |
| A11 | Q13 (SQJ461EP, 16 mΩ) stays as the reverse-polarity FET. **Since 2026-12-11 Q14, a second SQJ461EP, is in parallel with it**, with the shared gate network D24/R108. | The single feed carries 7.5 A worst case, about 3.75 A and 0.36 W per FET hot (0.23 W at 16 mΩ cold) (it was 0.66 W for Q13 alone at 6.4 A). The layout gives both copper. |
| A12 | U13's CH3 is released from `AUX_MODE` and is now spare. | `AUX_MODE` was superseded on 2026-11-12. |

## 3. Still open

These come from the bench measurements (redesign §9.1):
- ~~Yellow input threshold and current~~ / ~~Blue's role~~: **closed 2026-12-02.** Blue is the PWM
  input (2.4 kΩ); yellow is +12 V spliced to red. R82–R85 kept; J10.4/J11.4 stayed not connected (pad 4 removed with the pod trunk, 2026-12-28).
- **Pod inrush** (`docs/bench/2026-11-13-pod-inrush-procedure.md`): this confirms A1. It also
  sizes how much C68 has to carry.

## 4. Verification

- **Generators:** `symlib.py`, `gen_power_input.py`, `gen_mcu_can.py`, `gen_outputs.py` and
  `gen_root.py` were run. A second run of each produces byte-identical output.
- **ERC** (`kicad-cli` 10.0.2): 0 violations.
- **`check_netlist.py`:** all seven groups pass. The `outputs` group now checks the whole aux
  stage: enables, series and pull-down resistors, the U14 pins, the PWM clamp chain, and that
  `AUX_PWM` has a pull-down. The `harness` group checks J10/J11 (the pod trunk since 2026-12-28).
- **Mutation check:** swapping U15's two enables fails the `outputs` group with 4 findings.
- **Netlist read by hand:** `AUX_PWM`, `OUT_AUX_x`, `IN_AUX_x`, `POD_x_P`, `POD_x_PWM` (was `YEL_x`), the clamp
  nodes, `VBAT_B` and `GND_B` all hold exactly the intended pins. (Those two are `VBAT_PROT` and
  `GND_IN` since 2026-12-11; `check_netlist.py`'s `feed` group checks them.)
