"""Footprint assignment for every symbol in the project.  Task 8, step 0.

The generators call `fp(ref)` when emitting each symbol's Footprint property, so the
assignment lives here in one auditable place rather than being scattered across four
sheet generators.  Nothing else in the project chooses a footprint.

Three rules govern the choices below:

1. **Signal passives are 0603.**  Small enough to be dense, large enough to hand-rework,
   and the standard for the rest of the board.
2. **A passive gets a larger package for a REASON, and the reason is written next to it.**
   Either it carries current, or it stands off a voltage that forces a bigger part, or a
   fault condition puts power into it.  A package chosen "to be safe" with no stated
   reason is just wasted area.
3. **Nothing gets a footprint that has not been checked to exist.**  `verify_fpmap.py`
   resolves every string here against the KiCad libraries and the project library, and
   checks that the pad count matches the symbol's pin count.

The voltage rule for the front end is worth restating because it is not obvious from the
schematic: **the SMBJ24A's 8/20 us clamping voltage is 50.6 V** (`smbj.pdf`, see
part-selection.md "Correction 2").  Every part on the raw feed -- FEED_P, FEED_FUSED,
VBAT_F, VBAT_PROT, VBAT, VLOGIC_IN -- must survive that, not the 38.9 V figure the
distributor summaries quote.  That is why the bulk ceramics there are 1206/1210 rather
than 0805: a 63 V part in 0805 either does not exist at these values or derates so hard
under DC bias that it is not the capacitance the design assumes.
"""

import re

import quadpins

# ---------------------------------------------------------------- stock libraries
R_0603 = "Resistor_SMD:R_0603_1608Metric"
R_1206 = "Resistor_SMD:R_1206_3216Metric"
R_2512 = "Resistor_SMD:R_2512_6332Metric"
C_0603 = "Capacitor_SMD:C_0603_1608Metric"
C_0805 = "Capacitor_SMD:C_0805_2012Metric"
C_1206 = "Capacitor_SMD:C_1206_3216Metric"
C_1210 = "Capacitor_SMD:C_1210_3225Metric"

# ---------------------------------------------------------------- resistors
# Default 0603.  Overrides, each with its reason:
R_OVERRIDE = {
    # R2/R3 are the 0 ohm links that bypass the two windings of the input common-mode
    # choke L2.  They are DNP -- the choke is the populated option (review finding F2) --
    # but if anyone ever fits them for the tied-ground prototype build they carry the
    # ENTIRE 7.0 A night load.  A 0603 link is rated around 1 A.  2512 or nothing.
    "R2": R_2512,
    "R3": R_2512,
}
# ---------------------------------------------------------------- capacitors
# Default 0603.  Overrides:
C_OVERRIDE = {
    # C3: 220 uF bulk on VBAT.  Must be a 63 V part -- see the module docstring.  An
    # aluminium electrolytic V-chip can; 10 x 10.5 mm is the smallest that holds
    # 220 uF at 63 V.
    "C3": "Capacitor_SMD:CP_Elec_10x10.5",
}
# Ceramics on the raw feed.  These see the TVS clamp, so they are 63 V+ parts and sized
# by what that actually costs in package:
for _r in ("C2", "C5", "C7", "C13"):              # 100 nF -- 0805 covers 100 nF at 100 V
    C_OVERRIDE[_r] = C_0805
for _r in ("C4", "C6", "C12"):                     # 1-2.2 uF at 63 V does not fit 0805
    C_OVERRIDE[_r] = C_1206
# C41-C43: C_VS, one 100 nF per signal quad (U11-U13) on VBAT -- the raw feed behind the
# LTC4380, so it sees the SMBJ24A's 50.6 V clamp: a 100 V part (quadpins.C_VS), and 0805 is
# where 100 nF at 100 V fits, same reasoning as C2/C5/C7.  C44-C46 (10 nF on the 3.3 V SNS_x
# lines) and every other passive on the outputs sheet are 0603 signal parts: no entry.
for _r in ("C41", "C42", "C43"):
    C_OVERRIDE[_r] = C_0805
# C66: 100 nF on VBAT_PROT, beside D25 -- same reasoning as C2/C5/C7: a 100 V part, and 0805 is
# where 100 nF at 100 V fits.
C_OVERRIDE["C66"] = C_0805
# R108 (100 k, GATE_RP pull-down) is a signal passive on a gate node: 0603 default, no entry.

