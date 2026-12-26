# The external router — KiCadRoutingTools

**Status:** set up and runnable, 2026-09-21. Nothing in the repo depends on it yet; the committed
`mccan.kicad_pcb` is still the output of `gen_pcb.py`'s own router.

**Authority for the rule this has to respect:** every artefact in `hardware/` — the four sheets,
the symbol library and `mccan.kicad_pcb` — is **generated** by the scripts in `hardware/scripts/`
and is never hand-edited. An external router writes a board file, so §4 below is the part that
keeps that rule true.

---

## 1. Why

`gen_pcb.py` carries its own grid A\* (the `AR_*` section, ~1000 lines). It is not a bad router,
and it is the only one that knows this design: the GND\_IN island, the thermal via arrays, the 142
ground drops, the true pad extents, the antenna keep-out. It lays every hand route, every fan-out
lane and the whole power stage.

Where it runs out is the signal bundle. On a full pass it routes about **85 of 139** nets, and the
54 failures are not spread evenly — **27 of them are the RGB output bundle**, and the rip-up log
shows the same nets being torn out and re-laid over and over (`RET_RR_G` was ripped at 71 and again
at 106). That is thrashing, not convergence: a global net-ordering problem that a greedy
shortest-first order cannot fix from inside.

KiCadRoutingTools is a Rust-accelerated A\* router for KiCad 9 and 10 with rip-up and reroute,
MPS crossing-aware net ordering, and a post-route cleanup reconciled against KiCad's own
connectivity model. It operates **directly on `.kicad_pcb` files**, so there is no Specctra
DSN/SES round-trip — which matters, because `kicad-cli pcb export` has no DSN exporter and a
FreeRouting round-trip would have needed the GUI.

---

## 2. What is installed, and where

| | |
|---|---|
| Tool | `C:\Users\jimba\KiCadRoutingTools` — v0.22.1, a copy of the `C:\Program Files\KiCadRoutingTools-main` install |
| Why a copy | `build_router.py` writes the compiled router into `rust_router/` inside its own tree, and `C:\Program Files` is not writable without elevation |
| Python | `C:\Users\jimba\KiCadRoutingTools\.venv` — CPython 3.14.6, with numpy 2.5.3, scipy 1.18.1, shapely 2.1.2, Pillow 12.3.0 |
| Rust router | `rust_router/grid_router.pyd`, the prebuilt `windows-x86_64` binary from release v0.22.1 (no Rust toolchain needed) |

Both locations are overridable: `KRT_HOME` for the tree, `KRT_PYTHON` for the interpreter.

To update the tool later: re-copy the tree (or `git clone` it somewhere writable), then
`cd %USERPROFILE%\KiCadRoutingTools && .venv\Scripts\python build_router.py`.

---

## 3. Running it

```
cd hardware
python scripts/route_external.py
```

That is the whole thing. It:

0. runs `check_courtyards.py` over the placement — a courtyard overlap is caught only by KiCad's
   DRC, which in this chain runs *after* the router, so it is checked here for a second instead of
   discovered twenty minutes later (see §6);
1. runs `gen_pcb.py` with **`AR_SKIP=1`** and **`PCB_OUT=output/router/unrouted.kicad_pcb`**, so the
   input board is everything this repo generates *minus* the signal copper — hand routes, thermal
   and stitching vias, ground drops and pours all present. `mccan.kicad_pcb` is not touched;
2. runs `py_router/route.py` over the signal nets only;
3. grades the result with this repo's `check_geometry.py`, then KiCadRoutingTools'
   `check_connected`, `check_drc` and `check_weird`, then this repo's `check_vias.py`,
   `check_grounds.py` and `check_plane_width.py`.

   `check_plane_width.py` runs last because it is the only one whose answer the router can
   make *worse*: every via it places punches another antipad through the `/VBAT` plane, so the
   pour is narrower after a run than on the input board. It rasterises the pour, subtracts
   every via and through-hole antipad, cuts it in both directions and grades the worst cut
   against IPC-2221 for 7.0 A at a 10 K rise. At 1 oz that asks 11.44 mm; **re-run this session
   against the current 8-layer, 200 × 140 mm board** (`python scripts/check_plane_width.py`),
   the plane — `In4.Cu` now, not the six-layer board's `In3.Cu` — delivers **104.90 mm**, a
   9.2× margin. (71 mm / 6.1× described the retired six-layer `In3.Cu` and is superseded.)

Useful variants:

```
python scripts/route_external.py --preview      # route it, report what it would add, write nothing
python scripts/route_external.py --no-regen     # reuse the input board from last time
python scripts/route_external.py -- --max-ripup 6 --heuristic-weight 1.9
                                                # anything after -- is passed to route.py
```

