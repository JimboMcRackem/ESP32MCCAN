# MCCAN harness wiring guide

> **GENERATED** by `hardware/scripts/gen_wiring_guide.py` from `scripts/wiring.py`. Do not edit
> by hand: change `wiring.py` and regenerate. The board's tail labels are printed from the same
> table, and `check_wiring.py` checks both against the netlist.

For whoever makes up the harness. One section per cable. The background (wire sizes, glands,
MT 090 joints, sealing, protection) is in [`harness.md`](harness.md).

Every tail on the board is labelled on the top silkscreen, between the wire's solder pad and its
strain-relief hole, with the same colour code and function as the tables below.

## Colour codes

| Code | Colour |
|---|---|
| BLK | black |
| BLU | blue |
| BRN | brown |
| GRN | green |
| RED | red |
| WHT | white |
| YEL | yellow |

Wire colours confirmed by the owner 2026-12-28 for the three trunks. The feed (J1) and CAN
(J8) wire colours are **[TO CONFIRM]**, so the board prints their function only.

## Before you start

- Thread each wire through its **relief hole first**, then solder it in its plated hole.
  Form the loop gently and do not kink it (`harness.md` section 2).
- Seal every cut sheath end (adhesive-lined heatshrink or a boot), at the box and at the far end.
- Breakout splices are sealed crimp splices under adhesive-lined heatshrink. No tap connectors.

## Front lamps -- front trunk (J12 + J3)

Board label: **FRONT LAMPS**.

**Cable:** 7-core trailer cable: 6 x 1.0 mm2 (16.5 A per core) + 1 x 2.0 mm2 WHITE (21 A), 8.3 mm OD. Cores: red, black, green, yellow, brown, white (2.0 mm2), blue.

| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |
|---|---|---|---|---|---|
| J3 | 1 | **BLK** (black) | Front-left running light | `FL_DRL` | Front-left EL359 red (running, assumed **[TO CONFIRM]**), FL MT 090 plug |
| J3 | 2 | **YEL** (yellow) | Front-left indicator | `FL_IND` | Front-left EL359 yellow (indicator, assumed **[TO CONFIRM]**), FL MT 090 plug |
| J3 | 3 | **BRN** (brown) | Front-right running light | `FR_DRL` | Front-right EL359 red (running, assumed **[TO CONFIRM]**), FR MT 090 plug |
| J3 | 4 | **GRN** (green) | Front-right indicator | `FR_IND` | Front-right EL359 yellow (indicator, assumed **[TO CONFIRM]**), FR MT 090 plug |
| J12 | 1 | **WHT** (white) ⚠ | Shared return, both front lamps (2.0 mm2) | `GND` | Both EL359 BLACK wires, spliced to the trunk WHITE at the breakout |

- ⚠ **WHT:** LAMP BLACK -> TRUNK WHITE. Each lamp's own black is its return and joins the trunk's WHITE, not the trunk's black (black is the left running light).

**Spare cores:** RED and BLUE are spare: cut back flush with the sheath in the box and fold back under the breakout's adhesive heatshrink at the far end. No pads.

## Rear lamps -- rear trunk (J13 + J4 + J5)

Board label: **REAR LAMPS**.

**Cable:** 7-core trailer cable: 6 x 1.0 mm2 (16.5 A per core) + 1 x 2.0 mm2 WHITE (21 A), 8.3 mm OD. Cores: red, black, green, yellow, brown, white (2.0 mm2), blue.

| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |
|---|---|---|---|---|---|
| J4 | 1 | **BLK** (black) | Rear-left running light | `RL_DRL` | Rear-left EL360 grey (running), RL MT 090 plug |
| J4 | 2 | **YEL** (yellow) | Rear-left indicator | `RL_IND` | Rear-left EL360 yellow (indicator), RL MT 090 plug |
| J4 | 3 | **RED** (red) | Rear-left brake | `RL_BRK` | Rear-left EL360 red (brake), RL MT 090 plug |
| J5 | 1 | **BRN** (brown) | Rear-right running light | `RR_DRL` | Rear-right EL360 grey (running), RR MT 090 plug |
| J5 | 2 | **GRN** (green) | Rear-right indicator | `RR_IND` | Rear-right EL360 yellow (indicator), RR MT 090 plug |
| J5 | 3 | **BLU** (blue) | Rear-right brake | `RR_BRK` | Rear-right EL360 red (brake), RR MT 090 plug |
| J13 | 1 | **WHT** (white) ⚠ | Shared return, both rear lamps (2.0 mm2) | `GND` | Both EL360 BLACK wires, spliced to the trunk WHITE at the breakout |

- ⚠ **WHT:** LAMP BLACK -> TRUNK WHITE. Each lamp's own black is its return and joins the trunk's WHITE, not the trunk's black (black is the left running light).

**Spare cores:** None: all seven cores are used.

## Aux pods -- pod trunk (J10 + J11)

Board label: **PODS**.

**Cable:** 5-core cable: 5 x 1.0 mm2 (16.5 A per core), 6.3 mm OD. Cores: red, yellow, white, green, brown. The tails sit either side of the feed (J1): J10 west of it, J11 east, so the cores fan round the feed cable inside the box.

| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |
|---|---|---|---|---|---|
| J10 | 1 | **RED** (red) ⚠ | Left pod +12 V (3.2 A) | `POD_L_P` | Left pod RED and YELLOW, joined at the left pod's MT 090 plug |
| J10 | 2 | **WHT** (white) ⚠ | Shared return, both pods (6.4 A) | `GND_IN` | Both pods' BLACK wires, spliced to the trunk WHITE at the breakout |
| J10 | 3 | **GRN** (green) | Left pod PWM | `POD_L_PWM` | Left pod BLUE (its PWM input) |
| J11 | 1 | **YEL** (yellow) ⚠ | Right pod +12 V (3.2 A) | `POD_R_P` | Right pod RED and YELLOW, joined at the right pod's MT 090 plug |
| J11 | 2 | **BRN** (brown) | Right pod PWM | `POD_R_PWM` | Right pod BLUE (its PWM input) |

- ⚠ **RED:** L POD YELLOW -> TRUNK RED. The left pod's yellow is a second +12 V input: it joins its red on the trunk's RED, never a PWM core.
- ⚠ **YEL:** R POD RED -> TRUNK YELLOW. The right pod's red and yellow both join the trunk's YELLOW.
- ⚠ **WHT:** One broken WHITE return loses both pods: inspect its breakout splice at every service.

**Spare cores:** None: all five cores are used.

## Feed (J1)

Board label: **FEED**.

**Cable:** 2-core 1.5 mm2 **[TO CONFIRM]**, from the bike's aux 3 (15 A) through a 10 A slow-blow harness fuse at the supply end. Wire colours **[TO CONFIRM]**.

| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |
|---|---|---|---|---|---|
| J1 | 1 | **[TO CONFIRM]** | Supply +12 V (7.5 A worst case) | `FEED_P` | Aux 3 positive, through the 10 A slow-blow fuse |
| J1 | 2 | **[TO CONFIRM]** | Supply return | `GND_IN` | Aux 3's own negative (-) pin at the same Experia aux outlet as the +12 V; the pin is **[TO CONFIRM]** with the connector (harness.md section 7) |

**Spare cores:** None.

## CAN bus (J8)

Board label: **CAN**.

**Cable:** 22 AWG twisted pair, twisted for the whole run (harness.md section 5). Wire colours **[TO CONFIRM]**.

| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |
|---|---|---|---|---|---|
| J8 | 1 | **[TO CONFIRM]** | CAN high | `CANH` | Bike CAN high at the tap point |
| J8 | 2 | **[TO CONFIRM]** | CAN low | `CANL` | Bike CAN low at the tap point |

**Spare cores:** None.
