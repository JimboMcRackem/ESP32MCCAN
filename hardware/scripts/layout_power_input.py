# Layout for power_input.kicad_sch.  A3 since 2026-09-20.
#
# SINGLE FEED since 2026-12-11 (owner: "the bike retains its own brake light, go single
# feed").  One fused harness run (aux 3, 15 A circuit, 10 A slow-blow -- harness.md) on J1:
#
#   J1.1 FEED_P -> Q13 || Q14 (SQJ461EP P-FETs, reverse polarity; D24 gate clamp, R108
#   pull-down) -> VBAT_PROT (C66, D25 SMBJ18A) -> two branches:
#     pods:  VBAT_PROT -> U14 VS on the outputs sheet (hierarchical label);
#     logic: VBAT_PROT -> F1 4 A slow-blow -> VBAT_FUSED -> L2 common-mode choke -> C1 -> L1
#            -> VBAT (bulk C2-C4) -> D3 -> VLOGIC_IN.
#   GND_IN is the connector-side return: J1.2, the pod returns (outputs sheet), L2 winding B
#   in, R3, R108, C66 and D25 (its test pad is TP3, outputs sheet).  Board GND begins at L2 pin 3.
#
# Gone with the second feed: J9 (its tail and gland), the LTC4380 eFuse U10 with Q10-Q12,
# R100-R107, D21-D23 and C62-C65, D2 (SMBJ24A) and the NT1 star tie.  Before 2026-12-11 the
# eFuse was feed A's fuse; now F1 is the logic branch's fuse and the harness fuse covers the
# pods.  F1 exists because L2 is a 5 A part: without U10 nothing else stops a 5-10 A fault
# after L2 from cooking L2 and the cross-board feed while the 10 A harness fuse holds.
#
# Q13 / Q14 are P-channel with the DRAIN on the connector (FEED_P) and the SOURCE on
# VBAT_PROT: the body diode then blocks a reversed feed, and the gate (pulled to GND_IN by
# R108, clamped to 15 V below the source by D24) turns the FET on only for a correct one.
# Re-read the netlist by hand after any change here -- gen_power_input.py prints the
# expected coordinates for every net.

# L1 and L2 ARE A COUPLED PAIR -- do not change one without re-checking the other.  Since the
# single feed they carry the logic branch only (bucks + signal lamps, <= 1.2 A, F1 4 A):
#   L1 = Vishay IHLP-4040DZ-01, 1.5 uH   ->  5.80 mOhm max
#   L2 = Wurth WE-CMBNC 7448030509       -> 32 mOhm max per winding, 5 A rated (2026-12-11)
#   ~0.1 W at 1.2 A.  The pods (6.4 A) never pass through either.

SH = 73.66   # the input filter's historical offset (it moved right for the eFuse in 2026-09)

COMPS = [
    # ---- the feed: connector, reverse polarity, TVS
    ("J1",  "Connector:Conn_01x02_Pin",  147.32, 124.46,   0, "SS1.5 2w feed (aux 3)", ""),
    ("Q13", "Transistor_FET:Si7141DP",   172.72, 127.00,  90, "SQJ461EP", ""),
    # Q14 in parallel with Q13: 3.75 A each at the 7.5 A night load (enclosure.md s.9)
    ("Q14", "Transistor_FET:Si7141DP",   172.72, 111.76,  90, "SQJ461EP", ""),
    ("R108", "Device:R",                 172.72, 139.70,   0, "100k", ""),
    ("D24", "Device:D_Zener",            185.42, 128.27, 270, "MMSZ5245B", ""),
    ("C66", "Device:C",                  203.20, 128.27,   0, "100nF 100V", ""),
    ("D25", "Device:D_Zener",            210.82, 128.27, 270, "SMBJ18A", ""),

    # ---- the logic branch: fuse, then the input filter (shifted right by SH)
    ("F1",  "Device:Fuse",               134.62,  76.20,  90, "0452004.MRL", ""),
    ("L2", "mccan_parts:CM_CHOKE_4T",     81.28 + SH,  78.74,   0, "7448030509", ""),
    ("R2", "Device:R",                    81.28 + SH,  69.85,  90, "0R (link)", ""),
    ("R3", "Device:R",                    81.28 + SH,  87.63,  90, "0R (link)", ""),
    ("C1", "Device:C",                    93.98 + SH,  80.01,   0, "100nF 100V", ""),
    ("L1", "Device:L",                   104.14 + SH,  76.20,  90, "1.5uH", ""),
    ("C2", "Device:C",                   115.57 + SH,  80.01,   0, "100nF 100V", ""),
    ("C3", "Device:C_Polarized",         123.19 + SH,  80.01,   0, "220uF 63V", ""),
    ("C4", "Device:C",                   130.81 + SH,  80.01,   0, "1uF", ""),
    ("D3", "Device:D_Schottky",          140.97 + SH,  76.20, 180, "Schottky 40V", ""),
    ("C5", "Device:C",                   151.13 + SH,  80.01,   0, "100nF 100V", ""),
]
HORIZONTAL = {"L1", "D3", "R2", "R3", "F1"}

