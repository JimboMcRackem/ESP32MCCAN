# Part Selection Verification Record

Every criterion below comes from the spec. A part may be chosen ONLY if every
row for it reads PASS. Candidate families are suggestions, not decisions.

> **2026-12-11: single feed.** The LTC4380 eFuse (U10), its FETs Q10/Q11, R100, the SMBJ24A (D2),
> J9 and NT1 are gone, and F1 is back as a slow-blow fuse on the logic branch (4 A, then 3 A from 2026-12-25). The sections on them
> below are history. The current front end is the last section, "Single feed, 2026-12-11".

## 1. RGB output stage (REVISED 2026-09-11) — discrete MOSFET + sense chain
Replaces the octal smart low-side switches, whose row 1.1 failed category-wide
(the full superseded verification record is preserved in the Appendix at the end
of this file — it is the evidence for why the design changed). Three part classes
are verified here: the FET, the sense resistor, the analog mux. 1 ohm x 0.14 A =
140 mV at full channel current, read at 0 dB ADC attenuation (0-1.1 V range).
Classification is open (~0 mV) / working (~140 mV) / shorted (saturated) — this is
**not** precision current metering.

### 1a. Logic-level N-MOSFET (12 required) — REVISED 2026-09-12 against Ruling 15 (fix round 1)

**Candidate reverted to Nexperia PMV60ENEA** (40 V N-channel TrenchMOS,
SOT23/TO-236AB), per Ruling 15: the `Vgs(th) max <= 2.0 V` gate used in the
previous pass was itself withdrawn as an arbitrary proxy that wrongly
rejected this SOT-23 part (Vgs(th) max 2.5 V, which at 3.3 V drive still
leaves 0.8 V of overdrive — plainly sufficient at 0.14 A) in favour of an
IRLZ44N TO-220 power brick that cannot fit 12-up on a small sealed-enclosure
board. Verified against the same **Nexperia PMV60ENEA Product data sheet,
9 May 2019** already fetched in the prior pass, re-read for the new
criteria (1a.2 revised, 1a.7 and 1a.8 added). Its sibling **PMV30ENEA**
(Product data sheet, 14 Aug 2026) was also re-checked in full and passes
identically — see the screening table below; PMV60ENEA is named as the
primary pick only because it is the smaller/lower-current part closer to
this 0.14 A load, not because PMV30ENEA fails anything.

| # | Required | Actual | Verdict |
|---|---|---|---|
| 1a.1 | Vds >= 40 V (24 V rail plus transients) | Datasheet Section 4 "Quick reference data" Table 1 / Section 8 "Limiting values" Table 5: "VDS drain-source voltage — 40 V" (Tj = 25 degC). | **PASS** — meets the 40 V threshold exactly. Zero margin beyond the 40 V figure itself; the TVS clamp voltage (row 6.2) must settle below 40 V for this to hold in practice — noted, not a defect of this row. |
| 1a.2 | **REVISED (Ruling 15)**: the datasheet establishes conduction of Id >= 0.5 A at Vgs <= 3.3 V, via an Rds(on) spec at that gate voltage or a transfer/output curve. No Vgs(th) threshold imposed. | Section 10 "Characteristics" Table 7 gives no RDS(on) row at <=3.3 V directly, so this is read from **Fig. 6 "Output characteristics"** (drain current vs VDS, TJ = 25 degC), which plots curves for VGS = 2.4, 3.0, 3.5, 4.5, and 10 V. The page was rendered to a high-resolution image (PyMuPDF) and inspected visually rather than pixel-measured, per the coordinator's guidance that a rendered graph does not support false precision. Both the VGS = 3.0 V and VGS = 3.5 V curves are **clearly and comfortably above 0.5 A across essentially the entire plotted VDS range** — they rise steeply from the origin and are already well past 1 A by VDS ~= 0.4-0.5 V, continuing up to several amps by VDS = 4 V. Even the lowest plotted curve, VGS = 2.4 V (below our 3.3 V target), clears 0.5 A by roughly VDS ~= 0.3-0.4 V. Since 3.3 V sits between the plotted 3.0 V and 3.5 V curves, conduction at 3.3 V is bracketed by two curves that both clear the 0.5 A bar with room to spare. | **PASS** — qualitative read of Fig. 6: the datasheet's own curve shows Id well above 0.5 A at Vgs <= 3.3 V, at any VDS the design would plausibly operate at. No precise figure is claimed beyond "well above the floor," which is all the criterion asks for and all a rendered curve can honestly support. |
| 1a.3 | Id >= 1 A continuous | Table 1 / Table 5: "ID drain current VGS = 10 V; Tamb = 25 degC — 3 A"; "VGS = 10 V; Tamb = 100 degC — 2.1 A". | **PASS** — 3 A at 25 degC ambient, 2.1 A at 100 degC ambient, vs 1 A required (>=2x margin even hot). |
| 1a.4 | Total series resistance (FET + the 1 ohm shunt) keeps per-channel loss <= 50 mW at 0.14 A | Available FET-resistance budget after the fixed 1 Ohm shunt: 50 mW / 0.14 A^2 = 2.551 Ohm total, so up to 1.551 Ohm is available for the FET before the ceiling is hit. Fig. 6 (see row 1a.2) shows the curves for VGS = 3.0-3.5 V rising steeply from the origin — near the origin, before their respective knees, they track close to the same slope as the 4.5 V and 10 V curves, whose worst-case RDS(on) is documented in Table 7 at 75-99 mOhm (VGS = 4.5 V, ID = 2.6 A). Reading the graph only qualitatively (not pixel-measuring it), the effective resistance implied for the 3.0-3.5 V curves in the low-current region the 0.14 A load actually operates in looks to be the same order of magnitude — at most a few hundred mOhm, nowhere near the 1.551 Ohm available. | **PASS** — even a pessimistically-read few-hundred-mOhm FET resistance leaves total series R well under the 2.551 Ohm ceiling (e.g. 1 Ohm + 0.3 Ohm = 1.3 Ohm, giving P = 0.14^2 x 1.3 = 25.5 mW, still under 50 mW with margin). Not pixel-precise, but the margin is wide enough that it doesn't need to be. |
| 1a.5 | Gate charge low enough to switch cleanly at 400 Hz from a PCA9685 output (25 mA sink / 10 mA source) | Table 7 "Dynamic characteristics": "QG(tot) total gate charge — VGS = 10 V; VDS = 20 V; ID = 3 A; Tj = 25 degC — 3.6 / 5 nC" (typ/max). Charging to only 3.3 V requires less charge than this 10 V-referenced figure, so 5 nC max is a conservative upper bound. At the PCA9685's 10 mA source current: charge time = 5 nC / 10 mA = 0.5 microseconds. | **PASS** — 0.5 us vs a 2.5 ms period at 400 Hz is 0.02% of the period; trivial margin. |
| 1a.6 | In stock, multi-source | **RE-CHECKED 2026-09-12 (live Digi-Key fetch this pass):** Digi-Key PMV60ENEAR: **0 in stock, "3,000 expected in stock on 18-Jan-2027," manufacturer standard lead time 30 weeks.** Pricing $0.54 (qty 1) down to $0.102 (qty 9,000, tape & reel). TTI (distributor search result, not independently opened): ~9,000 units, $0.074-$0.094, ~10-week lead time — a viable near-term channel if it holds up under a direct check. **Second-source part number established this pass (PMV30ENEA, see the screening-table entry below): also out of stock** — Digi-Key PMV30ENEAR shows a 30-week backorder (per the existing screening-table finding), and Mouser's PMV30ENEAR listing offers only "notify me when in stock" (WebSearch, 2026-09-12), i.e. no current stock there either. Both Nexperia part numbers are backordered at both major US distributors checked — this looks like a shared wafer/fab constraint across the sibling parts, not a PMV60ENEA-specific problem. No true second-manufacturer equivalent (a different vendor's part) was searched for or found; "multi-source" here means two Nexperia part numbers, not two vendors. | **UNVERIFIED, sourcing position clarified but not resolved.** PMV60ENEA itself will not restock at Digi-Key until 18-Jan-2027 at the earliest. The electrically-qualified second source (PMV30ENEA) does not relieve this — it is backordered too, everywhere checked this pass. The only concrete near-term lead is the TTI ~9,000-unit figure for PMV60ENEA, which is distributor-search-sourced and has never been independently opened. **A human must, in this order:** (1) directly check TTI's own site/quote desk for PMV60ENEA to confirm or refute the ~9,000-unit figure firsthand; (2) check LCSC and Arrow for both PMV60ENEA and PMV30ENEA, since neither was searched this pass; (3) if no distributor stock materializes, plan the build around the 30-week Nexperia lead time (order now against the Jan-2027 date) rather than assuming a workaround exists. |
| 1a.7 | **NEW (Ruling 15) — small SMD only**: SOT-23/SOT-323/SOT-523 class, footprint <= ~8 mm^2. TO-220/DPAK/D2PAK and other power packages excluded. | Section 12 "Package outline" Fig. 18: "SOT23 (TO-236AB)" — body dimensions D = 2.8-3.0 mm, E = 1.2-1.4 mm (Table under Fig. 18). Footprint area ~= 2.9 mm x 1.3 mm ~= **3.8 mm^2** body (occupied land-pattern area including leads is larger but still well inside the ~8 mm^2 ceiling, per Fig. 19's reflow footprint drawing: overall occupied area 3.3 mm x 3.0 mm ~= 9.9 mm^2 pad footprint minus lead spread — the body itself is the relevant "device size" figure here). | **PASS** — a standard SOT-23, exactly the package class named as acceptable, an order of magnitude below the TO-220 that triggered this criterion's creation. |
| 1a.8 | **NEW (Ruling 15) — off-state leakage Idss <= 2 uA per device at 24 V, 25 degC.** | Table 7 "Characteristics": "IDSS drain leakage current — VDS = 40 V; VGS = 0 V; Tj = 25 degC — Max 1 uA." No 24 V-specific row exists, but this figure is measured at a **higher** reverse bias (40 V) than our 24 V operating point; MOSFET off-state (reverse-biased junction) leakage increases monotonically with VDS, so the true leakage at 24 V is bounded above by this 40 V figure — i.e. actual leakage at 24 V is <= 1 uA, not merely "close to" 1 uA. | **PASS** — 1 uA max (a valid upper bound for the lower 24 V operating point) is half the 2 uA ceiling. This is a physically-justified bound from the same datasheet's own higher-voltage figure, not an estimate from a different part. |

### Candidate screening for 1a

| Candidate | Outcome | Evidence |
|---|---|---|
| **Nexperia PMV60ENEA** | **Selected — passes every ELECTRICAL row; row 1a.6 (stock) is UNVERIFIED** | Full datasheet verified (Product data sheet, 9 May 2019) — see table above. SOT23, 40 V, small SMD, low leakage; the only real open item is 1a.6 stock (Digi-Key backorder). |
| **Nexperia PMV30ENEA** | Passes the electrical rows; **does NOT relieve row 1a.6 — also backordered** — **formally re-verified as a second source 2026-09-12, see criteria table below** | Product data sheet, 14 Aug 2026, verified in full (already fetched in the prior pass). VGS(th) max is also 2.5 V (no longer disqualifying, per Ruling 15). Same SOT23 package (1a.7 PASS). Table 7 IDSS: "VDS = 40 V; VGS = 0 V; Tj = 25 degC — Max 1 uA" — identical to PMV60ENEA, same 1a.8 PASS reasoning. Higher current rating (4.8 A vs 3 A) than PMV60ENEA, which is irrelevant headroom at 0.14 A. Digi-Key stock re-checked 2026-09-12: also 0 units, 30-week backorder — the same 1a.6 concern applies, if anything slightly worse lead time than PMV60ENEA. |
| **Infineon IRLZ44NPbF (rejected this round)** | **FAILS 1a.7** | The candidate selected in the previous pass under the withdrawn Vgs(th)-max criterion. TO-220AB through-hole, ~90 mm^2+ body footprint — an order of magnitude over the 8 mm^2 SMD ceiling and explicitly the package class Ruling 15 excludes by name. Electrically it still passes every other row (1a.1-1a.6, 1a.8 would need its own 24 V-vs-55V leakage bound reworked), but 1a.7 alone disqualifies it now that the package constraint is explicit. |
| **Vishay SQS400EN** | Not re-checked | Previously found to share the same "no RDSon below 4.5 V" gap under an earlier, now-withdrawn criterion; not re-evaluated against the current 1a.2 wording since PMV60ENEA/PMV30ENEA already pass cleanly. |
| **ROHM RSF015N06FRA** | Not re-checked | Screened out previously (RDSon ~3x higher than the Nexperia parts); not re-evaluated once PMV60ENEA passed cleanly. |

#### Second-source qualification: PMV30ENEA against Item-3's own criteria (2026-09-12)

This pass was asked to establish PMV30ENEA as a formally verified second source
against a specific criteria list (Vds >= 40 V, Id >= 1 A, Id >= 0.5 A at Vgs
<= 3.3 V read from the curve, Idss <= 2 uA at 24 V, SOT-23-class package). The
one criterion this pass could **independently, freshly verify from a file on
disk** is the curve; the other four are carried over from the prior pass's
"Product data sheet, 14 Aug 2026" full-datasheet read (that PDF is not present
in this repo's `hardware/datasheets/` folder, only the Fig. 6 curve image is —
two attempts this pass to re-fetch the same Mouser-hosted copy of that datasheet,
`mouser.com/datasheet/2/916/PMV30ENEA-1588523.pdf`, both failed with a
connection reset, so they are reported as carried-over, not re-confirmed).

| # | Required | Actual | Verdict |
|---|---|---|---|
| Vds | >= 40 V | Carried over from the prior pass's datasheet read: VDS = 40 V (matches the PMV60ENEA sibling's rating in the same family). Not re-opened this pass. | **PASS (carried over, not independently re-verified this pass)** |
| Id | >= 1 A continuous | Carried over: ID = 4.8 A (VGS = 10 V), higher than PMV60ENEA's 3 A. Not re-opened this pass. | **PASS (carried over, not independently re-verified this pass)** |
| Id @ Vgs <= 3.3 V | >= 0.5 A | **Independently re-verified this pass** by viewing `hardware/datasheets/PMV30ENEA_fig6_output_characteristics.png` directly (image, not text-extracted). The plot shows ID vs VDS (0-5 V) at Tj = 25 degC for VGS = 2.4, 2.6, 2.8, 3.0, 4.5, and 10 V. The VGS = 3.0 V curve rises steeply and is already several amps by VDS ~= 1 V, comfortably clearing 0.5 A almost immediately. The VGS = 2.4 V curve (the weakest plotted curve below the 3.3 V target, and the more conservative bound) rises in a gentle, nearly-linear arc reaching roughly 1.5-2 A by VDS = 5 V — reading it qualitatively (no pixel measurement), it crosses the 0.5 A line at a modest VDS, well inside the plotted range, not near the axis limit. Since 3.3 V sits between the plotted 3.0 V and next-lower 2.8 V curves (both stronger than the 2.4 V curve just described), conduction at 3.3 V is bracketed on both sides by curves that clear 0.5 A with room to spare. | **PASS** — qualitative read of the actual on-disk curve, consistent with (and now independently confirming) the same conclusion the prior pass reported. |
| Idss | <= 2 uA at 24 V | Carried over: Table 7, "IDSS — VDS = 40 V; VGS = 0 V; Tj = 25 degC — Max 1 uA," identical wording to PMV60ENEA's own table, bounding the lower 24 V case the same way (leakage rises monotonically with VDS, so 1 uA at 40 V bounds the 24 V case above). Not re-opened this pass. | **PASS (carried over, not independently re-verified this pass)** |
| Package | SOT-23-class, <= ~8 mm^2 | Carried over: same SOT23 (TO-236AB) package as PMV60ENEA, confirmed via product description and part-number family (both "PMV_ENEA" Nexperia small-signal SOT23 parts). Not re-opened this pass. | **PASS (carried over, not independently re-verified this pass)** |

**Net: PMV30ENEA qualifies as a second source.** The one new criterion this task
added (the curve) is now independently confirmed from the actual file on disk,
not just repeated from an earlier claim. The other four criteria rest on the
prior pass's report of a full datasheet read that this pass could not
re-open (two fetch attempts both failed) — a human who wants all five criteria
independently re-verified in the same sitting should re-attempt
`mouser.com/datasheet/2/916/PMV30ENEA-1588523.pdf` (or Nexperia's own product
page) once more. **Second-sourcing does not currently solve the stock problem**
— see row 1a.6: PMV30ENEA is backordered at both Digi-Key and Mouser, same as
PMV60ENEA.

### 1b. Sense resistor (12 required)
Candidate: **Yageo RC2512FK-071RL** (2512 case, 1.0 ohm, F = 1% tolerance),
verified against Yageo "RC_L series" General Purpose Chip Resistors datasheet,
Product specification, 14-Nov-2025, V.14.

| # | Required | Actual | Verdict |
|---|---|---|---|
| 1b.1 | **10 ohm** (REVISED 2026-09-13 from 1 ohm), tolerance <= 1% — tolerance sets the channel-to-channel spread in readings | | |
| 1b.2 | Power rating >= 100 mW. **REVISED: the >= 1 W / 2512 requirement is WITHDRAWN.** At the real 26.7 mA the shunt dissipates 7 mW normally; even a shorted channel, limited by the boost to ~0.5 A, gives 2.5 W only until the PTC opens. An 0805 or 1206 at 1% suffices | | |
| 1b.3 | Temperature coefficient low enough that drift does not swamp open/working/short classification at the 133-267 mV signal level | | |

### 1c. 16-channel analog multiplexer (1 required) — REVISED again, fix round 1 Finding 5

**ADG706 restored as the primary recommendation.** The previous pass's "FAIL"
verdict for ADG706 is **withdrawn**: it rested on a radiolocman mirror of a
later "Rev. B" datasheet that appeared to show only a 5 V specifications
table. In this fix round, a **complete, genuine ADG706/ADG707 primary
datasheet (Rev. A, 2002, Analog Devices, fetched via a Farnell-hosted direct
PDF mirror, downloaded and parsed page-by-page with PyMuPDF — 12 real,
varied pages: features, functional diagram, three full specifications
tables, absolute maximum ratings, pinout, and both truth tables)** was
obtained, and it **does** carry a dedicated "SPECIFICATIONS (VDD = 3 V
+/-10%...)" table on page 3, with real RON/leakage/timing numbers at 3 V.
This directly satisfies Finding 5's instruction to prefer ADG706 (the right
shape — single 16:1, 4 address lines) over ADG726 (which turned out to be
sold as a confusing "dual 16:1"/48-pin part, the wrong shape, and whose exact
3 V numbers could never be pulled from any reachable source in the prior
round). **Open item for a human:** Rev. A (2002) is an older document; a
later revision may exist on analog.com (which blocked every direct fetch
attempt this session and every prior session) — a human should confirm the
currently-shipping datasheet revision still carries this 3 V table with the
same or better numbers before board order, though the electrical die itself
is unlikely to have changed between documentation revisions for a mature,
single-sourced 2002-era part.

**CD74HC4067 remains excluded** per the task's hard requirement (HC-family
on-resistance uncharacterised below 4.5 V) — retained below for the record.

