# Harness Specification

**Authority:** `../../docs/superpowers/specs/2026-09-11-esp32-mccan-pcb-hardware-design.md` §2.2, §4.1, §4.4, §5.3, §7.2, §9.1, §9.2
(Revised 2026-10-18 for the phase-A board: spec `../../docs/superpowers/specs/2026-10-17-emarked-module-redesign-design.md` §3.1, §4.1.1 supersedes the figures below. Revised 2026-11-14 for the aux stage and the plan4 layout: `../../docs/superpowers/specs/2026-11-13-aux-stage-design.md`, `../../docs/superpowers/specs/2026-11-13-board-layout-phase-b-design.md`. Revised 2026-12-11 for the **single feed**: redesign spec §4.1.1.)

**Status:** wire gauges and pinouts are derived and final. Items marked **[TO CONFIRM]** need a
catalogue lookup or a measurement on the vehicle; no part numbers have been invented.

---

## 1. Wire gauge per circuit

> **REVISED 2026-10-18 (phase-A board schematic).** The RGB strings, the Denali pair and the
> ignition wire are gone with the plan3 board. The currents below are spec §3.1 and §4.1.1. Since
> 2026-12-26 the lamp runs are 7-core trailer cable trunks and the pods 1.0 mm² multi-core (§2);
> the 22 AWG figure is left only on CAN, where it is set by terminal range, not by current.

Loose single wires (the feed, any splice tails) are **automotive-grade TXL or GXL** (thin-wall,
cross-linked, 125 deg C) -- not hookup wire. The sheathed cables are as bought (§2).

| Circuit | Current | Gauge | Notes |
|---|---|---|---|
| **Feed**, + and return (J1) | **7.5 A** worst case (both pods 6.4 A + logic and signals ≈ 1.2 A) | **1.5 mm² (≈ 16 AWG)**, the J1 pad size **[TO CONFIRM]** against the fuse | The only feed since 2026-12-11. To the bike's **15 A aux 3** through a **10 A slow-blow** harness fuse (both owner-confirmed 2026-12-11) |
| Front trunk return (J12) | **333 mA** worst case (EL359 at 2 W each, spec §3.1) | **2.0 mm²**, the trunk's big core | Two modules. Lamp trunks since 2026-12-26 (§2) |
| Rear trunk return (J13) | **333 mA** worst case (EL360, spec §2.1) | **2.0 mm²**, the trunk's big core | Two modules. One return for the whole rear trunk |
| Signal wires, 4 front + 6 rear | 0.167 A per EL360 channel | **1.0 mm²** trunk cores | One per function. Sized by the trailer cable, not by current |
| Pod runs, J10 (L) and J11 (R) | **3.2 A** per pod (measured 2026-11-12) | **1.0 mm² 4-core** (the J10/J11 pad size) | Pad 1 `POD_x_P`: pod **red and yellow spliced at the plug** (1.0 mm², crimp or solder + heatshrink, no tap connectors: yellow likely carries the main-beam current). Pad 2 `GND_IN`: black. Pad 3 `POD_x_PWM`: **blue**, the PWM input. Pad 4: not connected (measured 2026-12-02). Pod returns do **not** share with signal returns |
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
| Pod L | **J10** | 4 | 4-core 1.0 mm² | 1 `POD_L_P` (red + yellow spliced), 2 `GND_IN` (black), 3 `POD_L_PWM` (blue), 4 not connected |
| Pod R | **J11** | 4 | 4-core 1.0 mm² | 1 `POD_R_P` (red + yellow spliced), 2 `GND_IN` (black), 3 `POD_R_PWM` (blue), 4 not connected |

### Pad row and glands (plan4 board, 140 × 100 mm)

Every tail is on the **bottom edge**, in one row, pin 1 on the left, strain-relief holes toward
the edge (`scripts/layout_pcb.py` `CABLE_ROW`):

```
 J12 | J3 front  | J13 | J4 rear 1 | J5 rear 2 | J8 CAN | J10 pod L | J1 feed | J11 pod R
 2.0 | 1.0 mm²   | 2.0 | 1.0 mm²   | 1.0 mm²   | 0.5    | 1.0 mm²   | 1.5     | 1.0 mm²
 '--- front trunk --' '--------- rear trunk ---------'
```