Everything lands in `hardware/output/router/` (git-ignored): `unrouted.kicad_pcb` in,
`routed.kicad_pcb` out, plus copies of the project and DRU files — `route.py` writes DRC settings
back into the sibling `.kicad_pro`, so it is deliberately given a copy and never the real one.

### What it is and is not allowed to touch

`route_external.py` excludes, by name, every net in the **FEED**, **POWER** and **CAN** classes plus
**GND** — the same set `gen_pcb.AR_SKIP_CLASSES` skips. The list is built from
`layout_pcb.NETCLASSES` rather than typed out, so moving a net into one of those classes
automatically puts it out of the external router's reach. Those nets still exist on the input
board as copper, so the router treats them as obstacles to work around.

Further guards, all of them from the tool itself and none of them a default:

- pre-existing routed nets are **never** ripped unless `--rip-existing-nets` asks for it, and this
  wrapper does not ask;
- `--keep-input-copper` makes the input board's copper read-only through the post-route cleanup
  passes. Without it the cleanup sweeps input copper it judges dead — the first full run stripped
  7 input segments and left 5 nets ripped. The freeze step in §4 is a **diff**, so it is only
  correct while the output stays a superset of the input, and this is what keeps that true;
- `--escalation board` is the size floor. See the first bullet of §5: `--fab-tier` is *not* the
  flag that holds sizes, and its own default lets a net be retried below the board's minimums;
- `--no-bga-zones` switches off the BGA escape machinery entirely. **This board has no BGA, LGA or
  CSP part on it** — the detector is really a fine-pitch-grid detector and it fires on TSSOP and
  QFN, reading U7 (a 0.65 mm TSSOP-28) as a "14 rows x 2 columns" ball grid and then running an
  under-pad shrink rescue at 0.0762 mm track / 0.25 mm via / 0.09 mm clearance;
- `--layers` comes from `gen_pcb.SIGNAL_LAYERS` — **F.Cu, In2.Cu, In5.Cu, B.Cu**, four signal
  layers since the 2026-09-23 re-layout to 8 layers, 200 × 140 mm (was F.Cu, In2.Cu, In4.Cu,
  B.Cu on the six-layer board this section originally described). **`In1.Cu`, `In3.Cu`,
  `In4.Cu` and `In6.Cu` are the plane layers — three GND and the `/VBAT` feed on `In4.Cu` —
  and none of them is a routing layer**, because a track on any of them is a slot cut through a
  reference. (On the six-layer board `In3.Cu` was the `VBAT` plane; the feed moved to `In4.Cu`
  in the re-layout, and `In3.Cu` is solid `GND` on this board — confirmed this session directly
  against `check_geometry.py`'s own layer report, which lists routing on `F.Cu`, `In2.Cu`,
  `In5.Cu` and `B.Cu` and nothing on any plane layer.) `route.py` would otherwise use every
  copper layer the board declares. It is also not quite
  watertight — back when the list was `F.Cu B.Cu`, the first run put four sub-micron stubs on
  the two plane layers despite logging both as forbidden — which is one of the things
  `check_geometry.py` exists to catch. Note that `AR_LAYERS` is still `F.Cu B.Cu`: that is
  `gen_pcb`'s own router, whose occupancy grid is two-layer by construction, and it is now the
  fallback path rather than the one that lays the signal bundle.

Geometry is read from `gen_pcb.py`'s own constants (`AR_W` 0.25 mm, `AR_CLEAR` 0.20 mm, `AR_VIA`
0.6/0.3 mm, `AR_GRID` 0.1 mm, `AR_EDGE` 0.5 mm, `AR_VIA_COST`), so the two routers are comparable
and the external one lands on the same 0.1 mm grid as the fan-out lanes it has to join.

KiCad **keep-out rule areas are honoured natively** (`extract_keepouts` in its parser), so U5's
antenna keep-out is respected without extra configuration.

---

## 4. Folding a result back in

`routed.kicad_pcb` is an artefact of a tool, not of this repo, so it **must not be committed as
`mccan.kicad_pcb`**. The rule is that the board is generated; a hand-carried router output would
break it silently the first time anyone re-ran `gen_pcb.py`.

`scripts/freeze_routes.py` closes that hole:

```
python scripts/freeze_routes.py          # after a route_external.py run
python scripts/gen_pcb.py                # now emits the frozen copper, routes nothing
```

It **diffs** the two boards — `output/router/unrouted.kicad_pcb` against
`output/router/routed.kicad_pcb` — and writes whatever the router *added* to
`scripts/routes_signal.json`, keyed by net name, in board millimetres. A diff rather than a
"copper on signal nets" filter, because the input board already carries hand routes and fan-out
lanes that sit on signal nets, and a filter would emit those twice. If the routed board is
*missing* any of the input's copper, freezing **fails loudly**: this chain is additive, and copper
going missing means one of the guards in §3 did not hold.

