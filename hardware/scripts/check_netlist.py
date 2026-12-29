"""Netlist assertions: the test suite for the phase-A board schematic.

Encodes the electrical intent of decisions D1-D6 (plan 2026-10-18-board-schematic-phase-a) as
checks over the exported KiCad netlist.  Sheets are regenerated until every group passes.

    python check_netlist.py [--only GROUP ...] [NETLIST]

NETLIST defaults to ../output/netlist.net.  Prints "PASS <group>" or each failure; exit 0 only
when every selected check passes.

Conventions
  * Net names are stripped of their sheet/root prefix (/mcu_can/CAN_RXD -> CAN_RXD).  Two
    netlist nets that collapse to one bare name are reported (group `deleted`), not hidden.
  * A "resistor from NET to X" is a non-DNP part whose ref starts with R, with one pin on NET
    and the other on X.  A DNP resistor is not a pull-down.
  * Diode pins are told apart by pinfunction (K_1 / A_2); FET pins by G / S / D.
  * Chip pad numbers and application values come from quadpins; nothing is re-typed here.
"""
import argparse
import os
import re
import sys
from collections import defaultdict, namedtuple

import quadpins
from quadpins import PINS

Part = namedtuple("Part", "value footprint dnp")

SUPPLIES = ("+3V3_ALW", "+5V", "VBAT", "VBAT_PROT")


class Netlist:
    def __init__(self):
        self.nets = {}                    # bare name -> {"U5.7", ...}
        self.parts = {}                   # ref -> Part
        self.pin_net = {}                 # (ref, pin) -> bare net name
        self.pinfunc = {}                 # (ref, pin) -> pinfunction string ("" if none)
        self.collisions = []              # (bare, [raw names])
        self.part_pins = defaultdict(dict)  # ref -> {pin: bare net name}

    def net_of(self, ref, pin):
        return self.pin_net.get((ref, pin))

    def pins_of(self, ref, func_prefix):
        """Pin numbers of `ref` whose pinfunction (before the trailing _<pad>) starts with prefix."""
        out = []
        for (r, p), f in self.pinfunc.items():
            if r == ref and _func_name(f).startswith(func_prefix):
                out.append(p)
        return sorted(out, key=lambda x: (len(x), x))


def _func_name(f):
    return re.sub(r"_[^_]*$", "", f) if "_" in f else f


def bare(name):
    return name.rsplit("/", 1)[-1] if name.startswith("/") else name


def load(path):
    text = open(path, encoding="utf-8").read()
    nl = Netlist()
    c0, c1 = text.index("(components"), text.index("(libparts")
    for block in re.split(r"\n\t\t\(comp\b", text[c0:c1])[1:]:
        ref = re.search(r'\(ref "([^"]+)"\)', block).group(1)
        value = re.search(r'\(value "([^"]*)"\)', block)
        fp = re.search(r'\(footprint "([^"]*)"\)', block)
        dnp = re.search(r'\(property\s*\(name "dnp"\)', block) is not None
        nl.parts[ref] = Part(value.group(1) if value else "", fp.group(1) if fp else "", dnp)
    raw = defaultdict(list)
    n0 = text.index("\n\t(nets")
    for block in re.split(r"\n\t\t\(net\b", text[n0:])[1:]:
        rawname = re.search(r'\(name "([^"]*)"\)', block).group(1)
        b = bare(rawname)
        raw[b].append(rawname)
        members = nl.nets.setdefault(b, set())
        for m in re.finditer(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)(?:\s*\(pinfunction "([^"]*)"\))?',
                             block):
            ref, pin, func = m.group(1), m.group(2), m.group(3) or ""
            members.add("%s.%s" % (ref, pin))
            nl.pin_net[(ref, pin)] = b
            nl.pinfunc[(ref, pin)] = func
            nl.part_pins[ref][pin] = b
    nl.collisions = sorted((b, r) for b, r in raw.items() if len(r) > 1)
    return nl


# ------------------------------------------------------------------ helpers
def norm(v):
    return re.sub(r"[\s_]", "", v).lower()


def _tokens(v):
    """Whitespace tokens, lower-cased; a capacitance token loses its trailing F (100nF == 100n)."""
    out = []
    for t in v.lower().split():
        if re.fullmatch(r"\d+(\.\d+)?[pnumµ]f", t):
            t = t[:-1]
        out.append(t)
    return out


def value_is(nl, ref, want):
    """Exact match of the leading value token, and of any further tokens `want` names.

    "47k" does not match "147k"; want "100nF" matches "100nF 100V" (extra voltage token allowed
    when want omits it); want "100nF 100V" requires that voltage token exactly.
    """
    if ref not in nl.parts:
        return False
    have, need = _tokens(nl.parts[ref].value), _tokens(want)
    return bool(need) and have[:len(need)] == need


def resistors_between(nl, net, other, value=None):
    """Refs of live resistors with one pin on `net` and the other on `other`."""
    out = []
    for ref, pins in nl.part_pins.items():
        if not re.fullmatch(r"R\d+", ref) or nl.parts[ref].dnp or len(pins) != 2:
            continue
        a, b = pins.values()
        if {a, b} == {net, other} and a != b:
            if value is None or value_is(nl, ref, value):
                out.append(ref)
    return sorted(out)