Tail positions for the enclosure (board coordinates; the board's left edge is x = 20, so subtract
20 for the distance from it). Relief holes, where each wire leaves the board, are on y = 117,
3 mm in from the cable edge.

| Cable | Tails | Courtyard x | Centre x | From board left edge |
|---|---|---|---|---|
| Front trunk | J12 + J3 | 28.70 – 54.80 | 41.75 | 21.75 mm |
| Rear trunk | J13 + J4 + J5 | 55.10 – 91.10 | 73.10 | 53.10 mm |
| CAN | J8 | 91.60 – 99.80 | 95.70 | 75.70 mm |
| Pod L | J10 | 99.90 – 120.30 | 110.10 | 90.10 mm |
| Feed | J1 | 120.40 – 130.90 | 125.65 | 105.65 mm |
| Pod R | J11 | 131.00 – 151.40 | 141.20 | 121.20 mm |

Centre-to-centre: 31.4, 22.6, 14.4, 15.6, 15.6 mm. Only the two trunks moved (2026-12-26); the
right-hand four are as before.

**Six glands on that wall** (seven until the single feed, 2026-12-11), one per cable: front
trunk, rear trunk (each one 7-core cable whose tails sit together, so it splits only on the
board), CAN, pod L, feed, pod R. The feed (J1, in feed B's old place) sits between the pods to keep both 3.2 A paths
short. No two runs can share a gland, because each is its
own sheathed cable and a gland seals one jacket (below). The tails span about 123 mm of the
140 mm edge. The **trunks' 8.3 mm sheath needs an M16 gland** (or M20) whose clamp range covers
8.3 mm. The right-hand four tails are about 15 mm apart, closer than an M16 body, so the glands
need not line up with the tails: the cables can fan out inside the box to glands spaced about
20 mm apart. **[TO CONFIRM]** with the glands bought and the enclosure wall.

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
2026-12-25). The function of each is not stated. By analogy with the EL360 it is taken as:

| EL359 wire | Function (assumed) | Board pin |
|---|---|---|
| Black | Negative | the front trunk's 2.0 mm² return (J12), spliced at the breakout |
| Red | Running light | `FL_DRL` / `FR_DRL` |
| Yellow | Indicator | `FL_IND` / `FR_IND` |

**[TO CONFIRM] on the bench** before the harness is crimped: put 12 V from a current-limited supply
(about 0.3 A limit) on red, then on yellow, with black to the supply's negative. Note which wire
gives the steady running light and which the amber indicator.

The EL360 budget is 0.167 A per channel and 333 mA on the rear return (spec §2.1). The trunk
cores carry that with a great deal of margin.

**Gland sizes are [TO CONFIRM]** against the cables bought: the trunks are 8.3 mm (M16 or M20);
the pod, feed and CAN cable ODs are still to be measured. Order for each run: **one cable gland** of the right clamp range, **sheathed
multi-core cable**, both mating housings, terminals in the correct wire-gauge range, wire seals,
and **cavity plugs for any unused cavity** -- an unplugged cavity is an IP67 leak.

### Lamp and pod connectors: Sumitomo MT 090 sealed, 1.0 mm² cable (owner, 2026-12-25)

The owner has bought the parts for the lamp and pod joints. Their words: "1mm2 is the wire, MT090
Sumitomo Sealed motorcycle connector."

- **Connector system: Sumitomo MT 090 sealed** (0.90 mm tab, single-wire seals). It replaces the
  TE Superseal named in the correction above as the wire-to-wire joint at each lamp and pod.
- **Cable:** the owner's 1.0 mm² sheathed 3-core and 4-core for the lamp drops and the pods, and
  (2026-12-26) **7-core trailer cable** for the two lamp trunks: 6 × 1.0 mm² + 1 × 2.0 mm²,
  8.3 mm sheath.
- **Housing, terminal, wire-seal and cavity-plug part numbers: TBD**, to be copied from the parts
  the owner holds. None are invented here.

**Which cable goes where (from the pinouts, not assumed):**

