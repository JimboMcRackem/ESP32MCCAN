#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate hardware/sheets/outputs.kicad_sch (KiCad 10.0.2, format 20260306).

Plan4 phase A, Task 7: ten signal outputs on three TI TPS4HC120A-Q1 quad smart high-side
switches (TPS4H160B-Q1 until 2026-11-13) (U11-U13, channel allocation D1), their input, sense and control networks, the aux
stage (2026-11-13: U14 pod switch on VBAT_PROT, U15/U16 pod PWM buffers, pod tails J10/J11), and
the harness tails J3/J4/J5 (D5) plus the CAN tail J8.
Pads and application values come from quadpins.py; nothing is re-typed here.
"""
import os, re, sys, uuid, textwrap
import fpmap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HW = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
STOCK = r"C:\Program Files\KiCad\10.0\share\kicad\symbols"
NS = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")

def U(key):
    return str(uuid.uuid5(NS, "outputs:" + key))

# ---------------------------------------------------------------- sheet identity
ROOT = open(os.path.join(HW, "mccan.kicad_sch"), encoding="utf-8").read()
ROOT_UUID = re.search(r'\(uuid "([0-9a-f-]+)"\)', ROOT).group(1)
m = re.search(r'\(uuid "([0-9a-f-]+)"\)(?:(?!\(sheet).)*?'
              r'\(property "Sheetfile" "sheets/outputs\.kicad_sch"', ROOT, re.S)
assert m, "could not find the outputs sheet instance in the root schematic"
INST_PATH = "/%s/%s" % (ROOT_UUID, m.group(1))
SHEET_UUID = str(uuid.uuid5(NS, "outputs-sheet"))

# ---------------------------------------------------------------- lib_symbols
def extract_block(text, header):
    i = text.index(header)
    i = text.index("(", i)
    depth, j = 0, i
    while True:
        c = text[j]
        if c == '"':
            j += 1
            while text[j] != '"' or text[j - 1] == "\\":
                j += 1
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
        j += 1

def reindent(blk, first, extra):
    lines = blk.split("\n")
    return "\n".join([("\t" * first) + lines[0]] +
                     [("\t" * extra) + ln if ln else ln for ln in lines[1:]])

def from_schematic(sheet, libid):
    src = open(os.path.join(HW, "sheets", sheet), encoding="utf-8").read()
    return reindent(extract_block(src, '\t\t(symbol "%s"\n' % libid), 2, 0)

def from_library(path, name, libid):
    src = open(path, encoding="utf-8").read()
    blk = extract_block(src, '\t(symbol "%s"\n' % name)
    ext = re.search(r'\(extends "([^"]+)"\)', blk)
    if ext:
        parent = extract_block(src, '\t(symbol "%s"\n' % ext.group(1))
        val = re.search(r'\(property "Value" "([^"]*)"', blk)
        parent = re.sub(r'(\(property "Value" ")[^"]*(")',
                        lambda mm: mm.group(1) + (val.group(1) if val else name) + mm.group(2),
                        parent, count=1)
        blk = parent
        blk = re.sub(r'\(symbol "[^"]+"\n', '(symbol "%s"\n' % libid, blk, count=1)
        short = libid.split(":")[-1]
        blk = re.sub(r'\(symbol "%s_(\d+_\d+)"' % re.escape(ext.group(1)),
                     lambda mm: '(symbol "%s_%s"' % (short, mm.group(1)), blk)
    else:
        blk = blk.replace('(symbol "%s"\n' % name, '(symbol "%s"\n' % libid, 1)
        short = libid.split(":")[-1]
        blk = re.sub(r'\(symbol "%s_(\d+_\d+)"' % re.escape(name),
                     lambda mm: '(symbol "%s_%s"' % (short, mm.group(1)), blk)
    return reindent(blk, 2, 1)


import quadpins
from quadpins import PINS

def pins_of(blk):
    """{pad number: (x, y)} from an embedded lib_symbols block (library coords, y up)."""
    out = {}
    for mm in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) \d+\).*?\(number "([^"]+)"',
                          blk, re.S):
        out[mm.group(3)] = (float(mm.group(1)), float(mm.group(2)))
    return out

LIBS = []
for lid in ("Device:C", "Device:C_Polarized", "Device:D_Schottky", "Device:D_Zener", "Device:R",
            "power:GND"):
    LIBS.append(from_schematic("power_input.kicad_sch", lid))
CONN = {}
for n in (1, 2, 3, 4, 5):
    blk = from_library(os.path.join(STOCK, "Connector.kicad_sym"), "Conn_01x%02d_Pin" % n,
                       "Connector:Conn_01x%02d_Pin" % n)
    LIBS.append(blk)
    CONN[n] = pins_of(blk)
_qblk = from_library(os.path.join(HW, "symbols", "mccan_parts.kicad_sym"),
                     quadpins.LIB_ID.split(":")[1], quadpins.LIB_ID)
LIBS.append(_qblk)
_bts = from_library(os.path.join(HW, "symbols", "mccan_parts.kicad_sym"),
                    "BTS7008_2EPA", "mccan_parts:BTS7008_2EPA")
_buf = from_library(os.path.join(HW, "symbols", "mccan_parts.kicad_sym"),
                    "74AHCT1G126", "mccan_parts:74AHCT1G126")
_tp = from_library(os.path.join(STOCK, "Connector.kicad_sym"), "TestPoint", "Connector:TestPoint")
LIBS += [_bts, _buf, _tp]
LIBS.sort(key=lambda b: re.search(r'\(symbol "([^"]+)"', b).group(1))

# The quad's pin offsets, read from the symbol itself, and cross-checked against quadpins so
# a pad that moved in one place and not the other stops the build.
QUAD = pins_of(_qblk)
assert sorted(QUAD, key=int) == sorted((p for v in PINS.values() for p in v), key=int), \
    "symbol pads %s do not match quadpins.PINS" % sorted(QUAD, key=int)

# ---------------------------------------------------------------- geometry
def pin(x, y, rot, px, py):
    if rot == 0:    return (round(x + px, 4), round(y - py, 4))
    if rot == 90:   return (round(x - py, 4), round(y - px, 4))
    if rot == 180:  return (round(x - px, 4), round(y + py, 4))
    if rot == 270:  return (round(x + py, 4), round(y + px, 4))
    raise ValueError(rot)

TWOPIN = {"1": (0, 3.81), "2": (0, -3.81)}          # R, C
DIODE  = {"1": (-3.81, 0), "2": (3.81, 0)}          # 1 = K, 2 = A

SYMS, WIRES, JUNCS, LABELS, HLABELS, NOTES, NOCONN = [], [], [], [], [], [], []
PINMAP, GNDN = {}, [0]
GRID = 1.27

def ongrid(*vals):
    for v in vals:
        assert abs(v / GRID - round(v / GRID)) < 1e-6, "%s is off the 1.27 mm grid" % v
    return vals

def place(ref, libid, val, x, y, rot=0, pins=None, fields=None, desc="",
          dnp=False, unit=1, key=None):
    ongrid(x, y)
    SYMS.append(dict(ref=ref, libid=libid, val=val, x=x, y=y, rot=rot,
                     fields=fields or [], pinnums=list(pins.keys()) if pins else ["1"],
                     desc=desc, dnp=dnp, unit=unit, key=key or ref))
    if pins:
        PINMAP[key or ref] = {n: pin(x, y, rot, *p) for n, p in pins.items()}
    return PINMAP.get(key or ref)

def vpart(ref, libid, val, x, ytop, dnp=False):
    ongrid(x, ytop)
    cy = round(ytop + 3.81, 4)
    fields = [("Reference", ref, x + 1.651, cy - 1.27, 0),
              ("Value", val, x + 1.651, cy + 1.27, 0)]
    place(ref, libid, val, x, cy, 0, TWOPIN, fields, dnp=dnp)
    return (x, ytop), (x, round(ytop + 7.62, 4))

def hpart(ref, libid, val, xleft, y, dnp=False):
    ongrid(xleft, y)
    cx = round(xleft + 3.81, 4)
    fields = [("Reference", ref, cx, y - 2.921, 0),
              ("Value", val, cx, y + 2.921, 0)]
    place(ref, libid, val, cx, y, 90, TWOPIN, fields, dnp=dnp)
    return (xleft, y), (round(xleft + 7.62, 4), y)

def gnd(x, y):
    ongrid(x, y)
    GNDN[0] += 1
    ref = "#PWR3%02d" % GNDN[0]
    fields = [("Reference", ref, x, y + 6.35, 0, True),
              ("Value", "GND", x, y + 3.81, 0, True)]
    SYMS.append(dict(ref=ref, libid="power:GND", val="GND", x=x, y=y, rot=0,
                     fields=fields, pinnums=["1"], unit=1, key=ref,
                     desc='Power symbol creates a global label with name "GND" , ground',
                     power=True, dnp=False))
    return (x, y)

def w(a, b):
    assert a != b, a
    ongrid(*a); ongrid(*b)
    WIRES.append((a, b))

def j(p):
    ongrid(*p); JUNCS.append(p)

def nc(p):
    ongrid(*p); NOCONN.append(p)

def lab(name, x, y, rot=0):
    ongrid(x, y); LABELS.append((name, x, y, rot))

def hlab(name, shape, x, y, rot=0):
    ongrid(x, y); HLABELS.append((name, shape, x, y, rot))

# A net that crosses to another sheet gets ONE hierarchical label (so the root grows one sheet
# pin for it, Task 8); every further appearance on this sheet is a local label of the same name,
# which KiCad joins to it.  Shapes follow the other generators: supplies and nets driven from
# mcu_can are inputs here, the sense lines this sheet drives are outputs.
SHAPE = {"VBAT": "input", "+3V3_ALW": "input", "+5V": "input",
         "VBAT_PROT": "input", "GND_IN": "input", "AUX_PWM": "input", "AUX_PWM_R": "input",
         "DIAG_EN_Q": "input", "DIAG_SEL0_Q": "input", "DIAG_SEL1_Q": "input",
         "SNS_A": "output", "SNS_B": "output", "SNS_C": "output"}
_SEEN = set()
def xlab(name, x, y, rot=0):
    if name in _SEEN:
        lab(name, x, y, rot)
    else:
        _SEEN.add(name)
        hlab(name, SHAPE[name], x, y, rot)

# ================================================================ channel table (D1)
# Chip -> (ref, sense line, [function per channel 1..4]).  None = spare.  One dead chip never
# takes out both sides' indicators, and brake survives a side chip failing.
CHIPS = [("U11", "A", ["FL_DRL", "FL_IND", "RL_DRL", "RL_IND"]),
         ("U12", "B", ["FR_DRL", "FR_IND", "RR_DRL", "RR_IND"]),
         ("U13", "C", ["RL_BRK", "RR_BRK", None, None])]

# Reference allocation (all on this sheet; R40-R75, C41-C46, D8-D10 were freed by deleting
# the plan3 RGB stage):
#   R40-R49  IN series (R_IN_SERIES), used channels in CHIPS order
#   R50-R61  IN pull-downs (R_IN_PULLDOWN), all twelve channels in CHIPS order
#   R62-R64  R_ILIM, R68-R70 R_SNS, R71-R73 sense series 4.7k  (U11, U12, U13)
#   R65-R67  free (were R_THER on the TPS4H160B, deleted 2026-11-13)
#   R74/R75  OUT_AUX_L / OUT_AUX_R pull-downs
#   C41-C43  C_VS, C44-C46 sense filter 10 nF, D8-D10 BAT54 clamps            (U11, U12, U13)
SER = iter("R%d" % i for i in range(40, 50))
PD = iter("R%d" % i for i in range(50, 62))

# Sense path: series resistor between the chip's SNS node and the ADC line.  At the 3.9 V
# worst-case fault level it holds the clamp current to (3.9 - 3.3 - 0.3) / 4.7k = 0.06 mA.
R_SNS_SERIES = "4.7k"
C_SNS_FILTER = "10nF"
CLAMP = "BAT54"

assert quadpins.C_OUT is None, \
    "quadpins.C_OUT is set: add the output capacitors (>= 63 V, 0805+) before regenerating"

def in_net(fn, ref, ch):
    return ("IN_" + fn) if fn else ("IN_%s_CH%d_SPARE" % (ref, ch))

# ================================================================ BLOCK A: input chains
# OUT_<fn> (the ESP32 pad, from mcu_can) -> R_IN_SERIES -> IN_<fn> (the chip pin) with
# R_IN_PULLDOWN to GND on the chip side: every IN net is low while the ESP32 is in reset, and
# no IN net has a path to a supply (Review Focus 1).  Spares get the pull-down only.
ROW0, PITCH = 30.48, 15.24
row = 0
for ref, _s, fns in CHIPS:
    for ch, fn in enumerate(fns, 1):
        y = round(ROW0 + row * PITCH, 4)
        row += 1
        net = in_net(fn, ref, ch)
        rpd = next(PD)
        if fn:
            hlab("OUT_" + fn, "input", 25.4, y, 180)
            w((25.4, y), (33.02, y))
            hpart(next(SER), "Device:R", quadpins.R_IN_SERIES, 33.02, y)
            w((40.64, y), (45.72, y)); w((45.72, y), (50.8, y)); j((45.72, y))
        else:
            w((45.72, y), (50.8, y))
        vpart(rpd, "Device:R", quadpins.R_IN_PULLDOWN, 45.72, y); gnd(45.72, round(y + 7.62, 4))
        lab(net, 50.8, y)

# ================================================================ BLOCK B: aux inputs
# OUT_AUX_L / OUT_AUX_R -> 4.7 k series (R76/R77, Infineon RIN) -> IN_AUX_x with the 47 k
# pull-down (R74/R75) on the chip side, exactly like block A: low at reset, no supply path.
for net, ser, rref in (("OUT_AUX_L", "R76", "R74"), ("OUT_AUX_R", "R77", "R75")):
    y = round(ROW0 + row * PITCH, 4)
    row += 1
    hlab(net, "input", 25.4, y, 180)
    w((25.4, y), (33.02, y))
    hpart(ser, "Device:R", quadpins.R_IN_SERIES, 33.02, y)
    w((40.64, y), (45.72, y)); w((45.72, y), (50.8, y)); j((45.72, y))
    vpart(rref, "Device:R", quadpins.R_IN_PULLDOWN, 45.72, y); gnd(45.72, round(y + 7.62, 4))
    lab(net.replace("OUT_", "IN_"), 50.8, y)

# ================================================================ BLOCK C: the three quads
X0, Y0, DY = 152.4, 63.5, 101.6
for k, (ref, sx, fns) in enumerate(CHIPS):
    X, Y = X0, round(Y0 + k * DY, 4)
    Q = place(ref, quadpins.LIB_ID, quadpins.PART, X, Y, 0, QUAD,
              [("Reference", ref, X + 2.54, Y + 29.21, 0),
               ("Value", quadpins.PART, X + 2.54, Y + 31.75, 0)],
              desc="TI TPS4HC120A-Q1: quad 120 mOhm smart high-side switch, resistor-set current "
                   "limit, multiplexed current-sense output, thermal latch-off, HVSSOP-28 + EP")
    P = lambda name, i=0: Q[PINS[name][i]]

    # VS: all four pads on one bus, C_VS at its right end, VBAT at its left end
    yb = round(Y - 30.48, 4)
    xs = sorted(P("VS", i)[0] for i in range(len(PINS["VS"])))
    for p in PINS["VS"]:
        w(Q[p], (Q[p][0], yb)); j((Q[p][0], yb))
    pts = [round(X - 17.78, 4)] + xs + [round(X + 17.78, 4)]
    for a, b in zip(pts, pts[1:]):
        w((a, yb), (b, yb))
    xlab("VBAT", pts[0], yb, 180)
    _, cb = vpart("C%d" % (41 + k), "Device:C", quadpins.C_VS, pts[-1], yb); gnd(*cb)

    # GND pad and the exposed pad (internally GND) straight to GND (no TI GND network: Q13/Q14
    # on the power_input sheet already block reverse polarity)
    for p in PINS["GND"] + PINS["EP"]:
        gnd(*Q[p])

    # left side: every control pin out to a label
    xl = round(X - 20.32, 4)
    for ch, fn in enumerate(fns, 1):
        p = P("IN%d" % ch); w(p, (xl, p[1])); lab(in_net(fn, ref, ch), xl, p[1], 180)
    for name, net in (("DIAG_EN", "DIAG_EN_Q"), ("SEL0", "DIAG_SEL0_Q"), ("SEL1", "DIAG_SEL1_Q")):
        p = P(name); w(p, (xl, p[1])); xlab(net, xl, p[1], 180)
    p = P("ILIM"); w(p, (xl, p[1])); lab("ILIM_" + sx, xl, p[1], 180)
    nc(P("LPM"))                                         # LPM status: no GPIO, not needed

    # right side: both OUT pads of a used channel to its function net; spares no-connect
    xr = round(X + 20.32, 4)
    for ch, fn in enumerate(fns, 1):
        for p in PINS["OUT%d" % ch]:
            if fn:
                w(Q[p], (xr, Q[p][1])); lab(fn, xr, Q[p][1])
            else:
                nc(Q[p])
    nc(P("FAULT"))                                       # R6: no GPIO left; CS reports faults
    for p in PINS["OTHER"]:
        nc(Q[p])                                         # R6: NC pads

    # sense: CS_x -> R_SNS to GND; -> 4.7k -> SNS_x; on SNS_x only, the BAT54 clamp (anode
    # SNS_x, cathode +3V3_ALW) and the 10 nF ADC charge reservoir
    p = P("SNS"); ys = p[1]
    w(p, (xr, ys)); lab("CS_" + sx, xr, ys)
    xa = round(X + 27.94, 4)
    w((xr, ys), (xa, ys)); j((xa, ys))
    _, b = vpart("R%d" % (68 + k), "Device:R", quadpins.R_SNS, xa, ys); gnd(*b)
    w((xa, ys), (round(X + 33.02, 4), ys))
    hpart("R%d" % (71 + k), "Device:R", R_SNS_SERIES, round(X + 33.02, 4), ys)
    xd, xc, xh = round(X + 45.72, 4), round(X + 53.34, 4), round(X + 60.96, 4)
    w((round(X + 40.64, 4), ys), (xd, ys)); w((xd, ys), (xc, ys)); w((xc, ys), (xh, ys))
    j((xd, ys)); j((xc, ys))
    dref = "D%d" % (8 + k)
    place(dref, "Device:D_Schottky", CLAMP, xd, round(ys - 3.81, 4), 270, DIODE,
          [("Reference", dref, xd + 2.54, round(ys - 5.08, 4), 0),
           ("Value", CLAMP, xd + 2.54, round(ys - 2.54, 4), 0)],
          desc="Schottky diode")
    w((xd, round(ys - 7.62, 4)), (xd, round(ys - 12.7, 4)))
    xlab("+3V3_ALW", xd, round(ys - 12.7, 4), 90)
    _, b = vpart("C%d" % (44 + k), "Device:C", C_SNS_FILTER, xc, ys); gnd(*b)
    xlab("SNS_" + sx, xh, ys, 0)

    # ILIM -> R_ILIM -> GND (thermal latch-off is the A-version's fixed behaviour; no THER)
    xcl, yt = round(X + 76.2, 4), round(Y - 12.7, 4)
    w((xcl, yt), (xcl, round(yt + 5.08, 4))); lab("ILIM_" + sx, xcl, yt, 90)
    _, b = vpart("R%d" % (62 + k), "Device:R", quadpins.R_ILIM, xcl, round(yt + 5.08, 4)); gnd(*b)

# ================================================================ BLOCK D: harness tails (D5)
# Soldered wire tails, not connectors: the MT 090 joints are out on the harness, near the lamps.
# Lamp trunks (owner, 2026-12-26): one 7-core trailer cable to the front pair and one to the rear
# pair, 6 x 1.0 mm2 + 1 x 2.0 mm2, 8.3 mm sheath.  The 2.0 mm2 core is each trunk's return, on its
# own 1-pin tail (J12 front, J13 rear) because no relief footprint mixes hole sizes.  The front
# trunk uses 5 cores; its two spare 1.0 mm2 cores are cut back and sealed at both ends.
# (name, nets, value, description)
TAILS = [("J3", ["FL_DRL", "FL_IND", "FR_DRL", "FR_IND"], "FRONT trunk (7-core)",
          "Soldered wire tail, front 7-core trunk: FL/FR DRL and indicator, 1.0 mm2"),
         ("J12", ["GND"], "FRONT return (2.0 mm2)",
          "Soldered wire tail, front 7-core trunk: the 2.0 mm2 return core"),
         ("J4", ["RL_DRL", "RL_IND", "RL_BRK"], "REAR trunk 1 (7-core)",
          "Soldered wire tail, rear 7-core trunk part 1: RL DRL/indicator/brake, 1.0 mm2"),
         ("J5", ["RR_DRL", "RR_IND", "RR_BRK"], "REAR trunk 2 (7-core)",
          "Soldered wire tail, rear 7-core trunk part 2: RR DRL/indicator/brake, 1.0 mm2"),
         ("J13", ["GND"], "REAR return (2.0 mm2)",
          "Soldered wire tail, rear 7-core trunk: the 2.0 mm2 return core"),
         ("J8", ["CANH", "CANL"], "CAN pigtail -> SS1.0 2w",
          "Soldered wire tail, 22 AWG twisted pair -- keep the twist to the pads")]
TX, ty = 279.4, 63.5
for jref, nets, val, desc in TAILS:
    n = len(nets)
    top = min(-py for _, py in CONN[n].values())
    Jn = place(jref, "Connector:Conn_01x%02d_Pin" % n, val, TX, ty, 0, CONN[n],
               [("Reference", jref, TX - 5.08, round(ty + top - 6.35, 4), 0),
                ("Value", val, TX - 5.08, round(ty + top - 3.81, 4), 0)],
               desc=desc)
    for i, net in enumerate(nets, 1):
        p = Jn[str(i)]
        if net == "GND":
            gnd(*p)
        elif net in ("CANH", "CANL"):
            w(p, (round(TX + 20.32, 4), p[1])); hlab(net, "bidirectional", round(TX + 20.32, 4), p[1], 0)
        else:
            w(p, (round(TX + 20.32, 4), p[1])); lab(net, round(TX + 20.32, 4), p[1])
    ty = round(ty + (20.32 if n == 1 else 30.48), 4)

# ================================================================ BLOCK E: aux stage
# 2026-11-13, docs/superpowers/specs/2026-11-13-aux-stage-design.md.
def glab_b(p):
    """A GND_IN return: short wire right from p, then the label."""
    e = (round(p[0] + 2.54, 4), p[1]); w(p, e); xlab("GND_IN", e[0], e[1], 0)

BTS = pins_of(_bts)
BUF = pins_of(_buf)

# --- U14, BTS7008-2EPA: both pods, on VBAT_PROT (ahead of F1 and L2)
X, Y = 152.4, 342.9
B = place("U14", "mccan_parts:BTS7008_2EPA", "BTS7008-2EPA", X, Y, 0, BTS,
          [("Reference", "U14", X + 2.54, Y + 29.21, 0), ("Value", "BTS7008-2EPA", X + 2.54, Y + 31.75, 0)],
          desc="Infineon BTS7008-2EPA: dual 8 mOhm smart high-side switch, PROFET+2 12V, "
               "PG-TSDSO-14, exposed pad = VS")
yb = round(Y - 30.48, 4)                                  # VS bus
w(B["15"], (X, yb))
xa, xc1, xc2 = round(X - 10.16, 4), round(X + 10.16, 4), round(X + 30.48, 4)
w((xa, yb), (X, yb)); w((X, yb), (xc1, yb)); w((xc1, yb), (xc2, yb)); j((X, yb)); j((xc1, yb))
xlab("VBAT_PROT", xa, yb, 180)
_, c67 = vpart("C67", "Device:C", "100nF 100V", xc1, yb)
place("C68", "Device:C_Polarized", "220uF 63V", xc2, round(yb + 3.81, 4), 0, TWOPIN,
      [("Reference", "C68", xc2 + 1.651, round(yb + 2.54, 4), 0),
       ("Value", "220uF 63V", xc2 + 1.651, round(yb + 5.08, 4), 0)])
c68 = (xc2, round(yb + 7.62, 4))
w(c67, c68); j(c68); glab_b(c68)
gnd(*B["1"])
xl = round(X - 20.32, 4)
for pnum, net in (("2", "IN_AUX_L"), ("6", "IN_AUX_R")):
    w(B[pnum], (xl, B[pnum][1])); lab(net, xl, B[pnum][1], 180)
# DEN, DSEL: diagnosis off and defined (no GPIO left); 47 k pull-downs R78/R79
xden, xsel = round(X - 25.4, 4), round(X - 17.78, 4)
w(B["3"], (xden, B["3"][1]))
_, b = vpart("R78", "Device:R", quadpins.R_IN_PULLDOWN, xden, B["3"][1]); gnd(*b)
w(B["5"], (xsel, B["5"][1]))
_, b = vpart("R79", "Device:R", quadpins.R_IN_PULLDOWN, xsel, B["5"][1]); gnd(*b)
# IS: RSENSE 1.2 k to GND (Infineon typical; > 820 Ohm required)
xis = round(X + 17.78, 4)
w(B["4"], (xis, B["4"][1]))
_, b = vpart("R80", "Device:R", "1.2k", xis, B["4"][1]); gnd(*b)
nc(B["7"]); nc(B["11"])
# OUT0 (12-14) -> POD_L_P, OUT1 (8-10) -> POD_R_P; 10 nF 100 V to GND_IN at each (C69/C70)
xcap, xend = round(X + 30.48, 4), round(X + 38.1, 4)
for pads, net, cref in ((("14", "13", "12"), "POD_L_P", "C69"), (("10", "9", "8"), "POD_R_P", "C70")):
    pts = [B[p] for p in pads]
    for a, b2 in zip(pts, pts[1:]):
        w(a, b2)
    top = pts[0]
    j(top)
    w(top, (xcap, top[1])); w((xcap, top[1]), (xend, top[1])); j((xcap, top[1]))
    lab(net, xend, top[1])
    _, cb = vpart(cref, "Device:C", "10nF 100V", xcap, top[1]); glab_b(cb)

# --- U15 (left) / U16 (right), 74AHCT1G126GV: AUX_PWM (GPIO 13) -> left pod PWM, AUX_PWM_R
# (GPIO 12, pulled down by R36 on mcu_can) -> right pod PWM, each enabled only while that pod
# is powered.  One single gate per pod (the dual 74AHCT2G126DC had no stock).
X2 = 266.7
_first = True
for (bref, cref, ypos, oe_net, ser1, pd, dz, ser2, net) in (
        ("U15", "C71", 335.28, "OUT_AUX_L", "R82", "R86", "D26", "R84", "POD_L_PWM"),
        ("U16", "C72", 368.3, "OUT_AUX_R", "R83", "R87", "D27", "R85", "POD_R_PWM")):
    Qb = place(bref, "mccan_parts:74AHCT1G126", "74AHCT1G126GV", X2, ypos, 0, BUF,
               [("Reference", bref, X2 + 2.54, ypos + 10.16, 0),
                ("Value", "74AHCT1G126GV", X2 + 2.54, ypos + 12.7, 0)],
               desc="Nexperia 74AHCT1G126GV: buffer, 3-state, active-high OE, TTL input, SOT-23-5")
    vc = Qb["5"]; vt = (vc[0], round(vc[1] - 5.08, 4)); vtop = (vc[0], round(vt[1] - 5.08, 4))
    xdc = round(vc[0] + 7.62, 4)
    w(vc, vt); w(vt, vtop); w(vt, (xdc, vt[1])); j(vt)
    xlab("+5V", vtop[0], vtop[1], 90)
    _, b = vpart(cref, "Device:C", "100nF", xdc, vt[1]); gnd(*b)
    gnd(*Qb["3"])
    xin = round(X2 - 17.78, 4)                           # label column, clear of the pins
    po = Qb["1"]; w(po, (xin, po[1])); lab(oe_net, xin, po[1], 180)
    pa = Qb["2"]
    if _first:
        # A is where AUX_PWM arrives from mcu_can, with its 47 k pull-down R81
        xpd, xh = round(X2 - 35.56, 4), round(X2 - 43.18, 4)
        w(pa, (xpd, pa[1])); w((xpd, pa[1]), (xh, pa[1])); j((xpd, pa[1]))
        _, b = vpart("R81", "Device:R", quadpins.R_IN_PULLDOWN, xpd, pa[1]); gnd(*b)
        xlab("AUX_PWM", xh, pa[1], 180)
        _first = False
    else:
        # right pod: its own GPIO 12 channel; pull-down is the strap resistor R36 on mcu_can
        w(pa, (xin, pa[1])); xlab("AUX_PWM_R", xin, pa[1], 180)
    # Y -> 330 R -> clamp node (5.6 V Zener, 100 k) -> 220 R 1206 -> POD_x_PWM
    p = Qb["4"]; yrow = p[1]
    x0 = round(p[0] + 2.54, 4)
    w(p, (x0, yrow))
    _, r1b = hpart(ser1, "Device:R", "330", x0, yrow)
    vpart(pd, "Device:R", "100k", r1b[0], yrow); gnd(r1b[0], round(yrow + 7.62, 4))
    xz = round(r1b[0] + 10.16, 4)
    w(r1b, (xz, yrow)); j(r1b); j((xz, yrow))
    place(dz, "Device:D_Zener", "BZT52C5V6", xz, round(yrow + 3.81, 4), 270, DIODE,
          [("Reference", dz, xz + 2.54, round(yrow + 2.54, 4), 90),
           ("Value", "BZT52C5V6", xz + 2.54, round(yrow + 5.08, 4), 90)],
          desc="Zener diode")
    gnd(xz, round(yrow + 7.62, 4))
    x2 = round(xz + 7.62, 4)
    w((xz, yrow), (x2, yrow))
    _, r2b = hpart(ser2, "Device:R", "220", x2, yrow)
    xe = round(r2b[0] + 5.08, 4)
    w(r2b, (xe, yrow)); lab(net, xe, yrow)

# --- the pod trunk (owner, 2026-12-28): both pods on one 5-core 1.0 mm2 cable (6.3 mm OD), one core
# per net: each pod's +12 V and PWM, and the two pods' shared return.  J10 (west of the feed J1)
# takes the left pod and the return, J11 (east of it) the right pod.  Measured 2026-12-02: BLUE is
# the pod's PWM input; yellow is a second +12 V input, joined to red at the pod's plug.
TX2, ty2 = 368.3, 337.82
for jref, side, n, val, desc, nets in (
        ("J10", "L", 3, "POD trunk L + return (5-core)",
         "Soldered wire tail, pod trunk: left pod +12 V, both pods' return, left pod PWM (1.0 mm2)",
         ("POD_L_P", "GND_IN", "POD_L_PWM")),
        ("J11", "R", 2, "POD trunk R (5-core)",
         "Soldered wire tail, pod trunk: right pod +12 V and PWM (1.0 mm2)",
         ("POD_R_P", "POD_R_PWM"))):
    top = min(-py for _, py in CONN[n].values())
    Jn = place(jref, "Connector:Conn_01x%02d_Pin" % n, val, TX2, ty2, 0, CONN[n],
               [("Reference", jref, TX2 - 5.08, round(ty2 + top - 6.35, 4), 0),
                ("Value", val, TX2 - 5.08, round(ty2 + top - 3.81, 4), 0)],
               desc=desc)
    for i, net in enumerate(nets, 1):
        p = Jn[str(i)]
        e = (round(TX2 + 20.32, 4), p[1])
        w(p, e)
        if net == "GND_IN":
            xlab(net, e[0], e[1], 0)
        else:
            lab(net, e[0], e[1])
    ty2 = round(ty2 + 22.86, 4)

# ================================================================ BLOCK F: test points
# Phase B (spec goal 8): bare SMD pads, one per net.  TP1-TP26 live here; TP27-TP28 on rails,
# TP29 on mcu_can (TP30, GND_IN on power_input, went with the single feed 2026-12-11: TP3 is
# GND_IN now).  Every net here already has its hierarchical
# label on this sheet, so a local label of the same name joins it.
TPPIN = pins_of(_tp)
TP_NETS = ["VBAT", "VBAT_PROT", "GND_IN", "+3V3_ALW", "+5V", "GND", "AUX_PWM", "POD_L_PWM", "POD_R_PWM",
           "POD_L_P", "POD_R_P", "SNS_A", "SNS_B", "SNS_C", "CANH", "CANL",
           "FL_DRL", "FL_IND", "FR_DRL", "FR_IND", "RL_DRL", "RL_IND", "RL_BRK",
           "RR_DRL", "RR_IND", "RR_BRK"]
for k, net in enumerate(TP_NETS):
    ref = "TP%d" % (k + 1)
    x = round(25.4 + (k // 9) * 30.48, 4)
    y = round(256.54 + (k % 9) * 7.62, 4)
    P = place(ref, "Connector:TestPoint", net, x, y, 0, TPPIN,
              [("Reference", ref, x - 2.54, y - 3.81, 0), ("Value", net, x - 2.54, y - 6.35, 0, True)],
              desc="Test point, bare SMD pad")
    e = (round(x + 7.62, 4), y)
    w(P["1"], e)
    if net == "GND":
        gnd(*e)
    else:
        lab(net, e[0], e[1])

# ================================================================ NOTES
NOTEW = 135
def note(*parts):
    out = []
    for para in parts:
        if para.startswith("|"):
            out.extend(para[1:].split("\n"))
        else:
            out.extend(textwrap.wrap(para, NOTEW) or [""])
    NOTES.append("\n".join(out))

note("""|SIGNAL OUTPUTS (spec 4.4, plan4 decision D1) -- three TI TPS4HC120A-Q1 quads, ten channels, two spare
         CH1        CH2        CH3        CH4        sense
  U11    FL_DRL     FL_IND     RL_DRL     RL_IND     SNS_A   (left)
  U12    FR_DRL     FR_IND     RR_DRL     RR_IND     SNS_B   (right)
  U13    RL_BRK     RR_BRK     spare      spare      SNS_C   (brake)""",
"""One dead chip never takes out both sides' indicators, and brake survives a side chip failing.
Both OUT pads of each channel are tied to the channel's net.  No output capacitor: TI's typical
application shows none for resistive loads.  VS is VBAT (behind F1 and the input filter) with one 100 nF
100 V 0805 per chip (C41-C43) -- 100 V parts, well clear of the SMBJ18A's 29.2 V clamp.""")