# ---------------------------------------------------------------- everything else
EXPLICIT = {
    # --- diodes
    "D3":  "Diode_SMD:D_SMA",                  # 40 V Schottky, logic-rail OR
    "D6":  "Package_TO_SOT_SMD:SOT-23",        # PESD2CANFD24LT-Q, SOT23: 1 K1, 2 K2, 3 CC
    # --- transistors
    "Q2":  "Package_TO_SOT_SMD:SOT-23",        # MMBT3904
    "Q3":  "Package_TO_SOT_SMD:SOT-23",
    # --- integrated circuits
    # LM5164 DDA = 8-pin SO PowerPAD.  The datasheet's mechanical drawing gives the
    # thermal pad as 3.4 x 2.8 mm; KiCad has no exact match, and EP2.62x3.51 is the
    # closest by area (9.20 mm2 against 9.52).  FLAGGED: draw an exact DDA land pattern
    # before fabrication -- this is a thermally critical part and the EP is its heatsink.
    "U1":  "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.62x3.51mm",
    "U2":  "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.62x3.51mm",
    "U5":  "RF_Module:ESP32-WROOM-32E",        # ships with KiCad; 18.0 x 25.5 mm
    "U6":  "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",   # TJA1042T/3
    # --- magnetics
    "L1":  "Inductor_SMD:L_Vishay_IHLP-4040",       # IHLP-4040DZ-01, 1.5 uH
    "L2":  "mccan:Wurth_WE-CMBNC_7448031002",       # vendor footprint, pads verified
    # MDA7030-220M (KOHER), 22 uH, Isat 3 A, 150 mOhm: XAL7070-223ME had no JLCPCB stock
    # (2026-11-13).  Type-3 ripple injection (part-selection.md, Defect 1) does not depend on L's
    # DCR; Isat 3 A clears the LM5164's 1 A switch limit.
    "L4":  "Inductor_SMD:L_KOHERelec_MDA7030",
    "L5":  "Inductor_SMD:L_KOHERelec_MDA7030",
    # --- connectors and switches
    "J2":  "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",  # internal prog

    # ---- Wire entries.  RESOLVED 2026-09-19: TE Superseal is a WIRE-TO-WIRE series and
    # has no panel-mount board-side housing, so the seven "panel connectors" these used to
    # be could never have been built.  The board side is now soldered wire tails; the
    # Superseal joints live out on the harness and the cables enter through cable glands.
    # That is also why these sat in BLOCKED for the whole of Task 8 step 0 -- the footprint
    # was unassignable because the part class was wrong, not because a datasheet was missing.
    #
    # _Relief variants: the footprint carries a second, unplated hole per conductor so the
    # wire can be threaded back through it.  That is the board-level strain relief, and it
    # is what keeps a pulled cable from lifting a pad.  It is not optional here -- nothing
    # else mechanically restrains these wires.
    #
    # Hole sizes are chosen by the LARGEST conductor in each cable, so mixed-gauge tails
    # still seat.
    # Phase A (plan4, D5): J1 is the feed (single since 2026-12-11; J9, the second feed, is gone);
    # the lamp tails J3/J12 (front trunk) and J4/J5/J13 (rear trunk) are below.
    "J1":  "Connector_Wire:SolderWire-1.5sqmm_1x02_P6mm_D1.7mm_OD3mm_Relief",     # the feed: FEED_P, GND_IN
    # Lamp trunks (2026-12-26): 7-core trailer cable, 6 x 1.0 + 1 x 2.0 mm2.  1.0 mm2 cores on
    # KiCad's 1 mm2 holes, each trunk's 2.0 mm2 return core on its own 2 mm2 tail -- both with the
    # relief loop shortened (gen_fp_tails.py) so the pads stay off the In3 logic feed at y 101.
    "J3":  "mccan:MCCAN_SolderWire-1sqmm_1x04_P5.4mm_D1.4mm_OD2.7mm_Relief12.6mm",   # front: FL/FR DRL+IND
    "J12": "mccan:MCCAN_SolderWire-2sqmm_1x01_D2mm_OD3.9mm_Relief12mm",            # front return, 2.0 mm2
    "J4":  "mccan:MCCAN_SolderWire-1sqmm_1x03_P5.4mm_D1.4mm_OD2.7mm_Relief12.6mm",   # rear 1: RL DRL/IND/BRK
    "J5":  "mccan:MCCAN_SolderWire-1sqmm_1x03_P5.4mm_D1.4mm_OD2.7mm_Relief12.6mm",   # rear 2: RR DRL/IND/BRK
    "J13": "mccan:MCCAN_SolderWire-2sqmm_1x01_D2mm_OD3.9mm_Relief12mm",            # rear return, 2.0 mm2
    "J8":  "Connector_Wire:SolderWire-0.5sqmm_1x02_P4.6mm_D0.9mm_OD2.1mm_Relief", # CAN twisted pair

    # L6: drawn 2026-09-19 from the RECOMMENDED LAND PATTERN figure of
    # cmf_automotive_signal_act45b_en.pdf, read as vector geometry rather than as a text
    # dump.  The four bare numerals in the text (1.6 / 3.4 / 3.2 / 5.9) carry no axis, so
    # they were tied back to the drawn pad rectangles: all four pads 21.77 x 14.51 pdf
    # units, and the scale comes out at 16.125-16.129 u/mm on all four dimensions
    # independently, which is what makes the reading safe rather than plausible.
    #   pads 1.35 x 0.90 mm, centres (+-2.275, +-1.25); column gap 3.2 / overall 5.9;
    #   row gap 1.6 / overall 3.4.  Pin 1 top-left, 4 top-right, 2 bottom-left, 3 bottom-right.
    "L6":  "mccan:TDK_ACT45B",
    # XKB TS-1187A-B-A-B (JLCPCB basic part): EVQPUJ02K had no stock (2026-11-13).
    "SW1": "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A",   # BOOT
    "SW2": "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A",   # EN/RESET

    # --- plan4 phase A.  The three signal-output quads (TPS4HC120A-Q1, DGQ HVSSOP-28, from
    # 2026-11-13): footprint generated from TI's land pattern by gen_fp_dgq28.py.
    "U11": quadpins.FOOTPRINT,                 # quad A (left)
    "U12": quadpins.FOOTPRINT,                 # quad B (right)
    "U13": quadpins.FOOTPRINT,                 # quad C (brake)
    # --- the feed's reverse-polarity circuit (D6; the single feed since 2026-12-11)
    "Q13": "Package_SO:PowerPAK_SO-8L_Single",     # SQJ461EP, same package plan3's Q1 used
    "Q14": "Package_SO:PowerPAK_SO-8L_Single",     # SQJ461EP, parallel with Q13 (Task 6 tally)
    "D24": "Diode_SMD:D_SOD-123",              # MMSZ5245B 15 V zener, Q13 gate clamp
    "D25": "Diode_SMD:D_SMB",                  # SMBJ18A on VBAT_PROT -- DO-214AA (SMB) per smbj.pdf
    # F1: logic-branch fuse (2026-12-11), Littelfuse 0452003.MRL (3 A since 2026-12-25), Nano2 452 Slo-Blo.  The 451/452/453
    # series share one body (6.1 x 2.69 mm) and land pattern, which KiCad ships as below.
    "F1":  "Fuse:Fuse_Littelfuse-NANO2-451_453",
}
# ---- aux stage, 2026-11-13 (docs/superpowers/specs/2026-11-13-aux-stage-design.md)
EXPLICIT.update({
    # BTS7008-2EPA: KiCad's PG-TSDSO-14-22 is the former name of PG-TSDSO-14 (see symlib.py);
    # pad 15 is the exposed pad = VS.
    "U14": "Package_SO:Infineon_PG-TSDSO-14-22",
    # 74AHCT1G126GV (one per pod, 2026-11-13): Nexperia SOT753 = SOT-23-5, pins 1 OE, 2 A,
    # 3 GND, 4 Y, 5 VCC (Rev. 1.0 Table 2).  Not the GW (SOT-353).
    "U15": "Package_TO_SOT_SMD:SOT-23-5",
    "U16": "Package_TO_SOT_SMD:SOT-23-5",
    "D26": "Diode_SMD:D_SOD-123",                   # BZT52C5V6, yellow clamp, pod L
    "D27": "Diode_SMD:D_SOD-123",                   # BZT52C5V6, yellow clamp, pod R
    # Pod trunk (2026-12-28, 5-core 1.0 mm2): J10 1x03 (left +12 V, shared return, left PWM) and
    # J11 1x02 (right +12 V, right PWM), stock relief: pads on the y 100.8 row as before.
    "J10": "Connector_Wire:SolderWire-1sqmm_1x03_P5.4mm_D1.4mm_OD2.7mm_Relief",
    "J11": "Connector_Wire:SolderWire-1sqmm_1x02_P5.4mm_D1.4mm_OD2.7mm_Relief",
})
# R84/R85: the wire-side yellow series resistors.  A yellow wire shorted to 12 V puts
# (12 - 5.6)^2 / 220 = 0.19 W into each: 1206 (0.25 W), not 0603.
R_OVERRIDE["R84"] = R_1206
R_OVERRIDE["R85"] = R_1206
# C67, C69, C70: 100 nF / 10 nF on VBAT_PROT and the pod outputs: 100 V parts in 0805, same
# reasoning as C66.  C71/C72 (100 nF on +5V) stay 0603.
for _r in ("C67", "C69", "C70"):
    C_OVERRIDE[_r] = C_0805
