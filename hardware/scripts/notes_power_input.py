# -*- coding: utf-8 -*-
"""Sheet notes for power_input.kicad_sch.

Recovered 2026-09-14 from the committed sheet, after the original scratchpad module was
lost to a filename collision with the rails notes module.  Fidelity was proved by
regenerating the sheet byte-for-byte against the committed copy before any change was made.

Rewritten 2026-09-20 for the eFuse (spec 4.2).  The sheet moved from A4 to A3 and the input
filter shifted 73.66 mm right, so every note box had to move as well: the old positions sat
on top of the new U10 block or the relocated filter.  Boxes are now STACKED AUTOMATICALLY
in two columns by _box() below -- add or edit text without recomputing any coordinates.

Deleted in that rewrite: the "P-CHANNEL MOSFET ORIENTATION (Q1)" box.  Q1 no longer exists.

Rewritten 2026-12-11 for the single feed: the eFuse, its pass-pair and gate-network notes and
the feed-B note went with U10 and J9; one feed note replaces them.
"""
NOTE_FONT = 1.0

# ---------------------------------------------------------------- automatic stacking
# KiCad's text_box is a fixed rectangle and the text flows inside it, so the height only
# has to be big enough.  Measured against the boxes this file used to carry by hand,
# 1.75 mm per line plus the two 0.9525 mm margins is a comfortable fit at font 1.0.
GRID = 1.27
_LINE = 1.75
_PAD = 2.54

_COLS = {
    # name: (x, y_start, width)
    "right": (240.03, 11.43, 171.45),   # on grid: 189 and 135 pitches; 240.03 + 171.45 = 411.48 < 420
    "below": (20.32, 165.10, 209.55),   # on grid: 16, 130 and 165 pitches; the schematic ends at y = 157
}
_next_y = {k: v[1] for k, v in _COLS.items()}

TEXTBOXES = []


def _box(col, txt):
    x, _y0, w = _COLS[col]
    n = txt.count("\n") + 1
    h = n * _LINE + _PAD
    h = GRID * (int(h / GRID) + 1)
    y = _next_y[col]
    TEXTBOXES.append((txt, x, y, w, h))
    _next_y[col] = y + h + 2 * GRID


# ---------------------------------------------------------------- the feed
_box("right", """SINGLE FEED (2026-12-11) -- J1 -> Q13 || Q14 -> VBAT_PROT -> pods, and F1 -> the logic
One fused 12 V run feeds the whole board: aux 3 (a 15 A circuit) through a 10 A slow-blow harness fuse,
both confirmed by the owner on 2026-12-11 (harness.md).  The bike keeps its own brake light, so losing
this board loses aux and the signal lamps but never the brake light.
  * Q13 || Q14 (SQJ461EP, P-channel) are the reverse-polarity block: DRAIN to FEED_P (J1.1), SOURCE to
    VBAT_PROT.  R108 (100k) pulls GATE_RP to GND_IN; D24 (15 V Zener, cathode VBAT_PROT, anode GATE_RP)
    holds VGS inside the +/-20 V rating under a surge.  Two in parallel: at the 7.5 A night load each
    carries 3.75 A (enclosure.md s.9: one alone runs past 125 C).
  * D25 (SMBJ18A) on the PROTECTED side, VBAT_PROT to GND_IN, is the board's only TVS.  It clamps 29.2 V at
    20.6 A (10/1000 us): inside U14's and the TPS4HC120A quads' 35 V load-dump rating.  A sustained
    overvoltage fails it short, which blows the harness fuse -- the safe way round.  C66 = 100 nF 100 V.
    D25 is drawn with Device:D_Zener (K / A): the SMBJ18A is unidirectional, D_TVS is the bidirectional symbol.
  * The pods (U14, outputs sheet) take VBAT_PROT directly.  U14 trips a dead short in microseconds; a
    partial 10-77 A pod overload may blow the harness fuse instead, which the owner accepts.
  * F1 (Littelfuse 0452003.MRL, 3 A Nano2 slow-blow) feeds the logic branch: the bucks and the signal lamps,
    <= 1.2 A.  L2 is a 5 A part and, with the eFuse gone, nothing else would stop a 5-10 A fault behind it
    (too little to clear the 10 A harness fuse) from cooking L2 and the cross-board feed.  If F1 opens, the
    logic and lamps go dark and the pods keep their own path.
Q13/Q14 use the Si7141DP symbol (S = pins 1-3, G = 4, D = 5) because it matches the SQJ461EP PowerPAK SO-8L
footprint's five pads; their Value field is SQJ461EP.""")