note("""|U13 CH3, CH4 -- SPARE.  (CH3 was held for AUX_MODE, superseded 2026-11-13: the pods take PWM on blue.)
Both spare inputs are pulled down (R60, R61) and both spare outputs are no-connect.""")

note("""|INPUTS -- WHY EVERY IN NET IS LOW AT RESET
Each OUT_* GPIO reaches its IN pin through R_IN_SERIES (4.7 kOhm, TI 7.3.7.5) and the IN net
carries R_IN_PULLDOWN (47 kOhm) to GND, so no channel can light while the ESP32 is in reset, in
download mode or asleep.  Driven high: 3.3 V x 44.0 k / (44.0 k + 4.7 k) = 2.98 V against
VIH = 1.5 V (47 k in parallel with the 0.7 M minimum internal pull-down).  Series R40-R49,
pull-downs R50-R61.""",
"""DIAG_EN_Q, DIAG_SEL0_Q and DIAG_SEL1_Q are shared by all three chips.  Their 4.7 kOhm series
resistors and the 47 kOhm DIAG_EN_Q pull-down live on mcu_can; SEL0/SEL1 have no external pull
(their level is irrelevant while DIAG_EN is low).""")

note("""|CURRENT LIMIT, THERMAL MODE, FAULT, GROUND
ILIM: R62-R64 = 43.2 kOhm 1 % -> 0.5 A per channel (Table 7-1 band 41.2-45.3 k).  Back from 56.2 k
(0.25 A) 2026-12-08: the EL360 indicator peaks at 0.19 A at 14.4 V, the 0.25 A band's minimum.
THERMAL: Version A latches a channel off after thermal shutdown until its EN toggles, so the
firmware owns retry with backoff (spec 6.3) -- the same behaviour the old THER pull-up gave.
FAULT, LPM: not connected -- no GPIO left; the per-chip sense line reports faults (3.2-3.9 V).
LOW-POWER MODE: with DIAG_EN low and every ON channel under 83 mA the chip idles in LPM; above
130-200 mA it wakes and the 0.5 A limit and thermal shutdown apply; a hard short trips at 3.5 A.
VBB is rated 28 V continuous / 35 V load dump; VBAT exceeds 28 V only in a timer-limited surge.
The GND pad and the exposed pad go straight to GND: Q13/Q14 already block reverse
polarity, so TI's GND resistor/diode network is not fitted.""")