# C68: 220 uF bulk on VBAT_PROT for the pods' pulses.  63 V, so an
# aluminium V-chip like C3.
C_OVERRIDE["C68"] = "Capacitor_SMD:CP_Elec_10x10.5"

# D8-D10: BAT54 sense-line clamps, one per signal quad (SNS_A/B/C -> +3V3_ALW).
for _i in range(8, 11):
    EXPLICIT["D%d" % _i] = "Diode_SMD:D_SOD-123"

# ---------------------------------------------------------------- BLOCKED
# These have NO footprint yet and cannot get one from a library or from a datasheet the
# project holds.  `fp()` returns "" for them so the gap is visible in the netlist rather
# than papered over with a plausible-looking wrong package.  See datasheets/NEEDED.md.
BLOCKED = {
    # EMPTY, and it should stay that way.  `fp()` returns "" for anything listed here so an
    # unassignable part shows up as a hole in the netlist rather than being papered over
    # with a plausible-looking wrong package, and every part on this board now has a
    # footprint that was either shipped with KiCad or drawn from a held datasheet.
    #
    # The last one out was L6 (ACT45B, drawn 2026-09-19 from the recommended land pattern
    # read as vector geometry).
    #
    # F1 came back on 2026-12-11 as the logic branch's fuse, when the single feed removed the
    # LTC4380 eFuse (U10) that had been the fuse since spec 4.2.
}