def resistors_on(nl, net):
    """[(ref, other-net)] for live resistors with exactly one pin on `net`."""
    out = []
    for ref, pins in nl.part_pins.items():
        if not re.fullmatch(r"R\d+", ref) or nl.parts[ref].dnp or len(pins) != 2:
            continue
        a, b = pins.values()
        if a == net and b != net:
            out.append((ref, b))
        elif b == net and a != net:
            out.append((ref, a))
    return sorted(out)


def members(nl, net):
    return nl.nets.get(net, set())


def is_open(nl, ref, pin):
    n = nl.net_of(ref, pin)
    return n is None or n.startswith("unconnected-")


def has_part(nl, ref):
    return ref in nl.parts


def expect_pin(nl, ref, pin, net, label=""):
    """Failure list for 'ref.pin must be on net'."""
    if not has_part(nl, ref):
        return ["%s.%s should be on %s%s: part %s is not in the netlist" % (ref, pin, net, label, ref)]
    got = nl.net_of(ref, pin)
    if got != net:
        return ["%s.%s should be on %s%s, found %s" % (ref, pin, net, label, got)]
    return []


# ------------------------------------------------------------------ data from the plan
CHIPS = {  # D1
    "U11": ("A", ["FL_DRL", "FL_IND", "RL_DRL", "RL_IND"]),
    "U12": ("B", ["FR_DRL", "FR_IND", "RR_DRL", "RR_IND"]),
    "U13": ("C", ["RL_BRK", "RR_BRK", None, None]),
}

MCU_PADS = {  # D2: bare net -> U5 pad
    "OUT_FL_DRL": "10", "OUT_FL_IND": "11", "OUT_FR_DRL": "8", "OUT_FR_IND": "9",
    "OUT_RL_DRL": "12", "OUT_RL_IND": "27", "OUT_RL_BRK": "28", "OUT_RR_DRL": "30",
    "OUT_RR_IND": "31", "OUT_RR_BRK": "33", "OUT_AUX_L": "36", "OUT_AUX_R": "37",
    "EN_5V": "26", "AUX_PWM": "16", "CAN_STB": "13", "CAN_RXD": "7",
    "DIAG_EN": "24", "DIAG_SEL0": "29", "DIAG_SEL1": "23",
    "SNS_A": "6", "SNS_B": "4", "SNS_C": "5", "AUX_PWM_R": "14",
    "BOOT_N": "25", "EN_MCU": "3", "UART_RX": "34", "UART_TX": "35",
}

HARNESS = {  # D5: ref -> (footprint, [net per pin 1..n])
    "J1": ("SolderWire-1.5sqmm_1x02_P6mm_D1.7mm_OD3mm_Relief", ["FEED_P", "GND_IN"]),
    # Lamp trunks (2026-12-26): two 7-core trailer cables, 6 x 1.0 + 1 x 2.0 mm2; the 2.0 mm2
    # core is each trunk's return, on its own tail.
    "J3": ("MCCAN_SolderWire-1sqmm_1x04_P5.4mm_D1.4mm_OD2.7mm_Relief12.6mm",
           ["FL_DRL", "FL_IND", "FR_DRL", "FR_IND"]),
    "J12": ("MCCAN_SolderWire-2sqmm_1x01_D2mm_OD3.9mm_Relief12mm", ["GND"]),
    "J4": ("MCCAN_SolderWire-1sqmm_1x03_P5.4mm_D1.4mm_OD2.7mm_Relief12.6mm",
           ["RL_DRL", "RL_IND", "RL_BRK"]),
    "J5": ("MCCAN_SolderWire-1sqmm_1x03_P5.4mm_D1.4mm_OD2.7mm_Relief12.6mm",
           ["RR_DRL", "RR_IND", "RR_BRK"]),
    "J13": ("MCCAN_SolderWire-2sqmm_1x01_D2mm_OD3.9mm_Relief12mm", ["GND"]),
    # Pod trunk (2026-12-28): one 5-core 1.0 mm2 cable for both pods, one core per net.  The
    # shared return rides J10 pad 2 (inside R_B), as each pod's own return used to.
    "J10": ("SolderWire-1sqmm_1x03_P5.4mm_D1.4mm_OD2.7mm_Relief",
            ["POD_L_P", "GND_IN", "POD_L_PWM"]),
    "J11": ("SolderWire-1sqmm_1x02_P5.4mm_D1.4mm_OD2.7mm_Relief",
            ["POD_R_P", "POD_R_PWM"]),
}


# ------------------------------------------------------------------ group: deleted
def chk_net_name_collisions(nl):
    return ["net name collision: %s is the bare name of %s" % (b, ", ".join(r)) for b, r in nl.collisions]


def chk_deleted_parts(nl):
    gone = ["LM51571-Q1", "DML3017LDC", "PCA9685PW/Q900", "ADG706", "NX5020UNBKS",
            "1206L050/24", "TPS4H160BQPWPRQ1", "74AHCT2G126DC", "LTC4380HMS-2", "IPT007N06N",
            "SMBJ24A"]
    # LTC4380HMS-2 / IPT007N06N / SMBJ24A joined it 2026-12-11: the single feed removed the eFuse.
    # TPS4H160BQPWPRQ1 joined it 2026-11-13: no stock at JLCPCB/LCSC; owner chose TPS4HC120A-Q1.
    # BTS7008-2EPA left this list 2026-11-13: it came back as the pod switch U14 (aux stage).
    return ["deleted part still present: %s value %s" % (ref, p.value)
            for ref, p in sorted(nl.parts.items()) if p.value in gone]