note("""|SENSE PATH -- CS -> R_SNS -> 4.7 k -> SNS_x, CLAMPED ON THE ADC SIDE ONLY (Review Focus 4)
R68-R70 = 5.11 kOhm set the scale: 2.46 V at the 0.5 A limit (K = 1040), 0.93 V at the EL360's 0.19 A.
On a fault the SNS pin goes to its 3.2-3.9 V fault level.  R71-R73 (4.7 kOhm)
then carry at most (3.9 - 3.3 - 0.3) / 4.7 k = 0.06 mA into the BAT54 (D8-D10, anode SNS_x, cathode
+3V3_ALW), which holds the ADC pin at ~3.6 V.  The clamp sits on SNS_x deliberately: on the CS
node it would have no series resistor to limit its current.""",
"""C44-C46 (10 nF) at the ADC end supply the SAR sample-and-hold charge locally; tau with 4.7 k is
tau = (4.7 k + 5.11 k) x 10 nF = 98 us, so firmware waits >= 600 us after any DIAG_SEL or DIAG_EN change before reading.  A reading above
~2.8 V means fault, not current.""")

note("""|AUX STAGE (2026-11-13) -- U14 POD SWITCH, U15/U16 PWM BUFFERS, J10/J11 POD TRUNK TAILS
Spec: docs/superpowers/specs/2026-11-13-aux-stage-design.md.  Pods measured 2026-11-12: 3.2 A each
worst case (12 V, full beam), drawn as pulses at the PWM rate.  Re-measured 2026-12-02: BLUE is the PWM input (2.4 k to black), 150 Hz;
YELLOW is a second +12 V input, which Oxford's harness ties to red (2026-11-12's "yellow = PWM" was a labelling slip).""",
"""U14 (BTS7008-2EPA) switches both pods from VBAT_PROT (the single feed, ahead of F1/L2): OUT0 -> POD_L_P, OUT1 -> POD_R_P.  7.5 A
nominal per channel and an overload trip of 77-99 A (IL(OVL0), Rev. 1.21 p.33), so the pods' input-
capacitor inrush cannot trip it -- the bench inrush test confirms this, it does not size it.  IN0/IN1
take OUT_AUX_L/R through R76/R77 (4.7 k) with R74/R75 (47 k) pull-downs: 3.0 V high against VDI(TH)
2.0 V max, low at reset.  DEN and DSEL are pulled down (R78, R79): no GPIO is left for pod diagnosis,
so IS only carries RSENSE R80 (1.2 k, Infineon typical, > 820 Ohm required).  C67 100 nF 100 V and C68
220 uF 63 V hold VBAT_PROT against the pulses; C69/C70 10 nF 100 V at the outputs.  Pod returns: GND_IN.""",
"""U15/U16 (Nexperia 74AHCT1G126GV, SOT-23-5, +5V, TTL inputs; one per pod -- the dual 2G126DC had no stock) buffer AUX_PWM (GPIO 13, R81 pull-down) to the
left pod's PWM (POD_L_PWM) and AUX_PWM_R (GPIO 12, R36 strap pull-down on mcu_can) to the right: one LEDC channel per pod.  Each buffer's ACTIVE-HIGH enable is that pod's OUT_AUX_x, so the PWM is driven only
while its pod is powered -- never into an unpowered pod -- and idles low on R86/R87 (100 k).""",
"""PWM PROTECTION: Y -> R82/R83 330 R -> clamp node (D26/D27 BZT52C5V6 to GND) -> R84/R85 220 R
1206 -> wire.  A PWM wire shorted to 12 V (e.g. pod yellow on pad 3) puts 29 mA into the Zener and 0.19 W into the 1206.  The 330 R
holds the buffer's output clamp current inside IOK = 20 mA even with +5V off (6 V - 0.6 V) / 330 =
16 mA.  The pod's PWM input is 2.4 k to black (measured 2026-12-02): 550 R in series gives
5 V x 2.4 k / 2.95 k = 4.07 V high at 1.7 mA, against Oxford's ~4.2 V.""",
"""HARNESS (pod trunk, 2026-12-28): one 5-core 1.0 mm2 cable for both pods.  J10.1 RED -> left pod red + yellow, J10.2 WHITE ->
both pods' black (spliced at the breakout: one broken return loses both pods), J10.3 GREEN -> left blue, J11.1 YELLOW -> right
pod red + yellow, J11.2 BROWN -> right blue.  hardware/docs/wiring-guide.md.""")

