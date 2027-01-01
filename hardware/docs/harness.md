# Harness Specification

**Authority:** `../../docs/superpowers/specs/2026-09-11-esp32-mccan-pcb-hardware-design.md` §2.2, §4.1, §4.4, §5.3, §7.2, §9.1, §9.2
(Revised 2026-10-18 for the phase-A board: spec `../../docs/superpowers/specs/2026-10-17-emarked-module-redesign-design.md` §3.1, §4.1.1 supersedes the figures below. Revised 2026-11-14 for the aux stage and the plan4 layout: `../../docs/superpowers/specs/2026-11-13-aux-stage-design.md`, `../../docs/superpowers/specs/2026-11-13-board-layout-phase-b-design.md`. Revised 2026-12-11 for the **single feed**: redesign spec §4.1.1.)

**Status:** wire gauges and pinouts are derived and final. Items marked **[TO CONFIRM]** need a
catalogue lookup or a measurement on the vehicle; no part numbers have been invented.

---

## 1. Wire gauge per circuit

> **REVISED 2026-10-18 (phase-A board schematic).** The RGB strings, the Denali pair and the
> ignition wire are gone with the plan3 board. The currents below are spec §3.1 and §4.1.1. Since
> 2026-12-26 the lamp runs are 7-core trailer cable trunks and (2026-12-28) both pods one 5-core 1.0 mm² trunk (§2);
> the 22 AWG figure is left only on CAN, where it is set by terminal range, not by current.

Loose single wires (the feed, any splice tails) are **automotive-grade TXL or GXL** (thin-wall,
cross-linked, 125 deg C) -- not hookup wire. The sheathed cables are as bought (§2).

| Circuit | Current | Gauge | Notes |
|---|---|---|---|
| **Feed**, + and return (J1) | **7.5 A** worst case (both pods 6.4 A + logic and signals ≈ 1.2 A) | **1.5 mm² (≈ 16 AWG)**, the J1 pad size **[TO CONFIRM]** against the fuse | The only feed since 2026-12-11. To the bike's **15 A aux 3** through a **10 A slow-blow** harness fuse (both owner-confirmed 2026-12-11) |
| Front trunk return (J12) | **333 mA** worst case (EL359 at 2 W each, spec §3.1) | **2.0 mm²**, the trunk's big core | Two modules. Lamp trunks since 2026-12-26 (§2) |
| Rear trunk return (J13) | **333 mA** worst case (EL360, spec §2.1) | **2.0 mm²**, the trunk's big core | Two modules. One return for the whole rear trunk |
| Signal wires, 4 front + 6 rear | 0.167 A per EL360 channel | **1.0 mm²** trunk cores | One per function. Sized by the trailer cable, not by current |
| Pod trunk feeds, J10.1 (L) and J11.1 (R) | **3.2 A** per pod (measured 2026-11-12) | **1.0 mm²**, one core per pod | Since 2026-12-28 both pods share one 5-core 1.0 mm² trunk (§2). Each feed core joins that pod's red and yellow. `POD_x_PWM` on its own core: **blue** at the pod |
| Pod trunk return, J10.2 | **6.4 A** (both pods) | **1.0 mm²**, the trunk's WHITE core, on `GND_IN` | Both pods' black. Pod returns do **not** share with the lamp trunks' `GND` or any signal return. One broken return core loses both pods (§2) |
| CAN H / CAN L | signal | **22 AWG twisted pair** | Twist is required, not optional -- see §5 |

**Fuse the feed at its own wire, not above it.** The 10 A slow-blow sits above the 7.5 A worst
case (133%) and below aux 3's 15 A, so the harness fuse can act where the bike's cannot. Aux 3 at
15 A and the 10 A slow-blow are **confirmed by the owner (2026-12-11)**. The slow-blow is what
rides through pod inrush; the bring-up inrush test (`bring-up.md`) checks it with the logic running.

**The shared returns are the one easy mistake.** Each trunk's 2.0 mm² core carries two modules'
worth (333 mA front and rear), not one. Nothing in the lamp runs is tight at these currents --
but do not "save" a wire by sharing the pod returns with them.

---

## 2. Connectors, cables and glands

> **CORRECTED 2026-09-19.** TE Superseal is a wire-to-wire series and has no board-side housing.
> Every circuit leaves the box as a soldered wire tail through a cable gland, and the Superseal
> joints are **wire-to-wire, out on the harness**.