def chk_deleted_nets(nl):
    gone = ["+24V", "+3V3_SW", "EN_BOOST", "EN_3V3SW", "EN_DIAG", "IGN_IN", "IGN_SENSE",
            "I2C_SDA", "I2C_SCL", "MUX_S0", "MUX_S1", "MUX_S2", "MUX_S3", "RGB_ISNS",
            "ISNS_DEN", "PWM_DEN_A", "PWM_DEN_B", "DEN_DSEL", "THER_A", "THER_B", "THER_C"]
    return ["deleted net still present: %s" % n for n in gone if n in nl.nets]


def chk_deleted_refs(nl):
    return ["deleted ref still present: %s (value %s)" % (r, nl.parts[r].value)
            for r in ("R23", "J6", "J7", "R65", "R66", "R67",
                      # the second feed and the eFuse, gone 2026-12-11 (single feed)
                      "J9", "NT1", "U10", "Q10", "Q11", "Q12", "D2", "D21", "D22", "D23",
                      "C62", "C63", "C64", "C65", "R100", "R101", "R102", "R103", "R104",
                      "R105", "R106", "R107", "TP30") if r in nl.parts]


QUAD_PART = "TPS4HC120AQDGQRQ1"          # 2026-11-13, owner decision (JLCPCB stock)
QUAD_FP = "mccan:TI_DGQ0028C"


def chk_quad_part(nl):
    """Independent of quadpins.py: the quads are the TPS4HC120A-Q1 on TI's DGQ land pattern,
    and its LPM status pin (pad 10) and FLT (pad 9) are left open."""
    f = []
    for ref in ("U11", "U12", "U13"):
        p = nl.parts.get(ref)
        if p is None:
            f.append("%s missing" % ref)
            continue
        if p.value != QUAD_PART:
            f.append("%s is %s, want %s" % (ref, p.value, QUAD_PART))
        if p.footprint != QUAD_FP:
            f.append("%s footprint %s, want %s" % (ref, p.footprint, QUAD_FP))
        for pad, what in (("10", "LPM"), ("9", "FLT")):
            n = nl.net_of(ref, pad)
            if n is not None and not n.startswith("unconnected-"):
                f.append("%s.%s (%s) should be open, found %s" % (ref, pad, what, n))
        for pad, net in (("13", "GND"), ("29", "GND")):
            n = nl.net_of(ref, pad)
            if n != net:
                f.append("%s.%s should be on %s, found %s" % (ref, pad, net, n))
    return f


# ------------------------------------------------------------------ group: feed
# The single feed (2026-12-11): J1 -> Q13 || Q14 -> VBAT_PROT (D25, C66) -> pods (U14) and
# F1 -> VBAT_FUSED -> L2 -> VBAT_F -> L1 -> VBAT.  GND_IN is the connector side of L2.
def chk_feed_nets(nl):
    f = []
    for n in ("VBAT", "VBAT_PROT", "VBAT_FUSED", "VBAT_F", "FEED_P", "GATE_RP", "GND_IN"):
        if n not in nl.nets:
            f.append("net %s does not exist" % n)
    for n in ("VBAT_B", "GND_B", "FEED_B_P", "GATE_B", "MID", "SNS", "VCC10"):
        if n in nl.nets:
            f.append("net %s survives the single feed" % n)
    return f


def chk_feed_no_bypass(nl):
    """Nothing but F1 joins VBAT_PROT to the logic branch, and nothing but L2 / R3 joins the
    two grounds -- a part across either would bypass the fuse or the choke."""
    f = []
    logic = {"VBAT_FUSED", "VBAT_F", "VBAT", "VLOGIC_IN"}
    for ref, pins in sorted(nl.part_pins.items()):
        nets = set(pins.values())
        if "VBAT_PROT" in nets and nets & logic and ref != "F1":
            f.append("%s joins VBAT_PROT to %s (only F1 may)" % (ref, sorted(nets & logic)))
        if "GND_IN" in nets and "GND" in nets and ref not in ("L2", "R3"):
            f.append("%s has pins on GND_IN and GND (only L2 winding B and R3 may)" % ref)
    return f


def chk_q13(nl):
    """Q13 and Q14: two SQJ461EP in parallel (Task 6 tally, owner 2026-11-14).

    One SQJ461EP at 6.4 A runs its junction to 128-153 C at 85 C ambient (enclosure.md s.9);
    two in parallel share the single feed's 7.5 A night load, 3.75 A each.  Both must sit
    D/S/G on the same nets: drain on the connector, source on the protected rail.
    """
    f = []
    for ref in ("Q13", "Q14"):
        if not has_part(nl, ref):
            f.append("%s (SQJ461EP) is not in the netlist" % ref)
            continue
        if not value_is(nl, ref, "SQJ461EP"):
            f.append("%s value is %r, want SQJ461EP" % (ref, nl.parts[ref].value))
        for role, net in (("D", "FEED_P"), ("S", "VBAT_PROT"), ("G", "GATE_RP")):
            pins = nl.pins_of(ref, role)
            if not pins:
                f.append("%s has no %s pin (pinfunction)" % (ref, role))
            for p in pins:
                if nl.net_of(ref, p) != net:
                    f.append("%s.%s (%s) should be on %s, found %s"
                             % (ref, p, role, net, nl.net_of(ref, p)))
    return f


