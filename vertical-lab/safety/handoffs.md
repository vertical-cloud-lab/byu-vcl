# Hand-offs from the safety batch to PRs #344, #406, #410 and #331

2026-12-01. For [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303) and
[PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318).

The 18 merged safety PRs on PR #318's branch (the 17 topics in this folder, plus
[`notes/point_of_use.md`](../notes/point_of_use.md) and [`point_of_use_bom.py`](../point_of_use_bom.py)) change things
in four other open threads. This run can push only to PR #318's branch, so this file holds the exact text each of
those threads needs, for Sterling to pass on. Nothing was posted, pushed or sent anywhere else.

**How to apply a block.**
- **Replace / With:** find the quoted text in the file and put the new text in its place.
- **Add after / Insert:** put the new text on the lines after the line that ends the quoted anchor.
- Copy what is inside the four-backtick fences, and apply a file's blocks in the order given.
- Every Replace text and every anchor was applied in order, by script, to the file at the SHA named, and matched
  exactly once. PR #344's blocks were also checked against the branch stacked on it (`a8c4d41`).

**Conventions.**
- The new text keeps each target file's own style: its labels (*ours*, *estimate*, snippet), its link style and its
  terms.
- *Ours* marks our own estimate, arithmetic or layout choice. Everything else comes from the safety doc each **Why**
  line cites.
- Links in the new text point at PR #318's head when this was written, `7887575`.
- The totals that the combined bill settled were placeholders while it was written. They are filled in (2026-12-01,
  from [`out/bill.json`](out/bill.json) and [`../point_of_use_batch.py`](../point_of_use_batch.py)), and the table at
  the end says what each became.

## Round 20 (2026-12-02): the gallery glazing for one rack bay

Round 20 prices the gallery glazing for the glass as settled in rack W's bay 0, about 2.67 × 2.14 m (61 ft²), and its staff door (21 ft²): **$3,690-6,560**, or $12,300-24,600 if the wall has to be fire-rated, at the first proposal's rates per ft². The first proposal's 175 ft² had been $8,000-14,000, or $26,000-53,000 rated ([`visitors.md`](visitors.md) §8, [`price_r20.py`](price_r20.py)). #318's floor drops by $5,875, to **$615,044 ($445,864-787,957)** one-time in cash. The yearly figure, the staff time and the VLM-only items are unchanged, so PR #410's ten-year rows stand. The blocks below already carry the new figures. For a thread that applied them, or round 18's block, before this round, these three are the only changes: apply them on top. PRs #406, #331, #489 and #390 have none.

#### PR #344 · `facility/utilities.md`

**Why:** 344-U6's costs row: the gallery glazing priced for one rack bay and the staff door, not the first proposal's 175 ft².

**Replace**
````text
about $621,000 ($450,000-795,000) one-time
````
**With**
````text
about $615,000 ($446,000-788,000) one-time
````

#### PR #344 · `facility/zoning-and-safety.md`

**Why:** 344-Z10's "A view for visitors" row: the same glazing, now one rack bay of glass (61 ft²) and the staff door.

**Replace**
````text
about $8,000-14,000, or $26,000-53,000 rated
````
**With**
````text
about $3,700-6,600, or $12,300-24,600 rated
````

#### PR #410 · `vertical-lab/notes/vertical_lab_worth_it.md`

**Why:** 410-10's paragraph: the rest of the batch, with the gallery glazing priced for one rack bay.

**Replace**
````text
$621,000 ($450,000-795,000) once
````
**With**
````text
$615,000 ($446,000-788,000) once
````

## Round 19 (2026-12-01): one hydrogen-head count per layout, and the 3,000 ft² west wall

Round 19 settles the roof's hydrogen heads at **5 / 7 / 9** for the 3,000 / 6,000 / 10,000 ft² layouts: PR #489 kept 344-H2's 4-5 / 6-7 / 8-9, while #318's registry draws the glovebox's head and its bill prices it, which put each layout at the top of its range ([`hydrogen-detection.md`](hydrogen-detection.md) §4). It also fixes the clashes PR #489 found on the 3,000 ft² west wall, and one more its check turned up ([`small_layout_check.py`](small_layout_check.py), [`out/small_3k_check.json`](out/small_3k_check.json)). #318's own bill is unchanged: it already counted the glovebox's head (6 roof heads on its floor, with the EOS's). Apply these on top of any earlier block; each Replace text and anchor was applied in order, by script, to the file at the SHA named and matched exactly once (#344 at `99076e5`, #489 at `ab33d3b`, #331 at `72444b8`). The blocks further down this file carry the same changes, for a thread applying them fresh. PR #390 has no text to change: [its section](#pr-390-the-highlight) gives each shot's time in round 19's long-form, [IGm5YZ55c0I](https://www.youtube.com/watch?v=IGm5YZ55c0I).

#### PR #344 · `facility/needs.md`

**Why:** one hydrogen-head count per layout ([`hydrogen-detection.md`](hydrogen-detection.md) §4, round 19): the glovebox's head counted firm, as #318's registry draws it and its bill prices it, so 5 / 7 / 9 roof heads at 3,000 / 6,000 / 10,000 ft² rather than 4-5 / 6-7 / 8-9 (one fewer each if Inert confirms a nitrogen-balance forming gas and a ducted regeneration vent).

**Replace**
````text
hydrogen heads within 12 in of the roof deck, 4-9 by building size,
````
**With**
````text
hydrogen heads within 12 in of the roof deck, 5, 7 or 9 by building size (3,000, 6,000 or 10,000 ft²),
````

#### PR #344 · `facility/utilities.md`

**Why:** one hydrogen-head count per layout ([`hydrogen-detection.md`](hydrogen-detection.md) §4, round 19): the glovebox's head counted firm, as #318's registry draws it and its bill prices it, so 5 / 7 / 9 roof heads at 3,000 / 6,000 / 10,000 ft² rather than 4-5 / 6-7 / 8-9 (one fewer each if Inert confirms a nitrogen-balance forming gas and a ducted regeneration vent).

**Replace**
````text
hydrogen heads within about 12 in of the roof deck, 4-9 by building size,
````
**With**
````text
hydrogen heads within about 12 in of the roof deck, 5, 7 or 9 by building size (3,000, 6,000 or 10,000 ft²),
````

#### PR #344 · `facility/zoning-and-safety.md`

**Why:** one hydrogen-head count per layout ([`hydrogen-detection.md`](hydrogen-detection.md) §4, round 19): the glovebox's head counted firm, as #318's registry draws it and its bill prices it, so 5 / 7 / 9 roof heads at 3,000 / 6,000 / 10,000 ft² rather than 4-5 / 6-7 / 8-9 (one fewer each if Inert confirms a nitrogen-balance forming gas and a ducted regeneration vent).

**Replace**
````text
one over each cluster of sources (4-9 by building size)
````
**With**
````text
one over each cluster of sources (5, 7 or 9 by building size)
````

#### PR #489 · `facility/small-high-bay.md`

**Why:** one hydrogen-head count per layout ([`hydrogen-detection.md`](hydrogen-detection.md) §4, round 19): the glovebox's head counted firm, as #318's registry draws it and its bill prices it, so 5 / 7 / 9 roof heads at 3,000 / 6,000 / 10,000 ft² rather than 4-5 / 6-7 / 8-9 (one fewer each if Inert confirms a nitrogen-balance forming gas and a ducted regeneration vent).

**Replace**
````text
| **Hydrogen heads at the roof deck** | 4-5 | 6-7 | 8-9 |
````
**With**
````text
| **Hydrogen heads at the roof deck** | 5 | 7 | 9 |
````

#### PR #489 · `facility/small-high-bay.md`

**Why:** found by round 19's check of PR #489's layout and fixed in `vertical-lab/safety/placements/`: at 3,000 ft² the gas bank's first position stood in the grade-level door's opening (the door's north jamb is at 30.0 ft), so the bank moves 490 mm north (`gas-cylinders.tsv`; `vertical-lab/safety/small_layout_check.py`).

**Replace**
````text
| **Gas bank** | at the west end of the north row, just inside the west door |
````
**With**
````text
| **Gas bank** | at the west end of the north row, along the west wall just north of the grade-level door: its eight positions from 30.9 to 37.3 ft, the first 154 mm clear of the door's north jamb |
````

#### PR #489 · `facility/small-high-bay.md`

**Why:** PR #489's two clashes on the 3,000 ft² west wall, fixed in `vertical-lab/safety/placements/` (round 19): exit W's leaf ran 363 mm over the grade-level door, and the SDS station stood in the gas bank's run. Checked by `vertical-lab/safety/small_layout_check.py` (`safety/out/small_3k_check.json`): no wall item in a door's opening or the bank's run, every aisle cell reaches an exit.

**Add after**
````text
    - the floor is too small for a hot-work area;
````
**Insert**
````text
    - the west wall, from south to north (*ours*): the SDS station at 6.6 ft; exit W's map, horn/strobe, phone and
      pull station; exit W, its leaf from 12.0 to 15.0 ft, with 1 ft of wall to the 14 ft grade-level door
      (16.0-30.0 ft); the gas bank from 30.9 to 37.3 ft. The farthest walk to an exit is then 15.5 m (51 ft);
````

#### PR #331 · `vertical-lab/procurement/infrastructure.md`

**Why:** one hydrogen-head count per layout ([`hydrogen-detection.md`](hydrogen-detection.md) §4, round 19): the glovebox's head counted firm, as #318's registry draws it and its bill prices it, so 5 / 7 / 9 roof heads at 3,000 / 6,000 / 10,000 ft² rather than 4-5 / 6-7 / 8-9 (one fewer each if Inert confirms a nitrogen-balance forming gas and a ducted regeneration vent).

**Replace**
````text
4-5 / 6-7 / 8-9 heads for 3,000 / 6,000 / 10,000 ft²
````
**With**
````text
5 / 7 / 9 heads for 3,000 / 6,000 / 10,000 ft²
````

#### PR #331 · `vertical-lab/procurement/infrastructure.md`

**Why:** one hydrogen-head count per layout ([`hydrogen-detection.md`](hydrogen-detection.md) §4, round 19): the glovebox's head counted firm, as #318's registry draws it and its bill prices it, so 5 / 7 / 9 roof heads at 3,000 / 6,000 / 10,000 ft² rather than 4-5 / 6-7 / 8-9 (one fewer each if Inert confirms a nitrogen-balance forming gas and a ducted regeneration vent).

**Replace**
````text
**4-5 / 6-7 / 8-9** heads (3,000 / 6,000 / 10,000 ft²;
````
**With**
````text
**5 / 7 / 9** heads (3,000 / 6,000 / 10,000 ft², each with the glovebox's;
````

#### PR #331 · `vertical-lab/procurement/infrastructure.csv`

**Why:** one hydrogen-head count per layout ([`hydrogen-detection.md`](hydrogen-detection.md) §4, round 19): the glovebox's head counted firm, as #318's registry draws it and its bill prices it, so 5 / 7 / 9 roof heads at 3,000 / 6,000 / 10,000 ft² rather than 4-5 / 6-7 / 8-9 (one fewer each if Inert confirms a nitrogen-balance forming gas and a ducted regeneration vent).

**Replace**
````text
"4-5 / 6-7 / 8-9 roof heads (3,000 / 6,000 / 10,000 ft2), if MPS is chosen"
````
**With**
````text
"5 / 7 / 9 roof heads (3,000 / 6,000 / 10,000 ft2), if MPS is chosen"
````

#### PR #331 · `vertical-lab/procurement/infrastructure.csv`

**Why:** one hydrogen-head count per layout ([`hydrogen-detection.md`](hydrogen-detection.md) §4, round 19): the glovebox's head counted firm, as #318's registry draws it and its bill prices it, so 5 / 7 / 9 roof heads at 3,000 / 6,000 / 10,000 ft² rather than 4-5 / 6-7 / 8-9 (one fewer each if Inert confirms a nitrogen-balance forming gas and a ducted regeneration vent).

**Replace**
````text
"4-5 / 6-7 / 8-9 roof heads, if catalytic is chosen"
````
**With**
````text
"5 / 7 / 9 roof heads, if catalytic is chosen"
````

## Round 18 (2026-12-01): the totals with every line priced

Round 18 priced the 102 bill lines round 17 had left without a price ([`README.md`](README.md#priced-in-round-18), [`out/pricing_r18.json`](out/pricing_r18.json)). The cash totals rose and staff time is now priced beside them; the VLM-only items rose by $12,000 (two Kardex integration lines). The blocks below already carry the new figures. For a thread that applied round 17's text before this round, these are the only changes: apply them on top. PRs #406 and #331 have none (#406's are floor areas; #331's vendor rows are round 17's, and the vendors behind round 18's prices are linked from each line of `out/pricing_r18.json`).

#### PR #344 · `facility/utilities.md`

**Why:** 344-U6's costs row, with the bill's 102 unpriced lines now priced (cash), and the staff time beside it.

**Replace**
````text
| about $485,000 ($374,000-599,000) one-time and $26,000 ($19,000-33,000) a year |
````
**With**
````text
| about $621,000 ($450,000-795,000) one-time and $35,000 ($23,000-47,000) a year in cash, plus staff time (about $76,000 once and $93,000 a year, more than half of the yearly part someone on call round the clock) |
````

#### PR #410 · `vertical-lab/notes/vertical_lab_worth_it.md`

**Why:** 410-10's paragraph: the rest of the batch, every line priced.

**Replace**
````text
$485,000 ($374,000-599,000) once and $26,000 ($19,000-33,000) a year.
````
**With**
````text
$621,000 ($450,000-795,000) once and $35,000 ($23,000-47,000) a year in cash, plus staff time (about
$76,000 once and $93,000 a year).
````

#### PR #410 · `vertical-lab/notes/vertical_lab_worth_it.md`

**Why:** 410-2's insert: the VLM-only items rise by $12,000 now that Kardex's lockable main switch with its lift block and suppression lockout (L136, $0-9,101) and the Shuttles' fire-alarm input (L316, $2,500-12,175) are priced; the yearly part is unchanged.

**Replace**
````text
That is about $94,000 ($70,000-119,000) once and $3,300 ($2,800-3,800) a year
````
**With**
````text
That is about $106,000 ($72,000-140,000) once and $3,300 ($2,800-3,800) a year
````

#### PR #410 · `vertical-lab/notes/vertical_lab_worth_it.md`

**Why:** 410-4's insert: the VLM-only items rise by $12,000 now that Kardex's lockable main switch with its lift block and suppression lockout (L136, $0-9,101) and the Shuttles' fire-alarm input (L316, $2,500-12,175) are priced; the yearly part is unchanged.

**Replace**
````text
Together they come to about $94,000 ($70,000-119,000) once and $3,300 ($2,800-3,800) a year
````
**With**
````text
Together they come to about $106,000 ($72,000-140,000) once and $3,300 ($2,800-3,800) a year
````

#### PR #410 · `vertical-lab/notes/vertical_lab_worth_it.md`

**Why:** the capital row: the VLM-only items rise by $12,000 now that Kardex's lockable main switch with its lift block and suppression lockout (L136, $0-9,101) and the Shuttles' fire-alarm input (L316, $2,500-12,175) are priced; the yearly part is unchanged.

**Replace**
````text
**about $0.50M**, plus $94,000 ($70,000-119,000) of safety items
````
**With**
````text
**about $0.50M**, plus $106,000 ($72,000-140,000) of safety items
````

#### PR #410 · `vertical-lab/notes/vertical_lab_worth_it.md`

**Why:** the ten-year row: the VLM-only items rise by $12,000 now that Kardex's lockable main switch with its lift block and suppression lockout (L136, $0-9,101) and the Shuttles' fire-alarm input (L316, $2,500-12,175) are priced; the yearly part is unchanged.

**Replace**
````text
plus the safety items, $94,000 ($70,000-119,000) and ten years of $3,300 ($2,800-3,800) (about $0.10-0.17M); **less $0.46M of floor** (105 m²), if it is paid for at the twin's rates: **about $0.26M to $1.05M**
````
**With**
````text
plus the safety items, $106,000 ($72,000-140,000) and ten years of $3,300 ($2,800-3,800) (about $0.10-0.18M); **less $0.46M of floor** (105 m²), if it is paid for at the twin's rates: **about $0.26M to $1.06M**
````

## Summary

| Target | Branch, read at | File | Changes | What they're about |
|---|---|---|---|---|
| PR #344 | `claude/issue-343-20261112-1951`, `13e3002` | `facility/needs.md` | 17 | emergency water on tempered water, drains; flammable liquids; transformers and the safety loads (+40 A); exhaust from the docks and for hydrogen; detection, alarms and exits; the 9.15 m Shuttles' clear height; personnel doors; the electrical bay; standby power; the gas bank; humidity and the floor; where the safety floor fits; O₂ now covered |
| PR #344 | the same | `facility/utilities.md` | 7 | electricity, standby power, water, sewer, exhaust, the wet dust collector, O₂ and hydrogen monitoring, the fire alarm's lab side; a costs row with placeholders; the tour list |
| PR #344 | the same | `facility/zoning-and-safety.md` | 10 | the safety systems; 36 ft with 9.15 m units; which parts of 1910 matter; the powder room's doors; the collector; ignition control; hydrogen; the gas bank; the alarm and exits; chemicals and food; electrical; remote operators; roof access, doors, a wet wall, a view for visitors |
| PR #344 | the same | `facility/sites.md` | 2 | the height table's 36 ft row; the lab's 9.15 m Shuttles: clearance to the roof and the sprinklers |
| PR #344 | the same | `facility/README.md` | 1 (4 blocks) | the height table those rows come from |
| [PR #489](https://github.com/vertical-cloud-lab/byu-vcl/pull/489), stacked on PR #344 (opened 2026-12-01; this table called it a "stacked branch (no PR)" until round 21) | `claude/issue-343-20261128-0837`, `a8c4d41` | `facility/small-high-bay.md` | 2 | its height rows; what the safety docs add in each of the 3,000, 6,000 and 10,000 ft² layouts |
| PR #406 | `claude/twin-floorspace-20261127b`, `b31ecfb` | `vertical-lab/notes/twin_floorspace.md` | 3 | working space behind the Shuttles and 2 m shared aisles: 292, 399 and 592 m², the vertical lab 27 % smaller; the high bay's own floor. No change to its code, README or narration |
| PR #410 | `claude/retry-issue-407-20261127-0659`, `cec1d39` | `vertical-lab/notes/vertical_lab_worth_it.md` | 12 | the floor saved is 105 m² ($46k a year); the safety items only the VLM needs; the ten-year net becomes about $0.26-1.06M. No change to its code, tables or ledgers |
| PR #331 | `claude/issue-303-vendors-rfq`, `685216e` | `vertical-lab/procurement/infrastructure.md` | 40 | new sections 22-41 for the safety batch's makers: Guardian, Amerex, PureAire, the hydrogen and leak detector makers, Justrite, Master Lock and Brady, the electrical gear and the arc-flash study, 3M, AirGradient and a rented DustTrak, dust collection, static control, the scissor-lift rental and fall-protection training, gas-cylinder hardware, sinks and tempered water, fridges, egress and fire-alarm devices, first aid and burn care, PPE and signs, chemical inventory, services; safety questions in 10 existing sections; Contents, Superseded and Gaps entries |
| PR #331 | the same | `vertical-lab/procurement/infrastructure.csv` | 30 | 267 new rows in 20 vendor groups, and 10 edits to existing rows |
| PR #331 | the same | `vertical-lab/procurement/lab_answers.md` | 5 | the building the safety plan assumes; site rows for emergency water, gases, gas detection, the electrical bay, dust collection, fire and the floor; the safety review; hazardous materials; a sound level on every quote |
| PR #331 | the same | `vertical-lab/procurement/production.md` | 5 | AMAZEMET's sound level, Meltio's house argon inlet, Formlabs' Resin Washing Solution |
| PR #331 | the same | `vertical-lab/procurement/production.csv` | 3 | the same three questions in their rows |
| PR #390 | merged here in round 21 | the highlight and the overview | 0 | done here in round 21, part 4: both recut from round 21's kept clip files (ka0Jadq1s9I, hhlSLno8VHI); each shot's file, frames and round 21 time (below), after round 19's times, carried on from round 18's |
## PR #344: facility sites (#343)

[PR #344](https://github.com/vertical-cloud-lab/byu-vcl/pull/344), head `13e3002` (2026-11-17). Its latest comment
added `needs.md`, the building's totals for #318 at round 11. Since then:
- **The branch stacked on it,** `claude/issue-343-20261128-0837`, read at `a8c4d41` (2026-11-28), is [PR #489](https://github.com/vertical-cloud-lab/byu-vcl/pull/489),
  opened on 2026-12-01 with PR #344's branch as its base. It adds
  `small-high-bay.md` and `small_footprint.py`, the 3,000, 6,000 and 10,000 ft² layouts the safety placements use. It
  leaves `needs.md`, `utilities.md` and `zoning-and-safety.md` byte-identical and only adds a bullet to `sites.md`, so
  every block below applies to either branch.
- **#318 has drawn its Shuttles 9.15 m tall since round 14** (2026-11-20; `vlm.py` `UNIT_H`, `setup_lab.py` `Z_CEIL`
  10.97 m, [`notes/kardex_height.md`](../notes/kardex_height.md)). `needs.md` still sizes the building for round 11's
  3.95 m units, and several safety docs had copied 10.5 m from the height table; those were fixed on this branch on
  2026-12-01 ([`out/heights_recheck.md`](out/heights_recheck.md)). The height blocks here bring #344 in line.

### PR #344 · `facility/needs.md`

Branch `claude/issue-343-20261112-1951`, read at `13e3002` (byte-identical at `a8c4d41`).

#### 344-N1. Short answer table: water and drains

**Why:** three plumbed G1902s, two sinks with drench hoses, a dedicated tempered-water heater and three floor drains
(`vertical-lab/notes/point_of_use.md` §1.3, §6); a 4 gal point-of-use heater at each sink
(`vertical-lab/safety/hand-wash-sinks.md` §4).

**Replace**
````text
| **Water and drains** | an eyewash and safety shower; under 100 L a week of process water (polisher, quench, EDM top-up); no process drain | the same | the same | the same, more |
````
**With**
````text
| **Water and drains** | **tempered water for three plumbed shower and eyewash units** (Guardian G1902) and for the drench hoses on **two hand-wash sinks**, from a dedicated heater of about 120 gal at 140 °F (18 kW at 480 V); a 4 gal point-of-use heater at each sink's own tap; **a floor drain under each shower and a drain at each sink**, trenched to the sanitary line; under 100 L a week of process water (polisher, quench, EDM top-up); no process drain | the same | the same | the same, more |
````

#### 344-N2. Short answer table: solvents and liquids

**Why:** the inventory counts stock, what is in the machines and waste, not only the machines
(`vertical-lab/safety/flammable-corrosive-storage.md` §1, "Totals against the code's limits").

**Replace**
````text
| **Solvents and liquids on site** | IPA under about 20 L (Form Wash holds most of it), mL-scale electrolytes and HNO₃, pump and hydraulic oils, the EDM's deionised water | the same | the same | more IPA (two sieve-wash modules) |
````
**With**
````text
| **Solvents and liquids on site** | **about 15-20 gal of Class IB flammable liquid**, nearly all IPA, counting stock, what is in the machines (the Form Wash's 14.4 L bucket is most of that) and waste awaiting pickup; mL-scale electrolytes and HNO₃, pump and hydraulic oils, the EDM's deionised water. One control area holds it: 120 gal, 240 in cabinets | the same | the same | about 30-35 gal of flammable liquid (two sieve-wash modules, the machining cell's IPA) |
````

#### 344-N3. Short answer table: the two transformers, and the safety equipment's load

**Why:** the electrical bay places T1 (480-208Y/120 V) and T2 (480-400Y/230 V), both 112.5 kVA
(`vertical-lab/safety/electrical-safety.md` §3). The new loads: the showers' 18 kW heater
(`vertical-lab/notes/point_of_use.md` §6), 1.44 kW sink heaters (`vertical-lab/safety/hand-wash-sinks.md` §4), the dock
exhaust's 3 kW and 0.3 kW fans (`vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` §6), a 120 V 20 A
charger receptacle for the lift (`vertical-lab/safety/working-at-height.md` §4). The sum and the amps are *ours*:
25 kVA × 1.25 at 480 V three-phase is about 38 A.

**Replace**
````text
| **400 V for the European machines** | a transformer of about 30 kVA (the rePowder) | about 110 kVA (rePowder, EOS, Meltio) | the same | about 150 kVA |
````
**With**
````text
| **Safety equipment** (PR #318's safety docs, 2026-12-01; the sum is ours) | about 25 kVA connected, 3 kW running: the emergency showers' 18 kW water heater, two sink heaters, the dock exhaust's fans, the lift's charger, detectors and alarms. About 40 A more at 480 V: **about 270 A** | about 390 A | about 420 A | about 640 A: **an 800 A allocation still covers it** |
| **400 V for the European machines** | a transformer of about 30 kVA (the rePowder); PR #318's electrical bay draws a 480-400Y/230 V unit of 112.5 kVA, beside a 480-208Y/120 V unit of 112.5 kVA for the Shuttles, the docks and the 208 V machines | about 110 kVA (rePowder, EOS, Meltio): the same 112.5 kVA unit | the same | about 150 kVA: a bigger 400 V transformer (ours) |
````

#### 344-N4. Short answer table: exhaust, and a row for detection, alarms and exits

**Why:** the tray docks' two exhaust systems and their make-up air sit inside the existing total
(`vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` §6, §8); the hydrogen pick-up
(`vertical-lab/safety/hydrogen-detection.md` §6); O₂ monitors (`vertical-lab/notes/safety.md`,
`vertical-lab/safety/gas-cylinders.md` §5); hydrogen heads (`hydrogen-detection.md` §4); pull stations, horns and
strobes, emergency lighting and the key box (`vertical-lab/safety/egress-and-emergency-info.md` §4-6); EPO
(`vertical-lab/safety/electrical-safety.md` §6).

**Replace**
````text
| **Exhaust** (ours, beyond the hood's 440 CFM) | about 2,000-4,000 CFM, with matching heated make-up air | the same | the same | about 4,000-8,000 CFM |
````
**With**
````text
| **Exhaust** (ours, beyond the hood's 440 CFM) | about 2,000-4,000 CFM, with matching heated make-up air. Inside it: the tray docks' two systems, 377 CFM each, *powder* to a wet collector listed for aluminium outside the powder room's wall and *fume* to a roof fan; and a hydrogen pick-up at the roof's high point on spark-resistant fans | the same | the same | about 4,000-8,000 CFM |
| **Detection, alarms and exits** (PR #318's safety docs) | eight O₂ monitors, one of them moving with the gas bank into the plant room; hydrogen heads within 12 in of the roof deck, 5, 7 or 9 by building size (3,000, 6,000 or 10,000 ft²), and a ppm sensor in each Shuttle's top; two personnel exits, each with a pull station, an EPO station and an exit sign; horns and strobes in every room; battery drivers in about a third of the high-bay lights; a key box | the same, and one more roof head, over the EOS | the same | the same |
````

#### 344-N5. Short answer table: clear height and doors

**Why:** #318 has drawn its Shuttles 9.15 m tall since round 14 (2026-11-20) under roof steel at 10.97 m: 31.5 ft to
the deflectors under NFPA 13's 18 in, 33.0 ft under ESFR's 36 in (`vertical-lab/notes/kardex_height.md`, "Recommendation
for the model"; `vertical-lab/vlm.py` `UNIT_H`; `vertical-lab/setup_lab.py` `Z_CEIL`). Roll-up doors don't count as
exits, so two 36 in personnel exits go at the aisle's ends (`vertical-lab/safety/egress-and-emergency-info.md` §2).

**Replace**
````text
| **Clear height** | **about 16-18 ft**: 3.95 m Shuttles, 18 in under the sprinklers, and the cable tray and gas line #318 draws at 4.15-4.3 m | the same; the EOS needs 3.3 m to install, and the Meltio cell is 3.0-3.16 m | the same | the same, unless the trays go into the 50 ft array (51-53 ft) |
````
**With**
````text
| **Clear height** | **about 31.5 ft, or 33 ft under ESFR**: since round 14 (2026-11-20) #318 draws 9.15 m (30 ft) Shuttles, with 18 in under the sprinkler deflectors (36 in for ESFR) and the cable tray and gas line round the units' backs at 4.15-4.3 m. #318 draws a 36 ft building. Round 11's 3.95 m Shuttles needed about 16-18 ft | the same; the EOS needs 3.3 m to install, and the Meltio cell is 3.0-3.16 m | the same | the same, unless the trays go into the 50 ft array (51-53 ft) |
````

**Replace**
````text
| **Doors** | a 9 × 10 ft dock door takes the biggest one-piece item (the EDM, 2.12 × 1.97 m) | **a grade-level door about 12 ft tall** for the Meltio cell (3.0 m) and the EOS (up to 2.49 × 2.63 m) | the same | the same |
````
**With**
````text
| **Doors** | a 9 × 10 ft dock door takes the biggest one-piece item (the EDM, 2.12 × 1.97 m); **two 36 in side-hinged personnel exits, one at each end of the main aisle**, since roll-up doors don't count as exits | **a grade-level door about 12 ft tall** for the Meltio cell (3.0 m) and the EOS (up to 2.49 × 2.63 m) | the same | the same |
````

#### 344-N6. Short answer: height is a filter again

**Why:** as 344-N5 (`vertical-lab/notes/kardex_height.md`). A 32 ft building takes a 9.15 m unit only without ESFR,
and Holbrook Bldg 5 lists ESFR (the same note).

**Replace**
````text
- **Height is not a filter for the lab as #318 draws it.** It needs 16-18 ft, and every candidate has that, so height
  only decides whether the trays can later go into a tall array.
````
**With**
````text
- **Height is a filter again for the lab as #318 now draws it.** Since round 14 (2026-11-20) its two Shuttles are
  9.15 m (30 ft) tall, which needs about 31.5 ft clear under ordinary sprinklers and 33 ft under ESFR. The 36 ft
  buildings take it, a 32 ft building only without ESFR, and anything lower only with shorter units and fewer trays.
  At round 11's 3.95 m it needed 16-18 ft, which every candidate has.
````

#### 344-N7. §2: the safety equipment's loads, and the service

**Why:** as 344-N3. The paragraph's arithmetic is *ours*: 150, 235, 250 and 400 kVA plus 25, times 1.25, at 480 V
three-phase.

**Add after**
````text
| **Ten a day, on top of the scale-up** | **318** | **134** | not counting a bar-fed lathe for #332's 67 charge cups a day |
````
**Insert**
````text
| Safety equipment, on top of any version (PR #318's safety docs, 2026-12-01) | 25 | 3 | the emergency showers' tempered-water heater, 18 kW at 480 V three-phase ([`point_of_use.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/point_of_use.md)); a 1.44 kW, 4 gal heater at each of two hand-wash sinks ([`hand-wash-sinks.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hand-wash-sinks.md)); the tray docks' 3 kW powder blower and 0.3 kW fume fan, which may already sit inside the fans below ([`exhausted-enclosures-combitac-exhaust.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md)); a 120 V, 20 A receptacle for the lift's charger ([`working-at-height.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md)); detectors, alarms, the EPO and emergency-light drivers (*ours*) |
````

**Replace**
````text
That makes about 150, 235, 250 and 400 kVA for the four versions. With 25 % margin for the gaps and the continuous-load
rule, that is **about 230, 350, 380 and 600 A at 480 V**.
````
**With**
````text
That makes about 150, 235, 250 and 400 kVA for the four versions. With 25 % margin for the gaps and the continuous-load
rule, that is **about 230, 350, 380 and 600 A at 480 V**. The safety equipment adds about 25 kVA to each, about 40 A
with the margin: **about 270, 390, 420 and 640 A** (*ours*). An allocation of 800 A still covers ten a day.
````

#### 344-N8. §2: where the transformers and panels go

**Why:** the electrical bay, its working space, the 800 A door rule, GFCI, the disconnect height, arc-flash labels and
the EPO (`vertical-lab/safety/electrical-safety.md` short answer, §2-4, §6).

**Add after**
````text
  "the line needs a three-phase panel of its own" ([`notes/services.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/notes/services.md)).
````
**Insert**
````text

**Where the transformers and panels go** (PR #318's
[`electrical-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/electrical-safety.md),
a layout, *ours* there):
- **An electrical bay behind the Shuttles,** in place of rack N's bays 5 and 6, facing south:
  - T1, a 480-208Y/120 V dry-type transformer, 112.5 kVA;
  - LP-N and LP-S, 208Y/120 V panelboards: the 14 docks' 30 A breakers, both Shuttles, the plant and the floor machines;
  - T2, a 480-400Y/230 V transformer, 112.5 kVA: about 30 kVA for the rePowder now, about 110 kVA with the EOS and the
    Meltio cell;
  - PP-4, a 400Y/230 V panelboard.
- **Working space** (NEC 110.26): 36 in deep in front of the 208Y/120 V gear and 42 in in front of the 480 V and 400 V
  gear, at least 30 in wide and 6.5 ft high. It is taped on the floor, it is a forbidden zone on the MiRs' map, and no
  water, argon or air line runs in the dedicated space above it.
- **A switchboard of 800 A or more** needs a personnel door within 25 ft of its working space, opening outwards with
  panic hardware (NEC 110.26(C)(3)). A main switchboard sized for the 800 A ask brings that door with it.
- **In `small-high-bay.md`'s 6,000 and 10,000 ft² layouts** the plant room takes T1, T2 and the 480 V distribution.
- **Also on that page:** GFCI on the receptacles near the showers, at the chiller and over the EDM; the Shuttles'
  disconnect handles brought down to about 1.5 m (NEC 404.8(A)); NFPA 70E arc-flash labels on 16 items after a
  short-circuit and incident-energy study; and two EPO stations, one at each exit, that shunt-trip the three lab panels
  while the exhaust, lights, O₂ monitors, fire alarm and network stay on.
````

#### 344-N9. §2: standby power

**Why:** every powered tray is a two-source load (`vertical-lab/safety/electrical-safety.md` §5,
`vertical-lab/safety/lockout-tagout.md` §3); the high exhaust stays on standby power in a hydrogen alarm
(`vertical-lab/safety/hydrogen-detection.md` §6); egress lighting on batteries, not the generator
(`vertical-lab/safety/egress-and-emergency-info.md` §4); lock out downstream of the transfer switch
(`vertical-lab/safety/lockout-tagout.md` §2.6).

**Replace**
````text
**Standby power** (*ours*):
- **Each powered tray has its own UPS:** an Eaton 5PX1500, about 1,350 W.
- **A building generator of about 30-60 kW** would cover:
  - the exhaust of a hazardous-materials room, which code requires on standby;
  - the oxygen and gas alarms;
  - the network;
  - parking the robots safely.
  - That is well under the "tens to a few hundred kW" in [`utilities.md`](utilities.md).
````
**With**
````text
**Standby power** (*ours*):
- **Each powered tray has its own UPS:** an Eaton 5PX1500, about 1,350 W. That makes every tray a two-source load:
  locking off its dock leaves its outlets live, so each tray gets a TWO SOURCES label and a padlockable switch of its
  own (PR #318's [`lockout-tagout.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/lockout-tagout.md)).
- **A building generator of about 30-60 kW** would cover:
  - the exhaust of a hazardous-materials room, which code requires on standby;
  - the high exhaust once a hydrogen alarm trips ([`hydrogen-detection.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md));
  - the oxygen, hydrogen and gas alarms;
  - the network and the stream cameras, so someone remote can see the room;
  - parking the robots safely.
  - That is well under the "tens to a few hundred kW" in [`utilities.md`](utilities.md).
- **Exit signs and emergency lights run on their own batteries,** not on the generator. Generator-fed egress lighting
  would be an NEC Article 700 system with its own transfer switch
  ([`egress-and-emergency-info.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md)).
- **Lockout goes downstream of the transfer switch,** or on both sources, and every panel is labelled with each source
  that feeds it ([`lockout-tagout.md` §2.6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/lockout-tagout.md)).
````

#### 344-N10. §3: cylinders once the tank is in

**Why:** the gas bank, the forming-gas choice, restraints, the excess-flow valve and permits
(`vertical-lab/safety/gas-cylinders.md` short answer, §2, §4-6).

**Add after**
````text
- **No oxygen, CO₂ or fuel gases.**
````
**Insert**
````text

**Cylinders, once the tank is in** (PR #318's
[`gas-cylinders.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/gas-cylinders.md)):
- **A gas bank of eight positions:** two argon cylinders on an automatic changeover as the tank's reserve (about
  19 m³, four days of round 11), two nitrogen cylinders as the generator's buffer (about 8.6 m³ each, three first
  purges, and no state inspection, unlike a receiver), one forming gas, and three for swaps and empties. Plus one helium
  cylinder of 2 m³ or less on tray M.
- **Forming gas:** 5 % H₂ in nitrogen, if Inert allows it for the purifier, is non-flammable. The argon blend is
  flammable and would bring a hydrogen detector and an operational permit for its one cylinder.
- **Where:** cylinders stay where the truck leaves them, in or beside receiving or a plant room on the side with the
  grade-level door and the argon pad, and gas reaches the floor by pipe. No cylinder cart enters the MiR aisle or a
  dock.
- **Restraints:** two chains or straps a cylinder, at a third and two thirds of its height (IFC §5303.5.3 asks for one;
  the site is Seismic Design Category D), caps on when not connected, FULL / IN USE / EMPTY tags, and bollards where a
  forklift works near the bank.
- **On the line:** an excess-flow valve where it enters the building, set well above the peak draw (about 30 m³/h for
  ten a day), and a flexible hose loop where it meets each Shuttle.
- **Permits:** the bank's argon and nitrogen hold about 1,300 ft³, under the 6,000 ft³ that needs one. A 1,500 L tank
  (396 gal) is under the 500 gal outdoor cryogen limit; a 2,000 L tank is over it.
````

#### 344-N11. §4: water in, tempered water and drains

**Why:** `vertical-lab/notes/point_of_use.md` §1.3 and §6 (the fixtures, the heater, the drains, no water over powder);
`vertical-lab/safety/hand-wash-sinks.md` §3-5 and question 4 (the count by building size, point-of-use heaters, runs
along the walls, the gray-water pump); `vertical-lab/safety/fire-blanket-burn-kit.md` §4 (the cold burn spray);
`vertical-lab/safety/hydrogen-detection.md` §2 ("Sinks and drains").

**Replace**
````text
  - **The real water need is a plumbed eyewash and safety shower,** tested weekly in #318's upkeep model, plus
    restrooms.
- **Drains.**
  - **No process drain:** the polisher's waste goes to a tank.
  - **Polishing slurry** wants a settling tank.
  - **No powder goes down a drain,** because fine aluminium in water makes hydrogen. The sieves are washed in IPA,
    kept as hazardous waste.
````
**With**
````text
  - **The real water need is emergency water,** tested weekly, plus restrooms (PR #318's
    [`point_of_use.md` §1.3, §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/point_of_use.md)):
    - **three plumbed Guardian G1902 shower and eyewash units:** at the fume hood, and one at each end of the floor, so
      nobody crosses the robots' aisle to reach one;
    - **two hand-wash sinks** with two-head drench hoses, at the powder area's clean side and at the people's door. A
      3,000 ft² building needs one, since its exit is also the powder boundary
      ([`hand-wash-sinks.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hand-wash-sinks.md));
    - a cold hand spray for cooling burns beside the hood's shower, teed off before its mixing valve
      ([`fire-blanket-burn-kit.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/fire-blanket-burn-kit.md)).
  - **Tempered water** (ANSI Z358.1: 60-100 °F). One shower runs 20 gpm for 15 minutes: 300 gal at 85 °F, about
    117 gal of it 140 °F water. So the showers and the drench hoses need **a dedicated heater of about 120 gal at
    140 °F**, with 18 kW of recovery on a 480 V three-phase circuit of about 25 A, in the mechanical room. A tankless
    unit would need about 100 kW in a Utah winter. Each sink's own tap gets **a 4 gal, 120 V point-of-use heater** and
    an ASSE 1070 valve at about 105 °F, so no hot-water loop crosses the floor. Whether a hand sink may share the
    emergency tempered water is a question for EHS.
  - **The runs:** five fixture drops from overhead, run along the walls rather than over the Shuttles, and **no water
    line over a powder station** or the Shuttles' powder trays.
- **Drains.**
  - **No process drain:** the polisher's waste goes to a tank.
  - **Polishing slurry** wants a settling tank.
  - **No powder goes down a drain,** because fine aluminium in water makes hydrogen. The sieves are washed in IPA,
    kept as hazardous waste.
  - **A floor drain under each shower** (three), with a trap primer, and a drain at each sink, trenched to the sanitary
    line. ANSI doesn't ask for shower drains, but 1,100 L landing near metal powder needs somewhere to go
    (`point_of_use.md`'s choice, *ours* there). Every sink is signed HAND WASH ONLY and takes no powder, tools or wipes with powder
    on them. Whether floor drains are wanted at all with powder nearby is open for EHS.
  - **Where the slab can't be cut,** a gray-water pump under a sink, discharging to a line along the wall, if the
    plumbing official accepts it ([`hand-wash-sinks.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hand-wash-sinks.md)).
````

#### 344-N12. §4: how much flammable liquid

**Why:** `vertical-lab/safety/flammable-corrosive-storage.md` §1 ("How the IPA estimate is built", "Totals"), §3, §5.

**Replace**
````text
  - **Altogether under about 20 L (*ours*),** far under the code's 120 gal per control area.
````
**With**
````text
  - **Altogether about 15-20 gal of Class IB flammable liquid** at one alloy a day, counting stock, what is in the
    machines and waste awaiting pickup, and 30-35 gal at ten a day (PR #318's
    [`flammable-corrosive-storage.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/flammable-corrosive-storage.md)).
    That is far under the code's 120 gal per control area (240 in cabinets, 480 sprinklered as well). Stock goes in a
    45 gal flammable cabinet and waste in the hood's solvent cabinet, and none of it in a VLM tray.
````

#### 344-N13. §5: exhaust from the docks and for hydrogen; humidity and the floor

**Why:** `vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` short answer, §5-6, §8 (two systems, flows,
pressures, the wet collector; the 750 CFM of make-up air "already in `needs.md`'s total");
`vertical-lab/safety/hydrogen-detection.md` §6 (the pick-up at the roof's high point);
`vertical-lab/safety/powder-grounding-bonding.md` short answer and §7 (humidity is not a control; the floor).

**Replace**
````text
  - the DED's exhaust;
  - the Shuttles' ventilation, if ducted out.
  - **#318 gives a flow only for the hood.** About 2,000-4,000 CFM in all for round 11, and 4,000-8,000 for ten a day
    (*ours*), each with matching make-up air, heated by gas in winter.
````
**With**
````text
  - the DED's exhaust;
  - the Shuttles' ventilation, if ducted out;
  - **the tray docks' exhaust** (PR #318's
    [`exhausted-enclosures-combitac-exhaust.md` §5-6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md)):
    160 m³/h (94 CFM) a tray, through a dock of its own beside each CombiTac, in two systems that never mix. *Powder*
    trays drop down the Shuttles' columns to a floor header and a wet collector listed for aluminium, outside on the
    exterior wall by the powder room: 640 m³/h (377 CFM) at about 5.8 kPa, on a 3 kW spark-resistant blower. *Fume*
    trays go to their own fan above the roof, 640 m³/h at about 0.9 kPa;
  - **a hydrogen pick-up at the roof's high point,** on spark-resistant fans proven by airflow switches, which run at
    full speed on a hydrogen warning ([`hydrogen-detection.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md)).
  - **#318 gives a flow only for the hood.** About 2,000-4,000 CFM in all for round 11, and 4,000-8,000 for ten a day
    (*ours*), each with matching make-up air, heated by gas in winter. The docks' 750 CFM is inside that.
````

**Replace**
````text
  - powder kept at about 25 % RH in a dehumidified room;
  - the atomizer's enclosure with its own dehumidifier and ducting, as in CB 154.
````
**With**
````text
  - powder kept at about 25 % RH in a dehumidified room;
  - the atomizer's enclosure with its own dehumidifier and ducting, as in CB 154;
  - **so humidity can't be the static control** (PR #318's
    [`powder-grounding-bonding.md` §7](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/powder-grounding-bonding.md)):
    below about 30 % RH most surfaces insulate (NFPA 77). Bonding, conductive containers, footwear and **a
    static-dissipative floor under 10⁸ ohm** do the work. The floor costs about $8,000-21,000 for the powder side, or
    nothing if the bare slab already measures under 10⁸ ohm.
````

#### 344-N14. §6: where the safety equipment's floor comes from

**Why:** the kept-clear squares (`vertical-lab/notes/point_of_use.md` §5, `vertical-lab/safety/hand-wash-sinks.md` §4);
the viewing bay and the gallery (`vertical-lab/safety/visitors.md` short answer, §3); the electrical bay
(`vertical-lab/safety/electrical-safety.md` §3); the exits (`vertical-lab/safety/egress-and-emergency-info.md` §2); the
gas bank (`vertical-lab/safety/gas-cylinders.md` §6); the lift's bay (`vertical-lab/safety/working-at-height.md` §4);
the break room (`vertical-lab/safety/cold-storage-and-food.md` §4). That it all fits inside §6's figures is *ours*.

**Add after**
````text
  - the chargers' 550 mm to each side and 2.8 m in front.
````
**Insert**
````text
- **The safety equipment fits inside these figures** (PR #318's safety docs, 2026-12-01; *ours*: about
  21 m² (36 m² with #452's units and their clear floor) of fixtures on the lab floor, and 50-62 m² (0-9 m² at 3,000 ft²) of rooms and bays):
  - on the lab floor: a 36 in square kept clear at each of the three showers, 30 × 48 in in front of each sink, the
    cabinets and the PPE and spill stations;
  - the electrical bay takes rack N's bays 5 and 6, and each personnel exit takes one bay of the side racking;
  - a 4.5 × 3.0 m viewing bay for visitors, on floor no robot uses;
  - the gas bank (about 2.2 m of wall) and the showers' water heater go in the mechanical room;
  - the lift parks in receiving, on about 2.4 × 3.6 m;
  - a break room of about 100 ft² (170 ft² at ten a day) and a visitor gallery of 200-260 ft² fit in the 1,980 ft² of
    offices, control room and gallery. **The gallery has to touch the lab floor's west end** and look down the aisle.
    [`footprint.py`](footprint.py) draws it in the south-west office block, about 70 ft from the floor, while the
    floor's west end faces the mechanical room: swap them
    ([`visitors.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/visitors.md)).
````

#### 344-N15. §7: the 9.15 m Shuttles

**Why:** `vertical-lab/notes/kardex_height.md` ("Recommendation for the model", "Clearance"); `vertical-lab/vlm.py`
(round 14 comment); `vertical-lab/setup_lab.py` (`Z_CEIL`, `LIGHT`, the routes round the units' backs); the hydrogen
heads' position (`vertical-lab/safety/hydrogen-detection.md` §4); the hose loop (`vertical-lab/safety/gas-cylinders.md`
§6). The ESFR figure for 32 ft is from `kardex_height.md`.

**Add after**
````text
## 7. Ceiling height
````
**Insert**
````text

**Since round 14 (2026-11-20) #318 draws taller Shuttles, so the 16-18 ft below is round 11's.** The two units are now
9.15 m (30 ft 0.2 in) under roof steel at 10.97 m, a 36 ft building
([`notes/kardex_height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/kardex_height.md)):
- **A 9.15 m unit needs** a room at least 9,170 mm tall (Kardex: the unit plus 20 mm), and **31.5 ft to the sprinkler
  deflectors** under NFPA 13's 18 in, or **33.0 ft** under ESFR's 36 in.
- **Under 36 ft** that leaves about 1.8 m (6 ft) between a unit's top and the roof steel. #318 hangs its high-bay
  lights there at 10.2 m, and PR #318's safety docs put hydrogen heads within about 12 in of the deck, in the joist bay
  over each cluster of sources ([`hydrogen-detection.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md)).
- **Under 32 ft** a 9.15 m unit fits only without ESFR: under ESFR the tallest is 8.75 m.
- **The cable tray and the argon line** no longer pass over the Shuttles. They jog round the units' backs at 4.15-4.3 m,
  with a flexible hose loop where a line meets a unit ([`gas-cylinders.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/gas-cylinders.md)).
````

#### 344-N16. §9 Height: what the sites now offer

**Why:** as 344-N15. Tray counts are `footprint.py`'s copy of `scale.py`'s slot rule, re-run here at 9,150 mm (24 a
unit) and on Kardex's 100 mm grid at 10,450 mm (28 a unit) (*ours*).

**Replace**
````text
The lab as drawn needs about 16-18 ft. Every candidate has that:
- **Most have 24-36 ft.**
- **1657 N State St (17-18 ft)** is the tightest, workable if the cable trays and ducts go between the Shuttles rather
  than over them.
- **Provo Manufacturing** has 25 ft only in part of the building.

So height decides only whether the trays could one day go vertical: the 50 ft array, or 13-15 shorter units in a
32-36 ft building ([height table](README.md#height)). It no longer rules anything out for the lab #318 shows.
````
**With**
````text
Round 11's lab needed about 16-18 ft, and every candidate has that. **Since round 14 #318 draws 9.15 m Shuttles,
which need about 31.5 ft clear, or 33 ft under ESFR** ([§7](#7-ceiling-height)):
- **The 36 ft buildings take them:** Springville, Bluffdale, Herriman.
- **The 32 ft buildings take them only without ESFR,** and Holbrook Bldg 5 lists ESFR. Under ESFR the tallest unit
  there is 8.75 m.
- **Lower buildings take the lab with shorter units and fewer trays;** 3.95 m fits anywhere.
  - **1657 N State St (17-18 ft)** is the tightest, workable if the cable trays and ducts go between the Shuttles
    rather than over them.
  - **Provo Manufacturing** has 25 ft only in part of the building.

So height decides how many trays the same floor holds: two 9.15 m units hold 48 by `footprint.py`'s slot rule, against
14 at 3.95 m. The array's 352 trays would take 15 units of 9.15 m, or 13 of 10.45 m at most under 36 ft
([height table](README.md#height)).
````

#### 344-N17. §10: what #318 now covers, and the safety questions

**Why:** eight O₂ monitors in `vertical-lab/notes/safety.md`; the plant-room monitor and the 18 % figure
(`vertical-lab/safety/gas-cylinders.md` short answer, §5). Each safety doc ends with its questions for a safety
professional or the fire marshal.

**Replace**
````text
**Two things #318 doesn't cover that a building would:**
- **No oxygen-depletion monitoring** for its argon and nitrogen. #318 mentions room O₂ sensors only for the hot isostatic
  press it rejected.
````
**With**
````text
**What #318 didn't cover that a building would, and where it stands:**
- **Oxygen-depletion monitoring is now in #318:** eight PureAire O₂ monitors at the argon and nitrogen users and stores
  ([`notes/safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/safety.md)). The
  manifold's monitor moves with the gas bank into a plant room, where one argon cylinder emptying can take the bottom
  2 m of a 20 × 18 ft room to about 18 % O₂ ([`gas-cylinders.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/gas-cylinders.md)).
````

**Add after**
````text
| Argon at about 5, then 50 m³ a day: cylinders, microbulk or bulk | a gas supplier | draft 6 |
````
**Insert**
````text
| The safety questions: a hand sink on the emergency tempered water; floor drains near powder; the H powder room's doors; hydrogen heads at 36 ft; an EPO; anything over the Shuttles' roofs | BYU EHS, the fire marshal, a fire-protection engineer | the last section of each of PR #318's [safety docs](https://github.com/vertical-cloud-lab/byu-vcl/tree/7887575/vertical-lab/safety) |
````

### PR #344 · `facility/utilities.md`

Branch `claude/issue-343-20261112-1951`, read at `13e3002` (byte-identical at `a8c4d41`).

#### 344-U1. §1 table: electricity

**Why:** the electrical bay, its working space, GFCI and the EPO (`vertical-lab/safety/electrical-safety.md` short
answer, §2, §3, §6).

**Replace**
````text
**Hook up** to the city or utility. **Build** the transformers to 400 V (for the European machines) and to 208Y/120 V, the panels, and the UPSs on the trays |
````
**With**
````text
**Hook up** to the city or utility. **Build** the transformers to 400 V (for the European machines) and to 208Y/120 V, 112.5 kVA each, in an electrical bay with NEC 110.26 working space kept off the robots' map; the panels; GFCI near water; two emergency power-off stations at the exits; and the UPSs on the trays ([`electrical-safety.md` §3, §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/electrical-safety.md)) |
````

#### 344-U2. §1 table: standby power

**Why:** the high exhaust in a hydrogen alarm (`vertical-lab/safety/hydrogen-detection.md` §6); egress lighting on
batteries (`vertical-lab/safety/egress-and-emergency-info.md` §4); lock out downstream of the transfer switch
(`vertical-lab/safety/lockout-tagout.md` §2.6); the 30-60 kW figure is `needs.md` §2's.

**Replace**
````text
| **Standby power** | The ventilation of a hazardous (Group H) room, which the code requires on standby power ([README](README.md#codes-that-decide-the-building)); gas and oxygen alarms; controls and network; robots parking safely | Tens to a few hundred kW (*estimate*) | **Build**: a generator and UPSs |
````
**With**
````text
| **Standby power** | The ventilation of a hazardous (Group H) room, which the code requires on standby power ([README](README.md#codes-that-decide-the-building)); the high exhaust once a hydrogen alarm trips; gas, oxygen and hydrogen alarms; controls and network; robots parking safely. Not the exit signs and emergency lights, which run on their own batteries ([`egress-and-emergency-info.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md)) | Tens to a few hundred kW (*estimate*); about 30-60 kW for the #318 lab ([`needs.md`](needs.md#2-electricity)) | **Build**: a generator and UPSs. Lockout goes downstream of the transfer switch ([`lockout-tagout.md` §2.6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/lockout-tagout.md)) |
````

#### 344-U3. §1 table: water

**Why:** the fixtures, the dedicated heater and "never over powder" (`vertical-lab/notes/point_of_use.md` §1.3, §5,
§6); point-of-use heaters and runs along the walls (`vertical-lab/safety/hand-wash-sinks.md` §4-5); the burn spray
(`vertical-lab/safety/fire-blanket-burn-kit.md` §4); the break-room sink (`vertical-lab/safety/cold-storage-and-food.md`
§4).

**Replace**
````text
| **Water** | Sinks, eyewashes and safety showers, the polisher, top-up for the wire EDM's deionised water, and the sprinklers | Small for the process | **Hook up** to the city main. **Build** backflow preventers, a tempered-water mix for the showers and eyewashes, and a small RO/DI unit. Ask for the fire flow at the address: sprinklers in the array or racks may need a fire pump |
````
**With**
````text
| **Water** | Three emergency shower and eyewash units (Guardian G1902), two hand-wash sinks with drench hoses, a cold hand spray for burns, a break-room sink, the polisher, top-up for the wire EDM's deionised water, and the sprinklers ([`needs.md` §4](needs.md#4-water-and-other-liquids)) | Small for the process. One shower runs 20 gpm for 15 minutes | **Hook up** to the city main. **Build** backflow preventers; **tempered water** for the showers and the drench hoses from a dedicated heater of about 120 gal at 140 °F (18 kW at 480 V), through a thermostatic mixing valve at each; a 4 gal point-of-use heater at each hand-wash sink; drops along the walls, never over powder or the Shuttles; and a small RO/DI unit ([`point_of_use.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/point_of_use.md), [`hand-wash-sinks.md` §4-5](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hand-wash-sinks.md)). Ask for the fire flow at the address: sprinklers in the array or racks may need a fire pump |
````

#### 344-U4. §1 table: sewer

**Why:** the showers' floor drains (*ours* in `vertical-lab/notes/point_of_use.md` §5, "Floor drain under each
shower"); the trench, the wet wall and the gray-water pump (`vertical-lab/safety/hand-wash-sinks.md` §5).

**Replace**
````text
| **Sewer** | Sinks, the polisher, cleaning | Small | **Hook up**, under the sewer district's rules for non-domestic wastewater ([§2](#2-who-supplies-the-outside-utilities-by-city)). **Build** a settling tank or filter for polishing slurry.
````
**With**
````text
| **Sewer** | Sinks, a floor drain under each of the three showers, the polisher, cleaning | Small | **Hook up**, under the sewer district's rules for non-domestic wastewater ([§2](#2-who-supplies-the-outside-utilities-by-city)). **Build** a settling tank or filter for polishing slurry, and the drains: trenches in the slab from the sinks and the showers to the sanitary line, a sink backed onto the restroom core's wet wall where the exit is near it, or a gray-water pump where the slab can't be cut, if the plumbing official accepts it ([`hand-wash-sinks.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hand-wash-sinks.md)).
````

#### 344-U5. §1 table: exhaust, dust collection, gas and oxygen monitoring, fire protection

**Why:** the docks' two systems and the wet collector (`vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md`
short answer, §6, §8); the hydrogen pick-up and spark-resistant fans (`vertical-lab/safety/hydrogen-detection.md` §6);
rooftop units 15 ft from the edge and calibration tubes (`vertical-lab/safety/working-at-height.md` short answer, §3);
eight O₂ monitors (`vertical-lab/notes/safety.md`); hydrogen heads (`hydrogen-detection.md` short answer, §4); the
alarm's lab side, lighting and the key box (`vertical-lab/safety/egress-and-emergency-info.md` short answer, §4-6).

**Replace**
````text
| **Exhaust and make-up air** | Fume hoods, the downdraft sieving enclosure, local exhaust at the atomizers and the printers' powder stations, and about 7 kW of heat in each VLM (700-4,200 m³/h of ventilation per VLM, #331) | Likely the largest fit-out item | **Build**: fans, ducts and heated make-up air units. Warehouse roofs often can't carry them, so they may have to stand on the ground ([README](README.md#everything-else-a-building-has-to-provide)) |
| **Dust collection** | Sieving, powder handling, depowdering the printers | | **Build**: a listed wet-type collector indoors, or a collector outside the building (IFC chapter 22, [README](README.md#codes-that-decide-the-building)) |
````
**With**
````text
| **Exhaust and make-up air** | Fume hoods, the downdraft sieving enclosure, local exhaust at the atomizers and the printers' powder stations, about 7 kW of heat in each VLM (700-4,200 m³/h of ventilation per VLM, #331), the tray docks' *fume* system (640 m³/h to a fan above the roof), and a hydrogen pick-up at the roof's high point | Likely the largest fit-out item | **Build**: fans, ducts and heated make-up air units. Spark-resistant fans, each proven by an airflow switch, wherever hydrogen or powder can reach them ([`hydrogen-detection.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md)). Warehouse roofs often can't carry them, so they may have to stand on the ground ([README](README.md#everything-else-a-building-has-to-provide)); on the roof, keep them 15 ft from the edge ([`working-at-height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md)) |
| **Dust collection** | Sieving, powder handling, depowdering the printers, and the powder trays' dock exhaust | 640 m³/h (377 CFM) at about 5.8 kPa for the docks ([`exhausted-enclosures-combitac-exhaust.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md)) | **Build**: a listed wet-type collector indoors, or a collector outside the building (IFC chapter 22, [README](README.md#codes-that-decide-the-building)). For the docks: a wet collector listed for aluminium, outside on the exterior wall by the powder room; a DN100 passive isolation flap valve where the header leaves the building; a spark-resistant blower on its clean side; interlocks so nothing runs without water and airflow; the sump vented for hydrogen; sludge out daily as hazardous waste. Dedicated to aluminium: the Cu alloys need their own (AA F-1) |
````

**Replace**
````text
| **Gas and oxygen monitoring** | Wherever argon or nitrogen can collect: the powder room, gloveboxes, any pit under the array | | **Build**. CB 154 needed an O₂ detector ([#31](https://github.com/vertical-cloud-lab/byu-vcl/issues/31)) |
| **Fire protection** | The building, the array, the powder | | **Hook up** to the building's sprinklers and alarm. **Build** the changes for lab rooms, Class D extinguishers, and the array's own nitrogen system, since NFPA 13 limits ceiling-only ESFR heads to 45 ft ceilings ([README](README.md#codes-that-decide-the-building)) |
````
**With**
````text
| **Gas and oxygen monitoring** | Wherever argon or nitrogen can collect: the powder room, gloveboxes, the gas bank's room, any pit under the array. Hydrogen wherever wet aluminium powder can occur | Eight PureAire O₂ monitors in #318 ([`notes/safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/safety.md)); hydrogen heads within about 12 in of the roof deck, 5, 7 or 9 by building size (3,000, 6,000 or 10,000 ft²), and a ppm sensor in each Shuttle's top ([`hydrogen-detection.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md)) | **Build**. CB 154 needed an O₂ detector ([#31](https://github.com/vertical-cloud-lab/byu-vcl/issues/31)). Choose hydrogen heads with a calibration tube down to about 5 ft, so a 36 ft roof doesn't mean a lift every six months ([`working-at-height.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md)) |
| **Fire protection** | The building, the array, the powder | | **Hook up** to the building's sprinklers and alarm. **Build** the changes for lab rooms, Class D extinguishers, and the array's own nitrogen system, since NFPA 13 limits ceiling-only ESFR heads to 45 ft ceilings ([README](README.md#codes-that-decide-the-building)). **Build** the alarm's lab side too: a pull station inside each exit, horns and strobes in every room, a relay that switches every light on, battery emergency lights and exit signs, and a key box for the fire department ([`egress-and-emergency-info.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md)) |
````

#### 344-U6. §4 costs: the safety equipment

**Why:** one de-duplicated total for the whole safety batch (placeholders, settled later) and the three largest items
with their own sources: the heater (`vertical-lab/notes/point_of_use.md` §5, "building work"), the wet collector
(`vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` §8), hydrogen detection
(`vertical-lab/safety/hydrogen-detection.md` short answer). The fire-alarm figure is
`vertical-lab/safety/egress-and-emergency-info.md`'s short answer.

**Add after**
````text
| 480 V switchboard, 2,000-4,000 A | not found | switchgear averaged 44 weeks in 2025 | [README](README.md#3-renovate-or-build) |
````
**Insert**
````text
| Safety equipment for the #318 lab, all of it: emergency water, sinks, detection, exits and alarms, the docks' exhaust and its wet collector, lockout, the gas bank, PPE and the rest | about $615,000 ($446,000-788,000) one-time and $35,000 ($23,000-47,000) a year in cash, plus staff time (about $76,000 once and $93,000 a year, more than half of the yearly part someone on call round the clock) | weeks, apart from the electrical items above | [PR #318's safety docs](https://github.com/vertical-cloud-lab/byu-vcl/tree/7887575/vertical-lab/safety), 2026-12-01 (estimates, de-duplicated) |
| Tempered-water heater for the emergency showers, about 120 gal at 140 °F, 18 kW | about $9,000 (estimate) | | [`point_of_use.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/point_of_use.md) |
| Wet dust collector listed for aluminium, about 640 m³/h | about $20,000-30,000 | | [`exhausted-enclosures-combitac-exhaust.md` §8](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md) (Diversitech WX-1200 at $23,332, snippet) |
| Hydrogen detection for the #318 floor, installed | about $30,000-60,000, and $3,000-6,000 a year to calibrate | | [`hydrogen-detection.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md) |
| Fire-alarm work for the lab rooms | $1-7/ft² (vendor guides) | | [`egress-and-emergency-info.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md) |
````

#### 344-U7. §5 tour list: water and people, and the roof

**Why:** a wet wall shared by the exit sink and the break room (`vertical-lab/safety/hand-wash-sinks.md` §5,
`vertical-lab/safety/cold-storage-and-food.md` §4); a built office as the break room in a small unit (the same, §4);
personnel doors at both ends (`vertical-lab/safety/egress-and-emergency-info.md` §2); roof access
(`vertical-lab/safety/working-at-height.md` short answer, §5).

**Add after**
````text
   and who the neighbours are ([`zoning-and-safety.md`](zoning-and-safety.md#4-what-else-to-look-for-in-a-building)).
````
**Insert**
````text
9. **Where water and people go:** a restroom core whose wet wall the lab exit's hand-wash sink and a break room could
   share, a built office to use as the break room in a small unit, and room for personnel doors at both ends of the
   floor, since roll-up doors don't count as exits (PR #318's
   [`hand-wash-sinks.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hand-wash-sinks.md),
   [`cold-storage-and-food.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/cold-storage-and-food.md),
   [`egress-and-emergency-info.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md)).
10. **Roof access:** a roof ladder or hatch, with a ladder safety system if the ladder is over 24 ft (1910.28(b)(9)),
    and room for rooftop units 15 ft from the edge (1910.28(b)(13)). Adding them costs about $2,000-5,000
    ([`working-at-height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md)).
````

### PR #344 · `facility/zoning-and-safety.md`

Branch `claude/issue-343-20261112-1951`, read at `13e3002` (byte-identical at `a8c4d41`).

#### 344-Z1. Short answer: safety systems, and the 36 ft building

**Why:** the batch's systems, each from its own doc (hydrogen: `vertical-lab/safety/hydrogen-detection.md`; gas bank:
`vertical-lab/safety/gas-cylinders.md`; showers and sinks: `vertical-lab/notes/point_of_use.md`,
`vertical-lab/safety/hand-wash-sinks.md`; exits, lighting, pull stations: `vertical-lab/safety/egress-and-emergency-info.md`;
EPO: `vertical-lab/safety/electrical-safety.md` §6; break room: `vertical-lab/safety/cold-storage-and-food.md` §4;
gallery: `vertical-lab/safety/visitors.md` §3; lockout: `vertical-lab/safety/lockout-tagout.md`). The unit count at
9.15 m (15 for 352 trays) and at 10.45 m (13) is `footprint.py`'s slot rule re-run (*ours*); the 9.15 m height is
`vertical-lab/notes/kardex_height.md`'s.

**Replace**
````text
  - **For the powder:** a powder room on an exterior wall, inerted handling, dust collection outside, grounding, and
    Class D extinguishers and dry sand, never water.
  - **For the gases:** oxygen monitors, and the array's own gas suppression (argon rather than nitrogen where trays hold
    magnesium).
  - **For the rest:** robot guarding and emergency stops, standby power for exhaust and alarms, and remote alarms that
    put the lab in a safe state.
````
**With**
````text
  - **For the powder:** a powder room on an exterior wall, inerted handling, dust collection outside, grounding, and
    Class D extinguishers and dry sand, never water. Hydrogen detection wherever wet powder can occur.
  - **For the gases:** oxygen monitors, a restrained gas bank, and the array's own gas suppression (argon rather than
    nitrogen where trays hold magnesium).
  - **For people:** three emergency showers on tempered water, hand-wash sinks at the powder exits, two personnel exits
    with emergency lighting, a pull station and an emergency power-off at each, a break room outside the lab zone, and
    a visitor gallery behind glass.
  - **For the rest:** robot guarding and emergency stops, lockout points, standby power for exhaust and alarms, and
    remote alarms that put the lab in a safe state.
````

**Replace**
````text
  - **36 ft is enough:** 13 shorter Shuttles hold the same 352 trays.
````
**With**
````text
  - **36 ft is enough:** 13 shorter Shuttles of 10.45 m hold the same 352 trays, or 15 at the 9.15 m #318 now draws
    its own two units at.
````

#### 344-Z2. §2 UOSH: which parts of 1910 matter

**Why:** where the Lab Standard applies, station by station (`vertical-lab/safety/chemical-hygiene-plan.md` short
answer, §1); lockout (`vertical-lab/safety/lockout-tagout.md` short answer); respirators required, not voluntary
(`vertical-lab/safety/respiratory-protection.md` short answer, §3); ACGIH limits, the survey and noise
(`vertical-lab/safety/exposure-monitoring.md` short answer, §2.2, §3-4); 1910.151(c) (`vertical-lab/notes/point_of_use.md`
§1.1); 1910.141(g) (`vertical-lab/safety/cold-storage-and-food.md` §3); exit routes
(`vertical-lab/safety/egress-and-emergency-info.md` §3); lifts and roof ladders (`vertical-lab/safety/working-at-height.md`
§5); working space and qualified persons (`vertical-lab/safety/electrical-safety.md` §3, §8).

**Replace**
````text
  powder and bulk gases fall under hazard communication: SDSs, labels and training. The etching and polishing bench may
  count as a laboratory, which needs a chemical hygiene plan, as CB 154 has
  ([1910.1450](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450)).
````
**With**
````text
  powder and bulk gases fall under hazard communication: SDSs, labels and training. The two hoods, the electrolytes,
  the doser's charges, the characterization and metallography trays and resin printing count as a laboratory, which
  needs a chemical hygiene plan, as CB 154 has
  ([1910.1450](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450)). One plan for the whole
  floor can be both: the chemical hygiene plan for those stations and the written hazard communication program for the
  rest ([`chemical-hygiene-plan.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/chemical-hygiene-plan.md)).
````

**Replace**
````text
- **Lockout/tagout (1910.147):** a written energy-control procedure for every robot, Shuttle, wire EDM, atomizer and
  printer.
- **Respirators (1910.134):** if anyone wears one for powder handling or filter changes, a written program, medical
  evaluation and fit testing.
- **Exposure limit:** aluminium metal dust, 15 mg/m³ total and 5 mg/m³ respirable, 8-hour average
  ([Table Z-1](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1000TABLEZ-1), snippet).
````
**With**
````text
- **Lockout/tagout (1910.147):** a written energy-control procedure for every robot, Shuttle, wire EDM, atomizer and
  printer, about 40 of them from one template. New machines must accept a lock, so the gaps go into the purchase
  specs: a padlockable switch on each tray's UPS, which keeps a pulled tray live for 19-360 minutes, and an isolation
  board per Shuttle at floor level ([`lockout-tagout.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/lockout-tagout.md)).
- **Respirators (1910.134):** required, not voluntary, for the tasks that open a powder path, since the atomizer SOP
  already asks for a full-face P3. So a written program, medical evaluation and an annual fit test for two or three
  wearers, best as an annex to BYU's or the U's program
  ([`respiratory-protection.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/respiratory-protection.md)).
- **Exposure limit:** aluminium metal dust, 15 mg/m³ total and 5 mg/m³ respirable, 8-hour average
  ([Table Z-1](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1000TABLEZ-1), snippet). ACGIH's
  TLVs bind first: aluminium 1 mg/m³ respirable, and for some alloys manganese or copper before aluminium. A baseline
  survey by an industrial hygienist costs about $25,000. Noise probably stays under 1910.95's 85 dBA trigger, and the
  survey settles it ([`exposure-monitoring.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/exposure-monitoring.md)).
- **Eyewash and showers (1910.151(c)):** where corrosives are handled: at the fume hood, for Weck's reagent
  ([`point_of_use.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/point_of_use.md)).
- **Sanitation (1910.141(g)):** no eating, drinking or food storage in the lab zone, so a break room outside it
  ([`cold-storage-and-food.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/cold-storage-and-food.md)).
- **Exit routes (1910.36-1910.37):** kept clear, so no robot parks, waits or charges in one
  ([`egress-and-emergency-info.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md)).
- **Walking-working surfaces and aerial lifts (1910 subpart D, 1910.67):** ceiling work at 36 ft from a rented scissor
  lift, with training, a barricade the robots respect, and a second person on the floor for rescue
  ([`working-at-height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md)).
- **Electrical (1910.303(g)(1), 1910.332):** working space kept clear in front of panels, and only trained, qualified
  people working on them ([`electrical-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/electrical-safety.md)).
````

#### 344-Z3. §3 Metal powder: the powder room's doors and fittings; the collector; ignition control

**Why:** an H room's 25 ft common path, outward doors with panic hardware and the alarm at its doors
(`vertical-lab/safety/egress-and-emergency-info.md` §2, "The powder room, if it's an H room", §5); the sink on its clean
side (`vertical-lab/safety/hand-wash-sinks.md` §3); the respirator cabinet (`vertical-lab/safety/respiratory-protection.md`
§5); a hydrogen head at its ceiling (`vertical-lab/safety/hydrogen-detection.md` §4); a ducted balance enclosure
(`vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` §8); no fridge (`vertical-lab/safety/cold-storage-and-food.md`
short answer); no lift (`vertical-lab/safety/working-at-height.md` §4). The collector:
`exhausted-enclosures-combitac-exhaust.md` §6. Ignition control: `vertical-lab/safety/powder-grounding-bonding.md` short
answer; hot work: `vertical-lab/safety/fire-blanket-burn-kit.md` §6.

**Add after**
````text
| **A powder room on an exterior wall**, behind fire barriers. Below the quantity limits it is one of up to four control areas on the ground floor, with 1-hour barriers; above them it becomes a Group H-2 or H-3 room | IFC §5003.8.3 and Table 5003.8.3.2 ([UpCodes](https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions)); H-room rules in [README](README.md#codes-that-decide-the-building). The figure already puts it on an outside wall |
````
**Insert**
````text
| **The powder room's doors and fittings.** As an H room, every point within 25 ft of a door: `small-high-bay.md`'s 440 ft² room manages with one door if it is about 30 × 15 ft, and its 1,008 ft² room needs two. Doors that swing out, with panic hardware, and an emergency alarm outside each. On its clean side, a hand-wash sink and a respirator cabinet. Inside, a hydrogen head at its ceiling over the stock and a ducted balance enclosure for weighing by hand; no fridge and no lift | IBC Table 1006.2.1, §1010.1.2.1, §1010.2.9; IFC §5004.9 ([`egress-and-emergency-info.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md)); PR #318's [`hand-wash-sinks.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hand-wash-sinks.md), [`respiratory-protection.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/respiratory-protection.md), [`hydrogen-detection.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md) |
````

**Replace**
````text
A wet collector interlocked so the process can't run without exhaust and water, and its sump vented for hydrogen when it stops | IFC chapter 22 ([README](README.md#codes-that-decide-the-building)); AA F-1 pp. 4-6 |
````
**With**
````text
A wet collector interlocked so the process can't run without exhaust and water, and its sump vented for hydrogen when it stops. For #318: the powder trays' dock exhaust, 640 m³/h, down the Shuttles' columns to a DN100 floor header, through a passive isolation flap valve where it leaves the building, to a wet collector listed for aluminium on the exterior wall by the powder room, used for aluminium only | IFC chapter 22 ([README](README.md#codes-that-decide-the-building)), §2203.3.1.1; AA F-1 pp. 4-6; [`exhausted-enclosures-combitac-exhaust.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md) |
````

**Replace**
````text
| **Ignition control:** every conductive part bonded and grounded, a static-dissipative floor and antistatic clothing, electrical gear rated for the area classification, non-sparking tools, hot-work permits | IFC chapter 22 and NFPA 70 ([README](README.md#codes-that-decide-the-building)); SDS; AA F-1 pp. 4, 6 |
````
**With**
````text
| **Ignition control:** every conductive part bonded and grounded, a static-dissipative floor and antistatic clothing, electrical gear rated for the area classification, non-sparking tools, hot-work permits. In numbers: metal bonds 10 ohm or less, any conductor 1 megohm or less to ground, people 10⁶-10⁸ ohm through footwear and floor, the floor under 10⁸ ohm. Conductive, covered containers for every aluminium lot, and bonds read after each robot or tray movement. Humidity is no help at 25 % RH | IFC chapter 22 and NFPA 70 ([README](README.md#codes-that-decide-the-building)); SDS; AA F-1 pp. 4, 6; NFPA 77, NFPA 484 (2015) 12.4.1.4 and NFPA 660 ([`powder-grounding-bonding.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/powder-grounding-bonding.md)); hot work, IFC chapter 35 and NFPA 51B ([`fire-blanket-burn-kit.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/fire-blanket-burn-kit.md)) |
````

#### 344-Z4. §3 Water and aluminium: hydrogen detection

**Why:** `vertical-lab/safety/hydrogen-detection.md` short answer, §4-6 (recommended; no code found requires it).

**Add after**
````text
- **Wet sludge and polishing slurry** kept in vented containers and settled before anything reaches a drain
  ([`utilities.md`](utilities.md)).
````
**Insert**
````text
- **Hydrogen detection where wet powder can occur,** recommended, since no code found requires it
  ([`hydrogen-detection.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md)):
  %LEL heads within about 12 in of the roof deck, one over each cluster of sources (5, 7 or 9 by building size), and a ppm
  sensor in the top of each Shuttle, whose chilled-water docks sit beside trays of powder. A warning at 10 % of the
  LEL runs the high exhaust at full speed, shuts that Shuttle's chilled water and stops its docking. An alarm at 25 %
  (IFC §916.8's default) cuts its power from outside the unit and sends people out. Leak sensors at each Shuttle's
  riser shut its water before hydrogen can form.
````

#### 344-Z5. §3 Argon and nitrogen: the gas bank

**Why:** `vertical-lab/safety/gas-cylinders.md` short answer, §4-6 (bank, restraints, carts, forming gas, the plant
room's monitor, the excess-flow valve).

**Replace**
````text
- **The bulk tank outside**, at the code's setbacks, with relief valves, an emergency shut-off where the line enters the
  building, labelled piping, and every cylinder chained (IFC §5303.5.3, [README](README.md#codes-that-decide-the-building)).
````
**With**
````text
- **The bulk tank outside**, at the code's setbacks, with relief valves, an emergency shut-off where the line enters the
  building, an excess-flow valve behind it, labelled piping, and every cylinder chained (IFC §5303.5.3, [README](README.md#codes-that-decide-the-building)).
- **Indoors, a gas bank of eight positions** where the truck leaves the cylinders (reserve argon, the N₂ generator's
  buffer, forming gas, swaps). Two chains a cylinder at a third and two thirds of its height, caps on, FULL / IN USE /
  EMPTY tags, bollards near forklifts, and no cylinder cart in the robots' aisle. A plant room holding the bank gets its
  own O₂ monitor 12 in up, alarming at the door. Forming gas as 5 % H₂ in nitrogen keeps the lab free of flammable gas
  ([`gas-cylinders.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/gas-cylinders.md)).
````

#### 344-Z6. §3 Fire: the alarm's lab side, exits and emergency information

**Why:** `vertical-lab/safety/egress-and-emergency-info.md` short answer, §2-7 (exits, lighting, pull stations, horns
and strobes, the robots and Shuttles on an alarm, maps, door cards, assembly point, phone, key box).

**Replace**
````text
- **A fire alarm monitored round the clock,** reporting into the lab's own dashboard as well.
````
**With**
````text
- **A fire alarm monitored round the clock,** reporting into the lab's own dashboard as well. Its lab side
  ([`egress-and-emergency-info.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md)):
  a pull station inside every exit, horns and strobes in every room, and a relay that switches every light on, starts
  the MiR fleet's evacuation zones so every robot leaves the exit routes, and has each Shuttle put its tray away and
  close its shutter. Nothing restarts without a person on site.
- **Exits and emergency information:** two 36 in side-hinged personnel exits at the ends of the main aisle (the dock and
  grade-level doors don't count), routes that never pass through the powder room or receiving, battery drivers in about
  a third of the high-bay lights and an exit sign inside each exit, evacuation maps and door cards at the doors, an
  assembly point at least 100 ft out, a wired phone that dials 911, and a key box with a pre-plan for the fire
  department.
````

#### 344-Z7. §3 Chemicals: liquids, emergency water, food

**Why:** `vertical-lab/safety/flammable-corrosive-storage.md` short answer, §1, §3-5; `vertical-lab/notes/point_of_use.md`
§1.3; `vertical-lab/safety/hand-wash-sinks.md` short answer; `vertical-lab/safety/cold-storage-and-food.md` short answer.

**Replace**
````text
- **IPA in flammable-liquid cabinets,** well under its 120 gal limit per control area
  ([README](README.md#codes-that-decide-the-building)).
- **Eyewash stations and safety showers** (the SDS asks for them), spill kits, and a waste accumulation area.
````
**With**
````text
- **IPA in flammable-liquid cabinets,** well under its 120 gal limit per control area
  ([README](README.md#codes-that-decide-the-building)): about 15-20 gal on hand, 30-35 at ten a day, in a 45 gal
  cabinet and the hood's solvent cabinet, and none in a VLM tray. Weck's reagent and its oxidizer in a cabinet of their
  own, apart from the acids ([`flammable-corrosive-storage.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/flammable-corrosive-storage.md)).
- **Eyewash stations and safety showers** (the SDS asks for them): three plumbed combination units on tempered water,
  one at the fume hood and one at each end of the floor, and hand-wash sinks with drench hoses at the powder exits
  ([`point_of_use.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/point_of_use.md),
  [`hand-wash-sinks.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hand-wash-sinks.md)).
  Spill kits, and a waste accumulation area.
- **No food or drink in the lab zone** (1910.141(g)), a break room outside it, and a lab fridge listed for flammable
  storage if anything flammable is kept cold ([`cold-storage-and-food.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/cold-storage-and-food.md)).
````

#### 344-Z8. §3 Electrical and seismic; running it remotely

**Why:** `vertical-lab/safety/electrical-safety.md` short answer, §2-6; remote operators and the on-call gap:
`vertical-lab/safety/egress-and-emergency-info.md` short answer, §8.

**Replace**
````text
- **An arc-flash study and labels** (NFPA 70E) once the switchboard is in, and ground-fault protection near water.
````
**With**
````text
- **An arc-flash study and labels** (NFPA 70E) once the switchboard is in, and ground-fault protection near water.
  For #318 ([`electrical-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/electrical-safety.md)):
  the transformers and panels in an electrical bay with NEC 110.26 working space kept off the robots' map, GFCI at the
  receptacles beside the showers, the chiller and the EDM, the Shuttles' disconnect handles at about 1.5 m, a TWO
  SOURCES label on every tray with a UPS, and two emergency power-off stations at the exits that cut process power
  while the exhaust, lights, O₂ monitors, fire alarm and network stay on.
````

**Replace**
````text
- **Someone reachable round the clock** when it runs lights-out, and a key box for the fire department.
````
**With**
````text
- **Someone reachable round the clock** when it runs lights-out, and a key box for the fire department. #318 has
  neither an on-call rota nor a camera that sees a door yet. A remote operator who sees an alarm touches nothing, looks
  at the cameras and calls the lab's own local dispatch centre, since 911 from another city reaches that city's
  ([`egress-and-emergency-info.md` §8](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md)).
````

#### 344-Z9. §4: the 36 ft paragraph

**Why:** the model's 9.15 m units and their clearances (`vertical-lab/notes/kardex_height.md`); 15 units of 9.15 m and
13 of 10.45 m for 352 trays, and the 15-unit array's 23.8 × 7.4 m (1,911 ft²), are `footprint.py`'s rules re-run
(*ours*).

**Replace**
````text
offer, which matches #344: nothing near BYU is listed taller. Under 36 ft the array becomes 13 Shuttles at 10.5 m
instead of 8 at 15.15 m, for the same 352 trays on about 1,700 ft² ([README](README.md#height)). And 20,000 ft² holds
````
**With**
````text
offer, which matches #344: nothing near BYU is listed taller. #318 now draws its own two Shuttles 9.15 m tall under
36 ft ([`needs.md` §7](needs.md#7-ceiling-height)), which needs the sprinkler deflectors at 31.5 ft or higher (33 ft
under ESFR) and leaves about 6 ft to the roof steel. Under 36 ft the array becomes at most 13 Shuttles of 10.45 m
instead of 8 at 15.15 m, for the same 352 trays on about 1,700 ft², or 15 on about 1,900 ft² at the lab's own 9.15 m
([README](README.md#height)). And 20,000 ft² holds
````

#### 344-Z10. §4 table: doors, roof access, offices and restrooms, a view for visitors

**Why:** exits (`vertical-lab/safety/egress-and-emergency-info.md` §2); roof access
(`vertical-lab/safety/working-at-height.md` short answer, §5); a built office and a wet wall
(`vertical-lab/safety/cold-storage-and-food.md` §4, `vertical-lab/safety/hand-wash-sinks.md` §5); the gallery and its
glazing (`vertical-lab/safety/visitors.md` §3, §8).

**Add after**
````text
| **The roof** | Steel joists and metal deck (Type IIB), able to carry exhaust fans and make-up air units, or ground space for them |
````
**Insert**
````text
| **Roof access** | A roof ladder or hatch with a ladder safety system and a rail, and room for rooftop units 15 ft from the edge | Fans and make-up air units are serviced on the roof, monthly to yearly. A fixed ladder over 24 ft needs a ladder safety system (1910.28(b)(9)), and rooftop units go 15 ft from an unguarded edge (1910.28(b)(13)). Adding them costs about $2,000-5,000 ([`working-at-height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md)) | the tour |
````

**Replace**
````text
| **Columns, doors, docks** | 50 ft or more between columns; two dock-high doors and one grade-level door of at least 14 × 16 ft | Robot paths and the array's rows; the EOS and the Meltio cell arrive whole ([README](README.md#everything-else-a-building-has-to-provide)) | the listing |
| **Office and restrooms already built** | About 1,500-2,500 ft² (*estimate*) | Saves part of the fit-out | the tour |
````
**With**
````text
| **Columns, doors, docks** | 50 ft or more between columns; two dock-high doors and one grade-level door of at least 14 × 16 ft; **personnel doors at both ends of the floor**, or walls they can be cut into | Robot paths and the array's rows; the EOS and the Meltio cell arrive whole ([README](README.md#everything-else-a-building-has-to-provide)). Roll-up doors don't count as exits, and from about 6,000 ft² the code wants two side-hinged ones ([`egress-and-emergency-info.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md)) | the listing; the floor plan |
| **Office and restrooms already built** | About 1,500-2,500 ft² (*estimate*), with the restroom core's wet wall near the lab's exit | Saves part of the fit-out. A built office makes the break room without a new room-in-a-room under the 36 ft roof, and a wet wall saves trenching the slab for the exit's hand-wash sink and the break room's sink ([`cold-storage-and-food.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/cold-storage-and-food.md), [`hand-wash-sinks.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hand-wash-sinks.md)) | the tour |
| **A view for visitors** | A wall at one end of the main aisle where a glazed gallery can stand, outside the lab | Most visitors see the lab from behind glass, with no PPE. The glazing is safety glazing, and fire-rated if that wall is a fire barrier: about $3,700-6,600, or $12,300-24,600 rated ([`visitors.md` §3, §8](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/visitors.md)) | the floor plan |
````

### PR #344 · `facility/sites.md`

Branch `claude/issue-343-20261112-1951`, read at `13e3002`. At `a8c4d41` the file only gains a bullet about the
2026-11-28 request; the blocks below match both.

#### 344-S1. The height table's 36 ft row

**Why:** #318 has drawn its Shuttles 9,150 mm tall since round 14 (2026-11-20), under roof steel at 10.97 m
(`vertical-lab/vlm.py` `UNIT_H`, `vertical-lab/setup_lab.py` `Z_CEIL`, `vertical-lab/notes/kardex_height.md`). Several
safety docs copied "10.5 m" from this row (now fixed on PR #318's branch: `vertical-lab/safety/out/heights_recheck.md`). By `footprint.py`'s copy of `scale.py`'s slot rule, re-run here (*ours*): a
9.15 m unit holds 24 trays, so 352 trays take 15 units (23.8 × 7.4 m, 1,911 ft²); on Kardex's grid (2,550 mm plus
whole 100 mm steps, the rounding `kardex_height.md` notes) the tallest under 36 ft with 18 in kept is 10,450 mm, 28
trays, still 13 units. The other rows' unit counts don't change on the grid.

**Replace**
````text
| 36 ft | 13 × 10.5 m | none in Lehi; Springville, Bluffdale, Herriman |
````
**With**
````text
| 36 ft | 13 × 10.45 m at most; 15 × 9.15 m at the height of #318's own two units since round 14 | none in Lehi; Springville, Bluffdale, Herriman |
````

#### 344-S2. What follows: the lab's own Shuttles, the roof and the sprinklers

**Why:** `vertical-lab/notes/kardex_height.md` ("Recommendation for the model": 9,170 mm room, 31.5 ft and 33.0 ft to
the deflectors, 8,750 mm under ESFR at 32 ft, Holbrook Bldg 5 lists ESFR; "Clearance"); `vertical-lab/setup_lab.py`
(roof steel 10.97 m, lights at 10.2 m, the routes round the units' backs); hydrogen heads within about 12 in of the deck
(`vertical-lab/safety/hydrogen-detection.md` §4).

**Replace**
````text
Kardex's price per unit and upkeep, which draft 2 asks for. The lab floor's own two Shuttles are 3.95 m and fit
anywhere.
````
**With**
````text
Kardex's price per unit and upkeep, which draft 2 asks for.

**The lab floor's own two Shuttles are 9.15 m (30 ft) since #318's round 14** (2026-11-20), drawn under roof steel at
10.97 m, a 36 ft building
([`kardex_height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/kardex_height.md)):
- **What a 9.15 m unit needs:** a room at least 9,170 mm tall (Kardex: the unit plus 20 mm), and the sprinkler
  deflectors at 31.5 ft or higher with NFPA 13's 18 in, or 33.0 ft with ESFR's 36 in.
- **Under 36 ft** that leaves about 1.8 m (6 ft) between a unit's top and the roof steel, for the sprinklers, the
  high-bay lights at 10.2 m and the hydrogen heads PR #318's safety docs put within about 12 in of the deck. The cable
  tray and the argon line go round the units' backs at 4.15-4.3 m, not over them.
- **Under 32 ft** a 9.15 m unit fits only without ESFR. Under ESFR the tallest is 8.75 m (23 trays), and Holbrook
  Bldg 5 lists ESFR.
- **Lower buildings** take the lab with shorter units and fewer trays; 3.95 m fits anywhere.
- **Kardex's grid** runs from 2,550 mm in whole 100 mm steps, so the tallest unit under 36 ft is 10.45 m (28 trays),
  not 10.5 m. It still takes 13 units, and the other rows' counts don't change.
````

### PR #344 · `facility/README.md`

Branch `claude/issue-343-20261112-1951`, read at `13e3002`; the stacked branch's copy at `a8c4d41` has the same lines.
This is the height table `sites.md` takes its rows from.

#### 344-R1. Summary, height table and the lab floor's Shuttles

**Why:** as 344-S1 and 344-S2 (`vertical-lab/notes/kardex_height.md`; the slot rule re-run, *ours*).

**Replace**
````text
    more, shorter units (13 units at 10.5 m under 36 ft, or 15 at 9.2 m under 32 ft) for the same 352 trays.
````
**With**
````text
    more, shorter units (at most 13 of 10.45 m under 36 ft, or 15 at the 9.15 m of #318's own units; 15 of 9.2 m
    under 32 ft) for the same 352 trays.
````

**Replace**
````text
- **The lab floor's two Shuttles** are 3.95 m (under 13 ft), and PR #331's site table asks for at least 4.0 m. Any
  warehouse clears that.
````
**With**
````text
- **The lab floor's two Shuttles** were 3.95 m (under 13 ft) to round 13, and PR #331's site table asks for at least
  4.0 m. Since round 14 (2026-11-20) #318 draws them 9.15 m (30 ft), which needs about 31.5 ft clear, or 33 ft under
  ESFR ([`needs.md` §7](needs.md#7-ceiling-height)).
````

**Replace**
````text
    | 36 ft | 10.5 m | 29 | 13 | 20.9 × 7.4 m, 1,672 ft² |
````
**With**
````text
    | 36 ft | 10.45 m | 28 | 13 | 20.9 × 7.4 m, 1,672 ft² |
    | 36 ft, at the height of #318's own two units since round 14 | 9.15 m | 24 | 15 | 23.8 × 7.4 m, 1,911 ft² |
````

**Add after**
````text
    | 51.2 ft (the array as drawn) | 15.15 m | 44 | 8 | 11.9 × 7.5 m, 956 ft² |
````
**Insert**
````text

    Kardex's heights run from 2,550 mm in whole 100 mm steps. The 36 ft row is on that grid; on it the others read
    6.85, 8.05, 9.25 and 11.65 m, with the same tray and unit counts.
````

### PR #344 · `facility/small-high-bay.md`

Only on the branch stacked on #344, `claude/issue-343-20261128-0837`, read at `a8c4d41`: [PR #489](https://github.com/vertical-cloud-lab/byu-vcl/pull/489) since 2026-12-01. The safety
docs place their items in this page's three layouts, through `small_footprint.py`.

#### 344-H1. What height buys: the lab as drawn now

**Why:** as 344-S1 (`vertical-lab/notes/kardex_height.md`; 48 trays in two 9.15 m units and 56 in two 10.45 m units by
the slot rule re-run, *ours*).

**Replace**
````text
| (#318 as drawn) | 3.95 m | 14 (#318 has 15) | 1 × |
````
**With**
````text
| (#318 to round 13) | 3.95 m | 14 (#318 had 15) | 1 × |
| (#318 since round 14) | 9.15 m | 48 | 3.4 × |
````

**Replace**
````text
| 36 ft | 10.5 m | 58 | 4.1 × |
````
**With**
````text
| 36 ft | 10.45 m (Kardex's 100 mm grid) | 56 | 4.0 × |
````

**Replace**
````text
- **The lab as #318 draws it still needs only 16-18 ft** ([`needs.md`](needs.md#7-ceiling-height)). Height above that
  buys trays, not floor.
````
**With**
````text
- **The lab as #318 draws it since round 14 needs about 31.5 ft, or 33 ft under ESFR,** for its two 9.15 m Shuttles
  ([`needs.md` §7](needs.md#7-ceiling-height)). At round 11's 3.95 m it needed 16-18 ft. Height above what the units
  need buys trays, not floor.
````

#### 344-H2. What the safety docs add to each layout

**Why:** exits and the H room's doors (`vertical-lab/safety/egress-and-emergency-info.md` §2); sinks
(`vertical-lab/safety/hand-wash-sinks.md` short answer, §3); break room (`vertical-lab/safety/cold-storage-and-food.md`
§4); visitors (`vertical-lab/safety/visitors.md` §3, "What each building size allows"); gas bank
(`vertical-lab/safety/gas-cylinders.md` §5-6); electrical (`vertical-lab/safety/electrical-safety.md` §3, "In the smaller
buildings"); the lift (`vertical-lab/safety/working-at-height.md` §4); clean-side stations
(`vertical-lab/safety/respiratory-protection.md` short answer, `vertical-lab/safety/chemical-hygiene-plan.md` short
answer); hydrogen heads (`vertical-lab/safety/hydrogen-detection.md` §4). Positions in this page's frame are in
`vertical-lab/safety/placements/*.tsv`.

**Add after**
````text
- **Argon.** Round 11's roughly 5 m³ a day is 15-20 cylinders a month, past the point where suppliers suggest
  microbulk. A 1,500 L tank sits on a 7 × 7 ft pad, at least 5 ft from lot lines and 10 ft from exits and air intakes
  ([README](README.md#codes-that-decide-the-building)). In a multi-tenant park that means the truck court, with the
  landlord's consent.
````
**Insert**
````text
- **What PR #318's safety docs add in each layout** (2026-12-01; each item's position, in feet in this page's frame,
  is in [`vertical-lab/safety/placements/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/7887575/vertical-lab/safety/placements)):

  | | About 3,000 ft² | About 6,000 ft² | About 10,000 ft² |
  |---|---|---|---|
  | **Personnel exits** | two recommended, one at each end of the aisle; one is allowed if every point is within 75-100 ft of it | two required (about 60 occupants by the code's arithmetic) | two required (about 100); a third by the control room is worth having |
  | **Powder room, if it's an H room** | none | 440 ft²: one door works if the room is about 30 × 15 ft | 1,008 ft²: two exit-access doors, or a smaller room |
  | **Hand-wash sinks** | one, at the exit, which is also the powder boundary | two: at the exit to the control room and lockers, and at the powder room's door | the same |
  | **Break room, 100-170 ft²** | not on the floor: take a unit with a built office | the west end of "control room, lockers" (137 ft²) | the north-west corner of "control room, offices" (168 ft²) |
  | **Visitors** | no gallery: a vision panel in a door at the aisle's west end, floor walks and remote tours | the control room moves to the west end, or a corridor there is glazed; a viewing bay behind the EDM | the same |
  | **Gas bank** | at the west end of the north row, along the west wall just north of the grade-level door: its eight positions from 30.9 to 37.3 ft, the first 154 mm clear of the door's north jamb | on the plant room's east wall, with its own O₂ monitor, since one argon cylinder can take its bottom 2 m to about 18 % O₂; a door from receiving | in the plant room's north-west corner; widen the 3 ft passage from receiving to 5 ft, or give the plant room its own door |
  | **Electrical** | the panels share a wall with the eyewash and the chiller: both stay out of the panels' working space, no water pipe above them, GFCI within 6 ft of the eyewash | the plant room takes both transformers and the 480 V distribution | the same; panic hardware on its door at 800 A or more |
  | **The lift for ceiling work** | rented for each job, with nowhere to park | a 2.4 × 3.6 m bay in receiving, with a 120 V GFCI receptacle | the same |
  | **Clean-side stations** | one respirator cabinet, one SDS tablet | two respirator cabinets (the floor and the powder room), three SDS stations | the same |
  | **Hydrogen heads at the roof deck** | 5 | 7 | 9 |
````

## PR #406 and PR #410: floor space, and whether the vertical lab is worth it

Both need changes. Both branches are stacked on PR #400, from before the safety batch, so neither has
`vertical-lab/safety/`; every safety link below is pinned to `7887575`. The PR descriptions were read too, and PR #406's
`out/floorspace/layouts.json` was fetched at `b31ecfb` to check the areas: worked by hand from `floorspace.py`'s own
rules (its 600 mm service clearance and 1.45 m one-way MiR aisle), the arithmetic gives back its 384, 575, 496 and
723 m² exactly.

### The basis: which safety items fall on one option only

**Not counted in either PR, and needed by only one side:**

| Item | Which option | Floor | Cost | Doc |
|---|---|---|---|---|
| 36 in working space behind each Shuttle's disconnect (DS-1, DS-2, y 1,702-2,616 mm). The P2 lockout board behind each Shuttle also needs 0.914 m | VLM | 1,054 mm behind each Shuttle, where PR 406 leaves 600 mm: +10.8 m² under PR 406's rectangle rule | none | `electrical-safety.md` §3 and its TSV; `lockout-tagout.md` TSV (P2) |
| Robots never stop in exit routes, and a shared aisle can't be narrower than about 2 m (44 in plus a stopped MiR250 with its Class D unit, 780 mm; *ours* in the egress doc) | both robot layouts. The vertical lab's 3.0 m aisle meets it | the 1.45 m one-way aisles become 2.0 m: +15.1 m² (robots), +16.4 m² (45 flat) | tape | `egress-and-emergency-info.md` §3, rules 1 and 3 |
| Lift bay for a rented 32 ft scissor, about 2.4 × 3.6 m, in receiving from about 6,000 ft² | VLM (the 36 ft room) | 8.6 m², outside PR 406's lab floor | in the set-up below | `working-at-height.md` §4, TSV |
| Clear floor at each Shuttle's swinging side panel, and floor beside a unit for a lift at its drive | VLM | Kardex's figures, not published | none | `working-at-height.md` §2; `electrical-safety.md` §3 |
| Exhaust through the trays: 8 slot duct docks + 2 bay docks, 12 tray ports, 6 powder and 6 fume downcomers (CombiTac can't carry exhaust) | VLM | none | $34.4-63.2k (ours in the doc) | `exhausted-enclosures-combitac-exhaust.md` §8 |
| P1 switches on 12 powered trays ($3.0-4.8k) and P2 isolation boards ($6-12k) | VLM | the boards stand behind the Shuttles (row 1) | $9.0-16.8k | `lockout-tagout.md` §8 |
| Hydrogen and leaks: 2 in-Shuttle heads ($1.8-2.5k each), leak sensing ($0.8-1.2k a Shuttle), 4 shut-off valves ($0.6-0.9k each) and 2 top vents ($1-2k each) | VLM | none | $9.6-15.0k | `hydrogen-detection.md`, "What to buy and do" |
| Work at height in a 36 ft room: gear, barricade, training, outlet. Plus $2-5k if the roof ladder or hatch lacks a ladder safety system or rail (a fixed ladder over 24 ft) | VLM (high bay) | lift bay, above | $5.0-6.5k, then $1.5-2.5k a year in rentals | `working-at-height.md` §7 |
| Grounding in the lift: shoes, meter, lamps; tray strips and bars | VLM | none | about $2.0-3.5k (ours, from §8's rows) | `powder-grounding-bonding.md` §8 |
| 12 AirGradients on the trays | VLM | none | $2.8k (already in PR 318's bill); a third replaced each year, about $0.9k | `exposure-monitoring.md` §7 |
| Small items:<br>• Form Wash solution, $225; tray A spill cups, under $50<br>• the dropped-vial kit and fire point between the Shuttles<br>• eyewash bottles, $100<br>• 2 alarm relays, $52-97 each<br>• hose loops into each Shuttle, $100-300 each<br>• an O₂ sensor in Shuttle 2, about $2.5k, only if helium rides on tray M | VLM | none | about $1-2k (+$2.5k) | `flammable-corrosive-storage.md` §7; `sharps-broken-glass.md`; `fire-blanket-burn-kit.md` §7; `point_of_use.md` §5; `egress-and-emergency-info.md` §10; `gas-cylinders.md` §7 |
| Per mobile manipulator: B570 Class D on an 811 bracket ($958 + $80 + about $60), battery-lever lock ($50-100), blue warning light ($84) | robots (each added unit) | none | about $1.3k a unit | `notes/safety.md` bill; `lockout-tagout.md` §8 (P6); `point_of_use.md` §5 |
| A bonded floor plate at each MiR dock where powder is handled | both | flush | $1-2k a spot. Two at the openings; on benches, one per powder bench dock (ours: B, E, I, M → 4) | `powder-grounding-bonding.md` §8 |
| Viewing bay, 4.5 × 3.0 m, no dock, lane or charger within 3 m | the labs with robots (ours: a conventional lab can be walked) | 13.5 m² | about $2.4k | `visitors.md` §3, §8 |

**About the same in every layout, or more in the conventional lab** (*ours*, from where each doc places them):
- the gas bank (`gas-cylinders.md` §6);
- the electrical bay's transformers and panels (`electrical-safety.md` §3; the same loads in every layout);
- the hand-wash sinks, one per everyday exit and powder boundary (`hand-wash-sinks.md` §3);
- the flammable and corrosive cabinets beside the fume hood;
- the exits' keep-clear zones (2 × 2.2 m², `egress-and-emergency-info.md` TSV);
- the PPE boards and the lab fridge;
- outside the lab floor: the wet dust collector, the break room (sized by people, 100-170 ft²:
  `cold-storage-and-food.md` §4) and the gallery;
- the people-driven costs (respirators, medical surveillance, PPE), which grow with headcount: the conventional lab's
  six people against one or two (`respiratory-protection.md`; `exposure-monitoring.md` §5).

**The docs don't settle the shower and eyewash count for the other layouts.** `notes/point_of_use.md` §1 places three
G1902s on PR 318's floor by walking distance and by never crossing the robot aisle. Nobody has placed them on the
conventional plan, whose six enclosed rooms put doors in the way, or on the layouts for robots.

### PR #406 · `vertical-lab/notes/twin_floorspace.md`

Branch `claude/twin-floorspace-20261127b`, read at `b31ecfb`.

#### 406-1. The high bay's own floor, and the result with the safety rules

**Why:**
- `safety/working-at-height.md` §2 and §4 ("Where it parks and charges") put a scissor lift's bay in receiving and
  clear floor at each Shuttle's side panel.
- `safety/electrical-safety.md` §3 and `safety/egress-and-emergency-info.md` §3 set the two rules in Change 2.

**Replace**
````text
- **It needs a high bay.** The Shuttles are 9.15 m tall. The flat layouts' tallest machine is the Meltio cell, 3.16 m.
````
**With**
````text
- **It needs a high bay.** The Shuttles are 9.15 m tall. The flat layouts' tallest machine is the Meltio cell, 3.16 m.
  The high bay brings floor that no layout here counts: a bay of about 2.4 × 3.6 m in receiving, from about 6,000 ft²,
  where a rented 32 ft scissor lift parks and charges for the roof items, and clear floor at each Shuttle's swinging
  side service panel, whose size Kardex doesn't publish
  ([`safety/working-at-height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md#where-it-parks-and-charges)
  §2 and §4).
- **With the safety batch's floor rules** ([below](#with-the-safety-batchs-floor-rules)):
  - **The rules:** 36 in of working space behind each Shuttle's disconnect, and 2.0 m aisles where robots and people
    share them.
  - **The areas:** the vertical lab is 292 m² (3,145 sq ft) and the layout for robots 399 m² (4,290 sq ft).
  - **The comparison:** the vertical lab needs 27 % less than the conventional lab and than the layout for robots,
    and 51 % less than the same capacity flat (592 m², 6,368 sq ft).
  - The segment and `layouts.json` keep the rules above.
````

#### 406-2. A section with the two safety rules worked through

**Why:**
- `safety/electrical-safety.md` §3: the Shuttle disconnects' working space is y 1,702-2,616 mm, required by NEC 110.26
  and OSHA 1910.303(g)(1).
- `safety/lockout-tagout.md`'s placements: a P2 board behind each Shuttle, with 0.914 m in front.
- `safety/egress-and-emergency-info.md` §3, rules 1 and 3: no robot stops in an exit route, and no shared aisle under
  about 2 m.

**Add after**
````text
since each row is as deep as its deepest machine (and, for robots, a 1.0 m strip under the bench block).
````
**Insert**
````text

## With the safety batch's floor rules

The safety batch came after these layouts. It sits on PR 318's branch (2026-12-01:
[`safety/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/7887575/vertical-lab/safety)), one doc a topic, each
with a placements list.
- Most of what it places would add the same to every layout, or more to the conventional lab (the last bullet).
- Two of its rules don't, and both change the areas.

The figures are worked by hand from this module's own rules, `vertical()`'s envelope and `tray_benches()`'s module.
The same arithmetic gives back the 384, 575, 496 and 723 m² above exactly. They are *ours*, and not yet in
`layouts.json`.

- **Working space behind the Shuttles.**
  - **The rule:** each Shuttle's 208 V disconnect is on its back, 140 mm deep, and needs 36 in (914 mm) of clear floor
    in front of it. That is NEC 110.26 and OSHA 1910.303(g)(1), at y 1,702-2,616 mm in the 3-D lab's frame
    ([`electrical-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/electrical-safety.md#3-working-space-in-front-of-panels-and-the-electrical-bay)).
  - **The lockout boards:** each Shuttle's board for its docks stands there too, with its own 0.914 m (P2 in
    [`lockout-tagout.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/lockout-tagout.md#8-the-table)).
  - **What this layout has:** 600 mm behind the Shuttles, its service rule. The 3-D lab has 1.24 m there, its corridor
    behind the Shuttles.
  - **What changes:** at 1,054 mm the vertical lab's north wall moves out 454 mm. That makes it **23.8 × 12.3 m,
    292 m² (3,145 sq ft)**, 10.8 m² more.
- **Aisles that robots and people share are exit routes.**
  - **The rule:** robots pass through exit routes but never stop in them, and a shared aisle shouldn't be narrower
    than about 2 m (the egress doc's own rule, *ours* there). That is 44 in for people plus a stopped MiR250 with its
    Class D unit, 780 mm
    ([`egress-and-emergency-info.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md#3-keeping-exit-routes-clear-of-robots-and-trays)).
  - **Which layouts pass:**
    - The 3.0 m MiR aisle passes.
    - The layouts for robots fail. Their one-way 1.45 m aisles and cross-aisles are also how people reach the
      benches (*ours*), and a stopped unit leaves 0.67 m.
  - **The areas at 2.0 m** (still two aisle modules, now 11.26 m deep):
    - **the layout for robots: 35.4 × 11.3 m, 399 m² (4,290 sq ft);**
    - **the 45 tray positions flat: 52.6 × 11.3 m, 592 m² (6,368 sq ft).**
  - **The same plan automated** docks its robots in the people's 5 ft aisles, which the rule doesn't allow at all
    (*ours*). Its area doesn't change.

| Layout | This segment's rules | With the safety rules | The vertical lab needs, with them |
|---|---|---|---|
| Conventional lab | 398 m² (4,280 sq ft) | 398 m² (4,280 sq ft) | 27 % less |
| Automated, laid out for robots | 384 m² (4,128 sq ft) | 399 m² (4,290 sq ft) | 27 % less |
| Automated, 45 tray positions flat | 575 m² (6,192 sq ft) | 592 m² (6,368 sq ft) | 51 % less (2.02 times) |
| Vertical lab | 281 m² (3,029 sq ft) | 292 m² (3,145 sq ft) | |

- **Per 1,000 sq ft:** instruments, 13.7 in the vertical lab against 10.0 in the conventional lab and the layout for
  robots; tray positions, 14.3 against 7.1 flat.
- **The benchtop part:** 50.7 m² in the vertical lab against 350.1 m² flat, 6.9 times.
- **Where the aisle bound is narrower:** IBC §1018 allows 36 in for an aisle fewer than 50 people use. At 36 in plus a
  stopped robot (1.69 m), the layout for robots is 389 m² and the 45 flat 581 m², and the vertical lab needs 25 % and
  50 % less.
- **The rest of the batch** adds about the same to every layout, or more to the conventional lab, which has people
  working in it (*ours*, from where each doc places its items):
  - **On the floor:** the gas bank, the electrical bay's transformers and panels, the showers and eyewashes, the
    hand-wash sinks, the flammable and corrosive cabinets, the exits' keep-clear zones, the PPE boards and the lab
    fridge. Together they take about 21 m² (36 m² with #452's units and their clear floor). Each layout has 69-111 m² of "other floor" where most of it
    can stand.
  - **Placed on PR 318's floor only:** the showers. They are placed by walking distance and by never crossing the robot
    aisle ([`notes/point_of_use.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/point_of_use.md#1-eyewash-safety-showers-and-drench-hoses)).
    The rooms here would need theirs placed the same way.
  - **Off the lab floor:** the break room (sized by people, 100-170 sq ft), the dust collector and the gallery.
  - **Robot labs only (*ours*):** the viewing bay, 4.5 × 3.0 m with no robot within 3 m.
````

#### 406-3. The "Not in any layout" rule names the safety batch

**Why:** the safety docs place these items. Most add the same to each layout. The two that don't are in Change 2 (the
docs as above).

**Replace**
````text
- **Not in any layout:** offices, write-up desks, restrooms, gas cylinder storage, a loading dock, mechanical rooms.
  They would add the same to each, or more to the conventional lab, which has people working in it.
````
**With**
````text
- **Not in any layout:** offices, write-up desks, restrooms, gas cylinder storage, a loading dock, mechanical rooms,
  and the safety batch's fixtures (the gas bank, the electrical bay, showers, sinks, cabinets, the exits' keep-clear
  zones). They would add the same to each, or more to the conventional lab, which has people working in it. The two
  safety rules that don't add the same are worked [above](#with-the-safety-batchs-floor-rules): the working space
  behind the Shuttles, and 2.0 m shared aisles.
````

### PR #406 · no change in its other files

- `vertical-lab/twin/video/floorspace.py`: the layouts as drawn stand. The safety sensitivity is worked by hand in the
  note from this file's own `vertical()` envelope and `tray_benches()` module, which reproduce its 384, 575, 496 and
  723 m² exactly. Putting it in `layouts.json` would need two new arguments (a back clearance for `vertical()`, an aisle
  width for `tray_benches()`); optional.
- `vertical-lab/README.md`: its PR #406 paragraph states no area or cost.
- `vertical-lab/out/floorspace/narration/lines.json`: the narration speaks the segment's own rules, which
  `layouts.json` and the tests hold; the safety figures are a sensitivity in the note only, so the uploaded video's
  numbers stand.

### PR #410 · `vertical-lab/notes/vertical_lab_worth_it.md`

Branch `claude/retry-issue-407-20261127-0659`, read at `cec1d39`.

These changes take PR 406's figures from its Changes 1-2 above (292 m², 27 %).

**The floor value**, at the note's own rate of $215 + $222 = $437/m² a year:
- 105.4 m² is $46.0k a year and $0.46M over ten years;
- 117 m² was $51k.

**The ten years:**
- One-time safety: about $65-110k. Ten years of the yearly safety cost: $35-60k. Together, $0.10-0.17M.
- $0.62M + $0.10M − $0.46M = $0.26M.
- $1.34M + $0.17M − $0.46M = $1.05M.

#### 410-1. Short answer, the floor gain and the high bay

**Why:**
- `safety/electrical-safety.md` §3: 36 in of working space behind each Shuttle's disconnect.
- `safety/working-at-height.md`, short answer 6 and §7: $5,000-6,500 to set up and $1,500-2,500 a year in rentals, for
  a 36 ft room.

**Replace**
````text
- **Its one real gain is floor: 29 % less** (281 against 398 m², [PR 406](https://github.com/vertical-cloud-lab/byu-vcl/pull/406)).
  - That floor is only worth something if we pay for space by the square metre: about $51k a year at the twin's rates.
  - It comes with a 9.15 m bay, 31.5 ft to the sprinklers.
````
**With**
````text
- **Its one real gain is floor: 29 % less** (281 against 398 m², [PR 406](https://github.com/vertical-cloud-lab/byu-vcl/pull/406)).
  - **The safety batch takes a little back.** Each Shuttle's disconnect needs 36 in of working space behind it (NEC
    110.26,
    [`electrical-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/electrical-safety.md#3-working-space-in-front-of-panels-and-the-electrical-bay)),
    where PR 406 leaves 600 mm. With it the vertical lab is 292 m², 27 % less (105 m²).
  - **That floor is only worth something if we pay for space by the square metre:** about $51k a year at the twin's
    rates, or $46k with the working space.
  - **It comes with a 9.15 m bay,** 31.5 ft to the sprinklers, and the bay brings work at height: a rented 32 ft
    scissor lift, harnesses and training. That is about $5,000-6,500 to set up and $1,500-2,500 a year
    ([`working-at-height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md#7-what-it-adds-up-to)).
````

#### 410-2. Short answer, the safety items in the cost

**Why:** these docs price items only a VLM needs:
- `safety/exhausted-enclosures-combitac-exhaust.md` §8;
- `safety/lockout-tagout.md` §8;
- `safety/hydrogen-detection.md`, "What to buy and do";
- `safety/working-at-height.md` §7.

**Add after**
````text
    own couplings and fit a UPS to every powered tray.
````
**Insert**
````text
  - **The safety batch (2026-12-01) adds items only the VLM needs:** exhaust docks and downcomers through the
    Shuttles, lockouts on every powered tray and behind each Shuttle, hydrogen and leak sensing inside the units, and
    work at height. That is about $106,000 ($72,000-140,000) once and $3,300 ($2,800-3,800) a year
    (section 5).
````

#### 410-3. Section 1's table, the floor row

**Why:** `safety/electrical-safety.md` §3: the working space takes 10.8 m² under PR 406's rectangle rule.

**Replace**
````text
| 117 m² less, 29 %. Worth about $51k a year at the twin's space rates (
````
**With**
````text
| 117 m² less, 29 %; with 36 in of working space behind each Shuttle's disconnect ([`electrical-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/electrical-safety.md#3-working-space-in-front-of-panels-and-the-electrical-bay)), 105 m², 27 %. Worth about $51k a year ($46k) at the twin's space rates (
````

#### 410-4. A third thing that counts against the VLM

**Why:**
- `safety/lockout-tagout.md` §8 (P1, P2: two sources a tray).
- `safety/exhausted-enclosures-combitac-exhaust.md` §3 and §8: CombiTac's largest bore is 8 mm.
- `safety/hydrogen-detection.md` §3: 11-13 g of aluminium in a Shuttle's top against 350-420 g under the roof deck.
- `safety/working-at-height.md` §8, question 1: a confined space.

**Replace**
````text
Two things count against the VLM in the same table:
````
**With**
````text
Three things count against the VLM in the same table:
````

**Add after**
````text
  - On benches, a broken robot leaves every instrument where a person can use it.
````
**Insert**
````text
- **It brings safety work that a bench lab doesn't have.** The safety batch (2026-12-01, on PR 318's branch) finds:
  - **Lockouts.** Every powered tray has two sources, the dock and its own UPS. So each needs a padlockable switch, and
    each Shuttle a lockout board for its docks at the floor
    ([`lockout-tagout.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/lockout-tagout.md#8-the-table)).
  - **Exhaust.** CombiTac can't carry exhaust, so each powder or fume tray needs a duct dock of its own and a downcomer
    down the column
    ([`exhausted-enclosures-combitac-exhaust.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md#8-the-bill)).
  - **Hydrogen.** 11-13 g of wet aluminium fines take a Shuttle's top to 10 % of the LEL, against 350-420 g under the
    roof deck. So each unit gets its own hydrogen head, leak sensors, shut-off valves and a vent
    ([`hydrogen-detection.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md#what-to-buy-and-do)).
  - **Service at the top.** The tops of the units are the maker's technician's, by a method Kardex doesn't publish, and
    work inside a unit may be a permit-required confined space
    ([`working-at-height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md#8-questions-for-a-safety-professional-or-the-fire-marshal)).

  Together they come to about $106,000 ($72,000-140,000) once and $3,300 ($2,800-3,800) a year
  (section 5).
````

#### 410-5. Section 3, what the floor saves

**Why:** `safety/electrical-safety.md` §3, as in Change 1.

**Replace**
````text
- if the lab goes into a building we pay for by the square metre, it saves about $51k a year at the twin's rates;
````
**With**
````text
- if the lab goes into a building we pay for by the square metre, it saves about $51k a year at the twin's rates, or
  $46k once each Shuttle's disconnect has its 36 in of working space (section 1);
````

#### 410-6. Section 5's table, a row for the safety items

**Why:**
- **Exhaust:** `safety/exhausted-enclosures-combitac-exhaust.md` §8, $34.4-63.2k.
- **Lockouts:** `safety/lockout-tagout.md` §8 (P1 + P2), $9.0-16.8k.
- **Hydrogen and leaks:** `safety/hydrogen-detection.md`, "What to buy and do", $9.6-15.0k.
- **Work at height:** `safety/working-at-height.md` §7, $5.0-6.5k and $1.5-2.5k a year.
- **Grounding:** `safety/powder-grounding-bonding.md` §8, about $2.0-3.5k.
- **Tray air monitors:** `safety/exposure-monitoring.md` §7, $2.8k and about $0.9k a year.
- **Per unit:** `notes/safety.md` and `notes/point_of_use.md` §5.

**Add after**
````text
| What only the VLM needs | CombiTac couplings on 12 powered trays and 2 bays, 14 × $4k (estimate); a UPS on every powered tray, $22k; tray cameras; forced ventilation for the heat; a 9.17 m room; a slab for up to 70 t a unit on about 8.5 m² (a 6.75 m unit fully loaded is 39.5 t, Kardex configuration sheet) | Docking targets; benches for the 31 benchtop instruments (not priced here) |
````
**Insert**
````text
| Safety items only one option needs (the safety batch, 2026-12-01; estimates are its docs', mostly theirs) | Exhaust docks, tray ports and downcomers for the 8 exhausted trays, $34-63k ([`exhausted-enclosures-combitac-exhaust.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md#8-the-bill)); padlockable switches on the 12 powered trays and a lockout board behind each Shuttle, $9-17k ([`lockout-tagout.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/lockout-tagout.md#8-the-table)); a hydrogen head, leak sensors, shut-off valves and a vent for each unit, $10-15k ([`hydrogen-detection.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/hydrogen-detection.md#what-to-buy-and-do)); work at height in the 36 ft room, $5.0-6.5k to set up ([`working-at-height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md#7-what-it-adds-up-to)); grounding in the lift and on the trays, $2-3.5k; air monitors on the trays, $2.8k (in PR 318's bill); smaller items, about $1-2k. **About $94,000 ($70,000-119,000)**, then about $3,300 ($2,800-3,800) a year: lift rentals, the in-unit hydrogen heads and the tray monitors | A Class D unit on its bracket, about $1.1k, a lock for its battery lever and a warning light, about $0.15k ([`safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/safety.md#the-bill-outsafetyjson-bom), [`point_of_use.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/notes/point_of_use.md#5-the-bill)). On benches, a bonded floor plate at each dock where powder is handled, $1-2k each, against the VLM's two at the openings ([`powder-grounding-bonding.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/powder-grounding-bonding.md#8-the-table); ours: trays B, E, I and M's docks, so two more) |
````

#### 410-7. Section 5's table, capital

**Why:** Change 6.

**Replace**
````text
| Capital | **about $0.50M** | **about $0.14-0.16M** |
````
**With**
````text
| Capital | **about $0.50M**, plus $106,000 ($72,000-140,000) of safety items | **about $0.14-0.16M** |
````

#### 410-8. Section 5's table, floor

**Why:**
- `safety/electrical-safety.md` §3: the working space behind the Shuttles.
- `safety/working-at-height.md` §2 and §4: the lift's bay of about 2.4 × 3.6 m in receiving from about 6,000 ft²
  (*ours* in the doc), and the side panels' floor.

**Replace**
````text
| Floor | 117 m² less; about $51k a year at the twin's rates, if the space is paid for | none |
````
**With**
````text
| Floor | 117 m² less; about $51k a year at the twin's rates, if the space is paid for. With 36 in of working space behind each Shuttle's disconnect, 105 m² and $46k. Less again by a lift's parking bay in receiving (about 8.6 m², from 6,000 ft²) and clear floor at the Shuttles' side panels (Kardex's figure) | none |
````

#### 410-9. Section 5's table, ten years

**Why:** Changes 6 and 8 (arithmetic above).

**Replace**
````text
| **Ten years** | $0.62M (the twin's 3 % service) to $1.34M (Kardex's 20 %); **less $0.51M of floor**, if it is paid for at the twin's rates: **$0.11M to $0.83M** | **about $0.2-0.3M** |
````
**With**
````text
| **Ten years** | $0.62M (the twin's 3 % service) to $1.34M (Kardex's 20 %), plus the safety items, $106,000 ($72,000-140,000) and ten years of $3,300 ($2,800-3,800) (about $0.10-0.18M); **less $0.46M of floor** (105 m²), if it is paid for at the twin's rates: **about $0.26M to $1.06M** | **about $0.2-0.3M** |
````

#### 410-10. The paragraph under the table

**Why:**
- Changes 6-9.
- The rest of the batch is placed by people, powder and the floor machines, so it is about the same for both options
  (*ours*).

**Replace**
````text
So the VLM is close to cost-neutral against another unit only if we would otherwise build or lease about 117 m² at
the twin's high-bay rate and Kardex's service is as cheap as the twin assumed. Even then it buys floor, not
throughput. "A VLM with all the extras may cost about the same as another mobile manipulator" holds per Shuttle only
within a factor of two: about $250k against about $150k. PR 318 has two Shuttles.
````
**With**
````text
So the VLM is close to cost-neutral against another unit only if three things hold:
- we would otherwise build or lease about 105-117 m² at the twin's high-bay rate;
- Kardex's service is as cheap as the twin assumed;
- the safety items come in at the low end.

Even then it buys floor, not throughput. "A VLM with all the extras may cost about the same as another mobile
manipulator" holds per Shuttle only within a factor of two: about $250k against about $150k, before the safety items.
PR 318 has two Shuttles.

The rest of the safety batch is about the same for both options, so it is left out here: about
$615,000 ($446,000-788,000) once and $35,000 ($23,000-47,000) a year in cash, plus staff time (about
$76,000 once and $93,000 a year).
````

#### 410-11. The decision table, floor

**Why:** `safety/working-at-height.md` §7: the work at height belongs to the tall room.

**Replace**
````text
| **Floor** | If we must pay for floor by the m² (new build or lease) at about the twin's rate, **and** a 9.2 m+ bay is available or cheap, **and** Kardex's service comes in near the twin's 3 % rather than its own 10-20 % | If the lab goes into space we already have, or into an ordinary-height room | A site decision (PR 344); Kardex's service quote; the cost of a 31.5 ft room against a 14-18 ft one |
````
**With**
````text
| **Floor** | If we must pay for floor by the m² (new build or lease) at about the twin's rate, **and** a 9.2 m+ bay is available or cheap, **and** Kardex's service comes in near the twin's 3 % rather than its own 10-20 % | If the lab goes into space we already have, or into an ordinary-height room | A site decision (PR 344); Kardex's service quote; the cost of a 31.5 ft room against a 14-18 ft one, with its work at height ($5,000-6,500 to set up, $1,500-2,500 a year; [`working-at-height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/working-at-height.md#7-what-it-adds-up-to)) |
````

#### 410-12. Limits, the fixed floor plans

**Why:**
- `safety/egress-and-emergency-info.md` §3, rule 1: no dock, waypoint, queue or parking spot in an exit route.
- The same section, rule 3: a shared aisle of about 2 m.
- PR 406 at b31ecfb already has the layout for robots, 384 m².

**Replace**
````text
- **Fixed floor plans.** PR 406's flat plan is the conventional one automated as it stands. A flat plan designed for
  robots might be smaller, which would narrow the floor gap.
````
**With**
````text
- **Fixed floor plans.** PR 406's flat plan is the conventional one automated as it stands.
  - **Its robots dock in the people's 5 ft aisles,** which the safety batch's exit-route rule doesn't allow: robots
    pass through exit routes but never stop in them, and a shared aisle should be about 2 m
    ([`egress-and-emergency-info.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7887575/vertical-lab/safety/egress-and-emergency-info.md#3-keeping-exit-routes-clear-of-robots-and-trays)).
  - **PR 406's flat layout laid out for robots** is 384 m² with one-way 1.45 m aisles, and about 399 m² with 2.0 m
    ones (its safety sensitivity). So once its aisles are exit routes, a plan designed for robots doesn't narrow the
    floor gap.
  - **The docks the replay uses** would move into dock lanes. Driving changes little with two units (section 6).
````

### PR #410 · no change in its other files

- `vertical-lab/twin/worth_it.py`: the queue model holds no floor or cost figure; those live only in the note's text.
  Moving the flat layout's docks out of the aisles changes only drives, which the note finds don't bind.
- `vertical-lab/out/worth_it/tables.md`, `tables_r5.md`, `sens.md`: queue results only, no floor, cost or safety
  figure.
- `vertical-lab/out/worth_it/sources/vendors.md`, `sources/cases.md`: research ledgers; the safety batch adds no
  source they cite or contradict on VLMs or mobile manipulators.

## PR #331: vendor contacts, specs and quote requests

[PR #331](https://github.com/vertical-cloud-lab/byu-vcl/pull/331), branch `claude/issue-303-vendors-rfq`, head
`685216e`, based on PR #318's branch. **Round 21 (2026-12-05): PR #331 was merged into PR #318's branch at `1be1fdd`,
with the blocks below already applied on it, so the files are now
[`vertical-lab/procurement/`](../procurement/) on this branch, and any later change goes there.** Its pack is `infrastructure.md` / `.csv`, `production.md` / `.csv`,
`characterization.md` / `.csv`, `lab_answers.md` and `build_our_own_vlm.md`. The blocks below are written in its own
formats: the 19-column CSV, the seven-part vendor sections (What we'd buy, Specs, Contact, Open questions, Intake,
Draft email, Sources), its Contents, Superseded and Gaps tables, and the `lab_answers.md` site table.

- **Where it goes.** Safety equipment is building infrastructure, so nearly all of it goes in `infrastructure.md` and
  `infrastructure.csv`, beside the hoods, gas supply, packaging and jars already there:
  - new sections 22-41, one per maker or maker group, and 267 CSV rows in 20 vendor groups;
  - questions the safety docs put to makers already in the pack: Kardex, Modula, MiR, Parker Balston, Thermo, the
    gas suppliers, Labconco, Sentry Air, the glovebox makers and the powder jars. Two safety docs name PR #331's quote
    requests as the place for theirs (`working-at-height.md` §2 and §7, `exposure-monitoring.md` §4).
- `production.md` and `production.csv` get only the questions for AMAZEMET, Meltio and Formlabs, and `lab_answers.md`
  gets the site rows. `characterization.*` and `build_our_own_vlm.md` don't change.
- **Not added.** **Vertiv:** not needed. Its UPSs are already chosen in `notes/ups.md`, and the safety docs only cite
  them; their one question stays in `electrical-safety.md` §10. **Stäubli:** nothing, since no CombiTac module can
  carry the tray exhaust (its largest bore is 8 mm, `exhausted-enclosures-combitac-exhaust.md` §3).
- **The CSVs use CRLF line endings and are ASCII only;** keep both. The blocks show them with LF. Every new row has
  19 fields, quoted as Python's `csv` minimal quoting, as in the file. Patched in order, both files still parse with 19
  fields on every row.
- **Chained anchors.** Several anchors are the last line the change before inserted (sections 22-41 and the CSV row
  groups chain that way), so these files' blocks must go in order.
- **In the new text:** prices, counts and links are the safety docs' (read on vendor or reseller pages on 2026-12-01;
  "search snippet" where the doc says so). *Ours* (in the CSV, "(ours)") marks the docs' own estimates. **No maker
  contact was looked up:** contacts read "to find", except the sellers PR #331 already verified (Uline §19, Airgas
  §11, Labconco §12). `checked_utc` is 2026-12-01, `via_pi` is `no`, and `model_status` is `unconfirmed` unless a
  doc says otherwise.

### PR #331 · `vertical-lab/procurement/infrastructure.md`

Branch `claude/issue-303-vendors-rfq`, read at `685216e`.

#### 331-md-1. Title names the safety equipment

**Why:** the safety batch's 17 docs (`vertical-lab/safety/*.md`) plus `vertical-lab/notes/point_of_use.md` §5 and `vertical-lab/notes/safety.md` add about 270 items whose makers are not yet in this pack.

**Replace**

````text
# Procurement pack: the infrastructure (VLMs, robots, docks, power, gas, hoods, cameras, packaging, jars, ICP-MS)
````

**With**

````text
# Procurement pack: the infrastructure (VLMs, robots, docks, power, gas, hoods, cameras, packaging, jars, ICP-MS, safety equipment)
````

#### 331-md-2. Conventions say how the safety batch was added

**Why:** every safety doc's bill says its prices were read on vendor pages or in search snippets on 2026-12-01 and that nobody was contacted (e.g. `vertical-lab/safety/powder-grounding-bonding.md` §8, `vertical-lab/notes/point_of_use.md` §5 "Basis").

**Add after**

````text
- Specs are the maker's published figures where cited, and the model's numbers (`vertical-lab/notes/`) where it says so.
````

**Insert**
````markdown
- **Safety batch (sections 22-41, 2026-12-01).** Items, counts, prices and links come from the safety docs merged into PR #318 (`vertical-lab/safety/*.md`, their `placements/*.tsv`, `notes/point_of_use.md` and `notes/safety.md`). Their prices were read on vendor or reseller pages, or only in search snippets (marked), on 2026-12-01; *ours* marks the docs' own estimates. **No maker contact was looked up for these sections**: a contact is **to find** unless this pack already verified the seller (Uline §19, Airgas §11, Labconco §12). Counts are for #318's two Shuttles in a 3,000 ft² building unless a row says "3,000 / 6,000 / 10,000 ft²". Nothing was sent.
````

#### 331-md-3. Contents table lists sections 22-41

**Why:** the new sections below; counts from the bills of `vertical-lab/safety/*.md` and `vertical-lab/notes/point_of_use.md` §5.

**Add after**

````text
| 21 | BYU Spectroscopic Facility (Agilent 8900 ICP-MS/MS) | service | yes |
````

**Insert**
````markdown
| 22 | Guardian Equipment: showers, eyewashes, mixing valves, drench hoses | 3 showers, 2 hoses, valves | no |
| 23 | Amerex: Class D and ABC extinguishers, and their service | 9 + 2 wheeled + 3-4 ABC | no |
| 24 | PureAire: oxygen monitors, an MPS hydrogen head | 8 (+1) | no |
| 25 | Hydrogen and leak detection: CTI, ACI, Honeywell, Macurco, RLE, ASCO | 6-11 heads, 1 controller | no |
| 26 | Justrite: cabinets, safety cans, cylinder brackets | 2 cabinets, 9 trays, 12 brackets | no |
| 27 | Master Lock and Brady: lockout, labels, spill kits, tape | 2 stations, 50 locks | no |
| 28 | Electrical safety hardware and the arc-flash study | 1 study, 12 tray switches | no |
| 29 | 3M: respirators, PAPR, fall protection | 3 wearers, 1 PAPR, 2 harnesses | no |
| 30 | AirGradient monitors and a rented TSI DustTrak | 23 + 4 (+1) | no |
| 31 | Dust collection: Diversitech, Ruwac, Fike/RICO, Labconco XPert (Stäubli: none) | 1 collector | no |
| 32 | Static control and bonding: McMaster-Carr, DENIOS, Newson Gale, Desco and others | 12 bars, 5 leads, floor | no |
| 33 | Aerial lift rental and fall-protection training | rent 2 weeks a year | no |
| 34 | Gas-cylinder hardware: Matheson, Saf-T-Cart, Harper, Victor, Accuform | 2 manifolds, 1 valve | no |
| 35 | Hand-wash sinks and tempered water | 1-3 sinks, 1 heater | no |
| 36 | Lab-safe fridge and break-room items | 1 | no |
| 37 | Egress, fire alarm, e-stops and emergency information | building-dependent | no |
| 38 | First aid, burn care, AED, hot-work blankets | 4-6 posts | no |
| 39 | Spill, sharps, PPE, gowning, visitor and sign supplies | many | no |
| 40 | Chemical inventory, SDS stations, labels, hood checks | 1-3 stations | no |
| 41 | Services: CIH survey, lab analyses, clinics, training | service | no |
````

#### 331-md-4. Kardex open questions from the safety batch

**Why:** `vertical-lab/safety/working-at-height.md` §2 "What that leaves the owner to do" (PR #331's quote requests are named as the place); `vertical-lab/safety/exposure-monitoring.md` §4 "What to do in the design"; `vertical-lab/safety/egress-and-emergency-info.md` §10; `vertical-lab/safety/lockout-tagout.md` §8 (P5); `vertical-lab/safety/electrical-safety.md` §10 Q8; `vertical-lab/safety/hydrogen-detection.md` §4 and §6; `vertical-lab/notes/safety.md` "Open"; `vertical-lab/safety/powder-grounding-bonding.md` §8; `vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` "Not done"; `vertical-lab/safety/flammable-corrosive-storage.md` §8 Q2.

**Add after**

````text
10. PM schedule, consumables and spares with prices, a service contract price, response time in Utah.
````

**Insert**
````markdown
11. **Reaching the top of a unit (safety batch, 2026-12-01).** On a 10.5 m unit in the US, how does a technician reach the drive, the belts, the sensors and the top of the column: an internal ladder or platforms, and with what fall protection? Does Kardex's US procedure allow riding the extractor (EN 15095 §5.2.3.5)? If a lift works outside the unit, how much floor beside or in front of it, and where does the side service panel swing? Are there rated anchors on the unit? What does in-unit fire protection need at height? Where are the drive cabinet and main switch on a 10.5 m Shuttle, and can the drive be serviced from inside? (`safety/working-at-height.md` §2 makes the answer a selection criterion.)
12. **Lockout and fire alarm.** Is the main switch lockable; how is the lift parked or blocked for service; is there a lockout on the suppression? Will the unit take a fire-alarm input that stores the tray at the opening and closes it ("store and close"), and shut down on sprinkler flow (IFC §3209)? What suppression inside the unit suits trays of aluminium powder (no water, no CO₂)?
13. **Penetrations and fittings, each needing Kardex's consent:** a hydrogen detector (ppm) in each unit's top section with its cable out through the roof, and a top vent and fan; an O₂ sensor at the service door (nitrogen through the docks; helium on tray M); copper-graphite collector shoes and a bond meter on the lift, so a tray is grounded at the opening; a second window (Ø64 mm, two rod holes) in each slot's side wall for an exhaust dock.
14. **What may ride in a tray,** given Kardex's rule that volatile materials "should never be stored in a VLM": a capped 20 mL vial of 1 M nitric acid, and the Form Wash with Resin Washing Solution (Class IIIB) in place of IPA. And the procedure, and Kardex's service rate, for a glass vial of powder dropped inside a unit.
15. **Sound level at 1 m** in the quote, for a noise survey (`safety/exposure-monitoring.md` §4).
````

#### 331-md-5. Kardex draft email asks the safety questions

**Why:** as the previous change; `vertical-lab/safety/working-at-height.md` §7 row "Kardex's and Modula's written answer on reaching the top of a 10.5 m unit in the US".

**Add after**

````text
> 4. An I/O or fieldbus interface for a robot to read the shutter and tray state.
````

**Insert**
````markdown
> 5. On a 10.5 m unit in the US, how a technician reaches the drive, belts, sensors and top of the column (ladder or platforms, fall protection, rated anchors, riding the extractor, lift and floor needed), and where the drive cabinet and main switch are.
> 6. A lockable main switch, a lift block and a suppression lockout; a fire-alarm input that stores and closes; suppression suited to aluminium powder; your consent to a hydrogen head, a top vent, an O₂ sensor, lift collector shoes and a second slot-wall window; and the sound level at 1 m.
````

#### 331-md-6. Modula open questions from the safety batch

**Why:** `vertical-lab/safety/working-at-height.md` §2 and §7 ("Kardex's and Modula's written answer"); `vertical-lab/safety/exposure-monitoring.md` §4 ("Ask every vendor for a sound level at 1 m").

**Add after**

````text
8. PM schedule, consumables, spares, service contract price, Utah response time.
````

**Insert**
````markdown
9. **Reaching the top of a unit (safety batch, 2026-12-01).** On a Modula Lift of about 10.5 m in the US: how a technician reaches the drive (a Bonfiglioli gearmotor, brake and inverter), the belts and the top of the column; ladders or platforms, fall protection and rated anchors; whether anyone rides the extractor; and the floor a lift needs. The answer is a selection criterion (`safety/working-at-height.md` §2). And the sound level at 1 m.
````

#### 331-md-7. Modula draft email asks it

**Why:** as the previous change.

**Add after**

````text
> 4. Weight, footprint and the electrical supply.
````

**Insert**
````markdown
> 5. On a unit of about 10.5 m in the US, how a technician reaches the drive, belts and top of the column (ladder or platforms, fall protection, anchors, riding the extractor, lift floor), and the sound level at 1 m.
````

#### 331-md-8. MiR open questions from the safety batch

**Why:** `vertical-lab/safety/lockout-tagout.md` §8 (P6, "ask MiR"); `vertical-lab/safety/egress-and-emergency-info.md` §3 and §10 (MiR Fleet evacuation zones and fire-alarm input); `vertical-lab/notes/point_of_use.md` "Open" ("For MiR"); `vertical-lab/notes/safety.md` "Open" ("For MiR").

**Add after**

````text
9. **UR12e in place of the UR10e** (renamed in 2025): what changed in arm and control-box size and weight (the Gen 7 CB7 box is said to be 30% smaller), power, and the remote interfaces (PolyScope X, RTDE, Dashboard, the Robotiq URCap); is an e-Series UR10e with the older controller still orderable?
````

**Insert**
````markdown
10. **Safety batch (2026-12-01):** a lockable cover for the MiR250's battery lever, and a lockable breaker on any inverter or pack (lockout); a fire-alarm input to MiR Fleet with evacuation zones that park the robots off the exit routes (MiR's fire-alarm module is not priced); the 1 m hazard-zone marking where two docks share floor (the Shuttles' openings, the rePowder and sieving cell) and speed and sound zones at a pedestrian crossing; a 200 mm overhang on the top module for a Class D extinguisher, and the footprint and protective-field settings for it; whether a blue pedestrian spot light can run from the 48 V supply.
````

#### 331-md-9. MiR draft email asks it

**Why:** as the previous change.

**Add after**

````text
> 5. Universal Robots now sells the UR10e as the UR12e: please quote the UR12e and say what changed against the UR10e in size, weight, utilities (power to the control box) and remote control (the CB7 controller, PolyScope X, RTDE and the Dashboard server).
````

**Insert**
````markdown
> 6. For our safety plan: a lockable cover for the battery lever, a fire-alarm input and evacuation zones in MiR Fleet, the 1 m hazard-zone marking where docks share floor, and the protective-field settings for a 200 mm overhang carrying a Class D extinguisher.
````

#### 331-md-10. Parker Balston: the compressor's sound level and the nitrogen buffer

**Why:** `vertical-lab/safety/exposure-monitoring.md` §4 ("Ask every vendor for a sound level at 1 m ... the compressor"); `vertical-lab/safety/gas-cylinders.md` §2 "The nitrogen generator's buffer".

**Add after**

````text
elements, catalyst), consumable prices, service contract; piping to 15 couplings; **O2 monitoring**.
````

**Insert**
````markdown

**Safety batch (2026-12-01):** the paired compressor's **sound level at 1 m**, and an enclosed version (at 3,000 ft² the plant shares the room). `gas-cylinders.md` buffers the generator with **two N₂ cylinders on a changeover regulator, teed into its outlet with a check valve** (a receiver tank of 6 in or more would need an ASME stamp in Utah): does Parker allow that on the outlet? The O₂ monitor beside it is PureAire's (section 24).
````

#### 331-md-11. Thermo ThermoFlex: the low-noise model and a leak contact

**Why:** `vertical-lab/safety/exposure-monitoring.md` §4 ("buy the quiet versions (the TF900-LN ...)"); `vertical-lab/safety/hydrogen-detection.md` §6 ("The chiller's own low-level alarm also counts as a leak").

**Add after**

````text
Dimensions, weight, **electrical input (120 V circuit, A)**, **heat rejected into the room**, pump pressure/flow at the trays' 2 × LCT06 inserts (8.48 L/min at 5 m/s is the insert's rating), coolant (water + inhibitor), whether 900 W is enough for 15 trays, PM, spares and service.
````

**Insert**
````markdown

**Safety batch (2026-12-01):** quote the **TF900-LN** (low noise) beside the TF900 and give both **sound levels at 1 m**; a **low-level alarm contact** the gas-detection controller can read as a leak (section 25); and whether it may stand on a GFCI receptacle (`electrical-safety.md` §2 puts the plant on one).
````

#### 331-md-12. Gas supply: what the safety batch adds to the order

**Why:** `vertical-lab/safety/gas-cylinders.md` §1, §2, §3 and §7.

**Add after**

````text
Volumes are **[to confirm]**: the atomizer's argon per run (about 700 runs a year) is in `notes/alloy_atomize.md`.
````

**Insert**
````markdown
- **Safety batch (2026-12-01), `safety/gas-cylinders.md`:** a **microbulk argon tank on the lab's own pad** feeding the house line (about $470 a month plus $50 telemetry and the gas, per `facility/utilities.md` as cited there), with **two argon cylinders on an automatic switchover as the reserve**; **two nitrogen cylinders** as the N₂ generator's buffer; **helium** for the XRF on tray M in a cylinder of **2 m³ (80 ft³) or less**, and one small cylinder for the ICP-MS collision cell (not the H₂ option); **forming gas as 5 % H₂ in nitrogen** (non-flammable, UN1956), half a 50 L cylinder a year, with a **restrictive flow orifice** in its valve if it must be argon-based; the ICP-MS's 180 L liquid-argon dewar every 2-3 weeks until the ICP-MS is on the house line. Bank: 8 positions (2 argon reserve, 2 N₂ buffer, 1 forming gas, 3 for swaps and empties). Benchmarks for rental: about $3 a month per high-pressure cylinder and $30 per liquid cylinder on Maine's 2024 Airgas contract, $6.25 at ASU. The bank's hardware (carts, tags, manifolds, an excess-flow valve) is section 34.
````

#### 331-md-13. Gas supply: open questions from the safety batch

**Why:** `vertical-lab/safety/gas-cylinders.md` §2, §3 and §7.

**Add after**

````text
Bulk vs cylinders at our consumption; delivery schedule, tank siting and the **vaporizer and regulators**; gas purity certificates; cylinder rental rates; **LN2 for the XRF or SEM**; the delivery truck's access to the room.
````

**Insert**
````markdown

**Safety batch (2026-12-01):** the microbulk tank's rent, telemetry and fill schedule, and its setbacks (IFC Table 5504.3.1.1); BYU's contract rental rate against the benchmarks above; **5 % H₂ in nitrogen** forming gas, and the price of a **restrictive flow orifice** in the cylinder valve; a helium cylinder of 2 m³ or less; and prices for the cylinder hardware Airgas lists (Saf-T-Cart 750-10, Harper 8547 dewar dolly, Accuform FULL / IN USE / EMPTY tags, Victor manifolds; section 34) and the Tillman welding blankets and screens (section 38).
````

#### 331-md-14. Labconco: the acid cabinet, a ducted balance enclosure and the airflow monitor

**Why:** `vertical-lab/safety/flammable-corrosive-storage.md` §7 (Labconco Protector 9901000 acid cabinet); `vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` §8 (XPert ducted 3 ft Filtered Balance Station); `vertical-lab/safety/chemical-hygiene-plan.md` §9 (hood airflow monitors; ASHRAE 110 tests).

**Add after**

````text
**Model (2026-11-07):** catalog 110410000 replaces the 4 ft XStream 9840400-9840403. What changed in dimensions, weight, exhaust flow and static pressure, and the airflow monitor and its BMS output?
````

**Insert**
````markdown

**Safety batch (2026-12-01):**
- **Acid cabinet under the hood:** Protector acid storage cabinet **9901000**, two doors, manual close, **$2,493** (Core & Main, search snippet), acid waste only; the solvent cabinet beside it is about $2,500 (*est.*). Both are in #371's waste-station design and vent into the hood's exhaust if the fire marshal agrees.
- **A ducted 3 ft XPert Filtered Balance System** for weighing powder by hand in the powder room: from **USD 8,040** at Fisher (search snippet; the recirculating 3 ft System is about USD 10,320, and must not be used for aluminium). Face velocity 60-80 fpm, alarm below 50 fpm (Labconco's figures, as `exhausted-enclosures-combitac-exhaust.md` cites them).
- **An airflow monitor on each ducted hood** (three), alarmed locally and to the dashboard: usually a factory option; the retrofit priced in the docs is a Dwyer 670 at $1,205 (section 40). Hood tests: ASHRAE 110 as installed, then face velocity and smoke yearly ($200-500 a hood a year, one vendor's figure).
````

#### 331-md-15. Sentry Air: a filter sensor

**Why:** `vertical-lab/safety/chemical-hygiene-plan.md` §9 ("Hood airflow monitors ... a filter sensor on the ductless one").

**Add after**

````text
Filter **life and the vapour list** (IPA, ethanol, etchants); **air return into the VLM** (is it acceptable, and the flow); a **robot-actuated sash** or access door; blower noise and heat; **PM** (filter swap hours, price), spares, service.
````

**Insert**
````markdown

**Safety batch (2026-12-01):** a **filter sensor** that alarms locally and to the dashboard (`chemical-hygiene-plan.md` §9). Whether this hood counts as an indoor dry collector for aluminium is a question for the fire marshal (`exhausted-enclosures-combitac-exhaust.md` §9 Q6), not for Sentry.
````

#### 331-md-16. Glovebox: Inert's forming gas

**Why:** `vertical-lab/safety/gas-cylinders.md` §2 and §3 ("ask Inert whether the PureLab's purifier may be regenerated with 5 % H₂ in nitrogen, or with argon holding under 3 % H₂"; "ask Inert first").

**Add after**

````text
for the antechamber; a **catalyst/regeneration** option; PM, spares, a leak-test schedule, service.
````

**Insert**
````markdown

**Safety batch (2026-12-01), for Inert (PureLab):** may the purifier be regenerated with **5 % H₂ in nitrogen**, or with argon holding **under 3 % H₂**? Either keeps the lab free of flammable gas; 5 % H₂ in argon is a flammable gas (UN1954) and would bring a permit, a hydrogen detector and a ducted regeneration vent. If it must be argon-based: a restrictive flow orifice in the cylinder valve and an auto shut-off valve ($300-800, *ours*, `hydrogen-detection.md`).
````

#### 331-md-17. Powder jars: conductive containers for aluminium, coated glass for the rest

**Why:** `vertical-lab/safety/powder-grounding-bonding.md` §4 and §8 ("Every aluminium container conductive and covered", NFPA 484 (2015) 12.4.1.4); `vertical-lab/safety/sharps-broken-glass.md` §5 and "The bill" (plastisol-coated jars, 1 gal steel cans).

**Add after**

````text
- **Model check (2026-11-07):** **unconfirmed**: no supplier part numbers are chosen yet, so there is no model to check. Glass wide-mouth jars with PTFE-lined caps and gasketed steel cans are stock lines at the suppliers listed under Contact below.
````

**Insert**
````markdown
- **Safety batch (2026-12-01):**
  - **Every aluminium lot in a conductive, covered container** while stored or moved, coarse lots included (NFPA 484 (2015) 12.4.1.4, as `powder-grounding-bonding.md` §4 reads it; stricter than `notes/lab_r8.md`, which kept glass for coarse lots): stainless or aluminium with gasketed lids. The one stainless container priced, GW Kent ST-1513, is quote-only and out of stock; a 304 funnel is McMaster 4359T5, $69.86 (section 32). Glass stays for non-aluminium lots, and only where the dust hazard analysis accepts it.
  - **Plastisol-coated glass** for the jars that stay glass: 753 when bought (264 × 500 mL, 489 × 125 mL; 1,506 with more racks), about $6-8 a jar (Flinn AP4378, amber; DWK W217964, $95 for 12; clear DWK W217928), about $4,500-6,000 for all 753 (`sharps-broken-glass.md`). Whether the coating charges differently from bare glass is for the dust hazard analysis.
  - **Racks, seats and turntables metal or dissipative, and bonded:** a metal can on a plastic rack is still an isolated conductor.
  - **Unlined 1 gal steel cans** (Uline S-7342, $156 for 34) for broken glass with powder, one per alloy family (section 39).
````

#### 331-md-18. Powder jars: open questions from the safety batch

**Why:** as the previous change.

**Add after**

````text
Lot-controlled **glass with certificates**; cap liners that do not shed PTFE; **jars for ICP** (acid-washed); static buildup in glass versus HDPE (combustible metal dust): **grounding practice for NFPA 484**; can-style gaskets; pricing at 500-1,000 quantity; **breakage** by a robot gripper (use of 85 mm 2F-85 pads).
````

**Insert**
````markdown

**Safety batch (2026-12-01):** stainless or aluminium containers with gasketed lids, in stock, sized for 30-500 mL of powder, and their price at 300-600; plastisol-coated clear jars at 125 and 500 mL and their price at 750; static-dissipative or metal racks.
````

#### 331-md-19. New section 22, Guardian Equipment

**Why:** `vertical-lab/notes/point_of_use.md` §1.3, §1.4, §1.5 and §5; `vertical-lab/notes/safety.md` "An eyewash and drench shower at each hood"; `vertical-lab/safety/fire-blanket-burn-kit.md` §4 and §7; `vertical-lab/safety/hand-wash-sinks.md` §3 and §8.

**Add after**

````text
- Model check: [Agilent 9500 ICP-MS release, 22 May 2026](https://www.investor.agilent.com/news-and-events/news/news-details/2026/Agilent-Unveils-the-9500-ICP-MS-Redefining-Trace-Element-Analysis/default.aspx) (2026-11-07, runner); [Agilent 9500 page](https://agilent.com/en/product/atomic-spectroscopy/inductively-coupled-plasma-mass-spectrometry-icp-ms/icp-ms-instruments/9500-triple-quadrupole-icp-ms) and [9500 brochure](https://www.agilent.com/cs/library/brochures/br-interactive-9500-icp-ms-5994-9105en-agilent.pdf) (2026-11-07, search snippet); [Agilent 8900 page](https://www.agilent.com/en/product/icp-ms/icp-ms-systems/8900-triple-quadrupole-icp-ms) (403 to the runner).
````

**Insert**
````markdown

---

## 22. Guardian Equipment: showers, eyewashes, mixing valves, drench hoses, flow alarms

### 1. What we'd buy
- **Three plumbed G1902 combination shower and eyewash units** (stainless bowl, with their signs): the fume hood's (in PR #318's bill), the east end's at the ICP-MS spot, and a new one at the west end against rack W, so no work point crosses the MiR aisle to reach water. List $967.75 each at Webstaurant (Global Industrial $1,025.81): **$2,903**.
- **Three G6040 thermostatic mixing valves** in cabinets, one per G1902 (list $1,073.04 each, **$3,219**). The G3800LF that `notes/safety.md` first drew is discontinued; the G6040 is its successor.
- **Three AP275-705 flow alarms** (1-1/4 in flow switch, strobe, 100 dB horn, contacts) so a person under a shower at night is noticed (list $1,941 each, **$5,822**).
- **Two G5022 two-head deck drench hoses**, one on each hand-wash sink ($450 each published at Global Industrial, **$900**), on **two G6020 mixing valves** (list $583 each, **$1,166**).
- **One G5025 wall drench hose with squeeze valve** as the burn-cooling hand spray on the fume hood's shower column (list **$246.97**), on its own cold feed with a vacuum breaker; the plumber's tee is $500-1,500 (*ours*). Not an ANSI Z358.1 device.
- **Options:** a G1805 deck-mounted eyewash on sink S2 ($325-456, snippet; 6,000 and 10,000 ft² only); a G1760 pedestal eye/face wash ($502) instead of the west G1902; a self-contained G1540 ($324) or Honeywell Pure Flow 1000 ($675) only if a drain or supply can't reach the west end.
- **Role:** ANSI/ISEA Z358.1-2014 (R2020): reached within 10 s, immediately adjacent to the strong caustic (Weck's) at the hood and the acids at the ICP-MS hood (`notes/point_of_use.md` §1.2-§1.3).
- **Model check (2026-12-01):** not checked for #331. The G1902's spec sheet (rev. 0615) says it is tested to ANSI Z358.1-2014; Guardian says its faucet-mounted G1100 does not meet Z358.1 as an eyewash, which is why the G1805 or G5022 is used on sinks.

### 2. Specs
G1902: 20 gpm shower and 0.4 gpm eyewash at once, 1-1/4 in NPT top inlet at 30 psi, showerhead underside 84 in up, eyewash heads 37.5 in, pull rod 65.5 in, 9 in floor flange (spec sheet rev. 0615). Each needs **tempered water at 60-100 °F**: one shower's 15 minutes is 300 gal at 85 °F, about 117 gal of it 140 °F water, from a dedicated heater (section 35), and a floor drain under each (*ours*: 1,100 L near metal powder).

### 3. Contact
Not looked up (2026-12-01): **to find**. The docs name resellers only: WebstaurantStore (list prices; its own price shows only in the cart, about 10 % lower) and Global Industrial.

### 4. Open questions
The G6040's flow at three units; the AP275-705's contacts into the on-call alarms; whether the G5022 counts as an eyewash on a hand sink (Guardian rates two-head units "as both an eyewash and a drench hose"); yearly inspection and mixing-valve service as Guardian says; the lead time, and a distributor in Utah.

### 5. Intake
3 units on 1-1/4 in tempered water, plumbed down from the roof steel, never over powder; weekly activation (about 5 min a unit); one person on the day shift, lights-out at night.

### 6. Draft email
> **To:** Guardian Equipment, or its Utah distributor **[to find]**
> **Subject:** Quote: 3 × G1902 with G6040 valves and AP275-705 flow alarms, 2 × G5022 with G6020 valves, 1 × G5025, BYU
>
> Hello, please quote three G1902 combination units with G6040 mixing valves in cabinets and AP275-705 flow alarms, two G5022 deck drench hoses with G6020 valves, and one G5025 drench hose, academic price, delivered to Provo, UT. Please give the lead time, the inspection and valve-service schedule, spares with prices, and a Utah distributor. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the safety docs)
- `notes/point_of_use.md` §1.3-§1.5 and §5 (its bill links each item); [G1902 at Webstaurant](https://www.webstaurantstore.com/guardian-equipment-g1902-safety-station-with-eyewash-and-stainless-steel-bowl/436G1902.html); [G5022 at Global Industrial](https://www.globalindustrial.com/p/eye-wash-drench-hose-unit-deck-mounted-g5022); [G1902 spec sheet](https://www.cooneybrothers.com/userfiles/ad/documents/Guardian_G1902_Specification_Sheet.pdf) (via `notes/safety.md`).
- `safety/fire-blanket-burn-kit.md` §7: [G5025](https://www.webstaurantstore.com/guardian-equipment-g5025-wall-mounted-drench-unit-with-squeeze-valve-and-8-pvc-hose/436G5025.html). `safety/hand-wash-sinks.md` §8: [G1805](https://www.webstaurantstore.com/guardian-equipment-g1805-autoflow-right-hand-deck-mounted-eyewash-station-with-90-degree-swivel/436G1805.html) (snippet).
````

#### 331-md-20. New section 23, Amerex

**Why:** `vertical-lab/notes/safety.md` "The assets, part by part", "The bill", "The other safety assets" and "Open"; `vertical-lab/notes/point_of_use.md` §2.1 and "Open"; `vertical-lab/safety/electrical-safety.md` §5 and §9.

**Add after**

````text
- `safety/fire-blanket-burn-kit.md` §7: [G5025](https://www.webstaurantstore.com/guardian-equipment-g5025-wall-mounted-drench-unit-with-squeeze-valve-and-8-pvc-hose/436G5025.html). `safety/hand-wash-sinks.md` §8: [G1805](https://www.webstaurantstore.com/guardian-equipment-g1805-autoflow-right-hand-deck-mounted-eyewash-station-with-90-degree-swivel/436G1805.html) (snippet).
````

**Insert**
````markdown

---

## 23. Amerex: Class D and ABC extinguishers, brackets, agent, and their service

### 1. What we'd buy
- **Nine B570** 30 lb Class D (Super D, P/N 16882) with wall hooks: seven on posts at the powder stations, one on each MiR250. **$958.01** each (Grainger 8C249, the lab's own unit, DAL #126). In PR #318's bill.
- **Two 811 vehicle brackets** for the MiR units ($79.95, Fire Supply Depot), each with an adapter plate (about $60, *ours*).
- **Two 680R** 150 lb wheeled Class D units (P/N 10897) at the atomizer and the EOS: **$11,541** each (Tiger Medical's sale price; list $16,589.79; All Security Equipment $10,932; up to $22,573). EHS to confirm they are wanted.
- **Two 50 lb Super D pails** (Brooks 50DPAIL, about **$519**, absupply.net) and metal scoops (Safety Emporium 09461, price not found).
- **Three B456** 10 lb ABC units with 801 brackets on the racking (**$92.99**, Webstaurant; in PR #318's bill), and **a fourth** within 20 ft of the MiR chargers if the fire marshal treats a MiR250 as a powered industrial truck (IFC §309.5; candidate x −2300, y −12150, `electrical-safety.md` §5).
- Posts, signs, flag signs and tape are *ours* (about $150, $20, $35 and $30 each). In all about **$34,500** for the Class D set and **$444** for the ABC units (`notes/safety.md`).
- **Service:** monthly checks; an annual service by a contractor (BYU Risk Management doesn't service Class D; the College's industrial hygienist suggested **Associated Fire Protection, Salt Lake City**); 6-year maintenance and 12-year hydrostatic test; recharge after any use.
- **Model check (2026-12-01):** not checked for #331. `notes/safety.md` corrected an earlier B402 (a 5 lb unit) to the B456.

### 2. Specs
B570: 35 × 13 × 8 in (the 35 in includes the hose coil), 53 lb shipping, 195 psig, 3-6 ft range, 24 s. 680R: 52 × 28 × 45 in, 444 lb shipping, argon-driven at 125 psi, 25 ft hose. B456: 4-A:80-B:C, 20 × 7.75 × 5 in. Heights to NFPA 10 6.1.3.8.

### 3. Contact
Amerex: **to find**. Resellers in the docs: Grainger, Fire Supply Depot, Tiger Medical, All Security Equipment, absupply.net, Webstaurant. Associated Fire Protection (Salt Lake City): **to find**.

### 4. Open questions
Is Super D (or Ansul's Met-L-X or Lith-X) **listed for aluminium powder**? May a B570 ride vertical in an 811 on a MiR250 that accelerates at 0.3 m/s² and turns on the spot? The 680R's real cylinder sizes. Who services wheeled and Class D units in Utah, and at what price a unit a year.

### 5. Intake
9 Class D + 2 wheeled + 3-4 ABC; two units ride mobile robots; aluminium and copper alloy powders; no water, no CO₂ on the powder.

### 6. Draft email
> **To:** Amerex (contact **[to find]**), copy Associated Fire Protection (Salt Lake City)
> **Subject:** Class D for aluminium powder: 9 × B570, 2 × 680R, 2 × 811, 3-4 × B456, and annual service, BYU
>
> Hello, please quote nine B570s, two 680Rs, two 811 brackets, two 50 lb Super D pails and four B456s, academic price, and an annual service price in Utah. Is Super D listed for aluminium powder, and may a B570 ride vertical in an 811 on a mobile robot? [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 or earlier in the docs)
`notes/safety.md` (bills and sources: [Amerex Class D datasheet](https://amerex-fire.com/upl/downloads/library/class-d-extinguishers.pdf), [wheeled catalogue](https://amerex-fire.com/upl/downloads/library/wheeled-extinguisher-catalog-english.pdf), [811](https://www.firesupplydepot.com/amerex-811-vehicle-extinguisher-bracket.html), [680R](https://tigermedical.com/products/150-lbs-wheeled-sodium-chloride-dry-powder-fire-extinguisher-amr680r), [Brooks 50DPAIL](https://absupply.net/brooks-50dpail-univ-dc-class-d-dry-powder-sodium-chloride-50-lbs.aspx), [B456](https://www.webstaurantstore.com/amerex-fe-b456-10-lb-dry-chemical-abc-fire-extinguisher-with-wall-bracket-14967-ul-rating-4a-80b-c/62B14967.html)); `notes/point_of_use.md` §2.1; `safety/electrical-safety.md` §5.
````

#### 331-md-21. New section 24, PureAire

**Why:** `vertical-lab/notes/safety.md` "Oxygen monitors where argon and nitrogen are used" and "Open, for the other assets"; `vertical-lab/safety/gas-cylinders.md` §5 and §7; `vertical-lab/safety/hydrogen-detection.md` §4 and "What to buy and do".

**Add after**

````text
`notes/safety.md` (bills and sources: [Amerex Class D datasheet](https://amerex-fire.com/upl/downloads/library/class-d-extinguishers.pdf), [wheeled catalogue](https://amerex-fire.com/upl/downloads/library/wheeled-extinguisher-catalog-english.pdf), [811](https://www.firesupplydepot.com/amerex-811-vehicle-extinguisher-bracket.html), [680R](https://tigermedical.com/products/150-lbs-wheeled-sodium-chloride-dry-powder-fire-extinguisher-amr680r), [Brooks 50DPAIL](https://absupply.net/brooks-50dpail-univ-dc-class-d-dry-powder-sodium-chloride-50-lbs.aspx), [B456](https://www.webstaurantstore.com/amerex-fe-b456-10-lb-dry-chemical-abc-fire-extinguisher-with-wall-bracket-14967-ul-rating-4a-80b-c/62B14967.html)); `notes/point_of_use.md` §2.1; `safety/electrical-safety.md` §5.
````

**Insert**
````markdown

---

## 24. PureAire Monitoring Systems: oxygen monitors, and an MPS hydrogen head

### 1. What we'd buy
- **Eight 99028 O₂ deficiency monitors with remote sensors** (zirconium oxide, 0-25 % O₂, alarms at 19.5 % and 18.0 %), each with a **42002 horn/strobe**, a post and a CAUTION sign: the gas manifold, glovebox, rePowder, MIDI, DED, EOS, the ICP-MS dewar, and the N₂ generator. **$2,375** each ($2,375-2,755; **$2,255** on PureAire's page on 2026-12-01) and **$220** a strobe ($220-315). In PR #318's bill; about $26,100 with the showers and ABC units (`notes/safety.md`). In the 6,000 and 10,000 ft² layouts the manifold's unit moves to the plant room with the gas bank (0 new).
- **One more, inside Shuttle 2** at its service door, only if helium rides on tray M: about **$2,500** with its horn and strobe (`gas-cylinders.md` §5).
- **Option: MPS hydrogen heads (98001)** for the roof deck, **$2,765** each, if MPS is chosen over catalytic beads (section 25): 5 / 7 / 9 heads for 3,000 / 6,000 / 10,000 ft², $2,500-4,500 each installed (*ours*).
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
99028: zirconium-oxide sensor, over 10 years' life, 10-30 ft cable, two relays and a fault relay, 90 dB horn, 4-20 mA, 24 VDC. The sensor goes 12 in up for argon (PureAire's lowest), at 5 ft for nitrogen.

### 3. Contact
**To find** (the docs link only PureAire's product pages).

### 4. Open questions
The sensor head's size, and a mounting height for argon (`notes/safety.md`); a central panel and alarms at the entrances instead of standalone units; a strobe colour apart from the hydrogen alarms' amber; the MPS head's "zero calibration" and "15+ years" claims, its listing (UL 2075 or FM 6320) and a bump test at 36 ft; calibration intervals.

### 5. Intake
Argon (5N) and nitrogen in a lab with a 36 ft roof; 8-9 monitors, one inside a Shuttle; the alarms reach an on-call person.

### 6. Draft email
> **To:** PureAire **[contact to find]**
> **Subject:** Quote: 9 × 99028 O₂ monitors with 42002 strobes, and 98001 MPS hydrogen heads, BYU
>
> Hello, please quote nine 99028 monitors with 42002 horn/strobes, and six 98001 MPS LEL heads for hydrogen at a 36 ft roof deck, academic price. Please give the sensor head's size, the mounting height you advise for argon, calibration and bump-test intervals, the 98001's listing, and spares. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 or earlier in the docs)
[99028 product page](https://www.pureairemonitoring.com/product/oxygen-deficiency-monitor-with-remote-sensor/) and [manual](https://www.pureairemonitoring.com/wp-content/uploads/2024/04/99028-Air-Check-O2-Remote-25-Manual.pdf) (via `notes/safety.md`); [O₂ monitors](https://www.pureairemonitoring.com/product-category/oxygen-monitors-o2/) (`gas-cylinders.md` §7); [98001 MPS](https://www.pureairemonitoring.com/mps-lel-flammable-gas-monitor/) (`hydrogen-detection.md`).
````

#### 331-md-22. New section 25, hydrogen and leak detection

**Why:** `vertical-lab/safety/hydrogen-detection.md` §4-§7 and "What to buy and do"; `vertical-lab/safety/gas-cylinders.md` §3 and §7.

**Add after**

````text
[99028 product page](https://www.pureairemonitoring.com/product/oxygen-deficiency-monitor-with-remote-sensor/) and [manual](https://www.pureairemonitoring.com/wp-content/uploads/2024/04/99028-Air-Check-O2-Remote-25-Manual.pdf) (via `notes/safety.md`); [O₂ monitors](https://www.pureairemonitoring.com/product-category/oxygen-monitors-o2/) (`gas-cylinders.md` §7); [98001 MPS](https://www.pureairemonitoring.com/mps-lel-flammable-gas-monitor/) (`hydrogen-detection.md`).
````

**Insert**
````markdown

---

## 25. Hydrogen and leak detection: CTI, ACI, Honeywell, Macurco, RLE, ASCO, calibration gas

### 1. What we'd buy
All **recommended**, none found to be required (the fire marshal may require it through the dust hazard analysis). Wet aluminium powder can make hydrogen; it collects at the roof deck and in the Shuttles' tops.
- **Roof-deck %LEL heads**, catalytic bead or MPS, calibrated on hydrogen: **5 / 7 / 9** heads (3,000 / 6,000 / 10,000 ft², each with the glovebox's), one in the joist bay over each source cluster, within 12 in of the deck. CTI **GG-LEL2-H2** (CTI lists the GG-LEL2 line at $1,275-2,051, snippet) or ACI **Q5-H2-100L-0-X** (about $1,050-1,100, snippet), or PureAire's MPS 98001 (section 24). About $2,500-4,500 each installed (*ours*).
- **Shuttle-top ppm heads, 2:** CTI **GG-H2-EC-1000** (0-1,000 ppm, $1,249, snippet; a new cell $444) or ACI **Q5-H2-1000P-O-X** with Modbus ($1,700, snippet). About $1,800-2,500 each installed.
- **For the 13-unit array only:** a Honeywell **VESDA Sensepoint XCL** with the XCL-LB-H2 cartridge on short sample pipes (quote only; about $10,000-20,000 if it shares the smoke detection's pipes, *ours*). It replaced the discontinued VESDA ECO.
- **One controller:** Macurco **DVP-120M** (12 analog and 87 Modbus inputs, 3 relays, **$1,913**) or Honeywell **Touchpoint Plus** with battery backup ($4,404, snippet); $4,000-8,000 installed with relay modules and programming.
- **4-6 amber horn/strobes**, Macurco **HS-A** ($203, snippet), signs about $20; an **entrance monitor**, CTI **EM2-24** ($993, snippet).
- **Leak sensors:** RLE **LD310** controllers ($267-312, snippet) and **SC-50** cable ($531 for 50 ft, snippet): a cable and a spot per Shuttle, a spot under each chiller (about 6 on #318's floor); $800-1,200 per Shuttle installed.
- **Four normally closed valves** on the Shuttles' chilled water, ASCO **Redhat 8210G004LF**, 1 in, 24 VDC ($314, snippet; $600-900 each installed).
- **Calibration gas:** Portagas 2 % H₂ in air (50 % of the LEL), 100 L, **$158**, with a 0.5 L/min regulator, **$136**; Sensidyne 500 ppm H₂, 103 L, **$271**; 1-2 cylinders a year.
- **At the forming-gas cylinder, only if it is argon-based:** a Macurco **HD-11** ($348.54, `gas-cylinders.md` §7).
- **Totals (*ours*):** about $30,000-60,000 for #318's floor in a 3,000-6,000 ft² building before the exhaust fans; $100,000-150,000 with the 13-unit array; upkeep $3,000-6,000 a year.
- **Model check (2026-12-01):** not checked for #331, except the VESDA ECO's replacement above (snippet).

### 2. Specs
Setpoints: early 400 ppm for 5 minutes (Shuttle ppm heads), warning 10 % LEL (4,000 ppm), alarm 25 % LEL (10,000 ppm; IFC §916.8), fault. Alarms latch. Interlocks by relay, locally: water shut, docking stopped, exhaust to full, power to the alarming Shuttle cut from outside it (`hydrogen-detection.md` §6).

### 3. Contact
**To find** for every maker. Sellers in the docs: Keep Supply, Kele, Building Controls Group, Zoro, absupply.net, Gas Detectors USA, Sensidyne.

### 4. Open questions
Listing (UL 2075 or FM 6310/6320) and Class I, Division 2, Group B where needed; hydrogen calibration intervals and remote calibration through a tube at 36 ft; the electrochemical cell's humidity rating for dry Utah winters; Modbus or BACnet to the dashboard; standby power or a trouble signal (IFC §916.5); a supervisory signal through the fire alarm, if the fire marshal approves (§916.10).

### 5. Intake
A 36 ft high bay, two 9-10.5 m Shuttles holding powder and chilled water, 4-9 roof heads, 2 Shuttle heads, one controller, horns at each zone and entrance.

### 6. Draft email
> **To:** a gas-detection distributor for CTI, ACI and Macurco **[to find]**
> **Subject:** Budgetary quote: hydrogen detection at a 36 ft roof and inside two storage lifts, with leak interlocks, BYU
>
> Hello, please quote 6 roof-deck %LEL hydrogen heads, 2 ppm heads, a controller with relays and Modbus, 6 amber horn/strobes, an entrance monitor, leak sensing for two units and calibration gas, installed if you install. Please give listings, calibration intervals (and remote calibration at 36 ft) and spares. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/hydrogen-detection.md` "What to buy and do" links each item: [CTI GG-LEL2-H2](https://www.keepsupply.com/cti-gg-lel2-h2-gas-sensor-hydrogen-0-100-lel-4-20-ma-output-explosion-proof-housing), [ACI Q5-H2-100L-0-X](https://www.kele.com/product/gas-and-specialty-sensors/toxic-combustible/aci/q5h2100l0x), [CTI GG-H2-EC-1000](https://www.keepsupply.com/gg-h2-ec-1000-cti-gas-sensor-hydrogen-0-1-000-ppm-electrochemical-4-20-ma-output), [VESDA Sensepoint XCL](https://buildings.honeywell.com/gb/en/products/by-category/sensors/air-quality-sensors/vesda-sensepoint-xcl-xrl-replacement-h2-gas-sensor), [Macurco DVP-120M](https://buildingcontrolsgroup.com/products/dvp-120m), [Macurco HS-A](https://www.kele.com/product/gas-and-specialty-sensors/gas-accessories/macurco/hs-a), [CTI EM2-24](https://www.keepsupply.com/em2-24-calibration-technologies-gas-detection-entrance-monitor-lcd-24vdc-does-not-include-sensor-or-power-supply), [RLE LD310](https://www.kele.com/product/leak/leak-detection/rle-technologies/ld310), [ASCO 8210G004LF](https://zoro.com/redhat-24v-dc-brass-solenoid-valve-normally-closed-1-in-pipe-size-8210g004lf-24dc/i/G7718691), [Portagas](https://www.gasdetectorsusa.com/GDUSA/Product.asp?pid=2453), [Sensidyne](https://sensidyne.com/shop/hydrogen-h2-500-ppm-in-air-103-sl/); `gas-cylinders.md` §7: [Macurco HD-11](https://absupply.net/macurco-hd11-hydrogen-gas-detector.aspx).
````

#### 331-md-23. New section 26, Justrite

**Why:** `vertical-lab/safety/flammable-corrosive-storage.md` §3, §4 and §7; `vertical-lab/safety/gas-cylinders.md` §4 and §7; `vertical-lab/safety/electrical-safety.md` §5 and §9.

**Add after**

````text
`safety/hydrogen-detection.md` "What to buy and do" links each item: [CTI GG-LEL2-H2](https://www.keepsupply.com/cti-gg-lel2-h2-gas-sensor-hydrogen-0-100-lel-4-20-ma-output-explosion-proof-housing), [ACI Q5-H2-100L-0-X](https://www.kele.com/product/gas-and-specialty-sensors/toxic-combustible/aci/q5h2100l0x), [CTI GG-H2-EC-1000](https://www.keepsupply.com/gg-h2-ec-1000-cti-gas-sensor-hydrogen-0-1-000-ppm-electrochemical-4-20-ma-output), [VESDA Sensepoint XCL](https://buildings.honeywell.com/gb/en/products/by-category/sensors/air-quality-sensors/vesda-sensepoint-xcl-xrl-replacement-h2-gas-sensor), [Macurco DVP-120M](https://buildingcontrolsgroup.com/products/dvp-120m), [Macurco HS-A](https://www.kele.com/product/gas-and-specialty-sensors/gas-accessories/macurco/hs-a), [CTI EM2-24](https://www.keepsupply.com/em2-24-calibration-technologies-gas-detection-entrance-monitor-lcd-24vdc-does-not-include-sensor-or-power-supply), [RLE LD310](https://www.kele.com/product/leak/leak-detection/rle-technologies/ld310), [ASCO 8210G004LF](https://zoro.com/redhat-24v-dc-brass-solenoid-valve-normally-closed-1-in-pipe-size-8210g004lf-24dc/i/G7718691), [Portagas](https://www.gasdetectorsusa.com/GDUSA/Product.asp?pid=2453), [Sensidyne](https://sensidyne.com/shop/hydrogen-h2-500-ppm-in-air-103-sl/); `gas-cylinders.md` §7: [Macurco HD-11](https://absupply.net/macurco-hd11-hydrogen-gas-detector.aspx).
````

**Insert**
````markdown

---

## 26. Justrite: flammable and corrosive cabinets, safety cans, bonding wires, cylinder brackets, a battery cabinet

### 1. What we'd buy
- **Flammable-liquid cabinet, 45 gal, self-closing, double door, 894520:** **$1,875** (Global Industrial), for stock solvents and new aerosol cans (BYU's plan, p. 9, puts flammables in cabinets).
- **Corrosive cabinet, 12 gal, steel, self-closing, 891222:** $1,260 (Zoro, snippet), for Weck's reagent, KMnO₄, NaOH and Na₂S, kept out of the acid cabinet (IFC §5003.9.8).
- **Nine polyethylene cabinet trays, 29053:** $141.99 each (snippet), one chemical class to a tray.
- **Safety cans:** two Type I 1 gal **7110100** ($55.22, snippet) and one Type II 5 gal **7250130** ($126.92); a waste-IPA can **14765** ($240.71, snippet) unless BYU's free 5 gal container is used; two **08496** bonding wires ($57.56, snippet); one 6 gal self-closing wipes can **09100** ($90.95, snippet).
- **Cylinder brackets with chains:** eight two-cylinder **35268** ($178.47, CP Lab Safety) and four one-cylinder **35254** ($70.79, DK Hardware), about **$1,710**, two restraints per cylinder for Seismic Design Category D.
- **Option:** a lithium-ion charging cabinet **231703** ($2,950-3,600, snippet), only if spare or tool batteries are kept.
- In all about **$5,900** new for the storage items (`flammable-corrosive-storage.md` §7), plus about **$5,000** for #371's two hood-base cabinets (Labconco's acid cabinet, section 12, and a solvent cabinet, about $2,500).
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
894520: 1092 × 457 × 1651 mm, anchored to the slab; unvented with its bungs in unless the fire marshal asks for a vent. At most 60 gal of Category 1-3 liquid inside (OSHA 1910.106(d)(3)(i)). Safety cans listed to UL 30.

### 3. Contact
Justrite: **to find**. Resellers in the docs: Global Industrial, Zoro, Hisco, Airgas (Airgas's contacts in section 11), TestEquity, CP Lab Safety, DK Hardware, Gempler's.

### 4. Open questions
Whether the 12 gal steel cabinet counts as a §5003.8.7 cabinet; venting into the hood's duct (NFPA 30 §9.5); a divided cabinet as two; seismic anchoring kits; lead times.

### 5. Intake
IPA under about 20 L on site, mL-scale acids, Weck's reagent (an oxidizer), a 5 gal acid-waste container; Seismic Design Category D.

### 6. Draft email
> **To:** a Justrite distributor **[to find]**
> **Subject:** Quote: 894520, 891222, 9 × 29053, safety cans, 8 × 35268, 4 × 35254, BYU
>
> Hello, please quote these with seismic anchoring and delivery to Provo, UT, academic price, and say whether the 891222 is a steel cabinet to NFPA 30. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/flammable-corrosive-storage.md` §7 ([894520](https://www.globalindustrial.com/p/flammable-cabinet-self-close-double-door-45-gallon-capacity-43w-x-18d-x-65h), [891222](https://zoro.com/justrite-corrosive-safety-cabinet-12-gal-blue-891222/i/G2812652), [29053](https://www.zoro.com/justrite-safety-cabinet-tray-yellow-polyethylene-29053/i/G604258903/), [7110100](https://www.hisco.com/Catalog/Cleanroom-Laboratory/Lab-Equipment-Supplies/Carboys-Jerricans/7110100-27725), [7250130](https://www.globalindustrial.com/p/safety-filling-can-type-2-with-flexible-nozzle-five-gallon-galvanized-steel), [08496](https://www.testequity.com/product/10068325-08496), [09100](https://newemarket.airgas.com/product/Safety-Products/Environmental/Safety-Cabinets-%26-Cans/p/JTR09100)); `gas-cylinders.md` §7 ([35268](https://www.cplabsafety.com/gas-cylinder-support-bracket-chain-2-cylinder-capacity-wall-mount-steel-justrite/jp-35268), [35254](https://www.dkhardware.com/justrite-35254-gas-cylinder-storage-bracket-wall-mount-1-cylinder-capacity-chain-strap-steel-product-8280167.html)); `electrical-safety.md` §9 ([231703](https://gemplers.com/products/justrite-lithium-ion-battery-charging-cabinet)).
````

#### 331-md-24. New section 27, Master Lock and Brady

**Why:** `vertical-lab/safety/lockout-tagout.md` §5 and §8; `vertical-lab/safety/electrical-safety.md` §4 and §9; `vertical-lab/safety/flammable-corrosive-storage.md` §7; `vertical-lab/safety/cold-storage-and-food.md` §3 and §5; `vertical-lab/safety/egress-and-emergency-info.md` §10; `vertical-lab/safety/chemical-hygiene-plan.md` §5 and §9.

**Add after**

````text
`safety/flammable-corrosive-storage.md` §7 ([894520](https://www.globalindustrial.com/p/flammable-cabinet-self-close-double-door-45-gallon-capacity-43w-x-18d-x-65h), [891222](https://zoro.com/justrite-corrosive-safety-cabinet-12-gal-blue-891222/i/G2812652), [29053](https://www.zoro.com/justrite-safety-cabinet-tray-yellow-polyethylene-29053/i/G604258903/), [7110100](https://www.hisco.com/Catalog/Cleanroom-Laboratory/Lab-Equipment-Supplies/Carboys-Jerricans/7110100-27725), [7250130](https://www.globalindustrial.com/p/safety-filling-can-type-2-with-flexible-nozzle-five-gallon-galvanized-steel), [08496](https://www.testequity.com/product/10068325-08496), [09100](https://newemarket.airgas.com/product/Safety-Products/Environmental/Safety-Cabinets-%26-Cans/p/JTR09100)); `gas-cylinders.md` §7 ([35268](https://www.cplabsafety.com/gas-cylinder-support-bracket-chain-2-cylinder-capacity-wall-mount-steel-justrite/jp-35268), [35254](https://www.dkhardware.com/justrite-35254-gas-cylinder-storage-bracket-wall-mount-1-cylinder-capacity-chain-strap-steel-product-8280167.html)); `electrical-safety.md` §9 ([231703](https://gemplers.com/products/justrite-lithium-ion-battery-charging-cabinet)).
````

**Insert**
````markdown

---

## 27. Master Lock and Brady: lockout hardware, labels, spill kits, floor tape, a label printer

### 1. What we'd buy
**Master Lock** (lockout, `lockout-tagout.md` §8): two covered ten-lock **1483BP410** stations with ten padlocks ($321 each, snippet); **50 red 410RED** personal padlocks, 20 of which come with the stations ($19.64 list; about $590 for 30); **10 keyed-alike** operations locks in a third colour (about $200); two **498A** group lockout boxes ($56.49, snippet); twelve **420** hasps ($7.20 list); 24 **493B** breaker lock-offs ($8-11, snippet; check the fit once the panels are chosen); ten **S3068** universal valve lockouts ($55.55 list), plus those on the P2 isolation boards; ten **487** plug lockouts ($19.04 list), one large enough for the rePowder's 32 A plugs; four **S3910** cylinder-valve lockouts ($23.39, snippet); 120 **497A** tags with 50 lb ties ($15.15 for 12, snippet). The stations, locks, devices and testers come to about **$4,000** (*ours*).

**Brady:** **121104** arc-flash labels, 4 × 6 in, for 16 points (18 with the EOS and Meltio cell; 26 more with a 13-unit array), $2.76-3.15 each in packs of 5 (Zoro); small warning labels on the 14 dock contactor boxes (about $3); an electrical lockout kit **153669/153670** ($65-116); six **65645** pneumatic quick-disconnect lockouts (about $111 for six, snippet); two **SKH-20** 20 gal chemical spill kits ($269.99, snippet; neutralizer not priced); **45233** "No food or drink to be stored in this refrigerator" labels ($31.79 for 100); **104371** 4 in floor tape for the exits' keep-clear zones (1 / 2 / 2 rolls, about $94); and an **M611** portable label printer kit for GHS labels on bottles, racks and cylinders ($1,089.99, CDW), or a Zebra ZD421t (section 40).
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
Personal locks keyed differently, one key each, labelled with the holder's name and photo; operations locks keyed alike; tags "DANGER, DO NOT OPERATE" on every lock (1910.147(c)(5)(ii)(C)). Arc-flash labels come from the study (section 28).

### 3. Contact
Master Lock and Brady: **to find** (the docs link their product pages and Zoro, CDW, mc-mc.com).

### 4. Open questions
Breaker lock-offs that fit the chosen panels; a plug lockout for 32 A CEE plugs; keyed-alike sets in a third colour; arc-flash label stock that survives the plant room; label printer software on Linux.

### 5. Intake
2 lockout stations, 6-10 authorized people, about 50 isolation points (about 550 with the 13-unit array); contractors bring their own locks.

### 6. Draft email
> **To:** a Master Lock and Brady distributor **[to find]**
> **Subject:** Quote: lockout program hardware (2 × 1483BP410, 30 × 410RED, 10 keyed-alike, devices, tags) and Brady labels, BYU
>
> Hello, please quote the items in our list (attached), academic price, with keyed-alike and keyed-different options and lead times. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/lockout-tagout.md` §8 ([1483BP410](https://www.zoro.com/master-lock-lockout-station-wall-mounted-10-lock-covered-station-with-410red-zenex-thermoplastic-padlocks-1483bp410/i/G1725577/), [410RED](https://www.masterlock.com/products/product/410RED), [498A](https://zoro.com/master-lock-lockout-tagout-portable-group-lock-box-steel-hinged-12-padlocks-6-in-x-925-in-x-375-in-red-498a/i/G1073861), [420](https://www.masterlock.com/products/product/420), [493B](https://www.zoro.com/master-lock-circuit-breaker-lockout-standard-single-and-double-toggles-493b/i/G1042212/), [S3068](https://www.masterlock.com/products/product/S3068), [487](https://www.masterlock.com/products/product/487), [S3910](https://www.zoro.com/master-lock-pressurized-gas-valve-lockout-use-for-up-to-3in-dia-valves-s3910/i/G208576397/), [497A](https://www.masterlock.com/products/product/497A), [Brady 65645](https://mc-mc.com/Product/brady-65645)); `electrical-safety.md` §9 ([121104](https://zoro.com/brady-label-vinyl-4inhx6inw-danger-pk5-121104/i/G9387287), [153670](https://www.bradyid.com/lockout-tagout/kits/electrical-lockout-tagout-kit-nylon-safety-lockout-padlocks-in-toolbox-pid-153670)); `flammable-corrosive-storage.md` §7 ([SKH-20](https://zoro.com/brady-spill-kit-chemhazmat-yellow-skh-20/i/G0547382)); `cold-storage-and-food.md` §3 ([45233](https://www.bradyid.com/products/no-food-drink-to-be-stored-in-this-refrigerator-labels-pid-45233)); `egress-and-emergency-info.md` §10 ([104371](https://zoro.com/brady-floor-marking-tape-roll-4in-w-100-ft-l-104371/i/G4297605)); `chemical-hygiene-plan.md` §9 ([M611](https://www.cdw.com/product/brady-m611-label-printer-b-w-thermal-transfer/8325083)).
````

#### 331-md-25. New section 28, electrical safety hardware

**Why:** `vertical-lab/safety/electrical-safety.md` §1-§6 and §9; `vertical-lab/safety/lockout-tagout.md` §3 and §8; `vertical-lab/safety/placements/electrical-safety.tsv`.

**Add after**

````text
`safety/lockout-tagout.md` §8 ([1483BP410](https://www.zoro.com/master-lock-lockout-station-wall-mounted-10-lock-covered-station-with-410red-zenex-thermoplastic-padlocks-1483bp410/i/G1725577/), [410RED](https://www.masterlock.com/products/product/410RED), [498A](https://zoro.com/master-lock-lockout-tagout-portable-group-lock-box-steel-hinged-12-padlocks-6-in-x-925-in-x-375-in-red-498a/i/G1073861), [420](https://www.masterlock.com/products/product/420), [493B](https://www.zoro.com/master-lock-circuit-breaker-lockout-standard-single-and-double-toggles-493b/i/G1042212/), [S3068](https://www.masterlock.com/products/product/S3068), [487](https://www.masterlock.com/products/product/487), [S3910](https://www.zoro.com/master-lock-pressurized-gas-valve-lockout-use-for-up-to-3in-dia-valves-s3910/i/G208576397/), [497A](https://www.masterlock.com/products/product/497A), [Brady 65645](https://mc-mc.com/Product/brady-65645)); `electrical-safety.md` §9 ([121104](https://zoro.com/brady-label-vinyl-4inhx6inw-danger-pk5-121104/i/G9387287), [153670](https://www.bradyid.com/lockout-tagout/kits/electrical-lockout-tagout-kit-nylon-safety-lockout-padlocks-in-toolbox-pid-153670)); `flammable-corrosive-storage.md` §7 ([SKH-20](https://zoro.com/brady-spill-kit-chemhazmat-yellow-skh-20/i/G0547382)); `cold-storage-and-food.md` §3 ([45233](https://www.bradyid.com/products/no-food-drink-to-be-stored-in-this-refrigerator-labels-pid-45233)); `egress-and-emergency-info.md` §10 ([104371](https://zoro.com/brady-floor-marking-tape-roll-4in-w-100-ft-l-104371/i/G4297605)); `chemical-hygiene-plan.md` §9 ([M611](https://www.cdw.com/product/brady-m611-label-printer-b-w-thermal-transfer/8325083)).
````

**Insert**
````markdown

---

## 28. Electrical safety and isolation hardware, and the arc-flash study

### 1. What we'd buy
- **An arc-flash study** (short-circuit, coordination, incident energy) by an electrical engineer once the design is fixed: **$3,000-10,000** (*ours*, between e-Hazard's $3,000 and $70,000 examples). Its labels are Brady's (section 27).
- **The electrical bay** in rack N's bays 5-6: **T1** 480-208Y/120 V and **T2** 480-400Y/230 V, 112.5 kVA ventilated dry-type, and panelboards **LP-N, LP-S** (208Y/120 V) and **PP-4** (400Y/230 V), on a 480 V feeder of about 400 A. **No maker is named and nothing is priced**: they are part of the electrical fit-out (`facility/utilities.md` §4), with 30-65 weeks' lead time.
- **GFCI:** about 10 Leviton **GFNT2** self-test receptacles in 5 boxes ($22-42 each); two Square D **QO230GFI** 30 A 2-pole breakers on tray F ($90-390); optionally one Littelfuse **Shock-Block SB6100-200-0** (UL 943C, 480 V, about $4,100, snippet).
- **EPO (recommended, not required):** two STI **SS2231PO-EN** stations ($89.99), hard-wired to shunt-trip mains on LP-N, LP-S and PP-4; shunt trips and wiring $2,000-6,000 (*ours*).
- **Lockable isolation (lockout P1-P4):** twelve Altech **KEM325UL** 25 A padlockable switches with auxiliary contacts, one per powered tray ($124, snippet; $250-400 a tray installed, *ours*; 352 in a 13-unit array); about 14 padlockable valves on each P2 board and about 25 at P3 (ARO **104390-2**, about $50, snippet, or a ball valve with a Master Lock S3068); about 4 Meltric **DS** 30 A switch-rated receptacles ($205-394, snippets; the rePowder's 32 A plugs need the next size, price not found).
- **Testers:** two Fluke **T6-1000** ($349.99, snippet) and two **PRV240FS** proving units ($236.88, snippet).
- **Batteries:** a Vesco **CellSafe** pail with CellBlockEX ($225, snippet) by the MiR chargers. A Justrite 231703 cabinet (section 26) only if spares are kept.
- **Working-space marking:** 7 KEEP CLEAR 36/42 IN kits ($63-150: Superior Mark at Webstaurant, Accuform stencil at Staples).
- In all about **$8,000-27,000** for `electrical-safety.md`'s list, and about $19,000-32,000 for the lockout hardware with two Shuttles (`lockout-tagout.md` §8).
- **Vertiv** (the tray UPSs in `notes/ups.md`): not added here; its question (does a GFCI downstream of a GXT5 trip on battery; a remote EPO input) stays in `electrical-safety.md` §10 Q7.
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
Working space per NEC 110.26 (42 in at Condition 2 over 150 V); disconnect handles at most 2.0 m, 1.5 m recommended for lockout; GFCI within 6 ft of the showers if the inspector reads them as wet locations (NEC 210.8(B)).

### 3. Contact
**To find** for every maker and for the engineer. Sellers in the docs: Leviton's store, SupplyHouse, ichome, Webstaurant, Vesco, TestEquity, Zoro, MRO Supply, CDW, Mouser, Staples.

### 4. Open questions
Breaker lock-offs and shunt trips that fit the panels chosen; whether the tray's distribution box can be bought with the KEM325UL in it (at 352 trays); Meltric's size for 32 A plugs; who owns the arc-flash labels, us or the landlord.

### 5. Intake
About 117 kVA connected at round 11, 186 kVA with the EOS and Meltio cell; 480 V service; 208Y/120 V and 400Y/230 V panels; 12 powered trays on UPSs.

### 6. Draft email
> **To:** an electrical engineer for the arc-flash study, and an electrical distributor **[to find]**
> **Subject:** Arc-flash study for a 480 V lab fit-out, and GFCI, EPO and lockout hardware, BYU
>
> Hello, please quote an arc-flash and coordination study for a 480 V feeder, two 112.5 kVA transformers and three panelboards, and the hardware in our list (attached). [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/electrical-safety.md` §4 and §9 ([e-Hazard](https://e-hazard.com/how-much-does-an-arc-flash-study-cost/), [GFNT2](https://store.leviton.com/products/20-amp-125-volt-receptacle-20-amp-feed-through-self-test-smartlockpro-slim-gfci-gfnt2-pw), [QO230GFI](https://www.supplyhouse.com/Square-D-QO230GFI-QO-Quik-Gard-2-Pole-Ground-Fault-Protection-Miniature-Circuit-Breaker-120-240V-30A-10kA), [SB6100-200-0](https://ichome.com/product-detail/littelfuse/sb6100-200-0), [SS2231PO-EN](https://www.webstaurantstore.com/safety-technology-international-stopper-station-yellow-emergency-power-off-turn-to-reset-push-button-switch-with-flush-mount-universal-stopper-cover-ss2231po-en/472SS2231POEN.html), [Vesco](https://vescooil.com/products-services/environmental-services/battery-management-packaging-solutions)); `placements/electrical-safety.tsv`; `safety/lockout-tagout.md` §8 ([KEM325UL](https://www.testequity.com/category/Electronic-Production-Supplies/Electromechanical/Switches/Disconnect-Switches/10106178-KEM325UL), [ARO 104390-2](https://zoro.com/aro-lockout-valve-14-in-61-cfm-250-psi-104390-2/i/G2843827), [Meltric DS](https://www.mrosupply.com/products/96743361/as-markdown/), [T6-1000](https://www.cdw.com/product/fluke-networks-t6-1000-electrical-tester/7213910), [PRV240FS](https://www.mouser.com/ProductDetail/676-PRV240FS)).
````

#### 331-md-26. New section 29, 3M

**Why:** `vertical-lab/safety/respiratory-protection.md` §2, §4 and §6; `vertical-lab/safety/working-at-height.md` §5 and §7.

**Add after**

````text
`safety/electrical-safety.md` §4 and §9 ([e-Hazard](https://e-hazard.com/how-much-does-an-arc-flash-study-cost/), [GFNT2](https://store.leviton.com/products/20-amp-125-volt-receptacle-20-amp-feed-through-self-test-smartlockpro-slim-gfci-gfnt2-pw), [QO230GFI](https://www.supplyhouse.com/Square-D-QO230GFI-QO-Quik-Gard-2-Pole-Ground-Fault-Protection-Miniature-Circuit-Breaker-120-240V-30A-10kA), [SB6100-200-0](https://ichome.com/product-detail/littelfuse/sb6100-200-0), [SS2231PO-EN](https://www.webstaurantstore.com/safety-technology-international-stopper-station-yellow-emergency-power-off-turn-to-reset-push-button-switch-with-flush-mount-universal-stopper-cover-ss2231po-en/472SS2231POEN.html), [Vesco](https://vescooil.com/products-services/environmental-services/battery-management-packaging-solutions)); `placements/electrical-safety.tsv`; `safety/lockout-tagout.md` §8 ([KEM325UL](https://www.testequity.com/category/Electronic-Production-Supplies/Electromechanical/Switches/Disconnect-Switches/10106178-KEM325UL), [ARO 104390-2](https://zoro.com/aro-lockout-valve-14-in-61-cfm-250-psi-104390-2/i/G2843827), [Meltric DS](https://www.mrosupply.com/products/96743361/as-markdown/), [T6-1000](https://www.cdw.com/product/fluke-networks-t6-1000-electrical-tester/7213910), [PRV240FS](https://www.mouser.com/ProductDetail/676-PRV240FS)).
````

**Insert**
````markdown

---

## 29. 3M: respirators, PAPR and fall protection (via Uline, Global Industrial and others)

### 1. What we'd buy
- **Respirators for three wearers** (5-6 at ten a day): **6800** full-face (3 + 1 spare, **$295** at Uline H-1471; $177-231 at Zoro, snippet) with **2091 P100** filters (**$15** a pair, about 80 pairs a year, *ours*); **6502QL** half masks (3 + 1 spare, **$43**); a **Versaflo TR-800-ECK** intrinsically safe PAPR (1, 2 at ten a day; **$2,324-2,707**, $2,386 on sale at Enviro Safety Products) with **TR-6710N** HE filters ($95) and **S-433L** hoods ($100), 4-6 of each a year, and a spare **TR-830** battery (**$1,595**); **8210 N95s** for voluntary users ($28 a box of 20); **504** cleaning wipes ($60-95 a box of 100); optionally an **FT-30** qualitative fit-test kit ($540; refills $38).
- **3M RespExam** online medical evaluations, $25-29 a wearer a year (or $0 if the university pays).
- **Fall protection** (`working-at-height.md` §7): two DBI-SALA **ExoFit 1107813** harnesses (**$249.95**, Global Industrial), two **1231104** 4 ft restraint lanyards (**$165.95**), and only if the building's roof ladder lacks one, a **Lad-Saf 6118040** 40 ft cable kit (**$799**) with two **6160054** sleeves ($615-766).
- **Hearing:** two Peltor Optime 105 earmuffs come in the machining board's earplug set (section 39).
- About **$6,300-7,000** up front for the respirators (two cabinets add about $300) and **$2,500-4,000 a year** (`respiratory-protection.md` §6).
- **Model check (2026-12-01):** not checked for #331. The TR-600 is not intrinsically safe (3M's FAQ, snippet), so the TR-800 is chosen for Class II Division 1 areas.

### 2. Specs
APF 50 (full face, quantitative fit test), 10 (half mask), 25 or 1,000 (PAPR hood). The TR-800 with the TR-830 battery is UL-classified intrinsically safe for Class I, II, III, Division 1, Groups C-G, T4; its charger is not, and batteries and filters are changed only in non-hazardous locations.

### 3. Contact
3M: **to find**. Uline (most items): customer.service@uline.com, 1-800-295-5510 (section 19). Global Industrial, Enviro Safety Products, Zoro and Airgas list others.

### 4. Open questions
Academic pricing at Uline or a 3M distributor; the TR-800's lead time; whether BYU Risk Management supplies respirators and cartridges (its procedure says it will) so the lab buys only the PAPR and stock.

### 5. Intake
3 wearers, aluminium and copper alloy powder, no vapour cartridges needed (IPA under 20 L in closed vessels); classified (Class II Div 1) areas possible.

### 6. Draft email
> **To:** Uline (1-800-295-5510) or a 3M distributor **[to find]**
> **Subject:** Quote: 4 × 6800, 4 × 6502QL, 1 × TR-800-ECK with spare TR-830, filters, hoods, N95s, wipes; 2 harnesses and lanyards, BYU
>
> Hello, please quote these with academic pricing and lead times. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/respiratory-protection.md` §6 ([6800](https://www.uline.com/Product/Detail/H-1471/3M-Reusable-Respirators/3M-6800-Full-Face-Respirator-Medium), [2091](https://www.uline.com/Product/Detail/S-17120/Reusable-Respirators/3M-2091-Particulate-Filter-P100), [6502QL](https://www.uline.com/Product/Detail/H-9542/Reusable-Respirators/3M-6502QL-Half-Face-Respirator-Medium), [TR-800-ECK](https://envirosafetyproducts.com/3m-versaflo-tr-800-eck-powered-air-purifying-respirator-easy-clean-kit.html), [TR-830](https://www.uline.com/Product/Detail/S-26518/Reusable-Respirators/3M-TR-830-Intrinsically-Safe-Battery), [8210](https://www.uline.com/Product/Detail/S-5688/Disposable-Masks/3M-8210-N95-Industrial-Respirator), [504](https://www.uline.com/Product/Detail/S-19288/Reusable-Respirators/3M-504-Respirator-Cleaning-Wipes), [FT-30](https://www.uline.com/Product/Detail/S-20379/Reusable-Respirators/3M-FT-30-Fit-Test-Kit-Bitter), [RespExam](https://respexam.com/faq.asp)); `safety/working-at-height.md` §7 ([1107813](https://www.globalindustrial.com/p/hi-visibility-orange-vest-style-harness-1107813-w-front-back-d-ring-x-large), [1231104](https://www.globalindustrial.com/p/1231104-web-lanyard-4l-310-cap-lbs), [6118040](https://www.globalindustrial.com/p/dbi-sala-lad-saf-40-ft-vertical-safety-system-galvanized-steel-cable-6118040), [6160054](https://envirosafetyproducts.com/products/3m-dbi-sala-6160054-lad-saf-x3-detachable-cable-sleeve-9-5mm-1-each)).
````

#### 331-md-27. New section 30, AirGradient and a rented DustTrak

**Why:** `vertical-lab/safety/exposure-monitoring.md` §3, §6 and §7; `vertical-lab/safety/powder-grounding-bonding.md` §7 and §8; `vertical-lab/notes/airgradient.md` "Recommendation" and "Specifications".

**Add after**

````text
`safety/respiratory-protection.md` §6 ([6800](https://www.uline.com/Product/Detail/H-1471/3M-Reusable-Respirators/3M-6800-Full-Face-Respirator-Medium), [2091](https://www.uline.com/Product/Detail/S-17120/Reusable-Respirators/3M-2091-Particulate-Filter-P100), [6502QL](https://www.uline.com/Product/Detail/H-9542/Reusable-Respirators/3M-6502QL-Half-Face-Respirator-Medium), [TR-800-ECK](https://envirosafetyproducts.com/3m-versaflo-tr-800-eck-powered-air-purifying-respirator-easy-clean-kit.html), [TR-830](https://www.uline.com/Product/Detail/S-26518/Reusable-Respirators/3M-TR-830-Intrinsically-Safe-Battery), [8210](https://www.uline.com/Product/Detail/S-5688/Disposable-Masks/3M-8210-N95-Industrial-Respirator), [504](https://www.uline.com/Product/Detail/S-19288/Reusable-Respirators/3M-504-Respirator-Cleaning-Wipes), [FT-30](https://www.uline.com/Product/Detail/S-20379/Reusable-Respirators/3M-FT-30-Fit-Test-Kit-Bitter), [RespExam](https://respexam.com/faq.asp)); `safety/working-at-height.md` §7 ([1107813](https://www.globalindustrial.com/p/hi-visibility-orange-vest-style-harness-1107813-w-front-back-d-ring-x-large), [1231104](https://www.globalindustrial.com/p/1231104-web-lanyard-4l-310-cap-lbs), [6118040](https://www.globalindustrial.com/p/dbi-sala-lad-saf-40-ft-vertical-safety-system-galvanized-steel-cable-6118040), [6160054](https://envirosafetyproducts.com/products/3m-dbi-sala-6160054-lad-saf-x3-detachable-cable-sleeve-9-5mm-1-each)).
````

**Insert**
````markdown

---

## 30. AirGradient monitors, and a TSI DustTrak to calibrate them (rented)

### 1. What we'd buy
- **AirGradient ONE (I-9PSL), assembled, $230:** the **23** already in #318's bill (12 powered trays, 11 floor stations; $5,290); **3 more** (2 at 3,000 ft²) at the machining cell, outside the powder-room door and on the clean side of the lab door ($690); and **1 in the powder room** to log RH (`powder-grounding-bonding.md` §8), which may be the same unit as the one outside its door.
- **AirGradient Open Air (O-1PST), $225:** 1 outdoors at the make-up air intake, the reference the alarms subtract.
- **A TSI DustTrak II 8530 or DRX 8533, rented** for the baseline month: $1,200 or $2,100 a month (Field Environmental); new by quote only; a used DRX 8533 about $9,500 (Raeco).
- **Use:** a process alarm (notice at about 25 µg/m³ PM2.5 over the outdoor reference; stop powder work at about 250 µg/m³), never a life-safety alarm (`exposure-monitoring.md` §6).
- **Model check (2026-12-01):** not checked for #331. `notes/airgradient.md` (2026-11-20) found only the ONE and the Open Air on sale; the DIY kits are marked "Replaced by newer instructions".

### 2. Specs
ONE: Plantower PMS5003, Senseair S8, Sensirion SGP41 and SHT40; Wi-Fi only (no Ethernet or PoE); USB-C, needs a 5 V supply of at least 2 A; about 1 W typical (*ours*); limit about 50 °C from its parts. Open Air: PMS5003T, reads warm; parts stop at about −10 °C.

### 3. Contact
AirGradient: **to find** (the docs link only <https://www.airgradient.com/indoor/> and <https://www.airgradient.com/outdoor/>). DustTrak: Field Environmental (rental) and Raeco (used), contacts to find.

### 4. Open questions
The price of the **no-display ONE** the spec sheet says exists ("Also available without display") for the trays; a bulk price for 27-28 units; firmware support for local MQTT; the PM sensor's replacement (MTTF at least 3 years: budget a third of the units a year, about $2,000, *ours*).

### 5. Intake
27-28 indoor units on trays and stations, 1 outdoor; readings every 60 s to the lab's MQTT and MongoDB.

### 6. Draft email
> **To:** AirGradient **[contact to find]**
> **Subject:** 28 × ONE (some without display) and 1 × Open Air, university lab
>
> Hello, please quote 28 assembled ONE monitors, some without the display, and one Open Air, with a volume price and the lead time. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01; `notes/airgradient.md` 2026-11-20)
[AirGradient ONE](https://www.airgradient.com/indoor/), [Open Air](https://www.airgradient.com/outdoor/), [ONE spec sheet](https://www.airgradient.com/documents/spec-sheets/Spec_Sheet_AirGradient_ONE_I-9PSL.pdf); [DustTrak rental](https://www.fieldenvironmental.com/equipment-rentals/air-rentals/air-quality/particulate-monitors-personal/tsi-dusttrak-ii-aerosol-monitor.html), [used DRX 8533](https://raecorents.com/products/dusttrak-drx-8533-by-tsi-area-particulate-monitors) (`exposure-monitoring.md` §7).
````

#### 331-md-28. New section 31, dust collection

**Why:** `vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` "Short answer", §3 "Can a CombiTac module carry it? No" and §8 "The bill".

**Add after**

````text
[AirGradient ONE](https://www.airgradient.com/indoor/), [Open Air](https://www.airgradient.com/outdoor/), [ONE spec sheet](https://www.airgradient.com/documents/spec-sheets/Spec_Sheet_AirGradient_ONE_I-9PSL.pdf); [DustTrak rental](https://www.fieldenvironmental.com/equipment-rentals/air-rentals/air-quality/particulate-monitors-personal/tsi-dusttrak-ii-aerosol-monitor.html), [used DRX 8533](https://raecorents.com/products/dusttrak-drx-8533-by-tsi-area-particulate-monitors) (`exposure-monitoring.md` §7).
````

**Insert**
````markdown

---

## 31. Dust collection and exhausted enclosures: Diversitech, Ruwac, Fike/RICO, Labconco XPert (Stäubli: none)

### 1. What we'd buy
- **A wet collector for aluminium, about 640 m³/h (377 cfm):** outside, or a wet-type listed for the dust indoors, interlocked to water and airflow, its sump vented for hydrogen. Diversitech **Typhoon WX-1200** (explosion proof, 1,200 cfm), **USD 23,332** (snippet), or a Ruwac **NA 35**-class wet separator (price not found): about USD 20,000-30,000.
- **A passive isolation flap valve, DN100**, Fike/RICO **Ventex ESI**, where the header leaves the building (price not found; probably required, ask).
- **A spark-resistant fan** on the collector's clean side, 640 m³/h at about 5.9 kPa (USD 3,000-8,000, estimate; Global Industrial's HADP9 at USD 1,609 has only 1 in of static), and **a fume fan and stack**, 640 m³/h at 0.9 kPa (USD 3,000-8,000, estimate).
- **A ducted 3 ft Labconco XPert** filtered balance enclosure in the powder room, from USD 8,040 at Fisher (section 12).
- **Ours, no maker:** tray enclosures (about USD 3,000-5,000 for tray B; 2,000-5,000 each on E, I and M; 1,000-3,000 each on the fume trays), airflow monitors (about USD 300-600 each, not quoted), the duct docks (USD 2,000-3,500 each), 2 in and 3 in downcomers and a DN100 header.
- **Stäubli: none.** CombiTac's largest bore is 8 mm (a tray's 160 m³/h through it would be about 880 m/s), so the exhaust gets a dock of its own beside the CombiTac dock (`exhausted-enclosures-combitac-exhaust.md` §3-§4). Nothing is added to section 7.
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
160 m³/h a tray; 2 in tube at 24 m/s, above the Aluminum Association's 4,500 ft/min; powder trays (B, E, I, M) and fume trays (C, F, G, H) on separate systems; sludge out daily as hazardous waste.

### 3. Contact
**To find** for Diversitech, Ruwac and Fike. Sellers in the docs: airpurifiersandcleaners.com (WX-1200), DirectIndustry (Ruwac). Labconco: section 12.

### 4. Open questions
Listing of the wet collector for aluminium indoors (IFC 2203.3.1.1 exception); its water and airflow interlocks and hydrogen venting; the DN100 valve's price and whether one valve serves all powder branches; **sound level at 1 m** (`exposure-monitoring.md` §4); sludge handling and water use.

### 5. Intake
640 m³/h of aluminium-laden air from up to 6 downcomers, the hand-weighing enclosure and the sieving cell's downdraft; collector outside on the exterior wall by the powder room.

### 6. Draft email
> **To:** Diversitech and Ruwac **[contacts to find]**, copy Fike
> **Subject:** Wet collector for aluminium powder, about 640 m³/h, with DN100 isolation, BYU
>
> Hello, please quote a wet collector listed for aluminium dust at about 640 m³/h, with its fan, interlocks and sump vent, and a DN100 passive isolation valve; give the listing, the sound level at 1 m and the sludge and water upkeep. [name, email **[to confirm]**]

### 7. Sources (2026-12-01, search snippets as marked)
`safety/exhausted-enclosures-combitac-exhaust.md` §8: [Diversitech WX-1200](https://www.airpurifiersandcleaners.com/diversitech-wx-1200-wet-dust-collector), [Ruwac NA 35](https://directindustry.com/prod/ruwac-industriesauger-gmbh/product-196384-1979840.html), [Fike/RICO Ventex ESI](https://my.fike.com/_fike_docs/New_Docs_System/Explosion%20Protection/Explosion%20Isolation/Ventex%20Type%206/Ventex/Datasheets/ET0412GB_VENTEX_ESI_06112019.pdf), [Global Industrial HADP9](https://www.globalindustrial.com/p/hazardous-location-blower-hadp9-12-hp-1-ph-explosion-proof-ccw-top-horizontal), [Labconco XPert at Fisher](https://www.fishersci.com/shop/products/labconco-xpert-filtered-balance-systems-without-airflow-monitors-230v-14/p-3640962); [Stäubli CT-Overview](https://www.staubli.com/content/dam/spot/CT-Overview-11014010-en.pdf) (§3).
````

#### 331-md-29. New section 32, static control and bonding

**Why:** `vertical-lab/safety/powder-grounding-bonding.md` §4, §6 and §8; `vertical-lab/notes/point_of_use.md` §5 (PPE and gowning); `vertical-lab/safety/visitors.md` §8.

**Add after**

````text
`safety/exhausted-enclosures-combitac-exhaust.md` §8: [Diversitech WX-1200](https://www.airpurifiersandcleaners.com/diversitech-wx-1200-wet-dust-collector), [Ruwac NA 35](https://directindustry.com/prod/ruwac-industriesauger-gmbh/product-196384-1979840.html), [Fike/RICO Ventex ESI](https://my.fike.com/_fike_docs/New_Docs_System/Explosion%20Protection/Explosion%20Isolation/Ventex%20Type%206/Ventex/Datasheets/ET0412GB_VENTEX_ESI_06112019.pdf), [Global Industrial HADP9](https://www.globalindustrial.com/p/hazardous-location-blower-hadp9-12-hp-1-ph-explosion-proof-ccw-top-horizontal), [Labconco XPert at Fisher](https://www.fishersci.com/shop/products/labconco-xpert-filtered-balance-systems-without-airflow-monitors-230v-14/p-3640962); [Stäubli CT-Overview](https://www.staubli.com/content/dam/spot/CT-Overview-11014010-en.pdf) (§3).
````

**Insert**
````markdown

---

## 32. Static control and bonding: McMaster-Carr, DENIOS, Newson Gale, Conductix, Desco, SCS, Extech, Red Wing, Statguard and others

### 1. What we'd buy
- **Bonding:** 12 copper ground bars, McMaster **71375K18** ($109.92), and about 100 ft of braided strap **69925K46** ($6.31/ft): about **$1,950** plus the electrician; 5 clamp leads, DENIOS **M320075W** retracting 10 ft with FM-approved clamps ($71), or a Newson Gale **Cen-Stat VESX45** clamp ($162.06, JME) on a DENIOS **M320115W** 16 ft ATEX lead ($579); 1-2 self-testing clamps, Newson Gale **Bond-Rite REMOTE** ($1,518.84) or **EZ** ($1,722.58).
- **The Shuttles' lifts (needs Kardex's consent):** two Conductix **11157** copper-graphite shoes a lift ($58.20) or McMaster **65705K28** carbon brushes ($19.09 a pair); meter, relay, lamp and chain conductor $500-1,000 a Shuttle (*ours*). Bonded floor plates at six more MiR spots are *ours* ($1,000-2,000 a spot).
- **Containers and consumables:** stainless containers (GW Kent **ST-1513**, quote-only, out of stock) and a 304 funnel **4359T5** ($69.86); conductive drum liners **9772T25/9772T53** ($19.19/$12.73) and antistatic bags **2053T26** ($12.57 per 25); two aluminium-bronze FM-approved scoops **6535A3** ($276.54); about 3 kg of MatterHackers **PETG-ESD** ($37.99/kg); an A&D **AD-1683** ionizer for the balance (not priced; optional after the DHA).
- **Floor:** a static-dissipative epoxy with a grounding grid if the bare slab fails: **$6-15/ft² installed** (DG Floors guide, 2026), $8-21k for the powder side (about 1,400 ft²) or $22-56k for the whole floor; material about $2.76/ft² a coat (Statguard **46057**, Hisco).
- **People:** 6-10 pairs of Red Wing **5497** SD 35 shoes ($159.99); 10 Desco **17250** heel grounders ($15.86); 2 Desco **19282** footwear testers ($510.86), or a Botron **B88015** turnstile ($7,125); 6 Desco **09100** wrist straps ($25.11, snippet; 9 at ten a day); Transforming Technologies **SC1207C** conductive shoe covers for visitors (150 pairs, $113).
- **Meters:** an Extech **380560** milliohm meter (from $619) and an SCS **SRMETER2** surface-resistance meter ($428.35) or a Desco **19784** kit ($825.15).
- In all about **$15-29k** without the floor and containers (`powder-grounding-bonding.md` §8).
- **Model check (2026-12-01):** not checked for #331; the GW Kent container was out of stock.

### 2. Specs
Targets: 10 Ω or less through a clamp; floor under 10⁸ Ω to ground (NFPA 77 8.2.2.1); ASTM F2413 SD 35 is 10⁶-3.5 × 10⁷ Ω. Powder kept at about 25 % RH.

### 3. Contact
**To find** for every maker. Sellers in the docs: McMaster-Carr, DENIOS US, JME, Ace Industries, MatterHackers, Hisco, Red Wing, DigiKey, TestEquity, Instrumart.

### 4. Open questions
Stainless or aluminium containers with gasketed lids in stock; the self-testing clamp's listing; the epoxy floor's tested resistance after cleaning; footwear testers' calibration; ESD filament resistance figures.

### 5. Intake
About 12 bars, 5-7 clamps, 6-10 people in the zones, a 1,400-3,700 ft² floor, aluminium powder with a low MIE.

### 6. Draft email
> **To:** McMaster-Carr (order online), DENIOS and Newson Gale distributors **[to find]**
> **Subject:** Quote: grounding and bonding for metal-powder stations, BYU
>
> Hello, please quote the clamps, leads and self-testing clamps in our list, and say which are FM approved and their lead times. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/powder-grounding-bonding.md` §8 links each item ([ground bars](https://www.mcmaster.com/products/ground-bars/), [M320075W](https://www.denios-us.com/retracting-grounding-bonding-cable-coil-10-foot-length-fm-approved-hand-clamps-M320075/Drum%20and%20IBC%20Tote%20Accessories), [VESX45](https://www.jmesales.com/newson-gale-cen-stat-x45-medium-duty-static-grounding-clamp), [Bond-Rite REMOTE](https://jmesales.com/newson-gale-bond-rite-remote-self-testing-static-grounding-clamps), [Conductix 11157](https://www.aceindustries.com/conductix-8-bar-collector-shoe-100a-copper-graphite-4-75-inch-l-11157/), [GW Kent ST-1513](https://www.gwkent.com/pharmaceutical-container-1513.html), [6535A3](https://www.mcmaster.com/products/nonsparking-metal-scoops/), [PETG-ESD](https://www.matterhackers.com/store/l/black-mh-build-series-petg-esd-filament-175mm-1kg/sk/MN34V3Z2), [DG Floors](https://dgfloors.com/esd-flooring-cost/), [Red Wing 5497](https://www.redwingshoes.com/worx/antimatter-05497.html), [Desco 19282](https://www.digikey.com/en/products/detail/desco/19282/5027979), [Extech 380560](https://instrumart.com/products/22976), [SRMETER2](https://www.digikey.com/en/products/detail/scs/SRMETER2/5347754)); `notes/point_of_use.md` §5 ([Desco 09100](https://www.testequity.com/product/211ST9100-09100)); `visitors.md` §8 ([SC1207C](https://www.testequity.com/product/10069555-SC1207C)).
````

#### 331-md-30. New section 33, lift rental and fall-protection training

**Why:** `vertical-lab/safety/working-at-height.md` §4 "Which lift" (its table and "Own or rent") and §7 "What it adds up to".

**Add after**

````text
`safety/powder-grounding-bonding.md` §8 links each item ([ground bars](https://www.mcmaster.com/products/ground-bars/), [M320075W](https://www.denios-us.com/retracting-grounding-bonding-cable-coil-10-foot-length-fm-approved-hand-clamps-M320075/Drum%20and%20IBC%20Tote%20Accessories), [VESX45](https://www.jmesales.com/newson-gale-cen-stat-x45-medium-duty-static-grounding-clamp), [Bond-Rite REMOTE](https://jmesales.com/newson-gale-bond-rite-remote-self-testing-static-grounding-clamps), [Conductix 11157](https://www.aceindustries.com/conductix-8-bar-collector-shoe-100a-copper-graphite-4-75-inch-l-11157/), [GW Kent ST-1513](https://www.gwkent.com/pharmaceutical-container-1513.html), [6535A3](https://www.mcmaster.com/products/nonsparking-metal-scoops/), [PETG-ESD](https://www.matterhackers.com/store/l/black-mh-build-series-petg-esd-filament-175mm-1kg/sk/MN34V3Z2), [DG Floors](https://dgfloors.com/esd-flooring-cost/), [Red Wing 5497](https://www.redwingshoes.com/worx/antimatter-05497.html), [Desco 19282](https://www.digikey.com/en/products/detail/desco/19282/5027979), [Extech 380560](https://instrumart.com/products/22976), [SRMETER2](https://www.digikey.com/en/products/detail/scs/SRMETER2/5347754)); `notes/point_of_use.md` §5 ([Desco 09100](https://www.testequity.com/product/211ST9100-09100)); `visitors.md` §8 ([SC1207C](https://www.testequity.com/product/10069555-SC1207C)).
````

**Insert**
````markdown

---

## 33. Aerial lift rental and fall-protection training: DOZR (Genie GS-3246 class), Sunbelt, Guardian Fall Protection, Bilco, MSA

### 1. What we'd buy
- **Rent, don't own,** a **32 ft electric slab scissor** (Genie **GS-3246** class; JLG ES3246 or Skyjack SJIII 4632 do too) with the **anti-entrapment option**, about two weeks a year: in Provo **$328-565 a day, $738-1,244 a week, $1,501-2,737 for 4 weeks** (DOZR, quoted for 2026-12-02 to 04), so **$1,500-2,500 a year** (*ours*). New: $26,950 (JLG ES3246) to $31,550 (Genie GS-3232) at Aerial Titans (from a search engine's copy); used GS-3246 auction median $3,750. Owning means $27,000-32,000 new or about $9,000 used, then about $3,000-5,000 a year (*ours*).
- **Only for items over machines:** a compact electric boom, Genie **Z-33/18** (it and the Z-30/20N are the compact electric booms checked that reach a 36 ft ceiling; it weighs about half as much), rented at $270-835 a day, $725-1,834 a week.
- **Training:** MEWP operator training (ANSI/SAIA A92.24) for 3 people at **Sunbelt**, $275 a seat in person (United Rentals' virtual course is $299 plus a hands-on check); fall-protection training at **Guardian Fall Protection**, $360 a person (authorized, 3) and $1,150 (competent person, 1).
- **If the building lacks them:** a Bilco **Bil-Guard 2.0** hatch rail with a self-closing gate ($1,675-2,060, Big Rock Supply) and skylight screens ($460 each, Fall Protect).
- **Gear:** four MSA **V-Gard 475367** hard hats ($26.19, Zoro); two Ergodyne **Squids 3182** tether kits ($55-75); a Uline barricade kit (posts $38, chain $10 per 8 ft; about $400 with signs, *ours*); a gear cabinet (about $400, *ours*). The harnesses and lanyards are 3M's (section 29).
- **Model check (2026-12-01):** not checked for #331. Spec sheets were read on 2026-12-01 (`working-at-height.md` §4).

### 2. Specs
GS-3246: 32 ft 1 in platform, 38 ft 1 in working height, 3 ft 10 in × 8 ft, 5,218 lb, up to 2,227 lb a tire (210 psf overall), 700 lb and 2 people indoors, 115 V charger. Z-33/18: 38 ft 10 in working, 14 ft 1 in up and over, 8,094 lb.

### 3. Contact
DOZR, Sunbelt Rentals and Guardian Fall Protection: **to find** (the docs link their Provo rental, course and training pages). Bilco, Fall Protect, MSA: to find.

### 4. Open questions
Delivery to the site, the lift's anti-entrapment option and battery type (AGM or lithium, not flooded lead-acid indoors); familiarization on each rented model; who carries the frequent and annual inspections (the rental house); training on site for 3 people.

### 5. Intake
A 36 ft clear building, rare ceiling jobs (lights, sprinkler heads, a damper every four years), 14 × 16 ft grade-level doors.

### 6. Draft email
> **To:** a Provo rental branch (via DOZR) and Sunbelt training **[to find]**
> **Subject:** Rental: 32 ft electric slab scissor with anti-entrapment, about two weeks a year; MEWP training for 3, Provo
>
> Hello, please quote day, week and 4-week rates for a GS-3246-class scissor with anti-entrapment, delivered to Provo, and MEWP training for three people. [name, email **[to confirm]**]

### 7. Sources (2026-12-01)
`safety/working-at-height.md` §4 and §7: [DOZR scissor, Provo](https://dozr.com/rent/scissor-lift/32-ft-electric/Provo-UT), [DOZR boom, Provo](https://dozr.com/rent/articulating-boom-lift/Provo-UT), [GS-3246 sheet](https://www.genielift.com/docs/default-source/product-specifications/slab-scissor-lifts-%28ansi%29-or-electric-and-bi-energy-lifts-%28ce%29/en/2025/gs-3232-gs-3246-product-specifications---2025---en-us.pdf), [Aerial Titans ES3246](https://www.aerialtitans.com/products/new-2025-jlg-es3246/), [Sunbelt](https://training.sunbeltrentals.com/products/mewp-boom-3b-and-scissor-3a-lift-operator-certification.aspx), [Guardian authorized](https://guardianfall.com/training/courses/edu-100-authorized-person-1), [Guardian competent](https://guardianfall.com/training/courses/edu-120-competent-person-1), [Bil-Guard 2.0](https://www.bigrocksupply.com/Bilco-RL2-S-36-in-x-30-in-Bil-Guard-2-0-Hatch-Railing-System.html), [skylight screens](https://store.fallprotect.com/products/flat-skylight-screens), [MSA 475367](https://www.zoro.com/msa-full-brim-hard-hat-type-1-class-e-ratchet-4-point-gray-475367/i/G0009913), [Squids 3182](https://www.tractorsupply.com/tsc/product/squids-3182-tool-tethering-kit-10-lb-45kg-19652-1863838).
````

#### 331-md-31. New section 34, gas-cylinder hardware

**Why:** `vertical-lab/safety/gas-cylinders.md` §4, §5 and §7 "The list".

**Add after**

````text
`safety/working-at-height.md` §4 and §7: [DOZR scissor, Provo](https://dozr.com/rent/scissor-lift/32-ft-electric/Provo-UT), [DOZR boom, Provo](https://dozr.com/rent/articulating-boom-lift/Provo-UT), [GS-3246 sheet](https://www.genielift.com/docs/default-source/product-specifications/slab-scissor-lifts-%28ansi%29-or-electric-and-bi-energy-lifts-%28ce%29/en/2025/gs-3232-gs-3246-product-specifications---2025---en-us.pdf), [Aerial Titans ES3246](https://www.aerialtitans.com/products/new-2025-jlg-es3246/), [Sunbelt](https://training.sunbeltrentals.com/products/mewp-boom-3b-and-scissor-3a-lift-operator-certification.aspx), [Guardian authorized](https://guardianfall.com/training/courses/edu-100-authorized-person-1), [Guardian competent](https://guardianfall.com/training/courses/edu-120-competent-person-1), [Bil-Guard 2.0](https://www.bigrocksupply.com/Bilco-RL2-S-36-in-x-30-in-Bil-Guard-2-0-Hatch-Railing-System.html), [skylight screens](https://store.fallprotect.com/products/flat-skylight-screens), [MSA 475367](https://www.zoro.com/msa-full-brim-hard-hat-type-1-class-e-ratchet-4-point-gray-475367/i/G0009913), [Squids 3182](https://www.tractorsupply.com/tsc/product/squids-3182-tool-tethering-kit-10-lb-45kg-19652-1863838).
````

**Insert**
````markdown

---

## 34. Gas-cylinder hardware: Matheson, Saf-T-Cart, Harper, Victor, Accuform, USA Safety (mostly via Airgas)

### 1. What we'd buy
- **Two automatic switchover manifolds**, Matheson **SwitchPro** 2-cylinder brass, **$2,803** each: the argon reserve, and the nitrogen buffer teed into the generator's outlet with a check valve. A larger Victor **VM1000** is up to $12,928 (Airgas).
- **An excess-flow valve** behind the shut-off where the house line enters: Matheson **6290** stainless (**$1,149**) or Parker **FS190SBP** ($1,088, snippet).
- **A cylinder hand truck,** Saf-T-Cart **750-10** ($296.17; the two-cylinder 750-20 $401.66), and a **dewar dolly,** Harper **8547** ($283), or a Saf-T-Cart **LCT-12-6** liquid-cylinder truck ($1,411), all at Airgas.
- **FULL / IN USE / EMPTY tags,** Accuform **A81MGT206CTP** card ($21.18 a pack) or plastic **A81MGT206PTP** ($53.40), about $50-100 a year.
- **Restraints:** the Justrite brackets (section 26), or a Uline **H-9680** six-cylinder floor rack ($825) where there's no wall; straps and a foot cradle for tray M's helium (about $100, *ours*); cap hooks (about $50, *ours*).
- **Point-of-use panels** (isolation valve, regulator, gauge): 4 now, 6 with the EOS and ICP-MS, about $300-800 each (*ours*, no maker). Pipe labels, about 40 at $5 (*ours*); flexible hose loops into the Shuttles, $100-300 each (*ours*); bollards in the larger layouts, $200-400 each (*ours*).
- **Not required:** an exhausted gas cabinet, USA Safety 1-cylinder (**$2,695** plus its duct), only for an argon-based forming gas.
- In all about **$11,000-16,000** one-off (*ours*), most of it the two manifolds and the panels.
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
Two restraints per cylinder (IFC §5303.5.3; SDC D); caps on (§5303.6); pipe labels at valves, penetrations and every 20 ft (§5303.4.3, ASME A13.1); the excess-flow valve set well above the peak draw (about 30 m³/h at ten a day, *ours*).

### 3. Contact
Airgas (most items): 866-935-3370; Airgas Store Salt Lake City (801) 288-5010 (section 11). Matheson and USA Safety: **to find** (the docs link their online stores).

### 4. Open questions
Airgas's academic or contract price for the carts, tags and manifolds; the SwitchPro's flow for the house line; a restrictive flow orifice price (section 11).

### 5. Intake
An 8-position bank (2 argon reserve, 2 N₂ buffer, 1 forming gas, 3 swaps and empties) by the west door at 3,000 ft², in the plant room at 6,000-10,000 ft²; argon 5N to 8 bar.

### 6. Draft email
> **To:** Airgas Salt Lake City ((801) 288-5010) and Matheson **[contact to find]**
> **Subject:** Quote: 2 × SwitchPro manifolds, a 6290 excess-flow valve, cylinder carts, a dewar dolly and tags, BYU
>
> Hello, please quote these with our cylinder contract, and advise on the manifold for a house argon line at 8 bar. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/gas-cylinders.md` §7 ([SwitchPro](https://store.mathesongas.com/switchpro-automatic-switchover-system-2-cylinder-brass/), [VM1000](https://www.airgas.com/p/VIC1132-4130), [6290](https://store.mathesongas.com/6290-excess-flow-valve-ss/), [FS190SBP](https://www.zoro.com/parker-excess-flow-shut-off-valve-316-ss-fs190sbp/i/G5918740/), [750-10](https://www.airgas.com/p/STC750-10), [750-20](https://www.airgas.com/p/STC750-20), [Harper 8547](https://www.airgas.com/p/HRP8547), [LCT-12-6](https://www.airgas.com/p/STCLCT-12-6), [tags](https://www.airgas.com/p/A81MGT206CTP), [H-9680](https://www.uline.com/Product/Detail/H-9680/Gas-Cylinder-Storage/Gas-Cylinder-Rack-6-Cylinder-Capacity), [USA Safety cabinet](https://www.usasafety.com/1-cylinder-exhaust-vent-gas-cabinet.html)).
````

#### 331-md-32. New section 35, hand-wash sinks and tempered water

**Why:** `vertical-lab/safety/hand-wash-sinks.md` §3, §4, §5 and §8; `vertical-lab/notes/point_of_use.md` §5 (emergency water, building work) and §6.

**Add after**

````text
`safety/gas-cylinders.md` §7 ([SwitchPro](https://store.mathesongas.com/switchpro-automatic-switchover-system-2-cylinder-brass/), [VM1000](https://www.airgas.com/p/VIC1132-4130), [6290](https://store.mathesongas.com/6290-excess-flow-valve-ss/), [FS190SBP](https://www.zoro.com/parker-excess-flow-shut-off-valve-316-ss-fs190sbp/i/G5918740/), [750-10](https://www.airgas.com/p/STC750-10), [750-20](https://www.airgas.com/p/STC750-20), [Harper 8547](https://www.airgas.com/p/HRP8547), [LCT-12-6](https://www.airgas.com/p/STCLCT-12-6), [tags](https://www.airgas.com/p/A81MGT206CTP), [H-9680](https://www.uline.com/Product/Detail/H-9680/Gas-Cylinder-Storage/Gas-Cylinder-Rack-6-Cylinder-Capacity), [USA Safety cabinet](https://www.usasafety.com/1-cylinder-exhaust-vent-gas-cabinet.html)).
````

**Insert**
````markdown

---

## 35. Hand-wash sinks and tempered water: American Standard, Sloan, Sani-Lav, Bosch, Watts, Georgia-Pacific, Rubbermaid, Saniflo; the plumbing contractor

### 1. What we'd buy
- **S1, accessible, at the lab exit** (every layout): an American Standard **Lucerne 0355.012** basin ($75-190, snippet) with a Sloan **Optima EAF-275** sensor faucet and side mixer ($820-1,010, snippet).
- **S2 at the powder room's door** (6,000 and 10,000 ft²) and **S3 at receiving** (only if that door is an everyday exit): a Sani-Lav **5251-0.5** wall-hung stainless sink with a knee valve (about $1,020, snippet), or the smaller Regency **600HS17KO** ($320-390, snippet).
- **Per sink:** a Bosch **Tronic 3000 T ES4** 4 gal mini-tank ($180-260, snippet) on a GFCI receptacle; a Watts **LFUSG-B** ASSE 1070 mixing valve at about 105 °F ($160-260, snippet); a touch-free soap dispenser (Purell CS6 $55 to Advance Tabco 7-PS-104 $209); a Georgia-Pacific **enMotion 59460A** towel dispenser, no air dryer ($72-150, snippet); a Rubbermaid **Slim Jim 1883551** step-on can ($150-180, snippet); a HAND WASH ONLY sign (about $15, *ours*); a Saniflo **Saniswift 021** gray-water pump only where the slab can't be cut ($290-350, snippet, plus $500-1,500 to fit).
- **`notes/point_of_use.md` prices two sinks differently:** a Global Industrial hands-free 14 × 10 × 5 in stainless sink ($376, snippet) with a Guardian G5022 drench hose (section 22), at the powder area's clean side and the people's door. These are probably the same two sinks as S1 and S2; the combining step picks one spec.
- **The showers' tempered water** (`notes/point_of_use.md` §5-§6): a **dedicated electric storage heater of about 120 gal at 140 °F with 18 kW recovery** on a 480 V three-phase circuit of about 25 A ($9,000, estimate); plumbing runs to 5 fixtures ($2,500 each, estimate) and 3 floor drains ($3,000 each, estimate). A tankless unit for 20 gpm would need about 100 kW in a Utah winter.
- **Totals (*ours*):** sinks installed about $5,000-11,000 (3,000 ft², S1), $9,000-22,000 (S1 and S2), $13,000-33,000 with S3. `notes/point_of_use.md` §5 puts emergency water (units, valves, alarms, drains) at about $24,000 and building work (the heater, the plumbing runs and the e-stop network) at about $24,000.
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
0.5 gpm at the spout; 34 in rim and knee clearance at S1 (ADA §606); a 20-30 s wash uses about 0.2 gal of mixed water (*ours*); hot water within the IPC's 50 ft rule is why each sink has its own tank.

### 3. Contact
Makers: **to find**. Sellers in the docs: WebstaurantStore, SupplyHouse, Home Depot, Zoro, Staples, Global Industrial. A plumbing contractor: to find (a quote at the building tour).

### 4. Open questions
Whether the showers' supply may also feed the sinks (emergency fixtures usually kept apart); a deck eyewash on S2 needs a larger heater; drains and vents in the slab, or an existing wet wall.

### 5. Intake
1-3 sinks, hands only (no tools, sieves or spill debris), at a powder boundary; 3 emergency showers at 20 gpm each for 15 minutes.

### 6. Draft email
> **To:** a plumbing contractor **[to find]**
> **Subject:** Quote: 3 emergency showers on tempered water (about 120 gal at 140 °F, 18 kW), 3 floor drains, 1-3 hand-wash sinks, Provo
>
> Hello, please quote a dedicated tempered-water heater and runs for three combination showers, three floor drains, and one to three hand-wash sinks with point-of-use heaters, for a slab-on-grade high bay. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/hand-wash-sinks.md` §8 ([Lucerne](https://www.webstaurantstore.com/american-standard-0355012-020-lucerne-21-1-4-x-18-1-4-white-vitreous-china-wall-mounted-lavatory-with-4-centers-and-wall-hanger/76A0355012020.html), [EAF-275](https://www.supplyhouse.com/Sloan-3335017-Optima-EAF-275-Solar-Powered-Deck-Mounted-Bathroom-Faucet-w-Integrated-Side-Mixer-Polished-Chrome), [Sani-Lav 5251](https://www.webstaurantstore.com/sani-lav-model-5251-with-flow-rate-of-0-5-gpm/484525105.html), [ES4](https://www.homedepot.com/p/Bosch-4-Gal-Mini-Tank-Electric-Water-Heater-ES-4/206393135), [LFUSG-B](https://zoro.com/watts-thermostatic-mixing-valve-38-lfusg-b-m3/i/G809112628), [enMotion](https://www.zoro.com/georgia-pacific-enmotion-automated-touchless-paper-towel-dispenser-gray-59460a/i/G0393863), [Saniswift](https://www.supplyhouse.com/Saniflo-021-Saniswift-Residential-Water-Pump-Grey)); `notes/point_of_use.md` §5-§6 ([Global Industrial sink](https://www.globalindustrial.com/p/stainless-steel-hands-free-wall-mount-sink-14-x-10-x-5-deep)).
````

#### 331-md-33. New section 36, lab-safe fridge

**Why:** `vertical-lab/safety/cold-storage-and-food.md` §1, §2, §3 and §5.

**Add after**

````text
`safety/hand-wash-sinks.md` §8 ([Lucerne](https://www.webstaurantstore.com/american-standard-0355012-020-lucerne-21-1-4-x-18-1-4-white-vitreous-china-wall-mounted-lavatory-with-4-centers-and-wall-hanger/76A0355012020.html), [EAF-275](https://www.supplyhouse.com/Sloan-3335017-Optima-EAF-275-Solar-Powered-Deck-Mounted-Bathroom-Faucet-w-Integrated-Side-Mixer-Polished-Chrome), [Sani-Lav 5251](https://www.webstaurantstore.com/sani-lav-model-5251-with-flow-rate-of-0-5-gpm/484525105.html), [ES4](https://www.homedepot.com/p/Bosch-4-Gal-Mini-Tank-Electric-Water-Heater-ES-4/206393135), [LFUSG-B](https://zoro.com/watts-thermostatic-mixing-valve-38-lfusg-b-m3/i/G809112628), [enMotion](https://www.zoro.com/georgia-pacific-enmotion-automated-touchless-paper-towel-dispenser-gray-59460a/i/G0393863), [Saniswift](https://www.supplyhouse.com/Saniflo-021-Saniswift-Residential-Water-Pump-Grey)); `notes/point_of_use.md` §5-§6 ([Global Industrial sink](https://www.globalindustrial.com/p/stainless-steel-hands-free-wall-mount-sink-14-x-10-x-5-deep)).
````

**Insert**
````markdown

---

## 36. Lab-safe fridge and break-room items: American Biotech Supply, Corepoint

### 1. What we'd buy
- **One lab-safe (flammable-material storage) under-counter fridge, about 5 cu ft:** American Biotech Supply **ABT-FRP-04** (**$2,349**) or Corepoint **White Diamond** (**$2,779**), both at Global Industrial. It holds lead-free solder paste at 3-8 °C and little else; it stands at x 200, y −9100 mm south of the fume hood, never in the powder room or a classified area. Two-part paste would remove the need.
- **Not needed:** an explosion-proof fridge (ABT-HC-ERP-14, $4,528 plus a $245 surcharge, Zoro): none on the market is rated for metal dust (Class II, Group E).
- **A temperature alarm:** the unit's own alarm contacts, or a Pico W and DS18B20 probe outside the cabinet (Adafruit, under $20) on the lab's MQTT.
- **Labels and signs:** Brady 45233 labels (section 27); "No eating or drinking in this area" signs, Lyle LCU5-0166-NA ($10.49, Zoro) or National Marker N306AB ($26.79, Staples), 1-2 at 3,000 ft², 2-3 at 6,000-10,000 ft².
- **Break room** (outside the lab zone): a household top-freezer fridge, Vissani **MDTF18WH** ($449) to Whirlpool **WRT318FZDW** ($808) at Home Depot; a sink (a plumber's quote); a covered bin.
- In all about **$2,400-2,900** on the lab side.
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
5 cu ft, about 600 × 650 × 850 mm (*ours*), 115 V at about 1.2 A; seismic floor brackets (SDC D).

### 3. Contact
American Biotech Supply and Corepoint: **to find** (Global Industrial lists both).

### 4. Open questions
Alarm contacts on the ABT-FRP-04; the listing for flammable storage (UL); a seismic bracket kit; lead time.

### 5. Intake
One small fridge, no robot access, on the general floor; nothing flammable planned in it.

### 6. Draft email
> **To:** Global Industrial, or American Biotech Supply **[contact to find]**
> **Subject:** Quote: ABT-FRP-04 under-counter flammable-storage fridge with alarm contacts, BYU
>
> Hello, please quote one ABT-FRP-04 with alarm contacts and seismic brackets, delivered to Provo. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/cold-storage-and-food.md` §5 ([ABT-FRP-04](https://www.globalindustrial.com/p/premier-undercounter-freestanding-flammable-storage-refrigerator-5-cu-ft-abt-frp-04), [White Diamond](https://www.globalindustrial.com/p/white-diamond-series-undercounter-flammable-storage-refrigerator-5-cu-ft), [ABT-HC-ERP-14](https://www.zoro.com/american-biotech-supply-refrigerator-explosion-proof-application-abt-hc-erp-14/i/G802485835/), [Pico W](https://www.adafruit.com/product/5526), [DS18B20](https://www.adafruit.com/product/381), [Lyle sign](https://www.zoro.com/lyle-notice-no-eating-or-drinking-in-this-area-14-in-w-x-10-in-h-aluminum-lcu5-0166-na14x10-lcu5-0166-na14x10/i/G9176636/), [WRT318FZDW](https://www.homedepot.com/p/Whirlpool-18-2-cu-ft-Top-Freezer-Refrigerator-in-White-WRT318FZDW/205730499)).
````

#### 331-md-34. New section 37, egress, fire alarm, e-stops

**Why:** `vertical-lab/safety/egress-and-emergency-info.md` §3-§7 and §10; `vertical-lab/notes/point_of_use.md` §2.3, §2.4 and §5; `vertical-lab/safety/visitors.md` §7 and §8.

**Add after**

````text
`safety/cold-storage-and-food.md` §5 ([ABT-FRP-04](https://www.globalindustrial.com/p/premier-undercounter-freestanding-flammable-storage-refrigerator-5-cu-ft-abt-frp-04), [White Diamond](https://www.globalindustrial.com/p/white-diamond-series-undercounter-flammable-storage-refrigerator-5-cu-ft), [ABT-HC-ERP-14](https://www.zoro.com/american-biotech-supply-refrigerator-explosion-proof-application-abt-hc-erp-14/i/G802485835/), [Pico W](https://www.adafruit.com/product/5526), [DS18B20](https://www.adafruit.com/product/381), [Lyle sign](https://www.zoro.com/lyle-notice-no-eating-or-drinking-in-this-area-14-in-w-x-10-in-h-aluminum-lcu5-0166-na14x10-lcu5-0166-na14x10/i/G9176636/), [WRT318FZDW](https://www.homedepot.com/p/Whirlpool-18-2-cu-ft-Top-Freezer-Refrigerator-in-White-WRT318FZDW/205730499)).
````

**Insert**
````markdown

---

## 37. Egress, fire alarm, e-stops and emergency information: Lithonia, Bodine, Fire-Lite, Knox, Viking, AlarmRelay, Accuform, Schneider, Banner

### 1. What we'd buy
Counts are for 3,000 / 6,000 / 10,000 ft²; prices are listings seen in search results on 2026-12-01 unless marked.
- **Egress lighting:** Lithonia **LHQM LED** exit and emergency combos (2 / 2 / 3) and directional signs (2 / 4 / 6), $108-256 each; Bodine **BSL20** emergency drivers in about a third of the high bays (4 / 8 / 13), $212-375; 15 W battery wall packs outside each exit (2 / 2 / 3), about $93.
- **Fire alarm:** Fire-Lite **BG-12** pull stations (2 / 2 / 3, plus 0 / 1 / 2 at the powder-room doors), $35-48 ($95-146 addressable); Fire-Lite **CRF-300** relay modules for the robots, Shuttles, gas, lighting and dashboard (6 / 6 / 7), $52-97, **listed as discontinued by Honeywell**, so the contractor picks the equivalent; the system work at $1-7/ft² (about $3,000-70,000 by building, extending the shell's panel at the low end); monitoring from $29.95 a month (AlarmRelay).
- **For the fire department:** a Knox **3200** key box ($308-354, ordered through the fire department); NFPA 704 placards (Accuform, $89-91.69; 2 / 4 / 5 here and 3 in `point_of_use.md`, probably the same).
- **Information:** evacuation map holders (Accuform/Zoro Select DTA241, $82-110; 2 / 6 / 8), door card holders (HD Supply, 10 for $65.99), assembly point signs (Uline S-23490A, $28-32, 2), a Viking **K-1900W-2** E911 hotline phone ($198; a plain red phone about $40; 1 / 2 / 2).
- **Robots and the floor** (`notes/point_of_use.md` §5): five Schneider **XALK178FH7** e-stop stations ($108.13) on one network (safety relay and wiring $2,750, estimate); Mighty Line 3 in yellow/black tape round the 13 docks (5 rolls at $153, Uline); a blue spot light on each MiR250 ($83.95, Global Industrial); AMR CROSSING and CAUTION AGVs signs ($18.50, $18.99, Creative Safety Supply).
- **Visitors:** a Banner **TL50GRQ** tour beacon ($106; about $250 with a key switch and wiring, *ours*).
- **Cameras** at the exits (Hanwha QNE-8011R $389, or Reolink RLC-520A $60) are `notes/security_cameras.md`'s; the network UPS is Vertiv's (`notes/ups.md`).
- **Totals (*ours*):** devices, signs, cameras and the UPS about $5,700-9,200 at 3,000 ft² and $9,400-16,800 at 10,000 ft²; the fire-alarm work $3,000-70,000.
- **Model check (2026-12-01):** not checked for #331, except the CRF-300 (discontinued, above).

### 2. Specs
90 min emergency light at 1 fc average (IBC §1008.3); pull stations within 5 ft of each exit, 42-48 in up (IFC §907.4.2); a multi-line phone system must dial 911 directly and send the location (47 CFR 9.16).

### 3. Contact
**To find** for every maker; a fire-alarm contractor to find. Sellers in the docs: Home Depot, Zoro, 1000Bulbs, FireAlarm.com, Nassau National Cable, HD Supply, Uline (section 19), Standard Electric Supply, Steiner Electric.

### 4. Open questions
The CRF-300's current equivalent; the fire-alarm panel in the building's shell and what it can take; Kardex's fire-alarm input (section 1) and MiR Fleet's (section 4).

### 5. Intake
A 3,000-10,000 ft² high bay with two exits, two or thirteen Shuttles, two or three MiR250s, one person on the day shift.

### 6. Draft email
> **To:** a fire-alarm contractor in Utah County **[to find]**
> **Subject:** Quote: pull stations, relay modules to robots and storage lifts, monitoring, in a 3,000-10,000 ft² lab, Provo
>
> Hello, please quote extending (or installing) a fire-alarm system with pull stations at two exits, six or seven relay modules (robots, storage lifts, gas, lighting), monitoring and yearly inspection, and the emergency lighting in our list. [name, email **[to confirm]**]

### 7. Sources (2026-12-01, search snippets as the docs mark)
`safety/egress-and-emergency-info.md` §10 ([LHQM](https://www.homedepot.com/p/Lithonia-Lighting-Contractor-Select-LHQM-120-Volt-277-Volt-Integrated-LED-White-Exit-Emergency-Combo-High-Output-with-9-6-Volt-Battery-LHQM-LED-R-HO-M6/205527663), [BSL20](https://www.zoro.com/bodine-led-emergency-driver-galvanized-stl-20-w-bsl20b2uek55c1i1/i/G510988710/), [BG-12](https://firealarm.com/series/bg-12-series-non-coded-manual-pull-stations/?add-to-cart=30553), [CRF-300](https://firealarm.com/product/fire-lite-crf-300/), [Safe and Sound](https://getsafeandsound.com/blog/commercial-fire-alarm-system-installation-cost/), [AlarmRelay](https://alarmrelay.com/monitoring/commercial/), [Knox 3200](https://crfr.com/_files/ugd/663325_244ccf264be64eba9afe03f562ed2bba.pdf), [K-1900W-2](https://nassaunationalcable.com/products/red-hot-line-wall-phone-vik-k-1900w-2), [704 placard](https://www.zoro.com/accuform-nfpa-safety-placard-15-in-diamond-15-in-zfd515pa/i/G711744504/)); `notes/point_of_use.md` §5 ([XALK178FH7](https://www.standardelectricsupply.com/2272000-Schneider-Electric-XALK178FH7)); `visitors.md` §8 ([TL50GRQ](https://steinerelectric.com/Catalog/SignalingAlarms-And-Security/Stack-Lights-And-Accessories/Assembled-Stack-Lights/Banner-Engineering-TL50GRQ-TL50-Indicator-Tower-Light24-VAC-18-30-VDC50-mm-DiaSurface-MountGreen-Red-Lens-495277)).
````

#### 331-md-35. New section 38, first aid, burn care, AED, hot work

**Why:** `vertical-lab/safety/fire-blanket-burn-kit.md` §3, §5 and §7; `vertical-lab/notes/point_of_use.md` §2.2, §2.5 and §5; `vertical-lab/safety/sharps-broken-glass.md` "The bill".

**Add after**

````text
`safety/egress-and-emergency-info.md` §10 ([LHQM](https://www.homedepot.com/p/Lithonia-Lighting-Contractor-Select-LHQM-120-Volt-277-Volt-Integrated-LED-White-Exit-Emergency-Combo-High-Output-with-9-6-Volt-Battery-LHQM-LED-R-HO-M6/205527663), [BSL20](https://www.zoro.com/bodine-led-emergency-driver-galvanized-stl-20-w-bsl20b2uek55c1i1/i/G510988710/), [BG-12](https://firealarm.com/series/bg-12-series-non-coded-manual-pull-stations/?add-to-cart=30553), [CRF-300](https://firealarm.com/product/fire-lite-crf-300/), [Safe and Sound](https://getsafeandsound.com/blog/commercial-fire-alarm-system-installation-cost/), [AlarmRelay](https://alarmrelay.com/monitoring/commercial/), [Knox 3200](https://crfr.com/_files/ugd/663325_244ccf264be64eba9afe03f562ed2bba.pdf), [K-1900W-2](https://nassaunationalcable.com/products/red-hot-line-wall-phone-vik-k-1900w-2), [704 placard](https://www.zoro.com/accuform-nfpa-safety-placard-15-in-diamond-15-in-zfd515pa/i/G711744504/)); `notes/point_of_use.md` §5 ([XALK178FH7](https://www.standardelectricsupply.com/2272000-Schneider-Electric-XALK178FH7)); `visitors.md` §8 ([TL50GRQ](https://steinerelectric.com/Catalog/SignalingAlarms-And-Security/Stack-Lights-And-Accessories/Assembled-Stack-Lights/Banner-Engineering-TL50GRQ-TL50-Indicator-Tower-Light24-VAC-18-30-VDC50-mm-DiaSurface-MountGreen-Red-Lens-495277)).
````

**Insert**
````markdown

---

## 38. First aid, burn care, AED and hot-work blankets: Water-Jel, First Aid Only, ZOLL, Uline, Tillman, Auburn, Sheffield Pottery

### 1. What we'd buy
Counts: round 11, then with the EOS and Meltio cell.
- **Fire blankets** (wool, about 66 × 90 in, quick-release pouch), Uline **S-18904**, $110: 4; 6, on each hot station's Class D post. **`notes/point_of_use.md` §2.5 said "No fire blankets"; `fire-blanket-burn-kit.md` (later, #463) recommends them, for a person whose clothing is alight where no shower may stand. The combining step settles it.**
- **Hydrogel burn kits,** Water-Jel **86401** (small), $116.49: 4; 6, on the same posts. A **burn station** by the burn-cooling hand spray (section 22): First Aid Supplies Online **20 IND 01** ($253.93) and Water-Jel **86601** large kit ($236.49). Uline **H-4172** single-use burn kit ($56) on the powder area's clean-side board.
- **First aid** (OSHA 1910.151(b)): First Aid Only **91376** Class B 50-person cabinets ($365.95, Global Industrial; 2) or **91338** 75-person ($186.99, Webstaurant; 1, at the burn station); a First Voice Class B kit ($88, Zoro) for lacerations. These may overlap: the combining step picks the count.
- **AED:** a ZOLL **AED Plus** ($2,583.99, Quill), its alarmed wall cabinet with strobe ($476.20, Northern Safety) and a 3-way sign (Uline S-21990, $28).
- **Hot work:** four Tillman **594B68** 6 × 8 ft silica welding blankets ($101.83, Airgas), one Auburn **AS3600** pad ($114), two Tillman **6031068** 6 × 8 ft screens with frames ($175.87, Airgas); landing plates of Sheffield Pottery super-duty firebrick ($70.03 per 4 delivered; tray and stand about $150, *ours*): 3; 5.
- **Not at a powder station:** Water-Jel's gel-soaked Fire Blanket Plus ($199.95, Darley) puts water on the scene.
- **Totals:** about $4,300-5,300 for round 11 and $5,400-6,400 with the scale-up (`fire-blanket-burn-kit.md` §7); spills, first aid and the AED about $6,400 in `notes/point_of_use.md` §5.
- **Model check (2026-12-01):** not checked for #331. ANSI/ISEA Z308.1-2026 takes effect 2027-03-15 with the same burn items.

### 2. Specs
Fire blankets at least 1.2 × 1.8 m for a person (EN 1869:2019); gel dressings expire 5 years from manufacture; FM 4950 classes: pad (under the work), blanket (flat), curtain (vertical only).

### 3. Contact
Makers: **to find**. Uline (section 19) and Airgas (section 11) carry several; Webstaurant, Global Industrial, Quill, Northern Safety, Zoro, usmadesupply.com, Sheffield Pottery list the rest.

### 4. Open questions
Fire blankets: yes or no (above); one first-aid cabinet type; the AED's pads and battery prices and dates; Z308.1-2026 refills.

### 5. Intake
4-6 hot stations (the rePowder's melt, the printers, the DED, the Meltio cell); one person on shift; no water at the powder stations.

### 6. Draft email
Order online (Uline, Webstaurant, Global Industrial, Quill, Airgas) with the part numbers above; no quote needed. Ask Airgas for the Tillman items with the gas order.

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/fire-blanket-burn-kit.md` §7 ([S-18904](https://www.uline.com/Product/Detail/S-18904/Fire-Protection/Fire-Blanket), [86401](https://www.webstaurantstore.com/medi-first-water-jel-small-9-piece-soft-sided-burn-kit/57786401.html), [20 IND 01](https://firstaidsuppliesonline.com/first-aid-products/burn-treatment/emergency-burn-kits/industrial-emergency-burn-care-kit/), [86601](https://www.webstaurantstore.com/medi-first-water-jel-large-13-piece-burn-kit/57786601.html), [91338](https://www.webstaurantstore.com/first-aid-only-91338-75-person-2-shelf-class-b-first-aid-cabinet/86691338.html), [594B68](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL594B68), [AS3600](https://usmadesupply.com/safety/hot-work-protection/usms-marketplace/products/welding-pad-36-oz-amorphous-silica-with-grommets), [6031068](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL6031068), [firebrick](https://sheffield-pottery.com/products/super-duty-fire-brick-straights-2-5-4-pack-lvsdfs)); `notes/point_of_use.md` §5 ([91376](https://www.globalindustrial.com/p/fao-smartcompliance-large-metal-first-aid-cabinet-w-medications-ansi-b), [H-4172](https://www.uline.com/Product/Detail/H-4172/First-Aid/Uline-Burn-Kit-Single-Use), [AED Plus](https://www.quill.com/zoll-aed-plus-fully-automatic-defibrillator-8000-004007-01/cbs/55477662.html), [cabinet](https://www.northernsafety.com/Product/285753/ZOLL-AED-PlusStandard-Metal-Wall-Cabinet-with-Red-Strobe-Light)); `sharps-broken-glass.md` ([First Voice](https://www.zoro.com/first-voice-2021-ansi-standard-first-aid-kit-25-50-people-ansi-2021-class-b/i/G022631050/)).
````

#### 331-md-36. New section 39, spill, sharps, PPE, visitor and sign supplies

**Why:** `vertical-lab/notes/point_of_use.md` §2.2, §2.4, §3 and §5; `vertical-lab/safety/sharps-broken-glass.md` §2-§4 and "The bill"; `vertical-lab/safety/visitors.md` §4, §7 and §8; `vertical-lab/safety/respiratory-protection.md` §5 and §6; `vertical-lab/safety/exposure-monitoring.md` §4 and §7.

**Add after**

````text
`safety/fire-blanket-burn-kit.md` §7 ([S-18904](https://www.uline.com/Product/Detail/S-18904/Fire-Protection/Fire-Blanket), [86401](https://www.webstaurantstore.com/medi-first-water-jel-small-9-piece-soft-sided-burn-kit/57786401.html), [20 IND 01](https://firstaidsuppliesonline.com/first-aid-products/burn-treatment/emergency-burn-kits/industrial-emergency-burn-care-kit/), [86601](https://www.webstaurantstore.com/medi-first-water-jel-large-13-piece-burn-kit/57786601.html), [91338](https://www.webstaurantstore.com/first-aid-only-91338-75-person-2-shelf-class-b-first-aid-cabinet/86691338.html), [594B68](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL594B68), [AS3600](https://usmadesupply.com/safety/hot-work-protection/usms-marketplace/products/welding-pad-36-oz-amorphous-silica-with-grommets), [6031068](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL6031068), [firebrick](https://sheffield-pottery.com/products/super-duty-fire-brick-straights-2-5-4-pack-lvsdfs)); `notes/point_of_use.md` §5 ([91376](https://www.globalindustrial.com/p/fao-smartcompliance-large-metal-first-aid-cabinet-w-medications-ansi-b), [H-4172](https://www.uline.com/Product/Detail/H-4172/First-Aid/Uline-Burn-Kit-Single-Use), [AED Plus](https://www.quill.com/zoll-aed-plus-fully-automatic-defibrillator-8000-004007-01/cbs/55477662.html), [cabinet](https://www.northernsafety.com/Product/285753/ZOLL-AED-PlusStandard-Metal-Wall-Cabinet-with-Red-Strobe-Light)); `sharps-broken-glass.md` ([First Voice](https://www.zoro.com/first-voice-2021-ansi-standard-first-aid-kit-25-50-people-ansi-2021-class-b/i/G022631050/)).
````

**Insert**
````markdown

---

## 39. Spill, sharps, PPE, gowning, visitor and sign supplies: Uline, Zoro, Flinn, New Pig, Ansul, Ampco, Uvex, Ansell, Portwest and others

### 1. What we'd buy
Catalogue items, ordered online with the part numbers; the CSV has a row for each.
- **Spills** (`notes/point_of_use.md` §5): New Pig **KIT311** HazMat drum kit ($419.99, snippet) with Ansul **Spill-X 78774** neutralizers ($812.15, Spill911); two metal-powder kits with an Ampco **S-43** scoop and **D-50** dustpan (about $430 a kit, snippet); Uline **S-6597** antistatic bags (1,000, $189); a Uline **S-18303** oil and coolant kit ($230); four dry-sand bins (Behrens 1211 can $37.99, Quikrete sand $9.99 a bag, Ampco **S-81FG** shovel $311.99: about $370 a bin).
- **Sharps and glass** (`sharps-broken-glass.md`): Flinn **AP8830** floor and **AP8829** benchtop Broken Glass boxes ($79-85, $59-65); Uline **H-839** blade banks ($16); Uline **S-7342** 1 gal unlined steel cans ($156 for 34), **S-7343** 1 qt cans, **S-7344** 5 gal pails ($24, for chips); A4 cut-resistant gloves (BDG $11.69 to Ansell 97-505 $28.55 a pair); Penn Tool chip hooks ($30-45). The kits themselves are $150-300 each (*ours*). About **$1,500** for round 11's floor, $600 more with the machining cell and receiving.
- **PPE and gowning** (`notes/point_of_use.md` §5, about $9,700): Uvex **Genesis S3200** glasses ($136 a box of 10), **Ultra-spec 2001 OTG** ($9.49), **Stealth S3960HS** goggles ($23), **Bionic S8510** face shields ($35.59); Ansell **Sol-Vex 37-175** gloves ($33 for 12 pairs) and **HyFlex 11-738** ($13.39); Uline nitrile gloves (50 boxes a year at $17); Chicago Protective **234-ZP** ZetexPlus gloves ($79.99); a Tempshield cryogen set ($632); an aluminized set (Tillman 8230 jacket, 993 gloves, NSA H58NLHG hood, $858); 8 Portwest **UFR21** FR and antistatic coveralls ($107; the lab's three Portwest AS10 coats are antistatic but not FR); Uline **H-1239** tacky mats (12 cartons a year, $89); Genius Lab Gear **Louis** coats ($87.95); Phillips Safety **KG5+ 9014** laser eyewear ($290) and its laser sign kit ($239); Uline coat racks, glasses and glove dispensers; a two-bottle eyewash station (about $100) and eyewash tags ($44).
- **Hearing:** a Howard Leight **LS-500** dispenser with a refill and two **Peltor Optime 105** earmuffs on the machining board ($462, Uline H-5103), and a dispenser at the rePowder ($270; refills $83 per 500 pairs) (`exposure-monitoring.md` §7).
- **Respirator storage** (`respiratory-protection.md` §6): a Durham **052-50** cabinet (about $180, snippet) or an Allegro **4500** case ($145); Allegro **2000** bags ($8.69) and an **4001** cleaning kit ($134).
- **Visitor station** (`visitors.md` §8, about $2,400 up front without the glazing): Uline **H-3736B/Y** stanchions (3 cartons, $357), **S-16870** yellow tape ($35), 24 **S-7022** Visitor Specs ($48), an **H-3572** dispenser ($182), 12 reusable coats (about $35 each), an **H-2515** coat rack ($335), an **H-8473** dispenser ($108), an **H-3009ST** bench ($170); Transforming Technologies shoe covers (section 32).
- **Signs:** EMERGENCY SHOWER/EYE WASH (Accuform MFSD550VA, $31.61, Airgas), SAFETY GLASSES REQUIRED (Uline S-9962A, $32), an ESD-area sign (about $30, custom), DO NOT USE WATER ON FIRES (MySafetySign S-1659, $19.67), the visitor route's 9 signs ($12-38 each, about $250).
- **Not decided:** `notes/point_of_use.md` stocks disposable polypropylene visitor coats (Uline S-10483, $39 a box); `visitors.md` rejects polypropylene ("charges up and melts") for reusable coats. The combining step settles it.
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
Z87.1+ eyewear everywhere on the floor; D3 splash goggles for corrosives; ANSI/ISEA 105 A4 cut gloves; EN 1149-5 and ASTM F1506 for the coveralls.

### 3. Contact
Uline: customer.service@uline.com, 1-800-295-5510 (section 19). Others: **to find** (Zoro, Flinn, New Pig, Spill911, PK Safety, Fullsource, Global Industrial, Thermo Fisher, Genius Lab Gear, Phillips Safety, Tractor Supply list them).

### 4. Open questions
Academic pricing at Uline; whether BYU's stores carry the gloves and glasses; Flinn's Broken Glass boxes in bulk.

### 5. Intake
1-2 people on the day shift at round 11, 5-6 at ten a day; tours of 8-10 visitors.

### 6. Draft email
Order online with the part numbers (no quote needed); for Uline, call 1-800-295-5510 for an academic account.

### 7. Sources (prices read 2026-12-01 in the docs)
Every item is linked in its row of `notes/point_of_use.md` §5, `safety/sharps-broken-glass.md` "The bill", `safety/visitors.md` §8, `safety/respiratory-protection.md` §6 and `safety/exposure-monitoring.md` §7, and in `infrastructure.csv`.
````

#### 331-md-37. New section 40, chemical inventory, SDS stations, labels and hood checks

**Why:** `vertical-lab/safety/chemical-hygiene-plan.md` §3, §4, §5 and §9.

**Add after**

````text
Every item is linked in its row of `notes/point_of_use.md` §5, `safety/sharps-broken-glass.md` "The bill", `safety/visitors.md` §8, `safety/respiratory-protection.md` §6 and `safety/exposure-monitoring.md` §7, and in `infrastructure.csv`.
````

**Insert**
````markdown

---

## 40. Chemical inventory, SDS stations, labels and hood checks: ChemInventory, Quartzy, ChemicalSafety, SDS Manager, Compulocks, Zebra, Avery, Dwyer, TSI

### 1. What we'd buy
- **Inventory software** (or 3-6 weeks of the lab's own, extending the jar store and MongoDB): ChemInventory (free to $99 a year), Quartzy Academia ($50 a month), ChemicalSafety ($1,099 a year with barcode labels) or eLabFTW (free, self-hosted).
- **An SDS service:** SDS Manager (free to 200 SDSs), ChemicalSafety ($699 a year for 1,000) or VelocityEHS (by quote).
- **SDS stations:** a Compulocks **Apex** lockable tablet enclosure ($114.99, CDW) and a tablet (about $350): about **$465** each, 1 at 3,000 ft², 3 at 6,000-10,000 ft². A Uline **S-15383** SDS center ($86) for the printed set.
- **Labels:** the packaging station's Primera LX500c already prints GHS pictograms on jar labels (section 17; $64 for 750 labels, `notes/colour_bom.md`). For bottles, racks and cylinders, a **Zebra ZD421t** ($723.94, CDW) with Z-Ultimate 3000T polyester labels ($525.99 for 16,560), or a Brady M611 ($1,089.99, section 27); Avery **60505** GHS labels ($83.76 for 500).
- **Hoods:** an airflow monitor on each of the 3 ducted hoods, usually a factory option (section 12); as a retrofit a Dwyer **670** ($1,205, Alpha Controls). A TSI **VelociCalc 9545-A** thermoanemometer ($1,768.50; Alnor AVM440-A $1,769) for quarterly checks. Certification: ASHRAE 110 as installed, then $200-500 a hood a year (one vendor's figure, not verified), about $800-2,000.
- **Model check (2026-12-01):** not checked for #331.

### 2. Specs
SDSs readily accessible on every shift (1910.1200(g)(8)); stations cache the library and run on the UPS; polyester labels that survive IPA and dilute acids.

### 3. Contact
**To find** for all (the docs link their pricing pages and CDW). Zebra: section 18. Primera: section 17.

### 4. Open questions
Offline caching and kiosk mode on the tablets; label printing from Python (ZPL, section 18); the hood monitors' alarm outputs to the dashboard.

### 5. Intake
About 14 SOPs, a few dozen chemicals, 581+ powder jars, 1-3 entrances, 3 ducted hoods and 1 ductless.

### 6. Draft email
> **To:** ChemicalSafety and SDS Manager (pricing pages), CDW (Compulocks, Zebra) **[contacts to find]**
> **Subject:** Quote: chemical inventory and SDS service for a university lab; 3 tablet kiosks; a ZD421t with polyester labels
>
> Hello, please quote an inventory with barcode labels and an SDS library for about 50 products and 600 containers, academic price. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/chemical-hygiene-plan.md` §9: [ChemInventory](https://www.cheminventory.net/pricing/), [Quartzy](https://www.quartzy.com/pricing), [ChemicalSafety](https://chemicalsafety.com/pricing/), [eLabFTW](https://www.elabftw.net/), [SDS Manager](https://sdsmanager.com/pricing/), [ChemicalSafety SDS](https://chemicalsafety.com/sds-pricing/), [VelocityEHS](https://www.ehs.com/pricing/), [Compulocks Apex](https://www.cdw.com/product/ipad-10th-11th-a16-gen-apex-enclosure-wall-mount-black/8500115), [S-15383](https://www.uline.com/Product/Detail/S-15383/Safety-Compliance/SDS-Compliance-Center), [ZD421t](https://www.cdw.com/product/zebra-zd421-203dpi-thermal-transfer-desktop-printer/6480133), [Avery 60505](https://www.avery.com/products/labels/60505), [Dwyer 670](https://usa.alphacontrols.com/products/670-fume-hood-monitor), [VelociCalc 9545-A](https://trutechtools.com/tsi-9545a-velocicalc-air-velocity-meter/), [Alnor AVM440-A](https://www.globaltestsupply.com/product/alnor-avm440-a-velometer-thermal-anemometer-articulated-probe-humidity).
````

#### 331-md-38. New section 41, services

**Why:** `vertical-lab/safety/exposure-monitoring.md` §3, §5 and §7; `vertical-lab/safety/respiratory-protection.md` §4 and §6; `vertical-lab/safety/fire-blanket-burn-kit.md` §7; `vertical-lab/safety/electrical-safety.md` §8-§9; `vertical-lab/safety/lockout-tagout.md` §6 and §8; `vertical-lab/safety/working-at-height.md` §5 and §7.

**Add after**

````text
`safety/chemical-hygiene-plan.md` §9: [ChemInventory](https://www.cheminventory.net/pricing/), [Quartzy](https://www.quartzy.com/pricing), [ChemicalSafety](https://chemicalsafety.com/pricing/), [eLabFTW](https://www.elabftw.net/), [SDS Manager](https://sdsmanager.com/pricing/), [ChemicalSafety SDS](https://chemicalsafety.com/sds-pricing/), [VelocityEHS](https://www.ehs.com/pricing/), [Compulocks Apex](https://www.cdw.com/product/ipad-10th-11th-a16-gen-apex-enclosure-wall-mount-black/8500115), [S-15383](https://www.uline.com/Product/Detail/S-15383/Safety-Compliance/SDS-Compliance-Center), [ZD421t](https://www.cdw.com/product/zebra-zd421-203dpi-thermal-transfer-desktop-printer/6480133), [Avery 60505](https://www.avery.com/products/labels/60505), [Dwyer 670](https://usa.alphacontrols.com/products/670-fume-hood-monitor), [VelociCalc 9545-A](https://trutechtools.com/tsi-9545a-velocicalc-air-velocity-meter/), [Alnor AVM440-A](https://www.globaltestsupply.com/product/alnor-avm440-a-velometer-thermal-anemometer-articulated-probe-humidity).
````

**Insert**
````markdown

---

## 41. Services: exposure assessment, lab analyses, medical surveillance, training (services, not purchases)

### 1. What we'd use
- **A baseline exposure assessment by a CIH** (respirable and inhalable dust, ten metals, wipes, IPA, and a noise survey): about **$25,000**, or about **$14,000** if the university's own hygienist does it and only analyses and the DustTrak rental are paid. The CIH's 80 h at federal ceiling rates ($129/h industrial hygienist, $144/h CIH) is $10,000-11,500. UOSH's consultation is free for employers of up to 250. After the baseline, $1,500-4,000 a year (round 11).
- **Analyses at an AIHA-accredited lab:** WOHL's 2026 fee schedule, $30 a filter weighed and $95 for ten metals: about $9,000 at the first visit (60 filters), $3,750 at the follow-up.
- **Medical surveillance:** online respirator evaluations ($17-22 at RespiratorTest; $25-29 at 3M RespExam, section 29); fit tests at a Utah clinic $50-150 per mask model; spirometry $35-75; audiograms only if anyone reaches 85 dBA ($30-75, $25-60 in a van) (BlueHive's Utah listings); urinary nickel only if the air calls for it (about $103, Quest via FindLabTest).
- **Training:** Red Cross Adult First Aid/CPR/AED, blended, $102-107 (2 people, every 2 years); NFPA 70E for qualified persons, $40-295 a seat (OSHAcampus, Brainfiller; 2-3 people, every 3 years); lockout courses $29-99 a seat (Lion OSH 270) and OSHA 7115 for the program lead ($275-305, snippets); MEWP and fall-protection training (section 33). A commercial written respiratory program is $250 (undated) if neither university's program applies.
- **Model check:** n/a (services).

### 2. Published
As above; every figure is from a public page read on 2026-12-01 (search snippets where marked in the docs).

### 3. Contact
**To find**: a CIH (or BYU's or the U's industrial hygienist), WOHL, a Utah occupational clinic, Red Cross classes in Utah County.

### 4. Open questions
Whether BYU EHS or the U's EHS does the baseline and pays for evaluations and fit tests; WOHL's turnaround and media; clinics near the building.

### 5. Intake
1-2 workers at round 11 (5-6 at ten a day), aluminium, copper-nickel and nickel-aluminium bronze powders, IPA, a lathe and an atomizer for noise.

### 6. Draft email
> **To:** BYU EHS's industrial hygienist, or a CIH in Utah **[to find]**
> **Subject:** Baseline exposure and noise assessment for a metal-powder lab: design review, commissioning and a follow-up
>
> Hello, we would like a baseline assessment (respirable and inhalable dust, ten metals, wipes, IPA, a noise map and a dosimeter) at design review, at commissioning and 3-6 months later. Please quote your time and the analyses. [name, email **[to confirm]**]

### 7. Sources (2026-12-01)
`safety/exposure-monitoring.md` §3, §5 and §7 ([GSA CALC](https://api.gsa.gov/acquisition/calc/v3/api/ceilingrates/?keyword=industrial%20hygienist), [WOHL fee schedule](https://www.slh.wisc.edu/wp-content/uploads/2026/11/2026-Fee-Schedule.pdf), [RespiratorTest](https://respiratortest.com/online-respirator-medical-evaluation), [BlueHive](https://www.bluehive.com/provider/intermountain-health-murray-workmed), [FindLabTest](https://www.findlabtest.com/lab-test/heavy-metal-testing/nickel-random-urine-quest-5215)); `respiratory-protection.md` §6 ([BlueHive fit testing](https://bluehive.com/states/utah/services/respirator-fit-testing/)); `fire-blanket-burn-kit.md` §7 ([Red Cross](https://www.redcross.org/take-a-class/classes/adult-first-aid%2Fcpr%2Faed-bl/LP-00016200.html)); `electrical-safety.md` §9 ([OSHAcampus](https://www.360training.com/osha-campus/NFPA-70E), [Brainfiller](https://brainfiller.com/classes/2024-nfpa-70e-changes-refresher-training-qualified-worker/)); `lockout-tagout.md` §8 ([Lion OSH 270](https://lion.com/OSH270)).
````

#### 331-md-39. Superseded table: what the safety docs found

**Why:** `vertical-lab/notes/safety.md` "An eyewash and drench shower at each hood" (G3800LF discontinued); `vertical-lab/safety/egress-and-emergency-info.md` §10 (CRF-300); `vertical-lab/safety/hydrogen-detection.md` §4 (VESDA ECO); `vertical-lab/safety/powder-grounding-bonding.md` §8 (GW Kent ST-1513).

**Add after**

````text
| ICP-MS (§21, service) | Agilent 8900 | current (service) | Agilent 9500 ICP-QQQ launched 2026-05-22; Agilent material calls it an addition, not an 8900 replacement | [Agilent](https://www.investor.agilent.com/news-and-events/news/news-details/2026/Agilent-Unveils-the-9500-ICP-MS-Redefining-Trace-Element-Analysis/default.aspx) |
````

**Insert**
````markdown
| Shower mixing valve (§22; safety batch, 2026-12-01) | Guardian G3800LF | discontinued | Guardian G6040 | `notes/safety.md` ([spec sheet](https://res.cloudinary.com/consolidated-supply/resource/raw/guardian_g3800_specification_sheet.pdf)) |
| Fire-alarm relay module (§37; safety batch) | Fire-Lite CRF-300 | discontinued (Honeywell lists it so) | none named; the contractor picks the equivalent | [FireAlarm.com](https://firealarm.com/product/fire-lite-crf-300/) |
| Aspirating hydrogen detection (§25; safety batch) | Honeywell VESDA ECO | discontinued | VESDA Sensepoint XCL with an H₂ cartridge (XCL-LB-H2) | [Honeywell](https://buildings.honeywell.com/gb/en/products/by-category/sensors/air-quality-sensors/vesda-sensepoint-xcl-xrl-replacement-h2-gas-sensor) (snippet) |
| Stainless powder container (§32; safety batch) | GW Kent ST-1513 | out of stock, quote only | none named | [GW Kent](https://www.gwkent.com/pharmaceutical-container-1513.html) |
````

#### 331-md-40. Gaps: the safety batch's open contacts

**Why:** sections 22-41 were added from the safety docs without looking up any maker's contact (each safety doc: "Nothing has been ordered and nobody has been contacted", e.g. `vertical-lab/safety/powder-grounding-bonding.md` §8).

**Add after**

````text
**Added this pass:** Hoj Innovations (Utah Kardex-line integrator), Pacific Integrated and Associated (Modula), Plas-Labs and Qorpak/Berlin (named contacts), PiKVM's official resellers, Airgas dry-ice site correction, Uline's nearest warehouses.
````

**Insert**
````markdown

**Safety batch (2026-12-01, sections 22-41):** no maker contact was looked up; every one is **to find** except the sellers this pack already verified (Uline §19, Airgas §11, Labconco §12). Most items are catalogue goods ordered online; the ones that need a person and a quote are the Guardian showers and valves (with a plumbing contractor for the tempered water), PureAire, the hydrogen-detection distributor, the wet collector (Diversitech or Ruwac) and the Fike valve, the arc-flash engineer and the electrical fit-out, a fire-alarm contractor, the lift rental, the extinguisher service (Associated Fire Protection, Salt Lake City, named by the College's industrial hygienist) and a CIH. **No price was found** for: the Ruwac NA 35, the Fike/RICO Ventex ESI DN100 valve, the A&D AD-1683 ionizer, the GW Kent ST-1513 (quote only), the VESDA Sensepoint XCL (quote only), the restrictive flow orifice, a Meltric plug for 32 A, a metal scoop for the Super D pails, and the transformers and panelboards.
````

### PR #331 · `vertical-lab/procurement/infrastructure.csv`

Branch `claude/issue-303-vendors-rfq`, read at `685216e`.

#### 331-csv-1. Kardex row asks the safety questions

**Why:** `vertical-lab/safety/working-at-height.md` §2 and §7; `vertical-lab/safety/exposure-monitoring.md` §4; `vertical-lab/safety/egress-and-emergency-info.md` §10; `vertical-lab/safety/lockout-tagout.md` §8 (P5); `vertical-lab/safety/hydrogen-detection.md` §4; `vertical-lab/notes/safety.md` "Open"; `vertical-lab/safety/powder-grounding-bonding.md` §8; `vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` "Not done"; `vertical-lab/safety/flammable-corrosive-storage.md` §8 (as infrastructure.md's Kardex change).

**Replace**

````text
max product height through opening on 700/1000 and 996 mm on XP 500; full tray extraction at front and rear opening; extraction table size; trolley load; point loads; powered tray at opening; dock windows; heat limit
````

**With**

````text
max product height through opening on 700/1000 and 996 mm on XP 500; full tray extraction at front and rear opening; extraction table size; trolley load; point loads; powered tray at opening; dock windows; heat limit; safety batch 2026-12-01: reaching the top of a 10.5 m unit in the US (ladder or platforms; fall protection; riding the extractor; lift floor; rated anchors); drive cabinet and main switch location; lockable main switch and lift block and suppression lockout; fire-alarm input to store and close; suppression safe for aluminium powder; H2 head and top vent through the roof; O2 sensor at the service door; lift collector shoes for bonding; second slot-wall window for exhaust; liquids in trays; dropped vial inside a unit; sound level at 1 m
````

#### 331-csv-2. Modula row asks the top-of-unit question

**Why:** `vertical-lab/safety/working-at-height.md` §2 and §7; `vertical-lab/safety/exposure-monitoring.md` §4.

**Replace**

````text
requote Bay M or XL; fit 2450x864 layout to Modula trays; full extraction and rear opening; Robot Interface and AMR integration; powered tray; OPC-UA nodes; point loads
````

**With**

````text
requote Bay M or XL; fit 2450x864 layout to Modula trays; full extraction and rear opening; Robot Interface and AMR integration; powered tray; OPC-UA nodes; point loads; safety batch 2026-12-01: reaching the top of a 10.5 m unit in the US (method; fall protection; anchors; lift floor); sound level at 1 m
````

#### 331-csv-3. MiR row asks the safety questions

**Why:** `vertical-lab/safety/lockout-tagout.md` §8 (P6); `vertical-lab/safety/egress-and-emergency-info.md` §10; `vertical-lab/notes/point_of_use.md` "Open"; `vertical-lab/notes/safety.md` "Open".

**Replace**

````text
power a UR10e (615 W) from 48V 10A 480 W top module; tipping at 12.5 kg payload; docking accuracy; safety certification of pair; chargers
````

**With**

````text
power a UR10e (615 W) from 48V 10A 480 W top module; tipping at 12.5 kg payload; docking accuracy; safety certification of pair; chargers; safety batch 2026-12-01: lockable cover for the battery lever; fire-alarm input and evacuation zones in MiR Fleet; 1 m hazard-zone marking where docks share floor; speed and sound zones at a crossing; 200 mm overhang and protective fields for a Class D unit
````

#### 331-csv-4. Parker Balston row asks the compressor's sound level

**Why:** `vertical-lab/safety/exposure-monitoring.md` §4; `vertical-lab/safety/gas-cylinders.md` §2.

**Replace**

````text
flow sufficiency; air quality; compressor pairing; catalyst; O2 monitor
````

**With**

````text
flow sufficiency; air quality; compressor pairing; catalyst; O2 monitor; safety batch 2026-12-01: the compressor's sound level at 1 m; two N2 cylinders on a changeover with a check valve on the outlet
````

#### 331-csv-5. Thermo row asks for the low-noise model

**Why:** `vertical-lab/safety/exposure-monitoring.md` §4; `vertical-lab/safety/hydrogen-detection.md` §6.

**Replace**

````text
dimensions, weight, input current, flow and pressure, heat to room
````

**With**

````text
dimensions, weight, input current, flow and pressure, heat to room; safety batch 2026-12-01: quote the TF900-LN too; sound level at 1 m; a low-level alarm contact
````

#### 331-csv-6. Airgas row carries the gas plan

**Why:** `vertical-lab/safety/gas-cylinders.md` §1, §2, §3 and §7.

**Replace**

````text
bulk vs cylinders; rental; regulators; delivery
````

**With**

````text
bulk vs cylinders; rental; regulators; delivery; safety batch 2026-12-01: microbulk argon tank on our pad with 2 reserve cylinders on automatic switchover; 2 N2 buffer cylinders; helium of 2 m3 or less for tray M; forming gas as 5 % H2 in N2 and a restrictive flow orifice price; BYU contract rental against Maine 2024 ($3 a month high-pressure; $30 liquid); carts and tags and welding blankets (sections 34 and 38)
````

#### 331-csv-7. Labconco row adds the acid cabinet, balance enclosure and airflow monitor

**Why:** `vertical-lab/safety/flammable-corrosive-storage.md` §7; `vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` §8; `vertical-lab/safety/chemical-hygiene-plan.md` §9.

**Replace**

````text
exhaust CFM and static pressure; VAV/BMS; robot access to sash; ASHRAE 110 test
````

**With**

````text
exhaust CFM and static pressure; VAV/BMS; robot access to sash; ASHRAE 110 test; safety batch 2026-12-01: Protector acid cabinet 9901000 ($2493 snippet); XPert ducted 3 ft filtered balance enclosure (from USD 8040 at Fisher); airflow monitor with an alarm output on each ducted hood
````

#### 331-csv-8. Sentry Air row adds a filter sensor

**Why:** `vertical-lab/safety/chemical-hygiene-plan.md` §9.

**Replace**

````text
filter life; air return into VLM; robot sash; heat
````

**With**

````text
filter life; air return into VLM; robot sash; heat; safety batch 2026-12-01: a filter sensor alarmed to the dashboard
````

#### 331-csv-9. Glovebox row adds Inert's forming-gas question

**Why:** `vertical-lab/safety/gas-cylinders.md` §2 and §3.

**Replace**

````text
custom 810 mm height; robot loading; O2 sensor; N2 use; door actuators
````

**With**

````text
custom 810 mm height; robot loading; O2 sensor; N2 use; door actuators; safety batch 2026-12-01: ask Inert whether the PureLab purifier may regenerate with 5 % H2 in N2 (or argon under 3 % H2)
````

#### 331-csv-10. Powder jars row adds conductive containers and coated glass

**Why:** `vertical-lab/safety/powder-grounding-bonding.md` §4 and §8; `vertical-lab/safety/sharps-broken-glass.md` §5 and "The bill".

**Replace**

````text
lot certificates; grounding for NFPA 484; breakage in gripper; price at 600
````

**With**

````text
lot certificates; grounding for NFPA 484; breakage in gripper; price at 600; safety batch 2026-12-01: every aluminium lot in a conductive covered container (stainless or aluminium with gasketed lids); plastisol-coated glass for the rest (753 when bought; $6-8 a jar); metal or dissipative bonded racks
````

#### 331-csv-11. rows for Guardian Equipment: showers, eyewashes, mixing valves, drench hoses, flow alarms

**Why:** `vertical-lab/notes/point_of_use.md` §1.3 and §5 "The bill" (emergency water); `vertical-lab/safety/fire-blanket-burn-kit.md` §7; `vertical-lab/safety/hand-wash-sinks.md` §8; `vertical-lab/notes/safety.md` "An eyewash and drench shower at each hood".

**Add after**

````text
Glovebox,Plas-Labs,custom glove boxes,,Alternative glovebox maker,Lansing MI,,(800) 866-7527,https://www.plas-labs.com/contact,,,,https://www.plas-labs.com/contact,2026-11-07T22:40Z,no,verified,https://www.plas-labs.com/contact 2026-11-07,current,"custom glove boxes; Plas-Labs still independent (2026 supplier listing, search snippet); https://www.bsilab.com/suppliers/plas-labs-inc/"
````

**Insert**
````csv
"Emergency shower and eyewash, combination",Guardian Equipment,"G1902 (stainless bowl, its sign)","3 (1 in PR #318's bill, 1 conditional there, 1 new)","Plumbed drench shower and eyewash (ANSI Z358.1), 20 gpm + 0.4 gpm",west of the fume hood; east end at the ICP-MS spot; west end against rack W,to find,to find,to find,"Webstaurant (list $967.75); Global Industrial $1,025.81","not requested; list $968 each, $2,903 for 3 (2026-12-01)","1-1/4 in tempered water at 30 psi; floor drain under each (ours); flow alarm; weekly activation, yearly inspection",https://www.webstaurantstore.com/guardian-equipment-g1902-safety-station-with-eyewash-and-stainless-steel-bowl/436G1902.html,2026-12-01,no,unverified,"maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5; notes/safety.md (The bill; The arms, the docks, the bill)",unconfirmed,spec sheet rev. 0615 (tested to ANSI Z358.1-2014) cited in notes/safety.md; not model-checked for #331
"Thermostatic mixing valve, shower and eyewash",Guardian Equipment,"G6040, in a cabinet",3 (one per G1902),"Tepid flushing water, 60-100 F (ANSI Z358.1)",on each G1902's supply,to find,to find,to find,"Webstaurant (list $1,073.04); notes/safety.md had about $994 (sale; list $1,603)","not requested; list $1,073 each, $3,219 for 3 (2026-12-01)",hot water at 140 F and cold in; yearly service as Guardian says,https://www.webstaurantstore.com/search/guardian-g6040.html,2026-12-01,no,unverified,"maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5; notes/safety.md (The bill; The arms, the docks, the bill)",unconfirmed,the G3800LF it replaces is discontinued (notes/safety.md); G6040 not model-checked for #331
Shower flow alarm,Guardian Equipment,"AP275-705 (1-1/4 in flow switch, strobe, 100 dB horn, contacts)",3 (one per G1902),"Tells the on-call person a shower is running (lights-out, one person)",on each G1902,to find,to find,to find,"Webstaurant (list $1,941)","not requested; list $1,941 each, $5,822 for 3 (2026-12-01)",120 VAC; dry contacts to the on-call alarms,https://www.webstaurantstore.com/search/guardian-ap275.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Deck-mounted drench hose, two heads",Guardian Equipment,G5022,2,Eyewash and drench hose on each hand-wash sink (supplements a plumbed unit),powder area's clean side (rack W); the people's door,to find,to find,to find,"Global Industrial ($450, published)","not requested; $450 each, $900 for 2 (2026-12-01)",needs tempered water (G6020),https://www.globalindustrial.com/p/eye-wash-drench-hose-unit-deck-mounted-g5022,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Thermostatic mixing valve, eyewash",Guardian Equipment,G6020,2 (one per sink),Tepid water for the drench hoses,under each sink,to find,to find,to find,Webstaurant (list $583),"not requested; list $583 each, $1,166 for 2 (2026-12-01)",,https://www.webstaurantstore.com/search/guardian-g6020.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
Wall-mounted drench hose with squeeze valve (burn-cooling hand spray),Guardian Equipment,G5025 (8 ft PVC hose),1,"Cool running water for burns, 20 min; not an ANSI Z358.1 device","the fume hood's shower column (450, -7300)",to find,to find,to find,Webstaurant (list $246.97),"not requested; list $246.97, plus a plumber's tee before the mixing valve, $500-1,500 (ours)",its own cold feed with a vacuum breaker,https://www.webstaurantstore.com/guardian-equipment-g5025-wall-mounted-drench-unit-with-squeeze-valve-and-8-pvc-hose/436G5025.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
Deck-mounted eyewash on sink S2 (option),Guardian Equipment,"G1805 (swing-down, right hand)","0 / 0-1 / 0-1 (3,000 / 6,000 / 10,000 ft2)","Eyewash-only point at the powder room's door, if #452 wants one",on S2's deck,to find,to find,to find,WebstaurantStore,"not requested; $325-456 (search snippet, 2026-12-01)","a larger heater than the 4 gal tank (15 min at 0.4 gpm, 60-100 F)",https://www.webstaurantstore.com/guardian-equipment-g1805-autoflow-right-hand-deck-mounted-eyewash-station-with-90-degree-swivel/436G1805.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8; notes/point_of_use.md sec. 1.4,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8; notes/point_of_use.md sec. 1.4 saw it in a search snippet on 2026-12-01
Pedestal eye/face wash (cheaper alternative),Guardian Equipment,G1760,0 (alternative to the west G1902),Eye/face wash with no drain at the west end,"west end, rack W",to find,to find,to find,not named,not requested; $502 (notes/point_of_use.md sec. 1.3),BYU EHS to choose the G1902 or the G1760 there,vertical-lab/notes/point_of_use.md (no vendor link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 1.3,unconfirmed,not model-checked for #331
Self-contained eyewash (fallback),Guardian Equipment,G1540 (16 gal),0 (fallback if a drain or supply can't reach the west end),Eyewash only; fluid changed by date,west end,to find,to find,to find,not named,not requested; $324 (notes/point_of_use.md sec. 1.4),,vertical-lab/notes/point_of_use.md (no vendor link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 1.4,unconfirmed,not model-checked for #331
Self-contained eyewash with 24-month cartridges (fallback),Honeywell,Pure Flow 1000,"0 (fallback, as the G1540)",Eyewash only,west end,to find,to find,to find,not named,not requested; $675 (notes/point_of_use.md sec. 1.4),,vertical-lab/notes/point_of_use.md (no vendor link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 1.4,unconfirmed,not model-checked for #331
````

#### 331-csv-12. rows for Amerex: Class D and ABC extinguishers, brackets, agent; their service

**Why:** `vertical-lab/notes/safety.md` "The bill" and "The arms, the docks, the bill"; `vertical-lab/notes/point_of_use.md` §2.1 and §5; `vertical-lab/safety/electrical-safety.md` §5 and §9.

**Add after**

````text
Self-contained eyewash with 24-month cartridges (fallback),Honeywell,Pure Flow 1000,"0 (fallback, as the G1540)",Eyewash only,west end,to find,to find,to find,not named,not requested; $675 (notes/point_of_use.md sec. 1.4),,vertical-lab/notes/point_of_use.md (no vendor link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 1.4,unconfirmed,not model-checked for #331
````

**Insert**
````csv
"Class D extinguisher, 30 lb Super D, with wall hook",Amerex,B570 (P/N 16882),"9 (7 on posts, 2 on the MiR250s; in PR #318's bill)",Class D within 75 ft of every powder station (NFPA 10 6.5),posts at the powder stations; one on each MiR250,to find,to find,to find,"Grainger 8C249 ($958.01; the lab's own unit, DAL #126)",not requested; $958.01 each (Grainger 8C249),"may a B570 ride vertical in an 811 on a MiR (0.3 m/s2, turns on the spot); is Super D (or Ansul Met-L-X, Lith-X) listed for aluminium powder",https://amerex-fire.com/upl/downloads/library/class-d-extinguishers.pdf,2026-12-01,no,unverified,"maker contact not looked up for #331; price and link from notes/safety.md (The bill; The arms, the docks, the bill)",unconfirmed,the lab owns one (DAL #126); not model-checked for #331
Vehicle bracket for a 30 lb Class D unit,Amerex,811 (Buckeye 700229),2,Holds the B570 on each MiR250,MiR250 top modules,to find,to find,to find,Fire Supply Depot ($79.95),"not requested; $79.95 each, plus an adapter plate about $60 (ours)",the bracket chart lists the 811 for Amerex's 8 in units; confirm for the B570,https://www.firesupplydepot.com/amerex-811-vehicle-extinguisher-bracket.html,2026-12-01,no,unverified,"maker contact not looked up for #331; price and link from notes/safety.md (The bill; The arms, the docks, the bill)",unconfirmed,"not model-checked for #331; notes/safety.md (The bill; The arms, the docks, the bill) read the listing on 2026-12-01"
"Wheeled Class D extinguisher, 150 lb",Amerex,680R (P/N 10897),2 (EHS to confirm they are wanted),Large Class D units at the atomizer and the EOS,rePowder; EOS M 400-4,to find,to find,to find,"Tiger Medical (sale $11,541, list $16,589.79); All Security Equipment $10,932","not requested; $11,541 each (Tiger Medical sale price); up to $22,573",real cylinder sizes; who services them,https://tigermedical.com/products/150-lbs-wheeled-sodium-chloride-dry-powder-fire-extinguisher-amr680r,2026-12-01,no,unverified,"maker contact not looked up for #331; price and link from notes/safety.md (The bill; The arms, the docks, the bill)",unconfirmed,"not model-checked for #331; notes/safety.md (The bill; The arms, the docks, the bill) read the listing on 2026-12-01"
"Class D agent, 50 lb pail",Amerex (Brooks),"Super D (Brooks 50DPAIL), with a metal scoop",2,"Agent for the B570 and 680R, and a pail at the stations",with the 680Rs,to find,to find,to find,absupply.net ($519),not requested; about $519 each; the scoop (Safety Emporium 09461) price not found,,https://absupply.net/brooks-50dpail-univ-dc-class-d-dry-powder-sodium-chloride-50-lbs.aspx,2026-12-01,no,unverified,"maker contact not looked up for #331; price and link from notes/safety.md (The bill; The arms, the docks, the bill)",unconfirmed,"not model-checked for #331; notes/safety.md (The bill; The arms, the docks, the bill) read the listing on 2026-12-01"
"ABC extinguisher, 10 lb",Amerex,B456 (4-A:80-B:C) with 801 bracket,3 on the racking (in PR #318's bill) + 1 candidate by the MiR chargers,The building's ordinary extinguishers; IFC 309.5 within 20 ft of the chargers,"racks W, E and N; candidate x -2300, y -12150",to find,to find,to find,Webstaurant ($92.99),not requested; $92.99 each,,https://www.webstaurantstore.com/amerex-fe-b456-10-lb-dry-chemical-abc-fire-extinguisher-with-wall-bracket-14967-ul-rating-4a-80b-c/62B14967.html,2026-12-01,no,unverified,"maker contact not looked up for #331; price and link from notes/safety.md (The bill; The arms, the docks, the bill); safety/electrical-safety.md sec. 9",unconfirmed,"not model-checked for #331; notes/safety.md (The bill; The arms, the docks, the bill); safety/electrical-safety.md sec. 9 read the listing on 2026-12-01"
"Extinguisher service: annual, 6-year maintenance, 12-year hydrostatic, recharge after use",Associated Fire Protection (Salt Lake City),service,"9 Class D, 2 wheeled, 3-4 ABC units",BYU Risk Management doesn't service Class D; the College's industrial hygienist suggested this firm,on site,to find,to find,to find,Salt Lake City,not requested,price per unit per year; wheeled and Class D units included?,vertical-lab/notes/safety.md (no link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/safety.md (The bill),n/a,n/a
````

#### 331-csv-13. rows for PureAire Monitoring Systems: oxygen monitors and an MPS hydrogen head

**Why:** `vertical-lab/notes/safety.md` "Oxygen monitors where argon and nitrogen are used"; `vertical-lab/safety/gas-cylinders.md` §5 and §7; `vertical-lab/safety/hydrogen-detection.md` "What to buy and do".

**Add after**

````text
"Extinguisher service: annual, 6-year maintenance, 12-year hydrostatic, recharge after use",Associated Fire Protection (Salt Lake City),service,"9 Class D, 2 wheeled, 3-4 ABC units",BYU Risk Management doesn't service Class D; the College's industrial hygienist suggested this firm,on site,to find,to find,to find,Salt Lake City,not requested,price per unit per year; wheeled and Class D units included?,vertical-lab/notes/safety.md (no link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/safety.md (The bill),n/a,n/a
````

**Insert**
````csv
O2 deficiency monitor with remote sensor,PureAire Monitoring Systems,"99028 (zirconium oxide, 0-25 % O2)",8 (in PR #318's bill),Alarms at 19.5 % and 18.0 % O2 where argon and N2 are used,"gas manifold, glovebox, rePowder, MIDI, DED, EOS, ICP-MS dewar, N2 generator",to find,to find,to find,"PureAire ($2,375-2,755); $2,255 on PureAire's page on 2026-12-01","not requested; $2,375 each in notes/safety.md; $2,255 seen 2026-12-01 (gas-cylinders.md)",sensor head size; mounting height for argon (12 in used); a central panel and alarms at the entrances,https://www.pureairemonitoring.com/product/oxygen-deficiency-monitor-with-remote-sensor/,2026-12-01,no,unverified,"maker contact not looked up for #331; price and link from notes/safety.md (The bill; The arms, the docks, the bill); safety/gas-cylinders.md sec. 7",unconfirmed,"not model-checked for #331; notes/safety.md (The bill; The arms, the docks, the bill); safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01"
Horn/strobe for the O2 monitor,PureAire Monitoring Systems,42002,8,Local alarm over each monitor,over each monitor,to find,to find,to find,PureAire ($220-315),not requested; $220 each ($220-315),pick a strobe colour the hydrogen alarms don't use,https://www.pureairemonitoring.com/product/oxygen-deficiency-monitor-with-remote-sensor/,2026-12-01,no,unverified,"maker contact not looked up for #331; price and link from notes/safety.md (The bill; The arms, the docks, the bill)",unconfirmed,"not model-checked for #331; notes/safety.md (The bill; The arms, the docks, the bill) read the listing on 2026-12-01"
"O2 sensor inside Shuttle 2, with horn and strobe",PureAire Monitoring Systems,99028 class,1 (only if helium rides on tray M),Helium leak inside a closed Shuttle,Shuttle 2's service door,to find,to find,to find,PureAire,"not requested; about $2,500 with its horn and strobe",Kardex to agree the mounting at the service door,https://www.pureairemonitoring.com/product-category/oxygen-monitors-o2/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 5 and 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 5 and 7 read the listing on 2026-12-01
"Hydrogen %LEL head, MPS (roof deck option)",PureAire Monitoring Systems,98001 (MPS LEL flammable gas monitor),"5 / 7 / 9 roof heads (3,000 / 6,000 / 10,000 ft2), if MPS is chosen",Roof-deck hydrogen detection (recommended),"joist bays over each source cluster, within 12 in of the deck",to find,to find,to find,"PureAire ($2,765)","not requested; $2,765 each; $2,500-4,500 installed (ours)",evidence for 'zero calibration' and '15+ years'; UL 2075 or FM 6320; bump test at 36 ft,https://www.pureairemonitoring.com/mps-lel-flammable-gas-monitor/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) read the listing on 2026-12-01
````

#### 331-csv-14. rows for Hydrogen and leak detection: CTI, ACI, Honeywell, Macurco, RLE, ASCO, calibration gas

**Why:** `vertical-lab/safety/hydrogen-detection.md` "What to buy and do" and §4-§6; `vertical-lab/safety/gas-cylinders.md` §7 (Macurco HD-11).

**Add after**

````text
"Hydrogen %LEL head, MPS (roof deck option)",PureAire Monitoring Systems,98001 (MPS LEL flammable gas monitor),"5 / 7 / 9 roof heads (3,000 / 6,000 / 10,000 ft2), if MPS is chosen",Roof-deck hydrogen detection (recommended),"joist bays over each source cluster, within 12 in of the deck",to find,to find,to find,"PureAire ($2,765)","not requested; $2,765 each; $2,500-4,500 installed (ours)",evidence for 'zero calibration' and '15+ years'; UL 2075 or FM 6320; bump test at 36 ft,https://www.pureairemonitoring.com/mps-lel-flammable-gas-monitor/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) read the listing on 2026-12-01
````

**Insert**
````csv
"Hydrogen %LEL head, catalytic bead, 4-20 mA, explosion-proof",CTI (Calibration Technologies),GG-LEL2-H2,"5 / 7 / 9 roof heads, if catalytic is chosen",Roof-deck hydrogen detection (recommended),joist bays over each source cluster,to find,to find,to find,Keep Supply,"not requested; CTI lists the GG-LEL2 line at $1,275-2,051 (search snippet); $2,500-4,500 installed (ours)",hydrogen calibration interval (3-6 months assumed); remote calibration tube at 36 ft; UL 2075 or FM 6320,https://www.keepsupply.com/cti-gg-lel2-h2-gas-sensor-hydrogen-0-100-lel-4-20-ma-output-explosion-proof-housing,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
"Hydrogen %LEL head, catalytic",ACI (Automation Components Inc),Q5-H2-100L-0-X,alternative to the CTI head,Roof-deck hydrogen detection,as above,to find,to find,to find,Kele,"not requested; about $1,050-1,100 (search snippet)",as above,https://www.kele.com/product/gas-and-specialty-sensors/toxic-combustible/aci/q5h2100l0x,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
"Hydrogen ppm head, electrochemical, 0-1,000 ppm, 4-20 mA",CTI (Calibration Technologies),GG-H2-EC-1000,2 (one in each Shuttle's top),Early warning inside each Shuttle (400 ppm for 5 min),"top section of each Shuttle, cable out through the roof (Kardex to agree)",to find,to find,to find,Keep Supply,"not requested; $1,249 (search snippet), a new cell $444; $1,800-2,500 installed (ours)",humidity rating for dry Utah winters; cell life,https://www.keepsupply.com/gg-h2-ec-1000-cti-gas-sensor-hydrogen-0-1-000-ppm-electrochemical-4-20-ma-output,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
Hydrogen ppm head with Modbus and relays,ACI (Automation Components Inc),Q5-H2-1000P-O-X,alternative to the CTI ppm head,as above,as above,to find,to find,to find,Keep Supply,"not requested; $1,700 (search snippet)",,https://www.keepsupply.com/q5-h2-1000p-o-x-automation-components-inc-aci-smart-sensor-hydrogen-0-1000-ppm-3-spdt-relays-nema-4x-4-20ma-2-10v-or-modbus-rtu-130484,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
Aspirating hydrogen detector with H2 cartridge,Honeywell (VESDA),"VESDA Sensepoint XCL, XCL-LB-H2 cartridge (0-1,000 ppm)",1 per few units (only with the 13-unit array),Pipe sampling of each array unit's top,"array end, floor level",to find,to find,to find,quote only,"not requested; about $10,000-20,000 if it shares the smoke detection's pipes (ours)",holes per pipe; sharing pipes with aspirating smoke detection,https://buildings.honeywell.com/gb/en/products/by-category/sensors/air-quality-sensors/vesda-sensepoint-xcl-xrl-replacement-h2-gas-sensor,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,"replaced the discontinued VESDA ECO (hydrogen-detection.md, search snippet); not model-checked for #331"
"Gas-detection controller, 12 analog + 87 Modbus inputs, 3 relays",Macurco,DVP-120M,1,Drives the interlocks and alarms; Modbus or BACnet to the dashboard,control room or main entrance,to find,to find,to find,"Building Controls Group ($1,913)","not requested; $1,913; $4,000-8,000 installed with relay modules and programming (ours)",battery or standby power (IFC 916.5); annual interlock test,https://buildingcontrolsgroup.com/products/dvp-120m,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) read the listing on 2026-12-01
Gas-detection controller with battery backup (alternative),Honeywell,Touchpoint Plus (TPPLBAWA4NNBNNN),alternative to the DVP-120M,as above,as above,to find,to find,to find,Keep Supply,"not requested; $4,404 (search snippet)",,https://www.keepsupply.com/tpplbawa4nnbnnn-honeywell-tppl-controller-basic-wall-mount-ac115-220-150w-4-x-ma-input-with-battery-backup,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
"Horn and strobe, amber, 24 V",Macurco,HS-A,4-6 (each zone and entrance),Hydrogen alarm distinct from fire and CO (IFC 916.8),"entrances, north row, south row, powder room",to find,to find,to find,Kele,not requested; $203 each (search snippet); signs about $20 each (ours),,https://www.kele.com/product/gas-and-specialty-sensors/gas-accessories/macurco/hs-a,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
Entrance monitor (readout for the fire department),CTI (Calibration Technologies),EM2-24,1,Shows the zones in alarm at the main entrance,"main entrance, by the key box",to find,to find,to find,Keep Supply,not requested; $993 (search snippet),or a repeater panel from the controller's maker,https://www.keepsupply.com/em2-24-calibration-technologies-gas-detection-entrance-monitor-lcd-24vdc-does-not-include-sensor-or-power-supply,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
"Water leak controller, 2 relays",RLE Technologies,LD310,per Shuttle 1 cable and 1 spot; per chiller 1 spot (about 6 on #318's floor),Shuts a Shuttle's chilled water on a leak,Shuttle floor pans and risers; under each chiller,to find,to find,to find,Kele,"not requested; $267-312 (search snippet); $800-1,200 per Shuttle installed (ours)",,https://www.kele.com/product/leak/leak-detection/rle-technologies/ld310,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
"Water leak sensing cable, 50 ft",RLE Technologies,SC-50,1 per Shuttle,as above,each Shuttle's floor pan,to find,to find,to find,Kele,not requested; $531 for 50 ft (search snippet),,https://www.kele.com/product/leak/leak-detection/rle-technologies/sc-50,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
"Normally closed solenoid valve, 1 in, 24 VDC",ASCO,Redhat 8210G004LF,4 (2 per Shuttle),Shuts each Shuttle's chilled-water supply and return; closes on power loss,riser entry to each unit's side cavity,to find,to find,to find,Zoro,not requested; $314 (search snippet); $600-900 each installed (ours),exercise yearly,https://zoro.com/redhat-24v-dc-brass-solenoid-valve-normally-closed-1-in-pipe-size-8210g004lf-24dc/i/G7718691,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) saw it in a search snippet on 2026-12-01
"Calibration gas, 2 % H2 in air (50 % LEL), 100 L, and a 0.5 L/min regulator",Portagas,2 % H2 in air,1-2 cylinders a year; 1 regulator,Calibrating the %LEL heads (IFC 916.11),with the controller,to find,to find,to find,Gas Detectors USA,"not requested; $158 a cylinder, regulator $136",,https://www.gasdetectorsusa.com/GDUSA/Product.asp?pid=2453,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) read the listing on 2026-12-01
"Calibration gas, 500 ppm H2 in air, 103 L",Sensidyne,500 ppm H2,1 a year,Calibrating the ppm heads,with the controller,to find,to find,to find,Sensidyne,not requested; $271,,https://sensidyne.com/shop/hydrogen-h2-500-ppm-in-air-103-sl/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hydrogen-detection.md (What to buy and do),unconfirmed,not model-checked for #331; safety/hydrogen-detection.md (What to buy and do) read the listing on 2026-12-01
Hydrogen detector at the forming-gas cylinder,Macurco,HD-11,0 (1 only with an argon-blend forming gas),Close above the forming-gas cylinder,the gas bank,to find,to find,to find,absupply.net,not requested; $348.54,,https://absupply.net/macurco-hd11-hydrogen-gas-detector.aspx,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
````

#### 331-csv-15. rows for Justrite: flammable and corrosive cabinets, safety cans, bonding wires, cylinder brackets, battery cabinet

**Why:** `vertical-lab/safety/flammable-corrosive-storage.md` §7; `vertical-lab/safety/gas-cylinders.md` §7; `vertical-lab/safety/electrical-safety.md` §5 and §9.

**Add after**

````text
Hydrogen detector at the forming-gas cylinder,Macurco,HD-11,0 (1 only with an argon-blend forming gas),Close above the forming-gas cylinder,the gas bank,to find,to find,to find,absupply.net,not requested; $348.54,,https://absupply.net/macurco-hd11-hydrogen-gas-detector.aspx,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
````

**Insert**
````csv
"Flammable-liquid cabinet, 45 gal, self-closing, double door",Justrite,894520,1,Stock solvents and new aerosol cans (BYU plan p. 9; NFPA 30 9.5),"south row, west of the ducted hood",to find,to find,to find,"Global Industrial ($1,875)","not requested; $1,875 list (2026-12-01)","vent or not, as the fire marshal asks",https://www.globalindustrial.com/p/flammable-cabinet-self-close-double-door-45-gallon-capacity-43w-x-18d-x-65h,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/flammable-corrosive-storage.md sec. 7,unconfirmed,not model-checked for #331; safety/flammable-corrosive-storage.md sec. 7 read the listing on 2026-12-01
"Corrosive safety cabinet, 12 gal, steel, self-closing",Justrite,891222,1,"Base and oxidizer cabinet: Weck's, KMnO4, NaOH, Na2S (IFC 5003.9.8)","south row, between the stock cabinet and the hood's shower",to find,to find,to find,Zoro,"not requested; $1,260 (search snippet)",,https://zoro.com/justrite-corrosive-safety-cabinet-12-gal-blue-891222/i/G2812652,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/flammable-corrosive-storage.md sec. 7,unconfirmed,not model-checked for #331; safety/flammable-corrosive-storage.md sec. 7 saw it in a search snippet on 2026-12-01
"Cabinet tray, polyethylene",Justrite,29053,9,One chemical class to a tray,"ICP-MS acid cabinet (2), stock (2), base and oxidizer (2), the hood's base (3)",to find,to find,to find,Zoro,not requested; $141.99 each (search snippet),,https://www.zoro.com/justrite-safety-cabinet-tray-yellow-polyethylene-29053/i/G604258903/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/flammable-corrosive-storage.md sec. 7,unconfirmed,not model-checked for #331; safety/flammable-corrosive-storage.md sec. 7 saw it in a search snippet on 2026-12-01
"Safety can, Type I, 1 gal",Justrite,7110100,2,Carrying IPA (UL 30),in the stock cabinet,to find,to find,to find,Hisco,not requested; $55.22 each (search snippet),,https://www.hisco.com/Catalog/Cleanroom-Laboratory/Lab-Equipment-Supplies/Carboys-Jerricans/7110100-27725,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/flammable-corrosive-storage.md sec. 7,unconfirmed,not model-checked for #331; safety/flammable-corrosive-storage.md sec. 7 saw it in a search snippet on 2026-12-01
"Safety can, Type II, 5 gal, flexible nozzle",Justrite,7250130,1,Bulk IPA (UL 30),in the stock cabinet,to find,to find,to find,Global Industrial,not requested; $126.92,,https://www.globalindustrial.com/p/safety-filling-can-type-2-with-flexible-nozzle-five-gallon-galvanized-steel,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/flammable-corrosive-storage.md sec. 7,unconfirmed,not model-checked for #331; safety/flammable-corrosive-storage.md sec. 7 read the listing on 2026-12-01
"Waste IPA container, metal or approved plastic",Justrite,14765,1 (or BYU's free 5 gal Flammable Solvents container),Waste IPA out of the 4 L glass bottle (NFPA 30 Table 9.4.3),the hood's solvent cabinet,to find,to find,to find,Airgas,not requested; $240.71 (search snippet),,https://www.airgas.com/product/Safety-Products/Environmental/Safety-Cabinets-%26-Cans/p/JTR14765,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/flammable-corrosive-storage.md sec. 7,unconfirmed,not model-checked for #331; safety/flammable-corrosive-storage.md sec. 7 saw it in a search snippet on 2026-12-01
Bonding wire,Justrite,08496,2,Bonding when pouring from metal (OSHA 1910.106(e)(6)(ii)),stock cabinet; the hood,to find,to find,to find,TestEquity,not requested; $57.56 each (search snippet),,https://www.testequity.com/product/10068325-08496,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/flammable-corrosive-storage.md sec. 7,unconfirmed,not model-checked for #331; safety/flammable-corrosive-storage.md sec. 7 saw it in a search snippet on 2026-12-01
"Self-closing metal can for IPA-wet wipes, 6 gal",Justrite,09100,1,Wipes in a closed metal can (waste.md),east of the ducted hood,to find,to find,to find,Airgas,not requested; $90.95 (search snippet),,https://newemarket.airgas.com/product/Safety-Products/Environmental/Safety-Cabinets-%26-Cans/p/JTR09100,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/flammable-corrosive-storage.md sec. 7,unconfirmed,not model-checked for #331; safety/flammable-corrosive-storage.md sec. 7 saw it in a search snippet on 2026-12-01
"Gas cylinder wall bracket with chain, 2 cylinders",Justrite,35268,8 (the bank),"Cylinder restraint, one high and one low (IFC 5303.5.3)",the gas bank,to find,to find,to find,CP Lab Safety,not requested; $178.47 each,,https://www.cplabsafety.com/gas-cylinder-support-bracket-chain-2-cylinder-capacity-wall-mount-steel-justrite/jp-35268,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
"Gas cylinder wall bracket with chain, 1 cylinder",Justrite,35254,4 (the dewar and the ICP-MS helium),as above,the ICP-MS station,to find,to find,to find,DK Hardware,not requested; $70.79 each,,https://www.dkhardware.com/justrite-35254-gas-cylinder-storage-bracket-wall-mount-1-cylinder-capacity-chain-strap-steel-product-8280167.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
Lithium-ion battery charging cabinet,Justrite,231703,0-1 (only if spare or tool batteries are kept),Spare lithium-ion packs (IFC 320),away from the powder zones,to find,to find,to find,Gempler's,"not requested; $2,950-3,600 (search snippet)",,https://gemplers.com/products/justrite-lithium-ion-battery-charging-cabinet,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 saw it in a search snippet on 2026-12-01
````

#### 331-csv-16. rows for Master Lock and Brady: lockout hardware, labels, spill kits, floor tape, a label printer

**Why:** `vertical-lab/safety/lockout-tagout.md` §5 and §8; `vertical-lab/safety/electrical-safety.md` §9; `vertical-lab/safety/flammable-corrosive-storage.md` §7; `vertical-lab/safety/cold-storage-and-food.md` §3 and §5; `vertical-lab/safety/egress-and-emergency-info.md` §10; `vertical-lab/safety/chemical-hygiene-plan.md` §9.

**Add after**

````text
Lithium-ion battery charging cabinet,Justrite,231703,0-1 (only if spare or tool batteries are kept),Spare lithium-ion packs (IFC 320),away from the powder zones,to find,to find,to find,Gempler's,"not requested; $2,950-3,600 (search snippet)",,https://gemplers.com/products/justrite-lithium-ion-battery-charging-cabinet,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 saw it in a search snippet on 2026-12-01
````

**Insert**
````csv
"Lockout station, covered, ten-lock, with ten padlocks",Master Lock,1483BP410,2,"Keeps devices, procedures and the group box at hand (1910.147(c)(5)(i))",behind the Shuttles; the powder area,to find,to find,to find,Zoro,not requested; $321 each (search snippet),,https://www.zoro.com/master-lock-lockout-station-wall-mounted-10-lock-covered-station-with-410red-zenex-thermoplastic-padlocks-1483bp410/i/G1725577/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
"Personal padlock, red, keyed differently",Master Lock,410RED (Zenex),50 (20 come with the stations; 30 to buy),"One per authorized person per point, about five each for 6-10 people",issued to each authorized person,to find,to find,to find,masterlock.com ($19.64 list),not requested; $19.64 list; about $590 for 30,"replace lost locks, about $100 a year (ours)",https://www.masterlock.com/products/product/410RED,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 read the listing on 2026-12-01
"Operations padlock, keyed alike, third colour (yellow)",Master Lock,"Zenex padlock, keyed alike",10,Group lockout isolation points (1910.147(f)(3)),in the stations,to find,to find,to find,masterlock.com,not requested; about $200 for 10,,https://www.masterlock.com/products/product/410RED,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 read the listing on 2026-12-01
Group lockout box,Master Lock,498A,2,Group work (1910.147(f)(3)(ii)(D)),in the stations,to find,to find,to find,Zoro,not requested; $56.49 each (search snippet),,https://zoro.com/master-lock-lockout-tagout-portable-group-lock-box-steel-hinged-12-padlocks-6-in-x-925-in-x-375-in-red-498a/i/G1073861,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
Lockout hasp,Master Lock,420,12,Several people on one point,stations,to find,to find,to find,masterlock.com ($7.20 list),not requested; $7.20 list,,https://www.masterlock.com/products/product/420,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 read the listing on 2026-12-01
Circuit breaker lock-off,Master Lock,493B,24,Breaker isolation,stations; spares at P2,to find,to find,to find,Zoro,not requested; $8-11 (search snippet),check the fit when the panels are chosen,https://www.zoro.com/master-lock-circuit-breaker-lockout-standard-single-and-double-toggles-493b/i/G1042212/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
Universal valve lockout,Master Lock,S3068,10 (plus the P2 boards' valves),Valves that can't take a padlock,stations; P2 isolation boards,to find,to find,to find,masterlock.com ($55.55 list),not requested; $55.55 list,,https://www.masterlock.com/products/product/S3068,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 read the listing on 2026-12-01
Plug lockout,Master Lock,487,10,Plugs not kept in hand (1910.147(a)(2)(iii)(A)),stations,to find,to find,to find,masterlock.com ($19.04 list),not requested; $19.04 list,one large enough for the rePowder's 32 A plugs,https://www.masterlock.com/products/product/487,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 read the listing on 2026-12-01
Cylinder valve lockout,Master Lock,S3910,4,Where the cylinder valve is the isolation point,powder-area station,to find,to find,to find,Zoro,not requested; $23.39 (search snippet),,https://www.zoro.com/master-lock-pressurized-gas-valve-lockout-use-for-up-to-3in-dia-valves-s3910/i/G208576397/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
"DANGER DO NOT OPERATE tags with 50 lb ties, pack of 12",Master Lock,497A,120 tags (10 packs),A tag on every lock (1910.147(c)(5)(ii)(C)),stations,to find,to find,to find,masterlock.com,not requested; $15.15 for 12 (search snippet),about $50 a year (ours),https://www.masterlock.com/products/product/497A,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
"Arc-flash label, 4 x 6 in, DANGER, pack of 5",Brady,121104,16 (18 with the EOS and Meltio cell; 26 more with a 13-unit array),NFPA 70E 130.5(H) labels from the study,"panels, transformers, disconnects (electrical-safety.md sec. 4)",to find,to find,to find,Zoro,not requested; $2.76-3.15 each in packs of 5,,https://zoro.com/brady-label-vinyl-4inhx6inw-danger-pk5-121104/i/G9387287,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 read the listing on 2026-12-01
"Arc-flash and shock warning label (NEC 110.16(A)), small",Brady,same family,14,On each dock's valve-bank contactor box,under each dock,to find,to find,to find,Zoro,not requested; about $3 each,,https://zoro.com/brady-label-vinyl-4inhx6inw-danger-pk5-121104/i/G9387287,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 read the listing on 2026-12-01
"Electrical lockout kit, nylon padlocks, toolbox",Brady,153669 / 153670,"1 kit, plus lockouts for every panel","Breaker, plug and personal lockout (1910.147)",the electrical bay,to find,to find,to find,bradyid.com,not requested; $65-116 a kit,,https://www.bradyid.com/lockout-tagout/kits/electrical-lockout-tagout-kit-nylon-safety-lockout-padlocks-in-toolbox-pid-153670,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 read the listing on 2026-12-01
Pneumatic quick-disconnect lockout,Brady,65645,6,Air lines' quick disconnects,stations,to find,to find,to find,mc-mc.com,not requested; about $111 for six (search snippet),,https://mc-mc.com/Product/brady-65645,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
"Chemical spill kit, 20 gal, ChemHazmat",Brady,SKH-20,2,Spill kit sized for the spills people may clean up (BYU plan p. 11),between the stock and base cabinets; ICP-MS station,to find,to find,to find,Zoro,not requested; $269.99 each (search snippet); neutralizer not priced,"restock after use, about $100 a year (est.)",https://zoro.com/brady-spill-kit-chemhazmat-yellow-skh-20/i/G0547382,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/flammable-corrosive-storage.md sec. 7,unconfirmed,not model-checked for #331; safety/flammable-corrosive-storage.md sec. 7 saw it in a search snippet on 2026-12-01
"Label: No food or drink to be stored in this refrigerator, pack of 100",Brady,45233,"1 per lab fridge, freezer, oven, furnace","1910.1450 App. A 4.2, 5.1",on each door,to find,to find,to find,bradyid.com,not requested; $31.79 for 100,,https://www.bradyid.com/products/no-food-drink-to-be-stored-in-this-refrigerator-labels-pid-45233,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/cold-storage-and-food.md sec. 5,unconfirmed,not model-checked for #331; safety/cold-storage-and-food.md sec. 5 read the listing on 2026-12-01
"Floor marking tape, 4 in x 100 ft",Brady,104371,"1 / 2 / 2 rolls (3,000 / 6,000 / 10,000 ft2)",Keep-clear zones at exits; aisle extended to the doors,inside each exit,to find,to find,to find,Zoro,not requested; about $94 a roll,re-tape about yearly (ours),https://zoro.com/brady-floor-marking-tape-roll-4in-w-100-ft-l-104371/i/G4297605,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 read the listing on 2026-12-01
"Portable label printer kit (bottles, racks, cylinders)",Brady,M611,1 (or a Zebra ZD421t),GHS labels on polyester that survive IPA and dilute acids (1910.1200(f)(6)),"receiving, carried to the hoods",to find,to find,to find,CDW,"not requested; $1,089.99",,https://www.cdw.com/product/brady-m611-label-printer-b-w-thermal-transfer/8325083,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,unconfirmed,not model-checked for #331; safety/chemical-hygiene-plan.md sec. 9 read the listing on 2026-12-01
````

#### 331-csv-17. rows for Electrical safety and isolation hardware: Leviton, Square D, Littelfuse, STI, Altech, ARO, Meltric, Fluke, Vesco; the arc-flash study

**Why:** `vertical-lab/safety/electrical-safety.md` §2-§6 and §9; `vertical-lab/safety/lockout-tagout.md` §3 and §8; `vertical-lab/safety/placements/electrical-safety.tsv`.

**Add after**

````text
"Portable label printer kit (bottles, racks, cylinders)",Brady,M611,1 (or a Zebra ZD421t),GHS labels on polyester that survive IPA and dilute acids (1910.1200(f)(6)),"receiving, carried to the hoods",to find,to find,to find,CDW,"not requested; $1,089.99",,https://www.cdw.com/product/brady-m611-label-printer-b-w-thermal-transfer/8325083,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,unconfirmed,not model-checked for #331; safety/chemical-hygiene-plan.md sec. 9 read the listing on 2026-12-01
````

**Insert**
````csv
"Short-circuit, coordination and arc-flash study",an electrical engineer (to choose),study,1,NEC 110.16(A); NFPA 70E 130.5 risk assessment and labels,"the lab's distribution, from the 480 V feeder down",to find,to find,to find,to find,"not requested; $3,000-10,000 (ours, between e-Hazard's $3,000 and $70,000 examples)","who owns the labels, us or the landlord; reviewed every 5 years",https://e-hazard.com/how-much-does-an-arc-flash-study-cost/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,n/a,n/a
Transformers and panelboards for the electrical bay,to choose (electrical fit-out),"T1 480-208Y/120 V 112.5 kVA and T2 480-400Y/230 V 112.5 kVA, ventilated dry-type; LP-N, LP-S (208Y/120 V); PP-4 (400Y/230 V)","2 transformers, 3 panelboards","The lab's distribution, in rack N's bays 5-6","x -28 to 5458, north wall",to find,to find,to find,to find,not priced in the safety docs (part of utilities.md sec. 4's fit-out); lead time 30-65 weeks,breaker lock-offs that fit; shunt-trip mains for the EPO,vertical-lab/safety/placements/electrical-safety.tsv (no link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 1 and 3; placements/electrical-safety.tsv,n/a,no maker named
"GFCI receptacle, 20 A, feed-through, self-test",Leviton,GFNT2,"5 boxes, about 10 receptacles","GFCI within 6 ft of the showers and at the chiller, EDM, ICP-MS (NEC 210.8(B))","chargers', hood's and EDM's boxes, the plant box, the ICP-MS station",to find,to find,to find,store.leviton.com,"not requested; $22-42 each, plus the electrician",test monthly,https://store.leviton.com/products/20-amp-125-volt-receptacle-20-amp-feed-through-self-test-smartlockpro-slim-gfci-gfnt2-pw,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 read the listing on 2026-12-01
"GFCI branch breaker, 30 A, 2-pole",Square D (Schneider Electric),QO230GFI,2,"Tray F's wet process (polisher, quench)",tray F's distribution box,to find,to find,to find,SupplyHouse,not requested; $90-390; smaller for 1-pole,test monthly,https://www.supplyhouse.com/Square-D-QO230GFI-QO-Quik-Gard-2-Pole-Ground-Fault-Protection-Miniature-Circuit-Breaker-120-240V-30A-10kA,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 read the listing on 2026-12-01
"Special-purpose GFCI (UL 943C), 480 V",Littelfuse,Shock-Block SB6100-200-0,0-1 (only if people handle the rePowder's chiller wet),Ground-fault protection over 150 V to ground,PP-4's chiller circuit,to find,to find,to find,ichome,"not requested; about $4,100 (search snippet)",,https://ichome.com/product-detail/littelfuse/sb6100-200-0,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 saw it in a search snippet on 2026-12-01
"EPO station, yellow, turn-to-reset, hinged cover",Safety Technology International (STI),SS2231PO-EN,2,"Emergency power-off at each exit to shunt-trip mains (recommended, ours)",the exits (stand-ins at the aisle's ends),to find,to find,to find,Webstaurant,"not requested; $89.99 each; shunt trips and wiring $2,000-6,000 for 3 (ours)",test yearly in a planned shutdown,https://www.webstaurantstore.com/safety-technology-international-stopper-station-yellow-emergency-power-off-turn-to-reset-push-button-switch-with-flush-mount-universal-stopper-cover-ss2231po-en/472SS2231POEN.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 read the listing on 2026-12-01
Battery pail listed for battery collection,Vesco,CellSafe pail with CellBlockEX,1,Spent and damaged lithium cells (IFC 320.4.1),"x -2300, y -7750, 3 ft from the chargers",to find,to find,to find,Vesco,not requested; $225 (search snippet),,https://vescooil.com/products-services/environmental-services/battery-management-packaging-solutions,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 saw it in a search snippet on 2026-12-01
"Padlockable enclosed switch, 25 A, with auxiliary contacts (P1 tray UPS cut-off)",Altech,KEM325UL,12 (352 in a 13-unit array),Lockable isolation of each powered tray's UPS (1910.147(c)(2)(iii)),"each tray's front rim, right-hand end",to find,to find,to find,TestEquity,"not requested; $124 (search snippet); $250-400 a tray with contacts, receptacles and wiring (ours)",can the tray box be bought with the switch in it,https://www.testequity.com/category/Electronic-Production-Supplies/Electromechanical/Switches/Disconnect-Switches/10106178-KEM325UL,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
"Lockout valve, 1/4 in",ARO,104390-2,part of about 14 valves per P2 board (2 boards) and about 25 at P3,Padlockable isolation with bleed,P2 boards behind the Shuttles; floor users,to find,to find,to find,Zoro,not requested; about $50 (search snippet); valves about $75-95 each with a ball valve (ours),,https://zoro.com/aro-lockout-valve-14-in-61-cfm-250-psi-104390-2/i/G2843827,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
"Switch-rated receptacle with padlock pawl, 30 A",Meltric,DS series,about 4,Lockable plug isolation (P4),"rePowder (2), 68FM-100, DED",to find,to find,to find,MRO Supply,"not requested; $205-394 (search snippets); the rePowder's 32 A plugs need the next size, price not found",,https://www.mrosupply.com/products/96743361/as-markdown/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
Voltage tester,Fluke,T6-1000,2,Verification of isolation (1910.333(b)(2)(iv)(B)),stations,to find,to find,to find,CDW,not requested; $349.99 (search snippet),yearly calibration,https://www.cdw.com/product/fluke-networks-t6-1000-electrical-tester/7213910,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
Proving unit,Fluke,PRV240FS,2,Live-dead-live check (NFPA 70E),stations,to find,to find,to find,Mouser,not requested; $236.88 (search snippet),,https://www.mouser.com/ProductDetail/676-PRV240FS,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,unconfirmed,not model-checked for #331; safety/lockout-tagout.md sec. 8 saw it in a search snippet on 2026-12-01
"Floor marking kit, KEEP CLEAR 36/42 IN",Superior Mark; Accuform,24 x 36 in rubber sign kit; stencil PMS309,7,Working space in front of panels (NEC 110.26(B)),"T1, LP-N, LP-S, T2, PP-4, DS-1, DS-2",to find,to find,to find,Webstaurant; Staples,not requested; $63-150 a kit,re-tape yearly,https://www.webstaurantstore.com/superior-mark-24-x-36-white-red-rubber-do-not-block-electrical-panel-safety-floor-sign-kit/466IN40929.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 read the listing on 2026-12-01
````

#### 331-csv-18. rows for 3M: respirators, PAPR, fall protection (via Uline, Global Industrial and others)

**Why:** `vertical-lab/safety/respiratory-protection.md` §2, §4 and §6; `vertical-lab/safety/working-at-height.md` §7.

**Add after**

````text
"Floor marking kit, KEEP CLEAR 36/42 IN",Superior Mark; Accuform,24 x 36 in rubber sign kit; stencil PMS309,7,Working space in front of panels (NEC 110.26(B)),"T1, LP-N, LP-S, T2, PP-4, DS-1, DS-2",to find,to find,to find,Webstaurant; Staples,not requested; $63-150 a kit,re-tape yearly,https://www.webstaurantstore.com/superior-mark-24-x-36-white-red-rubber-do-not-block-electrical-panel-safety-floor-sign-kit/466IN40929.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,unconfirmed,not model-checked for #331; safety/electrical-safety.md sec. 9 read the listing on 2026-12-01
````

**Insert**
````csv
Full-face respirator,3M,6800 (sizes as fit-tested),3 + 1 spare,Required for the SOP's chamber work (APF 50),the respirator cabinet,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline H-1471 ($295); Zoro $177-231 (snippet),not requested; $295 each (Uline),,https://www.uline.com/Product/Detail/H-1471/3M-Reusable-Respirators/3M-6800-Full-Face-Respirator-Medium,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
"P100 filter, pair",3M,2091,about 80 pairs a year (ours),NIOSH particulate filter; new after each heavy task,the cabinet,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline S-17120,"not requested; $15 a pair; about $1,200 a year",,https://www.uline.com/Product/Detail/S-17120/Reusable-Respirators/3M-2091-Particulate-Filter-P100,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
Half-face respirator,3M,6502QL (sizes as fit-tested),3 + 1 spare,"Short, contained jobs (APF 10)",the cabinet,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline H-9542,not requested; $43 each,,https://www.uline.com/Product/Detail/H-9542/Reusable-Respirators/3M-6502QL-Half-Face-Respirator-Medium,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
"PAPR, intrinsically safe, easy-clean kit",3M,"Versaflo TR-800-ECK (S-433L hood, TR-6710N filter, TR-830 battery, charger)",1 (2 at ten a day),"Long tasks, beards, failed fit tests; Class II Div 1 areas",cabinet shelf; charger on the clean side,to find,to find,to find,"Enviro Safety Products ($2,386 on sale); Zoro, Airgas (snippets)","not requested; $2,324-2,707",the charger is not intrinsically safe; batteries and filters changed only in non-hazardous locations,https://envirosafetyproducts.com/3m-versaflo-tr-800-eck-powered-air-purifying-respirator-easy-clean-kit.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
PAPR HE filter,3M,TR-6710N,4-6 a year,PAPR filter,the cabinet,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline S-26523,not requested; $95 each,,https://www.uline.com/Product/Detail/S-26523/Reusable-Respirators/3M-TR-6710N-HE-Filter,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
PAPR hood,3M,S-433L,4-6 a year,PAPR hood,the cabinet,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline S-25664,not requested; $100 each,,https://www.uline.com/Product/Detail/S-25664,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
"PAPR battery, intrinsically safe",3M,TR-830,1 spare,A charged spare for a full shift,cabinet shelf,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline S-26518,"not requested; $1,595",,https://www.uline.com/Product/Detail/S-26518/Reusable-Respirators/3M-TR-830-Intrinsically-Safe-Battery,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
"N95 respirator, box of 20",3M,8210,a box at each cabinet,"Voluntary use, with Appendix D",each cabinet,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline S-5688,not requested; $28 a box,,https://www.uline.com/Product/Detail/S-5688/Disposable-Masks/3M-8210-N95-Industrial-Respirator,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
"Respirator cleaning wipes, box of 100",3M,504,3-5 boxes a year (ours),Daily wipe (Appendix B-2),each cabinet,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline S-19288; Zoro (snippet),not requested; $60-95 a box,,https://www.uline.com/Product/Detail/S-19288/Reusable-Respirators/3M-504-Respirator-Cleaning-Wipes,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
"Qualitative fit-test kit, bitter",3M,FT-30,1 (only if the program doesn't fit-test half masks itself),In-house fit tests of half masks,office or control room,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline S-20379,not requested; $540; refills $38,,https://www.uline.com/Product/Detail/S-20379/Reusable-Respirators/3M-FT-30-Fit-Test-Kit-Bitter,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 read the listing on 2026-12-01
Online respirator medical evaluation,3M (RespExam),"Appendix C questionnaire, reviewed online","3 wearers (5-6 at ten a day), yearly",Medical evaluation (1910.134(e)),online,to find,to find,to find,respexam.com,not requested; $25-29 each; $0 if the university pays,,https://respexam.com/faq.asp,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/respiratory-protection.md sec. 6,n/a,n/a
"Full-body harness, front and back D-rings",3M (DBI-SALA),ExoFit 1107813,2,Boom-lift work and a ladder safety system (1910.67(c)(2)(v)),the fall-protection gear cabinet,to find,to find,to find,Global Industrial,not requested; $249.95 each,inspected before each use; yearly by a competent person,https://www.globalindustrial.com/p/hi-visibility-orange-vest-style-harness-1107813-w-front-back-d-ring-x-large,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
"Restraint lanyard, 4 ft",3M (DBI-SALA),1231104,2,Travel restraint in a boom's basket,gear cabinet,to find,to find,to find,Global Industrial,not requested; $165.95 each,,https://www.globalindustrial.com/p/1231104-web-lanyard-4l-310-cap-lbs,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
"Ladder safety system, 40 ft cable kit",3M (DBI-SALA),Lad-Saf 6118040,0-1 (only if the building's roof ladder lacks one),Fixed ladder over 24 ft (1910.28(b)(9)(i)),the roof-hatch ladder,to find,to find,to find,Global Industrial,"not requested; $799, plus installing",,https://www.globalindustrial.com/p/dbi-sala-lad-saf-40-ft-vertical-safety-system-galvanized-steel-cable-6118040,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
Detachable cable sleeve,3M (DBI-SALA),Lad-Saf 6160054,2 (one per climber),Climber's connection to the cable,gear cabinet,to find,to find,to find,EnviroSafety,not requested; $615-766 each,,https://envirosafetyproducts.com/products/3m-dbi-sala-6160054-lad-saf-x3-detachable-cable-sleeve-9-5mm-1-each,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
````

#### 331-csv-19. rows for AirGradient monitors, and a TSI DustTrak to calibrate them (rented)

**Why:** `vertical-lab/safety/exposure-monitoring.md` §3, §6 and §7; `vertical-lab/safety/powder-grounding-bonding.md` §7-§8; `vertical-lab/notes/airgradient.md` "Recommendation".

**Add after**

````text
Detachable cable sleeve,3M (DBI-SALA),Lad-Saf 6160054,2 (one per climber),Climber's connection to the cable,gear cabinet,to find,to find,to find,EnviroSafety,not requested; $615-766 each,,https://envirosafetyproducts.com/products/3m-dbi-sala-6160054-lad-saf-x3-detachable-cable-sleeve-9-5mm-1-each,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
````

**Insert**
````csv
"Indoor air monitor (PM, CO2, VOC/NOx, T, RH), on trays and stations",AirGradient,"ONE I-9PSL, assembled","23 (12 trays, 11 floor stations; in PR #318's bill)",Process alarm for powder escapes; logs RH,every powered tray; every floor station's junction box,to find,to find,to find,airgradient.com,"not requested; $230 each, $5,290","price of the no-display build for the trays ('also available without display', unpriced); PM sensor MTTF 3 years: budget a third a year (ours)",https://www.airgradient.com/indoor/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exposure-monitoring.md sec. 7; notes/airgradient.md,unconfirmed,not model-checked for #331; safety/exposure-monitoring.md sec. 7; notes/airgradient.md read the listing on 2026-12-01
"Indoor air monitor, new placements",AirGradient,"ONE I-9PSL, with display","3 (2 at 3,000 ft2)",Machining cell; outside the powder-room door; clean side of the lab door,see placements/exposure-monitoring.tsv,to find,to find,to find,airgradient.com,"not requested; $230 each, $690",,https://www.airgradient.com/indoor/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exposure-monitoring.md sec. 7,unconfirmed,not model-checked for #331; safety/exposure-monitoring.md sec. 7 read the listing on 2026-12-01
RH monitor in the powder room,AirGradient,ONE I-9PSL,1,"Logs RH where powder is stored (alarm high, ours)","the powder room (6,000 and 10,000 ft2)",to find,to find,to find,airgradient.com,not requested; $230,is this the same unit as exposure-monitoring.md's 'outside the powder-room door',https://www.airgradient.com/indoor/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Outdoor reference monitor,AirGradient,Open Air O-1PST,1,The reference the alarms subtract,at the make-up air intake,to find,to find,to find,airgradient.com,not requested; $225,gaps below about -10 C on winter nights,https://www.airgradient.com/outdoor/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exposure-monitoring.md sec. 7,unconfirmed,not model-checked for #331; safety/exposure-monitoring.md sec. 7 read the listing on 2026-12-01
"Aerosol monitor, rented for the baseline month",TSI,DustTrak II 8530 or DRX 8533,1 (rented),Calibrates the AirGradients and chases alarms,"control room, carried to stations",to find,to find,to find,"Field Environmental (rental); Raeco (used DRX 8533 about $9,500)","not requested; $1,200 (8530) or $2,100 (8533) a month rented; new by quote only","if bought, TSI's yearly factory calibration (by quote)",https://www.fieldenvironmental.com/equipment-rentals/air-rentals/air-quality/particulate-monitors-personal/tsi-dusttrak-ii-aerosol-monitor.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exposure-monitoring.md sec. 7,unconfirmed,not model-checked for #331; safety/exposure-monitoring.md sec. 7 read the listing on 2026-12-01
````

#### 331-csv-20. rows for Dust collection and exhausted enclosures: Diversitech, Ruwac, Fike/RICO, Labconco XPert (Stäubli: none)

**Why:** `vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` short answer, §3 and §8.

**Add after**

````text
"Aerosol monitor, rented for the baseline month",TSI,DustTrak II 8530 or DRX 8533,1 (rented),Calibrates the AirGradients and chases alarms,"control room, carried to stations",to find,to find,to find,"Field Environmental (rental); Raeco (used DRX 8533 about $9,500)","not requested; $1,200 (8530) or $2,100 (8533) a month rented; new by quote only","if bought, TSI's yearly factory calibration (by quote)",https://www.fieldenvironmental.com/equipment-rentals/air-rentals/air-quality/particulate-monitors-personal/tsi-dusttrak-ii-aerosol-monitor.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exposure-monitoring.md sec. 7,unconfirmed,not model-checked for #331; safety/exposure-monitoring.md sec. 7 read the listing on 2026-12-01
````

**Insert**
````csv
"Wet dust collector for aluminium, about 640 m3/h",Diversitech,"Typhoon WX-1200 (explosion proof, 1,200 cfm)",1,"Collector for the powder trays' exhaust (outside, or listed wet-type indoors; IFC 2203.3.1.1)","outside, on the exterior wall by the powder room",to find,to find,to find,airpurifiersandcleaners.com,"not requested; USD 23,332 (search snippet); about USD 20,000-30,000",listing for aluminium; water and airflow interlocks; sump vented for hydrogen; sludge out daily; sound level at 1 m,https://www.airpurifiersandcleaners.com/diversitech-wx-1200-wet-dust-collector,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exhausted-enclosures-combitac-exhaust.md sec. 8,unconfirmed,not model-checked for #331; safety/exhausted-enclosures-combitac-exhaust.md sec. 8 saw it in a search snippet on 2026-12-01
Wet separator (alternative),Ruwac,NA 35 class,1 (or 2 of the NA 35 class),as above,as above,to find,to find,to find,DirectIndustry listing,not requested; price not found,as above,https://directindustry.com/prod/ruwac-industriesauger-gmbh/product-196384-1979840.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exhausted-enclosures-combitac-exhaust.md sec. 8,unconfirmed,not model-checked for #331; safety/exhausted-enclosures-combitac-exhaust.md sec. 8 read the listing on 2026-12-01
"Passive explosion isolation flap valve, DN100",Fike / RICO,Ventex ESI,1,Keeps a collector explosion out of the header (NFPA 69; NFPA 660 draft 9.8.2.1),where the header leaves the building,to find,to find,to find,to find,not requested; price not found,is one valve on the header enough for all powder branches (fire marshal),https://my.fike.com/_fike_docs/New_Docs_System/Explosion%20Protection/Explosion%20Isolation/Ventex%20Type%206/Ventex/Datasheets/ET0412GB_VENTEX_ESI_06112019.pdf,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exhausted-enclosures-combitac-exhaust.md sec. 8,unconfirmed,not model-checked for #331; safety/exhausted-enclosures-combitac-exhaust.md sec. 8 read the listing on 2026-12-01
Hazardous-location blower (reference only),Global Industrial,HADP9 (AMCA Type B),0 (only 1 in of static; the duty is 640 m3/h at about 5.9 kPa),Scale for the spark-resistant fan,with the collector,to find,to find,to find,Global Industrial,"not requested; USD 1,609; the fan itself about USD 3,000-8,000 (estimate)",,https://www.globalindustrial.com/p/hazardous-location-blower-hadp9-12-hp-1-ph-explosion-proof-ccw-top-horizontal,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exhausted-enclosures-combitac-exhaust.md sec. 8,unconfirmed,not model-checked for #331; safety/exhausted-enclosures-combitac-exhaust.md sec. 8 read the listing on 2026-12-01
"Ducted filtered balance enclosure, 3 ft",Labconco,XPert Filtered Balance System (ducted),1,"Weighing powder by hand, never recirculating for aluminium",the powder room,(none published),(816) 333-8811; (800) 821-5525,https://www.labconco.com/contact,"Fisher Scientific (from USD 8,040; recirculating 3 ft System about USD 10,320)","not requested; from USD 8,040 at Fisher (search snippet)","face velocity 60-80 fpm, alarm below 50 fpm",https://www.fishersci.com/shop/products/labconco-xpert-filtered-balance-systems-without-airflow-monitors-230v-14/p-3640962,2026-12-01,no,verified,as section 12 (verified https://www.labconco.com/contact 2026-11-07; Utah rep Jackson Corning); price from safety/exhausted-enclosures-combitac-exhaust.md sec. 8,unconfirmed,not model-checked for #331; safety/exhausted-enclosures-combitac-exhaust.md sec. 8 saw it in a search snippet on 2026-12-01
````

#### 331-csv-21. rows for Static control and bonding: McMaster-Carr, DENIOS, Newson Gale, Conductix, Desco, SCS, Extech, Red Wing, Statguard and others

**Why:** `vertical-lab/safety/powder-grounding-bonding.md` §4, §6 and §8; `vertical-lab/notes/point_of_use.md` §5; `vertical-lab/safety/visitors.md` §8.

**Add after**

````text
"Ducted filtered balance enclosure, 3 ft",Labconco,XPert Filtered Balance System (ducted),1,"Weighing powder by hand, never recirculating for aluminium",the powder room,(none published),(816) 333-8811; (800) 821-5525,https://www.labconco.com/contact,"Fisher Scientific (from USD 8,040; recirculating 3 ft System about USD 10,320)","not requested; from USD 8,040 at Fisher (search snippet)","face velocity 60-80 fpm, alarm below 50 fpm",https://www.fishersci.com/shop/products/labconco-xpert-filtered-balance-systems-without-airflow-monitors-230v-14/p-3640962,2026-12-01,no,verified,as section 12 (verified https://www.labconco.com/contact 2026-11-07; Utah rep Jackson Corning); price from safety/exhausted-enclosures-combitac-exhaust.md sec. 8,unconfirmed,not model-checked for #331; safety/exhausted-enclosures-combitac-exhaust.md sec. 8 saw it in a search snippet on 2026-12-01
````

**Insert**
````csv
"Copper ground bar, 12 in",McMaster-Carr,71375K18,"12 (7 on the floor, 5 on trays)",Permanent ground wires at every powder station (NFPA 484 8.5.1),"decanting hood, both openings, MIDI, EOS, DED, glovebox; trays B, D, E, K, M",to find,to find,to find,McMaster-Carr,"not requested; $109.92 each; about $1,950 with 100 ft of strap, plus the electrician",measured yearly,https://www.mcmaster.com/products/ground-bars/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Braided grounding strap,McMaster-Carr,69925K46,about 100 ft,Bonds,as above,to find,to find,to find,McMaster-Carr,not requested; $6.31/ft,,https://www.mcmaster.com/products/braided-grounding-straps/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"Retracting grounding cable, 10 ft, FM-approved hand clamps",DENIOS,M320075W,5,Containers bonded to the machine they charge (NFPA 484 12.4.1.5-12.4.1.6),"decanting hood (2), MIDI, EOS, DED",to find,to find,to find,denios-us.com,not requested; $71 each,,https://www.denios-us.com/retracting-grounding-bonding-cable-coil-10-foot-length-fm-approved-hand-clamps-M320075/Drum%20and%20IBC%20Tote%20Accessories,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"Static grounding clamp, medium duty",Newson Gale,Cen-Stat VESX45,alternative to the DENIOS lead,as above,as above,to find,to find,to find,JME,not requested; $162.06,,https://www.jmesales.com/newson-gale-cen-stat-x45-medium-duty-static-grounding-clamp,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"Spiral earthing cable, 16 ft, ATEX",DENIOS,M320115W,with each VESX45,as above,as above,to find,to find,to find,denios-us.com,not requested; $579,,https://denios-us.com/heavy-duty-spiral-earthing-cable-with-steel-clamp-eyelet-16-ft-extension-atex-certified-M320115/Shop,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Self-testing grounding clamp,Newson Gale,Bond-Rite REMOTE (or Bond-Rite EZ),1-2,"Proof the clamp is on, where the DHA wants it (NFPA 77)",decanting hood (and the EOS),to find,to find,to find,JME,"not requested; $1,518.84 (REMOTE) or $1,722.58 (EZ)",function test yearly,https://jmesales.com/newson-gale-bond-rite-remote-self-testing-static-grounding-clamps,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"Collector shoe, copper-graphite, 100 A",Conductix,11157,2 per Shuttle lift (2 sets); also the floor plates' scale,Bonds each Shuttle's lift (needs Kardex's consent),each Shuttle's lift,to find,to find,to find,Ace Industries,"not requested; $58.20 each; meter, relay, lamp and chain conductor $500-1,000 a Shuttle (ours)",,https://www.aceindustries.com/conductix-8-bar-collector-shoe-100a-copper-graphite-4-75-inch-l-11157/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"Carbon brushes, sprung (alternative to the shoes)",McMaster-Carr,65705K28,2 sets,as above,as above,to find,to find,to find,McMaster-Carr,not requested; $19.09 a pair,,https://www.mcmaster.com/products/carbon-brushes/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Stainless powder container,GW Kent,ST-1513,every aluminium lot (count follows the store's mix),"Conductive, covered container for aluminium (NFPA 484 12.4.1.4)","jar store, sieving cell, printer loading",to find,to find,to find,GW Kent,not requested; quote only (out of stock),alternatives with gasketed lids,https://www.gwkent.com/pharmaceutical-container-1513.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,out of stock on 2026-12-01 (powder-grounding-bonding.md); not model-checked for #331
"Metal funnel, 304 stainless",McMaster-Carr,4359T5,as needed,Conductive pouring,powder stations,to find,to find,to find,McMaster-Carr,not requested; $69.86,,https://www.mcmaster.com/products/metal-funnels/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Conductive drum liner (55 gal / 30 gal),McMaster-Carr,9772T25 / 9772T53,consumable,No insulating bag for conductive powder (NFPA 77 15.4.4),"vacuums, spills, over-bags",to find,to find,to find,McMaster-Carr,"not requested; $19.19 (55 gal), $12.73 (30 gal); a few hundred dollars a year (ours)",,https://www.mcmaster.com/products/bags/performance~conductive-1/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"Antistatic bags, pack of 25",McMaster-Carr,2053T26,consumable,as above,spill kits,to find,to find,to find,McMaster-Carr,not requested; $12.57 per 25,,https://www.mcmaster.com/static-control-bags/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"Non-sparking scoop, aluminium bronze, FM approved",McMaster-Carr,6535A3,2 (one per alloy family),"Conductive, grounded, spark-resistant scoop (NFPA 484 12.4.1.3)",the Al and Cu spill kits,to find,to find,to find,McMaster-Carr,not requested; $276.54 each,,https://www.mcmaster.com/products/nonsparking-metal-scoops/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"ESD-grade PETG filament, 1.75 mm, 1 kg",MatterHackers,MH Build PETG-ESD,about 3 kg,Printed parts that touch powder (NFPA 660 9.6.6.1.2(2)),"doser modules, riser, funnels",to find,to find,to find,MatterHackers,not requested; $37.99/kg,no resistance figure published: measure each print,https://www.matterhackers.com/store/l/black-mh-build-series-petg-esd-filament-175mm-1kg/sk/MN34V3Z2,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Ionizer for the balance,A&D,AD-1683,"1 (optional, after the DHA's area classification)",Static at 25 % RH for accurate doses,tray B,to find,to find,to find,to find,not requested; not priced (the vendor's page was blocked),,https://www.aandd.jp/products/manual/balances/hr-i.pdf,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Static-dissipative epoxy floor with grounding grid,an ESD flooring installer (to choose); Statguard (material),Statguard 46057 (material),"about 1,400 ft2 (powder side) or 3,700 ft2 (whole open floor)",Under 1e8 ohm to ground (NFPA 77 8.2.2.1); measure the bare slab first,powder zones and aisle,to find,to find,to find,"Hisco (Statguard 46057, about $2.76/ft2 a coat)","not requested; $6-15/ft2 installed (DG Floors guide, 2026): $8-21k or $22-56k",tested yearly in the dry season,https://dgfloors.com/esd-flooring-cost/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"Static-dissipative safety shoes, ASTM F2413 SD 35",Red Wing,5497,6-10 pairs (ours),Static-dissipative PPE where the MIE is under 100 mJ (NFPA 484 5.3.3.7),the zones,to find,to find,to find,redwingshoes.com,not requested; $159.99 a pair,about one pair a person a year (ours),https://www.redwingshoes.com/worx/antimatter-05497.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Heel grounder,Desco,17250,10 (ours),Visitors and occasional users,a rack at the entry,to find,to find,to find,DigiKey,not requested; $15.86 (check each or pair),,https://www.digikey.com/en/products/result?keywords=desco%2017250,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Wrist strap and footwear tester with foot plate,Desco,19282,2 at the entries (powder-grounding-bonding.md); 1 on the clean-side board (point_of_use.md): maybe the same units,Footwear and wrist straps tested before work,the entries to the powder side,to find,to find,to find,"DigiKey ($510.86); TestEquity ($510.35, snippet)",not requested; $510.86 each,,https://www.digikey.com/en/products/detail/desco/19282/5027979,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8; notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
Turnstile footwear tester (option),Botron,B88015,0-1,Stays shut on a fail,an entry,to find,to find,to find,TestEquity,"not requested; $7,125",,https://www.testequity.com/product/205ST8015-B88015,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Milliohm meter,Extech,380560,1,Bond resistance checks (NFPA 484 8.5.3),the lab's safety cabinet,to find,to find,to find,Instrumart,not requested; from $619,calibration yearly,https://instrumart.com/products/22976,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
Surface-resistance meter,SCS,"SRMETER2 (or a Desco 19784 kit with 5 lb electrodes, $825.15 at Hisco)",1,Floor and surface resistance,the lab's safety cabinet,to find,to find,to find,DigiKey,not requested; $428.35,calibration yearly,https://www.digikey.com/en/products/detail/scs/SRMETER2/5347754,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/powder-grounding-bonding.md sec. 8,unconfirmed,not model-checked for #331; safety/powder-grounding-bonding.md sec. 8 read the listing on 2026-12-01
"ESD wrist strap, 6 ft coil cord, 1 MOhm",Desco,09100,6 (9 for ten a day),The strap stays on while the coat comes off (No. 32),one per powder worker; one on each ESD stand,to find,to find,to find,TestEquity,not requested; $25.11 (search snippet),,https://www.testequity.com/product/211ST9100-09100,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Shoe covers, conductive, skid-resistant, 150 pairs",Transforming Technologies,SC1207C,150 pairs (a case),Visitors on the static-dissipative floor,visitor PPE station,to find,to find,to find,TestEquity,not requested; $113 a case,about $0.75 per visitor per entry,https://www.testequity.com/product/10069555-SC1207C,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
````

#### 331-csv-22. rows for Aerial lift rental and fall-protection training: DOZR (Genie GS-3246 class), Sunbelt, Guardian Fall Protection, Bilco, MSA

**Why:** `vertical-lab/safety/working-at-height.md` §4 "Which lift" and §7 "What it adds up to".

**Add after**

````text
"Shoe covers, conductive, skid-resistant, 150 pairs",Transforming Technologies,SC1207C,150 pairs (a case),Visitors on the static-dissipative floor,visitor PPE station,to find,to find,to find,TestEquity,not requested; $113 a case,about $0.75 per visitor per entry,https://www.testequity.com/product/10069555-SC1207C,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
````

**Insert**
````csv
"32 ft electric slab scissor lift, rented, with anti-entrapment option","Genie (GS-3246 class), via DOZR","GS-3246 (or JLG ES3246, Skyjack SJIII 4632)","1, when needed (about 2 weeks a year)","Ceiling work at 36 ft (1910.27(a), 1926.452(w), ANSI A92.22)","lift bay in receiving (6,000 ft2 and up); delivered at 3,000 ft2",to find,to find,to find,"DOZR (Provo, UT, rates for 2026-12-02 to 04)","not requested; $328-565 a day, $738-1,244 a week, $1,501-2,737 for 4 weeks; new $26,950-31,550 (Aerial Titans)","anti-entrapment option (Genie PCON, JLG SkySense, Skyjack SGLE); AGM or lithium battery",https://dozr.com/rent/scissor-lift/32-ft-electric/Provo-UT,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
"Compact electric articulating boom, rented","Genie, via DOZR",Z-33/18,"0-1, when needed",Items over machines; harness and lanyard required,delivered for the job,to find,to find,to find,"DOZR (Provo, UT)","not requested; $270-835 a day, $725-1,834 a week, $1,649-4,037 for 4 weeks",,https://dozr.com/rent/articulating-boom-lift/Provo-UT,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
Roof-hatch guardrail with self-closing gate,Bilco,Bil-Guard 2.0 (RL2-S),0-1 (only if missing),Guardrail round a hatchway (1910.28(b)(3)(v)),the roof hatch,to find,to find,to find,Big Rock Supply,"not requested; $1,675-2,060 by hatch size",,https://www.bigrocksupply.com/Bilco-RL2-S-36-in-x-30-in-Bil-Guard-2-0-Hatch-Railing-System.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
Skylight screen,Fall Protect,flat skylight screen,count on the tour,Skylights count as holes (1910.28(b)(3)(i)),roof,to find,to find,to find,store.fallprotect.com,not requested; $460 each,,https://store.fallprotect.com/products/flat-skylight-screens,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
"Hard hat, Type I Class E",MSA,V-Gard 475367,4,"Where objects can fall (1910.28(c), 1910.135)",gear cabinet,to find,to find,to find,Zoro,not requested; $26.19 each,,https://www.zoro.com/msa-full-brim-hard-hat-type-1-class-e-ratchet-4-point-gray-475367/i/G0009913,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
"Tool tethering kit, 10 lb, and a lidded parts bag",Ergodyne,Squids 3182,2 kits,ANSI/ISEA 121,gear cabinet,to find,to find,to find,Tractor Supply,not requested; $55-75 a kit,,https://www.tractorsupply.com/tsc/product/squids-3182-tool-tethering-kit-10-lb-45kg-19652-1863838,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
"Barricade kit: 8 posts with chain, 2 signs",Uline,plastic crowd control posts,1,Drop zone under the work (1910.28(c)),stored in the lift bay,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,"not requested; posts $38, chain $10 per 8 ft; about $400 with signs (ours)",,https://www.uline.com/BL_8934/Plastic-Crowd-Control,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/working-at-height.md sec. 4 and 7,unconfirmed,not model-checked for #331; safety/working-at-height.md sec. 4 and 7 read the listing on 2026-12-01
"MEWP operator training, scissor (3A) and boom (3B)",Sunbelt Rentals,"ANSI/SAIA A92.24 course, in person",3 people,Only trained persons operate a lift (1910.67(c)(2)(ii)),Sunbelt,to find,to find,to find,Sunbelt; United Rentals virtual $299 plus a hands-on check,not requested; $275 a seat,familiarization on each rented model,https://training.sunbeltrentals.com/products/mewp-boom-3b-and-scissor-3a-lift-operator-certification.aspx,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,n/a,n/a
Fall-protection training: authorized person; competent person,Guardian Fall Protection,EDU-100 authorized; EDU-120 competent,3 authorized + 1 competent,1910.30(a); Z359.2 inspections,Guardian,to find,to find,to find,guardianfall.com,"not requested; $360 a person (authorized); $1,150 (competent)",,https://guardianfall.com/training/courses/edu-100-authorized-person-1,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,n/a,n/a
````

#### 331-csv-23. rows for Gas-cylinder hardware and rental: Matheson, Saf-T-Cart, Harper, Victor, Accuform, USA Safety, Uline (mostly via Airgas)

**Why:** `vertical-lab/safety/gas-cylinders.md` §1, §2, §4 and §7.

**Add after**

````text
Fall-protection training: authorized person; competent person,Guardian Fall Protection,EDU-100 authorized; EDU-120 competent,3 authorized + 1 competent,1910.30(a); Z359.2 inspections,Guardian,to find,to find,to find,guardianfall.com,"not requested; $360 a person (authorized); $1,150 (competent)",,https://guardianfall.com/training/courses/edu-100-authorized-person-1,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/working-at-height.md sec. 4 and 7,n/a,n/a
````

**Insert**
````csv
"Automatic switchover manifold, 2 cylinders, brass",Matheson,SwitchPro,2 (argon reserve; nitrogen buffer),Lights-out runs don't stop for an empty cylinder,the gas bank; the tee at the N2 generator (with a check valve),to find,to find,to find,store.mathesongas.com,"not requested; $2,803 each",check the switch-over monthly,https://store.mathesongas.com/switchpro-automatic-switchover-system-2-cylinder-brass/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
Larger automatic switchover manifold (option),Victor,VM1000,0 (option),as above,the gas bank,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,Airgas,"not requested; up to $12,928",,https://www.airgas.com/p/VIC1132-4130,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
"Excess-flow valve, stainless",Matheson,6290,1,"Behind the shut-off where the house line enters (recommended; set above about 30 m3/h, ours)",house line entry,to find,to find,to find,store.mathesongas.com,"not requested; $1,149",test at commissioning,https://store.mathesongas.com/6290-excess-flow-valve-ss/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
"Excess-flow shut-off valve, 316 SS (alternative)",Parker,FS190SBP,alternative to the Matheson 6290,as above,as above,to find,to find,to find,Zoro,"not requested; $1,088 (search snippet)",,https://www.zoro.com/parker-excess-flow-shut-off-valve-316-ss-fs190sbp/i/G5918740/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 saw it in a search snippet on 2026-12-01
"Cylinder hand truck, one cylinder (or two)",Saf-T-Cart,750-10 (750-20 for two),1,Required if cylinders go on carts (IFC 5305.10.1),at the bank,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,Airgas,"not requested; $296.17 (750-10), $401.66 (750-20)",,https://www.airgas.com/p/STC750-10,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
Dewar dolly,Harper,8547,"1, until the ICP-MS is on house argon",Moving the dewar (IFC 5505.5.1),the ICP-MS station,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,Airgas,not requested; $283,,https://www.airgas.com/p/HRP8547,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
Two-wheel liquid-cylinder truck (option),Saf-T-Cart,LCT-12-6,0 (option to the dolly),as above,the ICP-MS station,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,Airgas,"not requested; $1,411",,https://www.airgas.com/p/STCLCT-12-6,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
"FULL / IN USE / EMPTY cylinder tags, pack",Accuform,A81MGT206CTP (card) / A81MGT206PTP (plastic),one per cylinder delivered,"CGA P-1 3.1.11, 3.3.4",every cylinder,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,Airgas,"not requested; $21.18 a pack (card), $53.40 (plastic); about $50-100 a year (ours)",,https://www.airgas.com/p/A81MGT206CTP,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
"Gas cylinder floor rack, 6 cylinders (where there's no wall)",Uline,H-9680,0 (option to the wall brackets),Cylinder restraint,the bank,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $825,,https://www.uline.com/Product/Detail/H-9680/Gas-Cylinder-Storage/Gas-Cylinder-Rack-6-Cylinder-Capacity,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
"Exhausted gas cabinet, 1 cylinder (optional)",USA Safety,1-cylinder exhaust vent gas cabinet,0 (1 only for an argon-blend forming gas),Not required: nothing toxic or pyrophoric (IFC 5003.8.6),the bank's end,to find,to find,to find,usasafety.com,"not requested; $2,695, plus its exhaust duct",,https://www.usasafety.com/1-cylinder-exhaust-vent-gas-cabinet.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 7,unconfirmed,not model-checked for #331; safety/gas-cylinders.md sec. 7 read the listing on 2026-12-01
"Point-of-use gas panel: isolation valve, regulator, gauge",to choose,panel,4 now; 6 with the EOS and the ICP-MS,Gas reaches each user by pipe,"each drop: glovebox, rePowder, MIDI, DED (EOS, ICP-MS)",to find,to find,to find,to find,not requested; about $300-800 each (ours),leak-check yearly,vertical-lab/safety/gas-cylinders.md (no link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/gas-cylinders.md sec. 7,n/a,no maker named
Cylinder rental (benchmark contract prices),Airgas (benchmarks: Maine 2024 contract; ASU),high-pressure and liquid cylinders,"8-10 cylinders, and the dewar while it stays",Rental for the bank,the bank,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,BYU Purchasing contract (to confirm),not requested; about $3 a month per high-pressure cylinder and $30 per liquid cylinder (Maine 2024); $6.25 (ASU),BYU's own cylinder contract rate,https://www.maine.gov/dafs/bbm/procurementservices/sites/maine.gov.dafs.bbm.procurementservices/files/inline-files/2024%20MA%20231005-040%20Prices.pdf,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from safety/gas-cylinders.md sec. 7,n/a,n/a
````

#### 331-csv-24. rows for Hand-wash sinks and tempered water: American Standard, Sloan, Sani-Lav, Bosch, Watts, Georgia-Pacific, Rubbermaid, Saniflo; the plumbing contractor

**Why:** `vertical-lab/safety/hand-wash-sinks.md` §4 and §8; `vertical-lab/notes/point_of_use.md` §5 (emergency water, building work) and §6.

**Add after**

````text
Cylinder rental (benchmark contract prices),Airgas (benchmarks: Maine 2024 contract; ASU),high-pressure and liquid cylinders,"8-10 cylinders, and the dewar while it stays",Rental for the bank,the bank,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,BYU Purchasing contract (to confirm),not requested; about $3 a month per high-pressure cylinder and $30 per liquid cylinder (Maine 2024); $6.25 (ASU),BYU's own cylinder contract rate,https://www.maine.gov/dafs/bbm/procurementservices/sites/maine.gov.dafs.bbm.procurementservices/files/inline-files/2024%20MA%20231005-040%20Prices.pdf,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from safety/gas-cylinders.md sec. 7,n/a,n/a
````

**Insert**
````csv
"Wall-hung lavatory basin (S1, accessible)",American Standard,Lucerne 0355.012,1 in every layout,Hand wash at the lab exit (1910.141(d)(2)); ADA 606,lab side of the everyday exit,to find,to find,to find,WebstaurantStore,not requested; $75-190 (search snippet),,https://www.webstaurantstore.com/american-standard-0355012-020-lucerne-21-1-4-x-18-1-4-white-vitreous-china-wall-mounted-lavatory-with-4-centers-and-wall-hanger/76A0355012020.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
"Sensor faucet with side mixer, 0.5 gpm (S1)",Sloan,Optima EAF-275 (3335017),1,Hands-free tap,S1,to find,to find,to find,SupplyHouse,"not requested; $820-1,010 (search snippet)",batteries every few years,https://www.supplyhouse.com/Sloan-3335017-Optima-EAF-275-Solar-Powered-Deck-Mounted-Bathroom-Faucet-w-Integrated-Side-Mixer-Polished-Chrome,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
"Wall-hung stainless sink, knee valve, 0.5 gpm, 21 x 20 in (S2, S3)",Sani-Lav,5251-0.5,"S2: 0 / 1 / 1; S3: 0-1 (3,000 / 6,000 / 10,000 ft2)",Hands and face at the powder boundary,powder room's door; receiving,to find,to find,to find,WebstaurantStore,"not requested; about $1,020 (search snippet)",,https://www.webstaurantstore.com/sani-lav-model-5251-with-flow-rate-of-0-5-gpm/484525105.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
"Hands-free hand sink, knee valve, 17 x 15 in (smaller option)",Regency,600HS17KO,option for S2/S3,as above (small for the face),as above,to find,to find,to find,WebstaurantStore,not requested; $320-390 (search snippet),,https://www.webstaurantstore.com/regency-17-x-15-hands-free-hand-sink-with-knee-operated-valve/600HS17KO.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
"Hands-free stainless wall-mount sink, 14 x 10 x 5 in deep",Global Industrial,hands-free wall mount sink,2 (point_of_use.md: powder clean side and the people's door; maybe the same sinks as S1/S2),Hand wash with a G5022 drench hose,west strip at rack W; south wall,to find,to find,to find,Global Industrial,not requested; $376 (search snippet),,https://www.globalindustrial.com/p/stainless-steel-hands-free-wall-mount-sink-14-x-10-x-5-deep,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Mini-tank electric water heater, 4 gal, 120 V, 1.44 kW",Bosch,Tronic 3000 T ES4,1 per sink,Hot or tepid water (1910.141(d)(2)(ii)),under S2/S3; beside S1,to find,to find,to find,Home Depot,not requested; $180-260 (search snippet),on a GFCI receptacle; flush yearly,https://www.homedepot.com/p/Bosch-4-Gal-Mini-Tank-Electric-Water-Heater-ES-4/206393135,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
"Thermostatic mixing valve, ASSE 1070, about 105 F",Watts,LFUSG-B,1 per sink,Scald protection (IPC 607.1.2),under the sink,to find,to find,to find,Zoro,not requested; $160-260 (search snippet),,https://zoro.com/watts-thermostatic-mixing-valve-38-lfusg-b-m3/i/G809112628,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
Touch-free soap dispenser,Purell; Advance Tabco,CS6 (Staples $55) or 7-PS-104 ($209),1 per sink,Soap (1910.141(d)(2)(iii)),beside the bowl,to find,to find,to find,Staples; WebstaurantStore,not requested; $55-209 (search snippet),refills $15-30 every 1-6 months (ours),https://www.webstaurantstore.com/advance-tabco-7-ps-104-electronic-20-oz-stainless-steel-wall-mounted-soap-dispenser/1097PS104.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
Touch-free paper towel dispenser (no air dryer),Georgia-Pacific,enMotion 59460A,1 per sink,Towels (1910.141(d)(2)(iv)); no dryer at a powder boundary,beside the sink,to find,to find,to find,Zoro,not requested; $72-150 (search snippet),rolls $5-25 a month per sink (ours),https://www.zoro.com/georgia-pacific-enmotion-automated-touchless-paper-towel-dispenser-gray-59460a/i/G0393863,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
"Step-on waste can, 18 gal",Rubbermaid,Slim Jim 1883551,1 per sink,No hand contact after washing,under the towel dispenser,to find,to find,to find,WebstaurantStore,not requested; $150-180 (search snippet),,https://www.webstaurantstore.com/rubbermaid-1883551-slim-jim-resin-beige-end-step-on-trash-can-with-rigid-plastic-liner-18-gallon/6901883551BG.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
Gray-water pump (only where the slab can't be cut),Saniflo,Saniswift 021,0-1 per sink,Sink drain lift,under or beside the sink,to find,to find,to find,SupplyHouse,"not requested; $290-350 (search snippet), plus $500-1,500 to fit (ours)",subject to the code official,https://www.supplyhouse.com/Saniflo-021-Saniswift-Residential-Water-Pump-Grey,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/hand-wash-sinks.md sec. 8,unconfirmed,not model-checked for #331; safety/hand-wash-sinks.md sec. 8 saw it in a search snippet on 2026-12-01
"Tempered-water heater for the showers, about 120 gal at 140 F, 18 kW recovery",a plumbing contractor (to choose),dedicated electric storage heater,1,One G1902's 15 minutes at a time (300 gal at 85 F),"the mechanical room, nearest the west end",to find,to find,to find,to find,"not requested; $9,000 (estimate)",480 V three-phase circuit of about 25 A,vertical-lab/notes/point_of_use.md (no link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,n/a,no maker named
"Plumbing: runs to the showers and sinks, and floor drains under the showers",a plumbing contractor (to choose),runs and drains,5 runs; 3 floor drains,"Water to each fixture; somewhere for 1,100 L to go near powder","from the mechanical room, down from the roof steel; never over powder",to find,to find,to find,to find,"not requested; runs $2,500 each ($12,500); drains $3,000 each ($9,000) (estimates); hand-wash plumbing $3,000-8,000 a sink with a slab trench, $1,000-3,000 on a wet wall (ours)",a slab we may cut; shared trenches with #452's,vertical-lab/notes/point_of_use.md (no link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5; safety/hand-wash-sinks.md sec. 8,n/a,no maker named
````

#### 331-csv-25. rows for Lab-safe fridge and break-room items: American Biotech Supply, Corepoint, Adafruit, Vissani/Whirlpool, Lyle

**Why:** `vertical-lab/safety/cold-storage-and-food.md` §2, §3 and §5.

**Add after**

````text
"Plumbing: runs to the showers and sinks, and floor drains under the showers",a plumbing contractor (to choose),runs and drains,5 runs; 3 floor drains,"Water to each fixture; somewhere for 1,100 L to go near powder","from the mechanical room, down from the roof steel; never over powder",to find,to find,to find,to find,"not requested; runs $2,500 each ($12,500); drains $3,000 each ($9,000) (estimates); hand-wash plumbing $3,000-8,000 a sink with a slab trench, $1,000-3,000 on a wet wall (ours)",a slab we may cut; shared trenches with #452's,vertical-lab/notes/point_of_use.md (no link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5; safety/hand-wash-sinks.md sec. 8,n/a,no maker named
````

**Insert**
````csv
"Lab-safe (flammable-material storage) fridge, 5 cu ft, undercounter",American Biotech Supply,ABT-FRP-04 (Premier),1,"Solder paste at 3-8 C, and whatever cold item turns up (NFPA 45)","x 200, y -9100 mm, south of the fume hood",to find,to find,to find,Global Industrial,"not requested; $2,349",alarm contacts; seismic floor brackets,https://www.globalindustrial.com/p/premier-undercounter-freestanding-flammable-storage-refrigerator-5-cu-ft-abt-frp-04,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/cold-storage-and-food.md sec. 5,unconfirmed,not model-checked for #331; safety/cold-storage-and-food.md sec. 5 read the listing on 2026-12-01
"Lab-safe fridge, 5 cu ft, undercounter (alternative)",Corepoint,White Diamond Series,alternative,as above,as above,to find,to find,to find,Global Industrial,"not requested; $2,779",,https://www.globalindustrial.com/p/white-diamond-series-undercounter-flammable-storage-refrigerator-5-cu-ft,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/cold-storage-and-food.md sec. 5,unconfirmed,not model-checked for #331; safety/cold-storage-and-food.md sec. 5 read the listing on 2026-12-01
"Explosion-proof fridge, 14 cu ft (not needed)",American Biotech Supply,ABT-HC-ERP-14,0,Only inside a classified location; none rated for Class II Group E,-,to find,to find,to find,Zoro,"not requested; $4,528 plus a $245 surcharge",,https://www.zoro.com/american-biotech-supply-refrigerator-explosion-proof-application-abt-hc-erp-14/i/G802485835/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/cold-storage-and-food.md sec. 5,unconfirmed,not model-checked for #331; safety/cold-storage-and-food.md sec. 5 read the listing on 2026-12-01
Fridge temperature alarm: Pico W and DS18B20 probe,Adafruit,5526 and 381,1,Alarm above 8 C for an hour over the lab's MQTT (ours),"outside the fridge, probe through its port",to find,to find,to find,adafruit.com,not requested; under $20 (or $0 with built-in contacts),,https://www.adafruit.com/product/5526,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/cold-storage-and-food.md sec. 5,unconfirmed,not model-checked for #331; safety/cold-storage-and-food.md sec. 5 read the listing on 2026-12-01
"Break-room fridge, top freezer, about 18 cu ft",Vissani; Whirlpool,MDTF18WH ($449) or WRT318FZDW ($808),1,Food outside the lab zone (1910.141(g)(4)),break room,to find,to find,to find,Home Depot,not requested; $449-808,,https://www.homedepot.com/p/Whirlpool-18-2-cu-ft-Top-Freezer-Refrigerator-in-White-WRT318FZDW/205730499,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/cold-storage-and-food.md sec. 5,unconfirmed,not model-checked for #331; safety/cold-storage-and-food.md sec. 5 read the listing on 2026-12-01
"Sign: NOTICE No eating or drinking in this area, 14 x 10 in aluminium",Lyle; National Marker,LCU5-0166-NA (Zoro $10.49) or N306AB (Staples $26.79),"1-2 (3,000 ft2); 2-3 (6,000-10,000 ft2)","Posts the rule of 1910.141(g)(2), (g)(4)",beside each person door into the lab zone,to find,to find,to find,Zoro; Staples,not requested; $10.49-26.79 each,,https://www.zoro.com/lyle-notice-no-eating-or-drinking-in-this-area-14-in-w-x-10-in-h-aluminum-lcu5-0166-na14x10-lcu5-0166-na14x10/i/G9176636/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/cold-storage-and-food.md sec. 5,unconfirmed,not model-checked for #331; safety/cold-storage-and-food.md sec. 5 read the listing on 2026-12-01
````

#### 331-csv-26. rows for Egress, fire alarm, e-stops and emergency information: Lithonia, Bodine, Fire-Lite, Knox, Viking, AlarmRelay, Accuform, Schneider, Banner

**Why:** `vertical-lab/safety/egress-and-emergency-info.md` §4-§7 and §10; `vertical-lab/notes/point_of_use.md` §2.3, §2.4 and §5; `vertical-lab/safety/visitors.md` §7-§8.

**Add after**

````text
"Sign: NOTICE No eating or drinking in this area, 14 x 10 in aluminium",Lyle; National Marker,LCU5-0166-NA (Zoro $10.49) or N306AB (Staples $26.79),"1-2 (3,000 ft2); 2-3 (6,000-10,000 ft2)","Posts the rule of 1910.141(g)(2), (g)(4)",beside each person door into the lab zone,to find,to find,to find,Zoro; Staples,not requested; $10.49-26.79 each,,https://www.zoro.com/lyle-notice-no-eating-or-drinking-in-this-area-14-in-w-x-10-in-h-aluminum-lcu5-0166-na14x10-lcu5-0166-na14x10/i/G9176636/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/cold-storage-and-food.md sec. 5,unconfirmed,not model-checked for #331; safety/cold-storage-and-food.md sec. 5 read the listing on 2026-12-01
````

**Insert**
````csv
"Exit sign and emergency light, combined (and directional exit signs)",Lithonia Lighting,LHQM LED,"2 / 2 / 3 combined, plus 2 / 4 / 6 directional","Exit signs and 90 min egress light (IBC 1013.1, 1008.3)","over each exit; north corridor, south floor, room doors",to find,to find,to find,Home Depot,not requested; $108-256 each (search snippet),"self-testing units, or 30 s monthly and 90 min yearly tests",https://www.homedepot.com/p/Lithonia-Lighting-Contractor-Select-LHQM-120-Volt-277-Volt-Integrated-LED-White-Exit-Emergency-Combo-High-Output-with-9-6-Volt-Battery-LHQM-LED-R-HO-M6/205527663,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 saw it in a search snippet on 2026-12-01
Emergency LED driver for the high bays,Bodine,BSL20,"4 / 8 / 13 (about a third of the fixtures, ours)",1 fc average for 90 min (IBC 1008.3),"over the aisle, north corridor, south floor",to find,to find,to find,Zoro; 1000Bulbs,not requested; $212-375 each (search snippet),,https://www.zoro.com/bodine-led-emergency-driver-galvanized-stl-20-w-bsl20b2uek55c1i1/i/G510988710/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 saw it in a search snippet on 2026-12-01
"Battery wall pack, 15 W LED, 90 min",Beyond LED Technology,15 W mini wall pack,2 / 2 / 3,Exterior landings (IBC 1008.3),"over each exit, outside",to find,to find,to find,Home Depot,not requested; about $93 (search snippet),,https://www.homedepot.com/p/BEYOND-LED-TECHNOLOGY-Lead-15-Watt-LED-Bronze-Mini-Wall-Pack-Light-156205/327229397,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 saw it in a search snippet on 2026-12-01
Manual pull station,Fire-Lite (Honeywell),BG-12 (addressable about $95-146),"2 / 2 / 3, plus 0 / 1 / 2 at the powder-room doors",Recommended; within 5 ft of each exit (IFC 907.4.2),"inside each exit, latch side",to find,to find,to find,FireAlarm.com,not requested; $35-48 (search snippet),,https://firealarm.com/series/bg-12-series-non-coded-manual-pull-stations/?add-to-cart=30553,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 saw it in a search snippet on 2026-12-01
Fire-alarm relay module,Fire-Lite (Honeywell),CRF-300,6 / 6 / 7,"Robots, Shuttles, gas and atomizer, lighting, dashboard on alarm (IFC 3209)",within about 3 ft of each controlled cabinet,to find,to find,to find,FireAlarm.com,not requested; $52-97 each (search snippet),the contractor picks the current equivalent,https://firealarm.com/product/fire-lite-crf-300/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,discontinued,Honeywell lists the CRF-300 as discontinued (egress-and-emergency-info.md sec. 10); successor not named
"Fire-alarm work: panel, horns and strobes, wiring, programming",a fire-alarm contractor (to choose),system,1,Required where a system is required; otherwise for the devices above,whole building,to find,to find,to find,to find,"not requested; $1-7/ft2 (Safe and Sound, 2026): $3,000-21,000 / $6,000-42,000 / $10,000-70,000; yearly inspection $200-1,000",extend the shell's panel (the low end),https://getsafeandsound.com/blog/commercial-fire-alarm-system-installation-cost/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,n/a,no maker named
Supervising-station monitoring,AlarmRelay,commercial monitoring,1,Required for a required system (IFC 907.6.6),-,to find,to find,to find,alarmrelay.com,not requested; from $29.95 a month ($25-110),,https://alarmrelay.com/monitoring/commercial/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,n/a,n/a
Key box for the fire department,Knox,3200,1,Fire marshal may require (IFC 506.1),outside the main entrance,to find,to find,to find,ordered through the fire department,not requested; about $308-354 (an undated order form),,https://crfr.com/_files/ugd/663325_244ccf264be64eba9afe03f562ed2bba.pdf,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 read the listing on 2026-12-01
"Emergency phone, E911 (hotline wall phone)",Viking Electronics,"K-1900W-2 (or a plain corded red phone, about $40)",1 / 2 / 2,Direct 911 with location (47 CFR 9.16),inside the main entrance; control room,to find,to find,to find,Nassau National Cable,not requested; about $198; a line about $20-40 a month (ours),test call quarterly,https://nassaunationalcable.com/products/red-hot-line-wall-phone-vik-k-1900w-2,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 read the listing on 2026-12-01
"NFPA 704 placard, 15 in",Accuform,ZFD515PA aluminium (Zoro $89); AZFD515XT plastic (Pollard Water $91.69),2 / 4 / 5 (egress); 3 (point_of_use.md): probably the same placards,IFC 5003.5; the W for water-reactive powder,entrances; powder and plant rooms,to find,to find,to find,Zoro; Pollard Water; SafetySign (custom from about $163),not requested; $89-91.69 each,the ratings come from the fire marshal or EHS,https://www.zoro.com/accuform-nfpa-safety-placard-15-in-diamond-15-in-zfd515pa/i/G711744504/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10; notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Evacuation map holder, 11 x 17 in",Accuform (Zoro Select),DTA241,2 / 6 / 8,OSHA 1910.38 plan; ISO 23601,every exit and interior room door,to find,to find,to find,Zoro,not requested; $82-110 each; maps in-house or about $50 freelance,,https://www.zoro.com/zoro-select-evacuation-map-holder-11-in-x-17-in-dta241/i/G7947484/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 read the listing on 2026-12-01
"Door card holder, 5 x 13 in, pack of 10",HD Supply,law and rate card holder P757122,2 / 4 / 5 holders,Door cards (contacts and hazards),every entrance; powder and plant rooms,to find,to find,to find,HD Supply,not requested; $65.99 for 10,,https://hdsupplysolutions.com/p/law-and-rate-card-holder-plastic-5-x-13-in-package-of-10-p757122,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 read the listing on 2026-12-01
"Evacuation assembly point sign, 12 x 18 in aluminium",Uline,S-23490A,2,Accounting for everyone (1910.38(c)(4)),"outside, 100 ft or more out",customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $28-32; a post about $30-60 (ours),,https://www.uline.com/Product/Detail/S-23490A/Workplace-Signs/Evacuation-Assembly-Point-Sign-Aluminum,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 read the listing on 2026-12-01
"Exit and floor cameras, private, infrared, PoE",Hanwha; Reolink,"QNE-8011R ($389) or RLC-520A ($60, off federal money)",4 / 4 / 6,Look before anyone walks in (zoning-and-safety.md),"both aisle ends, north corridor, south floor",to find,to find,to find,see notes/security_cameras.md,not requested; $60-389 each,,vertical-lab/notes/security_cameras.md (no link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/egress-and-emergency-info.md sec. 10,unconfirmed,not model-checked for #331; safety/egress-and-emergency-info.md sec. 10 read the listing on 2026-12-01
"Emergency-stop station, 40 mm mushroom, turn to release, 2 NC",Schneider Electric,XALK178FH7,5,One e-stop network across the floor (zoning-and-safety.md),door; west end; east end; behind the Shuttles; hood's east side,to find,to find,to find,Standard Electric Supply,"not requested; $108.13 each; the network (safety relay, cable, wiring) $2,750 (estimate)",,https://www.standardelectricsupply.com/2272000-Schneider-Electric-XALK178FH7,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Tour beacon, red and green, with a key switch",Banner Engineering,TL50GRQ,1,Shows the lab's state to visitors (ours),over the bay's door,to find,to find,to find,Steiner Electric,not requested; $106; about $250 with a switch and wiring (ours),24 V DC,https://steinerelectric.com/Catalog/SignalingAlarms-And-Security/Stack-Lights-And-Accessories/Assembled-Stack-Lights/Banner-Engineering-TL50GRQ-TL50-Indicator-Tower-Light24-VAC-18-30-VDC50-mm-DiaSurface-MountGreen-Red-Lens-495277,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
Blue pedestrian-warning spot light,Global Industrial (Best Value),LED forklift pedestrian safety light,3,Warns someone stepping into a MiR250's path,each MiR250's top module,to find,to find,to find,Global Industrial,not requested; $83.95 each,input range against the MiR's 48 V (listing says 10-80 and 10-48 V),https://www.globalindustrial.com/p/best-value-led-forkli-pedestrian-safety-warning-light,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
AMR CROSSING floor sign; CAUTION AGVs AT WORK sign,Creative Safety Supply,diamond floor sign; ANSI wall sign,2 + 2,MiR's hazard-zone marking,each end of the crossing; the door and the west end,to find,to find,to find,creativesafetysupply.com,not requested; $18.50 and $18.99 each,,https://www.creativesafetysupply.com/amr-crossing-yellow-with-icon-diamond-floor-sign/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
````

#### 331-csv-27. rows for First aid, burn care, AED and hot-work blankets: Water-Jel, First Aid Only, ZOLL, Uline, Tillman, Auburn, Sheffield Pottery

**Why:** `vertical-lab/safety/fire-blanket-burn-kit.md` §3, §5 and §7; `vertical-lab/notes/point_of_use.md` §2.2 and §5; `vertical-lab/safety/sharps-broken-glass.md` "The bill".

**Add after**

````text
AMR CROSSING floor sign; CAUTION AGVs AT WORK sign,Creative Safety Supply,diamond floor sign; ANSI wall sign,2 + 2,MiR's hazard-zone marking,each end of the crossing; the door and the west end,to find,to find,to find,creativesafetysupply.com,not requested; $18.50 and $18.99 each,,https://www.creativesafetysupply.com/amr-crossing-yellow-with-icon-diamond-floor-sign/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
````

**Insert**
````csv
"Fire blanket, wool, about 66 x 90 in, quick-release pouch",Uline,S-18904,4 (6 with the EOS and Meltio cell),"A person whose clothing is on fire, at the hot stations (recommended; point_of_use.md sec. 2.5 said none: settle it)",each hot station's Class D post; a new post at the Meltio cell,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $110 each ($440; $660),replace after use or at 5 years,https://www.uline.com/Product/Detail/S-18904/Fire-Protection/Fire-Blanket,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
"Hydrogel burn kit, small (9 piece)",Water-Jel (Medi-First),86401,4 (6),Gel dressings at the hot stations,the same posts,to find,to find,to find,WebstaurantStore,not requested; $116.49 each ($466; $699),dressings expire 5 years from manufacture,https://www.webstaurantstore.com/medi-first-water-jel-small-9-piece-soft-sided-burn-kit/57786401.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
"Burn station cabinet, industrial",First Aid Supplies Online,20 IND 01,1,Burn dressings beside the hand spray,beside the burn-cooling hand spray,to find,to find,to find,firstaidsuppliesonline.com,not requested; $253.93,,https://firstaidsuppliesonline.com/first-aid-products/burn-treatment/emergency-burn-kits/industrial-emergency-burn-care-kit/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
"Hydrogel burn kit, large (13 piece, 36 x 30 in wrap)",Water-Jel (Medi-First),86601,1,Large burns at the cooling point,the burn station,to find,to find,to find,WebstaurantStore,not requested; $236.49,,https://www.webstaurantstore.com/medi-first-water-jel-large-13-piece-burn-kit/57786601.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
"First-aid cabinet, ANSI Z308.1 Class B, 75 person",First Aid Only,91338,1,OSHA 1910.151(b),at the burn station,to find,to find,to find,WebstaurantStore,not requested; $186.99,Z308.1-2026 takes effect 2027-03-15,https://www.webstaurantstore.com/first-aid-only-91338-75-person-2-shelf-class-b-first-aid-cabinet/86691338.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
"First-aid cabinet, ANSI Z308.1 Class B, 50 person, with medications",First Aid Only,91376 (SmartCompliance),2,OSHA 1910.151(b),the door's board; the powder area's clean-side board,to find,to find,to find,Global Industrial,not requested; $365.95 each,may overlap with the 91338 at the burn station,https://www.globalindustrial.com/p/fao-smartcompliance-large-metal-first-aid-cabinet-w-medications-ansi-b,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"First-aid kit, ANSI 2021 Class B, 25-50 people",First Voice,ANSI-2021 Class B,combined with #452 and #463,Laceration supplies (1910.151(b)),by the lab door; machining cell,to find,to find,to find,Zoro,not requested; $88,,https://www.zoro.com/first-voice-2021-ansi-standard-first-aid-kit-25-50-people-ansi-2021-class-b/i/G022631050/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/sharps-broken-glass.md (The bill),unconfirmed,not model-checked for #331; safety/sharps-broken-glass.md (The bill) read the listing on 2026-12-01
"Burn kit, single use",Uline,H-4172,1,"Crucible hour, furnace and quench",powder area's clean-side board,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $56,,https://www.uline.com/Product/Detail/H-4172/First-Aid/Uline-Burn-Kit-Single-Use,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"AED, fully automatic",ZOLL,AED Plus (8000-004007-01),1,Response within 3-5 minutes (OSHA 3185); Utah 53-2d-803,the door's board,to find,to find,to find,Quill,"not requested; $2,583.99",batteries and pads by date; report the location to dispatch within 14 days,https://www.quill.com/zoll-aed-plus-fully-automatic-defibrillator-8000-004007-01/cbs/55477662.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
AED wall cabinet with door alarm and strobe,ZOLL,AED Plus standard metal wall cabinet with red strobe,1,AED storage,the door's board,to find,to find,to find,Northern Safety,not requested; $476.20,,https://www.northernsafety.com/Product/285753/ZOLL-AED-PlusStandard-Metal-Wall-Cabinet-with-Red-Strobe-Light,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
AED 3-way projecting sign,Uline,S-21990,1,Finds the AED,over the cabinet,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $28,,https://www.uline.com/Product/Detail/S-21990/Warehouse-Signs/Projecting-Sign-AED-3-Way,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Welding blanket, FM 4950, 6 x 8 ft silica",Tillman,594B68,4,Hot work that can't move combustibles 35 ft (1910.252(a)(2)(vii); NFPA 51B),workshop or plant room,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,Airgas,not requested; $101.83 each,inspect before each use,https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL594B68,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
"Welding pad, amorphous silica, under the work",Auburn,AS3600,1,Pad class (FM 4950),workshop or plant room,to find,to find,to find,usmadesupply.com,not requested; $114,,https://usmadesupply.com/safety/hot-work-protection/usms-marketplace/products/welding-pad-36-oz-amorphous-silica-with-grommets,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
"Welding screen, FM 4950, 6 x 8 ft with frame",Tillman,6031068,2,"Curtain class, vertical only",workshop or plant room,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,Airgas,not requested; $175.87 each ($352),,https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL6031068,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
"Super-duty firebrick, 4-pack (landing plates)",Sheffield Pottery,super duty fire brick straights 2.5 in,"3 plates (5 with the scale-up), 4 bricks each",Dry landing for hot parts; never bare concrete under molten metal,"rePowder, Aconity, DED (EOS, Meltio)",to find,to find,to find,sheffield-pottery.com,"not requested; $70.03 per 4 delivered; tray and stand about $150 (ours): about $660 ($1,100)",,https://sheffield-pottery.com/products/super-duty-fire-brick-straights-2-5-4-pack-lvsdfs,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
Gel-soaked fire blanket (not at powder stations),Water-Jel,Fire Blanket Plus,0 (Meltio cell or workshop at most),Puts water on the scene: never at a powder station,-,to find,to find,to find,Darley,not requested; $199.95,,https://shop.darley.com/product/waterjel-fire-blanket/01t2E00000QZci5QAD,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
````

#### 331-csv-28. rows for Spill, sharps, PPE, gowning, visitor and sign supplies: Uline, Zoro, Flinn, New Pig, Ansul, Ampco, Uvex, Ansell, Portwest and others

**Why:** `vertical-lab/notes/point_of_use.md` §2.2, §2.4 and §5; `vertical-lab/safety/sharps-broken-glass.md` §2-§4 and "The bill"; `vertical-lab/safety/visitors.md` §4 and §8; `vertical-lab/safety/respiratory-protection.md` §6; `vertical-lab/safety/exposure-monitoring.md` §7.

**Add after**

````text
Gel-soaked fire blanket (not at powder stations),Water-Jel,Fire Blanket Plus,0 (Meltio cell or workshop at most),Puts water on the scene: never at a powder station,-,to find,to find,to find,Darley,not requested; $199.95,,https://shop.darley.com/product/waterjel-fire-blanket/01t2E00000QZci5QAD,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,unconfirmed,not model-checked for #331; safety/fire-blanket-burn-kit.md sec. 7 read the listing on 2026-12-01
````

**Insert**
````csv
"Chemical spill kit, 20 gal drum, HazMat",New Pig,KIT311,1,Spill response at the waste station,behind the fume hood,to find,to find,to find,Zoro,not requested; $419.99 (search snippet),,https://zoro.com/pig-pig-spill-kit-chemhazmat-white-kit311/i/G7875393,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Acid, caustic and solvent neutralizers",Ansul,Spill-X 78774,1,"Weck's (NaOH, KMnO4), acid waste, IPA",with the chemical kit,to find,to find,to find,Spill911,not requested; $812.15,,https://spill911.com/products/ansul-78774,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Metal-powder spill kit: non-sparking scoop and dustpan, brush, lidded steel can",Ampco Safety Tools,"S-43 scoop, D-50 dustpan",2,Non-sparking tools for powder spills (AA F-1),by the north-west ESD stand; west of the EOS,to find,to find,to find,Zoro,not requested; about $430 a kit (search snippet),,https://zoro.com/ampco-safety-tools-handsugar-scoop-3-x-8-nonsparking-s-43/i/G3183722,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Dry-sand bin: 20 gal galvanized can, two 50 lb bags of kiln-dried sand, aluminium-bronze shovel",Ampco Safety Tools; Behrens; Quikrete,S-81FG shovel ($311.99); Behrens 1211 can ($37.99); sand $9.99 a bag,4,Covered dry sand with non-sparking shovels (AA F-1),behind the powder point; west of the EOS; behind the MIDI; west of the machining cell,to find,to find,to find,Zoro; Tractor Supply,"not requested; about $370 a bin, $1,480 (search snippet)",,https://zoro.com/ampco-safety-tools-standard-step-round-point-shovel-aluminum-blade-45-14-in-l-yellow-fiberglass-handle-s-81fg/i/G2709567,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Antistatic poly bags, 12 x 12 in, 4 mil, 1,000",Uline,S-6597,1 carton (shared by the powder kits),Powder spill bags,the powder kits,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $189,,https://www.uline.com/Product/Detail/S-6597/Anti-Static-Poly-Bags/12-x-12-4-Mil-Anti-Static-Poly-Bags,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Universal spill kit, 20 gal drum (oil and coolant)",Uline,S-18303,1,The lathe's way oil and coolant,west of the machining cell,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $230,,https://www.uline.com/Product/Detail/S-18303/Universal-Spill-Kits/Universal-Drum-Spill-Kit-20-Gallon,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Broken Glass box, lined, floor model",Flinn Scientific,AP8830,"1 (2 from 6,000 ft2)",BYU: broken glass in a box marked Broken Glass,east of the fume hood; receiving,to find,to find,to find,flinnsci.com,not requested; $79-85,,https://www.flinnsci.com/glass-disposal-container-floor-model/ap8830,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/sharps-broken-glass.md (The bill),unconfirmed,not model-checked for #331; safety/sharps-broken-glass.md (The bill) read the listing on 2026-12-01
"Broken Glass box, benchtop (also the tip box)",Flinn Scientific,AP8829,2 (packaging; the tip box by the hood),as above,packaging; east of the fume hood,to find,to find,to find,flinnsci.com; Scienceware 6 for $79 (School Specialty),not requested; $59-65,,https://www.flinnsci.com/glass-disposal-container-benchtop-model/ap8829/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/sharps-broken-glass.md (The bill),unconfirmed,not model-checked for #331; safety/sharps-broken-glass.md (The bill) read the listing on 2026-12-01
Blade disposal container (blade bank); 1 qt sharps containers,Uline,H-839 ($16); S-18775 ($19); S-15307 ($42 for 10),"2 (4 from 6,000 ft2)",Sharps in a sharps container; RMS sets the route,fume hood; packaging; receiving; machining cell,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $16-19 each,,https://www.uline.com/Product/Detail/H-839/Utility-Knives-and-Cutters/Blade-Disposal-Container,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/sharps-broken-glass.md (The bill),unconfirmed,not model-checked for #331; safety/sharps-broken-glass.md (The bill) read the listing on 2026-12-01
"Unlined steel can with lid, 1 gal (glass with powder)",Uline,S-7342,"8 (2 standing, 2 in each of 3 kits) and a carton","Glass with powder, lid set on, not hammered",powder point; the dropped-vial kits,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $156 for 34 (about $4.60 each),,https://uline.com/product/detail/S-7342,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/sharps-broken-glass.md (The bill),unconfirmed,not model-checked for #331; safety/sharps-broken-glass.md (The bill) read the listing on 2026-12-01
"Unlined steel can with lid, 1 qt",Uline,S-7343,"3 (glovebox, depowdering box, used inserts)",Glass inside the enclosures; used inserts,floor glovebox; MIDI depowdering box; machining cell,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; a few dollars each,,https://www.uline.com/Product/Detail/S-7343/Hazardous-Materials-Packaging/Unlined-Metal-Paint-Can-with-Lid-1-Quart,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/sharps-broken-glass.md (The bill),unconfirmed,not model-checked for #331; safety/sharps-broken-glass.md (The bill) read the listing on 2026-12-01
"Steel pail with lid, 5 gal (chip bins)",Uline,S-7344,4 (sold by 5),Lidded steel chip bin per metal plus a spare,machining cell,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $24 each,,https://www.uline.com/Product/Detail/S-7344/Hazardous-Materials-Packaging/Steel-Pail-with-Lid-5-Gallon,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/sharps-broken-glass.md (The bill),unconfirmed,not model-checked for #331; safety/sharps-broken-glass.md (The bill) read the listing on 2026-12-01
"Cut-resistant gloves, ANSI/ISEA 105 A4, pair",BDG; Ansell,BDG 99-1-9778 ($11.69); Ansell 97-505 ($28.55); Ansell HyFlex 11-738 ($13.39),4 pairs per kit and a box of 12 at packaging (sharps); 6 pairs on the machining board (point_of_use),Cuts (1910.138(a)),kits; packaging; machining; receiving,to find,to find,to find,Zoro,not requested; $11.69-28.55 a pair (search snippet),about a pair a month per person handling chips or blades,https://www.zoro.com/bdg-cut-resistant-coated-gloves-cut-level-a4-nitrile-sandy-s-1-pr-99-1-9778-7-k/i/G201843748/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/sharps-broken-glass.md (The bill); notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; safety/sharps-broken-glass.md (The bill); notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
Chip hooks,Penn Tool Co,CP450 / CP660,2,"No compressed air, no hands (1910.242(b))",machining cell,to find,to find,to find,penntoolco.com,not requested; $30-45,,https://penntoolco.com/precise-chip-removal-tools,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/sharps-broken-glass.md (The bill),unconfirmed,not model-checked for #331; safety/sharps-broken-glass.md (The bill) read the listing on 2026-12-01
Two-bottle personal eyewash station (saline),"to choose (Uline, Grainger and others)",two-bottle station,1,First flush at either Shuttle opening (supplemental only),"Shuttle 1's east side, 1.1-1.5 m up",to find,to find,to find,not checked,not requested; about $100 (estimate),bottles replaced by date,vertical-lab/notes/point_of_use.md (no link),2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,n/a,no maker named
"Eyewash inspection tags, pack of 25",Uline,eyewash station inspection tags,1,Weekly activation record (Z358.1),one per unit,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $44,,https://www.uline.com/BL_1411/Eyewash-Station-Inspection-Tags,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"EMERGENCY SHOWER / EYE WASH sign, aluminium, 10 x 14 in",Accuform,MFSD550VA,3,Z358.1 'a highly visible sign',over each sink and the bottles,(none),866-935-3370; Airgas Store SLC (801) 288-5010,https://locations.airgas.com/ut/saltlakecity/,Airgas,not requested; $31.61 (search snippet),,https://www.airgas.com/product/Safety-Products/Area-Protection/Safety-Signs/p/A81MFSD550VA,2026-12-01,no,verified,as section 11 (verified https://locations.airgas.com/ut/saltlakecity/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Safety tape, 3 in x 100 ft, yellow/black (and white for the crossing)",Mighty Line (via Uline),S-21259Y~B,5 yellow/black + 1 white,1 m round each of the 13 docking positions (MiR user guide 10.7); the crossing,13 docks; across the aisle,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $153 a roll (white not checked),,https://www.uline.com/Product/Detail/S-21259Y~B/Mighty-Line-Deluxe-Safety-Tape/Mighty-Line-Deluxe-Safety-Tape-3-x-100-Yellow-Black,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"SAFETY GLASSES REQUIRED sign, aluminium",Uline,S-9962A,"3 (point_of_use.md), plus some of visitors.md's 9 signs",OSHA 1910.133; tells visitors,door; west board; machining board,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $32 each,,https://www.uline.com/Product/Detail/S-9962A/Workplace-Signs/Safety-Glasses-Required-Sign-Aluminum,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5; safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5; safety/visitors.md sec. 8 read the listing on 2026-12-01
ESD / powder area sign (custom wording); DO NOT USE WATER ON FIRES sign,ComplianceSigns; MySafetySign,custom ESD sign (about $30); S-1659 ($19.67),4 + 4,"The SDS: antistatic garments, no water, no compressed air",each ESD stand; each powder area's way in,to find,to find,to find,compliancesigns.com; mysafetysign.com,not requested; about $30 and $19.67 each,,https://www.mysafetysign.com/safety-signs/do-not-use-water-on-fires-sign/saf-sku-s-1659,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
Laser service kit: 2 DANGER Class 4 signs and a lighted LASER IN USE sign,Phillips Safety,LED laser warning sign kit,1,ANSI Z136.1 during service with interlocks defeated,kept by the LSO,to find,to find,to find,phillips-safety.com; SafetySign.com,not requested; $239,,https://phillips-safety.com/shop/laser/laser-safety-signs/laser-in-use-led-laser-warning-sign/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Laser safety eyewear, OD 9+ 950-1000 nm, OD 10+ 1000-1550 nm",Phillips Safety,KG5+ 9014,2,Service with the beam reachable (ANSI Z136.1),kept by the LSO,to find,to find,to find,phillips-safety.com,not requested; $290 each,,https://phillips-safety.com/shop/laser/laser-safety-glasses/kg5-glass-filters/kg5-laser-safety-glasses-9014-2/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
Wall coat rack with shelf (10 coats),Uline,H-2515S,2,Where lab coats go on and come off,the door's board; the west board,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $190 each,,https://www.uline.com/Product/Detail/H-2515S/Clothing-Racks-and-Accessories/Wall-Mounted-Coat-Rack-24,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Safety glasses dispenser, 14 pairs; triple glove-box dispenser",Uline,H-4157 ($88); H-1648 ($51),3 + 4,PPE at each way in,door; west board; machining board; fume hood,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $88 and $51 each,,https://www.uline.com/Product/Detail/H-4157/Safety-Glasses/Safety-Glasses-Dispenser-14-x-6-1-2-x-8,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Safety glasses Z87+, box of 10",Uvex (Honeywell),Genesis S3200,3 boxes (4 for ten a day),Eye protection everywhere on the floor (1910.133),the dispensers,to find,to find,to find,PK Safety,not requested; $136 a box (search snippet),,https://pksafety.com/products/uvex-genesis-lightweight-comfort-safety-glasses-s320-10-box,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
Over-the-glasses visitor specs,Uvex (Honeywell),Ultra-spec 2001 OTG,6,Visitors who wear glasses (1910.133(a)(3)),the door's dispenser,to find,to find,to find,Fullsource,not requested; $9.49 each (search snippet),,https://www.fullsource.com/uvex-ultra-spec-safety-glasses,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Indirect-vent splash goggles, Z87.1 D3",Uvex (Honeywell),Stealth S3960HS,4,Pouring or swapping corrosives,two at the fume hood; two with tray A's acid vials,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline S-18416,not requested; $23 each,,https://www.uline.com/Product/Detail/S-18416/Safety-Glasses/Uvex-Stealth-Safety-Goggles,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Face shield with headgear, Z87.1+",Uvex (Honeywell),Bionic S8510,2,Over goggles for splashes and hot work,the fume hood; the clean-side board,to find,to find,to find,Zoro,not requested; $35.59 each (search snippet),,https://zoro.com/honeywell-uvex-bionic-face-shield-matte-black-frame-clear-lens-s8510/i/G111418043,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Long-cuff chemical gloves, 13 in nitrile, 12 pairs",Ansell,Sol-Vex 37-175,1 pack,Chemical burns (1910.138),the fume hood,to find,to find,to find,Global Industrial,not requested; $33,,https://www.globalindustrial.com/p/117275-9-sol-vex-unsupported-nitrile-line-37-175-9,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Nitrile exam gloves, 4 mil, box of 100",Uline,exam-grade nitrile,50 boxes a year (300 for ten a day),1910.138; about 10 pairs a person-day,the four glove dispensers,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $17 a box ($850),,https://www.uline.com/BL_1019/Uline-Exam-Grade-Nitrile-Gloves,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Heat-resistant gloves, 14 in ZetexPlus",Chicago Protective Apparel,234-ZP,2 pairs,"Crucible hour, furnace and quench (1910.138)",the clean-side board,to find,to find,to find,Zoro,not requested; $79.99 a pair (search snippet),,https://zoro.com/chicago-protective-apparel-heat-resistant-gloves-zetexplus-tan-pr-234-zp/i/G6429814,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Cryogen set: mid-arm cryo gloves, cryo apron, cryo face shield",Tempshield,"cryo gloves, apron, face shield",1,"Filling or pouring liquid N2 or argon (1910.132, 1910.138)",with the glovebox's N2 dewar,to find,to find,to find,Thermo Fisher; CP Lab Safety,not requested; $632 for the set,a second set with the ICP-MS station's argon dewar,https://www.thermofisher.com/order/catalog/product/189440,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Aluminized set for molten metal: 30 in jacket, gloves, hood with gold window",Tillman; National Safety Apparel,"Tillman 8230 jacket, Tillman 993 gloves, NSA H58NLHG hood",1,Abnormal events only: reaching a hot crucible after a fault,"by the rePowder, on the clean-side board",to find,to find,to find,Zoro; Cyberweld; PK Safety,not requested; $858 for the set (search snippet),,https://www.zoro.com/tillman-2x-30in-ack-jkt-82302x/i/G3231831/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Antistatic and flame-resistant coverall (EN 1149-5, ASTM F1506)",Portwest,UFR21,8 (14 for ten a day),"Powder work, pending the hazard assessment (NFPA 660 8.3.2)",two a powder worker; a spare on each ESD stand,to find,to find,to find,Zoro,not requested; $107 each (search snippet),the lab's three Portwest AS10 coats are antistatic but not FR,https://www.zoro.com/portwest-fr-antistatic-coverall-l-99-cotton-1-carbon-fiber-7-oz-fabric-weight-navy-large-ufr21/i/G401932372,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
"Tacky mats, 36 x 45 in, 60-sheet carton",Uline,H-1239,12 cartons a year (17 for ten a day),"Powder left on the mat, not carried out (No. 32)",each powder area's way out,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,"not requested; $89 a carton ($1,068)",,https://www.uline.com/BL_1762/Clean-Mats,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
Static-dissipative glove bin with lid,Uline; Multicomp Pro,Uline H-5847 (no lid); Multicomp Pro 20 L (lid),4,Dirty gloves don't cross the line (No. 32),on each ESD stand,to find,to find,to find,Uline; Multicomp Pro,not requested; about $80 each (estimate),,https://www.uline.com/BL_1537/ESD-Safe-Trash-Can,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Branded lab coat, embroidered",Genius Lab Gear,Louis,3 (7 for ten a day),The general coat outside the powder areas,the door's rack,to find,to find,to find,geniuslabgear.com,not requested; $87.95 each,one is already bought (No. 32),https://geniuslabgear.com/collections/lab-coats,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Disposable visitor lab coats, polypropylene, box of 25",Uline,S-10483,1 box,Visitors at the people's door (visitors.md prefers reusable coats: settle it),the door's rack,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $39 (search snippet),,https://uline.com/Product/Detail/S-10483L/Disposable-Clothing/Uline-Economy-Lab-Coat-with-1-Pocket-Snap-Front-Large,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 saw it in a search snippet on 2026-12-01
Earplug dispenser and a 500-pair refill; 2 earmuffs,Howard Leight (Honeywell); 3M Peltor,LS-500 dispenser; Peltor Optime 105,1 set (machining board),Hearing protection until a noise survey (1910.95(c)),the machining board,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline H-5103,not requested; $462 for the set,,https://www.uline.com/Product/Detail/H-5103/Earplug-Dispensers/Leight-Source-LS-500-Earplug-Dispenser,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from notes/point_of_use.md sec. 5,unconfirmed,not model-checked for #331; notes/point_of_use.md sec. 5 read the listing on 2026-12-01
"Earplug dispenser at the rePowder, and refills",Howard Leight (Honeywell),Leight Source LS-500 (Uline H-5103); Laser Lite refill (Uline S-20737),1 (plus 0-1 at the plant if the survey finds 85 dBA),DAL's SOP rule at the rePowder,the rePowder's station,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $270; refills $83 per 500 pairs; a sign about $20,,https://www.uline.com/Product/Detail/H-5103/Hearing-Protection/Leight-Source-Wall-Mount-Earplug-Dispenser,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/exposure-monitoring.md sec. 7,unconfirmed,not model-checked for #331; safety/exposure-monitoring.md sec. 7 read the listing on 2026-12-01
"Respirator cabinet, three-shelf wall (or a one-respirator wall case)",Durham Mfg; Allegro Industries,Durham 052-50 (about $180); Allegro 4500 ($145),"1 (3,000 ft2); 2 (6,000-10,000 ft2)",Storage that keeps out dust (1910.134(h)(2)(i)),clean side of each powder boundary,to find,to find,to find,Tractor Supply; Zoro,not requested; $145-180 (search snippet),,https://www.tractorsupply.com/tsc/product/durham-mfg-spill-control-respirator-cabinet-052-50,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 saw it in a search snippet on 2026-12-01
"Respirator storage bag, zip; respirator cleaning kit",Allegro Industries,2000 bag ($8.69); 4001 cleaning kit ($134),one bag per respirator; one kit per cabinet,Storage and cleaning (1910.134(h)),in the cabinet,to find,to find,to find,Zoro,not requested; $8.69 and $134 (search snippet),,https://www.zoro.com/allegro-industries-respirator-cleaning-kit-4001/i/G3408745,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/respiratory-protection.md sec. 6,unconfirmed,not model-checked for #331; safety/respiratory-protection.md sec. 6 saw it in a search snippet on 2026-12-01
"Crowd-control stanchions with 10 ft belts, carton of 2",Uline,H-3736B/Y,6 posts (3 cartons),A marked passageway for visitors (1910.176(a)),the bay's corners and north side,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $119 a carton ($357),,https://www.uline.com/Product/Detail/H-3736B~Y/Crowd-Control/Uline-Black-Crowd-Control-Posts-with-Retractable-Belt-Black-Yellow-10,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
"Yellow vinyl safety tape, 3 in x 36 yd",Uline,S-16870,2 rolls,Permanent passageways in yellow (1910.144(a)(3)),the bay's edge; door to bay,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $35,re-tape yearly (ours),https://www.uline.com/Product/Detail/S-16870/Safety-Reflective-Tape/Uline-Heavy-Duty-Vinyl-Safety-Tape-3-x-36-yds-Yellow,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
"Visitor Specs, Z87.1+, over glasses",Uline,S-7022,24,Eye protection for visitors (1910.133),visitor PPE station,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $2 each ($48),about 10 replaced a year,https://www.uline.com/Product/Detail/S-7022/Safety-Glasses/Visitor-Specs,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
"Safety glasses dispenser, 32 pairs",Uline,H-3572,1,Visitor glasses,visitor PPE station,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $182,,https://www.uline.com/Product/Detail/H-3572/Safety-Glasses/Safety-Glasses-Dispenser-13-x-8-1-2-x-18,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
Reusable visitor lab coats,Uline,lab coats,"12 (2 S, 3 M, 3 L, 2 XL, 2 2XL)",A colour staff don't wear,visitor PPE station,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; about $35 each ($420),"washed weekly in use, $1-2 a coat (ours)",https://www.uline.com/BL_1204/Lab-Coats,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
"Wall coat rack, 48 in; dual-compartment dispenser; locker-room bench, 48 in",Uline,H-2515 ($335); H-8473 ($108); H-3009ST ($170),1 each,The visitor PPE station,visitor corridor outside the bay's door,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,"not requested; $335, $108 and $170",,https://www.uline.com/Product/Detail/H-2515/Clothing-Racks-and-Accessories/Wall-Mounted-Coat-Rack-48,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
Route and PPE signs (9),Lyle; Staples; Uline,Lyle U4-1649-RA; Uline S-9962A; others,9,Signs on the visitor route (1910.145),as visitors.md sec. 7,to find,to find,to find,Zoro; Staples; Uline,"not requested; $12-38 a sign, about $250",,https://www.zoro.com/lyle-safety-sign-safety-glasses-blackyellow-u4-1649-ra14x10/i/G9636392,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
````

#### 331-csv-29. rows for Chemical inventory, SDS stations, labels and hood checks: ChemInventory, Quartzy, ChemicalSafety, SDS Manager, Compulocks, Zebra, Avery, Dwyer, TSI

**Why:** `vertical-lab/safety/chemical-hygiene-plan.md` §4, §5 and §9.

**Add after**

````text
Route and PPE signs (9),Lyle; Staples; Uline,Lyle U4-1649-RA; Uline S-9962A; others,9,Signs on the visitor route (1910.145),as visitors.md sec. 7,to find,to find,to find,Zoro; Staples; Uline,"not requested; $12-38 a sign, about $250",,https://www.zoro.com/lyle-safety-sign-safety-glasses-blackyellow-u4-1649-ra14x10/i/G9636392,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/visitors.md sec. 8,unconfirmed,not model-checked for #331; safety/visitors.md sec. 8 read the listing on 2026-12-01
````

**Insert**
````csv
Chemical inventory software,ChemInventory; Quartzy; ChemicalSafety; eLabFTW,"ChemInventory (free to $99 a year); Quartzy Academia ($50 a month); ChemicalSafety ($1,099 a year with barcode labels); eLabFTW (free, self-hosted)",1 (or 3-6 weeks of the lab's own software),"Produces the required lists (1910.1200(e)(1)(i), IFC 5001.5.2, 40 CFR 370)",-,to find,to find,to find,vendors' pricing pages,"not requested; free to $1,099 a year",,https://www.cheminventory.net/pricing/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,n/a,n/a
SDS service,SDS Manager; ChemicalSafety; VelocityEHS,"SDS Manager (free to 200 SDSs); ChemicalSafety ($699 a year for 1,000); VelocityEHS (by quote)",1,Search and revisions for the SDS library (1910.1200(g)(8)),-,to find,to find,to find,vendors' pricing pages,not requested; free to $699 a year,,https://sdsmanager.com/pricing/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,n/a,n/a
SDS station: lockable tablet wall enclosure,Compulocks,Apex enclosure (iPad 10th/11th gen),"1 (3,000 ft2); 3 (6,000-10,000 ft2)","Kiosk at each entrance, offline cache, on the UPS",each entrance (placements/chemical-hygiene-plan.tsv),to find,to find,to find,CDW,"not requested; $114.99, plus a tablet about $350: about $465 each",a new tablet every 4-5 years,https://www.cdw.com/product/ipad-10th-11th-a16-gen-apex-enclosure-wall-mount-black/8500115,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,unconfirmed,not model-checked for #331; safety/chemical-hygiene-plan.md sec. 9 read the listing on 2026-12-01
SDS compliance center (printed sets),Uline,S-15383,1-2,Paper backup outside the powder room,outside the powder room,customer.service@uline.com,1-800-295-5510,https://www.uline.com/,Uline,not requested; $86,,https://www.uline.com/Product/Detail/S-15383/Safety-Compliance/SDS-Compliance-Center,2026-12-01,no,verified,as section 19 (verified https://www.uline.com/ 2026-11-07); price and link from safety/chemical-hygiene-plan.md sec. 9,unconfirmed,not model-checked for #331; safety/chemical-hygiene-plan.md sec. 9 read the listing on 2026-12-01
"Thermal-transfer desktop label printer, 203 dpi (alternative to the Brady M611)",Zebra Technologies,ZD421t,1 (or the Brady M611),"Bottle, rack and cylinder labels","receiving, carried to the hoods",to find,to find,to find,CDW,"not requested; $723.94; Z-Ultimate 3000T polyester labels $525.99 for 16,560",contact as section 18 (Zebra partner),https://www.cdw.com/product/zebra-zd421-203dpi-thermal-transfer-desktop-printer/6480133,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,unconfirmed,not model-checked for #331; safety/chemical-hygiene-plan.md sec. 9 read the listing on 2026-12-01
"GHS labels, 500",Avery,60505,as needed,Secondary-container labels,-,to find,to find,to find,avery.com,not requested; $83.76 for 500,labels $100-300 a year,https://www.avery.com/products/labels/60505,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,unconfirmed,not model-checked for #331; safety/chemical-hygiene-plan.md sec. 9 read the listing on 2026-12-01
Fume hood airflow monitor (retrofit),Dwyer,670,3 ducted hoods (usually a factory option),Hood airflow alarm (1910.1450(e)(3)(iii); NFPA 45 7.8.7.1),on each hood,to find,to find,to find,Alpha Controls,"not requested; $1,205",calibrated yearly with the hood test,https://usa.alphacontrols.com/products/670-fume-hood-monitor,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,unconfirmed,not model-checked for #331; safety/chemical-hygiene-plan.md sec. 9 read the listing on 2026-12-01
Thermoanemometer for quarterly hood checks,TSI (or Alnor),"VelociCalc 9545-A (or Alnor AVM440-A, $1,769)",1,In-house face-velocity checks,control room,to find,to find,to find,TruTech Tools; Global Test Supply,"not requested; $1,768.50",yearly calibration,https://trutechtools.com/tsi-9545a-velocicalc-air-velocity-meter/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,unconfirmed,not model-checked for #331; safety/chemical-hygiene-plan.md sec. 9 read the listing on 2026-12-01
"Hood certification visits (ASHRAE 110 at install, then yearly)",a hood certifier (to choose),service,4 hoods and the enclosures,1910.1450(e)(3)(iii); NFPA 45 7.14.2; Z9.5,each hood,to find,to find,to find,to find,"not requested; $200-500 a hood a year (one vendor's figure, not verified): $800-2,000",,https://rdlaboratoryequipment.com/blogs/all/must-meet-fume-hood-certification-requirements,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,n/a,n/a
````

#### 331-csv-30. rows for Services: exposure assessment, lab analyses, medical surveillance, training

**Why:** `vertical-lab/safety/exposure-monitoring.md` §3, §5 and §7; `vertical-lab/safety/respiratory-protection.md` §4 and §6; `vertical-lab/safety/fire-blanket-burn-kit.md` §7; `vertical-lab/safety/electrical-safety.md` §9; `vertical-lab/safety/lockout-tagout.md` §8.

**Add after**

````text
"Hood certification visits (ASHRAE 110 at install, then yearly)",a hood certifier (to choose),service,4 hoods and the enclosures,1910.1450(e)(3)(iii); NFPA 45 7.14.2; Z9.5,each hood,to find,to find,to find,to find,"not requested; $200-500 a hood a year (one vendor's figure, not verified): $800-2,000",,https://rdlaboratoryequipment.com/blogs/all/must-meet-fume-hood-certification-requirements,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/chemical-hygiene-plan.md sec. 9,n/a,n/a
````

**Insert**
````csv
"Baseline exposure assessment by a CIH (design review, commissioning, follow-up)","a CIH (to choose), or the university's hygienist",about 80 h,"1 survey, 2 visits",Shows compliance with the PELs; Cr(VI) and lead determinations if they apply,the whole lab,to find,to find,to find,UOSH consultation is free for employers of up to 250,"not requested; about $25,000 (about $14,000 with the university's own CIH); CIH time $10,000-11,500 at GSA ceiling rates ($129-144/h)","noise survey inside the baseline ($1,000-1,200)",https://api.gsa.gov/acquisition/calc/v3/api/ceilingrates/?keyword=industrial%20hygienist,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exposure-monitoring.md sec. 7,n/a,n/a
Filter analyses at an AIHA-accredited lab,Wisconsin Occupational Health Laboratory (WOHL),gravimetric ($30) and ten metals ($95) per filter,"about 60 filters (first visit), 30 (follow-up)",Baseline and periodic air sampling,-,to find,to find,to find,slh.wisc.edu fee schedule,"not requested; about $9,000 and $3,750; periodic $1,500-4,000 a year",,https://www.slh.wisc.edu/wp-content/uploads/2026/11/2026-Fee-Schedule.pdf,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exposure-monitoring.md sec. 7,n/a,n/a
Online respirator medical evaluation (alternative to RespExam),RespiratorTest,Appendix C questionnaire,1-2 now; 5-6 at ten a day,1910.134(e),online,to find,to find,to find,respiratortest.com,not requested; $17-22 each,,https://respiratortest.com/online-respirator-medical-evaluation,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exposure-monitoring.md sec. 7,n/a,n/a
"Fit testing, spirometry and audiograms at a Utah clinic",Utah occupational clinics via BlueHive (e.g. Intermountain Health WorkMed),clinic services,each wearer yearly; each powder worker at placement,1910.134(f); recommended baseline exam; 1910.95(g) only if 85 dBA,a Utah clinic,to find,to find,to find,bluehive.com,not requested; fit test $50-150 per mask model; spirometry $35-75; audiograms $30-75 ($25-60 in a van),,https://bluehive.com/states/utah/services/respirator-fit-testing/,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/respiratory-protection.md sec. 6; safety/exposure-monitoring.md sec. 7,n/a,n/a
Urinary nickel test (only if the air calls for it),Quest Diagnostics (via FindLabTest),"nickel, random urine (5215)",0 expected,Biomonitoring for Ni alloys,-,to find,to find,to find,findlabtest.com,not requested; about $103 a test,,https://www.findlabtest.com/lab-test/heavy-metal-testing/nickel-random-urine-quest-5215,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/exposure-monitoring.md sec. 7,n/a,n/a
"Adult First Aid/CPR/AED, blended",American Red Cross,LP-00016200,"2 people, every 2 years",Trained first-aider where no clinic is near (1910.151(b)),-,to find,to find,to find,redcross.org,not requested; about $102-107 each,,https://www.redcross.org/take-a-class/classes/adult-first-aid%2Fcpr%2Faed-bl/LP-00016200.html,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/fire-blanket-burn-kit.md sec. 7,n/a,n/a
NFPA 70E training for qualified persons,OSHAcampus (360training); Brainfiller,online course,"2-3 people, every 3 years",OSHA 1910.332; 70E Article 110,online,to find,to find,to find,360training.com; brainfiller.com,not requested; $40-295 a seat,,https://www.360training.com/osha-campus/NFPA-70E,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/electrical-safety.md sec. 9,n/a,n/a
Lockout/tagout training; OSHA 7115 for the program lead,Lion Technology; OSHA Training Institute centers,Lion OSH 270 online; OSHA 7115,all staff and remote operators; 1 lead,1910.147(c)(7),online,to find,to find,to find,lion.com,not requested; $29-99 a seat; $275-305 for 7115 (search snippets),,https://lion.com/OSH270,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/lockout-tagout.md sec. 8,n/a,n/a
Written respiratory program (only if neither university's program applies),a commercial fit-test service,written program,0-1,1910.134(c)(1),-,to find,to find,to find,to find,not requested; $250 (undated price sheet),,https://leadingageil.org/resources/enews/NATIONALFIT.pdf,2026-12-01,no,unverified,maker contact not looked up for #331; price and link from safety/respiratory-protection.md sec. 6,n/a,n/a
````

### PR #331 · `vertical-lab/procurement/lab_answers.md`

Branch `claude/issue-303-vendors-rfq`, read at `685216e`.

#### 331-lab-1. Ceiling height row names the building the safety plan assumes

**Why:** `vertical-lab/safety/working-at-height.md` "The building this assumes" (36 ft clear, 9.15 m Shuttles, 10.5 m units for PR #344's array); every safety doc counts for 3,000 / 6,000 / 10,000 ft² buildings.

**Replace**

````text
| Ceiling height | At least 4.0 m needed. The VLM is planned at 3950 mm, under the 13 ft (3962 mm) in issue #53 **[to confirm the room]** |
````

**With**

````text
| Ceiling height | At least 4.0 m needed. The VLM is planned at 3950 mm, under the 13 ft (3962 mm) in issue #53 **[to confirm the room]**. The safety plan (`vertical-lab/safety/`, 2026-12-01) assumes a 3,000-10,000 ft² high bay with 36 ft clear and 9.15-10.5 m Shuttles, serviced from a rented 32 ft scissor lift **[to confirm which building the quote is for]** |
````

#### 331-lab-2. Site rows for emergency water, gases, gas detection, the electrical bay, dust collection, fire and the floor

**Why:** `vertical-lab/notes/point_of_use.md` §6 "For PR #344"; `vertical-lab/safety/hand-wash-sinks.md` §5 and §8; `vertical-lab/safety/gas-cylinders.md` §2, §5 and §6; `vertical-lab/notes/safety.md` (O₂ monitors); `vertical-lab/safety/hydrogen-detection.md` "Short answer"; `vertical-lab/safety/electrical-safety.md` §1, §3 and §6; `vertical-lab/safety/placements/electrical-safety.tsv`; `vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md` "Short answer" and §8; `vertical-lab/safety/egress-and-emergency-info.md` §5-§6; `vertical-lab/safety/powder-grounding-bonding.md` §6.

**Add after**

````text
| Exhaust | A ducted fume hood and a downdraft enclosure for sieving **[to confirm duct routing and capacity]** |
````

**Insert**
````markdown
| Dust collection and tray exhaust | Powder trays exhausted at about 160 m³/h each through their own docks to a **wet collector for aluminium (about 640 m³/h) outside**, with a DN100 isolation valve; the fume trays on a separate fan and stack; about 1,280 m³/h (750 cfm) of heated make-up air added (`vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md`) **[to confirm with the landlord and the fire marshal]** |
| Emergency water | Three plumbed shower and eyewash units (Guardian G1902: the fume hood and each end of the floor) and 1-3 hand-wash sinks at the exits and the powder boundary, on **tempered water** (ANSI Z358.1: 60-100 °F). One shower runs 20 gpm for 15 minutes, so a **dedicated heater of about 120 gal at 140 °F** (18 kW, 480 V three-phase about 25 A); a floor drain under each shower; no water line over a powder station or the Shuttles' powder trays (`vertical-lab/notes/point_of_use.md` §6) **[to confirm with BYU Facilities or the landlord]** |
| Gases and cylinders | A microbulk argon tank on our own pad feeding the house line; an 8-position cylinder bank (argon reserve on automatic switchover, a nitrogen buffer for the generator, forming gas as 5 % H₂ in N₂), every cylinder chained (IFC §5303.5.3); in a plant room by receiving at 6,000-10,000 ft² (`vertical-lab/safety/gas-cylinders.md`) |
| Gas detection | Eight O₂ monitors (PureAire 99028) where argon and nitrogen are used, and one inside a Shuttle if helium rides there; hydrogen detection at the roof deck and in each Shuttle's top is recommended, not found to be required (`vertical-lab/notes/safety.md`, `vertical-lab/safety/hydrogen-detection.md`) **[to confirm with the fire marshal]** |
| Electrical bay | A 480 V feeder of about 400 A to an electrical bay: 480-208Y/120 V and 480-400Y/230 V transformers (112.5 kVA each) and three panelboards, with NEC 110.26 working space kept clear of robots; GFCI near the showers and wet processes; two EPO stations at the exits (recommended); lockable isolation on every tray, board and floor machine (`vertical-lab/safety/electrical-safety.md`, `vertical-lab/safety/lockout-tagout.md`) **[to confirm with the landlord]** |
| Fire protection | Class D extinguishers at every powder station and on each MiR250, ABC units on the racking; a fire alarm with pull stations at the exits and relays to the robots and Shuttles; a key box and NFPA 704 placards (`vertical-lab/notes/safety.md`, `vertical-lab/safety/egress-and-emergency-info.md`) **[to confirm with the fire marshal]** |
| Floor (powder zones) | Static-dissipative, under 10⁸ Ω to ground: measure the bare slab first, else an ESD epoxy with a grounding grid (about 1,400 ft² on the powder side) (`vertical-lab/safety/powder-grounding-bonding.md` §6) **[to confirm]** |
````

#### 331-lab-3. Safety review row lists what the safety plan asks for

**Why:** each `vertical-lab/safety/*.md` ends with "Questions for a safety professional or the fire marshal"; `vertical-lab/safety/exposure-monitoring.md` §3 (a CIH baseline); `vertical-lab/safety/chemical-hygiene-plan.md` (a chemical hygiene plan).

**Replace**

````text
| Safety review | BYU Engineering's lab safety plan and EHS sign-off before install |
````

**With**

````text
| Safety review | BYU Engineering's lab safety plan and EHS sign-off before install; the lab's chemical hygiene plan, a dust hazard analysis, a baseline exposure survey by a CIH, and the fire marshal's answers to the questions in `vertical-lab/safety/*.md` (2026-12-01) |
````

#### 331-lab-4. Hazardous materials row lists the rest of what is on site

**Why:** `vertical-lab/safety/flammable-corrosive-storage.md` §1; `vertical-lab/safety/gas-cylinders.md` §2; `vertical-lab/safety/lockout-tagout.md` §1 and §6 (contractors under 1910.147(f)(2)); `vertical-lab/safety/fire-blanket-burn-kit.md` §6 (hot-work permits).

**Replace**

````text
| Hazardous materials | Reactive aluminium fines (NFPA 484-type), argon, IPA and fine metal powders are on site; vendor service staff get an EHS briefing first **[to confirm]** |
````

**With**

````text
| Hazardous materials | Reactive aluminium fines (NFPA 484-type), argon, IPA and fine metal powders are on site, with mL-scale nitric and hydrochloric acid, Weck's reagent (KMnO₄ and NaOH), nitrogen, helium and forming gas (5 % H₂ in N₂). Vendor service staff get an EHS briefing first, bring their own locks under the lab's lockout procedure (29 CFR 1910.147(f)(2)), and do hot work only on a permit **[to confirm]** |
````

#### 331-lab-5. Every quote asks for a sound level

**Why:** `vertical-lab/safety/exposure-monitoring.md` §4 "What to do in the design" ("Ask every vendor for a sound level at 1 m in the quote ... #331's quote list is where it goes").

**Add after**

````text
- **The nearest service engineer.**
````

**Insert**
````markdown
- **Sound level at 1 m** in dB(A), for the lab's noise survey (`vertical-lab/safety/exposure-monitoring.md` §4).
````

### PR #331 · `vertical-lab/procurement/production.md`

Branch `claude/issue-303-vendors-rfq`, read at `685216e`.

#### 331-prod-1. AMAZEMET: the rePowder's sound level

**Why:** `vertical-lab/safety/exposure-monitoring.md` §4 ("Ask every vendor for a sound level at 1 m in the quote: Kardex, Haas, AMAZEMET, the compressor and the collector. #331's quote list is where it goes").

**Add after**

````text
- Service contract and remote support terms for a customer in the US; spare-part stocking in the US.
````

**Insert**
````markdown
- Sound level at 1 m in dB(A) during a melt and with the ultrasonics running, and the ultrasound bands (a noise survey is planned; DAL's hearing-protection rule stays at the rePowder until then) (safety batch, 2026-12-01, `vertical-lab/safety/exposure-monitoring.md` §4).
````

#### 331-prod-2. AMAZEMET draft email asks it

**Why:** as the previous change.

**Add after**

````text
> 5. Can the adapter be pinned on after loading the cups?
````

**Insert**
````markdown
> 6. The sound level at 1 m during a melt with the ultrasonics running, and the ultrasound frequency bands.
````

#### 331-prod-3. Meltio: a house argon-line inlet

**Why:** `vertical-lab/safety/gas-cylinders.md` §2 ("Ask Meltio for a house-line inlet. If the bottles stay, they sit in the cell's own rack, restrained the same way").

**Add after**

````text
- Which Meltio parts and wires for Al-Si, Cu-Ni and NAB; is the 630 bronze wire available?
````

**Insert**
````markdown
- A house argon-line inlet in place of the cell's three 50 L bottles (the lab plans a microbulk tank and a house line at 8 bar); if the bottles stay, how the cell's rack restrains them (safety batch, 2026-12-01, `vertical-lab/safety/gas-cylinders.md` §2).
````

#### 331-prod-4. Formlabs: Resin Washing Solution in the Form Wash, and resin storage

**Why:** `vertical-lab/safety/flammable-corrosive-storage.md` §5 and §7 (Resin Washing Solution on tray G in place of IPA: Kardex says volatile materials "should never be stored in a VLM"; Formlabs says to empty the bucket before "storing or transporting" the Wash); `vertical-lab/safety/cold-storage-and-food.md` §1 ("Check Formlabs' SDS before tray G is bought").

**Add after**

````text
- Resin and IPA handling; PM schedule for the Form 4's tank/LF; service plans.
````

**Insert**
````markdown
- **Resin Washing Solution** (a Class IIIB liquid) in the Form Wash in place of IPA, since the Wash rides a tray inside a storage lift: 3 × 5 L to fill its 14.4 L, $75 per 5 L, $225 to fill (<https://formlabs.com/store/resin-washing-solution>, 2026-12-01), replaced at 20 % resin; whether the Wash may move with solvent in it; and the resins' storage temperature from their SDSs (safety batch, `vertical-lab/safety/flammable-corrosive-storage.md` §7, `vertical-lab/safety/cold-storage-and-food.md` §1).
````

#### 331-prod-5. Formlabs draft email asks it

**Why:** as the previous change.

**Add after**

````text
> 2. Resin and IPA handling; PM schedule for the Form 4's tank/LF; service plans.
````

**Insert**
````markdown
> 3. Resin Washing Solution in the Form Wash in place of IPA, for a Wash that rides a tray inside a storage lift: is it supported, and may the Wash move with solvent in it? And the storage temperature of the resins we would use.
````

### PR #331 · `vertical-lab/procurement/production.csv`

Branch `claude/issue-303-vendors-rfq`, read at `685216e`.

#### 331-pcsv-1. AMAZEMET row asks the sound level

**Why:** `vertical-lab/safety/exposure-monitoring.md` §4.

**Replace**

````text
Service contract and remote support terms for a customer in the US; spare-part stocking in the US.
````

**With**

````text
Service contract and remote support terms for a customer in the US; spare-part stocking in the US. | Sound level at 1 m in dB(A) during a melt with the ultrasonics on (safety batch 2026-12-01).
````

#### 331-pcsv-2. Meltio row asks for a house-line inlet

**Why:** `vertical-lab/safety/gas-cylinders.md` §2.

**Replace**

````text
Argon use, power, PM schedule, consumables, service plan.
````

**With**

````text
Argon use, power, PM schedule, consumables, service plan. | A house argon-line inlet in place of the cell's bottles (safety batch 2026-12-01).
````

#### 331-pcsv-3. Formlabs row asks about Resin Washing Solution

**Why:** `vertical-lab/safety/flammable-corrosive-storage.md` §7; `vertical-lab/safety/cold-storage-and-food.md` §1.

**Replace**

````text
Resin and IPA handling; PM schedule for the Form 4's tank/LF; service plans.
````

**With**

````text
Resin and IPA handling; PM schedule for the Form 4's tank/LF; service plans. | Resin Washing Solution in the Form Wash in place of IPA ($75 per 5 L; 3 to fill); moving the Wash with solvent in it; resin storage temperature from the SDS (safety batch 2026-12-01).
````


### PR #331: vendors with no price in the docs, and what couldn't be read

**No price in the docs:** Ruwac NA 35 (wet separator); Fike/RICO Ventex ESI DN100 flap valve; A&D AD-1683 ionizer (its page was blocked); GW Kent ST-1513 (quote only, out of stock); Honeywell VESDA Sensepoint XCL (quote only); Associated Fire Protection (extinguisher service, Salt Lake City); Safety Emporium 09461 scoop for the Super D pails; a Meltric plug for the rePowder's 32 A plugs; the restrictive flow orifice for forming gas; MiR's fire-alarm (MiRGo) module and Fleet integration; Kardex's fire-alarm input and service rates; the transformers and panelboards (no maker named; part of the electrical fit-out); the tempered-water heater, floor drains, plumbing runs and e-stop network (contractors, estimates only); a fire-alarm contractor (only $/ft² ranges); a CIH (only GSA ceiling rates); 300 mm tongs; neutralizer for the Brady spill kits; the white floor tape.

**Could not read or place:**
- **No vendor page was fetched for this draft.** Every price, link and count is copied from the safety docs as merged; none was re-checked, and no maker's contact was looked up.
- **Haas:** `safety/exposure-monitoring.md` §4 asks for the Haas lathe's sound level (the machining cell, #367; `notes/point_of_use.md` names a Haas ST-10), but PR #331 has no Haas section (machining is the Makera Carvera, `production.md` §13), so that ask has nowhere to go until one is added. "The compressor" in the same sentence went to Parker Balston §9 (its paired compressor).
- **For the combining step, not settled here:** fire blankets (`notes/point_of_use.md` §2.5 says none; `safety/fire-blanket-burn-kit.md` recommends 4-6); visitor coats (disposable polypropylene in `point_of_use.md`, reusable in `visitors.md`); the hand-wash sinks (`point_of_use.md`'s two $376 sinks vs `hand-wash-sinks.md`'s S1-S3); footwear testers (2 vs 1), first-aid cabinets (91376 × 2, 91338 × 1, a First Voice kit) and NFPA 704 placards (2 / 4 / 5 vs 3), which may be the same items counted twice; the powder room's AirGradient (inside it, or outside its door); the G6040's price ($1,073 list in `point_of_use.md`, about $994 sale in `notes/safety.md`).
- **Building assumption:** the safety docs count for a 36 ft high bay of 3,000-10,000 ft² with 9.15-10.5 m Shuttles, while PR #331's Kardex section and `lab_answers.md` still describe 3950 mm Shuttle XP 500s; the `lab_answers.md` change above flags it rather than choosing.

## Notes for Sterling (seen while writing these; not hand-offs)

- **`small-high-bay.md` is on [PR #489](https://github.com/vertical-cloud-lab/byu-vcl/pull/489).** Its branch, `claude/issue-343-20261128-0837` (read here at `a8c4d41`), is
  stacked on #344 and the safety docs cite it throughout. The PR was opened on 2026-12-01; until round 21 this line
  said nobody had opened it. Its blocks above apply on that PR.
- **The jar store doubled in round 14** (753 to 1,506 jars, `vertical-lab/vlm.py`'s round 14 comment). `needs.md`'s
  "Powder on site" row still says "up to about 80 kg in the 753 jars". This comes from the model, not the safety docs,
  so no block proposes it; it only strengthens §9's case for a powder room.
- **Two safety docs put things in the same spot behind Shuttle 1.** The P2 lockout board
  (`placements/lockout-tagout.tsv`, about (0.9, 1.9) m) stands inside DS-1's working space
  (`placements/electrical-safety.tsv`, x 740-1,060, y 1,702-2,616 mm). The combining step has to move one; with #318's
  1.24 m corridor kept, PR #406's vertical lab would be about 297 m² instead of 292 (*ours*, from the #406 check).
- **The powder blower's pressure** in these blocks is 5.8 kPa, the figure from the heights recheck
  (`vertical-lab/safety/out/heights_recheck.md`, in the working tree after `7887575`). The pinned link still shows
  5.9 kPa until that recheck is committed; re-pin the links then if wanted.
- **`coupling.py`'s exhaust default** still uses a 10 m riser (the heights recheck). That is on PR #318's branch, so
  it is not a hand-off.
- **The sink count is reconciled, not settled.** `point_of_use.md` puts two sinks with drench hoses on #318's floor;
  `hand-wash-sinks.md` asks for one in a 3,000 ft² building and two from 6,000 ft². The blocks say "two, one at
  3,000 ft²". Whether a sink may share the emergency tempered water is `hand-wash-sinks.md`'s question 4.

## PR #390 (the highlight)

**Round 21 (2026-12-06): done here.** PR #390 was merged into #318 in round 21. Round 21, part 4 recut both of its
videos from round 21's kept clip files ([`../highlight_r21.py`](../highlight_r21.py)): the highlight
[ka0Jadq1s9I](https://www.youtube.com/watch?v=ka0Jadq1s9I) and the overview
[hhlSLno8VHI](https://www.youtube.com/watch?v=hhlSLno8VHI), both public. Neither the long-form file nor a YouTube copy
was cut.

- **Where the times come from:** each shot's time was carried on from the last edition's
  ([`../r21_highlight_map.py`](../r21_highlight_map.py), [`../out/r21_highlight_map.json`](../out/r21_highlight_map.json)).
  The highlight's start from round 18's long-form and the overview's from round 19's, as each table's middle column
  gives them.
- **How they were carried:** by sub-step into round 21's render of the same clip. `prep` keeps its offset, as round 20
  corrected it.
- **What each one names:** the kept file in `byu-vcl/vertical-lab-renders` that round 21's long-form,
  [x6InOLb7cOE](https://www.youtube.com/watch?v=x6InOLb7cOE), plays, and the frames the cut takes from it (first to
  last, at 15 fps unless noted).
- **The check:** each time was checked against that long-form
  ([`../out/r21_highlight_check.json`](../out/r21_highlight_check.json)). All 25 shots match it to within two
  long-form frames (67 ms).

The highlight:

| Shot | Kept file | Frames as cut (still) | round 18: t0-t1 | **Round 21: t0-t1 (still)** | Matched by |
| --- | --- | --- | --- | --- | --- |
| `charge` | `r21/m1/alloy_charge.mp4` | 310-561 (315) | 1274.4-1285.4 | **1335.53-1352.313 (1335.8)**, 22:15 | sub-step 13 -> 13 (2/6: The UR10e takes an empty 5N Al cup from the rack, level, and), 0.10 s in |
| `atomize` | `r21/m1/alloy_atomize.mp4` | 3354-3542 (3518) | 1820.4-1833.0 | **1895.27-1907.87 (1906.23)**, 31:35 | sub-step 151 -> 151 (4/5: Droplets fly off the plate, freeze in the argon and run down), 1.93 s in |
| `sieve` | `r21/m1/alloy_print.mp4` | 884-1063 (1050) | 2968.4-2980.4 | **3043.9-3055.9 (3054.97)**, 50:43 | sub-step 100 -> 100 (2/5: Coloured now only to tell them apart: the fractions, by the ), 1.50 s in |
| `powder` | `r21/m1/alloy_powder.mp4` | 962-1163 (1158) | 3254.4-3267.9 | **3329.9-3343.4 (3342.97)**, 55:29 | sub-step 65 -> 65 (3/7: The pattern: aluminium's fcc peaks and silicon's diamond-cub), 1.67 s in |
| `tensile` | `r21/m1/alloy_workflow.mp4` | 5003-5189 (5175) | 3714.9-3727.39 | **3826.8-3839.287 (3838.27)**, 1:03:46 | sub-step 262 -> 306 (7/7: The pull: the crosshead rises at a constant rate and the loa), 6.13 s in |
| `prep` | `r21/m1/alloy_prep.mp4` | 2575-2757 (2603) | 4001.4-4013.6 | **4113.3-4125.5 (4115.16)**, 1:08:33 | the same offset: the old render's sub-steps aren't on record (the JSON at f6153c0b is 302.67 s at 6 fps against the part's 281.60 s); round 21's render is 281.53 s |
| `characterize` | `r21/m1/alloy_characterize.mp4` | 333-512 (498) | 4146.4-4158.4 | **4258.24-4270.24 (4269.3)**, 1:10:58 | sub-step 22 -> 22 (SEM: Door in, EVAC: about three minutes to vacuum. Then backscatt), 2.10 s in |
| `plate` | `r21/m2/atom_plate.mp4` | 810-978 (825) | 2371.8-2383.1 | **2446.66-2457.913 (2447.66)**, 40:46 | sub-step 100 -> 100 (7/12: It takes the old plate near its free end, the pads on its fa), 0.36 s in |
| `coupling` | `r21/v3/vlm_coupling.mp4` | 804-1133 (1044) at 30 fps | 254.0-265.0 | **254.0-265.0 (262.0)**, 4:14 | sub-step 8 -> 8 (4/7: PE makes first, then Ethernet and L1/L2/N; the LMFB pair mak), 2.40 s in |
| `safety` | `r21/v3/safety.mp4` | 519-683 (597) | 540.6-551.6 | **540.6-551.6 (545.8)**, 9:00 | sub-step 7 -> 7 (On every MiR250: Each MiR250 carries one in an 811 on its cabinet's aisle sid), 3.50 s in |
| `batch` | `r21/v5/safety_batch.mp4` | 67-246 (87) | 587.7-599.7 | **587.7-599.7 (589.0)**, 9:47 | sub-step 0 -> 0 (The safety batch, on the floor: Eighteen safety topics (PRs #470-#487) settled into one layo), 5.77 s in |
| `floor` | `r21/m1/floor_clean_people.mp4` | 9-173 (81) | 5196.6-5207.6 | **5313.1-5324.1 (5317.9)**, 1:28:33 | sub-step 2 -> 2 (1/6 Lanes: Up 30 mm, 110 mm out, down, and back east along the second l), 0.50 s in |
| `waste` | `r21/m1/waste_clip.mp4` | 1296-1460 (1431) | 5418.4-5429.4 | **5536.7-5547.7 (5545.7)**, 1:32:16 | sub-step 36 -> 36 (3/4 The vacuum liners: The sealed liner comes out by its neck, over the vacuum's ha), 0.64 s in |
| `scaleup` | `r21/m2/scaleup.mp4` | 388-552 (508) | 4843.4-4854.4 | **4955.897-4966.897 (4963.897)**, 1:22:35 | sub-step 4 -> 4 (4/9: The build of EOS's RUAG Space case study: two Sentinel-1 ant), 9.00 s in |
| `lab` | `r21/m2/timelapse.mp4` | 1021-1251 (1088) | 5545.4-5560.8 | **5833.3-5848.7 (5837.73)**, 1:37:13 | sub-step 4 -> 4 (4/4  Month by month: Month by month, to the end of the first year. Upkeep and fai), 10.00 s in |

The overview:

| Shot | Kept file | Frames as cut (still) | round 19: t0-t1 | **Round 21: t0-t1 (still)** | Matched by |
| --- | --- | --- | --- | --- | --- |
| `lab` | `r21/m2/setup_lab.mp4` | 1887-2048 (2037) | 155.6-166.4 | **155.6-166.4 (165.6)**, 2:35 | sub-step 67 -> 67 (9/9: Set up: two Shuttles with trays A-S, the floor machines, two), 2.27 s in |
| `safety` | `r21/v5/safety_batch.mp4` | 19-116 (72) | 584.5-591.0 | **584.5-591.0 (588.0)**, 9:44 | sub-step 0 -> 0 (The safety batch, on the floor: Eighteen safety topics (PRs #470-#487) settled into one layo), 4.77 s in |
| `charge` | `r21/m1/alloy_charge.mp4` | 292-399 (326) | 1273.2-1280.4 | **1334.33-1341.53 (1336.53)**, 22:14 | sub-step 14 -> 14 (2/6: The UR10e takes an empty 5N Al cup from the rack, level, and), 0.30 s in |
| `atomize` | `r21/m1/alloy_atomize.mp4` | 3461-3542 (3519) | 1827.55-1833.05 | **1902.42-1907.92 (1906.27)**, 31:42 | sub-step 151 -> 151 (4/5: Droplets fly off the plate, freeze in the argon and run down), 1.97 s in |
| `sieve` | `r21/m1/alloy_print.mp4` | 884-958 (944) | 2969.0333-2974.0333 | **3043.903-3048.903 (3047.903)**, 50:43 | sub-step 98 -> 98 (2/5: Sieving, the stack drawn see-through: 3-D throwing motion, a), 0.97 s in |
| `print` | `r21/m1/alloy_print.mp4` | 3696-3800 (3749) | 3156.5333-3163.5333 | **3231.403-3238.403 (3234.903)**, 53:51 | sub-step 354 -> 354 (5/5: The print, sped up and cut open: the recoater spreads a laye), 3.44 s in |
| `powder` | `r21/m1/alloy_powder.mp4` | 917-1021 (932) | 3252.0333-3259.0333 | **3326.903-3333.903 (3327.903)**, 55:26 | sub-step 59 -> 59 (3/7: In past the door and onto the stage, turned a little so the ), 0.07 s in |
| `tensile` | `r21/m1/alloy_workflow.mp4` | 4972-5077 (4980) | 3713.5333-3720.5333 | **3824.753-3831.803 (3825.303)**, 1:03:44 | sub-step 256 -> 300 (7/7: Straight down between the lower wedge grip's open jaws, whic), 0.50 s in |
| `prep` | `r21/m1/alloy_prep.mp4` | 2575-2679 (2627) | 4002.0333-4009.0333 | **4113.293-4120.293 (4116.793)**, 1:08:33 | the same offset: the old render's sub-steps aren't on record (the JSON at f6153c0b is 302.67 s at 6 fps against the part's 281.60 s); round 21's render is 281.53 s |
| `characterize` | `r21/m1/alloy_characterize.mp4` | 287-391 (347) | 4144.0333-4151.0333 | **4255.233-4262.233 (4259.233)**, 1:10:55 | sub-step 14 -> 14 (SEM: The arm sets the hot mount in the cup. The plunger presses i), 0.56 s in |

The highlight's other parts are not from a round 21 clip:

- the real lab's footage;
- PR #406's text-free cut at `6246a38`, frames 2565-2924 at 30 fps;
- PR #410's verdict card;
- the title and end cards.

The overview's closing shot is still the render of 30 November (`overview_speed.py`, round 16's scene).

**Round 19 (2026-12-01).** No text to change on PR #390's branch (this run didn't touch it; it is being recut from round 18's video in its own
thread). Its next edition can take its shots from round 19's long-form, [IGm5YZ55c0I](https://www.youtube.com/watch?v=IGm5YZ55c0I)
(unlisted, 1:32:55; `out/longform.json` has every part's start), in place of round 18's (ivSOQAFFWHM): a source `r19`
with that id, the same itag 232 and size (1280, 720), and each shot's `t0`, `t1` and `still` moved as below. A recut
from round 18's video is right too: only the shots in the clips round 19 drew again change their frames.

Each shot was carried on from round 18's long-form ([`../r19_highlight_map.py`](../r19_highlight_map.py),
[`../out/r19_highlight_map.json`](../out/r19_highlight_map.json)): where round 19 cut the clip back out of round 18's
video, by the same offset into the same frames; where it drew the clip again with the lab's floor props
(`plate`, `floor`, `lab`), by its sub-step (same caption, same occurrence), then that part's start
in round 19's long-form. Round 18's times are those the round-18 block of this section gave, except `prep`'s, which
round 20 corrected (below). Of the 14 shots, **eight** are in round 18's renders (`charge`, `atomize`, `sieve`, `powder`,
`tensile`, `prep`, `characterize`, `waste`), three in round 19's (`plate`, `floor`, `lab`) and three in round 16's
(`coupling`, `safety`, `scaleup`). The round-18 block said seven were its renders; its table listed these same eight.

| Shot (`SHOTS` key) | Clip in round 19's long-form | Its frames | Round 18: t0-t1 (still) | **Round 19: t0-t1 (still)** | Matched by |
| --- | --- | --- | --- | --- | --- |
| `charge` (The charge) | `alloy_charge` | round 18's render, cut from round 18's video | 1274.4-1285.4 (1274.67) | **1274.4-1285.4 (1274.67)**, 21:14 | the same offset in the same frames (cut from round 18's video) |
| `atomize` (Melt and atomize) | `alloy_atomize` | round 18's render, cut from round 18's video | 1820.4-1833.0 (1831.36) | **1820.4-1833.0 (1831.36)**, 30:20 | the same offset in the same frames (cut from round 18's video) |
| `sieve` (Sieve and print) | `alloy_print` | round 18's render, cut from round 18's video | 2968.4-2980.4 (2979.47) | **2969.03-2981.03 (2980.1)**, 49:29 | the same offset in the same frames (cut from round 18's video) |
| `powder` (The powder, checked) | `alloy_powder` | round 18's render, cut from round 18's video | 3254.4-3267.9 (3267.47) | **3255.03-3268.53 (3268.1)**, 54:15 | the same offset in the same frames (cut from round 18's video) |
| `tensile` (Depowder, cut, heat treat, test) | `alloy_workflow` | round 18's render, cut from round 18's video | 3714.9-3727.39 (3726.37) | **3715.53-3728.02 (3727.0)**, 61:55 | the same offset in the same frames (cut from round 18's video) |
| `prep` (Sample prep) | `alloy_prep` | round 18's render, cut from round 18's video | 4001.4-4013.6 (4003.26); round 18's block had 3999.0-4011.2 (4000.86) | **4002.04-4014.24 (4003.9)**, 66:42 | the same offset in the same frames (cut from round 18's video); round 18's time corrected in round 20 (below) |
| `characterize` (Characterizing the build) | `alloy_characterize` | round 18's render, cut from round 18's video | 4146.4-4158.4 (4157.46) | **4147.04-4159.04 (4158.1)**, 69:07 | the same offset in the same frames (cut from round 18's video) |
| `plate` (Automating the atomizer (#353)) | `atom_plate` | round 19's render | 2371.8-2383.1 (2372.8) | **2371.8-2383.05 (2372.8)**, 39:31 | sub-step 100 -> 100 (7/12: It takes the old plate near its free end, the pads) |
| `coupling` (Services on every tray) | `vlm_coupling` | round 16's render, cut from round 18's video | 254.0-265.0 (262.0) | **254.0-265.0 (262.0)**, 4:14 | the same offset in the same frames (cut from round 18's video) |
| `safety` (Safety assets (#379)) | `safety` | round 16's render, cut from round 18's video | 540.6-551.6 (545.8) | **540.6-551.6 (545.8)**, 9:00 | the same offset in the same frames (cut from round 18's video) |
| `floor` (Cleaning the floor (#369)) | `floor_clean_people` | round 19's render | 5196.6-5207.6 (5201.4) | **5197.24-5208.24 (5202.04)**, 86:37 | sub-step 2 -> 2 (1/6 Lanes: Up 30 mm, 110 mm out, down, and back east along th) |
| `waste` (Waste (#371)) | `waste_clip` | round 18's render, cut from round 18's video | 5417.4-5429.4 (5427.4) | **5419.84-5431.84 (5429.84)**, 90:19 | the same offset in the same frames (cut from round 18's video) |
| `scaleup` (Scaling up) | `scaleup` | round 16's render, cut from round 18's video | 4843.4-4854.4 (4851.4) | **4844.03-4855.03 (4852.03)**, 80:44 | the same offset in the same frames (cut from round 18's video) |
| `lab` (The whole lab at speed: a model year, week by week, ) | `timelapse` | round 19's render | 5543.4-5560.8 (5549.83) | **5545.83-5563.23 (5552.26)**, 92:25 | sub-step 4 -> 4 (4/4  Month by month: Month by month, to the end of the first year. Upke) |

- **Check before cutting:** a shot in a clip drawn again shows the lab's props now (`plate`: the fire point and the
  powder point by the rePowder; `floor`: the kit boards, gas panel and lockout station round the spill; `lab`: the year's
  video counter for 28 cameras). `band_top` (where the long-form's caption band starts) may move where a caption
  changed: re-run its `bandscan` on the new source.
- **`prep`, corrected in round 20.** PR #390's recut found the shot at **4001.4-4013.6, still 4003.26** in round 18's
  video. Round 18's prep render keeps round 16's timeline (round 15's render; both parts are 281.6 s), 107.4 s later,
  as the other alloy shots do, so the shot keeps its offset into the part. Round 18 had matched it by its on-screen
  caption instead, which landed 2.4 s early (3999.0-4011.2, 4000.86), and round 19 carried that on as 3999.64-4011.84
  (4001.5). The right times in round 19's video are 4002.04-4014.24 (4003.9). `out/r18_highlight_map.json` is corrected
  and `out/r19_highlight_map.json` regenerated from it; no other shot moved.
- **The batch's own shots** in this long-form: the walk round the batch (`safety_batch`) at
  9:43.23-10:50.83; the layout still at
  10:50.83; the Shuttles' side-panel floor (#484) at
  11:18.83; the waste clip from 88:54.47.

## Placeholders

The main session settled one de-duplicated bill ([`README.md`](README.md), [`out/bill.json`](out/bill.json)) and the
scene layout ([`../point_of_use_batch.py`](../point_of_use_batch.py)); each placeholder is filled in the text above with
the figure below. The estimates from the docs, made before the bill was merged, are kept beside it.

| Placeholder | What it means | Used in | Our estimate (*ours*) | How we got it |
|---|---|---|---|---|
| `SAFETY_ONE_TIME_USD`, filled: **$615,044 ($445,864-787,957) in cash, #318's floor, de-duplicated, every line priced (out/bill.json; round 20: was $620,919 before the gallery glazing was priced for one rack bay; round 18: was $484,740 with 102 lines unpriced); plus $76,236 ($42,671-109,802) of staff time (SAFETY_STAFF_ONE_TIME_USD)** | The whole safety batch's one-time cost for #318's lab (two Shuttles, round 11's floor), de-duplicated | 344-U6 (`utilities.md` §4); 410-10 | **about $300,000-700,000** before removing overlaps | The docs' own one-time totals, low to high: the dock exhaust about $89,000-166,000 (the sum of its §8 rows); `point_of_use.md`'s new $68,000; hydrogen $30,000-60,000 (more with the high-exhaust fans); grounding and bonding $15,000-29,000 plus a dissipative floor of $8,000-56,000; egress devices $6,000-17,000 plus fire-alarm work of $1-7/ft²; lockout $19,000-32,000; electrical $8,000-27,000 (to $35,000); the exposure baseline $14,000-25,000; gas cylinders $11,000-16,000; the gallery and visitor kit $10,400-16,400 ($55,000 with fire-rated glass); hand-wash sinks $5,000-22,000; flammable and corrosive storage about $5,900 (plus about $5,000 of hood-base cabinets); respirators $6,300-7,000; chemical hygiene plan hardware $5,000-9,000; work at height $5,000-11,500; fire blankets and burn kits $4,300-6,400; cold storage and the break room $2,900-3,800; sharps about $2,100. Overlaps: the sinks (`point_of_use.md` and `hand-wash-sinks.md` both price them), plumbing runs, first-aid kits, the fire alarm, lockout and electrical |
| `SAFETY_YEARLY_USD`, filled: **$34,773 ($22,759-46,747) a year in cash (out/bill.json; round 18: was $26,057); plus $92,932 ($57,317-128,548) a year of staff time (SAFETY_STAFF_YEARLY_USD)** | The same, per year, de-duplicated, before staff time | 344-U6; 410-10 | **about $13,000-35,000 a year**, plus people's time (the chemical hygiene officer's 2-4 h a week, 20-40 h of lockout inspections, an on-call rota) | Hydrogen calibration $3,000-6,000; respirators $2,500-4,000; exposure follow-up $1,500-4,000; hood tests and inventory $800-3,800; lift rentals $1,500-2,500; gloves, tacky mats and AirGradients about $1,000-2,000; the powder blower's power about $1,350; monitoring and a phone line $600-1,800; cylinder rental $360-720; sinks' soap and towels $120-720 |
| `SAFETY_FLOOR_M2`, filled: **21 m² for the batch's props, their clear floor and the exits', gas bank's and electrical bay's zones; 36 m² with #452's units (point_of_use_batch.py, a 50 mm raster)** | Floor the safety fixtures take on the lab floor itself, de-duplicated: the electrical bay with its working spaces, the gas bank, the exits' keep-clear zones, the showers' and sinks' clear floor, cabinets, PPE and spill stations, the lab fridge | 344-N14 (`needs.md` §6); 406-2 | **about 30 m²** | Electrical bay 10.6 m² (5.49 × 1.93 m); gas bank with its keep-out about 4.2 m²; exits' keep-clear zones 4.5 m²; three shower squares 2.5 m²; two sinks' clear floor 1.9 m²; cabinets and a spill kit about 1.5 m²; PPE boards, ESD stands, sand bins and kits about 4.5 m²; the fridge 0.4 m² (from the placements files) |
| `SAFETY_ROOMS_M2`, filled: **50-62 m², this file's own estimate from the docs (not re-measured)** | Rooms and bays the safety docs add: the break room, the visitor gallery, the viewing bay and the lift's bay | 344-N14 | **about 50-62 m²** in the 6,000 and 10,000 ft² layouts; **0-9 m²** at 3,000 ft² | Break room 9-16 m² (100-170 ft²); gallery 19-24 m² (200-260 ft²); viewing bay 13.5 m²; lift bay 8.6 m² (2.4 × 3.6 m). At 3,000 ft² there is no gallery, viewing bay or lift bay, and the break room is a built office or 9 m² more |
| `SAFETY_VLM_ONLY_ONE_TIME_USD`, filled: **$106,092 ($72,284-139,900), 30 bill lines (out/bill.json, handoff_placeholders; round 18: was $94,204, before Kardex's lockable main switch and the Shuttles' fire-alarm input were priced)** | One-time cost of the safety items only the VLM option needs (exhaust docks, tray lockouts, in-unit hydrogen and leak sensing, work at height, tray grounding and monitors) | 410-2, 410-4, 410-6, 410-7, 410-9 | **about $65,000-110,000** | Exhaust docks, ports and downcomers $34,400-63,200; lockout P1 and P2 $9,000-16,800; hydrogen and leaks at the Shuttles $9,600-15,000; work-at-height set-up $5,000-6,500; lift and tray grounding $2,000-3,500; tray AirGradients $2,800; small items $1,000-2,000. Up to $7,500 more for a roof ladder's safety system and an O₂ sensor inside Shuttle 2 |
| `SAFETY_VLM_ONLY_YEARLY_USD`, filled: **$3,318 ($2,818-3,818) a year (out/bill.json)** | The same, per year | 410-2, 410-4, 410-6, 410-9 | **about $3,500-6,000 a year**, plus a few hours of lockout inspection | Lift rentals $1,500-2,500; the in-unit hydrogen heads' share of calibration $1,000-2,500; a third of the 12 tray AirGradients replaced a year, about $900 |

**A cross-check, not a settlement:** the two machine-readable bill files the other agents are writing
(`out/bill_rows_1.json` and `out/bill_rows_2.json`, 456 rows when read at about 08:40 UTC, not yet de-duplicated)
sum to about $510,000 one-time, about $430,000 of it new to PR #318, and about $33,000 a year. Both fall inside the
ranges above.

PR #410's ten-year figure (410-9) is written out, not a placeholder; recompute it when the two VLM-only figures settle:
$0.62M (low) or $1.34M (high), plus the one-time figure and ten years of the yearly one, less $0.46M of floor.
