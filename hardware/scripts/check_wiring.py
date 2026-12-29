"""The wiring table (wiring.py) against the netlist, the board and the guide.

  1. Every row's (ref, pin) carries the row's net in output/netlist.net.
  2. Every tail in layout_pcb.CABLE_ROW is in wiring.py, and every pin of each has exactly one
     row (no unlabelled wire).
  3. mccan.kicad_pcb carries each row's label (text = colour + function, rotated 90) exactly once
     inside the wire's column: the pad's x, between the pad and the relief hole.  Each cable name
     in layout_pcb.WIRING_NAMES is printed at its own position, and sits nearer one of its own
     cable's wire columns than any other cable's.
  4. hardware/docs/wiring-guide.md is what gen_wiring_guide.py would write now.

    python check_wiring.py      (exit 0 = all pass)
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_netlist  # noqa: E402
import gen_wiring_guide  # noqa: E402
import layout_pcb as L  # noqa: E402
import wiring  # noqa: E402

HW = os.path.join(HERE, "..")


def main():
    fails = []
    nl = check_netlist.load(os.path.join(HW, "output", "netlist.net"))
    rows = [r for c in wiring.CABLES for r in c["rows"]]

    seen = set()
    for ref, pin, _c, _s, _p, net, _f in rows:
        got = nl.net_of(ref, pin)
        if got != net:
            fails.append("%s.%s: wiring.py says %s, netlist says %s" % (ref, pin, net, got))
        if (ref, pin) in seen:
            fails.append("%s.%s: more than one row" % (ref, pin))
        seen.add((ref, pin))
    for ref, _x, _off in L.CABLE_ROW:
        if ref not in wiring.TAILS:
            fails.append("%s: a cable-row tail with no rows in wiring.py" % ref)
    for ref in wiring.TAILS:
        for (r, p) in [k for k in nl.pin_net if k[0] == ref]:
            if (r, p) not in seen:
                fails.append("%s.%s (%s): no row in wiring.py" % (r, p, nl.pin_net[(r, p)]))

    pcb = io.open(os.path.join(HW, "mccan.kicad_pcb"), encoding="utf-8").read()
    texts = {}
    for m in re.finditer(r'\(gr_text "([^"]*)" \(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\) '
                         r'\(layer "F.SilkS"\) \(uuid "?([0-9a-f-]+)"?\)', pcb):
        texts.setdefault(m.group(1), []).append((float(m.group(2)), float(m.group(3)),
                                                 float(m.group(4) or 0)))
    # pad centres per (ref, pin), from the board itself
    pads = {}
    for fm in re.finditer(r'\n\t\(footprint "[^"]*"(.*?)\n\t\)', pcb, re.S):
        blk = fm.group(1)
        rm = re.search(r'\(property "Reference" "([^"]+)"', blk)
        if not rm or rm.group(1) not in wiring.TAILS:
            continue
        ox, oy = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+)', blk).groups())
        for pm in re.finditer(r'\(pad "(\d+)" thru_hole \w+\s*\(at ([-\d.]+) ([-\d.]+)', blk):
            pads[(rm.group(1), pm.group(1))] = (ox + float(pm.group(2)), oy + float(pm.group(3)))
    for row in rows:
        ref, pin = row[0], row[1]
        text = wiring.silk_text(row)
        px, py = pads.get((ref, pin), (None, None))
        if px is None:
            fails.append("%s.%s: no pad on the board" % (ref, pin))
            continue
        hit = [(x, y) for x, y, a in texts.get(text, [])
               if abs(x - px) < 0.01 and py < y < L.TAIL_RELIEF_Y and a == 90]
        if len(hit) != 1:
            fails.append("%s.%s: label %r not printed once in its wire column (found %d)"
                         % (ref, pin, text, len(hit)))
    # A cable name must sit nearer one of its own cable's wire columns than any other cable's,
    # or it reads as naming the neighbour's wire (FEED beside J11's +12 V, 2026-12-28).
    owner = dict((r[:2], c["silk"]) for c in wiring.CABLES for r in c["rows"])
    for text, x, y, a in L.WIRING_NAMES:
        if not any(abs(tx - x) < 0.01 and abs(ty - y) < 0.01 and ta == a
                   for tx, ty, ta in texts.get(text, [])):
            fails.append("cable name %r not on the board at (%.2f, %.2f)" % (text, x, y))
            continue
        near = min((abs(px - x), owner[k]) for k, (px, _py) in pads.items() if k in owner)
        if near[1] != text:
            fails.append("cable name %r at x %.2f is nearest a %s wire (%.2f mm away)"
                         % (text, x, near[1], near[0]))

    guide = os.path.join(HW, "docs", "wiring-guide.md")
    try:
        have = io.open(guide, encoding="utf-8").read()
    except IOError:
        have = None
    if have != gen_wiring_guide.guide_text():
        fails.append("docs/wiring-guide.md is stale: run scripts/gen_wiring_guide.py")

    for f in fails:
        print("FAIL " + f)
    print("wiring: %s (%d rows over %d tails)" % ("FAIL" if fails else "PASS", len(rows),
                                                  len(wiring.TAILS)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