def _diode(nl, ref, token, k_net, a_net):
    if not has_part(nl, ref):
        return ["%s (%s) is not in the netlist" % (ref, token)]
    f = []
    if not value_is(nl, ref, token):
        f.append("%s value is %r, want %s" % (ref, nl.parts[ref].value, token))
    for role, net in (("K", k_net), ("A", a_net)):
        pins = nl.pins_of(ref, role)
        if not pins:
            f.append("%s has no %s pin (pinfunction)" % (ref, role))
        for p in pins:
            if nl.net_of(ref, p) != net:
                f.append("%s.%s (%s) should be on %s, found %s"
                         % (ref, p, role, net, nl.net_of(ref, p)))
    return f


def chk_gate_network(nl):
    f = []
    if not has_part(nl, "R108"):
        f.append("R108 (100k GATE_RP-GND_IN) is not in the netlist")
    else:
        if not value_is(nl, "R108", "100k"):
            f.append("R108 value is %r, want 100k" % nl.parts["R108"].value)
        if "R108" not in resistors_between(nl, "GATE_RP", "GND_IN"):
            f.append("R108 is not between GATE_RP and GND_IN")
    return f + _diode(nl, "D24", "MMSZ5245B", "VBAT_PROT", "GATE_RP")


def chk_tvs(nl):
    f = _diode(nl, "D25", "SMBJ18A", "VBAT_PROT", "GND_IN")
    tvs = [r for r, p in nl.parts.items() if "SMBJ" in p.value]
    if tvs != ["D25"]:
        f.append("the board should carry exactly one TVS (D25), found %s" % sorted(tvs))
    return f


def chk_c66(nl):
    if not has_part(nl, "C66"):
        return ["C66 (100 nF VBAT_PROT-GND_IN) is not in the netlist"]
    f = []
    if not value_is(nl, "C66", "100nF 100V"):
        f.append("C66 value is %r, want 100nF 100V" % nl.parts["C66"].value)
    got = set(nl.part_pins["C66"].values())
    if got != {"VBAT_PROT", "GND_IN"}:
        f.append("C66 should sit between VBAT_PROT and GND_IN, found %s" % sorted(got))
    return f


def chk_f1(nl):
    """F1, 3 A slow-blow (4 A until 2026-12-25), is the logic branch's only overcurrent element (2026-12-11)."""
    if not has_part(nl, "F1"):
        return ["F1 (3 A slow-blow, VBAT_PROT -> VBAT_FUSED) is not in the netlist"]
    f = []
    if not value_is(nl, "F1", "0452003.MRL"):
        f.append("F1 value is %r, want 0452003.MRL" % nl.parts["F1"].value)
    if set(nl.part_pins["F1"].values()) != {"VBAT_PROT", "VBAT_FUSED"}:
        f.append("F1 should sit between VBAT_PROT and VBAT_FUSED, found %s"
                 % sorted(nl.part_pins["F1"].items()))
    if "NANO2" not in nl.parts["F1"].footprint:
        f.append("F1 footprint is %r, want the Littelfuse NANO2 land pattern" % nl.parts["F1"].footprint)
    return f


def chk_l2(nl):
    """L2 winding A carries the fused feed, winding B the return: GND_IN in, GND out."""
    f = []
    for pin, net in (("1", "VBAT_FUSED"), ("4", "VBAT_F"), ("2", "GND_IN"), ("3", "GND")):
        f += expect_pin(nl, "L2", pin, net)
    return f


def chk_gnd_in_members(nl):
    # the connector, the feed's own parts, the pod returns and U14's supply capacitors, and
    # L2 winding B / R3 (the only way across to board GND)
    want = {"J1", "R108", "D25", "C66", "J10", "C67", "C68", "C69", "C70", "L2", "R3"}
    if "GND_IN" not in nl.nets:
        return ["net GND_IN does not exist"]
    # test pads (TPn) are bare copper, checked by the testpoints group; they carry no current
    got = {m.split(".")[0] for m in nl.nets["GND_IN"]} - {r for r in
           (m.split(".")[0] for m in nl.nets["GND_IN"]) if re.fullmatch(r"TP\d+", r)}
    f = []
    if got != want:
        f.append("GND_IN should hold only %s, found %s" % (sorted(want), sorted(nl.nets["GND_IN"])))
    if "J1.2" not in nl.nets["GND_IN"]:
        f.append("J1.2 is not on GND_IN")
    return f


# ------------------------------------------------------------------ group: rails
def chk_en_5v(nl):
    if "EN_5V" not in nl.nets:
        return ["net EN_5V does not exist (U5.26 + buck EN/UVLO + pull-down to GND)"]
    f = []
    m = nl.nets["EN_5V"]
    if "U5.26" not in m:
        f.append("EN_5V does not contain U5.26")
    en = [x for x in m
          if _func_name(nl.pinfunc.get(tuple(x.split(".", 1)), "")).startswith("EN/UVLO")]
    if not en:
        f.append("EN_5V does not reach a buck EN/UVLO pin")
    if not resistors_between(nl, "EN_5V", "GND"):
        f.append("EN_5V has no resistor to GND (enable nets carry an external pull-down)")
    return f


def chk_5v_reaches_u6(nl):
    pins = nl.pins_of("U6", "VCC") if has_part(nl, "U6") else []
    if not pins:
        return ["U6 has no VCC pin"]
    return [] if all(nl.net_of("U6", p) == "+5V" for p in pins) else \
        ["U6 VCC is on %s, want +5V" % [nl.net_of("U6", p) for p in pins]]