note("""|HARNESS TAILS (D5) -- SOLDERED WIRE, NOT CONNECTORS
Front trunk: J3 (1.0 mm2) FL_DRL, FL_IND, FR_DRL, FR_IND + J12 (2.0 mm2) GND.  Two cores spare.
Rear trunk: J4 (1.0 mm2) RL_DRL, RL_IND, RL_BRK + J5 (1.0 mm2) RR_DRL, RR_IND, RR_BRK + J13 (2.0 mm2) GND.
J8: CAN twisted pair.""",
"""Each trunk is one 7-core trailer cable (6 x 1.0 + 1 x 2.0 mm2, 8.3 mm sheath) through one gland; it
splits across tails only because KiCad's relief footprints have one hole size each.  The 2.0 mm2 core
is the trunk's return.  Spare front cores: cut back and sealed at both ends.  The MT 090 joints sit
out on the harness, near the lamps.  The _Relief footprints' second, unplated hole per conductor is
the strain relief: nothing else mechanically restrains these wires.""")

# ================================================================ emit
def fs(x):
    s = ("%.4f" % x).rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"

out = []
A = out.append
A("(kicad_sch")
A("\t(version 20260306)")
A('\t(generator "eeschema")')
A('\t(generator_version "10.0")')
A('\t(uuid "%s")' % SHEET_UUID)
A('\t(paper "A2")')
A("\t(title_block")
A('\t\t(title "outputs")')
A("\t)")
A("\t(lib_symbols")
for b in LIBS:
    A(b)