`gen_pcb.py` then picks that file up automatically:

| | |
|---|---|
| `routes_signal.json` present | it is emitted; the built-in router does not run |
| `AR_ROUTE=1` | run the built-in router anyway, frozen file or not |
| `AR_SKIP=1` | no signal copper at all — the router input board |
| a frozen net that the board no longer has | **hard failure**, with the fix printed |

Widths and layers come from the frozen file rather than from `AR_W` / `AR_LAYERS`, so a track the
router necked down or laid wide keeps the width it was given.

One thing the freeze does drop: **segments shorter than a tenth of the routing grid**. The first
good run left two 10 µm nubs hanging off the ends of real tracks, joining nothing to nothing —
too short for the tool's own `check_weird` to call them dangling, and too short for KiCad to draw.
`check_geometry.py` refuses to freeze a board carrying one, so left in place they would have
blocked the chain on a run that was otherwise ready. The threshold is imported from
`gen_pcb.AR_GRID` so the two files cannot drift.

`routes_signal.json` is committed. It is *data the scripts consume* — the same status as the
netlist — so the board stays fully generated and `python scripts/gen_pcb.py` reproduces it on a
machine that has never heard of KiCadRoutingTools.

---

## 5. What the runs delivered

### 5.1 The first good run -- 2026-09-21, two signal layers

58 minutes, 72 million iterations, every guard in §3 on. It is recorded here because it is the
run that set the guards, not because its copper survives: 105 unconnected items, 4248 segments
and 1190 vias, 0 DRC errors. `--keep-input-copper` was tested for real -- the router ripped
`/outputs/SENSE_FL_B` to clear a blocker and put it back, logged as *"original copper restored"*,
and `freeze_routes.py`'s additive check passed. Two numbers were not fab-ready and were fixed
before the next run: 123 router vias at 0.45/0.20 mm and 73 thermal vias at 0.50/0.25 mm, both a
0.125 mm annular ring against PCBWay's 0.15 mm minimum. `min_via_annular_width` in
`mccan.kicad_pro` was 0.1, so `--escalation board` was entitled to them; raising that floor is
what stopped it.

The diagnosis that run produced is the one that mattered: the failures were not router quality,
they were **channel count**. 38 nets could not close, concentrated in the RGB output bundle, and
the router's own hints named pre-existing copper in the way every time.

### 5.2 The six-layer run -- 2026-09-22, committed as `64182bf`

Four signal layers instead of two (F.Cu, In2.Cu, In4.Cu, B.Cu). The diagnosis held:

| | two signal layers | four signal layers |
|---|---|---|
| Single-ended nets | -- | **122 / 139** |
| Multi-point pads | -- | **293 / 299** |
| Frozen copper | 4606 seg / 817 via | **3629 seg / 568 via** |
| KiCad DRC violations | 61 | **22** |
| Unconnected items | 105 | **72** |
| Dangling vias | 53 | **10** |

Fewer segments *and* fewer vias for more connectivity, which is what a channel-starved board
looks like once it stops being starved. Of the 72 unconnected items, **51 are nets this router
was never given** -- FEED, POWER and CAN are in `AR_SKIP_CLASSES`, so VBAT, +24V, +5V,
VLOGIC_IN, VBAT_PROT, FEED_P, VBAT_F, MID, SNS, CANH and CANL are steps 2 and 3 of the routing
task and still to be laid by hand. The remaining **21 match the router's own report exactly**:
11 failed single-ended nets plus 10 multi-point pads.

### 5.3 The rip-authority run -- 2026-09-22, tried and discarded

The obvious next lever on those 21, and it does not work. route.py's failure histories named
**62 distinct blocker nets**; filtering them against copper actually present in
`unrouted.kicad_pcb` left exactly one that is this repo's -- `/rails/SW_BOOST`, the hand-routed
boost stage -- so the other **61 were passed to `--rip-existing-nets` explicitly**, which also
bypasses route.py's own self-granted `_RIP_ESCALATION_CAP = 12`.

The guards held perfectly. SW_BOOST was ripped once, logged *"original copper restored"*, and
`freeze_routes.py`'s additive check passed. KRT's own DRC came back **NO DRC VIOLATIONS**. And
the result is still worse:

| | `64182bf` | with 61 nets rippable |
|---|---|---|
| KiCad DRC violations | 22 | **15** |
| dangling vias | 10 | **3** |
| Unconnected items | **72** | 82 |
| Frozen copper | 3629 seg / 568 via | 3981 seg / 555 via |