# ------------------------------------------------------------------ group: mcu
def chk_mcu_rows(nl):
    f = []
    for net, pad in sorted(MCU_PADS.items()):
        if net not in nl.nets:
            f.append("net %s does not exist (want U5.%s)" % (net, pad))
        elif "U5.%s" % pad not in nl.nets[net]:
            others = sorted(x for x in nl.nets[net] if x.startswith("U5."))
            f.append("U5.%s is not on %s (net holds U5 pins %s; U5.%s is on %s)"
                     % (pad, net, others, pad, nl.net_of("U5", pad)))
    return f


def chk_io12_strap(nl):
    # GPIO 12 (MTDI) must read low at reset or the module selects 1.8 V flash.  It is also
    # AUX_PWM_R, so nothing on the net may pull it up.
    f = []
    if not resistors_between(nl, "AUX_PWM_R", "GND"):
        f.append("AUX_PWM_R (GPIO 12 strap) has no resistor to GND")
    for r, o in resistors_on(nl, "AUX_PWM_R"):
        if o in SUPPLIES:
            f.append("AUX_PWM_R (GPIO 12 strap) has pull-up %s to %s" % (r, o))
    return f


def chk_txd_listen_only(nl):
    f = []
    n = nl.net_of("U6", "1") if has_part(nl, "U6") else None
    if n is None:
        return ["U6.1 (TXD) is unconnected or U6 missing"]
    u5 = sorted(x for x in members(nl, n) if x.startswith("U5."))
    if u5:
        f.append("U6.1 (TXD) net %s reaches U5 pins %s (listen-only must be hardware-enforced)"
                 % (n, u5))
    if not resistors_between(nl, n, "+3V3_ALW"):
        f.append("U6.1 (TXD) net %s has no resistor to +3V3_ALW (R24)" % n)
    return f


def chk_can_stb_pullup(nl):
    if not resistors_between(nl, "CAN_STB", "+3V3_ALW"):
        return ["CAN_STB has no resistor to +3V3_ALW (R25, standby by default)"]
    return []


# ------------------------------------------------------------------ group: outputs
def _chip_cells():
    for ref, (sns, fns) in CHIPS.items():
        for i, fn in enumerate(fns, 1):
            yield ref, sns, i, fn


def _pulldown(nl, net, what):
    if not resistors_between(nl, net, "GND", quadpins.R_IN_PULLDOWN):
        return ["%s: net %s has no %s resistor to GND" % (what, net, quadpins.R_IN_PULLDOWN)]
    return []


def chk_chips_present(nl):
    return ["%s (TPS4HC120A quad) is not in the netlist" % r for r in CHIPS if not has_part(nl, r)]


def chk_signal_channels(nl):
    f = []
    for ref, sns, ch, fn in _chip_cells():
        if not has_part(nl, ref):
            continue
        in_pin = PINS["IN%d" % ch][0]
        in_net = nl.net_of(ref, in_pin)
        tag = "%s IN%d (pad %s)" % (ref, ch, in_pin)
        if fn is None:                                   # spare channel
            if in_net is None or in_net.startswith("unconnected-"):
                f.append("%s: spare input is floating, needs a %s pull-down" % (tag, quadpins.R_IN_PULLDOWN))
            else:
                f += _pulldown(nl, in_net, tag + " (spare)")
            for p in PINS["OUT%d" % ch]:
                if not is_open(nl, ref, p):
                    f.append("%s.%s (OUT%d, spare) should be unconnected, found %s"
                             % (ref, p, ch, nl.net_of(ref, p)))
            continue
        out = "OUT_" + fn
        pad = MCU_PADS[out]
        m = members(nl, out)
        if not m:
            f.append("%s: net %s does not exist" % (tag, out))
        else:
            rs = [x for x in m if re.fullmatch(r"R\d+", x.split(".")[0])]
            others = sorted(x for x in m if x != "U5." + pad and x not in rs)
            if "U5." + pad not in m:
                f.append("%s should hold U5.%s" % (out, pad))
            if len(rs) != 1:
                f.append("%s should hold exactly one series resistor, found %s" % (out, sorted(rs)))
            if others:
                f.append("%s holds %s besides U5.%s and the series resistor" % (out, others, pad))
            for x in rs:
                r = x.split(".")[0]
                if not value_is(nl, r, quadpins.R_IN_SERIES):
                    f.append("%s series resistor %s is %r, want %s"
                             % (out, r, nl.parts[r].value, quadpins.R_IN_SERIES))
            far = {o for r, o in resistors_on(nl, out)}
            if in_net is None:
                f.append("%s is unconnected, want a net with the %s series resistor" % (tag, out))
            elif in_net not in far:
                f.append("%s is on %s, which is not the far side of the %s series resistor (%s)"
                         % (tag, in_net, out, sorted(far)))
            else:
                f += _pulldown(nl, in_net, tag)
        outs = PINS["OUT%d" % ch]
        for p in outs:
            if nl.net_of(ref, p) != fn:
                f.append("%s.%s (OUT%d) should be on %s, found %s" % (ref, p, ch, fn, nl.net_of(ref, p)))
    return f


