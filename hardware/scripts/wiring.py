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

Colours: owner-confirmed 2026-12-28 for the three trunks.  The feed (J1) and CAN (J8) colours are
not known yet: colour None prints the function only (no guessed colours on the board).
"""

COLOURS = [("BLK", "black"), ("BLU", "blue"), ("BRN", "brown"), ("GRN", "green"),
           ("RED", "red"), ("WHT", "white"), ("YEL", "yellow")]

CABLE_7CORE = ("7-core trailer cable: 6 x 1.0 mm2 (16.5 A per core) + 1 x 2.0 mm2 WHITE (21 A), "
               "8.3 mm OD. Cores: red, black, green, yellow, brown, white (2.0 mm2), blue.")

# Each row: (ref, pin, colour or None, silk text, purpose, net, far end).
# Silk text is printed after the colour code ("YEL L IND"); keep colour + text <= 10 characters.
CABLES = [
    {
        "key": "front", "silk": "FRONT LAMPS", "title": "Front lamps -- front trunk (J12 + J3)",
        "cable": CABLE_7CORE,
        "rows": [
            ("J3", "1", "BLK", "L DRL", "Front-left running light", "FL_DRL",
             "Front-left EL359 red (running, assumed **[TO CONFIRM]**), FL MT 090 plug"),
            ("J3", "2", "YEL", "L IND", "Front-left indicator", "FL_IND",
             "Front-left EL359 yellow (indicator, assumed **[TO CONFIRM]**), FL MT 090 plug"),
            ("J3", "3", "BRN", "R DRL", "Front-right running light", "FR_DRL",
             "Front-right EL359 red (running, assumed **[TO CONFIRM]**), FR MT 090 plug"),
            ("J3", "4", "GRN", "R IND", "Front-right indicator", "FR_IND",
             "Front-right EL359 yellow (indicator, assumed **[TO CONFIRM]**), FR MT 090 plug"),
            ("J12", "1", "WHT", "GND", "Shared return, both front lamps (2.0 mm2)", "GND",
             "Both EL359 BLACK wires, spliced to the trunk WHITE at the breakout"),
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
             "Both EL360 BLACK wires, spliced to the trunk WHITE at the breakout"),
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
                  "it, J11 east, so the cores fan round the feed cable inside the box."),
        "rows": [
            ("J10", "1", "RED", "L +12V", "Left pod +12 V (3.2 A)", "POD_L_P",
             "Left pod RED and YELLOW, joined at the left pod's MT 090 plug"),
            ("J10", "2", "WHT", "GND", "Shared return, both pods (6.4 A)", "GND_IN",
             "Both pods' BLACK wires, spliced to the trunk WHITE at the breakout"),
            ("J10", "3", "GRN", "L PWM", "Left pod PWM", "POD_L_PWM",
             "Left pod BLUE (its PWM input)"),
            ("J11", "1", "YEL", "R +12V", "Right pod +12 V (3.2 A)", "POD_R_P",
             "Right pod RED and YELLOW, joined at the right pod's MT 090 plug"),
            ("J11", "2", "BRN", "R PWM", "Right pod PWM", "POD_R_PWM",
             "Right pod BLUE (its PWM input)"),
        ],
        "spares": "None: all five cores are used.",
        "warnings": [("RED", "L POD YELLOW -> TRUNK RED. The left pod's yellow is a second +12 V "
                             "input: it joins its red on the trunk's RED, never a PWM core."),
                     ("YEL", "R POD RED -> TRUNK YELLOW. The right pod's red and yellow both join "
                             "the trunk's YELLOW."),
                     ("WHT", "One broken WHITE return loses both pods: inspect its breakout "
                             "splice at every service.")],
    },
    {
        "key": "feed", "silk": "FEED", "title": "Feed (J1)",
        "cable": ("2-core 1.5 mm2 **[TO CONFIRM]**, from the bike's aux 3 (15 A) through a 10 A "
                  "slow-blow harness fuse at the supply end. Wire colours **[TO CONFIRM]**."),
        "rows": [
            ("J1", "1", None, "+12V", "Supply +12 V (7.5 A worst case)", "FEED_P",
             "Aux 3 positive, through the 10 A slow-blow fuse"),
            ("J1", "2", None, "GND", "Supply return", "GND_IN",
             "Aux 3's own negative (-) pin at the same Experia aux outlet as the +12 V; "
             "the pin is **[TO CONFIRM]** with the connector (harness.md section 7)"),
        ],
        "spares": "None.",
        "warnings": [],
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
