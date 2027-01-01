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

Wire colours confirmed by the owner: the three trunks 2026-12-28, the feed (J1) 2026-12-29.
The lamps' wire functions are the owner's: EL360 2026-11-07, EL359 2027-01-01.
The CAN (J8) wire colours are **[TO CONFIRM]**, so the board prints their function only.

## Before you start

- Thread each wire through its **relief hole first**, then solder it in its plated hole.
  Form the loop gently and do not kink it (`harness.md` section 2).
- Seal every cut sheath end (adhesive-lined heatshrink or a boot), at the box and at the far end.
- Splices at the split (the breakout) are sealed crimp splices under adhesive-lined heatshrink. No tap connectors.
- The lamps and pods come with their half of each MT 090 joint already fitted: do not re-crimp it.
  Make up only the trunk-side half, and match it to the lamp's or pod's half **by cavity position**.

## Front lamps -- front trunk (J12 + J3)

Board label: **FRONT LAMPS**.

**Cable:** 7-core trailer cable: 6 x 1.0 mm2 (16.5 A per core) + 1 x 2.0 mm2 WHITE (21 A), 8.3 mm OD. Cores: red, black, green, yellow, brown, white (2.0 mm2), blue.

| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |
|---|---|---|---|---|---|
| J3 | 1 | **BLK** (black) | Front-left running light | `FL_DRL` | Front-left EL359 red (running), FL MT 090 plug |
| J3 | 2 | **YEL** (yellow) | Front-left indicator | `FL_IND` | Front-left EL359 yellow (indicator), FL MT 090 plug |
| J3 | 3 | **BRN** (brown) | Front-right running light | `FR_DRL` | Front-right EL359 red (running), FR MT 090 plug |
| J3 | 4 | **GRN** (green) | Front-right indicator | `FR_IND` | Front-right EL359 yellow (indicator), FR MT 090 plug |
| J12 | 1 | **WHT** (white) ⚠ | Shared return, both front lamps (2.0 mm2) | `GND` | Both EL359 BLACK wires, through the legs or tails spliced to the trunk WHITE at the split |

- ⚠ **WHT:** LAMP BLACK -> TRUNK WHITE. Each lamp's own black is its return and joins the trunk's WHITE, not the trunk's black (black is the left running light).

**Legs, split to plug (one per side). Colours confirmed by the owner 2026-12-29:** 3-core, 3 x 1.0 mm2 (32/0.20), 5.6 mm maximum OD, 105 C cores, -15 to +70 C working. Cores: black, red, green.

The MT 090 plug is at the lamp or pod end of each leg (coordinator's choice, shown to the
owner 2027-01-01). Sealed splices at the split: **5**, one per trunk core used; the trunk
WHITE splice takes both legs' BLACK.

| Leg colour | Purpose | Spliced at the split to | Joins at the plug (lamp or pod end) |
|---|---|---|---|
| **RED** (red) | Running light (+12 V, switched) | Trunk BLACK (left) or BROWN (right) | EL359 red |
| **BLK** (black) ⚠ | Return | Trunk WHITE | EL359 black |
| **GRN** (green) | Indicator (+12 V, switched) | Trunk YELLOW (left) or GREEN (right) | EL359 yellow |

- ⚠ **BLK:** LEG BLACK -> TRUNK WHITE at every breakout. Never join a leg's black to the lamp trunk's black, which is a switched +12 V running-light wire.

### Alternate build: no legs, split white (front lamps)

- For **short runs only, about 0.5 m or less from split to lamp**. Use this build or the legs above for a trunk, never a mix of both. The front and rear trunks may use different builds.
- End the trunk's sheath at the split and seal its cut end. The trunk cores run **unbroken** to the two MT 090 plugs. Put each side's cores in sleeving for the whole run and support them so that no pull reaches the plug or the split.
- The only joint is the **split white**: trunk WHITE (2.0 mm2) to two 1.0 mm2 tails, one per lamp, in a sealed crimp splice under adhesive-lined heatshrink.

| Plug | Trunk core | Lamp wire |
|---|---|---|
| Front left | **BLK** (black) ⚠ | EL359 red (running light) |
| Front left | **YEL** (yellow) | EL359 yellow (indicator) |
| Front left | **WHT** (white) ⚠ (1.0 mm2 tail from the split) | EL359 black (return) |
| Front right | **BRN** (brown) | EL359 red (running light) |
| Front right | **GRN** (green) | EL359 yellow (indicator) |
| Front right | **WHT** (white) ⚠ (1.0 mm2 tail from the split) | EL359 black (return) |