# Aux stage (2026-11-13, spec: docs/superpowers/specs/2026-11-13-aux-stage-design.md).
# U14 BTS7008-2EPA: pins 2 IN0, 6 IN1, 3 DEN, 5 DSEL, 4 IS, 1 GND, 15 VS (EP),
# 12-14 OUT0, 8-10 OUT1, 7/11 n.c.
# Pod PWM buffers (2026-11-13, 74AHCT2G126DC had no stock): U15 = left, U16 = right, each a
# Nexperia 74AHCT1G126GV, SOT-23-5 (Rev. 1.0 Table 2): 1 OE, 2 A, 3 GND, 4 Y, 5 VCC.
BUF_PART, BUF_FP = "74AHCT1G126GV", "Package_TO_SOT_SMD:SOT-23-5"
AUX = {  # side -> (GPIO net, IN net, U14 IN pin, U14 OUT pins, pod net, buffer, PWM net)
    "L": ("OUT_AUX_L", "IN_AUX_L", "2", ("12", "13", "14"), "POD_L_P", "U15", "POD_L_PWM"),
    "R": ("OUT_AUX_R", "IN_AUX_R", "6", ("8", "9", "10"), "POD_R_P", "U16", "POD_R_PWM"),
}


def chk_aux_outputs(nl):
    f = []
    for ref in ("U14", "U15", "U16"):
        if not has_part(nl, ref):
            f.append("%s (aux stage) is not in the netlist" % ref)
    if f:
        return f
    for ref in ("U15", "U16"):
        p = nl.parts[ref]
        if p.value != BUF_PART or p.footprint != BUF_FP:
            f.append("%s is %s on %s, want %s on %s" % (ref, p.value, p.footprint, BUF_PART, BUF_FP))
        a_net = "AUX_PWM" if ref == "U15" else "AUX_PWM_R"
        for pin, net in (("2", a_net), ("5", "+5V"), ("3", "GND")):
            f += expect_pin(nl, ref, pin, net)
    for side, (gpio, in_net, in_pin, out_pins, pod, buf, yel) in AUX.items():
        oe, y = "1", "4"
        pad = MCU_PADS[gpio]
        m = members(nl, gpio)
        want = {"U5." + pad, buf + "." + oe}
        rs = sorted(x for x in m if re.fullmatch(r"R\d+", x.split(".")[0]))
        others = sorted(x for x in m if x not in want and x not in rs)
        if not want <= m:
            f.append("%s should hold %s, found %s" % (gpio, sorted(want), sorted(m)))
        if others:
            f.append("%s holds %s besides %s and its series resistor" % (gpio, others, sorted(want)))
        far = [o for r, o in resistors_on(nl, gpio) if value_is(nl, r, quadpins.R_IN_SERIES)]
        if far != [in_net]:
            f.append("%s should reach %s through one %s series resistor, found %s"
                     % (gpio, in_net, quadpins.R_IN_SERIES, far))
        f += expect_pin(nl, "U14", in_pin, in_net)
        f += _pulldown(nl, in_net, "U14 IN" + side)
        for p in out_pins:
            f += expect_pin(nl, "U14", p, pod)
        # PWM: U15 Y -> series R -> clamp node (Zener K to GND, pull-down) -> series R -> yel
        ynode = nl.net_of(buf, y)
        nodes = [o for r, o in resistors_on(nl, ynode)] if ynode else []
        clamp = [n for n in nodes
                 if any(nl.net_of(d, "1") == n and nl.net_of(d, "2") == "GND"
                        for d in nl.parts if re.fullmatch(r"D\d+", d))]
        if len(clamp) != 1:
            f.append("%s.%s (%s): want one series resistor to a node clamped by a Zener to GND, "
                     "found nodes %s" % (buf, y, ynode, nodes))
        else:
            if not resistors_between(nl, clamp[0], "GND"):
                f.append("%s has no pull-down to GND (the pod PWM must idle low)" % clamp[0])
            if not resistors_between(nl, clamp[0], yel):
                f.append("%s does not reach %s through a series resistor" % (clamp[0], yel))
    for pin, net in (("15", "VBAT_PROT"), ("1", "GND")):
        f += expect_pin(nl, "U14", pin, net)
    for pin in ("3", "5"):                               # DEN, DSEL: diagnosis off, defined
        n = nl.net_of("U14", pin)
        if not n or not resistors_between(nl, n, "GND"):
            f.append("U14.%s (%s) is not pulled down to GND" % (pin, "DEN" if pin == "3" else "DSEL"))
    n = nl.net_of("U14", "4")
    if not n or not resistors_between(nl, n, "GND"):
        f.append("U14.4 (IS) has no RSENSE to GND (Infineon: required, > 820 Ohm)")
    for pin in ("7", "11"):
        if not is_open(nl, "U14", pin):
            f.append("U14.%s is n.c. but sits on %s" % (pin, nl.net_of("U14", pin)))
    if not resistors_between(nl, "AUX_PWM", "GND"):
        f.append("AUX_PWM has no pull-down to GND (GPIO 13 floats at reset)")
    for net in ("VBAT_PROT", "POD_L_P", "POD_R_P", "POD_L_PWM", "POD_R_PWM"):
        if any(m.split(".")[0] == "U5" for m in members(nl, net)):
            f.append("%s touches the ESP32 directly" % net)
    return f