A("\t)")

for i, txt in enumerate(NOTES):
    for ln in txt.split("\n"):
        assert len(ln) <= NOTEW, (len(ln), ln)
    NOTES[i] = (txt, round(len(txt.split("\n")) * 1.48 + 2.0, 2))
ny = 13.0
for txt, h in NOTES:
    esc = txt.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    A('\t(text_box "%s"' % esc)
    A("\t\t(exclude_from_sim no)")
    A("\t\t(at 460.0 %s 0)" % fs(ny))
    A("\t\t(size 103.19 %s)" % fs(h))
    A("\t\t(margins 0.9525 0.9525 0.9525 0.9525)")
    A("\t\t(stroke")
    A("\t\t\t(width 0)")
    A("\t\t\t(type default)")
    A("\t\t)")
    A("\t\t(fill")
    A("\t\t\t(type none)")
    A("\t\t)")
    A("\t\t(effects")
    A("\t\t\t(font")
    A("\t\t\t\t(size 0.8 0.8)")
    A("\t\t\t)")
    A("\t\t\t(justify left top)")
    A("\t\t)")
    A('\t\t(uuid "%s")' % U("note%.2f" % ny))
    A("\t)")
    ny = round(ny + h + 1.5, 2)
assert ny < 400.0, "notes overflow: %s" % ny