# Test points (phase B, spec goal 8): bare SMD copper pads, no part to buy or place.
TP_FOOTPRINT = "TestPoint:TestPoint_Pad_D1.5mm"


def fp(ref):
    """Footprint for a reference designator, or "" if none is assigned yet."""
    if ref in BLOCKED:
        return ""
    if re.fullmatch(r"TP\d+", ref):
        return TP_FOOTPRINT
    if ref in EXPLICIT:
        return EXPLICIT[ref]
    if ref.startswith("R"):
        return R_OVERRIDE.get(ref, R_0603)
    if ref.startswith("C"):
        return C_OVERRIDE.get(ref, C_0603)
    return ""


def in_bom(ref):
    """False for a footprint that is not a purchased part.

    KiCad's Connector_Wire:SolderWire-* footprints are BOM-excluded in the library, because
    there is no connector to buy: they are bare pads with a strain-relief slot, and the wire
    itself is a harness line, not a board line (see hardware/docs/harness.md).  The symbols
    said "in BOM" while the footprints said otherwise, which board parity reported as seven
    "'Exclude from bill of materials' settings differ" warnings.  The footprints are right.
    """
    # Test pads and the NT1 net tie are copper only; their library footprints carry
    # exclude_from_bom too.
    f = fp(ref)
    # mccan:MCCAN_SolderWire-* are those footprints with a shorter relief loop (gen_fp_tails.py).
    return not (f.startswith(("Connector_Wire:SolderWire", "mccan:MCCAN_SolderWire")) or f == TP_FOOTPRINT
                or f.startswith("NetTie:"))


def all_assigned():
    """Every ref this module knows about, for the verifier."""
    out = dict(EXPLICIT)
    out.update(R_OVERRIDE)
    out.update(C_OVERRIDE)
    return out
