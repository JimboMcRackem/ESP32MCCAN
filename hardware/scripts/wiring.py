"""The harness wiring table: ONE source for the board's tail labels and the wiring guide.

Every soldered wire tail's pins, the wire colour that lands on each, its purpose and what it joins
at the far end.  Three things read this file, so they cannot disagree:

  gen_pcb.py            prints each pin's colour + short function on the top silkscreen, between
                        its solder pad and its strain-relief hole, and each cable's name beside
                        its tails (wiring_silk()).
  gen_wiring_guide.py   writes hardware/docs/wiring-guide.md, the printable guide for whoever
                        makes up the harness.
  check_wiring.py       checks every row against the exported netlist (ref, pin, net), that every
                        tail pin has a row, that the board carries the printed labels, and that
                        the guide is up to date.

Colours: owner-confirmed 2026-12-28 for the three trunks and 2026-12-29 for the feed (J1).  The
CAN (J8) colours are not known yet: colour None prints the function only (no guessed colours).
"""

COLOURS = [("BLK", "black"), ("BLU", "blue"), ("BRN", "brown"), ("GRN", "green"),
           ("RED", "red"), ("WHT", "white"), ("YEL", "yellow")]

CABLE_7CORE = ("7-core trailer cable: 6 x 1.0 mm2 (16.5 A per core) + 1 x 2.0 mm2 WHITE (21 A), "
               "8.3 mm OD. Cores: red, black, green, yellow, brown, white (2.0 mm2), blue.")

# The 3-core used for each pod's and each front lamp's own leg, breakout to plug (owner's cable
# data 2026-12-29, part TW03/01.30).  LEG colours confirmed by the owner 2026-12-29.  Legs are not
# printed on the board: they appear in the guide only.
CABLE_3CORE = ("3-core, 3 x 1.0 mm2 (32/0.20), 5.6 mm maximum OD, 105 C cores, -15 to +70 C working. "
               "Cores: black, red, green.")
# The rear lamps' 4-core: colours and leg mapping confirmed by the owner 2027-01-01.
CABLE_4CORE = ("4-core, 4 x 1.0 mm2. Cores: green, red, white, black. OD and temperature data "
               "**[TO CONFIRM]**.")
LEG_SWAP = ("BLACK AND WHITE SWAP AT THE SPLIT. Leg BLACK (return) joins trunk WHITE; leg WHITE (running "
            "light) joins trunk BLACK (left) or BROWN (right). Never join white to white: that shorts "
            "the running-light output to ground. Never join black to black: that puts the running "
            "light's +12 V on the lamp's return. Label every core and check it with a meter before sealing.")

# The alternate lamp build (owner, 2027-01-01): no leg cable; the trunk's own cores run to the plugs.
ALT_TEXT = [
    "For **short runs only, about 0.5 m or less from split to lamp**. Use this build or the legs above "
    "for a trunk, never a mix of both. The front and rear trunks may use different builds.",
    "End the trunk's sheath at the split and seal its cut end. The trunk cores run **unbroken** to the "
    "two MT 090 plugs. Put each side's cores in sleeving for the whole run and support them so that "
    "no pull reaches the plug or the split.",
    "The only joint is the **split white**: trunk WHITE (2.0 mm2) to two 1.0 mm2 tails, one per lamp, "
    "in a sealed crimp splice under adhesive-lined heatshrink.",
]
ALT_TAIL = ("Both return tails are WHITE: use the white core of 4-core offcuts. At the plug the white tail "
            "meets the lamp's BLACK. (Tail colour: coordinator's choice, shown to the owner 2027-01-01.)")
ALT_BLACK = ("Trunk BLACK is the left running light (switched +12 V). It must never meet a lamp's BLACK "
             "at the plug.")

# Pod plug (owner, 2027-01-01): 4-way, pod red and yellow in separate cavities.  The split-red
# method is the coordinator's proposal, shown to the owner.
POD_SPLIT = ("Just before the plug, split the leg's RED into two 1.0 mm2 wires with one sealed crimp "
             "splice. Each wire gets its own terminal, seal and cavity: never two wires through one seal. "
             "(Coordinator's proposal, shown to the owner 2027-01-01.)")
POD_PLUG = ("Pod plug: **4-way, pod red and yellow in separate cavities** (owner, 2027-01-01). Leave the pod's "
            "own plug as supplied. Cavity numbers **[TO CONFIRM]** from the housing.",
            [("Pod RED", "Leg RED, first wire of the split"), ("Pod YELLOW (second +12 V)", "Leg RED, second wire of the split"),
             ("Pod BLACK", "Leg BLACK"), ("Pod BLUE (PWM input)", "Leg GREEN")],
            "Splices for the two pods: 5 at the split + 1 per leg at the plug = **7**. All four cavities are "
            "used. Never put pod yellow on a PWM core: it is a +12 V input.")

LEG_BLACK = ("LEG BLACK -> TRUNK WHITE at every breakout. Never join a leg's black to the lamp trunk's "
             "black, which is a switched +12 V running-light wire.")