for p in sorted(set(NOCONN)):
    A("\t(no_connect")
    A("\t\t(at %s %s)" % (fs(p[0]), fs(p[1])))
    A('\t\t(uuid "%s")' % U("nc%s,%s" % p))
    A("\t)")

for p in sorted(set(JUNCS)):
    A("\t(junction")
    A("\t\t(at %s %s)" % (fs(p[0]), fs(p[1])))
    A("\t\t(diameter 0)")
    A("\t\t(color 0 0 0 0)")
    A('\t\t(uuid "%s")' % U("j%s,%s" % p))
    A("\t)")

for a, b in WIRES:
    A("\t(wire")
    A("\t\t(pts")
    A("\t\t\t(xy %s %s) (xy %s %s)" % (fs(a[0]), fs(a[1]), fs(b[0]), fs(b[1])))
    A("\t\t)")
    A("\t\t(stroke")
    A("\t\t\t(width 0)")
    A("\t\t\t(type default)")
    A("\t\t)")
    A('\t\t(uuid "%s")' % U("w%s,%s-%s,%s" % (a[0], a[1], b[0], b[1])))
    A("\t)")

for name, x, y, rot in LABELS:
    A('\t(label "%s"' % name)
    A("\t\t(at %s %s %d)" % (fs(x), fs(y), rot))
    A("\t\t(effects")
    A("\t\t\t(font")
    A("\t\t\t\t(size 1.27 1.27)")
    A("\t\t\t)")
    A("\t\t\t(justify %s bottom)" % ("right" if rot in (180, 270) else "left"))
    A("\t\t)")
    A('\t\t(uuid "%s")' % U("l%s%s%s" % (name, x, y)))
    A("\t)")