def chk_sense(nl):
    f = []
    for ref, (sns, _) in CHIPS.items():
        if not has_part(nl, ref):
            continue
        pad = PINS["SNS"][0]
        n = nl.net_of(ref, pad)
        tag = "%s SNS (pad %s)" % (ref, pad)
        if n is None or n.startswith("unconnected-"):
            f.append("%s is unconnected" % tag)
            continue
        if not resistors_between(nl, n, "GND", quadpins.R_SNS):
            f.append("%s net %s has no %s resistor to GND" % (tag, n, quadpins.R_SNS))
        series = [r for r, o in resistors_on(nl, n) if o == "SNS_" + sns]
        if not series:
            f.append("%s net %s has no series resistor to SNS_%s" % (tag, n, sns))
        # Schottky clamp on SNS_x only: anode on SNS_x (ADC side of the series resistor, which
        # limits the clamp current from the 3.2-3.9 V fault level), cathode on +3V3_ALW.
        if not _clamp(nl, "SNS_" + sns):
            f.append("%s: no Schottky (anode SNS_%s, cathode +3V3_ALW) on SNS_%s" % (tag, sns, sns))
    return f


def _clamp(nl, net):
    for ref, pins in nl.part_pins.items():
        if not ref.startswith("D"):
            continue
        k = [p for p in pins if _func_name(nl.pinfunc[(ref, p)]) == "K"]
        a = [p for p in pins if _func_name(nl.pinfunc[(ref, p)]) == "A"]
        if k and a and all(pins[p] == "+3V3_ALW" for p in k) and all(pins[p] == net for p in a):
            return True
    return False


def chk_chip_pins(nl):
    f = []
    for ref in CHIPS:
        if not has_part(nl, ref):
            continue
        n = nl.net_of(ref, PINS["ILIM"][0])
        if n is None or not resistors_between(nl, n, "GND", quadpins.R_ILIM):
            f.append("%s ILIM (pad %s) net %s has no %s resistor to GND"
                     % (ref, PINS["ILIM"][0], n, quadpins.R_ILIM))
        if not is_open(nl, ref, PINS["LPM"][0]):
            f.append("%s LPM (pad %s) should be unconnected, found %s"
                     % (ref, PINS["LPM"][0], nl.net_of(ref, PINS["LPM"][0])))
        if not is_open(nl, ref, PINS["FAULT"][0]):
            f.append("%s FAULT (pad %s) should be unconnected, found %s"
                     % (ref, PINS["FAULT"][0], nl.net_of(ref, PINS["FAULT"][0])))
        f += expect_pin(nl, ref, PINS["EP"][0], "GND", " (EP)")
        for p in PINS["VS"]:
            f += expect_pin(nl, ref, p, "VBAT", " (VS)")
        for p in PINS["GND"]:
            f += expect_pin(nl, ref, p, "GND", " (GND)")
    return f


def chk_diag(nl):
    """R1: MCU-side DIAG_* = U5 pad + 4.7k series; chip-side DIAG_*_Q reaches all three chips."""
    f = []
    for mcu, chip_pin in (("DIAG_EN", "DIAG_EN"), ("DIAG_SEL0", "SEL0"), ("DIAG_SEL1", "SEL1")):
        q = mcu + "_Q"
        pad = MCU_PADS[mcu]
        m = members(nl, mcu)
        if not m:
            f.append("net %s does not exist" % mcu)
        else:
            rs = [x for x in m if re.fullmatch(r"R\d+", x.split(".")[0])]
            others = sorted(x for x in m if x != "U5." + pad and x not in rs)
            if others:
                f.append("%s holds %s besides U5.%s and its series resistor" % (mcu, others, pad))
            if len(rs) != 1:
                f.append("%s should hold exactly one series resistor, found %s" % (mcu, sorted(rs)))
            far = {o for r, o in resistors_on(nl, mcu)}
            if q not in far:
                f.append("%s series resistor does not lead to %s (leads to %s)" % (mcu, q, sorted(far)))
            for x in rs:
                r = x.split(".")[0]
                if not value_is(nl, r, quadpins.R_IN_SERIES):
                    f.append("%s series resistor %s is %r, want %s"
                             % (mcu, r, nl.parts[r].value, quadpins.R_IN_SERIES))
        qm = members(nl, q)
        if not qm:
            f.append("net %s does not exist" % q)
            continue
        for ref in CHIPS:
            if "%s.%s" % (ref, PINS[chip_pin][0]) not in qm:
                f.append("%s does not reach %s.%s" % (q, ref, PINS[chip_pin][0]))
        u5 = sorted(x for x in qm if x.startswith("U5."))
        if u5:
            f.append("%s reaches U5 directly (%s); only through the series resistor" % (q, u5))
        pulls = [(r, o) for r, o in resistors_on(nl, q) if o != mcu]
        if q == "DIAG_EN_Q":
            if not resistors_between(nl, q, "GND", "47k"):
                f.append("DIAG_EN_Q has no 47k pull-down to GND")
        elif pulls:
            f.append("%s should have no pull resistor, found %s" % (q, pulls))
    return f


# ------------------------------------------------------------------ group: harness
def chk_harness(nl):
    f = []
    for ref, (fp, nets) in sorted(HARNESS.items()):
        if not has_part(nl, ref):
            f.append("%s is not in the netlist (want footprint %s)" % (ref, fp))
            continue
        if not nl.parts[ref].footprint.endswith(fp):
            f.append("%s footprint is %r, want ...%s" % (ref, nl.parts[ref].footprint, fp))
        npins = len(nl.part_pins[ref])
        if npins != len(nets):
            f.append("%s has %d pins, want %d" % (ref, npins, len(nets)))
        for i, net in enumerate(nets, 1):
            if net is None:
                if not is_open(nl, ref, str(i)):
                    f.append("%s.%d should be unconnected, found %s" % (ref, i, nl.net_of(ref, str(i))))
            else:
                f += expect_pin(nl, ref, str(i), net)
    return f