It bought hygiene and paid in connectivity. The single worst line is `/+3V3_SW`, which was
**fully connected before the run and carries five unconnected items after it** -- a net the
router took apart to clear someone else's path and never put back. Six more output nets moved
the same way, and six moved the other way; the net movement is +10 against the number that gates
Task 9.

That is the useful finding, and it is not "the rip list was too long". A rip is only a gain if
the re-route succeeds, and on a board where 17 nets are already boxed in, granting authority over
61 more just moves which ones lose. **Do not reach for `--rip-existing-nets` as a way out of a
congested run.** The lever that worked was the stackup.

## 6. Things worth knowing before trusting a run

- **A clean exit code does not mean the sizes you asked for.** This is the one that cost a run.
  `--fab-tier standard` reads like a floor and is not: the flag that governs how far below a
  *requested* size a failing net may be retried is **`--escalation`**, whose default is `fab` —
  documented as "down to the fab tier floor, **below the board's own minimums**". The first full
  run exited 0 and handed back **2177 tracks at 0.0889 mm** against a 0.25 mm request and a 0.20 mm
  board floor, 115 vias at 0.45/0.2 against a 0.6/0.3 request, 11 zero-length segments and 4 stubs
  on the plane layers. Every descent was logged — in a warning, somewhere in 70 000 lines.

  `--escalation board` is the setting this board wants: a net may neck down to what the board
  declares and KiCad's DRC accepts, and no further. `--strict-sizes` exits 3 on any descent at all,
  which is too strict here — necking 0.25 to 0.20 mm past a fine-pitch pad is ordinary layout — so
  **`scripts/check_geometry.py`** does the grading instead. It fails on copper under the board's own
  `rules.min_*`, on a track on a plane layer and on zero-length junk, and merely *reports* legal
  necking. It runs first in the chain, and it is the gate on whether a run is freezable at all.

- **A router cannot widen a channel, and this one says so plainly.** When a net comes back with
  `Re-route FAILED: no rippable blockers found`, the thing in the way is a *pad*, not another
  net's copper, and no amount of rip-up authority will move it. That message means go and look at
  the placement. It is what the RGB driver row turned out to be: Q4..Q7 on a 3.5 mm pitch with
  2.700 mm of pads left 0.800 mm between packages, which passes one 0.20 mm track, and the two
  middle pins of each package -- boxed in by their own neighbours on both sides -- have nowhere
  else to go. Every PWM net the run left open was a pin 2 or a pin 5, and each channel closed
  exactly one of the pair facing across it. The fix was 0.8 mm of `layout_pcb.NUDGE`, not a
  router flag.

- **`boxed_in_static` means two different things, and only one of them is placement.** The
  bullet above is the first: no lane exists, so build one. The second looks identical in the
  summary and has the opposite fix. After the driver row and the resistor grid were spread the
  run went 269 -> 276 connected pairs, and eight nets stayed open with the same verdict -- but
  `show_room` on the **bare** board found **1125 legal via positions** in a 9 x 6 mm window
  around the worst of them and 0.662 mm of slack 1.5 mm from the stranded pad. The room was
  there all along. What was missing by the time those nets were attempted was a *lane to reach
  it*: the router takes nets in its own order, and the last arrivals find the one F.Cu
  thoroughfare across that corner already full.

  So the test is: run `show_room` against `output/router/unrouted.kicad_pcb`, not against the
  routed board. Room on the bare board and none on the routed one is congestion; none on either
  is geometry. Only the second wants a placement change — and a placement change aimed at the
  first actively misleads you, because it closes some nets and opens others somewhere else,
  which is exactly what the run before this did.

  The fix for congestion is to make the net go **first**. `gen_pcb` lays `ROUTES` before it
  autoroutes, so a `ROUTES` entry is simply a net that is not competing. It does not have to be
  the whole route: a stub of half a millimetre from the pad to a via is enough, because
  `In2.Cu` and `In4.Cu` carry no zones and no SMD pads and are all but empty under most of this
  board. Once a stranded pin is on an inner layer it has left the contested band entirely, and
  where it goes next is the router's problem again. Seven such stubs, none longer than 0.95 mm,
  are what the RGB row needed after the parts had been moved.

  **`scripts/find_escape.py`** finds them. Name the stranded pads and it sweeps outward from
  each for the nearest point where a through via clears every layer *and* the straight stub to
  it clears F.Cu, keeps the escapes in one invocation clear of each other, and prints the
  `ROUTES` and `ROUTE_VIAS` lines to paste:

  ```
  python scripts/find_escape.py Q4.5 Q5.5 Q6.5 Q8.5 --dir E
  ```

  `--dir` is worth giving when you know the answer: the middle pin of a two-column package can
  only leave sideways, and an unconstrained sweep just finds a nearer point that is no use.