# DO NOT POPULATE.  R2 and R3 are 0R links that SHORT OUT both windings of the
# common-mode choke; they are the alternative build to L2, never a companion to it.
# Spec 4.3 requires the choke, so the choke is the populated option and these two are
# DNP.  Leaving them stuffed silently defeats the entire common-mode filter -- the board
# works perfectly and filters nothing, and no ERC or DRC check will say so.
DNP = {"R2", "R3"}

# board GND only -- GND_IN deliberately has NO power symbol (see the split-ground note)
GNDS = [
    ("#PWR01",  86.36 + SH,  90.17),   # L2 winding B pin 3 / R3 pin 2 -- board side
    ("#PWR02",  93.98 + SH,  86.36),   # C1
    ("#PWR03", 115.57 + SH,  86.36),   # C2
    ("#PWR04", 123.19 + SH,  86.36),   # C3
    ("#PWR05", 130.81 + SH,  86.36),   # C4
    ("#PWR06", 151.13 + SH,  86.36),   # C5
]

NOCONN = []

WIRES = [
    # ---------------------------------------------------------------- logic branch
    ((125.73, 76.20), (130.81, 76.20)),      # VBAT_PROT label -> F1 pin 1
    ((138.43, 76.20), (149.86, 76.20)),      # VBAT_FUSED : F1 pin 2 -> L2 winding A in
    ((133.35, 101.60), (149.86, 101.60)),    # GND_IN rail out to its label
    ((149.86, 87.63), (149.86, 101.60)),
    ((149.86, 76.20), (149.86, 69.85)),      # VBAT_FUSED up to the R2 link
    ((149.86, 69.85), (151.13, 69.85)),
    ((158.75, 69.85), (160.02, 69.85)),      # R2 link back down to VBAT_F
    ((160.02, 69.85), (160.02, 76.20)),
    ((149.86, 81.28), (149.86, 87.63)),      # L2 winding B pin 2 -> GND_IN side
    ((149.86, 87.63), (151.13, 87.63)),      #      across to the R3 link
    ((158.75, 87.63), (160.02, 87.63)),      # R3 link -> board GND side
    ((160.02, 87.63), (160.02, 81.28)),      #      up to L2 winding B pin 3
    ((160.02, 87.63), (160.02, 90.17)),      #      down to the GND symbol
    ((160.02, 76.20), (167.64, 76.20)),      # VBAT_F : L2 winding A out -> C1
    ((167.64, 76.20), (173.99, 76.20)),      #      -> L1.1
    ((167.64, 83.82), (167.64, 86.36)),      # C1 return
    ((181.61, 76.20), (189.23, 76.20)),      # VBAT : L1.2 -> C2
    ((189.23, 76.20), (196.85, 76.20)),      #      -> C3
    ((196.85, 76.20), (204.47, 76.20)),      #      -> C4
    ((204.47, 76.20), (209.55, 76.20)),      #      -> the VBAT tee
    ((209.55, 76.20), (210.82, 76.20)),      #      -> D3 anode
    ((209.55, 76.20), (209.55, 68.58)),      #      -> the VBAT hierarchical label
    ((189.23, 83.82), (189.23, 86.36)),      # C2 return
    ((196.85, 83.82), (196.85, 86.36)),      # C3 return
    ((204.47, 83.82), (204.47, 86.36)),      # C4 return
    ((218.44, 76.20), (224.79, 76.20)),      # VLOGIC_IN : D3 cathode -> C5
    ((224.79, 76.20), (231.14, 76.20)),      #      -> the hierarchical label
    ((224.79, 83.82), (224.79, 86.36)),      # C5 return

    # ---------------------------------------------------------------- the feed
    # FEED_P : J1.1 -> Q13 pin 5 (DRAIN).  Q13 is rotated 90 so D is left, S is right, G is down.
    ((152.40, 124.46), (154.94, 124.46)),
    ((154.94, 124.46), (167.64, 124.46)),
    # VBAT_PROT : Q13 pin 1-3 (SOURCE) -> D24 cathode -> C66 -> D25 cathode -> the hierarchical label
    ((177.80, 124.46), (185.42, 124.46)),
    ((185.42, 124.46), (203.20, 124.46)),
    ((203.20, 124.46), (210.82, 124.46)),
    ((210.82, 124.46), (223.52, 124.46)),
    # GATE_RP : Q13 pin 4 (GATE) -> D24 anode, and down to R108
    ((172.72, 132.08), (175.26, 132.08)),
    ((175.26, 132.08), (185.42, 132.08)),
    ((172.72, 132.08), (172.72, 135.89)),
    # Q14 (parallel with Q13): drain from its FEED_P label, source down to Q13's source node,
    # gate to a GATE_RP label
    ((152.40, 109.22), (167.64, 109.22)),
    ((177.80, 109.22), (185.42, 109.22)),
    ((185.42, 109.22), (185.42, 124.46)),
    ((172.72, 116.84), (172.72, 119.38)),
    # GND_IN : J1.2, R108.2, C66.2 and D25.2 on one rail
    ((152.40, 127.00), (152.40, 147.32)),
    ((152.40, 147.32), (160.02, 147.32)),
    ((160.02, 147.32), (172.72, 147.32)),
    ((172.72, 143.51), (172.72, 147.32)),
    ((172.72, 147.32), (203.20, 147.32)),
    ((203.20, 132.08), (203.20, 147.32)),
    ((203.20, 147.32), (210.82, 147.32)),
    ((210.82, 132.08), (210.82, 147.32)),
    # GND_IN out to the outputs sheet: the pods' return
    ((160.02, 147.32), (160.02, 152.40)),
]