for name, shape, x, y, rot in HLABELS:
    A('\t(hierarchical_label "%s"' % name)
    A("\t\t(shape %s)" % shape)
    A("\t\t(at %s %s %d)" % (fs(x), fs(y), rot))
    A("\t\t(effects")
    A("\t\t\t(font")
    A("\t\t\t\t(size 1.27 1.27)")
    A("\t\t\t)")
    A("\t\t\t(justify %s)" % ("right" if rot == 180 else "left"))
    A("\t\t)")
    A('\t\t(uuid "%s")' % U("h%s%s%s" % (name, x, y)))
    A("\t)")

for s in SYMS:
    A("\t(symbol")
    A('\t\t(lib_id "%s")' % s["libid"])
    A("\t\t(at %s %s %d)" % (fs(s["x"]), fs(s["y"]), s["rot"]))
    A("\t\t(unit %d)" % s["unit"])
    A("\t\t(body_style 1)")
    A("\t\t(exclude_from_sim no)")
    A("		(in_bom %s)" % ("yes" if fpmap.in_bom(s["ref"]) else "no"))
    A("\t\t(on_board yes)")
    A("\t\t(in_pos_files yes)")
    A("\t\t(dnp %s)" % ("yes" if s["dnp"] else "no"))
    A('\t\t(uuid "%s")' % U("s" + s["key"]))
    props = list(s["fields"])
    have = {p[0] for p in props}
    if "Reference" not in have:
        props.insert(0, ("Reference", s["ref"], s["x"], s["y"] - 2.54, 0))
    if "Value" not in have:
        props.insert(1, ("Value", s["val"], s["x"], s["y"] + 2.54, 0))
    for extra in ("Footprint", "Datasheet", "Description"):
        _v = fpmap.fp(s["ref"]) if extra == "Footprint" else (
            "" if extra != "Description" else s["desc"])
        props.append((extra, _v, s["x"], s["y"], 0, True))
    for p in props:
        nm, val, px, py, pa = p[:5]
        hide = len(p) > 5 and p[5]
        if nm in ("Footprint", "Datasheet", "Description"):
            hide = True
        A('\t\t(property "%s" "%s"' % (nm, val.replace("\\", "\\\\").replace('"', '\\"')))
        A("\t\t\t(at %s %s %d)" % (fs(px), fs(py), pa))
        if hide:
            A("\t\t\t(hide yes)")
        A("\t\t\t(show_name no)")
        A("\t\t\t(do_not_autoplace no)")
        A("\t\t\t(effects")
        A("\t\t\t\t(font")
        A("\t\t\t\t\t(size 1.27 1.27)")
        A("\t\t\t\t)")
        if nm in ("Reference", "Value"):
            A("\t\t\t\t(justify left)")
        A("\t\t\t)")
        A("\t\t)")
    for n in s["pinnums"]:
        A('\t\t(pin "%s"' % n)
        A('\t\t\t(uuid "%s")' % U("p%s.%s" % (s["key"], n)))
        A("\t\t)")
    A("\t\t(instances")
    A('\t\t\t(project "mccan"')
    A('\t\t\t\t(path "%s"' % INST_PATH)
    A('\t\t\t\t\t(reference "%s")' % s["ref"])
    A("\t\t\t\t\t(unit %d)" % s["unit"])
    A("\t\t\t\t)")
    A("\t\t\t)")
    A("\t\t)")
    A("\t)")

A(")")

import kicanon
_text = kicanon.canonicalise("\n".join(out) + "\n")
open(os.path.join(HW, "sheets", "outputs.kicad_sch"), "w",
     encoding="utf-8", newline="\n").write(_text)
print("symbols:", len(SYMS), " wires:", len(WIRES), " junctions:", len(set(JUNCS)),
      " no-connects:", len(set(NOCONN)), " labels:", len(LABELS),
      " hlabels:", len(HLABELS), " notes end y:", ny)