| Load | Conductors used | Cable | Notes |
|---|---|---|---|
| Aux pod L / R (J10, J11) | 3: pad 1 red + yellow spliced, pad 2 black, pad 3 blue (PWM) | **3-core**, board to pod | Pad 4 is not connected (2026-12-02), so a 4-core would leave a spare core. If 4-core is used, leave the spare core cut back and sealed, and blank its cavity with a plug |
| Rear EL360 L / R | 4: black (negative), grey (running), red (brake), yellow (indicator) | **Rear trunk**, then a **4-core** drop per lamp | Trunk and drops meet at the rear breakout (below) |
| Front EL359 L / R | 3: black (negative), red (running, assumed), yellow (indicator, assumed) | **Front trunk**, then a **3-core** drop per lamp | Colours confirmed by the owner 2026-12-25; the function mapping is **[TO CONFIRM]** on the bench (§2) |

**Lamp trunks, breakouts and MT 090 joints (2026-12-26).** Each trunk runs from its gland to a
breakout near its pair of lamps. There it ends in two MT 090 plugs, one per lamp, and each lamp's
own 1.0 mm² drop (3-core front, 4-core rear) carries the mating half. The trunk's 2.0 mm² return
is spliced to two 1.0 mm² tails at the breakout (crimp splice, adhesive-lined heatshrink), so
**every MT 090 terminal is the 1.0 mm² size**.

| Trunk core | Board tail | Breakout | MT 090 plug | Lamp drop core |
|---|---|---|---|---|
| **Front trunk** | | | | |
| 1.0 mm² | J3.1 `FL_DRL` | — | FL | red (running, assumed) |
| 1.0 mm² | J3.2 `FL_IND` | — | FL | yellow (indicator, assumed) |
| 1.0 mm² | J3.3 `FR_DRL` | — | FR | red |
| 1.0 mm² | J3.4 `FR_IND` | — | FR | yellow |
| 2.0 mm² | J12.1 `GND` | spliced to 2 × 1.0 mm² | FL and FR | black |
| 2 × 1.0 mm² | none (spare) | folded back, sealed | — | — |
| **Rear trunk** | | | | |
| 1.0 mm² | J4.1 `RL_DRL` | — | RL | grey (running) |
| 1.0 mm² | J4.2 `RL_IND` | — | RL | yellow (indicator) |
| 1.0 mm² | J4.3 `RL_BRK` | — | RL | red (brake) |
| 1.0 mm² | J5.1 `RR_DRL` | — | RR | grey |
| 1.0 mm² | J5.2 `RR_IND` | — | RR | yellow |
| 1.0 mm² | J5.3 `RR_BRK` | — | RR | red |
| 2.0 mm² | J13.1 `GND` | spliced to 2 × 1.0 mm² | RL and RR | black |

Note the trailer cable's own core colours against the board tails when the trunk is cut, and
record them here; trailer cable colours follow no automotive lamp convention.

**MT 090 pin table per pod** (housing cavity numbers TBD, from the housing's own marking):

| Board pad | Net | Pod wire(s) | Cable core |
|---|---|---|---|
| 1 | `POD_x_P` | red + yellow, spliced at the plug | core 1 |
| 2 | `GND_IN` | black | core 2 |
| 3 | `POD_x_PWM` | blue (PWM input, 2.4 kΩ to black inside the pod) | core 3 |
| 4 | not connected | — | none; plug the cavity if the housing has four |

**EL360 runs** (per rear lamp): black → the rear trunk's 2.0 mm² return (J13, via the breakout
splice), grey → `RL_DRL`/`RR_DRL`, red → `RL_BRK`/`RR_BRK`, yellow → `RL_IND`/`RR_IND`.

**Feed:** unchanged. There is one fused run on aux 3 (a 15 A circuit) through a 10 A slow-blow
harness fuse (§4), on 1.5 mm² **[TO CONFIRM]**. The MT 090 parts are for the lamp and pod joints,
not the feed.

**Is 1.0 mm² right for each run?**

The figures below take 1.0 mm² copper as about 18.1 mΩ/m at 20 °C and about 22.5 mΩ/m at 80 °C,
and count the conductor out and back. Terminal and crimp resistance are not included.