- ⚠ **WHT:** Both return tails are WHITE: use the white core of 4-core offcuts. At the plug the white tail meets the lamp's BLACK. (Tail colour: coordinator's choice, shown to the owner 2027-01-01.)
- ⚠ **BLK:** Trunk BLACK is the left running light (switched +12 V). It must never meet a lamp's BLACK at the plug.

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
| J13 | 1 | **WHT** (white) ⚠ | Shared return, both rear lamps (2.0 mm2) | `GND` | Both EL360 BLACK wires, through the legs or tails spliced to the trunk WHITE at the split |

- ⚠ **WHT:** LAMP BLACK -> TRUNK WHITE. Each lamp's own black is its return and joins the trunk's WHITE, not the trunk's black (black is the left running light).

**Legs, split to plug (one per side). Colours confirmed by the owner 2027-01-01:** 4-core, 4 x 1.0 mm2. Cores: green, red, white, black. OD and temperature data **[TO CONFIRM]**.

The MT 090 plug is at the lamp or pod end of each leg (coordinator's choice, shown to the
owner 2027-01-01). Sealed splices at the split: **7**, one per trunk core used; the trunk
WHITE splice takes both legs' BLACK.

| Leg colour | Purpose | Spliced at the split to | Joins at the plug (lamp or pod end) |
|---|---|---|---|
| **RED** (red) | Brake (+12 V, switched) | Trunk RED (left) or BLUE (right) | EL360 red |
| **GRN** (green) | Indicator (+12 V, switched) | Trunk YELLOW (left) or GREEN (right) | EL360 yellow |
| **WHT** (white) ⚠ | Running light (+12 V, switched) | Trunk BLACK (left) or BROWN (right) | EL360 grey |
| **BLK** (black) ⚠ | Return | Trunk WHITE (both sides) | EL360 black |

- ⚠ **BLK / WHT:** BLACK AND WHITE SWAP AT THE SPLIT. Leg BLACK (return) joins trunk WHITE; leg WHITE (running light) joins trunk BLACK (left) or BROWN (right). Never join white to white: that shorts the running-light output to ground. Never join black to black: that puts the running light's +12 V on the lamp's return. Label every core and check it with a meter before sealing.

### Alternate build: no legs, split white (rear lamps)

- For **short runs only, about 0.5 m or less from split to lamp**. Use this build or the legs above for a trunk, never a mix of both. The front and rear trunks may use different builds.
- End the trunk's sheath at the split and seal its cut end. The trunk cores run **unbroken** to the two MT 090 plugs. Put each side's cores in sleeving for the whole run and support them so that no pull reaches the plug or the split.
- The only joint is the **split white**: trunk WHITE (2.0 mm2) to two 1.0 mm2 tails, one per lamp, in a sealed crimp splice under adhesive-lined heatshrink.

| Plug | Trunk core | Lamp wire |
|---|---|---|
| Rear left | **BLK** (black) ⚠ | EL360 grey (running light) |
| Rear left | **YEL** (yellow) | EL360 yellow (indicator) |
| Rear left | **RED** (red) | EL360 red (brake) |
| Rear left | **WHT** (white) ⚠ (1.0 mm2 tail from the split) | EL360 black (return) |
| Rear right | **BRN** (brown) | EL360 grey (running light) |
| Rear right | **GRN** (green) | EL360 yellow (indicator) |
| Rear right | **BLU** (blue) | EL360 red (brake) |
| Rear right | **WHT** (white) ⚠ (1.0 mm2 tail from the split) | EL360 black (return) |

- ⚠ **WHT:** Both return tails are WHITE: use the white core of 4-core offcuts. At the plug the white tail meets the lamp's BLACK. (Tail colour: coordinator's choice, shown to the owner 2027-01-01.)
- ⚠ **BLK:** Trunk BLACK is the left running light (switched +12 V). It must never meet a lamp's BLACK at the plug.

**Spare cores:** None: all seven cores are used.

## Aux pods -- pod trunk (J10 + J11)

Board label: **PODS**.

**Cable:** 5-core cable: 5 x 1.0 mm2 (16.5 A per core), 6.3 mm OD. Cores: red, yellow, white, green, brown. The tails sit either side of the feed (J1): J10 west of it, J11 east, so the cores fan round the feed cable inside the box. The cable is rated -15 to +70 C working: keep the run in air below 60 C, strip the sheath just inside the gland (the cores are 105 C) and keep it off hot parts (harness.md section 2).

| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |
|---|---|---|---|---|---|
| J10 | 1 | **RED** (red) ⚠ | Left pod +12 V (3.2 A) | `POD_L_P` | Left pod RED and YELLOW, through the left leg's split RED (two cavities) |
| J10 | 2 | **WHT** (white) ⚠ | Shared return, both pods (6.4 A) | `GND_IN` | Both pods' BLACK wires, through the legs spliced to the trunk WHITE at the split |
| J10 | 3 | **GRN** (green) | Left pod PWM | `POD_L_PWM` | Left pod BLUE (its PWM input) |
| J11 | 1 | **YEL** (yellow) ⚠ | Right pod +12 V (3.2 A) | `POD_R_P` | Right pod RED and YELLOW, through the right leg's split RED (two cavities) |
| J11 | 2 | **BRN** (brown) | Right pod PWM | `POD_R_PWM` | Right pod BLUE (its PWM input) |

- ⚠ **RED:** L POD YELLOW -> TRUNK RED. The left pod's yellow is a second +12 V input, fed from the trunk's RED through the leg's split red, never a PWM core.
- ⚠ **YEL:** R POD RED -> TRUNK YELLOW. The right pod's red and yellow are both fed from the trunk's YELLOW, through the leg's split red.
- ⚠ **WHT:** One broken WHITE return loses both pods: inspect its breakout splice at every service.

**Legs, split to plug (one per side). Colours confirmed by the owner 2026-12-29:** 3-core, 3 x 1.0 mm2 (32/0.20), 5.6 mm maximum OD, 105 C cores, -15 to +70 C working. Cores: black, red, green.

The MT 090 plug is at the lamp or pod end of each leg (coordinator's choice, shown to the
owner 2027-01-01). Sealed splices at the split: **5**, one per trunk core used; the trunk
WHITE splice takes both legs' BLACK.

| Leg colour | Purpose | Spliced at the split to | Joins at the plug (lamp or pod end) |
|---|---|---|---|
| **RED** (red) ⚠ | +12 V (3.2 A) | Trunk RED (left) or YELLOW (right) | Split into two wires: one to pod RED, one to pod YELLOW |
| **BLK** (black) ⚠ | Return (3.2 A) | Trunk WHITE | Pod black |
| **GRN** (green) | PWM | Trunk GREEN (left) or BROWN (right) | Pod blue |

- ⚠ **RED:** Just before the plug, split the leg's RED into two 1.0 mm2 wires with one sealed crimp splice. Each wire gets its own terminal, seal and cavity: never two wires through one seal. (Coordinator's proposal, shown to the owner 2027-01-01.)
- ⚠ **BLK:** LEG BLACK -> TRUNK WHITE at every breakout. Never join a leg's black to the lamp trunk's black, which is a switched +12 V running-light wire.

Pod plug: **4-way, pod red and yellow in separate cavities** (owner, 2027-01-01). Leave the pod's own plug as supplied. Cavity numbers **[TO CONFIRM]** from the housing.

| Pod wire facing the cavity | Our side |
|---|---|
| Pod RED | Leg RED, first wire of the split |
| Pod YELLOW (second +12 V) | Leg RED, second wire of the split |
| Pod BLACK | Leg BLACK |
| Pod BLUE (PWM input) | Leg GREEN |

Splices for the two pods: 5 at the split + 1 per leg at the plug = **7**. All four cavities are used. Never put pod yellow on a PWM core: it is a +12 V input.

**Spare cores:** None: all five cores are used.

## Feed (J1)

Board label: **FEED**.

**Cable:** 2-core 1.5 mm2 **[TO CONFIRM]**, from the bike's aux 3 (15 A) through a 10 A slow-blow harness fuse at the supply end. Cores: red, black.

| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |
|---|---|---|---|---|---|
| J1 | 1 | **RED** (red) | Supply +12 V (7.5 A worst case) | `FEED_P` | Aux 3 positive, through the 10 A slow-blow fuse |
| J1 | 2 | **BLK** (black) ⚠ | Supply return | `GND_IN` | Aux 3's own negative (-) pin at the same Experia aux outlet as the +12 V; the pin is **[TO CONFIRM]** with the connector (harness.md section 7) |

- ⚠ **BLK:** FEED BLACK IS GROUND. On the lamp trunks black is a switched +12 V lamp wire (left running light) and WHITE is the return: do not join feed black to a trunk black.

**Spare cores:** None.

## CAN bus (J8)

Board label: **CAN**.

**Cable:** 22 AWG twisted pair, twisted for the whole run (harness.md section 5). Wire colours **[TO CONFIRM]**.

| J ref | Pin | Wire colour | Purpose | Net | Joins at the far end |
|---|---|---|---|---|---|
| J8 | 1 | **[TO CONFIRM]** | CAN high | `CANH` | Bike CAN high at the tap point |
| J8 | 2 | **[TO CONFIRM]** | CAN low | `CANL` | Bike CAN low at the tap point |

**Spare cores:** None.