- **A via is a square when `routes()` measures it.** `gen_pcb.routes()` compares bounding boxes,
  and a box gap is the **larger** of the two axis separations — so overlapping in x by any
  amount at all leaves the y separation standing alone as the answer. A via 0.40 mm from its
  own pad's diagonal neighbour clears it as a *disc* and fails as a *box*, by 0.025 mm, and the
  shortfall is reported on the axis you cannot fix: the cure is to push the via clear in **x**,
  the axis the message never mentions. Five candidate positions were generated against a disc
  model here and all five failed that way. If you are sweeping for via positions, call
  `gen_pcb._rect_gap` and `_seg_rect_gap` directly rather than reimplementing them —
  `show_room.py` uses discs by design, and `show_inner.py`'s docstring says so.

- **Check the courtyards before you spend twenty minutes routing.** KiCad's DRC is the only thing
  that checks courtyard overlap, and in this workflow DRC runs *after* the router — so a placement
  change can regenerate clean, pass every guard, route for twenty minutes and only then be
  rejected. U4's nudge was taken at 0.9 mm on copper arithmetic and lost exactly that way: its
  courtyard reaches 0.275 mm past its pads and C6's 0.250 mm past its own, so the real gap was
  0.700 mm and not the 0.925 mm the pads showed. **`scripts/check_courtyards.py`** is the cheap
  half of that DRC run and answers from the netlist and the placer in about a second, before any
  regenerate:

  ```
  python scripts/check_courtyards.py --near 0.35   # overlaps, plus near misses
  ```

  Run it after every edit to `PLACE` or `NUDGE`. `--near` is the one that matters when you are
  about to move something: it prints the budget you actually have.

- **`--keep-input-copper` does not stop `--rip-existing-nets`; the two compose.** The first
  reads as "the input board's copper is read-only", and what it actually does is narrower: it
  disables the late orphan sweep and the strip pass. A net named on the rip list is still
  rippable with it on. What protected `/rails/SW_BOOST` on the rip run was not the flag, it was
  that the list was filtered against `unrouted.kicad_pcb` first -- and then the router ripped it
  anyway and restored it. Filter the list; do not trust the flag to do it.

- **`--nets` exclusions say what may not be ROUTED, not what may not be RIPPED.** They keep a
  net out of the routing queue and nothing more. `route.py`'s later salvage stages build their
  own rip-eligibility list from the board, and run 6 printed `5 pre-existing net(s) eligible
  for rip-up: /+5V, /CANH, /CANL, /VLOGIC_IN, /outputs/PWM_RR_R` -- four of them nets this
  repo had just excluded by name. It then ripped `/+5V` to clear a tap route for `/+3V3_SW`,
  failed to put it back ("original corridor taken"), and the improvement gate kept the run
  because it had gained thirty nets and lost one. What shipped was a board with the entire
  hand-routed +5V distribution gone -- 21 segments and 4 vias, U2's output to U6 -- and only
  `freeze_routes.py`'s additive contract caught it, twenty minutes after the fact.

  The cure is `route.py`'s own protection map (issue #521): a `protected_nets` object in the
  sibling `.kicad_pro`, which every rip channel consults -- the pre-run `--rip-existing-nets`
  expansion, all six in-run rip ladders via `filter_rippable_blockers`, and the octolinear
  smoothing pass. `route_external.protect()` writes it from `excluded_nets()` after
  regenerating, so the two lists cannot drift. Protection lifts only for a net named EXACTLY,
  with no glob, in `--nets` or `--rip-existing-nets`; `!*/+5V` carries a `*` and `!GND` is not
  the string `GND`, so nothing this repo passes lifts it by accident. The reason string is
  free text (`hand-routed` here); only the literal `locked` is special, and that one can never
  be overridden.

- **Git Bash mangles every rip-list argument silently.** MSYS path conversion rewrites any
  argument starting with `/` into a Windows path, so `/outputs/PWM_FL_B` arrives at route.py as
  `C:/Program Files/Git/outputs/PWM_FL_B` and matches nothing -- no error, just a rip list that
  does nothing. Net names on this board all start with `/`. Export `MSYS2_ARG_CONV_EXCL='*'`
  before the run, and verify with `python -c "import sys; print(sys.argv[1:])"` rather than
  assuming. The same conversion silently redirects `kicad-cli`'s `-o /tmp/x.json` to the
  drive root, `D:\tmp`.

- **Route the planes first is *their* advice, not ours.** The tool's README recommends
  `route_planes.py` before `route.py` so plane-drop vias land on real fill. This board already
  pours its planes and places all 142 ground drops in `gen_pcb.py`, so that step is skipped
  deliberately — running it would place a second set of taps.