| Run | Current | Drop over 1.5 m (3 m loop) | Drop over 2.0 m (4 m loop) | Verdict |
|---|---|---|---|---|
| Pod feed + return | 3.2 A | 0.17 V at 20 °C, 0.22 V at 80 °C | 0.23 V at 20 °C, 0.29 V at 80 °C | **OK.** About 1.3–2 % of 13.5 V, and well inside 1.0 mm²'s ampacity |
| EL360 channel (indicator, running or brake) | 0.167 A (spec §2.1) | 0.01 V | 0.01 V | **OK, and oversized.** 1.0 mm² is chosen for robustness and the terminal range, not for current |
| Rear trunk return (2.0 mm², about 9.1 mΩ/m) | 0.333 A | under 0.01 V | under 0.01 V | **OK** |

- **Protection of the pod cable.** U14's channel current limit is not a cable fuse. Whatever it
  lets through, the cable has to survive up to the 10 A harness fuse. Check that the bought
  1.0 mm² multi-core is rated for 10 A continuous at the temperature it runs at **[TO CONFIRM]**
  against the cable's datasheet.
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
- **Terminal:** one size, the MT 090 sealed terminal whose crimp range covers **1.0 mm²** (the
  trunks' 2.0 mm² returns are spliced to 1.0 mm² before the plug). The part numbers are TBD.
  Crimp with the matching die.
- **Wire seal:** chosen by the **insulation OD of a single core**, not the cable jacket. The MT 090
  seals each wire in its cavity. Measure the core OD of both cables, the trailer trunk's and the
  lamp drops' (thin-wall 1.0 mm² is about 1.9–2.0 mm, standard-wall about 2.4–2.7 mm); if they
  differ, each side of the joint takes its own seal. Seal part numbers are TBD.
- **The cable jacket is not sealed by the connector.** Where the jacket is stripped back to the MT
  090, seal its cut end with adhesive-lined heatshrink or a boot (see "The cable must be sheathed"
  below), or water wicks between the cores.
- **Current rating** of the MT 090 terminal: confirm from Sumitomo's catalogue that it is at least
  3.2 A continuous **[TO CONFIRM]**.

### The cable must be sheathed, and this is not a detail

**A gland seals on a single round jacket.** Loose wires pushed through one gland do not seal --
the gland closes on the bundle's outline and leaves gaps between the conductors. Every run above
is therefore a **sheathed multi-core cable**. Automotive-grade sheathed cable is stiffer than
loose TXL, so allow bend radius at the gland.

Seal the **cut ends** of multi-core cable too (heatshrink or a sealing boot): a sheath will wick
water along the space between cores if both ends are left open.

### Board side: soldered tails with strain relief

J1, J3, J4, J5, J8, J10, J11, J12 and J13 are **not connectors**. They are `Connector_Wire:SolderWire` *_Relief*
footprints: each conductor gets a plated hole plus a second, unplated hole to thread the wire
back through. **That second hole is the strain relief and it is not optional** -- nothing else
mechanically restrains these wires, and without it a pull on the cable lifts a pad off the board.

Hole sizes follow the conductor: J1 uses the 1.5 mm2 footprint (2.15 mm plated holes), J3-J5
and J10/J11 the 1.0 mm2 size (1.75 mm), J12/J13 the 2 mm2 size (2.5 mm) for the trunks' return
cores, and J8 the 0.5 mm2 footprint (1.15 mm) for 22 AWG. The strain-relief holes beside them are
3.5, 3.2, 4.4 and 2.6 mm. J3-J5, J12 and J13 are the short-relief project footprints above.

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
- **[TO CONFIRM]** Tap point on the vehicle — identify a location giving reliable access to the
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
| Harness fuse position and holder | Catalogue lookup, trial fit |
| Gland sizes | Trunks 8.3 mm: an M16 (or M20) covering 8.3 mm. Pod, feed and CAN cable ODs still to measure. Gland spacing against the enclosure wall (tail positions in §2) |
| Trailer and drop cable core ODs and colours | Measure and record (§2): MT 090 seal size and the short relief loop's bend radius |
| MT 090 housing, terminal, wire-seal and cavity-plug part numbers | Copy from the owner's parts (bought 2026-12-25); the terminal must cover 1.0 mm² and the seal the core OD |
| EL359 wire functions (colours known: black, red, yellow) | Bench test: 12 V current-limited on each wire (§2) |
| Whether keyed module-joint variants exist | Catalogue lookup -- would supersede colour coding |
| CAN tap point | Vehicle inspection |
| Final run lengths | Trial fit once the enclosure is mounted |