| Run | Board ref | Pins | Cable | Pinout |
|---|---|---|---|---|
| Feed | **J1** | 2 | 2 x 1.5 mm² **[TO CONFIRM]** (§4) | `FEED_P`, `GND_IN` |
| Front trunk, signals | **J3** | 4 | **7-core trailer cable** (6 × 1.0 + 1 × 2.0 mm², 8.3 mm OD), one gland | `FL_DRL`, `FL_IND`, `FR_DRL`, `FR_IND` on 1.0 mm² cores |
| Front trunk, return | **J12** | 1 | (same cable) | `GND` on the 2.0 mm² core. Two 1.0 mm² cores spare: cut back and sealed |
| Rear trunk, part 1 | **J4** | 3 | **7-core trailer cable** (as above), one gland | `RL_DRL`, `RL_IND`, `RL_BRK` on 1.0 mm² cores |
| Rear trunk, part 2 | **J5** | 3 | (same cable) | `RR_DRL`, `RR_IND`, `RR_BRK` on 1.0 mm² cores |
| Rear trunk, return | **J13** | 1 | (same cable) | `GND` on the 2.0 mm² core |
| CAN | **J8** | 2 | 22 AWG twisted pair | `CANH`, `CANL` |
| Pod trunk, left pod + return | **J10** | 3 | **5-core 1.0 mm²** (6.3 mm OD), one gland | 1 `POD_L_P` (red core), 2 `GND_IN` (white core, both pods' return), 3 `POD_L_PWM` (green core) |
| Pod trunk, right pod | **J11** | 2 | (same cable) | 1 `POD_R_P` (yellow core), 2 `POD_R_PWM` (brown core) |

### Pad row and glands (plan4 board, 140 × 100 mm)

Every tail is on the **bottom edge**, in one row, pin 1 on the left, strain-relief holes toward
the edge (`scripts/layout_pcb.py` `CABLE_ROW`):

```
 J12 | J3 front  | J13 | J4 rear 1 | J5 rear 2 | J8 CAN | J10 pods  | J1 feed | J11 pods
 2.0 | 1.0 mm²   | 2.0 | 1.0 mm²   | 1.0 mm²   | 0.5    | 1.0 mm²   | 1.5     | 1.0 mm²
 '--- front trunk --' '--------- rear trunk ---------'          '-- pod trunk, both sides of J1 --'
```

Tail positions for the enclosure (board coordinates; the board's left edge is x = 20, so subtract
20 for the distance from it). Relief holes, where each wire leaves the board, are on y = 117,
3 mm in from the cable edge.

| Cable | Tails | Courtyard x | Centre x | From board left edge |
|---|---|---|---|---|
| Front trunk | J12 + J3 | 28.70 – 54.80 | 41.75 | 21.75 mm |
| Rear trunk | J13 + J4 + J5 | 55.10 – 91.10 | 73.10 | 53.10 mm |
| CAN | J8 | 91.60 – 99.80 | 95.70 | 75.70 mm |
| Pod trunk, left pod + return | J10 | 99.90 – 115.00 | 107.45 | 87.45 mm |
| Feed | J1 | 120.40 – 130.90 | 125.65 | 105.65 mm |
| Pod trunk, right pod | J11 | 136.40 – 146.00 | 141.20 | 121.20 mm |

The pod trunk (2026-12-28, 5-core 1.0 mm²) lands on both sides of the feed: J10 (left pod and
the shared return) west of J1, J11 (right pod) east of it. J10 kept its pad 1, and J11's two pads
sit on its old pads 2 and 3, so U14's pod copper and the PWM routes did not move. A single
five-way tail fits on neither side of J1, and moving J1 would re-lay the feed's hand-drawn pours,
so the trunk's cores fan round the feed cable inside the box: strip the trunk's sheath back far
enough (about 60–80 mm) for the J10 cores to reach west past J1.

Centre-to-centre of the tail groups: 31.4, 22.6, 11.75 (CAN to J10), 18.2, 15.55 mm.

**Five glands on that wall** (six until the pod trunk, 2026-12-28; seven until the single feed,
2026-12-11), one per cable: front trunk, rear trunk, CAN, feed, pod trunk. Each trunk is one
cable split only on the board. No two runs can share a gland, because each is its own
sheathed cable and a gland seals one jacket (below). The tails span about 123 mm of the 140 mm
edge. The **lamp trunks' 8.3 mm sheath needs an M16 gland** (or M20) whose clamp range covers
8.3 mm; the **pod trunk is 6.3 mm**. The glands need not line up with the tails: the cables can
fan out inside the box to glands spaced about 20 mm apart (for example the feed near x 117 and
the pod trunk near x 140). **[TO CONFIRM]** with the glands bought and the enclosure wall.

**Each trunk is one cable and one return, on several tails** (owner, 2026-12-26: "go with trailer
cable, option E but 7 core both ways. This is 1mm2 for 6 cables and 2mm2 on the seventh. Outer
sheath is 8.3mm diameter."). A relief footprint has one hole size, so the 2.0 mm² return core
lands on its own tail (J12 front, J13 rear) and the 1.0 mm² cores on J3 (front) and J4 + J5
(rear: the rear's six signals are split 3 + 3, one tail per lamp). Each trunk is a single
sheathed cable through a single gland, split only on the board. Strip and dress it as one cable.

**The front trunk's two spare 1.0 mm² cores are cut back and sealed at both ends.** In the box,
trim them flush with the jacket; at the far end, fold them back under the breakout's adhesive
heatshrink. They get no pads: the tail row has 0.5 mm to spare, and an unconnected pad would
buy nothing. A spare is there if a lamp core is ever damaged, by re-terminating it.

**Rear modules are Oxford EL360s (2026-11-07).** Their wires land as follows:

| EL360 wire | Function | Board pin |
|---|---|---|
| Black | Negative | the rear trunk's 2.0 mm² return (J13), spliced at the breakout |
| Grey | Running light | `RL_DRL` / `RR_DRL` |
| Red | Brake | `RL_BRK` / `RR_BRK` |
| Yellow | Indicator | `RL_IND` / `RR_IND` |

The front modules are Oxford EL359s, with three wires: **black, red and yellow** (owner,
2026-12-25). Functions **confirmed by the owner, 2027-01-01**:

| EL359 wire | Function | Board pin |
|---|---|---|
| Black | Negative | the front trunk's 2.0 mm² return (J12), spliced at the breakout |
| Red | Running light | `FL_DRL` / `FR_DRL` |
| Yellow | Indicator | `FL_IND` / `FR_IND` |

The EL360 budget is 0.167 A per channel and 333 mA on the rear return (spec §2.1). The trunk
cores carry that with a great deal of margin.

**Gland sizes are [TO CONFIRM]** against the cables bought: the trunks are 8.3 mm (M16 or M20);
the pod, feed and CAN cable ODs are still to be measured. Order for each run: **one cable gland** of the right clamp range, **sheathed
multi-core cable**, the trunk-side mating housings (the lamps and pods already have theirs), terminals in the correct wire-gauge range, wire seals,
and **cavity plugs for any unused cavity** -- an unplugged cavity is an IP67 leak.

### Lamp and pod connectors: Sumitomo MT 090 sealed, 1.0 mm² cable (owner, 2026-12-25)

The owner has bought the parts for the lamp and pod joints. Their words: "1mm2 is the wire, MT090
Sumitomo Sealed motorcycle connector."

- **Connector system: Sumitomo MT 090 sealed** (0.90 mm tab, single-wire seals). It replaces the
  TE Superseal named in the correction above as the wire-to-wire joint at each lamp and pod.
- **Cable:** the owner's 1.0 mm² sheathed 3-core (TW03/01.30, 5.6 mm maximum OD, cores black, red,
  green) and 4-core (cores green, red, white, black; OD and temperature data **[TO CONFIRM]**) for the lamp drops and the pod drops; **7-core trailer cable** for the two lamp trunks (2026-12-26): 6 × 1.0 mm² rated 16.5 A
  per core + 1 × 2.0 mm² **WHITE** rated 21 A, 8.3 mm OD, cores red, black, green, yellow, brown,
  white, blue; and a **5-core 1.0 mm²** cable for the pod trunk (2026-12-28): 16.5 A per core,
  6.3 mm OD maximum, cores red, yellow, white, green, brown (data sheet figures from the owner,
  2026-12-29; temperature limits under "Protection of the pod cable" below).
- **The full pin-by-pin wiring, with colours, is in [`wiring-guide.md`](wiring-guide.md)**,
  generated from the same table as the board's tail labels.
- **Housing, terminal, wire-seal and cavity-plug part numbers: TBD**, to be copied from the parts
  the owner holds. None are invented here.

**Which cable goes where (from the pinouts, not assumed):**

| Load | Conductors used | Cable | Notes |
|---|---|---|---|
| Aux pod L / R (J10, J11) | 4 wires: red + yellow (+12 V), black (return), blue (PWM) | **Pod trunk**, then a **3-core** drop per pod | Trunk and drops meet at the pod breakout (below) |
| Rear EL360 L / R | 4: black (negative), grey (running), red (brake), yellow (indicator) | **Rear trunk**, then a **4-core** drop per lamp | Trunk and drops meet at the rear breakout (below) |
| Front EL359 L / R | 3: black (negative), red (running), yellow (indicator) | **Front trunk**, then a **3-core** drop per lamp | Colours confirmed by the owner 2026-12-25, functions 2027-01-01 |

**Lamp trunks, splits and MT 090 joints (2026-12-26; plug position 2027-01-01).** Each trunk runs
from its gland to a split near its pair of lamps. There its cores are spliced to one 1.0 mm² leg per
lamp (3-core front, 4-core rear). **The MT 090 plug is at the lamp end of the leg**, and its mating
half is on the lamp's own wires, so a lamp comes off without disturbing the split. The pods are the
same (plug position: coordinator's choice, shown to the owner 2027-01-01).
The trunk's 2.0 mm² return is spliced to two 1.0 mm² wires at the split, so **every terminal on the
trunk side of a plug is the 1.0 mm² size**. **The lamps and pods are
already in MT 090 housings** (owner, 2027-01-01; wires about 1.5 mm OD on the lamps, 2 mm on the
pods), so nothing is crimped on their side. Make up only the trunk-side half, and match it to the
fitted half **by cavity position**.

| Sealed crimp splices at the split | With leg cables | 7-core only, split white |
|---|---|---|
| Front lamps | 5 (4 straight, 1 white to two blacks) | 1 (white to two white tails) |
| Rear lamps | 7 (6 straight, 1 white to two blacks) | 1 (white to two white tails) |
| Pods | 5 (4 straight, 1 white to two blacks), plus 1 per leg at the plug for the split red: **7 in all** | not used for the pods |

Use one build per trunk. The front and rear may differ, since they are separate trunks. With leg
cables, the cores join like this (leg colours are below and in the wiring guide):

| Trunk core (colour) | Board tail | Split (leg build) | MT 090 plug, at the lamp | Lamp wire |
|---|---|---|---|---|
| **Front trunk** | | | | |
| 1.0 mm² **black** | J3.1 `FL_DRL` | 1 splice to the leg | FL | red (running) |
| 1.0 mm² **yellow** | J3.2 `FL_IND` | 1 splice to the leg | FL | yellow (indicator) |
| 1.0 mm² **brown** | J3.3 `FR_DRL` | 1 splice to the leg | FR | red |
| 1.0 mm² **green** | J3.4 `FR_IND` | 1 splice to the leg | FR | yellow |
| 2.0 mm² **white** | J12.1 `GND` | 1 splice, to both legs' black | FL and FR | **black** |
| 1.0 mm² **red**, **blue** | none (spare) | folded back, sealed | — | — |
| **Rear trunk** | | | | |
| 1.0 mm² **black** | J4.1 `RL_DRL` | 1 splice to the leg | RL | grey (running) |
| 1.0 mm² **yellow** | J4.2 `RL_IND` | 1 splice to the leg | RL | yellow (indicator) |
| 1.0 mm² **red** | J4.3 `RL_BRK` | 1 splice to the leg | RL | red (brake) |
| 1.0 mm² **brown** | J5.1 `RR_DRL` | 1 splice to the leg | RR | grey |
| 1.0 mm² **green** | J5.2 `RR_IND` | 1 splice to the leg | RR | yellow |
| 1.0 mm² **blue** | J5.3 `RR_BRK` | 1 splice to the leg | RR | red |
| 2.0 mm² **white** | J13.1 `GND` | 1 splice, to both legs' black | RL and RR | **black** |

Trunk core colours **confirmed by the owner, 2026-12-28** (the usual UK 7-pin trailer colours,
with blue as the right brake). Warnings:
- **WHITE is the return on every trunk, not a feed.** It is the 2.0 mm² core here.
- **LAMP BLACK -> TRUNK WHITE.** Each lamp's own black is its return and joins the trunk's white,
  **not** the trunk's black, which is the left running light.
- The EL360's red is brake. The EL359's red is the running light (owner, 2027-01-01).

**Pod trunk, breakout and MT 090 joints (owner, 2026-12-28).** Both pods share one 5-core
1.0 mm² cable (6.3 mm OD), from its gland to a breakout near the pods. There it splits into two
1.0 mm² 3-core legs, one per pod, each with an MT 090 plug at the pod end. The owner's aim: one hole in the case
instead of two.

| Trunk core (colour) | Board tail | Breakout (sealed crimp splices, adhesive-lined heatshrink) | Pod drop core | Pod wire |
|---|---|---|---|---|
| 1.0 mm² **red** | J10.1 `POD_L_P` | 1 splice | L core 1 (red) | red and yellow, through the leg's split red |
| 1.0 mm² **white** | J10.2 `GND_IN` | 1 splice, to both legs' core 2 | L and R core 2 (black) | **black** |
| 1.0 mm² **green** | J10.3 `POD_L_PWM` | 1 splice | L core 3 (green) | blue |
| 1.0 mm² **yellow** | J11.1 `POD_R_P` | 1 splice | R core 1 (red) | red and yellow, through the leg's split red |
| 1.0 mm² **brown** | J11.2 `POD_R_PWM` | 1 splice | R core 3 (green) | blue |

Core colours **confirmed by the owner, 2026-12-28**. White is the return here too, as on the lamp
trunks; trunk yellow is a +12 V feed, so a yellow-to-yellow slip cannot put 12 V on a PWM core.
- **L POD YELLOW -> TRUNK RED.** The left pod's yellow is its second +12 V input. Both it and the
  pod's red are fed from the trunk's **red**, never a PWM core. The right pod's red and yellow are
  both fed from the trunk's **yellow**.
- **One broken return loses both pods.** The white core is the only return for both. If it, its
  splice or its solder joint opens, both pods go dark together (their return current then has
  only the PWM inputs' 2.4 kΩ, a few mA that the PWM clamp takes). Before the trunk, each pod had
  its own return. Inspect the breakout splice at each service (§6).

**Pod plug: 4-way, pod red and yellow in separate cavities (owner, 2027-01-01).** The pod's own plug
is left as supplied; cavity numbers are **[TO CONFIRM]** from the housing.

| Pod wire facing the cavity | Our side | Net |
|---|---|---|
| red | leg red, first wire of the split | `POD_x_P` |
| yellow (second +12 V) | leg red, second wire of the split | `POD_x_P` |
| black | leg black | `GND_IN` |
| blue (PWM input, 2.4 kΩ to black inside the pod) | leg green | `POD_x_PWM` |

- **Splitting the red** (coordinator's proposal, shown to the owner 2027-01-01): just before the
  plug, one sealed crimp splice takes the leg's red to two 1.0 mm² wires. Each has its own terminal
  and seal: never two wires through one seal. All four cavities are used.
- **Contact current:** red and yellow are separate inside the pod (2026-12-02), so each contact
  carries its own share of the pod's 3.2 A, not measured separately. 3.2 A is the upper bound on
  either, and if one contact fails, that part of the pod goes dark rather than loading the other.
- **PWM:** pod yellow is a +12 V input and never goes to a PWM core.

**3-core leg colours, confirmed by the owner 2026-12-29.** Pod legs: red = +12 V (pod red +
yellow), black = return, green = PWM (pod blue). EL359 legs: red = running light, black = return,
green = indicator (EL359 yellow). **LEG BLACK -> TRUNK WHITE at every breakout**, never the lamp
trunk's black. Full tables in [`wiring-guide.md`](wiring-guide.md).

**Rear 4-core leg colours, confirmed by the owner 2027-01-01.** Red = brake (EL360 red), green =
indicator (EL360 yellow), white = running light (EL360 grey), black = return (EL360 black).
**BLACK AND WHITE SWAP AT THE SPLIT:** leg black joins trunk white; leg white joins trunk black
(left) or brown (right). White to white shorts the running-light output to ground; black to black
puts its +12 V on the lamp's return. Label the cores and meter-test before sealing.

**Alternate lamp build: no legs, split white (owner, 2027-01-01).** For both lamp trunks, where the
split is about **0.5 m or less** from the lamps. The sheath ends at the split and its cut end is
sealed. The trunk cores run unbroken to the MT 090 plugs in supported sleeving, so the only joint is
trunk white (2.0 mm²) to two 1.0 mm² return tails. **Both tails are white** (the white core of 4-core
offcuts; coordinator's choice, shown to the owner 2027-01-01), so white means return from the board to the plug, where it meets the lamp's black. Trunk
black is the left running light (switched +12 V) and must never meet a lamp's black. The gland
still seals on the trunk's sheath. The pods keep their 5-core trunk and 3-core legs. Plug tables are
in [`wiring-guide.md`](wiring-guide.md).

**EL360 runs** (per rear lamp): black → the rear trunk's 2.0 mm² return (J13, via the breakout
splice), grey → `RL_DRL`/`RR_DRL`, red → `RL_BRK`/`RR_BRK`, yellow → `RL_IND`/`RR_IND`.

**Feed:** unchanged. There is one fused run on aux 3 (a 15 A circuit) through a 10 A slow-blow
harness fuse (§4), on 1.5 mm² **[TO CONFIRM]**. **Red = +12 V (J1.1), black = ground (J1.2)**
(owner, 2026-12-29). Feed black is ground; the lamp trunks' black is a switched lamp wire, so never
join the two. The MT 090 parts are for the lamp and pod joints,
not the feed.

**Is 1.0 mm² right for each run?**

The figures below take 1.0 mm² copper as about 18.1 mΩ/m at 20 °C and about 22.5 mΩ/m at 80 °C,
and count the conductor out and back. Terminal and crimp resistance are not included.

| Run | Current | Drop over 1.5 m (3 m loop) | Drop over 2.0 m (4 m loop) | Verdict |
|---|---|---|---|---|
| Pod trunk feed, 1.0 mm² (one way) | 3.2 A | 0.09 V at 20 °C, 0.11 V at 80 °C | 0.12 V, 0.14 V | **OK** |
| Pod trunk return, 1.0 mm² white (one way) | 6.4 A (both pods) | 0.17 V at 20 °C, 0.22 V at 80 °C | 0.23 V, 0.29 V | **OK.** Twice each pod's own return before the trunk |
| Pod drop, 1.0 mm² feed + return (0.5 m, 1 m loop) | 3.2 A | 0.06 V at 20 °C, 0.07 V at 80 °C | | **OK** |
| **Pod total**, 2 m trunk + 0.5 m drop, hot | 3.2 A feed, 6.4 A return | | **0.50 V**, 3.7 % of 13.5 V | **OK** for a lamp at its full-beam load |
| EL360 channel (indicator, running or brake) | 0.167 A (spec §2.1) | 0.01 V | 0.01 V | **OK, and oversized.** 1.0 mm² is chosen for robustness and the terminal range, not for current |
| Rear trunk return (2.0 mm², about 9.1 mΩ/m) | 0.333 A | under 0.01 V | under 0.01 V | **OK** |

- **Pod PWM levels with the shared return.** The buffers drive the blue wire from the board's
  ground; each pod reads it against its own black, which sits up to 0.29 V (2 m trunk, hot) plus
  0.04 V (its drop) above the board's `GND_IN`, shared with the other pod. PWM high at the pod:
  (5 V − 0.33 V) × 2.4 / 2.95, about **3.8 V**; low about **−0.27 V** across the 2.4 kΩ
  (0.11 mA, harmless). One
  pod's pulses move the other's reference by up to 0.14 V. The pod's threshold is not published;
  3.8 V is well above a 5 V logic input's 2.0–2.5 V, but it is 0.4 V under the ~4.2 V Oxford's own
  controller gives. **Check on the bench**: both pods on, full beam, PWM sweep, at the real trunk
  length.
- **Protection of the pod cable: OK as it is, with two conditions** (closed 2026-12-29).
  U14 trips only at 77–99 A (`IL(OVL0)`), so below that a fault is held only by the **10 A
  harness fuse**, which also carries the 7.5 A feed. The two conditions:
  1. **The harness fuse must open within 10 minutes at 13.5 A (135 %).** Automotive blade fuses
     are specified this way (Littelfuse's MINI 58 V sheet: holds at 110 %, opens in 0.75–600 s at
     135 %). Check the table of the part bought. Do **not** use a glass 5 × 20 time-lag (T) fuse:
     that type can carry well above 135 % for a long time.
  2. **Route the trunk and the legs through air below 60 °C**, and below 50 °C where there is a
     choice.

  **Cable data** (owner, 2026-12-29; the 3-core is part TW03/01.30, the 5-core is the same type):
  1.0 mm² per core (32/0.20 plain copper), cores ISO 6722:2006 Class B, 105 °C hard PVC, PVC
  sheath, **working temperature −15 to +70 °C**, 60 V max, nominal 16.5 A per core. Maximum OD:
  3-core 5.6 mm, 5-core 6.3 mm.

  **What 16.5 A means.** The sheet does not say. The same figure is quoted for the 3-, 5- and
  7-core, and it only fits **one loaded core in free air at 30 °C** (estimated 69 °C). With all
  cores loaded, the 3-core would reach about 97 °C and the 5-core about 130 °C. Grouped and in a
  hot bay, take about **10 A per core** (16.5 × 0.7 × 0.87).

  **Estimated temperatures** (still air, natural convection and radiation; not measured). "Taped"
  halves the cooling, for a run bundled with other cables:

  | Case | Core currents | In 50 °C air, sheath / hottest core | Same, taped | Air that puts the sheath at 70 °C (taped) |
  |---|---|---|---|---|
  | Normal, 5-core | 3.2 + 3.2 + 6.4 A | 55 / 56 °C | 59 / 60 °C | 65 °C (61 °C) |
  | Normal, 3-core leg | 3.2 + 3.2 A | 52 / 52 °C | 53 / 54 °C | 68 °C (67 °C) |
  | Fuse at 11 A, never opens | 9.8 + 9.8 A | 63 / 66 °C | 75 / 78 °C | 57 °C (45 °C) |
  | Fuse at 14.5 A, both pods on | 10.1 + 3.2 + 13.3 A | 70 / 74 °C | 87 / 92 °C | 50 °C (32 °C) |
  | Fuse at 14.5 A, one pod, logic idle | 14.5 + 14.5 A | 78 / 84 °C | 103 / 110 °C | 42 °C (16 °C) |

  The fuse also carries the logic branch (up to 1.2 A) and the other pod (3.2 A), so a faulted
  pod's core gets only what is left. The white return gets both pods' current.
  - The cable warms with a time constant of about 3 minutes, so the 14.5 A rows are nearly reached
    before the fuse opens. In free air the cores stay below their 105 °C class. The worst taped
    case passes it by about 5 °C, for minutes. The **sheath** goes over its 70 °C working limit
    during such a fault: accepted, as a rare fault, but inspect the cable after one.
  - A fault that holds the fuse near 11 A can last indefinitely. In 50 °C air that is within the
    sheath's limit in free air and about 5 °C over it when taped.
  - **Inline 5 A fuses at the box end: not fitted.** They would hold 3.2 A, but at about 64 % of
    rating before derating for heat, and the pods' inrush is still unmeasured, so nuisance
    blowing cannot be ruled out. They would not cap the return at 10 A either: two 5 A fuses hold
    about 11 A and can pass 13.5 A for minutes, much like the 10 A fuse. They do protect a single
    faulted leg better (6.75 A), at the cost of two more sealed holders. Revisit if the inrush
    test or the route's temperature goes badly; it is a harness change only.
  - **Inside the box** the design ambient is 85 °C, above the sheath's 70 °C. Strip the sheath
    just inside the gland, so that only the 105 °C cores run through the box. The 6.4 A return
    then sits near 92 °C. `bring-up.md` Stage 8 measures the real box temperature.
  - **Cold:** do not flex or fit the cable below −15 °C.
  - **No board change** in any of these cases.
- **Real run lengths** replace the 1.5 m and 2 m above after the trial fit (§7).

**Board side: decided 2026-12-26 -- the board changed for the trunks.** The old J3-J5 had
0.5 mm² holes (1.15 mm), too small for 1.0 mm². One cable per lamp (8 cables) did not fit the
edge or the glands, so the owner chose the two 7-core trailer-cable trunks: six cables and six
glands, as before.
- J3, J4, J5 now have **1.75 mm holes** (KiCad's 1 mm² size), J12 and J13 **2.5 mm holes**
  (2 mm² size) for the return cores.
- They are project footprints (`scripts/gen_fp_tails.py`): KiCad's 1 mm² / 2 mm² relief
  footprints with the pad-to-relief distance cut from 16.2 to **12.6 mm** and from 23.4 to
  **12.0 mm**. At stock spacing the pads landed on the In3 logic feed along y 101. The cost is a
  tighter wire loop between the two holes: a bend radius of about 6 mm, about 2.9 × a 1.0 mm²
  trailer core's OD (about 2.2 mm) and about 2 × the 2.0 mm² core's (about 2.8 mm), against
  KiCad's 3 ×. Accepted by the owner 2026-12-26 ("accept both, carry on"). Measure the cores
  **[TO CONFIRM]**.
- **Fitting the trunk tails:** form each wire's loop gently by hand, around a rounded former
  (a 10–12 mm rod or a pen barrel) before soldering, then thread it through the relief hole. Take
  particular care with the **2.0 mm² return core** on J12 and J13, the stiffest and closest to its
  bend limit: **do not kink it** and do not pull it tight against the hole edge. A kinked core
  is cut back and re-formed, not straightened.
- **The J12/J13 relief holes are the weakest anchor on the board.** Their 4.4 mm holes at y 117
  leave only 0.8 mm of board to the cable edge (the 3.2 mm holes leave 1.4 mm, J1 1.25 mm). The
  relief loop takes the pull against that web, so the 2.0 mm² core must not be the one that
  carries the cable's pull: **the gland clamps the trunk**, and the inside service loop stays
  slack (below).

**MT 090 terminal and seal sizing** (fill from the owner's parts):
- **Only the trunk-side half is made up.** The lamps' and pods' halves come fitted.
- **Terminal:** the MT 090 sealed terminal whose crimp range covers
  **1.0 mm²** (the trunks' 2.0 mm² returns are spliced to 1.0 mm² before the plug). The part numbers are TBD.
  Crimp with the matching die.
- **Wire seal:** chosen by the **insulation OD of a single core**, not the cable jacket. The MT 090
  seals each wire in its cavity. Measure the core OD of the cable that reaches the plug: the 3-core or
  4-core leg, or in the 7-core-only build the trunk core and the white tail (thin-wall 1.0 mm² is
  about 1.9–2.0 mm, standard-wall about 2.4–2.7 mm). Seal part numbers are TBD.
- **The cable jacket is not sealed by the connector.** Where the jacket is stripped back to the MT
  090, seal its cut end with adhesive-lined heatshrink or a boot (see "The cable must be sheathed"
  below), or water wicks between the cores.
- **Current rating** of the MT 090 terminal: confirm from Sumitomo's catalogue that it is at least
  3.2 A continuous **[TO CONFIRM]**. A retailer's listing (Eastern Beaver, 3-pin MT 090) gives 15 A per
  contact, well above it, but no Sumitomo figure was found.

### The cable must be sheathed, and this is not a detail

**A gland seals on a single round jacket.** Loose wires pushed through one gland do not seal --
the gland closes on the bundle's outline and leaves gaps between the conductors. Every run above
is therefore a **sheathed multi-core cable**. Automotive-grade sheathed cable is stiffer than
loose TXL, so allow bend radius at the gland.

Seal the **cut ends** of multi-core cable too (heatshrink or a sealing boot): a sheath will wick
water along the space between cores if both ends are left open.

### Board side: soldered tails with strain relief

J1, J3, J4, J5, J8, J10–J13 are **not connectors**. They are `Connector_Wire:SolderWire` *_Relief*
footprints: each conductor gets a plated hole plus a second, unplated hole to thread the wire
back through. **That second hole is the strain relief and it is not optional** -- nothing else
mechanically restrains these wires, and without it a pull on the cable lifts a pad off the board.

Hole sizes follow the conductor: J1 uses the 1.5 mm2 footprint (2.15 mm plated holes), J3-J5
and J10/J11 the 1.0 mm2 size (1.75 mm), J12/J13 the 2 mm2 size (2.5 mm) for the lamp trunks' return
cores, and J8 the 0.5 mm2 footprint (1.15 mm) for 22 AWG. The strain-relief holes beside them are
3.5, 3.2, 4.4 and 2.6 mm. J3-J5, J12 and J13 are the short-relief project footprints above;
J10 and J11 are KiCad's stock 1 mm2 1x03 / 1x02 (16.2 mm relief loop, pads on y 100.8 as before).
**Each tail pin is labelled on the top silkscreen** with its wire colour and function, and each
cable's name beside its tails (2026-12-28; `scripts/wiring.py`, checked by `check_wiring.py`).

**Leave a service loop inside the box.** The board can only be lifted clear if there is enough
slack to pull it out with the glands slackened.

### There is no ignition wire

Ignition sense was deleted (spec §9.3 item 5, §6.2): CAN is off when the bike is off, so bus
activity is the wake source. J1 is 2-pin and the three-cavity PWR connector, its two topologies
and the R37/R38 population option are gone. A feed that dies with the ignition simply leaves the
board unpowered, which is correct.

**Terminal gauge range matters:** the MT 090 terminals must accept 1.0 mm² on the lamp and pod
runs; the feed is 1.5 mm². Verify against the terminal datasheet before ordering, and crimp with the correct
die.

---

## 3. Corner identification — a safety-critical requirement

**The four modules' harness joints are electrically and mechanically identical, so they can be
mis-mated.** Swap front-left with front-right and **the indicators signal the wrong way**. The
firmware cannot detect this -- it has no way to know which physical corner a channel reaches. The
risk is also on the board now: J3 and J4/J5 carry both sides' wires, so a left and a right wire
swapped at the tail is the same fault.

Two mitigations, **both required**:

### 3a. Physical identification

| Corner | Colour band | Label |
|---|---|---|
| Front-left | **White** | `FL` |
| Front-right | **Yellow** | `FR` |
| Rear-left | **Green** | `RL` |
| Rear-right | **Blue** | `RR` |

Apply as coloured heatshrink bands on **both** ends of each module lead (board tail and module joint),
plus a printed or engraved label. If the connector series offers **mechanically keyed variants**,
use those instead — a key that physically refuses the wrong mate beats a colour a tired person
misreads in the dark. **[TO CONFIRM]** whether keyed variants exist in the chosen module-joint series.

### 3b. Installation self-test

Run the web app's installation self-test after any harness work. It lights **one corner at a time**
so the installer confirms each mapping against the physical bike. This falls out of the diagnostic
sweep at essentially no cost (spec §12) and is the only check that catches a mis-mate **before** it
matters on the road.

---

## 4. Power feed

**One** Experia aux circuit since 2026-12-11: **aux 3, a 15 A circuit, through a 10 A slow-blow
harness fuse.** Both figures are **confirmed by the owner (2026-12-11)**, not open. The owner's
reason for dropping the second feed: the bike keeps its own brake light (redesign spec §4.1.1).

| Feed | Carries | Worst case (10.5 V) | Harness fuse | Wire |
|---|---|---|---|---|
| **J1** | everything: both pods, logic, ten signal channels | **7.5 A** (pods 6.4 A + logic branch ≈ 1.2 A) | **10 A slow-blow** | 1.5 mm² **[TO CONFIRM]** |

**One fused run on aux 3.** The fuse sits above the worst case and below the circuit's rating, so it
can act before the bike's fuse does. It is **harness-side**, in the cable, not on the board. On the
board, paralleled P-FETs Q13/Q14 do reverse polarity, SMBJ18A D25 clamps surge, and **F1, a 3 A
slow-blow**, protects the logic branch (L2, the filter and VBAT) behind them; the pods run straight
from the protected feed to U14, which limits each channel. None of that protects the cable.
Reverse polarity is now one case: the harness reversed, which Q13/Q14 block (bring-up test).

Fuse position along the run is **[TO CONFIRM]**; nearest the supply end protects the most cable (§6).

The 2-feed arrangement (feed A on aux 1 or 2 behind ≈ 2 A, feed B on aux 3 behind 10 A, LTC4380
U10 on feed A, the NT1 star tie) is withdrawn; it is in git history and the spec's superseded boxes.

**[TO CONFIRM]** The Experia peripheral connector part number, for the mating half.

---

## 5. CAN tap

- **22 AWG twisted pair**, maintained as a twisted pair for the entire run. Untwisting near the
  connector degrades common-mode rejection on a bus that is already a long stub.
- **No terminator is populated on the board** (spec §7.2). The vehicle bus is already terminated and
  a third terminator would unbalance it. The footprint exists for standalone bench use only.
- Route **away from** the power feed and the pod run.
- **[TO CONFIRM]** Tap point on the vehicle; the owner is still looking (2026-12-29). Identify a location giving reliable access to the
  bus pair. Prefer an existing connector over cutting into the loom.
- The board is **physically incapable of transmitting**: the transceiver's TXD is held recessive
  by a pull-up with no MCU connection (the GPIO link was deleted in phase A). Nothing in the
  harness changes that, and it should not be defeated.

---

## 6. Loom, routing and strain relief

- Abrasion-resistant convoluted loom or braided sleeving over **every** run
- Anchor within ~100 mm of each connector so vibration loads the anchor, not the crimp
- Respect each connector's minimum bend radius at the cable exit
- Keep all runs clear of the steering head, suspension travel, hot components and any pinch point
- Route the power feed **away from the CAN pair**

### Accepted risk: the cable from the outlet to the fuse is unprotected

The harness fuse (10 A slow-blow) protects the cable downstream of itself. Anything between the
Experia outlet and the fuse is protected only by aux 3's own 15 A fuse (owner-confirmed
2026-12-11), so the pre-fuse run must be sized for 15 A, not 10 A. Mitigations, all of which the
harness build must honour:

- Fit the fuse **as close to the supply end as practical**, and keep the run short
- Abrasion-resistant loom over the **entire** length, with no unsleeved sections
- Route clear of every chafe point, with anchors close enough that the cable cannot migrate
- Booted ring terminals or sealed connections at the supply end
- Inspect the run at every service interval

---

## 7. Open items

| Item | Needed to close |
|---|---|
| Experia peripheral connector part number | Vehicle inspection or Energica documentation |
| Whether aux 3 is ignition-switched (its 15 A rating is owner-confirmed 2026-12-11) | Vehicle inspection (spec §9.3 item 4a) |
| Harness fuse part, position and holder | Must open within 10 minutes at 13.5 A (§2, pod cable protection); catalogue lookup, trial fit |
| Gland sizes | Five glands since 2026-12-28. Lamp trunks 8.3 mm (M16 or M20 covering 8.3 mm), pod trunk 6.3 mm. Feed and CAN cable ODs still to measure. Gland spacing against the enclosure wall (tail positions in §2) |
| Trailer and drop cable core ODs and colours | Measure and record (§2): MT 090 seal size and the short relief loop's bend radius |
| MT 090 trunk-side housing, terminal, wire-seal and cavity-plug part numbers, and the cavity position of each wire | Copy from the owner's parts (bought 2026-12-25) and the lamps' and pods' fitted halves; the terminal must cover 1.0 mm² and the seal the core OD |
| Whether keyed module-joint variants exist | Catalogue lookup -- would supersede colour coding |
| CAN tap point and CAN wire colours | The owner is still looking (2026-12-29); vehicle inspection (§5) |
| 4-core leg cable OD and temperature data | Cable listing or measurement (§2): MT 090 seal size |
| Lamp build: legs or the no-leg alternate | Owner's choice per trunk, after the trial fit shows the split-to-lamp distance (§2) |
| Final run lengths | Trial fit once the enclosure is mounted |