| # | Required | Actual | Verdict |
|---|---|---|---|
| 1c.1 | 16 channels, single-ended, 4 binary select lines | ADG706/ADG707 datasheet (Rev. A, 2002), p.1 "General Description": "The ADG706 switches one of 16 inputs (S1-S16) to a common output, D, as determined by the 4-bit binary address lines A0, A1, A2, and A3." p.5 "PIN CONFIGURATIONS": 28-lead TSSOP, pins A0-A3, EN, S1-S16, D, VDD, VSS, GND (plus 4 NC). p.6 "Table I. ADG706 Truth Table": confirms all 16 switches individually addressed by A3:A0 with EN as master enable. | **PASS** — confirmed directly from the primary datasheet's own pin configuration diagram and truth table, not a distributor description. |
| 1c.2 | **Specified** (not merely tolerant) for 3.3 V operation, with on-resistance tabulated at 3.3 V | p.3, "ADG706/ADG707-SPECIFICATIONS (VDD = 3 V +/-10%, VSS = 0 V, GND = 0 V, unless otherwise noted.)": a **complete, dedicated 3 V table**, separate from the 5 V table on p.2 and the dual-supply table on p.4. "ON Resistance (RON) — 6 Ohm typ, 11/12 Ohm max (25 degC / -40 to +85 degC) — VS = 0 V to VDD, IDS = 10 mA." p.1 "Product Highlights": "The ADG706 and ADG707 are fully specified and guaranteed with 3 V and 5 V single-supply and +/-2.5 V dual-supply rails" — this claim, dismissed as an unverified search-summary paraphrase in the prior round, is now confirmed verbatim from the primary document itself. | **PASS** — genuinely specified and tabulated at 3 V +/-10% (2.7-3.3 V), which spans this design's 3.3 V rail, with a real RON figure (6 Ohm typ / 11-12 Ohm max), read directly from the primary datasheet. |
| 1c.3 | **On-resistance low enough not to corrupt a 133-267 mV reading** into the ESP32 ADC's input impedance | Same p.3 table: RON 6 Ohm typ / 11-12 Ohm max at VDD = 3 V. This is worse than the 5 V figure (2.5 Ohm typ) — CMOS RON rises as VDD falls, as expected — but still two orders of magnitude better than CD74HC4067's uncharacterised-but-likely-70-270-Ohm figure. Combined with the ~100 nF ADC-input buffer capacitor (Task 6, this file's header ruling), which supplies the SAR sample-and-hold charge locally, an 11-12 Ohm source resistance is not a meaningful error source. | **PASS** — real 3 V RON figure from the primary datasheet, comfortably addressed by the buffer-cap design fix. |
| 1c.4 | Off-channel leakage small enough not to shift a 140 mV reading measurably | p.3, "LEAKAGE CURRENTS VDD = 3.3 V": "Drain OFF Leakage ID(OFF) — ADG706: +/-0.4 nA typ / +/-1.5 nA max"; "Source OFF Leakage IS(OFF) — +/-0.01 nA typ / +/-0.3 nA max." Nanoamp-level, at 3.3 V specifically (the table's own leakage sub-heading states "VDD = 3.3 V"). | **PASS** — 15 deselected channels at up to 1.5 nA max each sum to ~22.5 nA worst case, utterly negligible against a 140 mV signal. Read directly at 3.3 V from the primary datasheet, not a same-family proxy. |
| 1c.5 | Channel-to-channel on-resistance match (mismatch appears as per-channel offset) | p.3: "ON Resistance Match Between Channels (delta-RON) — 0.4 Ohm typ / 1.2 Ohm max — VS = 0 V to VDD, IDS = 10 mA" at VDD = 3 V. | **PASS** — a 0.4-1.2 Ohm match is negligible against the 1 Ohm sense resistor's signal; read directly from the 3 V table. |
| 1c.6 | Settling time. **The binding constraint is the I15 10 kOhm series resistor with the 10 nF ADC buffer cap (tau = 100 us, >= 500 us per step), NOT the mux transition** | p.3: "tTRANSITION — 45 ns typ / 75 ns max — RL = 300 Ohm, CL = 35 pF" at VDD = 3 V. | **PASS** — sub-100 ns switching is negligible against a multi-millisecond, 12-channel sweep. |

**Orderable part/package:** p.5 "ORDERING GUIDE": **ADG706BRU**, -40 degC to
+85 degC, 28-lead Thin Shrink Small Outline Package (TSSOP), package option
RU-28. This is the exact, confirmed pinout/package — resolving the "unknown
pinout" concern the prior round's ADG726 recommendation carried.

**CD74HC4067 — excluded by the hard requirement, retained for the record**
(from the prior pass): its Electrical Characteristics table specifies RON
**only at VCC = 4.5 V and 6 V** (70 Ohm typ / 160-270 Ohm max at 4.5 V) and
OFF-leakage only at 6 V (8 uA max) — no 3.3 V row exists, which is precisely
the "uncharacterised at 3.3 V" gap this revision was written to close. Not
re-verified further in this pass since it is now explicitly out of scope.

**Design fix carried forward (Task 6):** a ~10 nF buffer capacitor at the
ESP32 ADC input, to supply the SAR sample-and-hold charge locally so mux
on-resistance (whatever it turns out to be) matters far less. Fallback if
140 mV proves noisy at bring-up: a 2.2 Ohm shunt (308 mV) or an op-amp gain
stage (both already noted in the ruling at the top of this section).

## 2. Dual smart high-side switch (1 required) — now the Oxford pods (U14)

> **Updated 2026-11-15.** This section was written for the Denali D4 pair, which is no longer
> used. The part choice stands: the aux-stage spec (`2026-11-13-aux-stage-design.md`, A1) kept the
> BTS7008-2EPA as U14 for the two Oxford pods, at **3.2 A per pod** (measured 2026-11-12) rather
> than Denali's 3.3 A, so the verification below still covers it. The **sense chain** below
> (R81 = 2.2 kΩ to an ADC) is historical: on the plan4 board IS has only R80 (1.2 k) and reaches
> no GPIO (aux spec A3), and R81 is now the `AUX_PWM` pull-down.
Candidate: Infineon BTS7008-2EPA (PROFET+2 12V family, "8 mOhm" variant).
Verified against **Infineon BTS7008-2EPA Data Sheet Rev. 1.21, 2024-07-29**
(fetched 2026-09-12; extracted with PyMuPDF after the harness's own PDF-to-text
conversion garbled the file — the underlying PDF is a normal text-layer
document, not corrupted).

> **The datasheet is now held locally** at `hardware/datasheets/infineon_bts7008_2epa_datasheet_en.pdf`
> (added 2026-09-15). The pinout, the sense-resistor sizing and the thermal data that these rows
> could not reach are worked out in **"PROFET — pinout, sense chain and control lines"** below.
> Row 2.2 is unchanged; **row 2.6's conditional is now quantified** there.

| # | Required | Actual | Verdict |
|---|---|---|---|
| 2.1 | Continuous current per channel >= 3.3 A with margin | Table 13 "Electrical Characteristics: Power Stages - 8 mOhm", p.28: "Nominal Load Current per Channel (all Channels Active) — IL(NOM) — Typ. 7.5 A — TA = 85 degC, TJ <= 150 degC" (P_7.5.1.8). | **PASS** — 7.5 A nominal (both channels active simultaneously) vs 3.3 A required, >2x margin. |
| 2.2 | Current sense output resolves a 3.3 A load, ratio documented | Table 22 "Electrical Characteristics: Diagnosis - 8 mOhm", p.53: current-sense ratio kILIS is tabulated at multiple load points bracketing 3.3 A — "Current Sense Ratio at IL = IL14 (2.8 A): -5.8%/+5.8%, Typ. 5400" (P_9.7.1.18); "Current Sense Ratio at IL = IL16 (5.5 A): -4.0%/+4.0%, Typ. 5450" (P_9.7.1.20). At 3.3 A, IS output current = IL/kILIS ~= 3.3 A / 5400 ~= 0.61 mA. | **PASS** — the ratio is explicitly documented at points bracketing 3.3 A (2.8 A and 5.5 A) with tolerance <=6%, giving a clean, resolvable IS current for an external sense resistor/ADC. |
| 2.3 | 3.3 V logic compatible inputs (no level shifter needed) | Section 5.1 "Input Pins (INn)", p.13, verbatim: "The input circuitry is compatible with 3.3V and 5V microcontroller." Table 7 "Electrical Characteristics: Logic Pins - General", p.14: "Digital Input Voltage Threshold — VDI(TH) — Min 0.8 V, Typ 1.3 V, Max 2 V" (P_5.4.0.1). A 3.3 V GPIO driving high sits 1.3 V above the 2 V max threshold (guaranteed HIGH detection); 0 V is below the 0.8 V min threshold, so a grounded input is a guaranteed LOW. | **PASS** — explicit datasheet statement plus a threshold table that a 3.3 V logic swing clears with margin on both ends; no level shifter needed. |
| 2.4 | PWM capable at 150 Hz | Table 12 "Electrical Characteristics: Power Stages - PROFET", p.26: "Switch-ON Time — tON — Max 110 us" (P_7.4.1.3); "Switch-OFF Time — tOFF — Max 100 us" (P_7.4.1.4), both at VS = 13.5 V. | **PASS** — worst-case combined switching transition (210 us) is 3.1% of a 150 Hz period (6.667 ms); leaves >96% of the period free for duty-cycle range, comfortably supporting PWM dimming at 150 Hz. |
| 2.5 | Integrated short-circuit, overcurrent, thermal shutdown | Datasheet Overview, p.2, "Protection Features": "Absolute and dynamic temperature limitation with controlled restart"; "Overcurrent protection (tripping) with Intelligent Restart Control"; "Undervoltage shutdown"; and "Diagnostic Features": "Short circuit to ground and battery." | **PASS** — all three required protections plus undervoltage shutdown are named, integrated features. |
| 2.6 | On-resistance gives <= 0.25 W for the pair at 3.3 A each | Table 13, p.27-28: "ON-State Resistance at TJ = 25 degC — RDS(ON)_25 — Typ. 9 mOhm" (P_7.5.1.1, not subject to production test); "ON-State Resistance at TJ = 150 degC — RDS(ON)_150 — Max. 16 mOhm" (P_7.5.1.2). Pair dissipation at 3.3 A each: at 25 degC typ, P = 2 x 3.3^2 x 0.009 = 0.196 W; at 150 degC max, P = 2 x 3.3^2 x 0.016 = 0.349 W. | **PASS at 25 degC typical** (0.196 W < 0.25 W) **but FAILS at the 150 degC worst-case max rating** (0.349 W > 0.25 W). This is a real thermal-margin question, not a datasheet gap: whether the device actually reaches 150 degC junction under this design's duty cycle and PCB copper/thermal relief is a Task 3 layout question. Flag for the schematic/layout pass: verify junction temperature stays low enough (via thermal simulation or bench measurement) that RDS(on) stays closer to the 25 degC figure, or accept reduced margin at temperature extremes. |
| 2.7 | Standby current <= 20 uA | Table 1 "Product Summary", p.2: "Maximum current in Sleep mode (TJ <= 85 degC) — IVS(SLEEP)_85 — 0.6 uA." Section 6.1.3 "Sleep mode", p.16: entered when all digital inputs (INn, DEN, DSEL) are low; outputs OFF, current consumption minimum. | **PASS** — 0.6 uA max vs 20 uA required, >30x margin. (Note: Stand-by mode, entered with DEN high and inputs low, has higher consumption per Section 6.1.4 because diagnosis stays active — this is not the mode used for the sleep-budget rollup, which assumes full Sleep mode.) |

## 3. Boost converter — 12 V to 24 V, ~8 W
**SELECTED 2026-09-13: TI LM51571-Q1** (was LM5122-Q1). Verified from the primary datasheet,
`hardware/datasheets/lm51571-q1.pdf`, held locally — the first part on this project verified without
fetching anything.

**Why it replaced the LM5122-Q1.** The RGB load fell from 40 W to ~8 W (spec §2.2), which made a
controller-plus-external-FETs topology the wrong shape. Every criterion improved:

| | LM5122-Q1 | **LM51571-Q1** |
|---|---|---|
| Switch | 2 external FETs + gate loops | **Integrated 50 V / 4.33 A** |
| Input rating | needed checking against the ~39 V TVS clamp | **2.9–45 V op, 50 V abs, transient protection to 50 V** |
| Shutdown IQ | 9 µA typ / **17 µA max** | **≤ 2.6 µA** |
| Spread spectrum | **none** — row 3.4 had to be *relaxed* to accept an external SYNC | **Dual random, built in** |
| Qualification | -Q1 | **AEC-Q100 grade 1**, −40 to +125 °C |
| Package | controller + 2 FETs + inductor | **WQFN-16, 3 × 3 mm** + 1 Schottky |

It is **non-synchronous**, so it needs one external Schottky rectifier — at 320 mA out that costs
~64 mW, against two FETs and their gate drive.

**Switch margin:** 4.33 A against a ~0.8 A peak inductor current — **5.4×**.. Verified against **TI LM5122-Q1 datasheet SNVSAW9,
June 2017** (fetched 2026-09-12; extracted with PyMuPDF — same "the harness's
text conversion garbles it, the PDF itself is fine" situation as section 2).

| # | Required | Actual | Verdict |
|---|---|---|---|
| 3.1 | Input rating 40-60 V (must exceed the 24 V TVS clamp voltage) | **PASS** — datasheet p.1: "2.9-V to 45-V input operating range", "48-V maximum output (50-V abs max)", "Input transient protection up to 50 V". Clears the SMBJ24A's ~39 V clamp with margin. **This criterion is what eliminated the obvious alternatives** (TPS55340 is 32 V max, TPS61170 18 V). | **PASS** |
| ~~3.1-old~~ | *(superseded row retained below)* | Section 6.3 "Recommended Operating Conditions", p.6: "Input supply voltage — VIN — Min 4.5 V, Max 65 V." Section 6.1 "Absolute Maximum Ratings", p.5: "VIN, CSP, CSN — Max 75 V." Feature list p.1: "Maximum Input Voltage: 65 V." | **PASS** — 65 V recommended max and 75 V absolute max both clear the 40-60 V band with margin; 4.5 V min is far below the requirement so no conflict there either. |
| 3.2 | Synchronous (external FETs). **Efficiency: 92% is the figure the thermal budget uses (spec 9.4); >= 94% is the datasheet target and is UNVERIFIED** | **Synchronous/external FETs confirmed:** feature list p.1: "Robust 3-A Integrated Gate Drivers," "Adaptive Dead-Time Control"; pin functions p.4: "HO — High-side N-channel MOSFET gate drive output," "LO — Low-side N-channel MOSFET gate drive output" (both external FETs, true synchronous rectification, peak-current-mode control). Section 8.2 "Typical Application" worked design example, p.35, uses almost exactly this design's voltage points: VOUT = 24 V, VIN(TYP) = 12 V, VIN range 9-20 V (though at 108 W, not 60 W). **Efficiency percentage: not found.** A full-text search of all 50 pages for the word "Efficiency" returned zero hits — the "Typical Characteristics" efficiency curves in this datasheet are image-only plots with no OCR-able axis/label text extracted by PyMuPDF, and no numeric efficiency percentage appears anywhere in the document's text layer. | **PASS** for "synchronous, external FETs" (directly confirmed from pin functions and features). **UNVERIFIED** for the >= 94% efficiency figure — needs a human to open the datasheet's Typical Characteristics section visually (or run the TI WEBENCH Power Designer tool linked in Section 8.2.2.1 with this design's exact 12 V-in/24 V-out/60 W point) to read the actual efficiency curve; not stated here as a number because none could be extracted. |
| 3.3 | Enable pin, 3.3 V logic compatible | The device has **no dedicated EN pin** (confirmed against the full pin list, Section 4 "Pin Functions" p.4: SYNCOUT, OPT, CSN, CSP, VIN, UVLO, SS, SYNCIN/RT, AGND, FB, COMP, SLOPE, RES, PGND, MODE, LO, VCC, SW, HO, BST, EP — no "EN"). The **UVLO pin** serves this role: p.4, "If the UVLO pin is below 0.4 V, the regulator is in shutdown mode with all functions disabled. If the UVLO pin voltage is greater than 0.4 V and below 1.2 V, the regulator is in standby mode... If the UVLO pin voltage is above 1.2 V, the start-up sequence begins." | **PASS, with an implementation note** — a 0 V / 3.3 V logic swing cleanly straddles both thresholds (0 V is below the 0.4 V shutdown threshold; 3.3 V is above the 1.2 V start-up threshold), so no level shifter is needed. However, UVLO's primary job is analog line-undervoltage sensing via an external resistor divider from VIN (worked example, Section 8.2.2.3, p.35: RUV2 = 49.9 kOhm, RUV1 = 8.06 kOhm for an 8.7 V start-up threshold) — to add MCU enable/disable on top of that divider, the standard technique is a small transistor across the lower divider resistor gated by the 3.3 V GPIO.  |
| 3.4 | Spread spectrum | **PASS, and the earlier RELAXATION IS WITHDRAWN.** Datasheet p.1, EMI mitigation: "Selectable dual random spread spectrum". The criterion had been relaxed to accept an external SYNC input or a documented EMC plan solely because the LM5122-Q1 lacked the feature; the LM51571-Q1 meets the original requirement properly rather than having it negotiated down. | **PASS** |
| 3.5 | Disabled-state current draw <= 10 uA | **PASS** — datasheet p.1: "Low shutdown current (IQ <= 2.6 uA)". No external gating needed, and the false P-FET-disconnect justification that the old row relied on is moot. *(Old row retained below.)* | Section 6.5 "Electrical Characteristics", p.6: "ISHUTDOWN — VIN shutdown current — VUVLO = 0 V — Typ 9 uA, Max 17 uA." Feature list p.1 also states "Low Shutdown Quiescent Current: 9 uA" (the typical figure). | **PASS on typical (9 uA), FAILS on guaranteed max (17 uA)** against the bare 10 uA threshold. **CORRECTED 2026-09-12 (project review C3).** The previous text claimed the "or gated externally" clause was met because "Section 6.1's P-FET series disconnect switch sits upstream ... and can cut it off from the battery entirely during deep sleep". **That was false.** The spec 4.2 P-FET is a **passive, self-biased reverse-polarity device** - gate resistor and Zener clamp, no enable input, no control net, no GPIO in any pin table. **Nothing disconnects the boost input from the battery in sleep.** The 17 uA max is a real, unavoidable contributor and is now **budgeted explicitly in the roll-up below**. |
| 3.6 | ~~Dissipation at 40 W out <= 3 W including both FETs~~ **VOID — THERE ARE NO EXTERNAL FETs.** The LM51571-Q1 integrates the switch, so the entire FET selection is deleted from the BOM. Remaining external power part: **one Schottky rectifier** — see row 3.7. | Not determinable from this datasheet alone — HO/LO drive **external** N-channel MOSFETs (row 3.2), so total FET dissipation (conduction loss I^2 x RDS(on) plus switching loss at the chosen fSW) depends entirely on which external FETs Task 3/4 selects and what switching frequency is programmed via RT (the worked example in Section 8.2.2.2, p.35, uses 250 kHz for a 108 W/24 V design, chosen as "a reasonable compromise between small size and high-efficiency"). | **UNVERIFIED at the controller level** — this is a system-level calculation that depends on FET selection, not a fixed parameter of the LM5122-Q1. Task 3/4 must pick specific boost-stage FETs, compute conduction + switching loss for both at the 60 W/24 V operating point, and check the sum against the 3 W ceiling. |

> **CRITICAL CORRECTION 2026-09-12 (project review C3): the datasheet's worked divider values must NOT be used as-is.** RUV2 + RUV1 = 49.9 k + 8.06 k = **57.96 kOhm across 12 V = ~207 uA drawn continuously**, rising to ~240 uA while the enable transistor shunts RUV1. **That divider alone exceeds the entire 200 uA sleep target**, before any other contributor. **Requirement: scale to >= 1 MOhm total** at the same ratio for the 8.7 V threshold (~14 uA at 12 V, one fifteenth the current). The ratio sets the threshold; the absolute values set the quiescent draw, and the datasheet's example optimises for neither.


### ~~Boost power stage — external-FET requirements~~ SUPERSEDED 2026-09-13

> **These requirements are VOID.** They were derived for the LM5122-Q1's external FETs; the
> LM51571-Q1 integrates the switch, so no external FETs exist. **The inductor arithmetic below still
> stands and is still the authority for the inductor choice** — peak current, duty cycle and RMS are
> properties of the topology, not of the controller. Retained for that, and as the record of why the
> FET search was abandoned.

#### Original block (external-FET era)

### Boost power stage — requirements derived from this design (2026-09-13)

Previously the FETs were unselected and the inductor's peak current was a **scaled estimate** taken
from the LM5122 datasheet's own 108 W worked example. Both are now computed from this design's
parameters (Vin 12 V, Vout 24 V, 60 W design point, 92% assumed efficiency):

| Quantity | Design point (60 W) | Actual load (40 W) |
|---|---|---|
| Duty cycle `D = 1 - Vin/Vout` | 0.50 | 0.50 |
| Output current | 2.50 A | 1.67 A |
| Input / inductor average current | 5.43 A | 3.62 A |
| **Inductor peak** (30% ripple) | **6.25 A** | 4.17 A |
| RMS current per FET (`Iin x sqrt(D)`) | 3.84 A | 2.56 A |

**This supersedes the 7.5 A scaled estimate.** The real peak is **6.25 A**, so the candidate
Coilcraft XAL7070-682ME (Isat 12.8 A, row 6.5) has **2.0x margin**, not the 1.7x previously claimed
against the borrowed figure. Row 6.5's UNVERIFIED note about the scaled estimate is closed by this.

**Conduction loss versus Rds(on)**, at the 3.84 A RMS design point:

| Rds(on) | Per FET | Both FETs |
|---|---|---|
| 10 mOhm | 0.15 W | 0.30 W |
| **20 mOhm** | **0.30 W** | **0.59 W** |
| 30 mOhm | 0.44 W | 0.89 W |
| 40 mOhm | 0.59 W | 1.18 W |

**Requirements for both positions (high-side rectifier and low-side switch):**

| | Value | Why |
|---|---|---|
| Vds | **>= 40 V** | 24 V rail plus switch-node ringing; matches the front end's >=40 V rule |
| Id continuous | **>= 10 A** | Against a 6.25 A peak — margin for ringing and transient |
| Rds(on) | **<= 20 mOhm at Vgs = 7.5 V** | The LM5122's VCC-derived gate drive is ~7.5 V, **not** 4.5 V or 10 V. A part specified only at 10 V is not verified for this drive |
| Qg | **<= 20 nC** | Bounds switching loss and the gate-drive current the controller must supply |
| Package | **Thermal pad** (SO-8 / PowerPAK / DFN) | These sit in the thermal group gap-padded to the finned plate (spec 9.3) |
| Quantity | **2, and use the SAME part number for both** | Simplifies the BOM and halves the sourcing risk — this project has already been bitten twice by availability |

**Budget check:** 0.59 W conduction for the pair, plus roughly 0.5-1 W switching, plus ~0.3 W
inductor DCR, comes to about **1.4-1.9 W** — inside row 3.6's <= 3 W.

**Note the tension with the thermal budget, deliberately left conservative.** Spec 9.4 budgets
**3.5 W** for the boost (40 W out at 92%). This component-level buildup suggests the real figure at
40 W is nearer **1.5-2 W**, i.e. 95-96% efficiency, which is what a well-designed synchronous boost
should achieve. The thermal design is **not** being relaxed on the strength of an estimate — bring-up
Stage 2 measures it, and until then the pessimistic figure governs the plate sizing. If the
measurement confirms 94%+, the enclosure gains real margin.

## 4. Low-quiescent buck — 12 V to 3.3 V, 1 A
Candidate: TI LM5164. This is the **same physical IC** already verified in
Section 4b for the 5 V rail (TI LM5164, datasheet SNVSAU4D, revised February
2026) — only the external feedback divider changes between the two rails, so
every current/voltage-input-range spec below is identical to 4b's and is
carried over directly rather than re-fetched.

| # | Required | Actual | Verdict |
|---|---|---|---|
| 4.1 | Quiescent current <= 30 uA (this is the dominant sleep contributor) | Datasheet Section 5.5 "Electrical Characteristics" (same row cited in 4b.1): "IQ-SLEEP1 VIN sleep current — VEN = 2.5 V, VFB = 1.5 V — 10.5 / 25 uA" (typ/max). This is the IC's own input-referred sleep current and does not depend on which output voltage the feedback divider is set for. | **PASS** — 10.5 uA typ / 25 uA max, both under 30 uA, identical evidence to row 4b.1. |
| 4.2 | Output current >= 1 A (ESP32 WiFi TX peaks ~500 mA) | Section 5.3 "Recommended Operating Conditions" (same row cited in 4b.2): "ILOAD Load current — 1 / 1.25 A" (nom/max). | **PASS** — 1 A nominal / 1.25 A max vs 1 A required and ~500 mA actual peak (WiFi TX), comfortable margin at nominal and more at max. |
| 4.3 | Input rating 40-60 V | Section 5.3: "VIN Input voltage — 6 / 100 V" (min/max) — same figure cited in 4b.3. | **PASS** — 6-100 V comfortably covers 40-60 V. |
| 4.4 | Stable with no load (sleep condition) | Section 6.1/6.4.3 "Sleep Mode": diode-emulation mode (DEM) plus an ultra-low-IQ sleep state built in to prevent instability at light/no load; Section 7.2.3, Fig. 7-6 "No-Load Start-up with VIN" — bench scope capture at IOUT = 0 A showing clean, monotonic start-up (no oscillation), same evidence cited in 4b.4. Output voltage here is set to 3.3 V by the external feedback divider (Section 6.3.3, RFB2 = 1.2 V / (VOUT - 1.2 V) x RFB1) instead of 5.0 V — the no-load stability behavior is a function of the control loop, not the programmed output voltage, so the same evidence applies. | **PASS** — same datasheet-documented no-load stability behavior as the 5 V rail use of this part. |

**Design simplification confirmed:** using LM5164 for both the 3.3 V logic
rail (this section) and the 5 V transceiver rail (Section 4b) means Tasks 3-6
place two instances of the same qualified IC with different resistor-divider
values, rather than two different regulator part numbers.


### The enable arrangement — and why the UVLO divider is gone

The LM51571-Q1 has a **single combined `EN_UVLO_SYNC` pin** (pin 6): enable, programmable line
undervoltage lockout and sync all share it. The LM5122-Q1 had a separate UVLO pin, and the previous
design put a resistor divider on it — which was the second of the two ≥ 1 MΩ networks the whole sleep
budget was made conditional on.

**Decision: drive `EN_UVLO_SYNC` directly from `EN_BOOST` (GPIO 25), with no divider.**

- 3.3 V logic comfortably clears the enable threshold; 0 V shuts the part down
- The mandatory **pulldown on `EN_BOOST` still gives "floating = boost off"**, satisfying the
  passive-default rule
- **It removes ~14 µA of continuous divider current from the sleep budget** — the divider drew that
  whether the part was enabled or not, because it sat across the battery rail
- **It removes one of the two ≥ 1 MΩ conditions** the budget's PASS depended on. Only the P-FET gate
  network remains conditional

**What is given up:** programmable line UVLO. The part keeps its own internal undervoltage lockout,
so it simply will not run below its minimum; what is lost is the ability to choose a custom
threshold. Acceptable here — the Experia's 12 V rail is DC-DC fed and well behaved, there is no
crank-dip to ride out on an EV, and the board sleeps when the bus goes idle anyway.

### 3.7 Boost rectifier (NEW — required by the non-synchronous topology)

| # | Required | Actual | Verdict |
|---|---|---|---|
| 3.7.1 | Schottky, Vr >= 40 V (24 V rail plus ringing, consistent with the front end) | | |
| 3.7.2 | If >= 1 A average (against ~320 mA actual, ~0.8 A peak) | | |
| 3.7.3 | Low Vf at 320 mA — target <= 0.5 V, giving <= ~80 mW | | |
| 3.7.4 | Fast recovery suitable for switching up to 2.2 MHz | | |
| 3.7.5 | In stock, multi-source | | |

## 4b. 5 V regulator — mandatory, **enable-gated off in sleep**
Feeds the TJA1042's VCC (4.5-5.5 V). **Gated off in deep sleep** (spec 6): the
transceiver's low-power receiver runs on VIO alone and detects bus activity with
VIO as its only supply, so VCC is not needed for wake. Its quiescent draw does
NOT count against the sleep budget. No candidate was pre-chosen by the brief; proposed here:
**TI LM5164** (100 V input, 1 A synchronous buck, ultra-low IQ, datasheet
SNVSAU4D, revised February 2026), configured for a 5.0 V output via its
external feedback divider. This is the same IC family already candidate for
Section 4's 3.3 V rail — using it again for 5 V adds one more IC of a part
already qualified for this design's input range, rather than introducing a new
part number.

**Trade-off (buck vs. LDO):** a buck was chosen over an LDO specifically for
its verified ultra-low quiescent current (10.5 uA typ, row 4b.1), which lands
far under the 30 uA target and is the dominant lever on the whole-board sleep
budget. An LDO dropping 12-24 V down to 5 V at light load would be thermally
trivial (its dissipation problem only matters at active current, row 4b.5),
but low-IQ LDOs rated for a 40-60 V input are a narrower, more expensive part
class than low-IQ 100 V bucks, and none was located and verified in this
session. The accepted cost of the buck choice is switching-converter EMI
mitigation (layout care), which the LM5164 datasheet documents compliance for
(see row 4b.5).

| # | Required | Actual | Verdict |
|---|---|---|---|
| 4b.1 | Quiescent current <= 30 uA. **Does NOT count in sleep** - the rail is gated off (spec 6) - but matters if gating is ever dropped | Datasheet Section 5.5 "Electrical Characteristics": "IQ-SLEEP1 VIN sleep current — VEN = 2.5 V, VFB = 1.5 V — 10.5 / 25 uA" (typ/max). Feature list: "10.5uA no-load input quiescent current". Section 6.3.1/6.4.3 "Sleep Mode": at light load the converter enters diode-emulation, then "an ultra-low IQ sleep mode... The input quiescent current (IQ) required by the LM5164 decreases to 10.5uA in sleep mode." | **PASS** — 10.5 uA typ / 25 uA max, both under the 30 uA criterion, and the datasheet explicitly engineers this behavior for light/no-load standby (the exact condition here). |
| 4b.2 | Output 5.0 V +/- 5%, >= 100 mA (transceiver active draw) | Section 5.3 "Recommended Operating Conditions": "ILOAD Load current — 1 / 1.25 A" (nom/max) — far above the 100 mA needed. Output voltage is set externally: Section 6.3.3, "RFB2 = 1.2V / (VOUT - 1.2V) x RFB1", using the internal "VREF FB regulation voltage — 1.181 / 1.2 / 1.218 V" (min/typ/max, Section 5.5) reference. No dedicated fixed-5V SKU exists for this part — output accuracy at 5.0V depends on the external divider's resistor tolerance plus the +/-1.5% VREF spread. | **PASS** — 1 A/1.25 A output vs 100 mA required; +/-5% output accuracy is achievable with the +/-1.5% VREF tolerance plus standard 1% feedback resistors (well inside budget), though this is a design/BOM detail for the schematic stage, not this part's spec. |
| 4b.3 | Input rating 40-60 V (survives the 24 V TVS clamp) | Section 5.3 "Recommended Operating Conditions": "VIN Input voltage — 6 / 100 V" (min/max). | **PASS** — 6-100 V comfortably covers the 40-60 V requirement with large margin on both ends. |
| 4b.4 | **Clean start-up when EN_3V3SW asserts** - the rail is gated, not always on | Section 6.1 "Overview" / 6.4.3 "Sleep Mode": diode-emulation mode (DEM) plus an ultra-low-IQ sleep state are built in specifically to prevent instability and battery drain at light/no load. Section 7.2.3 "Application Curves", Fig. 7-6 "No-Load Start-up with VIN" is an actual bench scope capture at IOUT = 0 A showing clean, monotonic start-up (no oscillation). | **PASS** — the device is explicitly tested and characterized at 0 A load (a more demanding condition than the ~20 uA transceiver standby draw), with no instability shown. |
| 4b.5 | If an LDO: dissipation at (12 V - 5 V) x active current is acceptable; if a buck: EMI acceptable | LM5164 chosen as a **buck**. Feature list: "Optimized for ultra-low EMI requirements — Meets CISPR 25 class 5 standard". Section 7.2.3, Figures 7-16/7-17: actual "CISPR 25 Class 5 Conducted Emissions Plot" bench measurements (150 kHz-30 MHz and 30-108 MHz) at VIN = 48 V, Load = 1 A, with an RC snubber (Rsnub = 1 Ohm, Csnub = 680 pF) — both plots are datasheet-published evidence of compliance testing, not merely a claim. | **PASS** — CISPR 25 Class 5 is TI's stated, bench-verified EMI compliance level for this part; acceptable for this design subject to following the datasheet's layout guidance (Section 7.4). |

## 5. CAN transceiver
Candidate: NXP TJA1042T/3

Verified against **NXP TJA1042 Product data sheet Rev. 8, 15 January 2015**
(TJA1042T/3/1J, TJA1042T/1J, TJA1042TK/3/1J). nxp.com/docs blocks automated
fetch; the identical document was obtained from the Farnell mirror
(farnell.com/datasheets/1923816.pdf). Rev. 11 (16 January 2023) exists on
nxp.com and was not read — a human should diff the four parameters below
against Rev. 11 before the board order.

| # | Required | Actual | Verdict |
|---|---|---|---|
| 5.1 | **GO/NO-GO:** standby mode signals bus wake-up by driving RXD LOW | **Yes.** Table 4 "Operating modes" p.5: Standby = pin STB HIGH, pin **RXD LOW = "wake-up request detected"**, RXD HIGH = "no wake-up request detected". §7.1.2 Standby mode p.5, verbatim: "only a low-power differential receiver monitors the bus lines for activity. The wake-up filter on the output of the low-power receiver does not latch bus dominant states, but ensures that only bus dominant and bus recessive states that persist longer than tfltr(wake)bus are reflected on pin RXD. … The low-power receiver is supplied by VIO, and is capable of detecting CAN bus activity even if VIO is the only supply voltage available. **When pin RXD goes LOW to signal a wake-up request**, a transition to Normal mode will not be triggered until STB is forced LOW." Timing, Table 8 p.12: tfltr(wake)bus (versions with VIO pin, Standby mode) **0.5 / 1.5 / 5 us**; td(stb-norm) standby-to-normal delay 7 / 25 / 47 us. | **PASS** — RXD is actively driven LOW on a filtered bus-dominant while in Standby, which is exactly the edge/level an ESP32 EXT0 wake needs, and it works on VIO alone (VCC may be off). **Two constraints to design to:** (a) §7.2.2 p.5 bus dominant time-out — "If the dominant state on the bus persists for longer than **tto(dom)bus**, the RXD pin is reset to HIGH", tto(dom)bus = 0.3 / 2 / 5 ms (Table 8 p.12), so the LOW is guaranteed for at least 0.3 ms but is **not latched** indefinitely; (b) RXD is not open-drain — IOL 2 / 5 / 12 mA, IOH −8 / −3 / −1 mA (Table 7 p.10) — so it must wake the ESP32 on level/edge, not be wire-ORed. |
| 5.2 | VIO pin for 3.3 V logic (the /3 suffix) | §7.3 p.8: "Pin 5 is either a SPLIT output pin or a VIO supply pin"; §7.3.2 p.8: "Pin VIO on the TJA1042T/3 and TJA1042TK/3 should be connected to the microcontroller supply voltage. This sets the signal levels of pins TXD, RXD and STB to the I/O levels of the microcontroller." §2 p.1: "VIO input on TJA1042T/3 and TJA1042TK/3 allows for direct interfacing with **3 V to 5 V** microcontrollers." Table 7 p.10: "VIO supply voltage on pin VIO **2.8 … 5.5 V**"; "Vuvd(VIO) undervoltage detection voltage on pin VIO 1.3 / 2.0 / **2.7 V**". Logic thresholds referenced to VIO: VIH 0.7xVIO min, VIL 0.3xVIO max (pins STB and TXD, Table 7 p.10). | **PASS** — 3.3 V sits inside the 2.8-5.5 V VIO window with 0.6 V above the 2.7 V max undervoltage-detect level; no level shifter needed on TXD/RXD/STB. |
| 5.3 | Standby current <= 20 uA | Table 7 p.10, Standby mode: "ICC supply current — Standby mode — **TJA1042T/3 or TJA1042TK/3: max 5 uA**" (the TJA1042T row, which "includes IIO", is typ 10 / max 15 uA). "IIO supply current on pin VIO — Standby mode; VTXD = VIO: **5 / – / 14 uA**" (column extraction reads min 5, typ –, max 14; the max of 14 uA is unambiguous). For the /3 part the two rails are separate, so worst-case standby = **5 + 14 = 19 uA max** over Tvj = −40 to +150 C. §7.2.3 p.5 condition: "Pins TXD and STB have internal pull-ups to VIO … **both pins should be held HIGH in Standby mode to minimize standby current**" — the datasheet's standby figures are specified at VTXD = VIO, so firmware must leave TXD and STB high through deep sleep. | **PASS, but with no margin** — 19 uA max vs the 20 uA criterion (95% of it). Against the whole-board target of <200 uA this is ~10% of budget. Note the figure is split across two rails: 5 uA from the 5 V VCC and 14 uA from the 3.3 V VIO. |
| 5.4 | TXD can be left pulled to VIO (recessive) with no fault latch | §7.2.3 p.5: "Pins TXD and STB have **internal pull-ups to VIO** to ensure a safe, defined state in case one or both of these pins are left floating." §7.2.1 p.5, TXD dominant time-out: "A 'TXD dominant time-out' timer is **started when pin TXD is set LOW** … The TXD dominant time-out timer is **reset when pin TXD is set to HIGH**." TXD HIGH is the recessive state, so the time-out never starts. Table 7 p.10: IIH at VTXD = VIO is −1 / – / +5 uA (vs IIL typ −150 / max −30 uA at VTXD = 0 V), i.e. holding TXD high also costs essentially nothing. There is no latched-fault or error-flag pin on this device at all (no ERR_N / EN pins — pin list §6 p.4 is TXD, GND, VCC, RXD, VIO or SPLIT, CANL, CANH, STB). | **PASS** — TXD at VIO is the intended idle state, it starts no timer and latches no fault, and it is also the condition under which the standby current of row 5.3 is specified. |

### Additional finding (not a listed criterion)

TJA1042 requires **VCC = 4.5 … 5.5 V** (Table 7 p.10), with Vuvd(VCC) 3.5 / – / 4.5 V
and §7.2.4 p.5: "Should VCC drop below the VCC undervoltage detection level,
Vuvd(VCC), the transceiver will switch to Standby mode." The design context lists
only a 3.3 V logic rail, so the board needs a 5 V rail (or a 5 V-capable CAN
transceiver) for the transceiver's VCC. Section 4 owns the rail decision; flagged
here because it is discovered by this section's datasheet read.

## 6. Discretes

| # | Required | Actual | Verdict |
|---|---|---|---|
| 6.1 | P-FET (**single feed: one device now carries the WHOLE load — 7.8 A night / 3.9 A day → 1.22 W / 0.30 W at the 20 mOhm ceiling**): Vds >= 40 V, **Rds(on) <= 20 mOhm** (relaxed, fix round 1 Finding 3), Vgs rated **with the Zener gate clamp in circuit** (spec 4.2) — the gate never sees the full rail | Candidate: **Vishay Siliconix SQJ415EP** (Automotive P-Channel 40 V, PowerPAK SO-8L), datasheet S22-0224-Rev. B, 07-Mar-2022, already fetched and read in full in the prior pass. "ABSOLUTE MAXIMUM RATINGS": VDS = -40 V; VGS = +/-20 V. "SPECIFICATIONS" table: RDS(on) at VGS = -10 V, ID = -10 A — Typ. 11.5 mOhm, Max. 14.0 mOhm (the realistic operating point for a gate-resistor-to-ground + Zener-clamp self-bias network per spec 4.2, which drives the gate close to full rail swing, clamped, not to a weak partial-drive voltage); at VGS = -4.5 V — Typ. 16.3 mOhm, Max. 20.0 mOhm (a weaker-drive fallback, still within the relaxed ceiling at typ, right at it at max). Thermal: "TO-220 Full-Pak"-style PowerPAK SO-8L, Ptot(max) = 45 W (Tc = 25 degC), RthJA = 70 degC/W (PCB mount), RthJC = 3.3 degC/W (from Absolute Maximum Ratings / Thermal Resistance tables already extracted). **SINGLE FEED (decided 2026-09-12): one device now carries the whole load — 7.8 A at night, 3.9 A in daytime. At 7.8 A: 7.8^2 x 0.0140 = 0.85 W max at the realistic -10 V drive, or 7.8^2 x 0.0200 = 1.22 W at the 20 mOhm ceiling. Night total dissipation is only ~2.9 W against daytime ~4.5 W, so this does not govern the thermal design (spec 9.4).** Figures below are from the superseded dual-feed arrangement, retained because they are the datasheet arithmetic: **dissipation at both feeds, using the realistic VGS = -10 V column:** Feed A (3.9 A): P = I^2 x R = 3.9^2 x 0.0115 = **0.175 W typ** / 3.9^2 x 0.0140 = **0.213 W max**. Feed B (6.6 A): P = 6.6^2 x 0.0115 = **0.501 W typ** / 6.6^2 x 0.0140 = **0.610 W max**. Temperature rise at Feed B's worst case, using RthJA = 70 degC/W: 0.610 W x 70 degC/W ~= **43 degC rise above ambient** — well inside the 175 degC Tj max even at a hot ambient. | **PASS** on both sub-criteria under the revised criteria: (a) RDS(on) 11.5/14.0 mOhm (realistic drive) is under the relaxed 20 mOhm ceiling with margin (the weaker VGS = -4.5 V max of 20.0 mOhm sits exactly at the ceiling, not below it — the design should ensure the gate drive reaches close to -10 V, not just -4.5 V, to keep real margin); (b) with the Zener clamp from spec 4.2 in circuit, the gate never sees the full 24 V+ rail excursion, so the native +/-20 V VGS rating is adequate — no added component beyond what the design already includes. **Dissipation under the SINGLE feed (corrected 2026-09-12):** 0.30 W in daytime (3.9 A) and **1.22 W at night (7.8 A) at the 20 mOhm ceiling**, or 0.85 W at the realistic -10 V drive. At 1.22 W into the cited RthJA of 70 degC/W the rise is **~85 degC, not the ~43 degC stated for the superseded dual-feed case** - so the margin is real but half what was previously claimed. This is acceptable because the device is gap-padded to the finned plate rather than relying on RthJA (spec 9.3/9.4), and night's total board dissipation is only ~2.9 W against daytime's ~4.5 W. **Task 3/4 must confirm the gate drive reaches close to -10 V** to keep the better figure. |
| 6.2 | TVS: standoff ~24 V, clamping voltage < 40 V, rated for the feed current (clamps a single 12 V feed carrying 7.8 A at night, upstream of switchers rated 40-60 V input, must not conduct during a 24 V double-battery jump) | **RE-OPENED 2026-09-12 — both files this repo's `hardware/datasheets/` folder holds under a "TVS" name were actually read this pass, and neither is a real SMBJ24A electrical datasheet, despite the filenames:** (1) `SMBJ24A_TVS.pdf` (261.8 KB) is a **Diodes Incorporated Product Change Notice, PCN-2524 Rev 1, dated 4 Oct 2021** — a wafer-fab-diameter change announcement. It lists "SMBJ24A-13-F" in its Table 2 of affected part numbers (confirming that part number is a real, currently-manufactured Diodes Inc. product, still active as of the PCN's Jan-2022 implementation date), but the document contains **zero electrical characteristics** — no VWM, VC, IPP, or PPP anywhere in its 4 pages; it explicitly states "No change in datasheet parameters" and links out to `diodes.com/catalog/` for the actual datasheet, which is not this file. (2) `SMBJ_series_TVS.pdf` (112.8 KB) is a **Powerex POW-R-BLOK CD42__40B/CD47__40B datasheet** — a dual SCR/diode phase-control module rated 40 A / up to 1800 V, an entirely unrelated part family (not a TVS diode, not from a TVS manufacturer, not even the right voltage/current class). Both files were opened and read page-by-page (not just filename-matched) to reach this conclusion. **Fresh attempts this pass to reach a genuine primary datasheet, all unsuccessful:** Mouser-hosted SMBJ-series PDF (`mouser.com/datasheet/2/447/SMBJ_1-1955012.pdf`) — timeout; Bourns direct (`bourns.com/docs/product-datasheets/smbj.pdf`) — HTTP 403; ST direct (`st.com/resource/en/datasheet/cd00001366.pdf`) — timeout; Littelfuse's own asset link surfaced via Digi-Key's product page (`littelfuse.com/assetdocs/...`) — HTTP 403. This adds 4 new failures to the 5 already recorded from prior sessions, all against the same class of block/timeout. One IC-Components.com distributor parametric page *was* successfully opened (not a manufacturer datasheet, but a live pull, not a search-summary): "SMBJ24A-13-F / Diodes Incorporated / TVS DIODE 24V 38.9V SMB," and DigiKey's own product page for the Littelfuse SMBJ24A (live fetch) reports the same figures. Both corroborate, but neither is the primary source the rule requires: Voltage-Reverse-Standoff (Typ) 24 V, Voltage-Breakdown (Min) 26.7 V, Voltage-Clamping (Max) @ Ipp 38.9 V, Current-Peak-Pulse (10/1000us) 15.4-15.5 A, Power-Peak-Pulse 600 W. | **PASS — CLOSED 2026-09-18 from a primary source. See "Correction 2 — row 6.2 is closed" at the end of this file.** The narrative that follows is retained as the record of nine failed fetches, and is now historical.<!-- These numbers are now corroborated by more independent distributor-side reads than before (Littelfuse via a live Digi-Key page, ON Semi-branded stock via IC-Components, plus the pre-existing Bourns/Vishay/ST/Diodes-Inc corroboration), and they cleanly satisfy the stated criteria on their face (24 V standoff matches "~24 V"; 38.9 V clamp is comfortably under 40 V and under the 40-60 V input rating of the downstream switchers in row 3.1/4.3/4b.3; 15.4-15.5 A pulse rating covers the 7.8 A night feed with large margin; a device with VBR(min) 26.7 V will not conduct at a 24 V nominal double-battery jump, which sits below its breakdown floor). But **every attempt at a genuine manufacturer PDF — 9 across two sessions now — has failed (403 or timeout), and the two files placed in this repo under a "TVS" name are not TVS datasheets at all.** A human must obtain a real Littelfuse/Bourns/Vishay/ST/Diodes-Inc SMBJ-series PDF by a channel an automated fetch cannot use (a logged-in browser download, distributor account, or emailed copy) and confirm VWM/VC/PPP directly before this row can be marked PASS. If that confirms the figures above, the row passes cleanly on the arithmetic already shown; the gap is evidentiary, not numerical. -->|
| 6.3 | PTC: hold >= the per-string load at 65 degC, Vmax >= 24 V, trip below the boost limit, 4 required | Littelfuse **1206L050/24**, datasheet Rev. 03/22/17, p.1 electrical characteristics: Ihold 0.50 A, Itrip 1.00 A, Vmax 24 Vdc. p.2 derating table: 0.33 A at 60 degC, 0.29 A at 70 degC, so **0.31 A at 65 degC** by interpolation within the datasheet's own table. | **PASS (REVERSED 2026-09-13).** This row was a hard, family-wide FAIL while the per-string load was believed to be 0.42 A. The real load is **0.08 A** (16 W/m x 12 cm), so 0.31 A at 65 degC gives a **3.9x margin**. The part that could not be found in any 24 V-rated 1206L variant is no longer needed - the original candidate passes comfortably. |
| 6.4 | Schottky OR pair: 40 V, >= 0.5 A, low leakage. **NOTE 2026-09-12: single feed adopted, so only ONE diode is populated (or a 0 Ohm link VBAT -> VLOGIC_IN); the pair remains as footprints for the DNP second feed.** | Candidate: **Nexperia PMEG4010ER** (40 V, 1 A low-VF Schottky, SOD123W), Product data sheet, 1 January 2023, fetched and read in full. Table 1 "Quick reference data": "VR reverse voltage — Tj = 25 degC — Max 40 V"; "IF(AV) average forward current — Max 1 A"; "IR reverse current — VR = 40 V, Tj = 25 degC — Typ 10 uA, Max 50 uA"; "VF forward voltage — IF = 1 A, Tj = 25 degC — Typ 430 mV, Max 490 mV." | **PASS** — 40 V rating meets the requirement exactly (matches the design's 40 V front-end tolerance target); 1 A rating exceeds the 0.5 A floor 2x; 50 uA max reverse leakage at full 40 V reverse bias is low for a 1 A Schottky, consistent with "low leakage." Two of these in an OR configuration (Feed A / Feed B onto the logic rail) satisfy the pair requirement. |
| 6.5 | Boost inductor: shielded, saturation current >= 1.5x peak | Candidate: **Coilcraft XAL7070-682ME** (6.8 uH shielded composite-core power inductor), Document 856-2, Revised 02/25/26, fetched and read in full. Parametric table: "XAL7070-682ME — Inductance 6.8 uH — DCR typ 17.84 mOhm / max 19.62 mOhm — SRF typ 20 MHz — Isat 12.8 A — Irms(20 degC rise) 6.8 A / Irms(40 degC rise) 9.2 A." Family description: "Shielded Power Inductors — XAL7070," "magnetically shielded" composite core, AEC-Q200 qualified. Peak inductor current for this design was estimated by scaling the LM5122-Q1 datasheet's own worked 108 W design example (Section 8.2.2.4, p.36 of that datasheet, which computes a 13.5 A peak input/inductor current for a 12 V-in/24 V-out/108 W boost) linearly by power ratio: 13.5 A x (60 W / 108 W) ~= 7.5 A estimated peak for this design's 60 W point (same voltage points, same topology, proportional scaling — not a fabricated figure, but also not a from-scratch calculation for this exact design; Task 3/4 must re-run the LM5122 design equations with the real 60 W parameters to confirm). | **PASS on the datasheet-verified Isat figure against the scaled peak-current estimate** — Isat = 12.8 A vs an estimated ~7.5 A peak gives a ratio of ~1.7x, above the 1.5x requirement, and the part is explicitly marketed and constructed as magnetically shielded. **CLOSED 2026-09-13:** the peak current is now derived from this design's own equations (see the boost power-stage block above) and is **6.25 A**, not the 7.5 A scaled estimate — giving this part **2.0x** Isat margin rather than 1.7x. |



### Switched 3.3 V rail — DML3017LDC smart load switch (ADOPTED 2026-09-13)

Replaces the discrete P-FET + N-FET inverter + gate pull-up. Verified from
`hardware/datasheets/DML3017LDC.pdf`.

| # | Required | Actual | Verdict |
|---|---|---|---|
| LS.1 | **EN active-high**, so the mandatory `EN_3V3SW` pulldown means "floating = rail OFF" | Pin description: *"EN — **Active-high** digital input used to turn on the MOSFET, pin has an **internal pulldown resistor to GND**"* | **PASS**, and better than required — the internal pulldown holds the safe state even if the external resistor is omitted or lifts |
| LS.2 | Shutdown current negligible against the 85–100 µA sleep budget | `ISTBY` VCC Shutdown Supply Current, VVCC = 3 V, VEN = 0 V: **0.1 µA typ / 1 µA max** | **PASS** — 1% of the budget at worst |
| LS.3 | Controller supply covers 3.3 V | `VVCC` 3.0 V to 5.5 V | **PASS** |
| LS.4 | Switched path covers 3.3 V | `VVIN` 0.5 V to 20 V | **PASS** |
| LS.5 | Logic threshold compatible with a 3.3 V GPIO | `VENH` 2.0 V min | **PASS**, 1.3 V margin |
| LS.6 | Enabled-state current acceptable | `IDYN` 150 µA typ / 250 µA max | **PASS** — applies only while the rail is enabled, i.e. while the board is awake and drawing milliamps |

**Why this replaced the discrete arrangement — it removes a polarity trap, not just parts.**
A bare P-channel high-side switch inverts the logic: its source sits at `+3V3_ALW`, so a GPIO **low**
turns it **on**. With the mandatory pulldown on `EN_3V3SW`, floating would therefore have meant
**rail ON** — the exact opposite of the passive-default rule that the whole biasing table exists to
enforce. The discrete design needed an N-FET inverter stage purely to correct that. This part is
natively active-high, so the trap does not exist.

| | Discrete (3 parts) | **DML3017LDC (1 part)** |
|---|---|---|
| Polarity | needs an inverter, or floating = **ON** | **active-high natively** |
| Safe default | external pulldown only | **internal pulldown as well** |
| Sleep current | FET leakage, never budgeted | **≤ 1 µA** |
| Inrush | uncontrolled | **soft-start limited** |
| Protection | none | **short-circuit, thermal, VCC UVLO** |
| Diagnostics | none | **power-good output** |

**Wiring notes for the rails sheet** — corrected 2026-09-14 against the pin-description table
and the typical application circuit on p.2–3 of `DML3017LDC.pdf`. Two of the notes below were
wrong when first written from the feature list alone:

- **`VIN` is pins 1 AND 13, and the datasheet requires them tied together.** `VCC` (pin 3) is a
  separate controller supply. All three tie to `+3V3_ALW` here.
- **`EN` ← `EN_3V3SW`**, the same enable that gates the 5 V rail. The external pulldown lives on
  R19 next to the LM5164, so one resistor covers the whole net.
- **`BLEED` (pin 7) is mandatory, not optional, and the 100 Ω is EXTERNAL.**
  ~~"Use the BLEED pin (on-chip 100 Ω)"~~ — there is no internal bleed resistor. The pin
  description reads *"must be tied to VOUT either directly or through a resistor ≤ 1 kΩ"*, and the
  application circuit shows `RBLEED` at 10–100 Ω. Implemented as **R21, 100 Ω** from pin 7 to
  `+3V3_SW`. The discharge-at-sleep benefit is real; the part count was not.
- **`SR` (pin 5) needs `CSR`** — it sets the output slew rate (Table 1). Implemented as C32, 1 nF,
  the datasheet's typical value.
- **`PG` (pin 6) is tied to GND, not left floating.** ~~"needs an external pull-up if used"~~ is
  true as far as it goes, but the pin description also says *"tie to GND if not used"*, and unused
  is the case here — no GPIO is allocated to it. A pull-up was considered and **rejected on the
  sleep budget**: `PG` sits low whenever the switch is off, so a 100 kΩ pull-up to 3.3 V would burn
  **33 µA continuously**, a third of the entire 85–100 µA budget.
- The symbol carries **`PG` as `passive` rather than `open_collector`** so that ERC does not read
  the deliberate tie-off as an output driving into a power net.

## Final part selections — 2026-09-13

All verified from **primary datasheets held locally** in `hardware/datasheets/`. This is the first
round on this project where every figure came from a document on disk rather than a blocked fetch.

| Function | Part | Key verified figures | Datasheet |
|---|---|---|---|
| Boost converter | **TI LM51571-Q1** | Non-synchronous, integrated **50 V / 4.33 A** switch (5.4x the 1.22 A peak); 2.9–45 V in, **50 V abs**, transient to 50 V; **shutdown IQ ≤ 2.6 µA**; dual random spread spectrum; AEC-Q100 grade 1; WQFN-16 3×3 | `lm51571-q1.pdf` |
| Boost inductor | **Coilcraft XAL4030-682ME** | **6.8 µH**, **Isat 3.6 A**, Irms 3.0 A, DCR 74.1 mΩ max, SRF 29 MHz, shielded, **AEC-Q200**, 4.0×4.0×3.0 mm | `xal4000.pdf` |
| Boost rectifier | **Vishay SS5PH102** | **VRRM 100 V**, IF(AV) **5 A**, VF 0.70 V at 5 A, TJ 175 °C, SMPC (TO-277A) | `ss5ph102.pdf` |
| Buck, 3.3 V and 5 V rails | **TI LM5164** | **6–100 V** in, **1 A** out, **1.2 V reference**, IQ-SLEEP 10.5 µA typ / 25 µA max, up to 1 MHz | `lm5164.pdf` |
| Input TVS | **Littelfuse SMBJ24A** | Standoff **24 V**, VBR 26.7–29.5 V, **clamping 38.9 V at 15.5 A**, 600 W | `smbj.pdf` |
| Reverse-polarity P-FET | **Vishay SQJ461EP** | **−60 V**, ID −30 A, **Rds(on) 16 mΩ at VGS −10 V** (21 mΩ at −4.5 V), VGS ±20 V, AEC-Q101, 175 °C, PowerPAK SO-8L | `sqj461ep.pdf` |
| RGB switching FET (×6 dual = 12 ch) | **Nexperia NX5020UNBKS** | **50 V dual N-channel**, ID 300 mA, **Rds(on) specified AT VGS = 2.5 V: 1.6 Ω typ / 3 Ω max** (also 1.8 V and 1.5 V), very low threshold, SOT363 (SC-88) | `NX5020UNBKS.pdf` |
| CAN transceiver | **NXP TJA1042T/3** | **Rev. 11, 16 Jan 2023** — bus wake-up via RXD LOW re-confirmed on current silicon | `TJA1042.pdf` |
| Analog mux | **ADI ADG706** | **Rev. B** (supersedes the 2002 Rev. A previously used) | `ADG706_707.pdf` |
| PTC (×4) | **Littelfuse 1206L050/24** | Ihold 0.50 A at 23 °C, **0.31 A at 65 °C**, Itrip 1.00 A, Vmax 24 V — **3.9× margin** on the 0.08 A load | `Littelfuse_1206L_PTC_series.pdf` |
| Switched 3.3 V load switch | **Diodes DML3017LDC** | **EN active-high with internal pulldown**; `ISTBY` **0.1 µA typ / 1 µA max**; VCC 3.0–5.5 V; VIN 0.5–20 V; VENH 2.0 V min; soft-start, short-circuit, thermal, UVLO, power-good | `DML3017LDC.pdf` |
| Denali high-side | **Infineon BTS7008-2EPA** | One multiplexed IS output + DSEL; conditional PASS on thermals at 150 °C | (prior round) |

### Two selections that fixed specific defects

**SQJ461EP replaces SQJ415EP — the clamp-margin problem.** With the TVS clamp now *measured* at
**38.9 V**, the 415EP's 40 V rating left **1.1 V (2.8%)** of margin on the part that sees every
transient the vehicle produces. The 461EP's **60 V** gives **21.1 V (54%)**. Same PowerPAK SO-8L
footprint and the same SQJ family, so nothing in the layout changes. Dissipation barely moves:
7.0² × 0.016 = **0.78 W** at the night load, against 0.61 W.

**NX5020UNBKS — specified at the gate voltage actually used.** Every earlier candidate quoted
Rds(on) only at 4.5 V or 10 V, while the PCA9685 drives gates at **3.3 V** — the recurring trap on
this project. This part is characterised at **2.5 V, 1.8 V and 1.5 V**, so it is verified rather than
extrapolated. Its 1.6 Ω looks high for a MOSFET but is irrelevant here: at 26.7 mA it drops **43 mV**
and dissipates **1.1 mW**, and against the strip's ~889 Ω per channel it shifts the loop by 0.2%.
**The sense reading stays at 267 mV whether the FET sits at its typical or maximum Rds**, so
part-to-part spread cannot disturb the open/working/shorted classification. Being dual, 12 channels
need only **6 packages**.

### Feedback dividers, now computable (LM5164 reference = 1.2 V)

| Rail | R_top | R_bot | Total | Current | V_out |
|---|---|---|---|---|---|
| 3.3 V | **350 kΩ** | **200 kΩ** | 550 kΩ | 6.0 µA | 3.30 V |
| 5 V | **633 kΩ** | **200 kΩ** | 833 kΩ | 6.0 µA | 5.00 V |

Both clear the ≥ 500 kΩ sleep-budget requirement. Use E96 values (348 k / 200 k and 634 k / 200 k).

### Still to decide, and one caveat

- **DML3017LDC smart load switch** (`DML3017LDC.pdf`) — a single-part alternative to the discrete
  P-FET + N-FET inverter + pull-up on the switched 3.3 V rail, adding soft-start inrush limiting,
  fault protection and power-good. Input range 0.5–20 V covers the rail. **Confirm its EN polarity is
  active-high** (so the mandatory pulldown still means "floating = off") **and its quiescent current**
  before adopting — that rail's controller stays powered in sleep.
- **SQJ461EP stock** — the datasheet is Rev. E, **28-Nov-2011**. Normal for a mature part, but two
  parts on this project have already proved unbuyable after being written into the design.
- **SQJ461EP gate drive** — 16 mΩ is the **−10 V** column; the **−4.5 V** column is 21 mΩ, slightly
  above the ≤ 20 mΩ ceiling. The self-biased Zener-clamped network should pull the gate close to the
  full rail, but confirm that at schematic review rather than assuming it.

### Parts checked and rejected

| Part | Why not |
|---|---|
| XCL105 | 0.65–6.0 V in, 1.8–5.5 V out — wrong voltage class entirely for 12→24 V |
| 5.0SMDJ-FB | 5 kW low-clamping TVS, but the series starts at **58 V standoff** — far too high to protect a 24 V rail |
| NX3020NAKW-Q | 30 V **N**-channel; below the 38.9 V clamp, and the open slot needed P-channel |
| DMHT3006LFJ | 30 V N-channel **H-bridge** — motor-drive part, wrong topology and below the clamp |
| XP202A0003MR-G | −30 V P-channel — below the clamp, so unusable for reverse polarity. Viable for the 3.3 V load switch if the discrete arrangement is kept |
| XAL7070-682ME | Correct 6.8 µH but **Isat 12.8 A in 7×7×3 mm** — sized for the abandoned 60 W design |

## Rails sheet verification — 2026-09-14

The rails draft was checked against the primary datasheets rather than accepted as drafted.
Topology was sound; four defects were found and fixed. Values below are from
`lm5164.pdf` (SNVSAU4D, Feb 2026), `lm51571-q1.pdf` (SNVSBK8B, Aug 2023) and
`DML3017LDC.pdf` (DS46371 Rev. 1-2).

### Confirmed correct — things that looked wrong and were not

| Item | Doubt | Datasheet says | Verdict |
|---|---|---|---|
| `R15` 5.1 Ω in series with `C26` 1 µF on the LM51571 `VCC` | A series resistor in front of a bypass cap looks like a mistake — `VCC` needs a low-impedance bypass | Pin table: *"Connect a **5-Ω resistor in series with a 1-µF** ceramic bypass capacitor from this pin to PGND"* | **Exactly as specified** |
| `R11` = 37.4 kΩ on `MODE` | Arbitrary-looking value | 37.4 kΩ is the one value that enables **both** dual random spread spectrum (§9.3.5) **and** hiccup-mode overload protection (§9.3.11). 100 kΩ gives spread spectrum only; 62.0 kΩ gives hiccup only | **Deliberate and optimal** |
| `R10` = 9.09 kΩ on `RT` | — | fSW = **2200 kHz** typ. Clears the AM broadcast band (530–1710 kHz) entirely, fundamental and harmonics | **Correct for automotive EMI** |
| `R12`/`R13` = 115 k / 4.99 k | — | VREF = **1.000 V** ±1%. Vout = 1.0 × (1 + 115/4.99) = **24.05 V** | **Correct** |
| LM5164 `EN/UVLO` tied straight to `VLOGIC_IN` (~11.5 V) | A logic-level enable at 11.5 V would be a classic overstress | Abs max **EN to GND: −0.3 to 100 V**; recommended VEN/UVLO to 100 V | **Correct**, it is a precision high-voltage enable |
| `R16` = 0 Ω feeding `BIAS` from VBAT | BIAS is usually tied to the output | Pin table: *"Supply voltage input to the VCC regulator"*, operates to 45 V | **Correct**; the 0 Ω link keeps the option to re-source BIAS later |

### Defect 1 — the constant-on-time loop had no ripple to work with (FIXED)

**This was the one that would have cost a respin.** The LM5164 is a **constant-on-time** regulator:
after the on-time expires the high-side FET stays off until FB falls to the 1.2 V reference. §6.2:

> *"To maintain stability, the feedback comparator requires a minimal ripple voltage that is in
> phase with the inductor current during the off-time … **The minimum recommended ripple voltage
> is 20 mV.**"*

The draft used an all-ceramic output stage (2 × 22 µF, ESR ≈ 2 mΩ) with a 100 pF feedforward cap —
TI's **Type 2** scheme, which assumes an `RESR` in series with the output capacitor. Without it:

| | 3.3 V rail | 5 V rail |
|---|---|---|
| Inductor ripple ΔIL | 0.266 A | 0.28 A |
| Output ripple (ESR + capacitive) | ~3.2 mV | ~3.4 mV |
| **Ripple delivered to FB** | **~3.1 mV** | **~3.3 mV** |
| **Required** | **20 mV** | **20 mV** |
| Shortfall | **6.5×** | **6×** |

Too little ripple at FB in a COT converter does not fail cleanly — it shows up as jitter, audible
subharmonic behaviour, or erratic pulse bunching that a bench test at one operating point can miss.

**Fix: the datasheet's Type-3 ripple injection network (§7.2.2.6)**, chosen over adding series ESR
because this board runs an ADC sense chain off these rails and Type 3 generates the ramp *without*
raising output ripple. `RA` from SW, `CA` to VOUT, `CB` couples the ramp into FB:

```
CA    >= 10 / (fSW x (RFB1 || RFB2))
RA.CA >= tON(nom) x (VIN(nom) - VOUT) / 20 mV
CB    =  t(settling) / (3 x RFB1)
```

| Rail | RFB1‖RFB2 | fSW | CA min | **CA** | tON | **RA** | **CB** |
|---|---|---|---|---|---|---|---|
| 3.3 V | 127 kΩ | 402 kHz | 196 pF | **2.2 nF** (C28) | 714 ns | **133 kΩ** (R17) | **68 pF** (C9) |
| 5 V | 152 kΩ | 396 kHz | 166 pF | **2.2 nF** (C29) | 1010 ns | **174 kΩ** (R18) | **39 pF** (C15) |

Checked against the datasheet's second criterion — **≥ 12 mV at minimum VIN**: the 3.3 V rail holds
12.6 mV down to VIN = 6 V (the LM5164's own floor), the 5 V rail holds 12.4 mV at VIN = 8 V and is
in dropout below that anyway. Both pass. C9 and C15 were re-used as `CB`, so the part count is
unchanged at the 3.3 V rail and +1 R +1 C per rail overall.

### Defect 2 — both enables were missing their mandatory pulldowns (FIXED)

`EN_3V3SW` and `EN_BOOST` reached their pins with **nothing else on the net**. The plan's
passive-default biasing table makes a pulldown mandatory on both, and the LM51571 datasheet
independently states the UVLO/EN pin *"must not be left floating"*. Added **R19** and **R20**,
100 kΩ to GND. This is the same class of defect as the `EN_DIAG` omission caught in round 3 —
invisible on a schematic, a board rework if it ships.

### Defect 3 — the switched 3.3 V rail did not exist (FIXED)

The load-switch block was dropped when the sheet was restructured around the boost. Added as
**block 4**: `+3V3_ALW` → **U4 DML3017LDC** → `+3V3_SW`, with C30/C31 (1 µF each on VIN and VCC),
C32 (1 nF on SR), R21 (100 Ω, BLEED to VOUT) and C33/C34 on the output. `PG` tied to GND.

### Defect 4 — symbol pin types were generating false ERC violations (FIXED)

The LM51571 symbol typed **`SW` (pins 12–14) as `power_in`**, so ERC demanded an external driver
for the converter's own switch node. Retyped per Table 7-1: `VCC` → `power_out` (it is the internal
LDO's output), `SW`/`RT`/`COMP`/`SS`/`MODE`/`EP` → `passive`, `PGOOD` → `open_collector`,
`NC` → `no_connect`. `BIAS` is typed `passive` rather than `power_in` because R16 sits between it
and VBAT, leaving it on an isolated net as far as ERC can see.

### ERC status

**26 violations → 6.** All six remaining are `pin_not_connected` on root sheet pins
(`EN_3V3SW`, `EN_BOOST`, `+3V3_ALW`, `+3V3_SW`, `+5V`, `+24V`) whose counterparts live on the
`mcu_can` and `outputs` sheets, which are not drawn yet. They clear in Tasks 5 and 6.

`PWR_FLAG` symbols were added on `VBAT`, `VLOGIC_IN`, `GND` and each generated rail: every supply
on this board originates at a connector whose pins are passive, so without them ERC cannot see
what drives the power inputs.

### Netlist verification (independent, not taken from the drafting agent)

Confirmed from `hardware/output/netlist.net`:

- `VBAT` and `VLOGIC_IN` now span **both** sheets — the parent sheet pins were missing, so the
  two halves of each rail were separate nets until the root was wired.
- `EN_3V3SW` = `R19.1 U2.3 U4.2` — one enable gates both the 5 V rail and the switched 3.3 V rail,
  as the net contract requires.
- Type-3 injection nodes are correct on both rails: `RA`–`CA`–`CB` meeting at one node, with
  `RA` on SW, `CA` on VOUT and `CB` on FB.
- `+3V3_SW` = `C33.1 C34.1 R21.1` + all five `VOUT` pins.

### Still open

- ~~**No footprints are assigned anywhere in this project yet**~~ — RESOLVED. Every part now has
  one, and `scripts/fpmap.py`'s `BLOCKED` dict is empty.
- ~~**V-DFN3030-12 pin-1 orientation is ambiguous**~~ — RESOLVED 2026-09-21, and the premise was
  wrong. The two figures do not disagree: the Suggested Pad Layout is a bare land pattern carrying
  no pin names, drawn in a different orientation from the Package Outline, so it was never evidence
  about pin 1 in the first place. The three figures that *do* carry pin names all agree —
  the page-1 Pin Descriptions top view (VIN top-left, VCC two below it, five VOUT down the right),
  the application connection diagram (1–6 = VIN EN VCC GND SR PG down one side, 7 = BLEED at the
  near corner, 8–12 = VOUT back up the other), and the Pin Descriptions table. **Pin 1 is top-left
  in top view, numbering counter-clockwise, six per side.** A mirrored part would put the VOUT
  block on the same side as VIN, which the page-1 figure rules out.

  Footprint is `Package_DFN_QFN:DFN-12-1EP_3x3mm_P0.5mm_EP2.05x2.86mm`, a dimensional match rather
  than merely the right size class: e 0.50 BSC six-a-side against pads on 0.50 pitch; EP D2×E2
  2.70×2.00 against pad 13 at 2.86×2.05 and the suggested layout's X2 2.86 / Y1 2.10; and an
  EP-to-pad gap of 1.225 − 1.025 = **0.200 mm, which is k exactly**. KiCad's toe is longer than
  Diodes' own figure (3.75 mm toe-to-toe vs Y2 3.30) because it draws the IPC nominal fillet.

  **Pad 13 is VIN, not GND** — pins 1 and 13 are one node and layout note 7 says "The copper
  polygons and exposed pad shall connect to VIN". Do not pour it to ground.

  U4.4 (GND) and U4.6 (PG, tied to GND) get no plane via-drop: 0.3 mm pads on 0.5 mm pitch have
  no room for a 0.6 mm via, so both are routed. That is what DS46371 layout note 6 asks for
  anyway — "keep a single connection from GND pin to the power ground behind the input or output
  capacitors" — so the generator's "no room for a drop" warning on these two pads is the
  intended outcome, not a defect.
- The bucks run at **~400 kHz**, below the AM band, but their 2nd and 3rd harmonics (800 kHz,
  1.2 MHz) land inside it. The LM5164 tops out at 1 MHz so 2.2 MHz is not available; ~400 kHz with
  the fundamental below the band is the best this part can do. Flagged for the EMI pre-scan.

## mcu_can sheet — Task 5, 2026-09-14

ESP32-WROOM-32E-N8, TJA1042T/3 with hardware-enforced listen-only, programming header with
auto-reset, status LED, ignition-sense divider. Generated by `hardware/scripts/gen_mcu_can.py`.

### Pin assignment verified against the contract, pin by pin

Checked from the exported netlist, not from the drawing. Every net lands on the GPIO the plan's
Global Constraints table specifies:

| Net | Contract | Symbol pin | Net name in netlist |
|---|---|---|---|
| `CAN_RXD` | 35 | U5.7 `IO35` | ✓ |
| `IGN_SENSE` | 36 | U5.4 `SENSOR_VP` | ✓ — GPIO 36 is named SENSOR_VP on the module |
| `CAN_TXD` | 17 | U5.28 `IO17` | ✓ |
| `CAN_STB` | 14 | U5.13 `IO14` | ✓ |
| `I2C_SDA` / `I2C_SCL` | 21 / 22 | U5.33 / U5.36 | ✓ |
| `PWM_DEN_A` / `PWM_DEN_B` | 18 / 19 | U5.30 / U5.31 | ✓ |
| `RGB_ISNS` | 32 | U5.8 `IO32` | ✓ ADC1_CH4 |
| `MUX_S0`–`S3` | 23 / 4 / 16 / 5 | U5.37 / U5.26 / U5.27 / U5.29 | ✓ |
| `ISNS_DEN` | 34 | U5.6 `IO34` | ✓ ADC1 only |
| `DEN_DSEL` | 33 | U5.9 `IO33` | ✓ |
| `EN_BOOST` / `EN_3V3SW` / `EN_DIAG` | 25 / 26 / 27 | U5.10 / U5.11 / U5.12 | ✓ |
| `LED_STAT` | 13 | U5.16 `IO13` | ✓ |
| `BOOT_N` / `UART_TX` / `UART_RX` | 0 / 1 / 3 | U5.25 / U5.35 / U5.34 | ✓ |

**GPIO 39 (`SENSOR_VN`), GPIO 2 and GPIO 15 are left as no-connects** — the contract's spares.
The module's own NC pins (17–22, 32) are typed `no_connect` in the symbol, so they need no flags.

### Listen-only is structural, not a setting

The netlist proves the intent rather than merely describing it:

```
/mcu_can/CAN_TXD   R23.1  U5.28[IO17]          <- GPIO 17 goes only to the DNP link
Net-(U6-TXD)       R23.2  R24.2  U6.1[TXD]     <- transceiver TXD sees only R23 and the pull-up
```

R23 is the **only** conductive path from GPIO 17 to the transceiver, and it is DNP. R24 (10 kΩ to
VIO) holds TXD recessive. A board built to the BOM is physically incapable of asserting a dominant
bit on the vehicle bus, whatever the firmware does. R24 costs nothing in sleep: TXD rests high, so
no current flows through it.

### The two-supply split is what makes CAN wake work

| Pin | Rail | Why |
|---|---|---|
| `VIO` (5) | `+3V3_ALW` — always on | Keeps the receiver and the RXD output alive in sleep, so bus traffic still pulls RXD low. That is the EXT0 wake event on GPIO 35 |
| `VCC` (3) | `+5V` — gated off in sleep | Powers the transmit side and the bus drivers, which are dead weight while parked |

Tying both to one rail loses either the wake path or the sleep budget. Confirmed in the netlist:
`U6.5` on `+3V3_ALW`, `U6.3` on `+5V`.

`R25` (10 kΩ, STB to VIO) means floating = standby = receive-only, and it too is free in sleep:
STB rests high, so no current flows. It costs 330 µA only while the ESP32 actively drives STB low,
which is only while awake.

### Auto-reset — verified cross-coupled, not merely present

```
/mcu_can/DTR   J2.5  Q2.2[E]  R29.1        Net-(Q2-B)  Q2.1[B]  R28.2   Q2.3[C] -> EN_MCU
/mcu_can/RTS   J2.6  Q3.2[E]  R28.1        Net-(Q3-B)  Q3.1[B]  R29.2   Q3.3[C] -> BOOT_N
```

Each transistor's **emitter sits on the other control line**, so the pair only acts when DTR and
RTS differ. Both high or both low is run mode — which is what stops a plain serial monitor, which
asserts one line when it opens, from dropping the board into the bootloader.

> **Corrected 2026-11-14.** This said "esptool drives DTR=0/RTS=1 to assert reset", reading
> esptool's logical states as pin levels. The modem lines are active low: esptool's reset step
> puts an adapter's DTR pin high and RTS pin low, which on this board turns on Q3 (IO0), not Q2
> (EN) — Q2's emitter is on DTR, the reverse of Espressif's circuit. Flashing needs adapter DTR
> on J2.6 and adapter RTS on J2.5; the programmer board crosses them for you.

### Additions beyond the plan — flagged, not smuggled in

Three things here are not in the plan's Task 5. Each is cheap and defensible, but say so if you
would rather the plan be followed exactly:

1. **R36, 10 kΩ pulldown on GPIO 12.** GPIO 12 (MTDI) selects the flash voltage at boot: sampled
   high it selects 1.8 V, which will not run the module's 3.3 V flash. Most WROOM-32E parts ship
   with the eFuse burned so the strap is ignored, but that is not guaranteed across date codes.
   The plan says only "leave GPIO 12 unused", and an unused strapping pin is exactly the floating
   input the project's own biasing rule exists to forbid.
2. **`IGN_IN` is a new net name.** The plan says the divider is fed from "a VBAT-side input" but
   names no net. `IGN_IN` is the ignition-switched 12 V sense wire; it needs a connector pin on the
   outputs sheet. Rename or drop it if the contract should stay closed.
3. **`MUX_S0`–`S3`, `DEN_DSEL` and `EN_DIAG` pulldowns are on THIS sheet, not on `outputs`.**
   Their consumers live on `outputs`, but `MUX_S3` is GPIO 5 — a **strapping pin sampled at reset**
   — so its pulldown is a boot requirement and has to be near the module to be effective regardless
   of what happens downstream. The rest follow for consistency, gathered in one visible block
   rather than scattered through the fan-out.

### Deviation from the plan, deliberate

Task 5 Step 4 asks for the `EN_BOOST` and `EN_3V3SW` pulldowns here. **They are already fitted as
R19 and R20 on the rails sheet**, next to the converters they gate — which is where they do the
most good, since the enable then stays defined even if the inter-sheet net is open. One resistor
per net; a second in parallel would only halve the value.

### Component values

| Ref | Value | Basis |
|---|---|---|
| C35 / C36 | 10 µF / 100 nF | Module bulk + HF decoupling at VDD |
| R22 / C37 | 10 kΩ / 1 µF | EN power-on reset delay, ~10 ms. **VERIFIED 2026-09-18** against the module datasheet, Figure 8 peripheral-schematic notes: *“it is advised to add an RC delay circuit at the EN pin. The recommended setting for the RC delay circuit is usually R = 10 kΩ and C = 1 µF.”* Exactly the fitted values. Espressif add that they *“should be adjusted based on the power-up timing of the module”*, so confirm at bring-up if the rail is slow |
| R23 | 0 Ω **DNP** | Listen-only link |
| R24 / R25 | 10 kΩ | TXD and STB pull-ups to VIO |
| R26 | 120 Ω **DNP** | The vehicle bus is already terminated at both ends |
| R27 / D5 | 1 kΩ / green | ~1.2 mA at 3.3 V with a ~2.1 V Vf |
| R28 / R29 | 10 kΩ | Auto-reset base resistors |
| R30–R36 | 10 kΩ | Passive defaults; zero current in sleep |
| R37 / R38 | 90.9 kΩ / 33 kΩ **both DNP** | Ignition divider |
| R39 | 100 kΩ **POPULATED** | The mandatory pulldown on GPIO 36 |
| L6 | 51 µH CM choke | **PART NOT SELECTED** — placeholder value |
| D6 / D7 | 24 V bidirectional TVS | **PART NOT SELECTED** — placeholder |

If the ignition divider is ever populated: 90.9 kΩ over (33 kΩ ∥ 100 kΩ = 24.8 kΩ) gives **2.57 V
at 12.0 V in** and **2.96 V at 13.8 V**, both above the 2.48 V input-high threshold, with D8
clamping anything above the rail. Draw is 104 µA but only while the ignition line is live, so it
does not touch the parked budget.

### ERC status

**25 violations, every one of them the `outputs` sheet not existing yet**: 10 dangling root labels
(`MUX_S0`–`S3`, `DEN_DSEL`, `EN_DIAG`, `CANH`, `CANL`, `+3V3_SW`, `+24V`), 14 single-pin labels
(`RGB_ISNS`, `ISNS_DEN`, `IGN_IN`, `I2C_SDA`, `I2C_SCL`, `PWM_DEN_A`, `PWM_DEN_B` at both ends),
and `ISNS_DEN` reported as an undriven input because the PROFET sense output is on `outputs`.
All clear in Task 6.

Two mechanical classes were found and fixed during this task, both silent killers worth knowing:

- **161 `endpoint_off_grid` errors.** Coordinates must be exact multiples of **1.27 mm**. A pin
  that misses its wire by 0.6 mm looks connected on screen and is not. The generators now assert
  on every coordinate, so this cannot come back.
- **14 `unconnected_wire_endpoint` warnings** from putting local labels in the *middle* of a stub
  instead of at its end. The net still forms, so the netlist looks right, but the wire end dangles.

### J1 to 3-way, and C40 — added 2026-09-14/15

`J1` is now `Conn_01x03_Pin`, cavity 1 carrying `IGN_IN` (spec §8.1a topology B). The third cavity
went **above** the existing two, not below: `GND_IN` drops vertically from pin 2 at x = 31.75 all
the way to y = 101.6, so a pin placed below would have landed on that wire and shorted `IGN_IN` to
ground. Placing it above left **every existing wire, junction and net on this verified sheet
untouched** — the netlist confirms `FEED_P` and `GND_IN` keep exactly their previous membership,
and `GND_IN` is still separate from `GND` so the common-mode choke split is intact.

The pins renumber as a consequence: **1 = `IGN_IN`, 2 = +12 V, 3 = GND**. Cavity 1 is an end
cavity, so it is the easy one to plug on the Experia build.

**C40, 100 nF on `IGN_SENSE` — an addition, flag it if unwanted.** `IGN_IN` is an unshielded 12 V
wire entering a sealed enclosure onto a high-impedance node. C40 forms an RC with R37:
R_thev = 90.9 kΩ ∥ 24.8 kΩ = **19.5 kΩ**, so τ ≈ **2 ms**. Ignition state changes over seconds, so
this costs nothing in wake latency.

**`power_input`'s generator: RESOLVED 2026-09-15.** It had drifted out of step with the
committed sheet, which had been saved from the KiCad GUI. Diagnosed rather than rewritten: the
entire 258-line delta was cosmetic — `(show_name no)` x110, `(do_not_autoplace no)` x110,
`(body_style 1)` x22, `(in_pos_files yes)` x22, less a `sheet_instances`/`embedded_fonts` block
a child sheet does not carry — plus two orderings the GUI imposes (top-level elements grouped by
type, each group sorted by UUID). **110 + 110 + 22 + 22 − 6 = 258, exactly.**

All twelve `lib_symbols` blocks were already byte-identical, and the symbol, wire, junction,
label and text-box counts already matched, so nothing about the circuit was ever in question.

Repaired, the generator reproduces the pre-J1 committed sheet **byte for byte** — which is what
proves it faithful — and it now also carries the J1 3-way change, so it produces the current
design. Verified three ways: byte-identical against the committed sheet, **all 84 nets identical**
before and after, and ERC unchanged at 23 violations.

The fix generalises. `kicanon.py` now canonicalises **every** generator's output, so opening a
sheet in KiCad and saving it no longer breaks the generator relationship for any sheet — which is
how this one drifted in the first place. All five generators are idempotent.

### Still open

- **The root sheet is now generated, not patched.** `gen_root.py` rewrites `mccan.kicad_sch` from a
  declaration of boxes and pins. The four sheet UUIDs are pinned in that file: every symbol instance
  inside a child sheet carries the parent path, so changing one orphans every reference designator
  on that sheet.
- Root sheet pins are joined by **root-level labels on stubs**, not by wires drawn between the
  boxes. With ~40 inter-sheet nets, drawn wires are an unreadable rat's nest; labels join by name
  at the same scope.
- **The CAN choke and the two ESD diodes are placeholders.** Download datasheets for a CAN-rated
  common-mode choke and a bidirectional CAN ESD array before the BOM is frozen.

## outputs sheet — Task 6, 2026-09-15

PCA9685, 12 RGB switching channels with sense shunts, the 16:1 mux and its sense-path
protection, the dual PROFET, four PTCs and the six panel connectors. **164 symbols.**
Generated by `hardware/scripts/gen_outputs.py`.

### The schematic gate is met

```
kicad-cli sch erc --severity-all --exit-code-violations -o output/erc.rpt mccan.kicad_sch
exit=0     ERC messages: 0   Errors 0   Warnings 0
```

Zero errors **and** zero warnings across all five sheets, which is what the plan's Task 6
Step 8 demands before layout. Every unconnected pin is either connected or carries an
explicit no-connect flag.

### ChannelIndex order verified from the netlist, not from the drawing

This is the one thing on this sheet that silently ruins a working firmware build, so it was
read back pin by pin:

| PCA9685 | net | FET | mux input |
|---|---|---|---|
| LED0 | `PWM_FL_R` | Q4 unit A | S1 |
| LED1 | `PWM_FL_G` | Q4 unit B | S2 |
| LED2 | `PWM_FL_B` | Q5 unit A | S3 |
| LED3 | `PWM_FR_R` | Q5 unit B | S4 |
| LED4–7 | `PWM_FR_G/B`, `PWM_RL_R/G` | Q6, Q7 | S5–S8 |
| LED8 | `PWM_RL_B` | Q8 unit A | S9 |
| LED9–11 | `PWM_RR_R/G/B` | Q8 unit B, Q9 A/B | S10–S12 |

PWM channel *n*, FET *n* and mux address *n* all line up. LED12–15 and mux S13–S16 are
unused — the LEDs no-connect flagged, the mux inputs tied to GND per the datasheet.

Per-channel chain confirmed on both ends of the range:

```
/outputs/SENSE_FL_R   Q4.1[S1]  R52.1(shunt)  R64.1(10k series)
/outputs/MUXIN_FL_R   D9.2[clamp A]  R64.2  U8.19[S1]
/outputs/RET_RR_B     J6.4  Q9.3[D2]  R99.1(DNP snubber)
```

### A cross-domain dependency worth naming

**The shunt package rating is conditional on a firmware behaviour.** Normal dissipation in a
10 Ω shunt is 26.7 mA² × 10 = **7 mW**, so an 0805 or 1206 is ample. A *shorted* channel is
different: the boost current-limits at roughly 0.5 A, putting about **2.5 W** into one shunt —
ten times a 1206's rating. It survives only because the diagnostic sweep is brief and because
firmware **latches a shorted channel off** once it classifies one.

That is written on the sheet, here, and it belongs in the firmware spec (§12) when that is
written. **If firmware does not latch off, the shunts must move to 2512 1 W.**

### Two deviations from the plan, both deliberate

**1. `~OE` is pulled LOW (R78), not high.** The plan says "OE tied so outputs are disabled by
default". Taken literally that means pulling `~OE` HIGH — but no GPIO is allocated to release
it, so the board would be **permanently dark**. "Disabled by default" is already delivered
twice over without this pin: the PCA9685 sits on `+3V3_SW` so it is unpowered in sleep, and it
powers up with MODE1 SLEEP set and every LEDn register cleared. R78 holds `~OE` low so the part
is usable; the safe state comes from the rail and the power-on defaults.

**2. The plan's Step 3 figures are stale.** It still says 1 Ω, 0.14 A and 140 mV, and asks for
2512 ≥ 1 W shunts. Those predate the RGB load being corrected downward ~4× (spec §2.2). Rows
1b.1–1b.3 of this document carry the current values — **10 Ω, 26.7 mA, 267 mV** — and explicitly
withdrew the 2512 requirement. The sheet is built to the current values.

### Sense-path protection — what actually does the work

Each sense node reaches its mux input through **10 kΩ** (R64–R75) with a Schottky clamp to
`+3V3_SW` (D9–D20). The **series resistor** is what bounds a fault: at 24 V on a sense node it
admits **2 mA**, far inside the ADG706's input rating. The clamps are redundancy, and a quad
array may replace the twelve discretes at layout to save area.

**C44, 10 nF at the mux output**, supplies the ADC's sample-and-hold charge locally, which is
what makes 10 kΩ series resistors harmless. τ = 100 µs, so **firmware must wait ≥ 500 µs after
each mux step** before reading. 100 nF would stretch that to 1 ms.

### New symbols built for this sheet

| Symbol | Source | Status |
|---|---|---|
| `ADG706` | `ADG706_707.pdf`, pin configuration p.8 | **Verified** — all 28 pins |
| `NX5020UNBKS` | `NX5020UNBKS.pdf`, Table 2 | **Verified** — 1 S1, 2 G1, 3 D2, 4 S2, 5 G2, 6 D1. Built as a **2-unit** symbol so each channel draws as one FET and six packages cover twelve channels |
| `BTS7008_2EPA` | `infineon_bts7008_2epa_datasheet_en.pdf`, Rev. 1.21, Table 2 p.6 | **Verified 2026-09-15** — all 14 pins plus the exposed pad. See "PROFET resolved" below |

### ~~BLOCKER for Task 8 — the PROFET~~ **RESOLVED 2026-09-15**

The Infineon datasheet arrived (`hardware/datasheets/infineon_bts7008_2epa_datasheet_en.pdf`,
**Rev. 1.21, 2024-07-29**) and the whole block was rebuilt against it. See
**"PROFET — pinout, sense chain and control lines"** below for the full record. In summary:

- **U9's pin numbers were all wrong** and are now verified against Table 2. Six pins that did
  not exist in the placeholder symbol do exist in the part.
- **`R81` is sized: 2.2 kΩ.** The `TBD-see-note` value is gone.
- **The footprint is identified** — `Package_SO:Infineon_PG-TSDSO-14-22`, which ships with
  KiCad — so Task 8 does not have to draw one.

### Corner connectors — a safety item, recorded in the schematic

All four are identical Superseal 1.0 4-way parts and **can be mis-mated**; swapping front for
rear reverses the indicators and firmware cannot detect it (spec §9.2). Each connector's Value
field carries a distinct keying/colour code — **FL key A / black, FR key B / grey, RL key C /
brown, RR key D / natural** — because the schematic is where that decision has to be recorded.
Carry these into the harness build and the install instructions.

### Netlist integrity after the whole schematic is complete

**158 nets.** Spot-checked across every sheet boundary: `+24V` reaches all four PTCs and each
PTC feeds exactly one corner; `+3V3_SW` carries the load switch, both ICs and all twelve clamp
cathodes; `CANH`/`CANL` join the choke on `mcu_can` to the connector here; `VBAT` spans
`power_input`, `rails` and the PROFET; and `GND_IN` is **still separate from `GND`**, so the
common-mode choke split survives intact. All six generators remain idempotent.

## PROFET — pinout, sense chain and control lines — 2026-09-15

Verified against **Infineon BTS7008-2EPA Data Sheet Rev. 1.21, 2024-07-29**, held locally at
`hardware/datasheets/infineon_bts7008_2epa_datasheet_en.pdf`. This closes the Task 8 blocker.

### The placeholder pinout was wrong in every position

Table 2 "Pin Definition" (p.6), cross-checked against Figure 4 "Pin Configuration" (p.5):

| Pin | Symbol | Was (placeholder) |
|---|---|---|
| **EP (pad 15)** | **VS** — battery supply, *the only supply connection* | invented pin 8, a normal side pin |
| 1 | GND | was IN0 |
| 2 | IN0 | was IN1 |
| 3 | DEN | was DEN — right name, wrong number |
| 4 | IS | was DSEL |
| 5 | DSEL | was OUT0 |
| 6 | IN1 | was OUT1 |
| 7, 11 | n.c., internally not bonded | did not exist |
| 8–10 | OUT1 | did not exist |
| 12–14 | OUT0 | did not exist |

Two things the placeholder could not have guessed:

**VS is the exposed pad.** There is no side pin for battery. A layout that treats the pad as a
thermal-only feature would leave the part unpowered.

**Each output is three pins, and Table 2 note 1 is mandatory** — "All output pins of the channel
must be connected together on the PCB. ... PCB traces have to be designed to withstand the maximum
current which can flow." All six are modelled and tied on the sheet, so Task 9 cannot route one
pin per channel and call it done: **3.3 A has to be carried on all three.**

### Footprint — already in KiCad, and it fixes the pad number

`Package_SO:Infineon_PG-TSDSO-14-22` ships with KiCad 10. Its **pad 15** is the 2.65 × 4 mm thermal
pad at the origin, which is why VS is numbered 15 in the symbol rather than "EP". PG-TSDSO-14-22 is
the former name of the same package — the datasheet's own revision history records the rename
("Page 1: updated (Package PG-TSDSO-14-22 → PG-TSDSO-14)").

### R81 = 2.2 kΩ — how the sense chain was sized

`kILIS` = **5400** at IL14 = 2.8 A (±5.8%) and **5450** at IL16 = 5.5 A (±4.0%), Table 22 p.53.
The Denali draws **3.3 A per channel** (spec §2.2), so the IS pin sources 3.3 / 5400 = **611 µA**.

| | Value | Consequence |
|---|---|---|
| **R81** (RSENSE) | **2.2 kΩ** | 611 µA × 2.2 k = **1.34 V** at 3.3 A — mid-scale for ADC1 at 11 dB (usable ≈ 0.15–2.45 V) |
| ADC full scale | 2.45 V | = **6.0 A**: above the working point, below the 7.5 A nominal rating, so a real overcurrent still reads *on scale* instead of pinning |
| ADC floor | 0.15 V | = **368 mA**. Open load is IL(OL) ≈ 21 mA (Table 22), so an open channel reads a hard zero — unambiguous |

**R82 (RIS_PROT, 4.7 kΩ) and R83 (RADC, 4.7 kΩ) are not optional, and their absence was a real
defect in the Task 6 sheet.** Under a fault the IS pin *saturates*: Table 20 p.50 gives
IIS(SAT) = 4.1–15 mA and a saturation voltage VS − VIS of only **0.5 V typ / 1 V max**. The sense
node therefore sits within a volt of battery — **about 12.5 V** — and the earlier chain wired that
node to GPIO 34 through nothing but a Schottky clamp. R83 is what keeps it off the pin; D21 then
clamps the remainder to `+3V3_ALW` at under 2 mA.

C47 (220 pF) with R83 gives the ≥1 µs time constant the datasheet's Table 24 asks for. **C48
(10 nF) at the ADC end** supplies the SAR sample-and-hold charge locally — that is what makes a
4.7 kΩ series resistor harmless. τ = 47 µs, so **firmware must settle ≥ 250 µs after selecting a
channel with DSEL** before reading. (Compare the RGB chain's 500 µs at C44 — same principle,
different constant.)

### Control lines — and a divider that would have failed at temperature

R79, R80, R84 and R85 are the datasheet's **RIN / RDEN / RDSEL, 4.7 kΩ** (Table 24 p.54). They
protect the MCU during overvoltage and reverse polarity, and — the part that matters on a vehicle
— they are what allows the outputs to switch **OFF on loss of ground**.

The pulldowns are deliberately on the **MCU side** of those resistors. In series the two would form
a divider: 3.3 V × 10 k / 14.7 k = **2.24 V** at the input pin, against a guaranteed-high threshold
of **2.0 V max** (Table 7 p.14). A 240 mV margin across tolerance and −40…150 °C is not a margin.
On the MCU side the pin is driven through 4.7 kΩ into a microamp input, so the drop is negligible.

Only `PWM_DEN_A` / `PWM_DEN_B` needed a pulldown adding (R86, R87). `EN_DIAG` and `DEN_DSEL`
already have R35 and R34 in **mcu_can's passive-defaults block**, and that block exists precisely
so these live in one place — duplicating them here would have defeated it. All four must be low
for the PROFET to reach **Sleep mode (0.6 µA)** rather than Stand-by, and GPIO 18/19 float in reset.

### Deliberately not fitted

No **RPD** (47 kΩ output pulldown), **ROL** or **T1**. Those exist only for *OFF-state* open-load
diagnosis, which §5.3 does not ask for — ON-state sense through IS covers what this design needs.
RPD would also draw ~290 µA per channel whenever the output is on.

### Row 2.6's conditional PASS — now quantified, still conditional

Thermal data was not available when row 2.6 was written. Table 6 p.11 gives **RthJC = 0.8 K/W typ
/ 1.4 max** (junction to exposed pad) and **RthJA = 30.9 K/W** on a JEDEC 2s2p board; Figure 10
p.12 plots RthJA against cooling area for a 1s0p board, running roughly from the low forties to
about 110 K/W — read that curve visually before relying on a number from it.

At the budgeted 0.35 W for the pair, that is an **11–38 K rise**, so TJ at 85 °C ambient lands
somewhere around **96–123 °C — never the 150 °C at which the 16 mΩ maximum is specified.** The
0.349 W worst case in row 2.6 is therefore not a reachable operating point, and the realistic
figure is ~0.30–0.32 W. **Row 2.6 stays a conditional PASS** — the condition is now numeric rather
than open-ended, and §9.4's 0.35 W budget is conservative against it. Confirm at layout, once the
copper area under the pad is known.

### Component changes on the outputs sheet

| Ref | Was | Now |
|---|---|---|
| R79, R80 | 10 kΩ pulldowns | **4.7 kΩ series** (RIN) |
| R81 | `TBD-see-note` | **2.2 kΩ** (RSENSE) |
| R82, R83 | *(did not exist)* | **4.7 kΩ** RIS_PROT, RADC |
| R84, R85 | *(did not exist)* | **4.7 kΩ series** (RDEN, RDSEL) |
| R86, R87 | *(did not exist)* | **10 kΩ pulldowns**, MCU side |
| C47, C48 | *(did not exist)* | **220 pF** CSENSE, **10 nF** ADC hold |
| C44–C48 | were C45–C49 | shifted down one to **close a pre-existing C44 gap** in the BOM |
| R88–R99, C49–C60 | were R82–R93, C48–C59 | DNP snubbers, shifted to make room |

**Designators are now gapless**: R1–R99, C1–C60, D1–D21, Q1–Q9, U1–U9, J1–J8, F1–F5, L1–L6,
SW1–SW2, with no holes in any series.

### Verification after the rebuild

```
kicad-cli sch erc --severity-all --exit-code-violations
exit=0     0 errors   0 warnings
```

**166 nets** (was 158; the eight new ones are the series resistors' local nets, the sense node,
and the two n.c. pins). Read back from the netlist:

```
/VBAT                  ... U9.15[VS]                       <- the exposed pad
/outputs/DEN_A_OUT     J7.1  U9.12  U9.13  U9.14           <- all three OUT0 pins
/outputs/DEN_B_OUT     J7.2  U9.8   U9.9   U9.10           <- all three OUT1 pins
Net-(U9-IS)            R82.1  U9.4
Net-(C47-Pad1)         C47.1  R81.1  R82.2  R83.1          <- the sense node
/ISNS_DEN              C48.1  D21.2  R83.2  U5.6[IO34]
/PWM_DEN_A             R79.1  R86.1  U5.30[IO18]           <- pulldown on the MCU side
/DEN_DSEL              R34.1  R85.1  U5.9[IO33]            <- R34 from mcu_can, not duplicated
unconnected-(U9-n.c.-Pad7), -Pad11                         <- no-connect flagged
```

ChannelIndex order re-checked and unchanged: LED0 → `PWM_FL_R` → Q4 unit A … LED11 →
`PWM_RR_B` → Q9 unit B.

## F1 — eFuse requirements, 2026-09-19

> **Superseded 2026-12-11.** There is no eFuse on the single feed; F1 is a 3 A slow-blow fuse on the
> logic branch ("Single feed, 2026-12-11", at the end).

**Decision: F1 becomes a board-mounted electronic fuse**, replacing the panel-mount ATO/ATC
blade holder. Board-mount, resettable, no consumable, and it removes a panel penetration.
**No part is selected — this section is the requirement, not an answer.**

### Why not a polyfuse, which is the obvious "resettable" answer

PTC hold current derates hard with temperature, and this project already has the data: the
1206L family drops to **0.62×** its 23 °C rating by 65 °C. To hold the **7.0 A night load**
(§2.4) inside a box running ~65 °C internally needs a PTC rated **~11.3 A at 23 °C**. PTCs
trip at roughly twice hold, so that part passes **~22 A** before doing anything — **over
twice the peripheral connector's 10 A rating**, which §4.1 says explicitly is the thing a
fuse must not exceed. It would also add 5–10 mΩ, i.e. **0.25–0.5 W** into a ~2.7 W budget.

A polyfuse cannot be both non-nuisance-tripping and protective at this current. That is why
the answer is an eFuse and not a bigger polyfuse.

### The constraint the blade fuse was handling silently

> **Note on figures.** Spec §4.1 carried **7.8 A night / 10.5 A flash-to-pass** until
> 2026-09-19. Those were pre-correction numbers; §2.2 and §2.4 have read **7.0 A / 7.8 A**
> since 2026-09-13. The corrected pair is used throughout this section, and it is what makes
> a 9–10 A setpoint possible instead of the 11–12 A the stale pair would have forced.

A blade fuse tolerates a transient near its own rating purely because it is **slow** — "blade
fuses need roughly 135% sustained for minutes". The flash-to-pass case draws **7.8 A for
seconds**, comfortably inside a 10 A blade fuse on inertia alone.

**An eFuse has no inertia.** It current-limits in microseconds, so a setpoint at or below the
**7.8 A** transient would **chop flash-to-pass** — a functional regression that no ERC, DRC or
netlist check would show, and which would present as "the high beam flickers when I flash."

The setpoint must therefore sit **above 7.8 A**, with the eFuse's *fault timer* — not its
current limit — doing the discriminating. **9–10 A** satisfies that and still stays at or
below the connector's 10 A rating, so unlike the polyfuse route nothing has to be traded.

### Requirements

| # | Parameter | Requirement | Why |
|---|---|---|---|
| F.1 | Topology | High-side switch, integrated FET, **externally programmable current limit** | A fixed-limit part is unlikely to land in the 9–10 A window |
| F.2 | Continuous current | **≥ 8 A at 65 °C** ambient *inside the enclosure* | 7.0 A night (§2.4), ~14% margin. Datasheet ratings at 25 °C are not the operating point |
| F.3 | Current-limit setpoint | **9–10 A**, programmable | Must pass the **7.8 A** flash-to-pass transient without entering limit, and stay **at or below the connector's 10 A**. Both are satisfiable |
| F.4 | Fault timer | **programmable, ~1–10 s**, or thermal-emulation profile | This is what separates flash-to-pass from a fault, now that inertia is gone |
| F.5 | Input rating | **abs max ≥ 40 V** | The SMBJ24A clamps at **38.9 V** and this part sits behind it. Same bar as every other front-end part (§4.3) |
| F.6 | R<sub>DS(on)</sub> | **≤ 8 mΩ** | 7.0² × 0.008 = **0.39 W**. More than that competes with the P-FET's 0.78 W, currently the largest single term |
| F.7 | Fault behaviour | **Auto-retry, NOT latch-off** | See below — this one is not a preference |
| F.8 | Fault flag | Open-drain FLT/PG to a GPIO | **GPIO 39** is free and input-only (§7.3), which suits a flag exactly |
| F.9 | Package | Thermally capable, gap-pad-able to the plate (§9.3) | It joins Q1, U3 and U9 on the thermal group |
| F.10 | Qualification | AEC-Q100 preferred | Consistent with the rest of the BOM |

### F.7 is not a preference — latch-off cannot work here

F1 is the **first** device after the connector: `FEED_P → F1 → Q1 → everything`. The MCU is
powered *downstream of it*. **If the eFuse latches off, the MCU loses power and cannot command
a reset** — the part that would clear the latch is dead. So:

- **Topology A (the Experia)**: the feed is ignition-switched, so a latch would clear on the
  next ignition cycle. Survivable.
- **Topology B (permanent battery)**: a latch is **permanent** until someone disconnects the
  battery. Not acceptable.

**Auto-retry is therefore required**, and it is the mode that works under both topologies.

This also trims a claim worth correcting: an eFuse's "it can tell the MCU it tripped" benefit
is **weaker than it first appears**, because on a hard fault the MCU is unpowered and sees
nothing. What F.8 actually buys is visibility of *current-limit events the board survives* —
retry cycling, or a marginal load — which is still worth a GPIO, but is not fault logging.

### Still needed

### Candidate assessed: TI TPS1686x — `tps1686.pdf`, SLVSHR6A, Nov 2025

Supplied 2026-09-19. **Functionally it is close to a purpose-built answer for this row, but it
fails F.6 on R<sub>DS(on)</sub> by 2–3×, and that is a thermal decision, not a detail.**

| # | Requirement | TPS1686x | |
|---|---|---|---|
| F.1 | Adjustable current limit | Adjustable **1–10 A**, accuracy **±3%** | **PASS** |
| F.2 | ≥ 8 A at 65 °C | 10 A device; derating at 65 °C **[TO CONFIRM]** from the SOA/thermal curves | **LIKELY** |
| F.3 | Setpoint 9–10 A | In range. At a 9.5 A setting, ±3% gives 9.2–9.8 A — above the 7.8 A transient, below the connector's 10 A | **PASS** |
| F.4 | Programmable fault timer | **"Adjustable transient overcurrent timer (ITIMER) to support peak currents"** — this is exactly the flash-to-pass discriminator F.4 asks for | **PASS** |
| F.5 | Abs max ≥ 40 V | **92 V abs max**, 9–80 V operating. Clears the 38.9 V TVS clamp with enormous margin | **PASS** |
| F.6 | **≤ 8 mΩ** | **15.7 mΩ typ** (3 A, 25 °C), **26.5 mΩ max** (−40…125 °C) | **FAIL — see below** |
| F.7 | Auto-retry, not latch-off | Both variants exist — **but the datasheet contradicts itself on which is which. See below.** | **AMBIGUOUS** |
| F.8 | Fault flag | `FLT` pin, **plus a ±3% / 1 MHz analog load-current monitor** | **PASS, and better than asked** |
| F.9 | Thermally capable package | VQFN-23, 6.0 × 5.0 mm | **PASS, with a layout caveat** |
| F.10 | AEC-Q100 preferred | Orderables are `TPS16860NLMR` / `TPS16861NLMR` — **no -Q1 variant listed** | **MISS (soft)** |

#### F.6 is the real question — it roughly doubles the board's dissipation

At the **7.0 A** night load:

| | R<sub>DS(on)</sub> | Loss |
|---|---|---|
| F.6 budget | 8 mΩ | 0.39 W |
| TPS1686 typ, 25 °C | 15.7 mΩ | **0.77 W** |
| TPS1686 max, to 125 °C | 26.5 mΩ | **1.30 W** |

0.77 W alone **equals the P-FET's 0.78 W**, currently the largest single term on the board.

> **RESOLVED 2026-09-19 — the two figures were the same budget.** Spec §9.4 totalled night at
> ~1.8 W and the plan at ~2.70 W; the difference is **exactly L1 + L2 (0.90 W)**, which §9.4's
> table had omitted (Task 7 finding **F4**). **1.8 + 0.90 = 2.70.** §9.4 now carries both rows,
> so **2.70 W is the base** and the verdict is not in doubt:

| Night base | + TPS1686 | Rise at 150 cm² | Internal at 40 °C | |
|---|---|---|---|---|
| 2.70 W, no eFuse | — | ~23 K | 63 °C | meets the 65 °C target, little margin |
| 2.70 W | + 0.77 W typ | ~29 K | **69 °C** | **misses** |
| 2.70 W | + 1.30 W max | ~34 K | **74 °C** | **misses badly** |

**So the TPS1686 does not fit the current plate.** It needs ~200 cm² or fins (§9.3 permits
fins as an option), or a lower-R<sub>DS(on)</sub> route. **16 mΩ is the price of an 80 V FET**,
and this design only needs to clear the 38.9 V clamp — so the first thing to try is a
**40–60 V-class** eFuse rather than a 9–80 V one, where the same architecture buys far lower
R<sub>DS(on)</sub> at the same current.

#### F.7 — the datasheet disagrees with itself, so do not guess

Which suffix auto-retries is stated **five times, inconsistently**:

| Where | Says |
|---|---|
| Block-diagram note: "Only for TPS16860 (auto-retry variant)" | 860 = retry |
| Overtemperature prose: "latched off (TPS16861) or restarts automatically (TPS16860)" | 860 = retry |
| Response table: "TPS16861 (Latch-Off) / TPS16860 (Auto-Retry)" | 860 = retry |
| Circuit-breaker prose: "stays latched off (TPS16860) or restarts (TPS16861)" | **860 = latch** |
| Thermal prose: "When the TPS16860 detects thermal overload… remains latched-off" | **860 = latch** |

Three against two favours **TPS16860 = auto-retry**, and the response table is the most
authoritative of the five. **That is not good enough to order on.** Getting F.7 backwards gives a
board that latches off permanently under topology B with no way to clear it — the MCU is powered
downstream of F1 and cannot command a reset. **Confirm with TI or from the orderable addendum
before ordering.** This is the same class of item as U4's pin-1 ambiguity and gets the same
treatment: recorded, not resolved by inference.

#### Two things worth taking even though nothing asked for them

**The analog current monitor (`IMON`) is a genuine upgrade.** ±3% above half-scale, 1 MHz
bandwidth. **GPIO 39 is free and is ADC1** (§7.3), so total board current could be reported live
in the web app rather than just a fault bit — and F.8's weakness (a hard fault kills the MCU
before it can log anything) is exactly what a continuous current reading covers.

**The QFN's heat goes down, not up.** The thermal pad is on the underside, so its path is into the
PCB, not to the heat-spreader plate that Q1, U3 and U9 couple to through a gap pad (§9.3). Task 8
must give it a via field and a plan for getting that heat to the plate — otherwise the figures
above are optimistic.

### Candidates assessed 2026-09-19: ADI LTC4380 and TI LM5069

> **Removed 2026-12-11** with feed A ("Single feed, 2026-12-11", at the end).

Both supplied as "external-FET" alternatives. **They are not the same kind of answer, and the
difference decides the row:**

| | LTC4380 | LM5069 |
|---|---|---|
| Class | Surge stopper + overcurrent | Hot-swap / in-rush controller |
| **Reverse-polarity blocking** | **Yes — drives back-to-back FETs, −60 V** | **No** |
| Operating range | 4–72 V | 9–80 V |
| Current limit | R<sub>SNS</sub>, **ΔV<sub>SNS</sub> = 50 mV** (45–55 mV) | R<sub>S</sub>, **55 mV** |
| Fault behaviour | Latch (−1/−3) / **auto-retry (−2/−4)** | Latched / auto-restart versions |
| Fault timer | Timer scaled by **actual FET stress** (V<sub>DS</sub> × I<sub>D</sub> multiplier) | Programmable, plus power limiting |
| I<sub>Q</sub> | **8 µA typ, 12 µA max**; 6 µA shutdown | mA-class |
| Automotive | **AEC-Q100 qualified**, H-grade to 125 °C | Not qualified |
| Package | DFN-10 3×3 (θ<sub>JA</sub> 43 °C/W) or MSOP-10 | VSSOP-10 |

#### The decisive number: only the LTC4380 route can meet §9.4's thermal target

The reason is not FET quality. **It is that the LM5069 route leaves Q1 in the path and the
LTC4380 route replaces it.** Q1 (SQJ461EP, 16 mΩ) is **0.78 W** of the 2.70 W night budget.

At 7.0 A, and with §9.4's 8.52 K/W for a 150 cm² plate:

| Route | Series elements | R total | Loss | Night total | Internal at 40 °C | |
|---|---|---|---|---|---|---|
| Today, **no** overcurrent protection | Q1 | 16 mΩ | 0.78 W | 2.70 W | 63 °C | baseline, no margin |
| **TPS1686** in front of Q1 | Q1 + eFuse | 31.7 mΩ | 1.55 W | 3.47 W | **70 °C** | **misses** |
| **LM5069** + FET, Q1 stays | Q1 + FET + R<sub>S</sub> | 16 + 3 + 6.1 | 1.23 W | 3.15 W | **67 °C** | **misses** |
| *LM5069 with a **perfect, zero-Ω** FET* | Q1 + R<sub>S</sub> | 22.1 mΩ | 1.08 W | 3.00 W | **66 °C** | ***still misses*** |
| **LTC4380**, Q1 **removed** | 2× FET + R<sub>SNS</sub> | 6 + 5.6 = 11.6 mΩ | **0.57 W** | **2.49 W** | **61 °C** | **meets, with margin** |

**The fourth row is the point.** Give the LM5069 a FET with literally zero resistance and the
route *still* lands at 66 °C, because Q1's 0.78 W stays and the sense resistor adds 0.30 W on
top. **No FET selection can rescue route B on the present plate.** The LTC4380 wins by
*deleting* the largest single term on the board rather than adding to it — it does reverse
polarity and overcurrent through one conduction path, and comes out **0.21 W better than the
board is today while adding protection that does not currently exist.**

#### It also settles F.7, which the TPS1686 could not

| Where | Says |
|---|---|
| Table 1 "LTC4380 Options" | −1/−3 Latchoff, **−2/−4 Auto Retry** |
| Fault-timer prose | "the LTC4380-1 and LTC4380-3 latch off… For the LTC4380-2 and LTC4380-4, the TMR pin enters a cool down phase… automatically restarting" |
| `FLT` prose | "…or in the case of the LTC4380-2 and LTC4380-4, when the TMR pin discharges to 100 mV" |

**Three statements, no contradiction.** Contrast the TPS1686, where five statements split 3–2.
F.7 is satisfied by inspection rather than by a call to the vendor.

**Indicated orderable: `LTC4380HDD-2#TRPBF`** — auto-retry, internal 31.5 V/50 V gate clamp
(−1/−2 rate DRN/SNS/OUT to 53 V, ample against our 38.9 V TVS clamp, so the adjustable −3/−4 buys
nothing), DFN-10, H-grade −40…125 °C. **SEL grounded** selects the 31.5 V clamp → ~27 V output.

#### No footprint needs downloading — KiCad already ships it

**Verified 2026-09-19.** The MS (MSOP) package is a plain **JEDEC MSOP-10 with no exposed pad**:
body **3.00 ± 0.102 × 3.00 ± 0.102 mm**, lead span **4.90 ± 0.152 mm**, pitch **0.50 BSC**,
height 1.10 max (LTC DWG 05-08-1661 Rev F). Only the **DD (DFN)** package has an exposed pad —
"EXPOSED PAD (PIN 11) IS GND, PCB CONNECTION OPTIONAL".

**Use stock `Package_SO:MSOP-10_3x3mm_P0.5mm`.** Checked against the drawing: two columns of five
pads at ±2.1 mm, 1.5 × 0.35 mm, 0.5 mm pitch, pad 1 top-left and pad 10 top-right — which matches
the datasheet's TOP VIEW (1–5 down the left: DRN, VCC, GATE, SNS, OUT; 6–10 up the right: SEL,
FLT, GND, ON, TMR).

KiCad's land is **more generous than ADI's minimum** (5.70 mm outer pad span and 1.5 mm pads
against ADI's 5.10 mm min and 0.889 mm) because it follows IPC-7351 nominal density rather than
the vendor floor. **That is the normal and preferred choice**, and it helps hand assembly and
fillet inspection — no reason to build a custom footprint here.

> **Package choice, revised.** The **MSOP is the better pick for this board, not a compromise.**
> The LTC4380 is a *controller*, not a pass element — it dissipates on the order of **0.1 mW**
> (8–12 µA at 12 V), so the MSOP's θ<sub>JA</sub> of 160 °C/W against the DFN's 43 °C/W is
> irrelevant here. The MSOP is easier to solder and to inspect. Earlier notes in this file
> indicate the DFN (`HDD`); **read that as `HMS` — the MSOP — unless something else forces DFN.**

#### Where it is genuinely worse than the TPS1686

**Setpoint accuracy, and the window is nearly full.** ΔV<sub>SNS</sub> is **45–55 mV** (±10%)
against the TPS1686's ±3%. With R<sub>SNS</sub> = 5.6 mΩ (9.0 A nominal) and a 1% resistor:

| | Limit | Constraint | |
|---|---|---|---|
| Worst-case low | **8.0 A** | must exceed the 7.8 A flash-to-pass transient (F.3) | **PASS by 2.6%** |
| Worst-case high | **10.0 A** | must not exceed the connector's 10 A (§4.1) | **PASS, at the limit** |

**Both ends are satisfied and neither has room to spare.** Partly mitigated by behaviour: the
LTC4380 *current-limits into a stress-scaled timer* rather than breaking instantly, so a brief
excursion past the threshold is regulated, not chopped — the failure mode F.3 exists to prevent
is softer here than it would be with a true eFuse. **But R<sub>SNS</sub> must be 1% or better and
Kelvin-connected** (the datasheet's layout note: 1 oz copper is ~530 µΩ/square, "small
resistances can cause large errors in high current applications").

**R<sub>SNS</sub> is also 0.27 W in its own right** and is *not* on the heat-spreader plate. It
needs its own copper area in Task 8; it is included in the 2.49 W above but not in the plate's
coupled group.

#### The gating check before this can be selected — linear-mode SOA

**This is a surge stopper, and that is a different FET requirement from R<sub>DS(on)</sub>.**
During an overvoltage it holds the FET in **linear** operation to clamp the output at ~27 V. With
the input driven to the SMBJ24A's 38.9 V clamp and the night load flowing, the pass FET sees
roughly **(38.9 − 27) × 7 A ≈ 83 W** until the TMR multiplier shuts it off. A FET chosen only
for 3 mΩ will not necessarily survive that.

**So the FET must be selected against its SOA curve, not its R<sub>DS(on)</sub> table** — and
this project does not hold a datasheet for any candidate. Requirements: **60 V, ≤ 3 mΩ,
logic-level, automotive-qualified, with a published linear-mode SOA at ≥ 100 ms.**

#### Three things to confirm before committing

1. **FET SOA**, above. This is the one that can kill the route.
2. **Does ~27 V at the input break anything downstream?** The LM5164 buck is rated to 100 V and
   is fine. **The LM51571-Q1 boost has not been checked against a 27 V input.**
3. **What happens to the SMBJ24A.** With a surge stopper clamping at 27 V the TVS may be
   redundant, may need re-rating, or may now be the part that defines the FET's worst-case
   V<sub>DS</sub>. §4.3 has to be re-read as a whole, not patched.

#### What it costs in work

**§4.2 is rewritten, not amended.** Q1 and its gate network are deleted and replaced by the
controller, two N-FETs, R<sub>SNS</sub>, C<sub>TMR</sub> and the DRN sense resistor. `gen_power_input.py`
and `layout_power_input.py` both change materially, and the input sheet's netlist must be
re-read by hand afterwards — ERC will not catch a back-to-back pair wired the wrong way round,
which is the same class of error as the CM-choke pin numbering found in Task 7.

### Pass-FET candidate assessed 2026-09-19: onsemi NVMFD5877NL — **FAILS on R<sub>DS(on)</sub>**

`NVMFD5877NL-D.PDF`, Rev. 11, May 2025. **Everything about the selection is right except the
resistance grade, and that one number is fatal.**

| | Requirement | NVMFD5877NL | |
|---|---|---|---|
| V<sub>DSS</sub> | 60 V | **60 V** | **PASS** |
| Package shape | back-to-back pair | **Dual N-ch in one Dual SO8FL 5×6** — exactly the right topology | **PASS** |
| Qualification | automotive | **AEC-Q101 qualified and PPAP capable** | **PASS** |
| **Linear-mode SOA** | published curve | **Figure 11, Maximum Rated Forward Biased SOA** — dc / 10 ms / 1 ms / 100 µs / 10 µs, with R<sub>DS(on)</sub>, thermal and package limits marked | **PASS — this is the curve the route needs** |
| V<sub>GS</sub> rating | ≥ 14 V (see below) | **20 V** | **PASS** |
| **R<sub>DS(on)</sub>** | **≤ 7.5 mΩ each** | **31 mΩ typ / 39 mΩ max** at V<sub>GS</sub> = 10 V | **FAIL — 4–5× over** |
| Continuous I<sub>D</sub> | ≥ 7.0 A | **6 A at T<sub>A</sub> = 25 °C, 5 A at 100 °C** (θ<sub>JA</sub> referenced) | **FAIL — below the night load** |

#### What the resistance does to §9.4

Back-to-back means **two** R<sub>DS(on)</sub> in series. At 7.0 A, against the 1.92 W base
(2.70 W with Q1's 0.78 W removed) and §9.4's 8.52 K/W:

| R each | R total | FET loss | + R<sub>SNS</sub> | Night | Internal at 40 °C | |
|---|---|---|---|---|---|---|
| 3 mΩ | 6 mΩ | 0.29 W | 0.27 W | 2.48 W | **61 °C** | target, with margin |
| 5 mΩ | 10 mΩ | 0.49 W | 0.27 W | 2.68 W | **63 °C** | acceptable |
| **7.5 mΩ** | 15 mΩ | 0.74 W | 0.27 W | 2.93 W | **65 °C** | **the hard ceiling** |
| **31 mΩ — this part, typ** | **62 mΩ** | **3.04 W** | 0.27 W | **5.23 W** | **85 °C** | **fails by 20 K** |

It also fails at package level twice over: each FET would dissipate ~1.5 W against a **1.6 W**
θ<sub>JA</sub> rating at T<sub>A</sub> = 100 °C, and the part's own continuous I<sub>D</sub> in free
air (**5–6 A**) is **below the 7.0 A night load** — so one of these cannot carry the feed even
before the back-to-back pairing doubles the loss.

#### One requirement I over-constrained, and it widens the search

I previously specified a **logic-level** FET. **That was wrong and it was costing options.**
The LTC4380's ΔV<sub>GATE</sub> (GATE − OUT) is specified **10 V min / 11.5 V typ / 14 V max**
for 8 V ≤ V<sub>CC</sub> ≤ 30 V. So the controller delivers a full **10–14 V** of gate drive and
**the pass FETs do not need to be logic-level at all** — they need a V<sub>GS</sub> rating of
**≥ 20 V** to survive it, and their R<sub>DS(on)</sub> is read from the **V<sub>GS</sub> = 10 V**
column. Dropping the logic-level constraint opens up standard-threshold 60 V parts, which reach
far lower R<sub>DS(on)</sub> for the same die area.

*(For this part the distinction is academic — 31 mΩ at 10 V, 42 mΩ at 4.5 V, both far over —
but for the next candidate it matters.)*

#### A dual in one package is probably not obtainable at this resistance

The dual SO8FL is the *right shape* and is why this part was picked. But a 5×6 dual gives each
die roughly **half** the package, so a dual at 3–5 mΩ per side is unlikely to exist. **Expect to
use two separate single FETs**, each in its own 5×6 (SO8FL / PowerPAK) — which also lets each
one have its own thermal path to the plate, worth having given what the next section says.

#### What Figure 11 establishes about the route itself — and it is not part-specific

The clamp condition needs **7 A at V<sub>DS</sub> ≈ 11.9 V = 83 W**. This part's **entire dc
package rating is 23 W** at T<sub>mb</sub> = 25 °C — and 23 W is a generous figure for a 5×6.
**So sustained linear clamping is impossible for any FET of this class, by a factor of ~3.6.**

That is not a defect in this candidate; it is a property of route C. **The LTC4380's overvoltage
clamp can only ever be a brief ride-through followed by shut-off**, which is exactly what the
TMR stress multiplier is built to do. The behavioural consequence has to be accepted explicitly:
**during a sustained input overvoltage the lights go out and the part auto-retries**, rather than
riding through dimmed.

**Worth asking before accepting that:** the Experia's 12 V rail is **DC-DC fed** (§6 notes
"there is no crank dip to ride out on an EV"). A DC-DC fed rail has **no alternator load dump
either** — so the overvoltage half of the surge stopper may be guarding a threat this vehicle
does not have, and §4.3's TVS may be sized for the same phantom. **That does not change the
choice** — the LTC4380 is being selected for its reverse-blocking and overcurrent, which are
real requirements — but it means the clamp behaviour is unlikely ever to be exercised, which
makes the shut-off consequence much easier to accept.

### Route C open items 2 and 3 — CLOSED 2026-09-19, both from datasheets already held

**Item 2 — does a ~27 V clamped input break anything downstream? NO, with large margin.**

| Part | Rating | At 27 V | |
|---|---|---|---|
| **LM51571-Q1** boost | V<sub>SUPPLY</sub> **1.5–45 V** recommended; BIAS and SW **50 V** abs max | 60% of recommended max | **PASS** |
| **LM5164** buck | V<sub>IN</sub> **6–100 V**, 100 V abs max | 27% | **PASS** |

**Item 3 — the SMBJ24A's role. It gets easier, not harder, and that matters more than expected.**

Recall Correction 2: the clamp is **38.9 V at 10/1000 µs** but **50.6 V at the full 77.5 A
8/20 µs pulse**. With the LTC4380 clamping the input at ~27 V, **the surge stopper becomes the
primary limiter and the TVS becomes the backstop** — every downstream part's worst case improves.

### F6 — Correction 2's "Unaffected" paragraph is wrong, and the reason matters

**Found 2026-09-19 while closing item 3.** Correction 2 ends:

> *"**Unaffected:** the RGB MOSFETs' 40 V V<sub>DS</sub> (row 1a.1). They sit on the **+24 V boost
> output**, not on `VBAT`, so they do not see the TVS clamp. Row 1a.1's conditional wording …
> **states a dependency that does not exist**."*

**The dependency does exist.** Spec §6 documents it in terms, three sections earlier:

> *"a boost converter has a conduction path from input to output …, so the 24 V rail sits near
> 12 V when the boost is disabled."*

That path runs **`VBAT` → L3 → D4 → `+24V`** and is unconditional: whenever `VBAT` exceeds the
rail by a diode drop, **the +24 V rail follows `VBAT`.** During a TVS clamp event the rail is
therefore pulled to roughly the clamp voltage, less D4's V<sub>f</sub>.

**And the RGB FETs are low-side**, confirmed in `gen_outputs.py` Block B: drain → `RET_xx_c` →
the corner connector → the LED string → `+24V_xx`; source → 10 Ω shunt → GND. **With the FET off
there is no drop across the string, so V<sub>DS</sub> equals the rail voltage.** The doc's own
counter-argument — *"with the low-side switches off there is no return path, so no current
flows"* — is about **current**, and says nothing about the **voltage** the off-state FET stands
off. Those are different questions and only the second one is being asked here.

#### What it actually costs, with the part that is actually fitted

Correction 2 names the **PMV60ENEA (40 V)**. **That is no longer the selected part** — Q4–Q9 are
**NX5020UNBKS, 50 V dual N-channel SOT363** (`fpmap.py` line 163, `gen_outputs.py` Block B,
`NX5020UNBKS.pdf` Table 1). The 50 V part changes the verdict from fatal to marginal:

| Clamp case | Rail reaches | vs **NX5020UNBKS, 50 V** | vs the **PMV60ENEA, 40 V** named in the doc |
|---|---|---|---|
| 10/1000 µs, 38.9 V | ~38.4 V | **77%** — fine | 96% — no margin |
| **8/20 µs at full I<sub>PP</sub>, 50.6 V** | ~50.1 V | **~100% — zero margin** | **125% — destroyed** |
| **With the LTC4380 clamping at 27 V** | **~26.5 V** | **53% — comfortable** | 66% |

**So the part substitution to the NX5020UNBKS accidentally rescued this**, and the write-up that
declared it a non-issue did so for a reason that was never true. Same mitigation as Correction 2's
other three items applies — a real transient reaches this board through a fuse and the π filter,
so 77.5 A and therefore 50.6 V is a pessimistic worst case.

**This is a third independent argument for route C**, and it was not visible when the route was
chosen on thermals: **the LTC4380 caps the +24 V rail at ~26.5 V**, taking the RGB FETs from
~100% of V<sub>DS</sub> to 53% in the one case that currently has no margin at all.

#### Two smaller things found alongside

1. **Spec §6's mechanism is stale prose.** It attributes the pass-through to *"the high-side
   FET's body diode"*, but the LM51571-Q1 is **non-synchronous** — the plan's own corrections
   table records this — so the path is through **D4**, the external boost diode. **The effect is
   identical and nothing downstream changes**; only the explanation is wrong.
2. **Row 1a.1 should be re-opened** against the NX5020UNBKS rather than left closed against a
   PMV60ENEA that is no longer fitted.

### Pass FET SELECTED 2026-09-19: **Infineon IPT008N06NM5LF** — OptiMOS 5 **LinearFET**, 60 V

`infineon_ipt008n06nm5lf_datasheet_en.pdf`, Rev. 2.1, 2022-09-19. **This is a part built for
exactly this job** — its feature list opens with *"Ideal for hot-swap and e-fuse applications"* and
*"Wide safe operating area SOA"*, and it is branded **LinearFET**, Infineon's line for devices that
must operate in the linear region. The gating check that rejected the NVMFD5877NL is the thing this
part is designed around.

| # | Requirement | IPT008N06NM5LF | |
|---|---|---|---|
| V<sub>DSS</sub> | 60 V | **60 V** | **PASS** |
| **R<sub>DS(on)</sub> @ V<sub>GS</sub> = 10 V** | **≤ 5 mΩ** | **0.67 mΩ typ / 0.8 mΩ max** (I<sub>D</sub> = 150 A) | **PASS — by 6×** |
| V<sub>GS</sub> rating | ≥ 20 V | **±20 V** | **PASS** (6 V over the LTC4380's 14 V max drive) |
| Threshold | standard fine | *"N-channel, normal level"* | **PASS** — and confirms the logic-level constraint was wrong to impose |
| I<sub>D</sub>, θ<sub>JA</sub>-referenced | ≥ 10 A hot | **48 A** at T<sub>A</sub> = 25 °C, R<sub>thJA</sub> = 40 °C/W | **PASS** (the NVMFD5877NL gave 5–6 A here and failed) |
| **FBSOA with dc and 10 ms lines** | required | **Diagram 3** — 1 µs, 10 µs, 100 µs, 1 ms, **10 ms** and **DC** | **PASS** |
| **SOA at V<sub>DS</sub> 12 V, 10 ms** | **≥ 7 A** | **~50 A** read off Diagram 3 | **PASS — ~7× margin** |
| R<sub>thJC</sub> | — | **0.45 °C/W** | excellent |
| **AEC-Q101** | preferred | **"Fully qualified according to JEDEC for Industrial Applications"** | **MISS — see below** |
| Package | 5×6 preferred | **PG-HSOF-8 (TOLL), ~9.9 × 10.5 mm** | larger, see below |

#### What it does to §9.4 — route C now *reduces* the board's dissipation

Two in series at the **0.8 mΩ max**, derated ~1.5× to 125 °C (≈ 1.2 mΩ each):

| | R | Loss at 7.0 A |
|---|---|---|
| Pass pair, both FETs, hot | 2.4 mΩ | **0.12 W** |
| R<sub>SNS</sub> (5.6 mΩ, for a 9 A limit) | 5.6 mΩ | **0.27 W** |
| **Route C total** | **8.0 mΩ** | **0.39 W** |
| *What it replaces — Q1, SQJ461EP* | *16 mΩ* | *0.78 W* |

| | Night total | Rise at 150 cm² | Internal at 40 °C | |
|---|---|---|---|---|
| Board today, **no** overcurrent protection | 2.70 W | 23 K | 63 °C | |
| TPS1686 bolted in front of Q1 | 3.47 W | 30 K | 70 °C | misses |
| **Route C as now specified** | **2.31 W** | **19.7 K** | **~60 °C** | **meets, and beats today by 3 K** |

**The board ends up cooler than it is now while gaining protection it does not currently have.**

> **The sense resistor is now the dominant term** — 0.27 W of the 0.39 W, **69%**. The FETs have
> become negligible. Task 8 must give R<sub>SNS</sub> its own copper area and a Kelvin connection;
> it is no longer a detail that can ride along with the pass devices, and it is **not** on the
> heat-spreader plate.

#### Two things to weigh, neither of them a blocker

**1. It is not AEC-Q101.** The datasheet says *"Fully qualified according to JEDEC for Industrial
Applications"* — no automotive qualification claimed. Every other active part chosen for this feed
path is automotive-grade (Q1 was, U3 is `-Q1`, U9 is a PROFET). **This is the owner's call**: it is
a personal vehicle rather than a production build, the part is otherwise ideal, and the LinearFET
line exists precisely for e-fuse duty. **Worth one check before ordering** — Infineon does publish
automotive OptiMOS LinearFETs, and if one exists near 60 V / ≤ 5 mΩ it removes the question at
probably no cost in performance. **Recorded, not decided.**

**2. The package is large.** PG-HSOF-8 (TOLL) is **~9.9 × 10.5 mm ≈ 104 mm² each**, so the pair is
**~210 mm²** against the ~30 mm² PowerPAK SO-8 that Q1 vacates — a net **~180 mm²** of board. On a
100 × 80 mm board that is ~2.3%, and after L2 these become the largest parts on the board. **Flag
for Task 8 placement, not an objection** — the thermal group has just got much smaller in watts, so
there is room in the budget even if not in area.

#### One refinement that makes the SOA margin better still

The two FETs sit **back-to-back with common source and both gates on the LTC4380's single GATE
pin**, so they see the same V<sub>GS</sub> and carry the same current. Two matched devices under
those conditions should **share the clamp voltage roughly equally — about 6 V each rather than
11.9 V across one**, which would halve the per-device linear-mode stress.

**The verdict above does not rely on that**, and should not: the ~50 A at the full 12 V is read as
if a single device took all of it, and it still passes with ~7× margin. Treat the sharing as
headroom, not as part of the calculation.

> **One caveat on how Diagram 3 is specified.** It is drawn at **T<sub>C</sub> = 25 °C**. At a
> realistic ~65 °C case the curves derate by roughly (150−65)/(150−25) = **0.68**, so the 10 ms
> line at 12 V falls to **~34 A** — still ~5× what is needed. **The DC line, however, lands near
> 5.8 A derated, below the 7 A clamp condition** — so *continuous* clamping is not supported and
> must not be relied on. That is exactly what the LTC4380's TMR stress multiplier exists to
> prevent, and §4.1's accepted behaviour is already "ride through briefly, then shut off and
> auto-retry."

### Still needed

*(Superseded — the FET is selected. The original requirement follows for traceability.)*

**Two 60 V N-channel MOSFETs**, to this spec — the requirement corrected per the gate-drive
finding above:

| | Requirement | Why |
|---|---|---|
| V<sub>DSS</sub> | **60 V** | Against Correction 2's **50.6 V** worst-case 8/20 µs clamp, not the 38.9 V 10/1000 µs figure — 60 V leaves 9.4 V, the same margin Q1 has |
| **R<sub>DS(on)</sub>** | **≤ 5 mΩ at V<sub>GS</sub> = 10 V, 25 °C** | R rises ~40% at 125 °C; 5 mΩ cold lands ~7 mΩ hot, inside the 7.5 mΩ ceiling |
| V<sub>GS</sub> rating | **≥ 20 V** | LTC4380 drives GATE 10–14 V above OUT |
| Threshold | **standard-level is fine** | — not logic-level; that constraint is withdrawn |
| I<sub>D</sub> continuous | **≥ 10 A at T<sub>A</sub> = 85 °C**, θ<sub>JA</sub>-referenced | must carry 7.0 A inside a 65 °C box, not at T<sub>mb</sub> = 25 °C |
| **FBSOA curve** | **published, with dc and 10 ms lines** | the gating check; Figure 11 of `NVMFD5877NL-D.PDF` is the right format |
| Qualification | AEC-Q101 | |
| Package | 5×6 SO8FL / PowerPAK, single | a dual at this resistance is unlikely to exist |

Plus items 2 and 3 above (boost at 27 V; the SMBJ24A's role). **No FET is selected and none will
be invented here.**

**Until then F1 stays in `fpmap.BLOCKED`.**

## Sleep budget roll-up (spec 8.2: target < 200 uA, ceiling 500 uA)

| Contributor | Datasheet value | Source |
|---|---|---|
| ESP32 deep sleep + EXT0 RTC_PERIPH domain | **10 uA** | Espressif "ESP32 Series Datasheet" v5.3, Table 4-2 "Power Consumption by Power Modes", row "Deep-sleep — RTC timer + RTC memory — 10 uA" (fetched 2026-09-12). The datasheet does not break "RTC_PERIPH domain for EXT0 wake" out as a separate incremental line from this baseline — RTC memory + RTC timer retention is part of the same RTC power domain that EXT0/RTC_GPIO wake depends on, so the two rollup rows are combined into this single verified figure rather than inventing a split that isn't in the source. (For contrast, the datasheet's next tier up, "Deep-sleep — ULP coprocessor powered up — 150 uA", is not needed for EXT0 alone and was not used here.) A human should still check the ESP32 Technical Reference Manual's more granular power-domain table if a tighter figure specific to "RTC_PERIPH with GPIO wake, ULP off" is wanted. |
| CAN transceiver standby | **19 uA max** | This file, row 5.3 — NXP TJA1042T/3, Table 7 p.10: ICC (Standby) max 5 uA + IIO (Standby) max 14 uA = 19 uA max, condition VTXD = VIO (firmware must hold TXD/STB high through sleep). |
| Buck quiescent - **3.3 V rail only** | **10.5 uA typ / 25 uA max** | This file, rows 4.1 and 4b.1 — TI LM5164 (SNVSAU4D), IQ-SLEEP1 10.5 uA typ / 25 uA max **per instance**; **only ONE instance counts in sleep**: the 5 V rail is **enable-gated off** (spec 6, project review I10 - the TJA1042's low-power receiver runs on VIO alone and detects bus activity with VIO as its only supply, so VCC is not needed for wake). An earlier revision counted two always-on instances. |
| **Boost shutdown (LM51571-Q1)** | **<= 2.6 uA** | This file, row 3.5 - datasheet p.1 "Low shutdown current (IQ <= 2.6 uA)". **Was 9/17 uA with the LM5122-Q1**; the part swap saves ~14 uA. |
| ~~Boost UVLO divider~~ **REMOVED** | **0 uA** | **Deleted 2026-09-13:** `EN_UVLO_SYNC` is now driven directly from the GPIO with no divider (see above), so this contributor no longer exists. |
| PROFET standby | **0.6 uA max** | This file, row 2.7 — Infineon BTS7008-2EPA, Table 1 p.2: IVS(SLEEP)_85 max 0.6 uA (one device required). |
| Low-side switches standby (12x PMV60ENEA leakage) | **<= 12 uA max (updated, fix round 1)** | This file, row 1a.8 — Nexperia PMV60ENEA Table 7: "IDSS drain leakage current — VDS = 40 V; VGS = 0 V; Tj = 25 degC — Max 1 uA." Bounded above by this 40 V figure for our lower 24 V operating point (leakage increases monotonically with reverse bias, so 24 V leakage <= the 40 V figure). 12 channels x 1 uA max = **12 uA max**. This replaces the previous IRLZ44N-based ~300 uA pessimistic bound now that the MOSFET recommendation has reverted to the SOT-23 PMV60ENEA (fix round 1, Finding 1/2) — the sleep-budget blowout was a direct symptom of the wrong package/part, not an inherent property of this design. |
| P-FET gate + divider leakage | **UNVERIFIED — depends on a resistor value not yet chosen** | This file, row 6.1 — Vishay SQJ415EP gate leakage (IGSS) itself is negligible (max +/-100 nA per the datasheet), but the P-FET's gate resistor + Zener clamp network (spec 4.2) has a divider value that is a Task 3/4 schematic decision, not yet made. A divider sized for >= 1 MOhm total resistance would add <= 24 uA at 24 V; this is a design target to carry into Task 3/4, not a verified figure. |
| **SUPERSEDED - known contributors, old basis** | ~~62.6 uA typ / 92.6 uA max~~ | Sum of ESP32+EXT0 (10) + CAN (19) + buck x2 (21 typ / 50 max) + PROFET (0.6) + RGB-FET leakage (12 max, itself a valid upper bound) = 62.6 uA typ / 92.6 uA max. |
| **3.3 V buck feedback divider (>= 500 kOhm)** | **~6.6 uA** | The LM5164's quoted IQ does NOT include the external FB divider; at a conventional 275 kOhm it would be ~12 uA. The 5 V rail's divider does not count - that rail is gated off in sleep. |
| **REVISED TOTAL 2026-09-13** | **~85 uA typ / ~100 uA max** | ESP32+EXT0 (10) + CAN (19) + buck x1 (10.5 typ / 25 max) + PROFET (0.6) + RGB-FET leakage (12) + P-FET gate network (24) + **boost shutdown (2.6)** + **buck FB divider (6.6)**. Down from 99-122 uA: the LM51571-Q1 saves ~14 uA on shutdown current and dropping the UVLO divider saves another ~14 uA. |

**Verdict, REVISED 2026-09-12 after the project review.** The earlier claim of
"63-117 uA ... confirmed PASS" was **wrong**: it omitted the boost controller
entirely, excused that omission with a false statement about the P-FET, and never
accounted for the UVLO divider, whose datasheet-example values alone draw
~207 uA. A board built to the old text would have drawn **~250-350 uA parked** -
under the 500 uA hard ceiling, so it would have passed as "working" while running
at 2-3x the predicted drain, and Stage 3 bring-up would have been chased as a
mystery.

**Revised total: ~99 uA typ / ~122 uA max.** That does meet the 200 uA target,
but only **conditionally**, and both conditions are schematic decisions that must
be honoured in Task 3/4 rather than assumed:

1. ~~The boost UVLO divider must be >= 1 MOhm~~ **CONDITION REMOVED 2026-09-13** - there is no
   divider; `EN_UVLO_SYNC` is driven straight from the GPIO.
2. **The P-FET gate/Zener network must be >= 1 MOhm** (row 6.1) - still a design
   target, not a chosen value. **This is now the only remaining condition.**
3. The 3.3 V buck's feedback divider must be **>= 500 kOhm** (new, see the roll-up).

Gating the 5 V rail (I10) recovered a further 10-25 uA and is what gives the
revised figure its margin.

---

*Superseded text from fix round 1, retained for traceability:* with the MOSFET reverted to the SOT-23
PMV60ENEA, the sleep budget resolves cleanly. **Total is approximately
63-117 uA**, comfortably under the **200 uA target** with margin to spare,
even before the one remaining open item (the P-FET gate-divider resistor
value, a normal Task 3/4 sizing job easily kept under ~24 uA by design) is
finalized. The ~405 uA pessimistic figure from the previous pass is now
**withdrawn** — it was a direct symptom of the withdrawn IRLZ44N/TO-220
selection (Finding 1), not a real property of this design. This is now a
**confirmed PASS against both the 200 uA target and the 500 uA ceiling**,
modulo the one small, bounded, non-blocking open item noted above.

## Final BOM decision

| Function | Manufacturer part number | Package | Unit price | Stock |
|---|---|---|---|---|
| RGB channel low-side FET (x12) | Nexperia **PMV60ENEA**, primary. **PMV30ENEA verified as a second-source part number this pass (electrically qualified, see 1a candidate screening) — but it does NOT relieve the stock shortage below.** | SOT23 (TO-236AB), both part numbers | $0.54 (qty 1) / $0.102 (qty 9,000) — Digi-Key, live fetch 2026-09-12, PMV60ENEAR | **Digi-Key PMV60ENEAR: 0, "3,000 expected 18-Jan-2027," 30-week mfr lead time (live fetch 2026-09-12). PMV30ENEAR: also 0 at Digi-Key (30-wk backorder) and Mouser (notify-me only) — same shortage, not an alternate. TTI ~9,000 units for PMV60ENEA (search-summary sourced, still not independently confirmed).** UNVERIFIED, see row 1a.6 — human must check TTI/LCSC/Arrow directly before assuming stock exists |
| RGB channel sense resistor (x12) — **VALUE CHANGED 1 ohm -> 10 ohm (2026-09-13)** | **10 ohm, 1%, 0805 or 1206** — the 2512/1 W part is no longer needed | 0805/1206 | ~$0.10 | **TO SELECT** — a 1% 10 ohm thin-film is a commodity; the previous 1 ohm RC2512FK-071RL is superseded |
| 16-channel analog mux | Analog Devices **ADG706BRUZ** | 28-TSSOP | $9.73 (qty 1) / $5.85 (qty 1000) (Digi-Key, live page fetch 2026-09-12) | 5,789 (Digi-Key, live page fetch); Active, 21-week manufacturer lead time |
| Dual smart high-side switch (Denali) — **conditional PASS: row 2.6 passes at 25 degC typ but FAILS at the 150 degC max (0.349 W > 0.25 W). Acceptable given spec 2.4 (Denali off in daytime), but the condition must be carried.** | Infineon **BTS7008-2EPA** (order as BTS70082EPAXUMA1) | PG-TSDSO-14 | $2.30 (qty 1) / $1.17 (qty 3000) | 6,947 (Digi-Key, live page fetch) |
| Synchronous boost controller | TI **LM5122QMHX/NOPB** | 20-HTSSOP | $6.21 (qty 1) / $3.62 (qty 1000) | 594 (Digi-Key, live page fetch) |
| Low-quiescent buck, 3.3 V rail | TI **LM5164DDAT** | 8-PowerSOIC (HSOIC-PowerPAD) | $5.37 (qty 1) / $3.43 (qty 100) | 7,056 (Digi-Key, live page fetch); 16-week lead time noted on the page |
| 5 V regulator (transceiver rail) | TI **LM5164DDAT** (same part, second instance, different feedback divider) | 8-PowerSOIC | (same as above) | (same as above) |
| CAN transceiver | NXP **TJA1042T/3** (order as TJA1042T/3,118) | SO8 | $1.67 (qty 1) / $0.864 (qty 1000) (search-summary sourced) | 966 (search-summary sourced) — part selection itself verified in Section 5, out of this pass's scope |
| P-FET (front-end protection) | Vishay Siliconix **SQJ415EP-T1_GE3** | PowerPAK SO-8L | $1.63 (qty 1) / $0.43 (bulk) (Digi-Key, live page fetch 2026-09-12) | 19,148 (Digi-Key, live page fetch); Active, 26-week manufacturer lead time |
| TVS (front-end clamp) | **SMBJ24A** — **row 6.2 CLOSED 2026-09-18, verified from `smbj.pdf`** (see Correction 2) | DO-214AA (SMB) | $0.50 (qty 1, distributor-sourced) | 32,003 (distributor-sourced) — see row 6.2: **the two files this repo ships as "TVS" datasheets are not SMBJ24A electrical datasheets** (one is an unrelated Diodes Inc. wafer-fab PCN, the other an unrelated Powerex SCR/diode module datasheet) and a primary manufacturer PDF has now failed to open on **9 separate attempts** across two sessions (Bourns and Littelfuse both 403, Mouser and ST both timeout, plus 5 earlier failures). Distributor-corroborated figures (24 V standoff / 26.7 V min breakdown / 38.9 V clamp @ 15.4-15.5 A / 600 W) are consistent everywhere they're checked and would PASS the criteria on their face — a human must obtain a genuine PDF by a non-automated channel (browser download) and confirm before ordering |
| PTC (x4, one per RGB string) | Littelfuse **1206L050/24WR** | 1206 (3216 metric) | $1.88 (qty 1) / $0.841 (qty 1000) | 24,602 (Digi-Key). **Row 6.3 now PASSES** — the real 0.08 A load against 0.31 A hold at 65 degC is a 3.9x margin; the family-wide FAIL applied only to the superseded 0.42 A load |
| Schottky OR pair - **populate ONE only** (single feed); the second is a DNP footprint (x2 positions) | Nexperia **PMEG4010ER,115** | SOD123W | ~$0.42 (qty 1, search-summary sourced) | not confirmed this session |
| Boost inductor | Coilcraft **XAL7070-682ME** (order as XAL7070-682MEC) | 7x7x3 mm shielded molded | not confirmed this session | not confirmed this session (a distinct but related part number, XAL7030-682MEC, was seen in search results — verify the exact 7070 vs 7030 case size before ordering) |
| **Boost converter** | TI **LM51571-Q1** (LM51571QRTERQ1) | WQFN-16, 3x3 mm | — | **SELECTED 2026-09-13**, verified from the local datasheet. Integrated 50 V / 4.33 A switch, shutdown IQ <= 2.6 uA, dual random spread spectrum, AEC-Q100 grade 1. Symbol + footprint in the project libraries |
| **Boost rectifier** (non-synchronous topology) | **TO SELECT** — Schottky, Vr >= 40 V, If >= 1 A, Vf <= 0.5 V at 320 mA | SMA/SMB class | — | See row 3.7 |
| ~~Boost external FETs (x2)~~ | **NOT REQUIRED** — the LM51571-Q1 integrates the switch (row 3.6 void) | — | — | — |

**P-FET — resolved, fix round 1 Finding 3.** With Row 6.1's RDS(on) ceiling
relaxed to <= 20 mOhm and the VGS rating judged with the spec-4.2 Zener gate
clamp in circuit (so the gate never sees the full rail), Vishay SQJ415EP
passes cleanly — see row 6.1 for the full readout. Under the **single feed** it
dissipates 0.30 W in daytime (3.9 A) and **1.22 W at night (7.8 A)** at the
20 mOhm ceiling, well inside the part 45 W package rating, though the junction
rise is ~85 degC at RthJA rather than the ~43 degC quoted for the superseded
dual-feed case — acceptable because the device is gap-padded to the finned plate.

**Mux — resolved, fix round 1 Finding 5.** ADG706BRUZ is confirmed the right
shape directly from its own primary datasheet (28-lead TSSOP, single 16:1,
4 address lines, real 3 V table — see Section 1c) and independently
corroborated by its Digi-Key listing ("IC MUX 16:1 4.5OHM 28TSSOP," single
circuit, matching the ordering-guide part number ADG706BRU exactly). No
open pinout question remains for this part.

**Sourcing note on this table:** rows marked "search-summary sourced" reflect
WebSearch's own aggregated answer text rather than a directly opened
distributor page, because live WebFetch attempts to the distributor page
either failed or were not attempted a second time within the effort cap for
that specific lookup. This is weaker evidence than the "Digi-Key, live page
fetch" rows and should be re-confirmed by a human before committing to
final quantities/pricing for a board order.

## Appendix: superseded Section 1 — octal smart low-side switches (FAILED)

Preserved as the evidence record for why the RGB output stage was redesigned
(see Section 1 above). Row 1.1 (open-load detection at 0.14 A, ON-state) failed
for every candidate checked, which is the reason the design moved to discrete
MOSFETs + shunt + mux.

## 1. Octal smart low-side switch (2 required) — RGB channels
Candidates: ST VNI8200XP, Infineon TLE8110ED / TLE8108EM, NXP MC33996

Rows below are evaluated against **Infineon TLE8110ED** (Data Sheet Rev. 1.0,
2018-03-07 / Rev. 1.1, 2021-04-30 — same content for every parameter cited),
because it is the only candidate that provides a per-channel direct PWM input
pin (row 1.5). The other candidates were screened first — see
"Candidate screening" below the table.

| # | Required | Actual | Verdict |
|---|---|---|---|
| 1.1 | **GO/NO-GO:** open-load detection resolves a **0.14 A** load, and works in the ON state (not only OFF) | Open load is an **OFF-state-only** diagnosis. Diagnosis register field DRA/DRB, §12.3.2.1 p.64: `DRn[1]x/DRn[0]x = 01` is defined verbatim as "**Open Load in OFF-Mode**"; the ON-state code is `10` = "Over Load, Shorted Load, Over temperature **in ON-Mode**". §12.3.6 p.71 (DEVS.DCCx) confirms: "OFF-State Diagnosis (Detection of open load and short to GND) of CHx is switched OFF. **ON state diagnosis (over current and over temperature detection)** is still active." Mechanism is a VDS comparator, not a load-current comparator: Table 8 §8.2 p.29 — "Open load detection threshold voltage **VDSol 2.00 / 2.60 / 3.20 V**" (P_8.2.1) and "Output pull-down diagnosis current per channel **IDpd 50 / 90 / 150 mA** at VDS = 13.5 V" (P_8.2.2). No load-current detection threshold is specified anywhere in the datasheet, so "resolves a 0.14 A load" is **not a specified parameter** for this part. | **FAIL** — ON-state open-load detection does not exist; the 0.14 A resolution figure is unspecified (VDS-threshold method, OFF state only). See the go/no-go note below the table. |
| 1.2 | Output voltage rating >= 40 V | Abs Max Table 2 p.11: "Continuous Drain Source Voltage **VDSn −0.3 … 45 V**". Table 7 §7.3 p.21: "Output Clamping Voltage, Channel 1 to 10 **VDScl 45 / 55 / 60 V**" (P_7.3.10). Abs-max short-circuit entry p.11: "maximum Voltage for short circuit VDSn 24 V, one event on one channel". | **PASS** — 45 V continuous rating, 45 V min clamp, vs 40 V required (24 V rail + transient headroom). |
| 1.3 | Continuous current per channel >= 0.3 A | §7.1 p.19: "Channel 1 to 4 … nominal current requirement of **1.5 A**", "Channel 5 to 6 … nominal current requirement of **1.7 A**", "Channel 7 to 10 … nominal current requirement of **0.75 A**". RDSon specified at IDnom = 1.5 A / 1.7 A / 0.75 A respectively (Table 7 p.21). | **PASS** — lowest channel group is 0.75 A, vs 0.3 A required (5.4x margin over the 0.14 A load). |
| 1.4 | >= 6 channels per package (2 packages cover 12) | **10 channels** per package. Datasheet title: "Smart Multichannel Low Side Switch with Parallel Control and SPI Interface"; §2 p.6: "The TLE8110ED is equipped with 10 parallel input pins that are routed to each output channel." Pin list §3.2 pp.7-8 shows P_IN1…P_IN10 and OUT1…OUT10. Package PG-DSO-36. | **PASS** — 2 packages give 20 channels for the 12 needed, and allow the 12 to be placed on the low-RDSon groups (see 1.9). |
| 1.5 | Parallel/direct PWM input mode exists, usable at 400 Hz | Feature list p.1: "**Direct Parallel PWM Control of all Channels**". §2 p.6: 10 parallel input pins routed to each output channel (PWM does **not** go over SPI). Table 7 p.21 Timing: "Output Switching Frequency **fOUTx max 20 kHz**" (P_7.3.11); turn-on tdON 5/10 us (P_7.3.12), turn-off tdOFF 5/10 us (P_7.3.13). | **PASS** — 400 Hz is 1/50 of the 20 kHz max; 10 us edges are 0.4% of the 2.5 ms period. Caveat (not a spec violation): §8.1 p.28 Application Hint — "It is recommended to avoid OFF periods of the channel shorter than td(max) (**220 us**) in order to ensure the filter time is expired and the correct diagnosis information is stored", i.e. OFF-state diagnostics need duty <= ~91% at 400 Hz. |
| 1.6 | SPI diagnostics: open load, short to battery, short to GND, overtemperature | Only **four** diagnosis codes exist in total (§8.1 p.27 table, and §12.3.2.1 p.64): `00` Short to Ground (OFF-mode), `01` Open Load (OFF-mode), `10` "**Over Load, Shorted Load, Over temperature** in ON-Mode", `11` No Fault. All four required conditions are *detected*, but short-to-battery (which on a low-side switch appears as overload) and overtemperature are **merged into the single code `10`** and cannot be told apart over SPI. Short-to-GND threshold: Table 8 p.29 "VDSsg 1.00 / 1.50 / 2.00 V" (P_8.2.5), "IDsg −150 / −100 / −50 mA" (P_8.2.6). Note also §8.1 p.27: "No priority scheme is implemented for the diagnosis detection, any new diagnosis entry will override the previous one." | **FAIL** — all four conditions are detected, but the 2-bit register cannot distinguish short-to-battery from overtemperature. If the firmware only needs "a fault on this channel, ON-state class" this is adequate; as written, the criterion is not met. |
| 1.7 | Daisy-chainable on one CS, or 2 CS available in spare GPIO | §2 p.6: "The SPI interface provides **daisy-chain capability** in order to assemble multiple devices in one SPI chain." Protocol detail §12.2.3.4 p.47 "Daisy-Chain and 2x8-bit protocol". | **PASS** — two packages daisy-chain on one CS; no second CS GPIO needed. |
| 1.8 | Standby current <= 20 uA total for both packages | Table 5 §5.2 pp.14-15, standby (EN de-asserted) rows: "Analogue Supply Current during Reset **IDDstb** (VEN < VENI) **typ 1 / max 5 uA** at Tj = 85 C; **typ 2 / max 15 uA** at Tj = 150 C" (P_5.2.10). "Digital Supply Current during Reset **ICCstb** (VRST > VRSTI) **typ 2 / max 5 uA** at Tj = 85 C; **typ 5 / max 15 uA** at Tj = 150 C" (P_5.2.3). Per package at 85 C: typ 3 uA, max 10 uA. **Two packages: typ 6 uA, max 20 uA at 85 C; max 60 uA at 150 C.** Separately, Table 7 p.21 "Output Leakage Current in standby mode **IDoff**" (P_7.3.7-9) is specified max **3 uA** (Ch 1-4), **6 uA** (Ch 5-6), **2 uA** (Ch 7-10) per channel at Tj = 85 C and 8 / 12 / 5 uA at Tj = 150 C — all at **VDS = 13.5 V**, not at the 24 V rail this design uses. | **FAIL** — typical is comfortable (6 uA) but the guaranteed worst case is exactly 20 uA at 85 C with **zero margin**, 60 uA at 150 C, before adding IDoff, which for 12 channels adds up to ~36 uA at 85 C. Worst-case total exceeds the 20 uA criterion. Datasheet note 1) on Table 5: the standby rows are "Parameter not subject to production test. Specified by design." |
| 1.9 | On-resistance, and resulting dissipation at 0.14 A x 12 channels <= 0.2 W | Table 7 §7.3 p.21: RDSon Ch 1-4 "typ **0.3 Ohm** at IDnom = 1.5 A, Tj = 25 C / typ 0.45, **max 0.6 Ohm** at Tj = 150 C" (P_7.3.1); Ch 5-6 "typ **0.25 Ohm** at 25 C / typ 0.35, **max 0.5 Ohm** at 150 C" (P_7.3.2/3); Ch 7-10 "typ **0.6 Ohm** at 25 C / typ 0.85, **max 1.2 Ohm** at 150 C". Worst-case hot dissipation at 0.14 A, 100% duty, using 6 channels per package from groups 1-6 (8x Ch1-4 + 4x Ch5-6): 8 x 0.14^2 x 0.6 + 4 x 0.14^2 x 0.5 = 94 mW + 39 mW = **133 mW**. | **PASS** — 0.133 W vs 0.2 W limit, at max RDSon and Tj = 150 C. **Conditional on channel assignment:** if the 12 channels used include group 7-10 (max 1.2 Ohm), 12 x 0.14^2 x 1.2 = **282 mW** and the criterion FAILS. Layout must place all 12 RGB channels on OUT1-OUT6 of each package. |
| 1.10 | In stock, multi-source or >= 12 month lead visibility | Single-source (Infineon only; no second-source equivalent exists for the parallel-PWM + SPI-diagnostics combination). LCSC product page C540057 (fetched 2026-09-11) shows package DSO-36 and "**Not available now**" with no stock quantity, price or lead time published. Infineon's own part page did not render lifecycle status or distributor stock to an automated fetch. Digi-Key / Mouser / Arrow stock and lead time were not obtained. | **UNVERIFIED** — needs a human to check Digi-Key, Mouser and Arrow for TLE8110EDXUMA1 stock, price and quoted lead time, and to pull Infineon's PCN/lifecycle status (Active vs NRND) from the authenticated Infineon part page. The one data point obtained (LCSC: not available) is a negative signal. |

### Go/no-go outcome for row 1.1

**Row 1.1 FAILS, and it fails for every candidate that was checked — this is not a
TLE8110ED-specific result.** Multichannel smart low-side switches in this class
implement open-load detection as an OFF-state VDS comparison against an internal
diagnostic pull-up/pull-down current source. ON-state open-load detection needs a
per-channel current sense, which none of the verified parts has. Per the task
rules no workaround is proposed here; the resolution (e.g. accepting OFF-phase
diagnostics inside the 400 Hz PWM cycle, or changing the diagnostics requirement)
is a design decision, not a part-selection one.

### Candidate screening

| Candidate | Outcome | Evidence |
|---|---|---|
| **Infineon TLE8110ED** | Best fit; fails 1.1, 1.6, 1.8 | Full datasheet verified — see table above. 10 ch, 45 V, per-channel parallel PWM inputs, SPI daisy-chain. Needs a **5 V analogue rail** (Table 5 p.15: "Analogue Supply Voltage VDD 4.5 … 5.5 V"); digital VCC may be 3.3 V ("Digital Supply Voltage VCC 3 … 5.5 V"). |
| **ST VNI8200XP** | **Not applicable** — wrong topology | ST datasheet title and product page: "Octal **high side** smart power solid state relay with serial/parallel selectable interface on chip". This is a high-side device and cannot serve as the low-side switch. (Also rated 10.5-36 V operating.) |
| **NXP MC33996** | Fails 1.1 and 1.5 | NXP product page (16-Output Switch with SPI Control) states diagnostics as "Output **ON short-to-VBAT** and **OFF short-to-ground/open** detection" — open load is OFF-state only (fails 1.1) — and PWM as "A Pulse-Width Modulation (PWM) control input may be used to pulse width modulate multiple outputs **at the same duty cycle**", i.e. one shared PWM pin, not 12 independent duty cycles (fails 1.5). Page also gives "Load supply voltage min. 0 V, max. 40 V", outputs "voltage clamped (50 V)", "Load current (IL) 0.35 A (Typ)", "current limited (0.9 A)", 16 channels. The full datasheet PDF could not be retrieved (nxp.com/docs blocks automated fetch; Digi-Key and Mouser mirrors returned HTTP 410), so its numeric open-load threshold was never read — recorded as unread, not estimated. |
| **Infineon TLE8108EM** | Not evaluated | Superseded by TLE8110ED in the same family; no datasheet was fetched, so nothing is asserted about it. |
| **Infineon TLE75008-ESD** | Checked as an alternative; fails 1.1 | Datasheet Rev. 1.10 2020-09-02 verified locally. Feature list p.1: "**Open Load detection at OFF state** using Output Status Monitor function"; §5 p.14: "Open Load at OFF state detection, a internal current source IOL can be activated via SPI"; Table §9.5 "Output diagnosis current IOL 70 / 85 / 100 uA at VDS = 3.3 V", "Open Load equivalent ROL 30 … 300 kOhm". Also a 12 V part ("SPIDER+ 12V") with only 2 direct input pins (IN0, IN1) — fails 1.5 as well. |


---

## Correction 2 — row 6.2 is closed, and the 8/20 µs clamp is not 38.9 V

**2026-09-18.** Row 6.2 sat **UNVERIFIED** across two sessions and **nine failed fetch attempts**,
with a note that "a human must obtain a genuine PDF by a non-automated channel." **They already had.**
`hardware/datasheets/smbj.pdf` is a **genuine Bourns SMBJ Transient Voltage Suppressor Diode Series
datasheet** (600 W, standoff 5–495 V, SMB/DO-214AA). It was sitting in the folder, unindexed in
`datasheets/README.md` and uncited by row 6.2, while the row said it did not exist.

*Lesson, and it is the same shape as the earlier SMBJ correction: **list the directory before
concluding a document is unobtainable.** The first correction was believing a file was a datasheet
without reading it. This one is believing a datasheet was absent without looking.*

### What it says

Reading it is not straightforward — `pdftotext -layout` **staggers the table's three column blocks
against each other**, so the numbers that land on a given part's row belong to other parts. The
alignment was pinned from the document itself rather than assumed: the V<sub>RWM</sub> column steps
through the standard series (5.0, 6.0, 6.5, … 24, 26, 28, …), and **V<sub>C</sub>/V<sub>BR(max)</sub>
holds at ≈ 1.31 across every row** only under a +2-line offset for the clamping block. Four rows were
checked independently under that offset.

> **SMBJ24A** — V<sub>RWM</sub> **24.0 V**, V<sub>BR</sub> **26.7–29.5 V** @ 1.0 mA,
> I<sub>R</sub> 1.0 µA, **V<sub>C</sub> 38.9 V @ I<sub>PP</sub> 15.5 A (10/1000 µs)**,
> **V<sub>C</sub> 50.6 V @ I<sub>PP</sub> 77.5 A (8/20 µs)**.

The 10/1000 µs figures match the distributor corroboration exactly. **Row 6.2 PASSES**: 24 V standoff,
38.9 V clamp under the 40 V criterion, 15.5 A against a 7.8 A feed, and V<sub>BR(min)</sub> 26.7 V is
above a 24 V double-battery jump so it will not conduct.

### The new fact — and it was never in any distributor summary

**The 8/20 µs clamping voltage is 50.6 V, not 38.9 V.** Every corroborating source quoted only the
10/1000 µs column. The criterion "clamping voltage < 40 V" is therefore **true for 10/1000 µs at
rated I<sub>PP</sub> and false for 8/20 µs at rated I<sub>PP</sub>.**

**This is a flag, not a failure.** 50.6 V is the clamp at the *full* 77.5 A 8/20 pulse; a transient
reaching this board passes a 10 A fuse and the π filter first, so the realistic pulse current — and
therefore the realistic clamp — is far lower. But three consequences should be checked before the
BOM freezes, and none of them were visible while only the 38.9 V figure was known:

1. **C3, the 220 µF electrolytic on `VBAT`, should be 63 V, not 50 V.** The schematic review (O1)
   called for "≥ 50 V" against a 38.9 V clamp. Against a 50.6 V worst case a 50 V part has **no
   margin at all**. **63 V is the correct call**, and it is the same footprint decision either way.
2. **The boost's 50 V transient limit is no longer clear of the clamp.** Row 3.1 passes the
   LM51571-Q1 on "input transient protection up to 50 V" against a "~39 V clamp". Worst-case 8/20 is
   **50.6 V** — at or just past that limit. Re-examine at the EMI/transient pre-scan (spec §10).
3. **Q1's headroom is better than the review credited, and the retired part was worse.** Against
   50.6 V the **SQJ461EP (60 V) keeps 9.4 V**, not the 21.1 V computed from 38.9 V — still a pass.
   The **SQJ415EP (40 V) would have been destroyed outright**, not merely run at 2.8% margin. Finding
   **F1** was more load-bearing than it looked when it was written.

**Unaffected:** the RGB MOSFETs' 40 V V<sub>DS</sub> (row 1a.1). They sit on the **+24 V boost
output**, not on `VBAT`, so they do not see the TVS clamp. Row 1a.1's conditional wording — "the TVS
clamp voltage (row 6.2) must settle below 40 V for this to hold" — **states a dependency that does
not exist** and should be read as referring to the boost's own output, not the input clamp.

---

## Parts selected 2026-09-18 from the six datasheets the owner supplied

Six files arrived (`ihlp-4040dz-01`, `Accu-L-Automotive`, `cmf_automotive_signal_act45b_en`,
`PESD2CANFD24U-T`, `PCA9685`, `esp32-wroom-32e_esp32-wroom-32ue_datasheet_en`). **Five are usable
and they close most of the F4/Task-8 blocking list. One is not usable.** Every figure below was read
from the PDF in `hardware/datasheets/`, not from a distributor page.

### L1 — input pi-filter inductor: **Vishay IHLP-4040DZ-01** — SELECTED

`ihlp-4040dz-01.pdf`, standard electrical specifications table. Package **10.16 x 10.16 mm,
4.0 mm max height**; KiCad ships the footprint as **`Inductor_SMD:L_Vishay_IHLP-4040`**.

| L0 | DCR typ | **DCR max** | Heat-rating current | **Isat** | Loss at 7.0 A (DCR max) |
|---|---|---|---|---|---|
| 1.5 µH | 5.30 mΩ | **5.80 mΩ** | 15.0 A | 27.5 A | **0.28 W** |
| 2.2 µH | 8.20 mΩ | **9.00 mΩ** | 12.0 A | 25.6 A | **0.44 W** |

**Recommendation: the 1.5 µH part.** F4 budgeted **L1 ≤ 8 mΩ**; 2.2 µH at 9.00 mΩ max **misses it by
12.5%**, 1.5 µH clears it with room. The filtering cost is negligible — with C3 = 220 µF the LC
corner moves from 7.2 kHz to **8.8 kHz**, still giving **≈ 66 dB at 400 kHz** against the 2.2 µH
part's ≈ 70 dB. Either is a vast improvement on the unselected 10 µH the sheet still carries, and
both have Isat ≥ 25 A against a 7.8 A worst case.

> **Two caveats.** (1) This is the **Commercial** series — the datasheet title is "IHLP Commercial
> Inductors, High Saturation Series" and **AEC-Q200 appears nowhere in it**. Every other magnetic
> chosen for this board is automotive-qualified; Vishay produce automotive-grade IHLP in the same
> package, and for a vehicle that variant should be ordered instead. (2) Operating range is
> **−55 to +125 °C**, comfortable against the 65 °C internal target.

### L2 — input common-mode choke — **CLOSED 2026-09-18**

**`Accu-L-Automotive.pdf` cannot be used for anything on this board.** It is a **thin-film
RF/microwave chip inductor** series (L0402/L0805, high-Q, for GPS, radar and matching networks):
values in **nanohenries** (0.56 nH upward), current ratings in **milliamps** (500–750 mA). It is
AEC-Q200 and it is an inductor, which is presumably why it was picked up, but it is three orders
of magnitude away from a 7 A power choke.

**L2 was then closed the same day by the Bourns PM3700-10-RC — see the section below.**

### L6 — CAN common-mode choke: **TDK ACT45B-510-2P-TL003** — SELECTED

`cmf_automotive_signal_act45b_en.pdf`. **AEC-Q200, −40 to +150 °C, application listed as CAN-BUS.**
Body **4.5 x 3.2 x 2.8 mm**, 4 pins.

| Part | Lcm @ 100 kHz | Stray L | DCR max | Rated current |
|---|---|---|---|---|
| ACT45B-110-2P | 11 µH | 0.05 µH | 0.6 Ω | 0.25 A |
| ACT45B-220-2P | 22 µH | 0.08 µH | 1.0 Ω | 0.2 A |
| **ACT45B-510-2P** | **51 µH** | 0.15 µH | **1.0 Ω** | **0.2 A** |
| ACT45B-101-2P | 100 µH | 0.20 µH | 2.0 Ω | 0.15 A |

**The 51 µH part matches L6's placeholder value exactly.** Note that `NEEDED.md` had suggested
*ACT45B-101-2P* — **that is the 100 µH part**; the suffix is the value code, and **-510 is 51 µH**.

> **The whole series shares ONE package, confirmed 2026-09-19.** The datasheet carries a single
> *SHAPE & DIMENSIONS* (**4.5 ± 0.2 × 3.2 ± 0.2 mm**) and a single *RECOMMENDED LAND PATTERN*
> covering -110, -220, -510 and -101 together. **So a 3D model or library file downloaded under a
> different suffix is geometrically the -510** and is safe to use — only the filename and the BOM
> line need to say `ACT45B-510-2P-TL003`. This is also why
> `hardware/footprints/mccan.pretty/TDK_ACT45B.kicad_mod` is named for the series rather than
> the variant, which is correct and should stay that way.

**Rated current is ample.** A CAN node drives ~33 mA into the 60 Ω differential load, ~70 mA worst
case — and **this node is listen-only by construction** (R23 is a DNP 0 Ω link), so it never
transmits at all. 1 Ω per winding in series with a 60 Ω bus is ~3%, normal for a CAN choke.

> **Footprint is NOT settled.** `Inductor_SMD:L_CommonModeChoke_Coilank_ACM4532` is the right size
> class (4.5 x 3.2 mm) and is the obvious candidate, but its pads sit at **±1.825 / ±1.125 mm,
> 1.15 x 1.55 mm**, while the ACT45B's recommended land pattern extracts as the ambiguous figures
> **1.6 / 3.4 / 3.2**. Those do not map onto each other without guessing. **Task 8 must compare the
> two drawings directly** — a mismatched land pattern on a 4-pin choke is a part that will not solder.

### D6 / D7 — CAN ESD: **Nexperia PESD2CANFD24U-T** — SELECTED, and the two parts become one

`PESD2CANFD24U-T.pdf`, 8 September 2020. **This is the single dual-line protector `NEEDED.md` asked
for**, so the schematic's **two placeholder discretes collapse into one 3-pin device.**

| Parameter | Value |
|---|---|
| Package | **SOT23 (TO-236AB)**, 3 terminals, 2.9 x 1.3 x 1 mm — KiCad ships `Package_TO_SOT_SMD:SOT-23` |
| Pinning | **1 = K1, 2 = K2, 3 = CC (common)** → CANH, CANL, GND |
| VRWM | **24 V** — matches the placeholder |
| VCL | **33 V typ / 43 V max at IPP = 1 A**, 8/20 µs |
| IPPM | 1.9 A (8/20 µs) |
| ESD | **15 kV** IEC 61000-4-2 and ISO 10605 |
| Cd | **3.5 pF** — low enough not to distort CAN edges |
| Qualification | **AEC-Q101**, Tj 175 °C |

> **This is a schematic change, not just a BOM entry.** `gen_mcu_can.py` currently places D6 and D7
> as two separate 2-pin parts. Replacing them with one 3-pin symbol changes the netlist and frees a
> designator. Do it before Task 8 assigns footprints, and re-run the ERC gate.

### U7 — PCA9685: all four open questions answered, **no defect found**

`PCA9685.pdf`, Rev. 4, 16 April 2015. Every one of the review's open questions resolves in the
schematic's favour:

| Question | Datasheet | Verdict |
|---|---|---|
| EXTCLK tied to GND when unused? | Pin-table **footnote [2]: "This pin must be grounded when this feature is not used."** | **Correct as built** (U7.25 → GND) |
| `~OE` pulled LOW? | §7.4: *"When a LOW level is applied to OE pin, all the LED outputs are enabled."* | **Correct as built** — R78 10 kΩ to GND. The Task 6 deviation was right; the plan's literal wording would have left the board dark |
| A0–A5 strapping | Six address pins, 64 addresses | All six to GND → **0x40**, the address the firmware already uses |
| Output ratings | **Totem-pole by default** (MODE2 OUTDRV reset value = 1), sink 25 mA / source 10 mA at 5 V, package limit 400 mA. **"Power on reset default state of LEDn output pins is LOW."** | Push-pull gate drive, outputs off at reset — as the design assumes |

**One new firmware-visible contract, from Table 12 and Figure 13.** For an **external N-type driver**
the datasheet's *optimum* configuration is **INVRT = 0, OUTDRV = 1** (footnote [3]), and in that
configuration **no external pull-up is required**. Both are the power-on defaults, so the correct
firmware action is *to leave MODE2 alone*. **Setting INVRT = 1 would invert all twelve RGB
channels — full brightness at 0% duty.** This belongs in the §12 firmware plan beside the ADC
attenuation contract (review O3).

**Part number should be `PCA9685PW/Q900`** — TSSOP28, SOT361-1, body width 4.4 mm, and **the only
AEC-Q100-compliant variant** in the ordering table. The schematic's Value field currently says just
"PCA9685". KiCad footprint: **`Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm`**. Tamb −40 to +85 °C.

### U5 — ESP32-WROOM-32E-N8: two open items closed

`esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf`, v1.8.

1. **The EN reset RC is now VERIFIED** — see the R22/C37 row above. Espressif's own recommendation is
   **R = 10 kΩ, C = 1 µF**, exactly what is fitted. This had been carried as UNVERIFIED since Task 5.
2. **The pin-table cross-check passes completely.** All 19 assignments in the Task 7 review table
   were re-checked against Figure 3 (Pin Layout) — pin 3 EN, 4 SENSOR_VP, 5 SENSOR_VN, 6 IO34,
   7 IO35, 8 IO32, 9 IO33, 10 IO25, 11 IO26, 12 IO27, 13 IO14, 16 IO13, 26 IO4, 27 IO16, 28 IO17,
   29 IO5, 30 IO18, 31 IO19, 33 IO21, 36 IO22, 37 IO23. **Every one matches.**
3. **The variant is orderable as specified**: ESP32-WROOM-32E-N8, **8 MB Quad SPI flash, no PSRAM**,
   **18.0 x 25.5 x 3.1 mm**, −40 to +85 °C. (The −40 ~ +105 °C parts are the **H** suffixes, not N8.)
   KiCad ships **`RF_Module:ESP32-WROOM-32E`**.
4. **The antenna keep-out dimensions are NOT in this datasheet.** It states only that the dotted zone
   is the keepout and defers to *ESP32 Hardware Design Guidelines > Positioning a Module on a Base
   Board*. **That document is still needed for Task 9.** The land-pattern figure does give the
   outline (18 x 25.5 mm, 1.27 mm pad pitch, thermal pad with vias), and Espressif publish a STEP
   model.

### L2 — input common-mode choke: **Bourns PM3700-10-RC** — SELECTED, and F4 closes

`bourns_pm3700_cm_choke.pdf`. The last electrical part on the blocking list.

**Reading the table needed the same care as the SMBJ one** — `pdftotext -layout` interleaves the
dimension drawing with the parametric table, so part numbers and data columns are staggered by two
rows. The ordinal alignment was pinned from an **invariant inside the document**: the part-marking
column is the EIA 3-digit inductance code, and it matches the inductance column **8 for 8**
(201 = 200 µH = 0.2 mH, 501 = 0.5 mH, … 203 = 20 mH). The Features line — *"Current rating up to
7 A"* — independently confirms that the 7.0 A entry belongs to the first, lowest-inductance part.

| Part | L min | Marking | **DCR max** | **Irms** | Leakage L typ | 20 dB range |
|---|---|---|---|---|---|---|
| **PM3700-10-RC** | **0.2 mH** | 201 | **0.008 Ω** | **7.0 A** | 1.6 µH | 5–55 MHz |
| PM3700-20-RC | 0.5 mH | 501 | 0.010 Ω | 6.0 A | 2.2 µH | 4–40 MHz |
| PM3700-30-RC | 0.75 mH | 751 | 0.012 Ω | 5.5 A | 2.9 µH | 1–20 MHz |
| PM3700-40-RC | 1.0 mH | 102 | 0.020 Ω | 4.0 A | 3.9 µH | — |
| PM3700-50-RC | 2.0 mH | 202 | 0.030 Ω | 3.5 A | — | 100 kHz–10 MHz |
| PM3700-60-RC | 5.0 mH | 502 | 0.070 Ω | 2.0 A | — | 50 kHz–5 MHz |
| PM3700-70-RC | 10 mH | 103 | 0.150 Ω | 1.5 A | — | 25 kHz–4 MHz |
| PM3700-80-RC | 20 mH | 203 | 0.250 Ω | 1.0 A | — | — |

**Only the -10 is usable.** Every other part in the series is rated below the 7.0 A night load.

#### F4's ceiling is met — by 0.9%

F4 required **L1 plus both windings of L2 ≤ 22 mΩ**:

| | DCR | Loss at 7.0 A |
|---|---|---|
| L1 — IHLP-4040DZ-01, **1.5 µH** | 5.80 mΩ max | 0.28 W |
| L2 — PM3700-10-RC, **both windings** | 2 × 8.0 = 16.0 mΩ | 0.78 W |
| **Total** | **21.80 mΩ** | **1.07 W** |

> **This retroactively makes the 1.5 µH L1 mandatory, not merely preferred.** With the 2.2 µH IHLP
> (9.00 mΩ max) the pair reaches **25.00 mΩ → 1.23 W**, which **breaks the 22 mΩ ceiling**. The two
> choices are coupled; they cannot be made independently.

**Night total becomes ~2.87 W**, against the **~2.9 W** F4 named as the most a 150 cm² flat plate
absorbs while still meeting the 65 °C internal target at 40 °C ambient. **F4 is closed — and it is
closed with essentially no margin.** Any later part substitution in the feed path has to be
re-checked against this sum.

#### Four things to carry forward

1. **Irms 7.0 A is exactly the night load — zero current margin**, and the datasheet notes a
   **35 °C typical temperature rise at Irms**. The choke is both at its rating and a ~0.78 W heat
   source inside the enclosure. It should sit against the heat-spreader plate, not in still air.
2. **Flash-to-pass draws 7.8 A, above the 7.0 A rating.** Irms is a thermal rating and flash-to-pass
   is momentary, so this is acceptable — but it should be stated rather than discovered.
3. **It is a large part: 21.6 × 17.78 × 11.5 mm max.** This is the component that drives the board
   outline, and its **11.5 mm height** is the tallest thing on the board after the connectors — it
   constrains the enclosure lid clearance (§9). Task 8 should place it before anything else.
4. **Not AEC-Q200.** As with the IHLP, the datasheet carries no automotive qualification — Bourns'
   legal text explicitly says automotive-grade parts are identified in a separate guide. Operating
   range is −55 to +125 °C, dielectric strength 500 Vrms between windings.

**A small bonus:** the leakage inductance of 1.6 µH typ is differential-mode, in series with the
feed. It adds to L1's 1.5 µH, so the π filter sees roughly **3.1 µH** of differential inductance
rather than 1.5 µH — the corner lands nearer 6 kHz than 8.8 kHz, slightly better than the L1-only
estimate.

> **No KiCad footprint exists.** The library has `L_CommonModeChoke_Bourns_SRF1260`, which is a
> different and much smaller part. **Task 8 must draw the PM3700 land pattern** from the datasheet's
> Recommended Pad Layout (4 pads, 3.18 mm, on a 21.59 × 17.78 mm body).

#### The alternative: Coilcraft CG3885-AL — more current, **no extra DCR headroom**

`sm_pl_filter.pdf` (Coilcraft Document 1194P, "SMT Common Mode Chokes for power line applications")
was supplied specifically in case the PM3700 left no headroom. It is worth having, but **it does not
relieve the constraint that was tight.**

Fifteen parts; **only one meets the 7.0 A night load**, and it is also the lowest-DCR part in the
catalogue. Read from its own detail page (p.16), not the staggered summary table:

> **CG3885-AL** — L 0.47 mH nom / **0.30 mH min per winding**, **Irms 10.0 A**, **DCR 8.0 mΩ max**,
> isolation **1000 Vrms**. Footnote 4: *"DCR is specified per winding."* Footnote 3: Irms is
> *"current per winding that causes a 40 °C rise from 25 °C ambient … for reference only and does
> not represent absolute maximum ratings."*

The next-best parts are CF2805-AL (6.8 A, 14 mΩ) and CE1759-AL (6.0 A, 14 mΩ) — both under the night
load and both with nearly twice the DCR.

| | **Bourns PM3700-10-RC** | **Coilcraft CG3885-AL** |
|---|---|---|
| DCR max **per winding** | **8.0 mΩ** | **8.0 mΩ — identical** |
| Total with L1 (1.5 µH IHLP) | **21.80 mΩ** | **21.80 mΩ — identical** |
| Loss at 7.0 A | **1.07 W** | **1.07 W — identical** |
| Margin on F4's 22 mΩ ceiling | **0.9%** | **0.9% — unchanged** |
| I<sub>rms</sub> | 7.0 A (35 K rise) | **10.0 A** (40 K rise) |
| Margin over the 7.0 A night load | **none** | **43%** |
| Covers 7.8 A flash-to-pass? | momentary only | **yes, continuously** |
| Part rise at our 7.0 A | ~35 K | **~20 K** (rise scales with I²) |
| L min per winding | 0.2 mH | **0.30 mH** |
| Isolation | 500 Vrms | **1000 Vrms** |
| Size | **21.6 × 17.78 × 11.5 mm** | 31.0 × 26.0 × 12.7 mm |
| Board area | **384 mm²** | **806 mm² — 2.1×** |
| Mass | not stated | 15.3 g |
| Ambient at I<sub>rms</sub> | −55 to +125 °C | −40 to +85 °C |
| AEC-Q200 | no | no |

**The headroom that was thin does not improve.** F4's binding constraint is the **22 mΩ DCR sum**,
and both parts are 8.0 mΩ per winding, so the total stays **21.80 mΩ** and the night total stays
**~2.87 W** either way. **Dissipation is identical** — the larger part sheds the same 0.78 W more
easily, but it puts the same heat into the enclosure.

What the CG3885-AL actually buys is **current margin**: the PM3700 runs at **exactly 100% of its
I<sub>rms</sub> continuously during night riding**, which is the governing case, not a transient.
I<sub>rms</sub> is a temperature-rise figure rather than an absolute maximum, so this is legal — but
it is a magnetic at its full rating, sealed in an enclosure, on a vehicle. The Coilcraft part runs
the same current at ~70% of rating and ~15 K cooler, with 50% more common-mode inductance and twice
the isolation.

What it costs is **2.1× the board area** — +422 mm², roughly 3% of the ≥ 150 cm² plate — on the board
whose outline this part already drives, plus 15.3 g of mass in a vibration environment. Height is
similar (12.7 vs 11.5 mm).

> **Dimensions cross-check.** The summary table's dimension columns are staggered like every other
> table in these documents. The 31.0 × 26.0 × 12.7 mm figure was tied to CG3885-AL through the
> **page-number column**, which is an ordinal that cannot slip: the part's own detail page is
> Document **1194P-16**, and the dimension row carrying page 16 is the one quoted. The tape
> specification corroborates it — 44 mm wide tape, 32 mm pocket spacing, 12.4 mm pocket depth.

**Neither choice changes F4, the schematic or the netlist.** It is a placement and reliability
trade-off, and it should be settled before Task 8 commits to an outline, because this is the part
that sets it.

#### L2 IS THE WÜRTH WE-CMBNC 7448031002 — **owner's decision, 2026-09-19**

**Superseded 2026-12-11: L2 is now the 7448030509 (see the end of this file).**

It is the only automotive-qualified option of the three and the only one that leaves the thermal
budget real margin. **Now carried in the schematic**: `layout_power_input.py` sets L2's value to
`7448031002` and L1's to `1.5uH`, with the coupling between them written into the file so neither
gets changed alone.

`wurth_we-cmbnc_7448031002.pdf`, rev. 002.000, 2024-01-26. A **nanocrystalline** common-mode power
line choke, size/type M. It beats both ferrite candidates on every electrical axis that matters, and
it is the only one of the three that is **AEC-Q200 Grade 1**.

| Property | Test condition | Value |
|---|---|---|
| Number of windings | | 2 |
| Inductance | 10 kHz / 0.1 mA | **2 mH** ±50% |
| Rated current | | **10 A max** |
| DC resistance | R<sub>DC</sub> @ 20 °C | **6.3 mΩ max** |
| Rated voltage | I<sub>R</sub> @ 70 °C | 300 V AC max |
| Insulation test voltage | 50 Hz / 5 mA / 2 s | **2100 V AC** |
| **Component qualification** | | **AEC-Q200 Grade 1** |
| Operating temperature | | **−55 to +125 °C** |
| Climatic category | | 55/125/21 |
| Temperature rise | at rated current | < 55 K |
| MSL | | 1 |
| Approvals | | ENEC 10, VDE (40048238), RoHS, REACh |

**Why nanocrystalline changes the arithmetic.** A nanocrystalline core has roughly an order of
magnitude more permeability than ferrite, so the same inductance needs far fewer turns. That is why
this part delivers **2 mH at 6.3 mΩ** where the ferrite parts give **0.2 mH at 8.0 mΩ** — ten times
the common-mode inductance at three-quarters the resistance. It is not a marginal improvement in the
same technology; it is a different technology.

#### F4 gains real margin for the first time

| L2 candidate | + L1 1.5 µH | Total | Loss at 7.0 A | Margin on 22 mΩ |
|---|---|---|---|---|
| Bourns PM3700-10-RC | 5.80 + 16.0 | 21.80 mΩ | 1.07 W | **0.9%** |
| Coilcraft CG3885-AL | 5.80 + 16.0 | 21.80 mΩ | 1.07 W | **0.9%** |
| **Würth 7448031002** | 5.80 + 12.6 | **18.40 mΩ** | **0.90 W** | **16.4%** |

**Night total falls to ~2.70 W** against the ~2.9 W the 150 cm² plate was sized for — the first
candidate that leaves the thermal design any room.

It also **un-couples the L1 choice**: with the Würth, even the 2.2 µH IHLP lands at 21.60 mΩ and
still passes. The 1.5 µH part remains the better choice, but it is no longer forced by L2.

**Current margin as well.** 10 A rated against a 7.0 A night load is 30% headroom, and it covers the
7.8 A flash-to-pass continuously rather than momentarily. Rise at our 7.0 A scales as I² from the
< 55 K at 10 A, giving **≈ 27 K** — about 67 °C part temperature at 40 °C ambient, against a 125 °C
rating.

#### What it costs, and two things to confirm

> **It is a THROUGH-HOLE part.** The datasheet gives a *Recommended Hole Pattern* — ⌀1.3 mm holes on
> a **7.5 × 10.7 mm** pattern, ⌀1.0 mm pins — not a land pattern. Everything else on this board is
> SMD, so this introduces a second assembly operation (selective or hand soldering). Against that,
> THT pins are mechanically far more robust than SMD pads for a 15 g-class part on a motorcycle,
> which is a genuine reliability argument rather than a consolation.

> **It is much the tallest candidate — CORRECTED 2026-09-19.** An earlier note here read the
> scrambled drawing as "~17 mm tall". **That was wrong: 17.0 mm is a board-plane dimension, not the
> height.** The vendor footprint and STEP model settle it:
>
> | Source | Figure |
> |---|---|
> | Footprint `F.Fab` (body outline) | **23.0 × 17.0 mm** in the board plane |
> | Footprint `F.CrtYd` (courtyard) | **25.0 × 19.65 mm** |
> | STEP bounding box, body only | 22.7 × 18.6 mm, **20.3 mm tall** |
> | STEP, pins below body | 6.0 mm |
> | Datasheet | "24,0 max." — consistent with 20.3 mm body on a 3.0 mm min standoff |
>
> **Correction, 2026-11-23:** misread. On the drawing, 24,0 max is the body's **width** and 3,0 min
> is the centre clip's width; there is no standoff. The height is the side view's **25,0 max**, from
> the seating plane (the part's own base, on the board) to the top. The 5,0 ±0,5 mm is the lead
> length below it. Size anything above the board to 25.0 mm.
>
> **So the part stands roughly 23–24 mm above the PCB**, against **11.5 mm** for the Bourns and
> **12.7 mm** for the Coilcraft — about **double**, not the marginal difference first reported. Its
> board-plane area (23.0 × 17.0 = 391 mm²) is, by contrast, almost identical to the Bourns' 384 mm²
> and much better than the Coilcraft's 806 mm². **The cost is height, not area.** This needs checking
> against the enclosure lid clearance in §9 before the outline is committed.

**Two items to confirm before ordering:**

1. **Whether 6.3 mΩ is per winding or total.** The table lists "Number of windings: 2" as a separate
   row and then a single DC-resistance figure. Bourns and Coilcraft both state *per winding*
   explicitly; Würth does not. **The arithmetic above assumes per winding, which is the conservative
   reading** — if it turns out to be the total, the sum improves further to 12.10 mΩ and 0.59 W.
2. **The derating curve.** Rated current is specified at 20 °C and page 3 carries a derating curve
   against ambient temperature. At the 65 °C internal target the 10 A figure will have derated
   somewhat; it needs reading off the curve to confirm 7.0 A is still inside it. Given 10 A at 20 °C
   and a 125 °C limit, 7.0 A at 65 °C is very likely fine, but it should be checked rather than
   assumed.

## Signal-output quad switch, 2026-10-18

**Selected: TI TPS4H160-Q1, Version B — orderable `TPS4H160BQPWPRQ1`, three required** (U11–U13,
plan `2026-10-18-board-schematic-phase-a.md` D1). Graded against datasheet SLVSCV8E (rev. June
2025), held locally as `hardware/datasheets/tps4h160-q1.pdf`. The alternate, ST VNQ9080AJ, was not
needed and was not graded. Pin table and application values live in `../scripts/quadpins.py`,
which is the only place a pad number is written.

| # | Criterion | Datasheet | Result |
|---|---|---|---|
| 1 | 4 channels | p.1 "Quad-channel 160 mΩ" | **PASS** |
| 2 | Survives `VBAT` | p.6 abs. max VS **48 V** (t < 400 ms); p.7 operating 4–40 V | **PASS** (**re-checked 2026-12-11:** with the LTC4380 gone, `VBAT` is clamped only by the SMBJ18A: 29.2 V at 20.6 A 10/1000 µs, inside the 35 V load-dump rating of the TPS4HC120A that replaced this part; `quadpins.py`). Before: `VBAT` sits behind the LTC4380-2, whose 31.5 V gate clamp (SEL grounded, row "LTC4380" above) holds it near **27 V**. *Margin note:* the SMBJ24A's 8/20 µs clamp at full I<sub>PP</sub> is 50.6 V, 2.6 V over 48 V; that figure is the passive-part rule, not a level `VBAT` reaches behind the surge stopper |
| 3 | Off with input open | p.4 Table 5-1: every logic pin "internal pulldown"; p.8 R(logic,pd) 100 k min / 175 k typ / 250 k max | **PASS** — and the board adds 47 kΩ (spec §3.2) |
| 4 | 3.3 V logic | p.8 VIH **2 V**, VIL 0.8 V | **PASS** — 2.88 V reaches the pin through 4.7 kΩ (47 k ∥ 100 k min = 32.0 k; quadpins.py) |
| 5 | Protection, fault reported | p.1, p.8: adjustable current limit, thermal shutdown 175 °C, CS goes to VCS(H) 4.5–6.5 V in fault | **PASS** |
| 6 | Indicator inrush | p.18 Eq. 4: limit set by R(CL); 0.5 A chosen, ±15 % in 0.5–7 A | **PASS** — 6× the 80 mA load, the indicator's 0.08 A is its steady current and its inrush is unmeasured (spec §9.2), so the 0.5 A limit simply clamps whatever it is |
| 7 | Diagnostics shape | p.4: DIAG_EN, SEL (low bit), SEH (high bit), one CS per chip | **PASS** — exactly D2's shared-bus layout |
| 8 | Off-state supply | p.7 I(off) **0.5 µA** max at 25 °C, VIN = DIAG_EN = 0 | **PASS** — 1.5 µA for three |
| 9 | Qualification | p.1 AEC-Q100, grade 1 | **PASS** |
| 10 | Footprint | p.38 PWP0028V, EP 2.24–2.94 × 4.92–5.62 mm | **PASS** — `Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm`, pads 1–29 match; re-check against the p.39 land pattern in the layout phase |
| tiebreak | Open-load | p.8: off-state open-load only (VS − VOUT < 2.6 V); on-state via CS, accuracy ±15 % at ≥ 25 mA, ±65 % at 5 mA | Off-state open-load needs an external pull-up (Table 7-2 note 1, p.22), which this board does not have, so **only on-state CS resolves lamp-out**. 80 mA **resolvable** on CS (0.48 V). 20 mA rear `*_DRL` reads 0.12 V at ±15–65 %: **marginal**, per spec §6 item 4 |

**Application values** (arithmetic in `quadpins.py`): 4.7 kΩ series on every MCU line — TI §7.3.7.5
p.26 recommends it at 3.3 V to protect the MCU from a negative GND-pin pulse, so it applies to the
shared `DIAG_EN`/`SEL0`/`SEL1` lines as well as each `IN`; 47 kΩ input pull-down; R(CL) 4.02 kΩ →
0.498 A; R(CS) 1.8 kΩ → 3.0 V at the limit; THER 10 kΩ to gated `+5V` (latch while awake, nothing
drawn in sleep); FAULT unconnected; no output capacitor (p.28 Fig. 8-1 shows none); 100 nF 100 V on
VS. **No GND network**: TI's 1 kΩ ∥ diode (p.26) is for reverse polarity, which feed A's LTC4380
already blocks, so GND and the thermal pad go straight to GND (p.31 layout guidance).

---

## JLCPCB BOM, 2026-11

Phase B (board layout spec `docs/superpowers/specs/2026-11-13-board-layout-phase-b-design.md`,
goal 3): every BOM line must be orderable from **JLCPCB's own assembly stock** for 5 boards plus
attrition. The mapping is `hardware/scripts/lcsc.py`; the owner re-runs
`python hardware/scripts/check_stock.py` just before ordering (exit 0 = orderable). Checked
2026-11-13 against the JLCPCB parts API: 64 lines, 63 OK, 1 GLOBAL, 0 SHORT.

### Parts swapped because they had no stock

| Ref | Was | Now | Why it is equivalent |
|---|---|---|---|
| U11–U13 | TPS4H160BQPWPRQ1 (0 at JLCPCB and LCSC) | **TPS4HC120AQDGQRQ1** (C44545560) | **Owner's choice** over global sourcing. Same EN/SEL/DIAG_EN/SNS scheme (SLVSH18C Table 5-1, 7-2). ILIM 43.2 k → 0.5 A (Table 7-1); SNS 5.11 k → 2.46 V at 0.5 A (K = 1040). Version A latches after thermal shutdown, as the old THER pull-up did, so R65–R67 are gone. VBB is 28 V continuous / 35 V load dump (was 40 V): VBAT passes 28 V only during a timer-limited LTC4380 surge clamp. LPM (auto low-power below 83 mA) is acceptable, see `quadpins.py`. New footprint `mccan:TI_DGQ0028C` from TI's land pattern (`gen_fp_dgq28.py`); the EasyEDA one is wrong. **No firmware change**: the firmware does not read SNS yet. |
| U15 | 74AHCT2G126DC (0) | **U15 + U16 74AHCT1G126GV** (C52140416), one per pod | Same AHCT family, active-high OE, TTL input. Pinout verified against Nexperia Rev. 1.0 Table 2. C72 decouples U16. |
| Q10, Q11 | IPT008N06NM5LF (0) | **IPT007N06N** (C122552) | Same PG-HSOF-8-1 (confirmed from its datasheet, closing the old -1/-2/-3 flag). Not a LinearFET: 10 ms SOA at 24 V is ~6 A at 25 °C, ~3.6 A derated to an 85 °C start, against R100's 1.67 A maximum limit, a 2× margin. |
| L4, L5 | XAL7070-223ME (0) | **MDA7030-220M** (C2847487), KiCad `L_KOHERelec_MDA7030` | 22 µH; I<sub>sat</sub> 3 A vs the LM5164's 1 A switch; 150 mΩ DCR. The Type-3 ripple injection does not depend on L's DCR. |
| D6 | PESD2CANFD24U-T (0) | **PESD2CANFD24LT-Q** (C6952426) | Same SOT23 pinning (1 K1, 2 K2, 3 CC), V<sub>RWM</sub> 24 V, AEC-Q101; C<sub>d</sub> 10 pF vs 3.5 pF, fine for CAN. |
| SW1, SW2 | Panasonic EVQPUJ02K (0) | **XKB TS-1187A-B-A-B** (C318884, basic) | 5.1 mm SMD tactile; KiCad `SW_Push_1P1T_XKB_TS-1187A`. |
| U1, U2 | LM5164DDAR (0 on 2026-11-21) | **LM5164QDDARQ1 (C2072225)**, global-sourced. (LM5164DDAR C477928 from 2026-12-11 to 2026-12-20; **restored 2026-12-20**, see the end of this file.) | The Q1 is the AEC-Q100 version of the same die (SNVSB51C). It was picked on 2026-11-21, when the DDAR had run out, and itself ran out by 2026-12-10. |

### Owner decisions, 2026-11-13

- **U10 LTC4380HMS-2:** JLCPCB has 3 (7 needed). Keep the H grade (to 125 °C) and use **JLCPCB
  global sourcing**. The I grade (C688471, 380 in stock) is rated only to 85 °C, which is
  exactly the design ambient. `check_stock.py` reports this line as `GLOBAL`.
- **L2 7448031002 is through-hole** (replaced by the 7448030509 on 2026-12-11, also through-hole). JLCPCB's THT service fits it, so the owner never solders it.
  Stock was 11 for 10 needed, the thinnest line. Its fallback is global sourcing.
- **J2 is fitted** (PZ254V-11-06P, THT) rather than left DNP. L2 already uses the THT service, so
  J2 costs almost nothing extra, and the first bring-up flashes over it.
- **Voltage on the VBAT side:** C1, C2, C5, C7 and C13 are now valued `100nF 100V`, like C41–C43,
  so no BOM line mixes 50 V logic decouplers with parts that see the SMBJ24A's 50.6 V clamp.

### Still to check (Task 6, dissipation tally)

- **C68's ripple rating.** The Lelon RVT 220 µF 63 V is a general-purpose V-chip. The pods pull
  6.4 A pulses at about 150 Hz. Its share of that current depends on the harness impedance, which is not
  measured yet (inrush procedure, 2026-11-13).
- **Electrolytic life.** The parts are rated 2000 h at 105 °C, about 8000 h at the 85 °C design
  ambient. That is fine for prototypes. Revisit for a production run.

### Robustness changes, 2026-11-15

From a review aimed at faults that brick the board or stop it working. Values only, plus one
track; no part was added.

| Ref | Was | Now | Why |
|---|---|---|---|
| R62–R64 | 43.2 k (C23053), ILIM 0.5 A | **Superseded 2026-12-08: back to 43.2 k (see below).** Was: **56.2 k 1 %** (C23080, 0603WAF5622T5E), ILIM **0.25 A** (SLVSH18C Table 7-1 band 54.9–60.4 k; 0.19–0.32 A) | The MCU's rail sits behind U10, whose limit (R100, 1.36 A min) is only ~0.5 A above feed A's 0.87 A worst case. One shorted channel at 0.5 A (1.4× in linear mode) could trip U10 and reset the MCU in a loop. At 0.25 A a single short totals ~1.24 A and its channel latches off. 0.25 A is 3× the 80 mA figure of the superseded modules, but **only about 1.1× the 0.167 A per-function budget the spec still carries for the EL360/EL359** (unmeasured). **Before ordering, measure each EL360 function at 14.4 V** (`bring-up.md` Stage 0): if any draws more than ~0.13 A steady, a working lamp could run the channel in current limit and latch it off, and R62–R64 should go back to 43.2 k. Table 7-1 has no band between 0.25 A and 0.5 A. SNS full scale falls to 1.23 V; 80 mA still reads 0.39 V and the fault level is unchanged. |
| D25 | SMBJ24A (C123819) | **SMBJ18A** (C168805, MDD; fallback C151256 Littelfuse) | U14 (BTS7008) is rated 28 V continuous, 35 V suppressed load dump, and feed B has no surge stopper. SMBJ24A clamps at 38.9 V (10/1000 µs) and 50.6 V (8/20 µs); SMBJ18A clamps at 29.2 V at 20.6 A (10/1000 µs), about 38 V only at 103 A 8/20 µs. Standoff 18 V and breakdown ≥ 20 V stay clear of the DC-DC-fed 12 V rail. The 47 Ω R<sub>GND</sub> in Infineon's application circuit was not added: with the clamp under 35 V the internal clamp does not conduct, and adding it meant re-routing around U14. |
| U10 pin 9 (ON) | open, on its internal 1 MΩ pull-up | **tied to `VCC10`** | Open, it needed < 1 µA leakage to GND (Pin Functions); ~400 kΩ of moisture would hold the whole board off. ON is rated to 80 V; `VCC10` is clamped at 22 V by D21. The -2 auto-retries, so ON never needs to toggle. |

### ILIM back to 43.2 k, 2026-12-08 (EL360 measured)

**This supersedes the R62–R64 row above.** The owner measured one rear EL360 on the bench
(front units similar), from the supply's display:

| Condition | Current |
|---|---|
| ~12.3 V, everything on (DRL + brake + indicator) | 0.17 A |
| ~12.3 V, indicator alone | 0.12 A |
| ~12.3 V, brake alone | 0.03 A |
| ~12.3 V, DRL alone (by difference) | ~0.02 A |
| **14.4 V, indicator peak** | **0.19 A** |

The indicator is sequential: its current climbs to the peak as the amber LEDs light. 0.19 A is
the **minimum** of the 56.2 k band (0.19–0.32 A), so a working indicator could run its channel
into current limit and latch it off. That trips the rule above. Table 7-1 has no band between
0.25 A and 0.5 A, so **R62–R64 go back to 43.2 k 1 % (C23053), ILIM 0.5 A** (band 41.2–45.3 k;
43.2 k ± 1 % is 42.8–43.6 k). SNS full scale is 2.46 V again; 0.19 A reads 0.93 V.

The lamp lights DRL and indicator together when both wires are powered. The firmware already
blanks the indicating corner's DRL and brake (`behavior_engine.cpp`), so the board needs nothing
for that, and no corner ever draws the 0.17 A "everything on" figure.

**Feed A re-tallied with measured loads (14.4 V, the lamps' worst case):**

- Logic: 3V3 ≤ 0.5 A (WiFi transmit peak taken as continuous) and 5 V ≤ 0.1 A is 2.15 W, about
  2.5 W in at 85 %: **0.18 A** at 14.4 V (0.21 A at 12 V).
- Worst normal load is **hazards**: four indicators at 0.19 A peak = 0.76 A (every corner is
  indicating, so all DRLs and brakes are off). **Feed A ≈ 0.94 A**, against the old 0.87 A budget.
- Without hazards: one side's two indicators 0.38 A + the other side's two DRLs and one brake
  ~0.07 A + logic 0.18 A ≈ **0.63 A**.

**One shorted channel at ILIM 0.5 A**, against U10's limit (R100 33 mΩ, **1.36–1.67 A**).
Table 7-1 gives only a typical 0.5 A for this band; the 0.25 A band's spread (−24 %/+28 %) is
assumed, so 0.38–0.64 A. Linear-mode peak is up to 1.4 × I<sub>CL</sub>.

| Case | Typical I<sub>CL</sub> 0.5 A | I<sub>CL</sub> at +28 %, 0.64 A | Linear peak, 0.9 A |
|---|---|---|---|
| No hazards, an indicator, DRL or brake output shorted | ≈ 0.95–1.0 A | ≈ 1.1 A | ≈ 1.35 A (brief) |
| Hazards on, one indicator output shorted (its lamp's 0.19 A replaced by the short) | ≈ 1.25 A | **≈ 1.39 A** | ≈ 1.65 A (brief) |

**Verdict: 43.2 k is the right value and is safe for any single short except one corner.**
Outside hazards a short stays under U10's 1.36 A minimum, even at the linear peak (just).
With hazards on, a shorted indicator output is under the limit at typical values and reaches it
only when I<sub>CL</sub> is at the top of its spread, U10 at the bottom of its, the lamps at the
14.4 V peak and the WiFi at its transmit peak together. Even then U10 current-limits on its
stress-scaled timer rather than cutting off at once, and the TPS4HC120A's own thermal shutdown
latches the shorted channel off. **What remains is the firmware:** an indicator is re-enabled
every flash, and a latched channel stays latched only until its EN toggles, so a dead short on
an indicator would be re-struck about every 0.67 s. That is closed by the fault handling the
spec already calls for (§6.3: log, retry with backoff), which the firmware does not have yet:
read each quad's SNS line with DIAG_EN, treat > ~2.8 V on an enabled channel as a fault, stop
driving that channel, and retry with backoff. Hardware fallback, only if the bench short test
trips U10: R100 33 → 30 mΩ (1.50–1.83 A), still under the ≈ 2 A harness fuse.

### U1/U2 back to LM5164DDAR, 2026-12-11 (owner)

**Reversed 2026-12-20: U1/U2 are the LM5164QDDARQ1 again (see "U1/U2 back to LM5164QDDARQ1" below).**

The owner's decision (2026-12-11, relayed by the coordinator): U1 and U2 change from
**LM5164QDDARQ1 (C2072225)** to the non-automotive **LM5164DDAR (C477928)**.

- **Why:** JLCPCB assembly stock of the Q1 fell to 0 (it was 1 on 2026-12-08, against 12 needed
  for 5 boards). The DDAR was back to 2261 on 2026-12-10, and 1832 on 2026-12-11.
- **What is the same:** it is the same die. The DDA SO-8 PowerPAD package and pinout are the
  same, and so are 6–100 V input, 1 A output, VREF 1.200 V, the RON/FSW equation, IQ, current
  limit and Tj −40 to 150 °C. So every value on the rails sheet stands (feedback dividers, R4/R7,
  C8/C14, L4/L5), and the footprint and copper are unchanged.
- **What is lost:** AEC-Q100 qualification only. The board's other automotive parts are unchanged.
- **What changed in the files:** `lcsc.py` (C477928, no GLOBAL fallback), `gen_rails.py` (Value),
  and the rails sheet note in `notes.py`. The board diff is the two Value fields, and check_stock
  now reports U1/U2 as OK.

### L2 to Würth 7448030509, 2026-12-11 (owner)

The owner approved the swap on 2026-12-11 ("Yes, swap L2"). L2 goes from the **7448031002
(C1519839)** to the **7448030509 (C5525308)**.

- **Why:** JLCPCB stock of the 7448031002 fell to 0, against 10 needed. The 7448030509 had 18.
- **Same series and size:** both are WE-CMBNC nanocrystalline, size M. The datasheet drawings
  (7448030509 rev. 003.000, 2025-06-10) give the same **10.7 × 7.5 mm** hole pattern and the same
  pin layout (4 3 over 1 2, windings 1-4 and 2-3). So the existing footprint
  `mccan:Wurth_WE-CMBNC_7448031002` stays, Ø1.3 mm holes and all. Würth asks Ø1.1 mm for this
  part's 0.7 mm pins; 1.3 mm leaves 0.3 mm radially, fine for THT soldering.
- **Electrical:** **9 mH** ±50 % at 10 kHz (was 2 mH), **5 A** rated at 70 °C (was 10 A),
  **32 mΩ** max per winding (was 6.3 mΩ), 300 V AC, −55 to +125 °C, **AEC-Q200**. The datasheet
  does not print a grade; the old part said Grade 1.
- **Why 5 A is enough now:** the 10 A rating dates from the old single 7 A feed. L2 carries feed A
  only, which U10 limits at 1.36–1.67 A. (**Since the single feed, 2026-12-11:** L2 carries the logic
  branch, ≈ 1.2 A worst, behind F1's 3 A slow-blow, which is what keeps a fault off it.) Normal is about 1 A, worst normal 0.94 A (hazards). Loss at
  1 A is 1² × 64 mΩ ≈ 64 mW for both windings, against about 13 mW before. That is negligible. The
  higher inductance gives more common-mode attenuation.
- **Mechanical:** **26.0 mm max** tall (was 25.0); body 23.0 × 13.5 mm max (was 24.0 × 17.0). It is
  still the tallest part. The courtyard and silk stay sized for the larger old body. The housing
  extractor's L2 floor is now 26.0 mm, and the lid clearance is to be re-checked.
- **Stock:** 18 against 10 needed. It is the thinnest line on the board, so check it on the day of
  the order.
- **3D model:** still the 7448031002 STEP (21.3 mm placed). No 7448030509 model is in the repo, and
  the datasheet height floor governs the housing.

## Single feed, 2026-12-11 (owner)

The owner's decision (2026-12-11, relayed by the coordinator): *the bike retains its own brake
light, go single feed.* And: aux 3 is a **15 A** circuit, and the harness fuse is a **10 A
slow-blow**; both confirmed, not open. Then, in this session: "add the 4A fuse". The spec is the
redesign spec §4.1.1.

### What the front end is now

J1 (`FEED_P`) → **Q13 ∥ Q14** (SQJ461EP, D24 gate clamp, R108 pull-down) → `VBAT_PROT`, clamped by
**D25 (SMBJ18A)** → straight to U14 for the pods, and through **F1 → L2 → L1** to `VBAT` for the
logic. The return is `GND_IN`; the pods return on it on the connector side of L2.

| Part | Change | Why |
|---|---|---|
| Q13, Q14 | Kept, now the only feed's reverse-polarity pair | 7.5 A worst case: 3.75 A each, 0.36 W hot, Tj ≈ 108 °C at 85 °C ambient (`enclosure.md` §9). One alone would be ≈ 1.4 W |
| D25 SMBJ18A | Kept, now the only clamp | See "Clamp" below |
| **F1** | **New: Littelfuse 0452003.MRL**, Nano2 452 (slow-blow) **3 A** (4 A 0452004.MRL C99551 until 2026-12-25), SMD, LCSC **C99550**, footprint `Fuse:Fuse_Littelfuse-NANO2-451_453` | Below |
| U10 LTC4380HMS-2, Q10/Q11 IPT007N06N, R100–R107, C62–C65, D2 SMBJ24A, D21–D23, Q12 | Removed | Feed A's eFuse and its clamp. Nothing on the single feed needs a current limit the switches do not already provide |
| J9, NT1, TP30 | Removed | J1 is the feed and takes J9's place on the board; with one return there is no star tie; TP3 is the `GND_IN` test pad |

### F1

- **Why a fuse at all.** L2 is rated 5 A, and the logic branch carries about 1.2 A. A 6–10 A fault on
  the branch (a failed buck, a shorted capacitor on `VBAT`) would otherwise sit under the 10 A
  harness fuse indefinitely and cook L2 and the branch copper. F1 clears a hard fault.
- **Why 3 A (owner, 2026-12-25; 4 A from 2026-12-11).** The 4 A part did not protect the choke: the
  452 holds **at least 4 hours at 100 %** of rating, so a 4–5 A fault could sit on L2 (5 A at 70 °C,
  against the board's 85 °C ambient). At 3 A the same 4–6 A fault is 133–200 %, and **200 % opens
  in 1–60 s**. The branch copper is still graded at 4 A (`check_power_paths.py`: logic tap, feed,
  filter and return all ≥ 2.43 mm), now above the fuse. 2.5 A (045202.5MRL, C178986) protects L2
  a little better but leaves less room for the unmeasured inrush; revisit after the bench capture.
- **Datasheet findings** (`datasheets/Littelfuse-Fuse-452-454-Datasheet.pdf`, rev. 10/16/25):
  - Opening times: 100 % ≥ 4 h; 200 % 1–60 s; 300 % 0.2–3 s; 800 % 2–100 ms.
  - Interrupting (0.375–5 A): 50 A at 125 V AC/DC, **300 A at 32 V DC**. Ample against the Experia
    DC-DC's fault current at 14.4 V.
  - 3 A: cold resistance 34.0 mΩ (at 10 % of rating, 25 °C), melting I²t 20.16 A²s (at 8 ms).
    At 1.2 A that is about 41 mV and 49 mW cold.
  - **Re-rating at 85 °C ≈ 95 %** (read from the curve), on top of the standard 25 % continuous
    derating: 3 A × 0.75 × 0.95 = **2.14 A** usable, so 1.2 A worst case is 56 %.
  - Start-up surge: about 226 µF charged to 14.4 V through 0.05–0.1 Ω is 0.23–0.47 A²s, against
    about 4.4 A²s (22 % of melting I²t, Littelfuse's general guidance for 100 000 pulses; the 452
    sheet has no pulse curve), so about 9× margin. The bench inrush capture is still the check.
  - Body 6.10 × 2.69 × 2.69 mm (±0.25), so at most 2.94 mm high.
  - **Not AEC-Q200.** The sheet carries no automotive qualification and its disclaimer excludes
    automotive use not set out in Littelfuse's documentation. No AEC-Q200 fuse in this footprint
    is stocked at JLCPCB; an automotive F1 is a **revision 2** item (new part and footprint).
- **Why slow-blow.** The bucks' input capacitors charge through it at every power-up.
- **Stock:** C99550, 19 422 at JLCPCB against 7 needed (2026-12-25).
- **What it does not protect.** F1 guards the main branch only. The traces beyond `VBAT` rely on
  their own limits: the quads' 0.5 A ILIM and the bucks' switch current limits.
- **Confirmed from the 452 datasheet (2026-12-25):** breaking capacity, I²t, cold resistance and
  body height, as above. (gen_pcb still uses an SMB model as a stand-in; `extract_board.py` floors
  F1 at 2.69 mm, the nominal height.)

### Clamp

Without the LTC4380, `VBAT` is clamped only by the SMBJ18A: **29.2 V at 20.6 A** (10/1000 µs),
about **38 V at 103 A** (8/20 µs). U14 has had the same exposure since 2026-11-15. The quads
(TPS4HC120A, VBB 28 V continuous, 35 V load dump) take the 10/1000 µs clamp inside their
load-dump rating; L2, L1 and C3 blunt the 8/20 µs peak before it reaches them. The margin is
smaller than the LTC4380's ~27 V gave (`quadpins.py`). The 63–100 V capacitors on `VBAT_PROT`
(C66–C70) are well clear.

### EMC: the pre-choke run

L2 stayed at the left edge, where feed A came in. The feed now enters at J1 near the right, so
the logic feed (`VBAT_FUSED`, F1 to L2, 3.0 mm on In3) and its return (`GND_IN`, 2.0 mm on B.Cu and
In3) run about 65 mm across the board **ahead of the choke**. Over solid GND they sat 0.1–0.2 mm
from the logic planes (In4, In6), a capacitive path around L2 of exactly the kind the power_input
sheet's note forbids. Measured on the filled board that was 212 mm² of feed over In4 (≈ 42 pF),
plus 75 mm² of return over In6 and 76 mm² over In4 (≈ 30 + 15 pF).

**Resolved 2026-12-11 with GND_IN corridors** (`layout_pcb.CORRIDORS`, chosen over moving L2,
which would have re-placed the rails region):

- **Where the corridors are.** In4 and In6 become GND_IN under the run, from R_IN's east edge
  to R_B. On In4 they cover the feed (along y 101, the dog-leg, and up x 104.6 to F1) and the
  return; on In6, the return. Each corridor is 0.3–0.8 mm wider than the copper above it, so it
  still covers the track once the fill pulls back from foreign copper. It overlaps R_IN and R_B
  by 1 mm, so the pour is continuous.
- **The GND cut.** GND is cut back 0.3 mm round the corridors. On In4 the strip between the two
  corridors and a pocket under the diagonal go too, because otherwise they would be GND islands
  with no via. In1 stays solid GND, so the cut pieces of In4 and In6 stay tied through it.
  Stitching is laid only where all three planes are GND.
- **Measured result.** On the filled board no logic GND lies under the run. What is left is
  F1's F.Cu stub over In1 (1.7 mm², ≈ 0.7 pF) and a GND_IN F.Cu run near U14 (9.5 mm², ≈ 3.8 pF).
- **Cost.** Signals that cross the corridors on In5 and B.Cu (lamp outputs, CAN to J8, the SNS
  lines, all slow) reference GND_IN for 3–5 mm.

The pod path (VBAT_PROT to U14 on In3; POD_L_P on In2 over In1; POD_R_P on In5) couples about
20 pF to logic GND. It never went through L2: U14 is supplied straight from VBAT_PROT and
referenced to logic GND by design, so it is not a bypass of the choke.

Checker changes that came with this:
- `check_power_paths.Graph` (used by `check_grounds` reach) now joins two same-net zones when
  either outline holds a corner of the other, or their edges cross. Before, only one direction was
  tested, so the answer depended on the order the zones were listed in.
- `check_plane_width` grades the corridor columns (x 62–99.8) at the logic branch's 1.2 A.
- `check_geometry.py` accepts tracks on a plane layer where no other net's pour lies under them,
  and still fails any that cut a pour.

## U1/U2 back to LM5164QDDARQ1, 2026-12-20 (owner)

The owner's words, relayed by the coordinator: "having automotive grade parts whilst slightly more
expensive will be more reliable and we want reliability". Recorded: **owner 2026-12-20, automotive
grade preferred for reliability.** U1 and U2 go back from the LM5164DDAR (C477928) to the
**LM5164QDDARQ1 (C2072225)**. This reverses only the U1/U2 half of PR #22. L2 stays the Würth
7448030509, which is already AEC-Q200.

- **Electrical:** nothing changes. It is the same die, and the DDA package, pinout, VREF, RON/FSW
  equation, IQ and current limit are the same (SNVSB51C). Every rails value stands, and the
  footprint and copper are untouched.
- **Sourcing:** JLCPCB has 0 in stock against 12 needed for 5 boards, while the DDAR has 4735.
  `lcsc.py` marks the line `GLOBAL`. The owner approved global sourcing on 2026-12-08 and
  re-confirmed it on 2026-12-20, so `check_stock.py` reports it as GLOBAL, not SHORT. Expect a
  longer lead time and a higher unit price, set at order time.
- **Files changed:** `lcsc.py` (C2072225, `GLOBAL`), `gen_rails.py` (Value) and the rails-sheet
  note in `notes.py`. The board diff is the two Value fields.

## Automotive drop-ins, 2026-12-20 (owner)

The owner approved the drop-in swaps from the AEC-Q audit ("ok", 2026-12-20, relayed by the
coordinator), for reliability. They are BOM changes only: the value, footprint, schematic and
copper are untouched, and `lcsc.py` is the only file edited.

| Refs | Was | Now | Grade | Pinout / package check |
|---|---|---|---|---|
| D24 | CJ MMSZ5245B (C2126) | **onsemi SZMMSZ5245BT1G (C513074)** | AEC-Q101 (SZ prefix) | SOD-123, cathode pad 1 (VBAT_PROT), as before |
| D3 | MDD SS14 (C2480) | **Vishay SS14HE3_B/I (C467991)** | AEC-Q101 (HE3) | SMA, cathode pad 1 (VLOGIC_IN), as before |
| Q2, Q3 | CJ MMBT3904 (C20526) | **onsemi SMMBT3904LT1G (C84555)** | AEC-Q101 (S prefix) | SOT-23, 1 B / 2 E / 3 C, as before |
| D26, D27 | CJ BZT52C5V6 (C2119) | **Diodes BZT52C5V6Q-7-F (C260922)** | AEC-Q101 | SOD-123, cathode pad 1 |
| D25 | MDD SMBJ18A (C168805) | **Bourns SMBJ18A-Q (C1979859)**, GLOBAL | AEC-Q101 | SMB unidirectional, cathode pad 1 (VBAT_PROT) |
| C2, C5, C7, C13, C41–C43, C66, C67 | Samsung CL21B104KCFNNNE (C28233) | **Murata GCM21BR72A104KA37L (C85866)** | AEC-Q200 | 0805, 100 nF, 100 V, X7R, ±10 % |
| C1 | Samsung CL10B104KC8NNNC (C15725) | **Murata GCM188R72A104KA64D (C415406)** | AEC-Q200 | 0603, 100 nF, 100 V, X7R, ±10 % |
| C69, C70 | Samsung CL21B103KCANNNC (C18741) | **Murata GCM21BR72A103KA37L (C161265)** | AEC-Q200 | 0805, 10 nF, 100 V, X7R, ±10 % |
| D8–D10 | C699107 (delisted by JLCPCB) | **onsemi BAT54T1G (C152458)** | not automotive | SOD-123, cathode pad 1 (+3V3_ALW) |
| U15, U16 | MDD 74AHCT1G126GV clone (C52140416) | **Nexperia 74AHCT1G126GV,125 (C554572)** | not automotive | SOT753 = SOT-23-5 land, 1 OE / 2 A / 3 GND / 4 Y / 5 VCC |

- **What is not automotive.**
  - D8–D10 and U15/U16 are genuine-maker replacements, not automotive parts. The automotive
    versions (onsemi SBAT54T1G C894272, Nexperia 74AHCT1G126GV-Q100) had 0 stock at JLCPCB.
  - D8–D10 had to change anyway, because C699107 is no longer listed.
- **D25 is GLOBAL.** JLCPCB holds 3 against 10 needed; the owner approved global sourcing on
  2026-12-20.
  - **Datasheet confirmed 2026-12-25** (`datasheets/smbj_q.pdf`, Bourns SMBJ-Q): AEC-Q101,
    V<sub>BR</sub> 20.0–22.1 V, V<sub>RWM</sub> 18 V, V<sub>C</sub> 29.2 V at 20.6 A (10/1000 µs) and
    38.0 V at 103 A (8/20 µs), T<sub>J</sub> −55 to 150 °C. These are the SMBJ18A figures the design
    was graded on. The 24.5 V field in JLCPCB's listing does not appear in the datasheet.
- **Left for revision 2:**
  - the 1206 100 V MLCCs (C4; C6/C12);
  - C3/C68 (Panasonic FK, a larger can);
  - L1 (IHLP…M5A);
  - the resistors and the logic-side MLCCs.
- **Rotations:** `ROT_FIX` is keyed by footprint, and no footprint changed, so the rotation list is
  unchanged (30 parts). The new makers' reel orientation is checked in JLCPCB's placement preview,
  like every other line.
- **Cost.**
  - Parts: about +$0.9 a board.
  - Fees: three lines move from JLCPCB basic to extended (C28233 → C85866, MMBT3904, SS14), adding
    about $3 per line per order, so +$9.
  - Extended lines go from 35 to 38 of 52.