# Each row: (ref, pin, colour or None, silk text, purpose, net, far end).
# Silk text is printed after the colour code ("YEL L IND"); keep colour + text <= 10 characters.
CABLES = [
    {
        "key": "front", "silk": "FRONT LAMPS", "title": "Front lamps -- front trunk (J12 + J3)",
        "cable": CABLE_7CORE,
        "rows": [
            ("J3", "1", "BLK", "L DRL", "Front-left running light", "FL_DRL",
             "Front-left EL359 red (running), FL MT 090 plug"),
            ("J3", "2", "YEL", "L IND", "Front-left indicator", "FL_IND",
             "Front-left EL359 yellow (indicator), FL MT 090 plug"),
            ("J3", "3", "BRN", "R DRL", "Front-right running light", "FR_DRL",
             "Front-right EL359 red (running), FR MT 090 plug"),
            ("J3", "4", "GRN", "R IND", "Front-right indicator", "FR_IND",
             "Front-right EL359 yellow (indicator), FR MT 090 plug"),
            ("J12", "1", "WHT", "GND", "Shared return, both front lamps (2.0 mm2)", "GND",
             "Both EL359 BLACK wires, through the legs or tails spliced to the trunk WHITE at the split"),
        ],
        "legs": (CABLE_3CORE, [
            ("RED", "Running light (+12 V, switched)", "Trunk BLACK (left) or BROWN (right)",
             "EL359 red"),
            ("BLK", "Return", "Trunk WHITE", "EL359 black"),
            ("GRN", "Indicator (+12 V, switched)", "Trunk YELLOW (left) or GREEN (right)",
             "EL359 yellow"),
        ], [("BLK", LEG_BLACK)], "2026-12-29"),
        "alt": [
            ("Front left", "BLK", "EL359 red (running light)"),
            ("Front left", "YEL", "EL359 yellow (indicator)"),
            ("Front left", "WHT", "EL359 black (return)"),
            ("Front right", "BRN", "EL359 red (running light)"),
            ("Front right", "GRN", "EL359 yellow (indicator)"),
            ("Front right", "WHT", "EL359 black (return)"),
        ],
        "spares": "RED and BLUE are spare: cut back flush with the sheath in the box and fold "
                  "back under the breakout's adhesive heatshrink at the far end. No pads.",
        "warnings": [("WHT", "LAMP BLACK -> TRUNK WHITE. Each lamp's own black is its return and "
                             "joins the trunk's WHITE, not the trunk's black (black is the left "
                             "running light).")],
    },
    {
        "key": "rear", "silk": "REAR LAMPS", "title": "Rear lamps -- rear trunk (J13 + J4 + J5)",
        "cable": CABLE_7CORE,
        "rows": [
            ("J4", "1", "BLK", "L DRL", "Rear-left running light", "RL_DRL",
             "Rear-left EL360 grey (running), RL MT 090 plug"),
            ("J4", "2", "YEL", "L IND", "Rear-left indicator", "RL_IND",
             "Rear-left EL360 yellow (indicator), RL MT 090 plug"),
            ("J4", "3", "RED", "L BRK", "Rear-left brake", "RL_BRK",
             "Rear-left EL360 red (brake), RL MT 090 plug"),
            ("J5", "1", "BRN", "R DRL", "Rear-right running light", "RR_DRL",
             "Rear-right EL360 grey (running), RR MT 090 plug"),
            ("J5", "2", "GRN", "R IND", "Rear-right indicator", "RR_IND",
             "Rear-right EL360 yellow (indicator), RR MT 090 plug"),
            ("J5", "3", "BLU", "R BRK", "Rear-right brake", "RR_BRK",
             "Rear-right EL360 red (brake), RR MT 090 plug"),
            ("J13", "1", "WHT", "GND", "Shared return, both rear lamps (2.0 mm2)", "GND",
             "Both EL360 BLACK wires, through the legs or tails spliced to the trunk WHITE at the split"),
        ],
        "legs": (CABLE_4CORE, [
            ("RED", "Brake (+12 V, switched)", "Trunk RED (left) or BLUE (right)", "EL360 red"),
            ("GRN", "Indicator (+12 V, switched)", "Trunk YELLOW (left) or GREEN (right)",
             "EL360 yellow"),
            ("WHT", "Running light (+12 V, switched)", "Trunk BLACK (left) or BROWN (right)",
             "EL360 grey"),
            ("BLK", "Return", "Trunk WHITE (both sides)", "EL360 black"),
        ], [("BLK / WHT", LEG_SWAP)], "2027-01-01"),
        "alt": [
            ("Rear left", "BLK", "EL360 grey (running light)"),
            ("Rear left", "YEL", "EL360 yellow (indicator)"),
            ("Rear left", "RED", "EL360 red (brake)"),
            ("Rear left", "WHT", "EL360 black (return)"),
            ("Rear right", "BRN", "EL360 grey (running light)"),
            ("Rear right", "GRN", "EL360 yellow (indicator)"),
            ("Rear right", "BLU", "EL360 red (brake)"),
            ("Rear right", "WHT", "EL360 black (return)"),
        ],
        "spares": "None: all seven cores are used.",
        "warnings": [("WHT", "LAMP BLACK -> TRUNK WHITE. Each lamp's own black is its return and "
                             "joins the trunk's WHITE, not the trunk's black (black is the left "
                             "running light).")],
    },
    {
        "key": "pods", "silk": "PODS", "title": "Aux pods -- pod trunk (J10 + J11)",
        "cable": ("5-core cable: 5 x 1.0 mm2 (16.5 A per core), 6.3 mm OD. Cores: red, yellow, "
                  "white, green, brown. The tails sit either side of the feed (J1): J10 west of "
                  "it, J11 east, so the cores fan round the feed cable inside the box. The cable is "
                  "rated -15 to +70 C working: keep the run in air below 60 C, strip the sheath just inside the gland (the cores are "
                  "105 C) and keep it off hot parts (harness.md section 2)."),
        "rows": [
            ("J10", "1", "RED", "L +12V", "Left pod +12 V (3.2 A)", "POD_L_P",
             "Left pod RED and YELLOW, through the left leg's split RED (two cavities)"),
            ("J10", "2", "WHT", "GND", "Shared return, both pods (6.4 A)", "GND_IN",
             "Both pods' BLACK wires, through the legs spliced to the trunk WHITE at the split"),
            ("J10", "3", "GRN", "L PWM", "Left pod PWM", "POD_L_PWM",
             "Left pod BLUE (its PWM input)"),
            ("J11", "1", "YEL", "R +12V", "Right pod +12 V (3.2 A)", "POD_R_P",
             "Right pod RED and YELLOW, through the right leg's split RED (two cavities)"),
            ("J11", "2", "BRN", "R PWM", "Right pod PWM", "POD_R_PWM",
             "Right pod BLUE (its PWM input)"),
        ],
        "legs": (CABLE_3CORE, [
            ("RED", "+12 V (3.2 A)", "Trunk RED (left) or YELLOW (right)",
             "Split into two wires: one to pod RED, one to pod YELLOW"),
            ("BLK", "Return (3.2 A)", "Trunk WHITE", "Pod black"),
            ("GRN", "PWM", "Trunk GREEN (left) or BROWN (right)", "Pod blue"),
        ], [("RED", POD_SPLIT), ("BLK", LEG_BLACK)], "2026-12-29"),
        "plug": POD_PLUG,
        "spares": "None: all five cores are used.",
        "warnings": [("RED", "L POD YELLOW -> TRUNK RED. The left pod's yellow is a second +12 V "
                             "input, fed from the trunk's RED through the leg's split red, never a "
                             "PWM core."),
                     ("YEL", "R POD RED -> TRUNK YELLOW. The right pod's red and yellow are both fed "
                             "from the trunk's YELLOW, through the leg's split red."),
                     ("WHT", "One broken WHITE return loses both pods: inspect its breakout "
                             "splice at every service.")],
    },
    {
        "key": "feed", "silk": "FEED", "title": "Feed (J1)",
        "cable": ("2-core 1.5 mm2 **[TO CONFIRM]**, from the bike's aux 3 (15 A) through a 10 A "
                  "slow-blow harness fuse at the supply end. Cores: red, black."),
        "rows": [
            ("J1", "1", "RED", "+12V", "Supply +12 V (7.5 A worst case)", "FEED_P",
             "Aux 3 positive, through the 10 A slow-blow fuse"),
            ("J1", "2", "BLK", "GND", "Supply return", "GND_IN",
             "Aux 3's own negative (-) pin at the same Experia aux outlet as the +12 V; "
             "the pin is **[TO CONFIRM]** with the connector (harness.md section 7)"),
        ],
        "spares": "None.",
        "warnings": [("BLK", "FEED BLACK IS GROUND. On the lamp trunks black is a switched +12 V "
                             "lamp wire (left running light) and WHITE is the return: do not "
                             "join feed black to a trunk black.")],
    },
    {
        "key": "can", "silk": "CAN", "title": "CAN bus (J8)",
        "cable": ("22 AWG twisted pair, twisted for the whole run (harness.md section 5). Wire "
                  "colours **[TO CONFIRM]**."),
        "rows": [
            ("J8", "1", None, "CANH", "CAN high", "CANH", "Bike CAN high at the tap point"),
            ("J8", "2", None, "CANL", "CAN low", "CANL", "Bike CAN low at the tap point"),
        ],
        "spares": "None.",
        "warnings": [],
    },
]

TAILS = sorted({r[0] for c in CABLES for r in c["rows"]}, key=lambda r: int(r[1:]))


def silk_text(row):
    """The label printed at a pin: 'YEL L IND', or the function alone when the colour is unknown."""
    return ("%s %s" % (row[2], row[3])) if row[2] else row[3]