# ------------------------------------------------------------------ group: boot_safety
def chk_in_nets(nl):
    f = []
    seen = 0
    for ref in CHIPS:
        if not has_part(nl, ref):
            f.append("%s is not in the netlist: its IN nets cannot be checked" % ref)
            continue
        for ch in range(1, 5):
            pin = PINS["IN%d" % ch][0]
            n = nl.net_of(ref, pin)
            tag = "%s IN%d (pad %s)" % (ref, ch, pin)
            seen += 1
            if n is None or n.startswith("unconnected-"):
                f.append("%s floats (no pull-down to GND)" % tag)
                continue
            if n in SUPPLIES:
                f.append("%s is directly on supply %s" % (tag, n))
            if not resistors_between(nl, n, "GND"):
                f.append("%s net %s has no resistor to GND" % (tag, n))
            for r, o in resistors_on(nl, n):
                if o in SUPPLIES:
                    f.append("%s net %s has pull-up %s to %s" % (tag, n, r, o))
    return f


def chk_out_strapping(nl):
    bad = {"13": "GPIO14", "14": "GPIO12", "23": "GPIO15", "24": "GPIO2", "25": "GPIO0", "29": "GPIO5"}
    f = []
    for n, m in sorted(nl.nets.items()):
        if n.startswith("OUT_"):
            for pad, gpio in sorted(bad.items()):
                if "U5." + pad in m:
                    f.append("%s is on U5.%s (%s, strapping/boot-toggling): no lamp output there"
                             % (n, pad, gpio))
    return f


# ------------------------------------------------------------------ group: testpoints
# Phase B (spec goal 8): one bare SMD test pad per net below.  Lamp nets get pads too: once the
# harness is soldered the wire-tail pads are covered.
TESTPOINTS = ["VBAT", "VBAT_PROT", "VLOGIC_IN", "+3V3_ALW", "+5V", "GND", "GND_IN",
              "EN_5V", "CAN_RXD", "CANH", "CANL", "AUX_PWM", "POD_L_PWM", "POD_R_PWM", "POD_L_P",
              "POD_R_P", "SNS_A", "SNS_B", "SNS_C", "FL_DRL", "FL_IND", "FR_DRL", "FR_IND",
              "RL_DRL", "RL_IND", "RL_BRK", "RR_DRL", "RR_IND", "RR_BRK"]
TP_FOOTPRINT = "TestPoint_Pad_D1.5mm"


def chk_testpoints(nl):
    f = []
    for net in TESTPOINTS:
        tps = sorted(m.split(".")[0] for m in members(nl, net)
                     if re.fullmatch(r"TP\d+", m.split(".")[0]))
        if len(tps) != 1:
            f.append("%s should carry exactly one test point, found %s" % (net, tps))
            continue
        fp = nl.parts[tps[0]].footprint
        if not fp.endswith(TP_FOOTPRINT):
            f.append("%s on %s has footprint %r, want ...%s" % (tps[0], net, fp, TP_FOOTPRINT))
    return f


GROUPS = {
    "deleted": [chk_deleted_parts, chk_deleted_nets, chk_deleted_refs],
    "feed": [chk_feed_nets, chk_feed_no_bypass, chk_q13, chk_gate_network, chk_tvs,
             chk_c66, chk_f1, chk_l2, chk_gnd_in_members],
    "rails": [chk_en_5v, chk_5v_reaches_u6],
    "mcu": [chk_mcu_rows, chk_io12_strap, chk_txd_listen_only, chk_can_stb_pullup],
    "outputs": [chk_quad_part, chk_chips_present, chk_signal_channels, chk_aux_outputs, chk_sense,
                chk_chip_pins, chk_diag],
    "harness": [chk_harness],
    "boot_safety": [chk_in_nets, chk_out_strapping],
    "testpoints": [chk_testpoints],
}


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", nargs="+", metavar="GROUP", help="run only these groups")
    ap.add_argument("netlist", nargs="?", default=os.path.join(here, "..", "output", "netlist.net"))
    args = ap.parse_args(argv)
    only = args.only or []
    path = args.netlist
    # `--only a b FILE` swallows FILE into --only; recover it.
    if only and only[-1] not in GROUPS and os.path.isfile(only[-1]):
        path = only.pop()
    unknown = [g for g in only if g not in GROUPS]
    if unknown:
        ap.error("unknown group(s) %s; choose from %s" % (unknown, list(GROUPS)))
    nl = load(path)
    failed = False
    coll = chk_net_name_collisions(nl)      # always checked, whatever --only selects
    if coll:
        failed = True
        print("FAIL net_names (%d)" % len(coll))
        for x in coll:
            print("  " + x)
    for group, checks in GROUPS.items():
        if only and group not in only:
            continue
        fails = [x for c in checks for x in c(nl)]
        if fails:
            failed = True
            print("FAIL %s (%d)" % (group, len(fails)))
            for x in fails:
                print("  " + x)
        else:
            print("PASS %s" % group)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