JUNCTIONS = [
    (149.86, 76.20), (160.02, 76.20), (167.64, 76.20),
    (189.23, 76.20), (196.85, 76.20), (204.47, 76.20), (209.55, 76.20),
    (224.79, 76.20),
    (149.86, 87.63), (160.02, 87.63), (149.86, 101.60),
    # the feed
    (172.72, 132.08), (185.42, 124.46), (203.20, 124.46), (210.82, 124.46),
    (172.72, 147.32), (203.20, 147.32),
    (160.02, 147.32),
]

LABELS = [
    ("VBAT_PROT",  125.73,  76.20, 0),
    ("VBAT_FUSED", 140.97,  76.20, 0),
    ("VBAT_F",     162.56,  76.20, 0),
    ("GND_IN",     133.35, 101.60, 0),
    # the feed
    ("FEED_P",     154.94, 124.46, 0),
    ("GATE_RP",    175.26, 132.08, 0),
    ("FEED_P",     152.40, 109.22, 0),     # Q14 drain
    ("GATE_RP",    172.72, 119.38, 0),     # Q14 gate
    ("GND_IN",     160.02, 147.32, 0),
    ("VBAT_PROT",  214.63, 124.46, 0),
]

HLABELS = [
    ("VBAT",      209.55, 68.58, 90, "output"),
    ("VLOGIC_IN", 231.14, 76.20,  0, "output"),
    ("VBAT_PROT", 223.52, 124.46, 0, "output"),   # the pod switch U14 (outputs sheet)
    ("GND_IN",    160.02, 152.40, 270, "output"),  # the pods' return wires (outputs sheet)
]


# ---------------------------------------------------------------- field placement
# KiCad adds the SYMBOL's rotation to a field's own stored angle, then flips the
# justification rather than drawing text upside down.  Measured on this sheet:
#   symbol   0 + field  0 -> horizontal, grows RIGHT
#   symbol  90 + field 90 -> horizontal, grows LEFT
#   symbol 180 + field  0 -> horizontal, grows LEFT
#   symbol 270 + field 90 -> horizontal, grows RIGHT
# So a field angle of 90 is required on symbols rotated 90 or 270, or the text
# renders vertically and runs across the wiring.
def field_angle(rot):
    return 90 if rot in (90, 270) else 0


def grows_right(rot):
    return rot in (0, 270)


# explicit anchors, chosen so no field text crosses a wire, a symbol or another field
_ANCHORS = {
    # the feed
    "J1":   ((137.16, 119.38), (137.16, 121.92)),
    "F1":   ((138.43, 71.12), (138.43, 73.66)),     # rot 90 -> grows left, above the rail
    "Q13":  ((165.10, 129.54), (165.10, 132.08)),   # rot 90 -> grows left; clear of Q14's gate
    "Q14":  ((175.26, 101.60), (175.26, 104.14)),   # rot 90 -> grows left
    "R108": ((173.99, 138.43), (173.99, 140.97)),
    "D24":  ((187.96, 127.00), (187.96, 129.54)),
    "C66":  ((204.47, 118.11), (204.47, 120.65)),
    "D25":  ((213.36, 127.00), (213.36, 129.54)),
    # input filter, all shifted by SH
    "L2":   ((88.90 + SH, 67.31), (88.90 + SH, 69.85)),
    "R2":   ((74.93 + SH, 65.41), (74.93 + SH, 67.95)),
    "R3":   ((92.71 + SH, 92.71), (92.71 + SH, 95.25)),
    # caps: references in a row above the feed rail, values in a row below the grounds,
    # because a 7.62 mm pitch leaves no room for a value string between two bodies
    "C1":   ((95.25 + SH, 72.39), (95.25 + SH, 90.17)),
    "L1":   ((107.95 + SH, 71.12), (107.95 + SH, 82.55)),
    "C2":   ((116.84 + SH, 72.39), (116.84 + SH, 90.17)),
    "C3":   ((124.46 + SH, 72.39), (124.46 + SH, 90.17)),
    "C4":   ((132.08 + SH, 72.39), (132.08 + SH, 90.17)),
    "D3":   ((147.32 + SH, 71.12), (147.32 + SH, 82.55)),
    "C5":   ((152.40 + SH, 72.39), (152.40 + SH, 90.17)),
}


def field_anchors(ref, x, y, rot):
    ra, va = _ANCHORS[ref]
    return ra, va, grows_right(rot)