- **Nothing this repo writes carries a zone fill.** `gen_pcb.py` emits all **seven** zones — GND
  on `In1.Cu`, `In3.Cu`, `In6.Cu` and `B.Cu`, `/VBAT` on `In4.Cu`, `/+24V` on `B.Cu`, and
  `/power_input/GND_IN` on `F.Cu` (corrected 2026-09-27; this bullet used to say "six", the
  six-layer board's count) — as outlines with no `filled_polygon`, and KiCad fills them on load.
  Two consequences, both of them regular
  false alarms rather than findings:

  `check_drc.py` needs **`--refill-zones`** when run standalone, for the same reason KiCad's own DRC
  does here — a board with outlines and no fill reports plane opens that are not real.

  `check_connected.py` has no such flag, so **every "pad <-> zone" pair it reports on a planed net
  is an artefact**. It reported `/power_input/GND_IN` open at `(41.100, 74.000) F.Cu pad <-> (42.000,
  36.000) F.Cu zone`; that pad is U10.8, and it sits well inside the GND_IN outline (x 22..62,
  y 36..119.5), as do all twelve GND_IN pads. There is simply no copper there yet for it to trace.
  The authority on plane connectivity is KiCad's own DRC with `--refill-zones`; `check_grounds.py`
  is the authority on the GND / GND_IN split.

  DRC's own authority has a gap, though: a zone that fills as two disconnected islands is an
  *unconnected item*, not a violation, so `--exit-code-violations` reports 0 either way. It shows
  up in the report body as an `[unconnected_items]` block whose two anchors are the same zone
  paired with itself — `check_zone_islands.py` parses `output/drc.rpt` for exactly that signature
  and fails the build on it. Run it after `kicad-cli.exe pcb drc --refill-zones`.
- **The two repo guards are not optional.** GND and GND\_IN are separate nets that meet at exactly
  two places (L2 winding B, and R3). Nothing in DRC enforces that, because a pour never shorts to a
  foreign net — `check_grounds.py` is what catches it, and the wrapper runs it on the router's
  output for that reason.
- Limitations the tool states: no push-and-shove, no blind or buried vias, no per-region design
  rules. None of those bite this board.
- Both `Orthoroute` (`C:\Program Files\Orthoroute`) and this are installed. Orthoroute was not
  chosen: KiCadRoutingTools has the first-class CLI, which is what a generated-board workflow needs.

### 5.4 The eight-layer run — 2026-09-23 re-layout, Task 10, board as committed

**The figure to beat, from §5.2: 72 unconnected items, of which 51 are nets the router never
sees** (`AR_SKIP_CLASSES` covers `FEED`, `POWER` and `CAN`) — so **21** was the router-attributable
number on the six-layer board.

The 200 × 140 mm, 8-layer board — four signal layers again (`F.Cu`, `In2.Cu`, `In5.Cu`, `B.Cu`;
`In4.Cu` is no longer a signal layer, see §3 above) — carries, measured this session directly
against `mccan.kicad_pcb`:

| | §5.2 (six-layer, `64182bf`) | This board (eight-layer) |
|---|---|---|
| Frozen copper | 3629 seg / 568 via | **5119 seg / 1401 via** (`check_geometry.py`, this session) |
| KiCad DRC violations | 22 | **9**, all `via_dangling` (`kicad-cli pcb drc --severity-error --schematic-parity --refill-zones`, this session) |
| Unconnected items | 72 | **11** |
| Footprint errors | not recorded | **0** |

**The 11 remaining are almost all signal nets, not the FEED/POWER/CAN class the six-layer run
was still hand-routing at this stage.** Read from the DRC JSON directly this session, the 11
items decompose into 10 distinct nets: `/outputs/MUXIN_FL_R`, `/outputs/MUXIN_RR_G`,
`/outputs/PWM_FL_B`, `/outputs/PWM_FR_B`, `/outputs/PWM_RL_G`, `/outputs/PWM_RR_B` (two items —
a three-pad chain, U7 pin 18 / Q9 pin 5 / R51 pin 1, each pair counted separately),
`/outputs/PWM_RR_R`, `Net-(U9-IN0)`, `Net-(U9-IS)` (the last two are U9's own pins) — all nine
of them ordinary signal nets in the router's own remit — plus one `GND` pad, U4 pin 4, which is
not: `GND` is a poured plane, not a routed net, so this one dangling via is a board-assembly
question (why a via meant to drop onto the plane did not land connected) rather than a routing
failure of the kind this section otherwise tracks.

**This is not yet a closed board** (`fabrication.md` §16, §1) — 11 unconnected items is still
11 more than zero — but the shape of the remainder changed completely: on the six-layer board
most of the gap was nets not yet attempted (51 of 72); on this one, all but one of the 11 are
nets the router *did* attempt and nearly closed. The extra layer pair did what §1 of the
2026-09-23 re-layout spec predicted — it did not just make the congested region easier to route,
it converted the failure mode from "no room to try" to "a handful of individual nets to finish
by hand", which is a much smaller remaining task.

---

## 7. Plan4 (140 × 100 mm, phase B Task 7) — what changed

Sections 1–6 describe the plan3 200 × 140 mm board. For plan4:

- **`gen_pcb.py` has no built-in router any more** (phase B Task 3 removed it). `AR_GRID`,
  `AR_W`, `AR_CLEAR`, `AR_VIA`/`AR_VIA_DRILL` and `AR_EDGE` survive as the router geometry only —
  the Default net class: 0.2 mm track and clearance, 0.6/0.3 mm via, 0.1 mm grid, 0.5 mm from the
  edge. `routes_signal.json` absent means no signal copper, not a fallback router. `AR_SKIP=1`
  still makes the input board (it skips the frozen file).
- **Stack:** signal layers F.Cu, In2.Cu, In5.Cu, B.Cu; GND planes In1, In4, In6; In3 the power
  layer (VBAT, VBAT_B). In5 also carries the FEED_B_P pour, which is an obstacle.
- **Hands-off classes:** `FEED_B`, `FEED`, `CAN` (hand-routed in Task 6), except **GND_IN**, which
  has no hand copper and is handed to the router as a plane net.
- **Plane nets:** GND and GND_IN go in `--nets` and `--power-nets`. KiCadRoutingTools places no
  plane taps in the pour step (its #562), so the route step welds every SMD ground pad into its
  pour with a drop via. This replaces plan3's `gnd_drops`.
- **POWER rails** (`+3V3_ALW`, `+5V`, `VLOGIC_IN`) are routed at 0.5 mm, joining the buck copper
  Task 5 laid by hand.
- **Passes**, each protected from the ones after it (the protection map in each pass's
  .kicad_pro; route.py's via-in-pad decline path once ripped SNS_A and could not put it back):
  1. `SNS_A/B/C` only, on In5.Cu (GND on In4 and In6), F.Cu priced 10x for the pad escapes,
     with `--keepout` polygons on User.2 over the feed-B region and the bucks.
  1b. The quads' control nets (U11-U13 pins 2-13), on a 0.05 mm grid, before anything else
     crowds the field south of them.
  2. Every other signal net and the GND/GND_IN pad welds, on all four signal layers -- but
     not the logic rails: routed together, +3V3_ALW went first and walled in U11's pins.
  2b. The POWER rails (`+3V3_ALW`, `+5V`, `VLOGIC_IN`) at 0.5 mm.
  3. Whatever 2/2b left open, on the 0.05 mm grid, with rip authority over every router-owned
     net (never the SNS lines or hand-routed nets).
  The freeze diffs the unrouted input against the final output, so every pass's copper is frozen.
- **Hand-routed in `layout_pcb.py`, not left to the router**, because the router boxed them in
  on a near-empty board (geometry, not congestion -- more layers would not have helped):
  the quads' shared `DIAG_SEL0_Q/SEL1_Q/EN_Q` (pins 6-8 stub to staggered vias under NC pins
  9/10, three parallel In2 buses) and U14's control pins 2-6 (stubs to two via columns in a
  notch in the F.Cu FEED_B_P pour, picked up on In2 under feed B).
- **Rule-area keep-outs** (real KiCad keep-out zones, per layer, honoured by route.py in every
  pass without a flag) are written into the pass-1 input and carried through: the FEED_B_P
  pour on F.Cu/In5 (notched) and B.Cu, the VBAT_B source pour on F.Cu, and a strip east of
  U10's ON pin.  A signal through a power pour is DRC-legal -- the pour clears around it -- and
  carves a slot across a 6.4 A path; the ON strip is check_power_paths' 0.5 mm guard.  They live
  only in the router's scratch boards.
- **Floors.** `--escalation board` lets a failing net descend to the board's declared floors,
  and the board declares 0.15 mm clearance for its fine-pitch fan-outs -- below the Default
  class's 0.2, which KiCad's DRC enforces.  So the router's scratch project gets
  `rules.min_clearance` = 0.2 (width may still neck to 0.15), and because route.py writes its
  own relaxed floors back into each OUTPUT project ("FAB FLOOR RELAXED"), routed.kicad_pro is
  reset from the pass-2 copy before pass 3 reads it and again before the gates grade it.
- **Gates** (all must pass): `check_geometry --freeze-drops`, the tool's `check_connected` /
  `check_drc` / `check_weird`, then `check_vias`, `check_grounds`, `check_plane_width` (IPC-2152
  on every power pour) and `check_power_paths`.  Three are graded for what they cannot see:
  `--freeze-drops` reports (not fails) the sub-0.01 mm nubs freeze_routes.py drops;
  `check_drc` items are accepted only where the pad belongs to a part with a `land pattern`
  rule in mccan.kicad_dru and the real gap meets it (the tool skips those rules and grades the
  net class instead); `check_weird` accepts only spare copper (redundant-cycle,
  removable-segment).  KiCad's own DRC on the regenerated board is the final word.
- **Folding in** is a loop with KiCad as the oracle for stubs:
  ```
  python scripts/freeze_routes.py && python scripts/gen_pcb.py
  kicad-cli pcb drc --severity-all --schematic-parity --refill-zones -o output/drc.rpt mccan.kicad_pcb
  python scripts/freeze_routes.py --drop-dangling output/drc.rpt && python scripts/gen_pcb.py
  kicad-cli pcb drc --severity-all --schematic-parity --refill-zones --exit-code-violations -o output/drc.rpt mccan.kicad_pcb
  ```
  route.py's cleanup leaves the odd stub in a corner whose two tracks already meet (route13: two,
  0.14 and 0.175 mm), under check_weird's tolerance.  Three attempts at predicting KiCad's
  track_dangling test in freeze_routes.py either missed them or dropped a hundred pieces KiCad
  never flagged, so `--drop-dangling` drops exactly the router segments KiCad's report names.
  `--refill-zones` matters: without it every pad weld into a pour reads as unconnected.
- **Rules touched in Task 7:** `min_connection` 0.2 -> 0.15 (= `min_track_width`; a legal
  0.15 mm track is a 0.15 mm connection, and the quads' fine passes need 0.15), and a
  `GND plane neck` rule in mccan.kicad_dru letting GND zone copper neck to 0.12 mm between via
  antipads (four spots on each GND plane; tracks and every other pour keep 0.15).
- **`check_geometry`** allows a track on a plane layer where its own net is poured on that layer
  (VBAT_PROT's test-pad feed on In3), or (2026-12-11) where no other net's pour lies under it:
  the single feed's logic feed and return on bare In3. A plane-layer track that reaches into a
  foreign pour is still a slot and fails.

## 8. Re-routing a few nets: `--only` (2026-12-26, lamp trunks)

A placement change that moves a handful of nets' pads does not need a full four-pass run, which
would re-lay all ~90 router nets. The lamp trunks moved J3–J5 (and added J12/J13), so the ten
lamp nets' frozen copper ran to pads that no longer existed. They were re-routed alone:

```
MSYS_NO_PATHCONV=1 python scripts/route_external.py --only /outputs/FL_DRL,/outputs/FL_IND,...
MSYS_NO_PATHCONV=1 python scripts/freeze_routes.py output/router/only_ko.kicad_pcb \
    output/router/only_routed.kicad_pcb --merge /outputs/FL_DRL,/outputs/FL_IND,...
python scripts/gen_pcb.py
```

- `--only` builds the input with `gen_pcb.py` as usual, except that `FROZEN_DROP_EXTRA` (an
  environment variable `gen_pcb.frozen_routes()` reads) leaves those nets' frozen copper out.
  Every other net is in the route.py protection map, named exactly. One pass on the 0.1 mm grid,
  then a fine-grid pass for anything left open that may rip only the named nets. The usual eight
  gates follow; `check_vias` grades against `only_base.kicad_pcb` (built with `AR_SKIP=1`, no
  router copper), as the full chain grades against `unrouted.kicad_pcb`.
- `freeze_routes.py --merge` replaces just those nets' entries in `routes_signal.json` and keeps
  every other net's, refusing a diff that carries copper on any net not named.
- `freeze_routes.py --merge` also fails if a named net has no new copper, which would otherwise
  drop its old copper unseen; `gen_pcb.py` warns whenever `FROZEN_DROP_EXTRA` is set, so a
  variable left exported in a shell cannot quietly strip copper from a normal build.
- Git Bash rewrites a leading `/outputs/...` argument into a Windows path; `MSYS_NO_PATHCONV=1`
  stops it.
- The lamp-net run: all ten connected on the 0.1 mm grid, no fine pass needed. `check_drc` listed
  nine pad-to-segment items, all hand copper laid after Task 7 (the VBAT bars beside the quads'
  NC pins 19/24, the pod copper at U14's NC pad 11), none on a lamp net; KiCad's DRC on the
  regenerated board, the final word, is clean.
- `route_external.py`'s U10 and NT1 keep-outs are now built only while those parts exist (both
  went with the single feed, and the module no longer imported).
