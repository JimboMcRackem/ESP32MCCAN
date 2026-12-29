"""Write hardware/docs/wiring-guide.md, the harness maker's wiring guide, from wiring.py.

The board's tail labels come from the same table (gen_pcb.wiring_silk), and check_wiring.py checks
both against the netlist, so the printed board and this guide cannot disagree.

    python gen_wiring_guide.py          (writes ../docs/wiring-guide.md)
"""
import io
import os

import wiring

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs", "wiring-guide.md")
NAME = dict(wiring.COLOURS)


def colour(c):
    return "**%s** (%s)" % (c, NAME[c]) if c else "**[TO CONFIRM]**"


def guide_text():
    o = []
    o.append("# MCCAN harness wiring guide")
    o.append("")
    o.append("> **GENERATED** by `hardware/scripts/gen_wiring_guide.py` from `scripts/wiring.py`. Do not edit")
    o.append("> by hand: change `wiring.py` and regenerate. The board's tail labels are printed from the same")
    o.append("> table, and `check_wiring.py` checks both against the netlist.")
    o.append("")
    o.append("For whoever makes up the harness. One section per cable. The background (wire sizes, glands,")
    o.append("MT 090 joints, sealing, protection) is in [`harness.md`](harness.md).")
    o.append("")
    o.append("Every tail on the board is labelled on the top silkscreen, between the wire's solder pad and its")
    o.append("strain-relief hole, with the same colour code and function as the tables below.")
    o.append("")
    o.append("## Colour codes")
    o.append("")
    o.append("| Code | Colour |")
    o.append("|---|---|")
    for code, name in wiring.COLOURS:
        o.append("| %s | %s |" % (code, name))
    o.append("")
    o.append("Wire colours confirmed by the owner 2026-12-28 for the three trunks. The feed (J1) and CAN")
    o.append("(J8) wire colours are **[TO CONFIRM]**, so the board prints their function only.")
    o.append("")
    o.append("## Before you start")
    o.append("")
    o.append("- Thread each wire through its **relief hole first**, then solder it in its plated hole.")
    o.append("  Form the loop gently and do not kink it (`harness.md` section 2).")
    o.append("- Seal every cut sheath end (adhesive-lined heatshrink or a boot), at the box and at the far end.")
    o.append("- Breakout splices are sealed crimp splices under adhesive-lined heatshrink. No tap connectors.")
    o.append("")
    for cab in wiring.CABLES:
        o.append("## %s" % cab["title"])
        o.append("")
        o.append("Board label: **%s**." % cab["silk"])
        o.append("")
        o.append("**Cable:** %s" % cab["cable"])
        o.append("")
        o.append("| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |")
        o.append("|---|---|---|---|---|---|")
        warn = dict((c, t) for c, t in cab["warnings"])
        for ref, pin, c, _short, purpose, net, far in cab["rows"]:
            mark = " ⚠" if c in warn else ""
            o.append("| %s | %s | %s%s | %s | `%s` | %s |" % (ref, pin, colour(c), mark, purpose, net, far))
        o.append("")
        if cab["warnings"]:
            for c, t in cab["warnings"]:
                o.append("- ⚠ **%s:** %s" % (c, t))
            o.append("")
        o.append("**Spare cores:** %s" % cab["spares"])
        o.append("")
    return "\n".join(o)


def main():
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(guide_text())
    print("wrote %s" % os.path.relpath(OUT, os.path.join(HERE, "..")))


if __name__ == "__main__":
    main()