# ---------------------------------------------------------------- symbols and values
_box("right", """SYMBOL AND PIN-NUMBER NOTES (this sheet was authored as text, not drawn in the GUI)
L2 uses mccan_parts:CM_CHOKE_4T, not Device:L_Coupled.  Winding A is pins 1-4 and carries the FEED
(VBAT_FUSED -> VBAT_F); winding B is pins 2-3 and carries the RETURN (GND_IN -> GND).  L_Coupled numbers
the same part 1-2 / 3-4, and using it here shorted the feed to GND through a winding.
In the KiCad 10 Device library a diode's pin 1 is the CATHODE (K) and pin 2 is the ANODE (A), and the
unrotated symbol draws the cathode on the LEFT.  Check polarity by the K / A pin names, not by pin-number
habits carried over from KiCad 9 or earlier.""")

_box("right", """VALUE NOTES
F1 = 3 A slow-blow (Littelfuse 452 series, 125 V; 300 A interrupting at 32 V DC).  The ~1.2 A worst case is
56 % of its 85 C continuous rating (x0.75 x0.95); a 6 A fault (200 %) opens it in 1-60 s, where 4 A could hold.
R2 and R3 = 0R links.  Fit EITHER L2 OR R2+R3, never both -- see the split-ground note.
D3 = 40 V Schottky feeding the logic rail.  C3 = 220 uF electrolytic bulk; C1 / C2 / C4 / C5 ceramic.
L1 = 1.5 uH, the series element of the pi filter; L2 = the common-mode choke.""")

# ---------------------------------------------------------------- filter order
_box("right", """INPUT FILTER ORDER: reverse polarity -> TVS -> fuse -> CM choke -> pi filter -> bulk
The TVS (D25) sits next to the reverse-polarity FETs, ahead of every branch, so it clamps for the pods and
the logic alike.  The choke (L2) must come BEFORE the pi filter: the common-mode noise being blocked
originates INSIDE the board -- the bucks on the rails sheet -- so the choke sits between the switchers and
the harness.  The pods do not pass through L2: 6.4 A is beyond its 5 A rating.""")

# ---------------------------------------------------------------- split ground
_box("below", '''COMMON-MODE CHOKE AND THE SPLIT GROUND -- DO NOT "TIDY" THIS

GND_IN (connector side) and GND (board side) are SEPARATE NETS, joined only through choke winding B.
Nothing else may bridge them -- no wire, no capacitor, and on the PCB no ground-plane copper.

The usual way this gets broken is CAPACITIVE, not a wire: a decoupling cap from VBAT_FUSED (upstream) to
GND (downstream) bridges winding A's input to winding B's output, giving HF a path straight around the
choke.  The circuit then works perfectly and filters nothing, and no ERC or DRC check will complain.

That is why C1 sits on VBAT_F (downstream) and the TVS anode sits on GND_IN (upstream).

THE PODS RETURN ON GND_IN.  Their 6.4 A comes back on the connector side of L2 and never through winding B,
which is a 5 A part; the bucks' and lamps' return is the only current in it.

BUILD OPTION: fit EITHER L2 (the choke) OR R2+R3 (0R links that short the windings).

GND_IN is a label, never a power symbol.  A second power symbol named GND would merge the two
returns globally and silently defeat the whole arrangement.''')
