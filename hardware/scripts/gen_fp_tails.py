"""Lamp-trunk tail footprints: KiCad's stock SolderWire relief footprints with a SHORTER relief loop.

Why (2026-12-26, lamp trunks).  The two lamp trunks are 7-core trailer cable, 6 x 1.0 mm2 + 1 x
2.0 mm2, so their tails need KiCad's 1 mm2 holes (1.75 mm) and, for the 2.0 mm2 return core, the
2 mm2 hole (2.5 mm).  The stock footprints put the solder pad 16.2 mm (1 mm2) and 23.4 mm (2 mm2)
in from the strain-relief hole.  With every relief hole on y = 117 (3 mm from the cable edge) that
lands the pads at y 100.8 and 93.6 -- on top of the logic feed (VBAT_FUSED, 3.0 mm on In3 along
y 101, layout_pcb.py "THE LOGIC BRANCH") and its GND_IN corridor on In4, which were laid between
the outputs' sense vias (y <= 98.4) and the old 0.5 mm2 pads (y 104.4).

So these are the stock footprints with the pad-to-relief distance cut, everything else (hole and
pad sizes, pitch, the relief hole) unchanged:
  1 mm2: 16.2 -> 12.6 mm, the 0.5 mm2 family's spacing; pads at y 104.4, the same row as J8.
  2 mm2: 23.4 -> 12.0 mm; the 3.9 mm pad at y 105.0 keeps 0.55 mm from the feed's edge (102.5).
The cost is a tighter wire loop between the two holes.  The trailer cable's cores (about 2.2 mm OD
for 1.0 mm2, about 2.8 mm for 2.0 mm2) are thinner than the stock footprints assume (2.7 / 3.9).

Every y coordinate below `SPLIT` (the pad side) is kept; every one beyond it (relief hole, its
courtyard, the silk and fab lines running to it, the value text) moves up by the cut.  The one
exception is the F.Fab `${REFERENCE}` text, which the stock footprints centre between the holes:
a flat shift put it on the 2 mm2 pad, so it is scaled with the loop instead.  The stock 3D model
is dropped: it draws the relief hole at the stock distance, so the render would show a hole that
is not on the board.

    python gen_fp_tails.py      (writes ../footprints/mccan.pretty/MCCAN_SolderWire-*.kicad_mod)
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
STOCK = os.path.join(os.environ.get("KICAD10_FOOTPRINT_DIR",
                                     r"C:/Program Files/KiCad/10.0/share/kicad/footprints"),
                     "Connector_Wire.pretty")
OUT = os.path.join(HERE, "..", "footprints", "mccan.pretty")
SPLIT = 2.5     # mm: pad-side geometry ends by here in every footprint below

# (stock name, new relief offset)
PARTS = [
    ("SolderWire-1sqmm_1x03_P5.4mm_D1.4mm_OD2.7mm_Relief", 12.6),
    ("SolderWire-1sqmm_1x04_P5.4mm_D1.4mm_OD2.7mm_Relief", 12.6),
    ("SolderWire-2sqmm_1x01_D2mm_OD3.9mm_Relief", 12.0),
]


def new_name(stock, off):
    return "MCCAN_" + stock.replace("_Relief", "_Relief%gmm" % off)


def stock_offset(text):
    ys = [float(m.group(1)) for m in
          re.finditer(r'\(pad "" np_thru_hole circle\s*\(at [-\d.]+ ([-\d.]+)\)', text)]
    assert ys and len(set(ys)) == 1, "no single relief-hole row"
    return ys[0]


def fmt(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def convert(stock, off):
    text = open(os.path.join(STOCK, stock + ".kicad_mod"), encoding="utf-8").read()
    cut = stock_offset(text) - off
    assert cut > 0

    # The fab reference text sits mid-loop: scale it with the loop (before the flat shift below).
    def fabref(m):
        return "%s(at %s %s" % (m.group(1), m.group(2), fmt(float(m.group(3)) * off / (off + cut)))
    text = re.sub(r'(\(fp_text user "\$\{REFERENCE\}"\s*)\(at ([-\d.]+) ([-\d.]+)', fabref, text)

    def shift(m):
        y = float(m.group(3))
        if y > SPLIT:
            y -= cut
        return "(%s %s %s" % (m.group(1), m.group(2), fmt(y))

    # (at x y ...), (start x y), (end x y), (center x y), (mid x y), (xy x y)
    # The fab text was already placed; protect it from the flat shift with a marker.
    text = text.replace('(fp_text user "${REFERENCE}"', '(fp_text user "@@REF@@"')
    parts = re.split(r'(\(fp_text user "@@REF@@"\s*\(at [-\d.]+ [-\d.]+)', text)
    text = "".join(p if i % 2 else
                   re.sub(r"\((at|start|end|center|mid|xy) ([-\d.]+) ([-\d.]+)", shift, p)
                   for i, p in enumerate(parts))
    text = text.replace('"@@REF@@"', '"${REFERENCE}"')
    text = re.sub(r"\n\t\(model .*?\n\t\)", "", text, flags=re.S)
    name = new_name(stock, off)
    text = text.replace('"%s"' % stock, '"%s"' % name, 2)   # footprint name and Value
    text = re.sub(r'\(descr "([^"]*)"',
                  lambda m: '(descr "%s; MCCAN: relief loop shortened to %g mm (gen_fp_tails.py)"'
                  % (m.group(1), off), text, count=1)
    return name, text


def main():
    for stock, off in PARTS:
        name, text = convert(stock, off)
        path = os.path.join(OUT, name + ".kicad_mod")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote %s" % os.path.relpath(path, os.path.join(HERE, "..")))


if __name__ == "__main__":
    main()
