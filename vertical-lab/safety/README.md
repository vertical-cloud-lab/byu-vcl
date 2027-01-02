# The safety batch: index, one bill, one question list

2026-12-01. For [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303) and PR #318.

Eighteen safety PRs were merged into PR #318's branch on 2026-12-01: #483 (eyewash, showers, PPE and gowning, issue #452) and #470-#487, one per topic (issues #453-#469). Each wrote its own doc and, except #483, a placements file in this folder. This page is the one index for all of them: what each adds, one count and one spot per item, one combined bill and one merged list of questions.

**How they were folded in:**
- **Where everything goes:** [`../point_of_use_batch.py`](../point_of_use_batch.py) is the one registry. Each prop has a `settled=` note (as proposed, moved, or merged), and `ROWS_OFF_FLOOR` lists what is not a prop on #318's floor and why. Its checks are in [`../out/safety_batch.json`](../out/safety_batch.json): every prop clear, no floor cell cut off from a door, the farthest walk to one 16.5 m.
- **The plan:** [`../out/safety_layout.png`](../out/safety_layout.png).
- **One unit height:** the docs now use the model's 9.15 m Shuttles ([`out/heights_recheck.md`](out/heights_recheck.md)).
- **Other PRs:** [`handoffs.md`](handoffs.md) has the text PRs #344, #406, #410 and #331 need. Its `{{...}}` placeholders are filled from this bill ([below](#for-handoffsmd)).
- **Round 19:** PR #489's clashes on the 3,000 ft² layout's west wall are fixed in [`placements/`](placements/) (exit W south of the grade-level door, the SDS station past it, the gas bank 490 mm north), checked by [`small_layout_check.py`](small_layout_check.py) ([`out/small_3k_check.json`](out/small_3k_check.json)); `visitors.tsv` puts the gallery's glass in rack W's bay 0, as settled below; the roof's hydrogen heads are 5 / 7 / 9 by layout ([hydrogen-detection.md](hydrogen-detection.md) §4); the dock windows are asked for as PR #331's Kardex question 7 asks ([question 4](#for-kardex)). [`handoffs.md`](handoffs.md) opens with a round-19 block for #344, #489 and #331.
- **Round 20:** the gallery glazing is priced for the glass as settled, one rack bay (61 ft²) and its staff door (21 ft²), at the first proposal's $45-80/ft²: **$5,125 ($3,690-6,560)**, not $11,000 ($8,000-14,000) for 175 ft² ([`price_r20.py`](price_r20.py), line L329 in [`out/bill.json`](out/bill.json); [visitors.md](visitors.md) §8). #318's floor drops by $5,875, to **$615,044 ($445,864-787,957)** one-time; the yearly figure is unchanged. [`handoffs.md`](handoffs.md) opens with a round-20 block for #344 and #410.
- **The numbers here** come from [`out/bill.json`](out/bill.json) (every merged line, what it merges, the dropped rows and the arithmetic) and [`out/questions.json`](out/questions.json). Their inputs are the helpers' extractions: `out/bill_rows_1.json`, `out/bill_rows_2.json` (456 rows), `out/questions_1.json`, `out/questions_2.json` (198 questions) and `out/overlaps_1.md`, `out/overlaps_2.md`.

**The short totals** (USD, midpoints, with the docs' ranges; *ours* where we did the arithmetic):

| | One-time | Yearly |
| --- | --- | --- |
| **#318's floor, all of it** (cash) | **$615,044** ($445,864-787,957) | **$34,773** ($22,759-46,747) |
| of which already in PR #318 before the batch | $82,823 | $300 |
| of which new with the batch | $532,221 ($363,227-701,147) | $34,473 |
| of which building work (contractors' estimates) | $173,573 ($115,158-231,989) | $7,717 |
| Staff time on #318's floor, priced in round 18 at the rates below (not in the cash totals) | $76,236 ($42,671-109,802) | $92,932 ($57,317-128,548) |
| The electrical fit-out #481 places (the bay, T1 and T2, the panelboards), priced in round 18, not a safety cost: not in the totals | $60,244 ($46,827-73,660) | - |
| **Needs PR #344's building** (its rooms, at the 6,000 ft² layout) | **$20,407** ($16,701-24,113) | **$546** |
| Conditional (the ICP-MS station, an argon-balance forming gas, a roof without a ladder system...), not in the totals | $21,596 | $1,110 |
| Options, not in the totals: the static-dissipative floor ($8,000-21,000), the gallery screen | $15,050 ($8,400-21,700) | |

- "Already in PR #318" is $66,076 priced in #318's bills (the Class D set, the ABC units, the O₂ monitors, two G1902s and their valves, the 23 AirGradients) and $16,748 that #318 listed or drew but never priced (two floor drains and two plumbing runs, #371's two hood-base cabinets, the battery pail; and, priced in round 18, the used-filter can and the O₂ monitors' calibration kit).
- Round 18 priced the 102 lines round 17 had left without a price ([how, and what they came to](#priced-in-round-18)); none are left unpriced. Cash rose by $136,179 one-time and $8,716 a year. The staff time has its own row, and 3 of the lines, the electrical fit-out, stay outside the totals as round 17 ruled.
- Ten years of #318's floor, *ours*: $615,044 one-time plus $347,731 of yearly costs, about $962,776 in cash. Staff time adds about $1,005,558 over the ten years, $517,540 of it someone on call round the clock while the lab runs lights-out (L326).

## Topics

Each doc's own totals, as it gives them (before de-duplication).

| Topic | PR | Issue | Doc | Placements | What it adds | One-time (its doc) | Yearly (its doc) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| point-of-use | #483 | #452 | [point_of_use.md](../notes/point_of_use.md) | `point_of_use.py` | Eyewash and showers (a third G1902), two sinks with drench hoses, sand, spill kits, first aid, an AED, e-stops, PPE and gowning | $125,180, of which $56,704 was already in #318 ($68,476 new) | not totalled (gloves, mats) |
| gas-cylinders | #470 | #458 | [gas-cylinders.md](gas-cylinders.md) | [tsv](placements/gas-cylinders.tsv) | An 8-position gas bank with restraints, changeovers, point-of-use panels, a shut-off and excess-flow valve; N2-balance forming gas | $11,000-16,000; $2,500 more for an O2 sensor in Shuttle 2 | cylinder rental |
| hydrogen-detection | #471 | #464 | [hydrogen-detection.md](hydrogen-detection.md) | [tsv](placements/hydrogen-detection.tsv) | Roof and Shuttle-top hydrogen heads, a controller, amber horn/strobes, leak sensors and chilled-water valves, high exhaust | $30,000-60,000 before fans; fans $5,000-30,000 | $3,000-6,000 |
| respiratory-protection | #472 | #453 | [respiratory-protection.md](respiratory-protection.md) | [tsv](placements/respiratory-protection.tsv) | A respirator program: full faces, half masks, a PAPR, filters, a cabinet at the powder boundary, evaluations and fit tests | $6,300-7,000 | $2,500-4,000 |
| hand-wash-sinks | #473 | #462 | [hand-wash-sinks.md](hand-wash-sinks.md) | [tsv](placements/hand-wash-sinks.tsv) | Hand-wash sinks S1-S3, each with its own 4 gal heater, touch-free soap and towels | $5,000-11,000 (one sink, 3,000 ft²) | $5-15 a month |
| lockout-tagout | #474 | #455 | [lockout-tagout.md](lockout-tagout.md) | [tsv](placements/lockout-tagout.tsv) | Energy control: tray UPS switches, an isolation board per Shuttle, lockout valves, two lockout stations, procedures | $19,000-32,000 (two Shuttles) | inspections (staff time) |
| visitors | #475 | #468 | [visitors.md](visitors.md) | [tsv](placements/visitors.tsv) | A railed viewing bay, a gallery window, a visitor PPE station with reusable coats and conductive shoe covers | $2,400 without the glazing; glazing $3,700-6,600 (one bay and the staff door) | about $1,000 |
| sharps-broken-glass | #476 | #465 | [sharps-broken-glass.md](sharps-broken-glass.md) | [tsv](placements/sharps-broken-glass.tsv) | Broken-glass boxes, blade banks, dropped-vial kits on the B570 posts, cut gloves, coated jars | not totalled (rows: about $6,900) | not totalled |
| egress-and-emergency-info | #477 | #467 | [egress-and-emergency-info.md](egress-and-emergency-info.md) | [tsv](placements/egress-and-emergency-info.tsv) | Two exits at the aisle's ends, exit signs and emergency lights, pull stations, the fire alarm's lab side, maps, placards, a key box, a phone | $6,000-9,000 plus fire-alarm work at $1-7/ft² | $600-1,800 ($50-150 a month) |
| fire-blanket-burn-kit | #478 | #463 | [fire-blanket-burn-kit.md](fire-blanket-burn-kit.md) | [tsv](placements/fire-blanket-burn-kit.tsv) | Fire blankets and hydrogel burn kits at the hot stations, a burn-cooling hand spray and burn station, landing plates, hot-work gear | $4,300-5,300 (round 11); $5,400-6,400 with the scale-up | dressings at expiry |
| cold-storage-and-food | #479 | #459 | [cold-storage-and-food.md](cold-storage-and-food.md) | [tsv](placements/cold-storage-and-food.tsv) | A lab-safe fridge with an alarm, no-food signs and labels, a break room outside the lab | $2,400-2,900 on the lab side; $500-850 more for the break room | none given |
| exhausted-enclosures-combitac-exhaust | #480 | #461 | [exhausted-enclosures-combitac-exhaust.md](exhausted-enclosures-combitac-exhaust.md) | [tsv](placements/exhausted-enclosures-combitac-exhaust.tsv) | Exhausted tray enclosures, a duct dock beside the CombiTac, downcomers, floor headers, a wet collector and fans | no total; its rows sum to about $89,000-164,000 (ours) | $1,350 (the fan's power) |
| electrical-safety | #481 | #466 | [electrical-safety.md](electrical-safety.md) | [tsv](placements/electrical-safety.tsv) | The electrical bay on rack N, an arc-flash study, GFCIs, EPOs with shunt trips, the chargers' area, a fourth ABC unit | $8,000-27,000 on top of the fit-out | training |
| flammable-corrosive-storage | #482 | #457 | [flammable-corrosive-storage.md](flammable-corrosive-storage.md) | [tsv](placements/flammable-corrosive-storage.tsv) | A 45 gal flammable cabinet, a 12 gal base/oxidizer cabinet, trays, safety cans, spill kits | $5,900 new, plus $5,000 for #371's hood-base cabinets | checks and restocking |
| working-at-height | #484 | #456 | [working-at-height.md](working-at-height.md) | [tsv](placements/working-at-height.tsv) | A rented scissor lift, harnesses, a drop zone, training; nobody on a Shuttle's roof | $5,000-6,500; $2,000-5,000 more if the roof ladder lacks a system | $1,500-2,500 |
| powder-grounding-bonding | #485 | #460 | [powder-grounding-bonding.md](powder-grounding-bonding.md) | [tsv](placements/powder-grounding-bonding.tsv) | Bond plates at the docks, ground bars, lift ground shoes and bond lamps, tray strips, ESD shoes and testers | $15,000-29,000; the floor $8,000-21,000 (or $22,000-56,000) | not totalled |
| chemical-hygiene-plan | #486 | #454 | [chemical-hygiene-plan.md](chemical-hygiene-plan.md) | [tsv](placements/chemical-hygiene-plan.tsv) | The written plan, SOPs, an inventory with SDSs, labels, hood monitors and tests, training | $5,000-9,000 of hardware, mostly people's time | $800-3,800 |
| exposure-monitoring | #487 | #469 | [exposure-monitoring.md](exposure-monitoring.md) | [tsv](placements/exposure-monitoring.tsv) | A baseline exposure assessment by a CIH, periodic sampling, more AirGradients, medical surveillance | $25,000 (about $14,000 with the university's hygienist) | $1,500-4,000 |

## One count and one spot

Where two or more topics proposed the same thing, or the same spot. "Settled" is the registry's word
([`../point_of_use_batch.py`](../point_of_use_batch.py): `DOORS`, `RACK_OPEN`, `ZONES`, `ENTRIES`' `settled=`,
`ROWS_OFF_FLOOR`) and the bill's count. Coordinates are the scene's, in mm.

| Item | Proposed | Settled | Why |
| --- | --- | --- | --- |
| **Doors** | #477: exits W and E at the aisle's ends (36 in, in rack bays W1 and E1). #483: a people's door in the south wall (x 2,000-3,000). #475: a visitor door at x 4,150 | 3 doors: exit W (the main entrance) and exit E are the code exits; the people's door at x 2,500 is also the visitors' | Two doors 1.6 m apart off one corridor buy nothing |
| **Gallery and viewing bay** | #475: glazing in rack W's bays 1-2 (y -5,400 to -2,400); a railed bay x 1,900-6,400 | Glazing in rack W's bay 0 (y -9,124 to -6,457). The bay as proposed, the door at its west end, a post added at x 3,300 as the staff gate; belts up only for tours | #477's exit is in bay 1, and an exit can't lead out through the gallery room |
| **Electrical bay** | #481: rack N's bays 5-6 | As proposed. #477's north horn/strobe moves to the upright at x 5,458 | The bay takes the upright #477 used |
| **Isolation, disconnects, breakers** | #474: a P2 board per Shuttle on a floor frame at y +1.9 m, with the docks' breakers. #481: DS-1/DS-2 lowered on the Shuttles' backs; the docks' breakers in LP-N | 2 panels, one on each Shuttle's back: the lockable main is the disconnect, handle at about 1.5 m, with the valve rail. Lockout station A on Shuttle 1's. The breakers sit in LP-N and are counted once, inside #474's board figure | On #474's frame its face would be 0.9 m from T1's, under NEC's 36 in |
| **Lockout gear** | #474: stations A and B and ~30 kinds of device. #481: one kit | #474's: A on Shuttle 1's panel, B in the powder area. #481's kit dropped ($91) | #474's devices include it |
| **E-stops, EPO, pull stations** | #483: 5 e-stops on one network (door, west, east, north, hood). #481: 2 EPOs on posts of their own at (±11,300, -2,200). #477: 2 pull stations at the exits | 5 e-stops. The EPOs on #483's west and east e-stop posts: one emergency point at each end. Pull stations at the exits | Three jobs (stop the machines, cut the power, raise the fire alarm), two places |
| **Horn/strobes and alarms** | #477: 4 fire-alarm horn/strobes on the floor (+3 in PR #344's rooms). #471: 4-6 amber H2 horn/strobes. #379: 8 O₂ strobes. #483: 3 shower flow alarms. #475: a tour beacon | All kept: 4 fire, 2 amber H2 on the floor (racks W and E) + 2 outside the exits, 8 O₂, 3 flow alarms, the beacon | Different signals (decision 3). Their colours are a question ([FPE 6](#for-a-fire-protection-engineer)) |
| **Class D** | #379: 9 B570s (7 on posts, 2 on MiRs), 2 680Rs, 2 pails. #483 re-ran NFPA 10: none new | As #379 (in #318's bill, $34,500) | |
| **ABC extinguishers** | #379: 3 B456s. #483: none new (NFPA 10). #481: a fourth for the MiR chargers (IFC 309.5) | 4: #379's 3, and one on the fume hood's back, 2.6-4.3 m from the three chargers | IFC 309.5's 20 ft; #481's spot (-2,300, -12,150) was a dead end behind the machining cell |
| **Showers and eyewash** | #379: 2 G1902s (the hood; the ICP-MS station's). #483: 3 (the hood, the east end built anyway, the west end), eyewash bottles. #478: a burn-cooling hand spray. #473: a deck eyewash on S2, optional | 3 G1902s (2 already in #318), the bottles, #478's G5025 hand spray on the hood's G1902. No deck eyewash | Decisions 5 and 8 |
| **Hand-wash sinks** | #483: 2 sinks with drench hoses (west at (-11,783, -3,000); the door at (4,300, -12,800)) on its 120 gal heater. #473: S1 at the exit (one at 3,000 ft²), S2 at the powder room and S3 at receiving in larger buildings, each on its own 4 gal heater | 2 on #318's floor. S1 is the people's-door sink, with #473's accessible fixture (sensor faucet). The west sink is the powder boundary's, #483's knee-valve sink. Each has its own 4 gal heater, ASSE 1070 valve, touch-free soap and towels, a step can, a GFCI and #483's drench hose. S2 and S3 are PR #344's rooms | Hand-wash water kept apart from the emergency water (#473's question 4). #483's door-sink fixture dropped ($376) |
| **Heaters and plumbing** | #483: a 120 gal, 140 °F heater ($9,000), 5 runs at $2,500, 3 drains at $3,000. #473: $3,000-8,000 of plumbing per sink | The 120 gal heater serves the emergency units only, sized as #483 has it ([EHS 15](#for-ehs)). 3 runs to the G1902s; #473's per-sink plumbing for the 2 sinks. #483's 2 sink runs dropped ($5,000) | The same branch, trap and drain, counted once. The door sink's drench hose still needs a tempered feed: unpriced |
| **Chemical spill kits** | #483: 1 (KIT311 and Spill-X) behind the hood. #482: 2 SKH-20s (between its cabinets; the ICP-MS station). #486: 2, unpriced | 1 at (410, -9,300), between the two cabinets; 1 more only with the ICP-MS station (conditional) | Decision 4. #483's kit priced ($1,232); #482's $50 a year of restock kept on it |
| **Powder spill kits and scoops** | #483: 2 metal-powder kits (by the north-west ESD stand; west of the EOS), each with an Ampco aluminium-bronze scoop. #485: 2 scoops on clip leads, one per alloy family. floor_cleaning: a StaticTec brush and pan per family (ordered) | #483's 2 kits. Their scoops are #485's, with the clip lead added. #485's scoops dropped ($553). The StaticTec sets go in #476's dropped-vial kits | One scoop per kit |
| **Dropped-vial kits** | #476: 3, on the B570 posts | 3: the rePowder's, between the Shuttles, the Aconity's posts | Decision 6 |
| **Oil spill kit** | #483: 1 at the machining cell | As proposed | |
| **Fire blankets and burn kits** | #483: "no fire blankets"; 1 burn kit on the clean-side board. #478: a blanket and a hydrogel kit on each hot station's post (4, or 6 with the EOS and Meltio) | 6 blankets and 6 kits on the posts at the rePowder, between the Shuttles, the Aconity, the DED, the EOS and a new post at the Meltio cell. #483's kit stays: 7 burn kits. The burn station and its stool on the hood's back | Decision 5; #483's "no fire blankets" superseded |
| **Landing plates** | #478: 3 (rePowder, Aconity, DED); 5 with the EOS and Meltio | 4: behind the Aconity, behind the DED, at the EOS; the rePowder's on its own bench | #478's spots closed the passages by the Aconity and the DED |
| **First aid** | #483: 2 Class B cabinets. #478: 1 at the burn station. #476: a kit with laceration supplies | #483's 2, with #476's supplies in them. #478's cabinet dropped ($187) | Decision 6 |
| **Staff PPE** | #483: 3 boards (door, west, machining), glasses, gloves, coats, goggles, shields, aprons, cryo and aluminized sets. #476: 24 pairs of cut gloves (kits, packaging). #487: an earplug dispenser at the rePowder | All kept. #483's 6 pairs of cut gloves stay at the machining board, #476's in the kits and at packaging. #483's earplugs at the machining board, #487's on a post at the rePowder | Different places |
| **Visitor PPE** | #483: 6 over-the-glasses specs and 25 disposable polypropylene coats at the door. #475: a station with 24 specs, 12 reusable coats, 150 pairs of conductive shoe covers. #485: 10 heel grounders for visitors | #475's station at the people's door. #483's specs and coats dropped ($96). The heel grounders stay, for occasional staff | Polypropylene charges up and melts (#475); decision 10 |
| **ESD gear** | #483: 8 FR antistatic coveralls, 6 wrist straps, a wrist-strap and footwear tester at the clean-side board, 12 cartons of tacky mats a year, 4 stands, 4 glove bins. #485: 2 footwear testers (the powder room's door; the floor's powder zones), 8 pairs of shoes a year, 10 heel grounders | #483's set, #485's shoes and grounders. One tester on #318's floor (#483's); #485's other goes to PR #344's powder room. #485's floor tester dropped ($511) | The floor's powder-zone tester and #483's are the same one (our reading) |
| **Respirators** | #472: a cabinet with a PAPR shelf at the boundary's clean side (2 cabinets from 6,000 ft²), a wash station, a used-filter can, 2 signs | The cabinet on rack W beside #483's west board, the PAPR shelf on top; the used-filter can at the north-west ESD stand; the wash station and the fit-test kit in PR #344's gowning or control room | Decision 9 |
| **Medical evaluation and fit test** | #472: 3 wearers, $81 + $300 a year. #487: $275 a year | Billed once, #472's. #487's dropped ($275 a year) | Decision 9 |
| **Cabinets** | Flammable 45 gal (#482, at x -2,050); corrosives 12 gal (#482, at x -550); the hood's two base cabinets (#371); the ICP-MS acid cabinet; a gas cabinet (#470: none, $2,695 with an argon blend); respirator (#472); fall-protection gear (#484); lockout stations (#474) | Flammable and corrosives in the chemical corner behind the hood, (410, -8,380) and (410, -10,020); #371's base cabinets as they are; the ICP-MS's with that station; no gas cabinet; respirator on rack W; the gear cabinet off the floor; lockout A and B | #482's spots were in #481's chargers' 3 ft no-storage area |
| **The fridge** | #479: 1 at (200, -9,100) | 1 at (410, -10,720), the chemical corner's south end, door to the walkway | Its spot was inside the machining cell |
| **Sharps boxes** | #476: the glass box, tip box and a blade bank in the hood-DED walkway; a benchtop box at packaging; the machining set from 6,000 ft² | Boxes and blade bank behind the hood; a shelf behind the packaging bench; the machining cell's chip bins, hooks, insert can and blade bank counted inside the cell | The walkway stays clear; the machining cell is on #318's floor |
| **AirGradients** | Round 14: 23. #487: 3 more (the machining cell; outside the powder room's door; the clean side). #485: 1 in the powder room for RH | 23 + 1 at the machining cell on #318's floor; the other 3 on PR #344's line | Decision 15 |
| **O₂ detection** | #379: 8 PureAire units. #470: the manifold's moves to the plant room (PR #344); 1 inside Shuttle 2 if helium rides on tray M | 8 carried; 1 inside Shuttle 2 ($2,500), since tray M carries the XRF's helium | Decision 12 |
| **H₂ detection** | #471: 4-7 roof heads (4 firm), 2 in the Shuttles' tops. #470: a detector only with an argon blend. #484: calibration tubes per roof head | 6 roof heads (as drawn), 2 Shuttle heads; #471's adapters and #484's tubes are one item, 6 at $200. In the three small layouts (PR #489), round 19 settles 5 / 7 / 9 roof heads, the glovebox's counted firm as drawn here ([hydrogen-detection.md](hydrogen-detection.md) §4) | Registry; one item, priced once |
| **Gas bank and valves** | #470: 8 positions at x -10,350, 4 point-of-use panels, a hand truck. #474: ~25 lockout valves, some at the same drops | As proposed for the bank; the truck chained at its north end. The four point-of-use panels on posts of their own behind their machines (#470's spots at the argon drops were inside the glovebox and the Aconity: the set-up movie's audit). One valve per drop is enough: buy #470's panel valves as #474's lockable ones | Not reconciled in dollars (up to 4 × $75-95) |
| **Grounding** | #485: 6 new bond plates (13 at the atomizer already), 7 ground bars, lift shoes and bond lamps, 11 tray strips | 6 plates (sieving cell, both openings, Aconity, glovebox, DED); bars and lamps on each opening's side post (between the posts they would be in the trays' way: the set-up movie's audit) and bars on 5 Class D posts; 8 strips (3 dropped, $90) | Decision 11; trays P, Q, S exist only with 10.5 m units |
| **Exhaust headers** | #480: the DN100 and 5 in headers across the floor | They rise at each Shuttle's back corner and cross the north corridor at 2.7 m | Nothing lies across a walkway; about the same cost (decision 13) |
| **Shuttle service panels** | #484: clear floor beside each Shuttle's swinging panel | Round 18, measured (`point_of_use_batch.py panels`, [`out/service_panels.json`](../out/service_panels.json), [plan](../out/service_panels.png)): the sieving cell and the Aconity stand only at the front of the outer sides. The back 2.50 m of Shuttle 1's west side (of 3.12 m) is clear 1 m deep; the back 1.87 m of Shuttle 2's east side is clear 800 mm deep (0.72 m of it 1 m deep, past the Aconity's ESD stand). The 800 mm gap between the units is clear for 2.35 m. Kardex publishes no figure, so nothing moved: Kardex question 2 | Decision 14 |
| *Signs:* NFPA 704 placards | #483: 3 (the people's door, the clean-side board, the building's outside door). #477: 2, outside the exits. #470: 1 at a plant room | 4 on #318: outside exits W and E (#477), the people's door and the clean side (#483). #483's outside-door one dropped ($92). The plant room's on PR #344's line | One placard per door |
| *Signs:* evacuation maps | #483: 2 framed (door, west board). #477: 2 in holders, at the exits | 3: the two exits (#477) and the people's door (#483). #483's west-board map dropped ($30) | It hung 5 m from exit W's |
| *Signs:* exit signs and emergency lighting | #483 names them, unpriced. #477: 2 exit, 4 directional, 8 drivers in the high bays, 2 wall packs | #477's | |
| *Signs:* door cards, key box, assembly point | #477 | As proposed, outside the doors | |
| *Signs:* eyewash, hand wash | #483: 3 EMERGENCY SHOWER / EYE WASH (sinks, bottles). #473: HAND WASH ONLY, one per sink | 3 and 2 | Both on each sink: different messages |
| *Signs:* PPE, ESD, no water | #483: 3 glasses-required, 4 ESD, 4 no-water. #475: its bay sign among 9 route signs | All kept | |
| *Signs:* fire blanket and burns | #478: one on each blanket and kit | 12 | |
| *Signs:* no food or drink | #479: 1 per person door into the lab (1 drawn) | 3: exits W and E (drawn on their panels) and the people's door (#483's board) | #479's own rule, three doors |
| *Signs:* gas | #470: COMPRESSED GAS and EMPTY CYLINDERS over the bank; status tags | As proposed | |
| *Signs:* electrical and lockout labels | #481: 16 arc-flash labels and 14 small; the bay's sign; TWO SOURCES on trays. #474: energy-source labels on every panel, tray and Shuttle; 40 placards | #481's arc-flash labels and sign; #474's labels and placards. #481's TWO SOURCES dropped ($120) | The same need |
| *Signs:* respirators, robots, laser, chemicals | #472: 2. #483: 2 AMR crossing, 2 AGV, the LSO's laser kit. #486: designated-area signs, the ductless hood's list, vessel signs, ~50 SDS QR codes (with #483's 3) | All kept; #483's QR codes are 3 of #486's 50 | |
| *Floor tape* | #477: exits' keep-clear. #475: the bay. #481: 7 working spaces, 3 charging areas. #483: dock boxes, the crossing. #379: its roll | All kept: different floor | |

## The combined bill

One line per item, after the merges above; every line and what it merges is in [`out/bill.json`](out/bill.json) (`lines`). Midpoints, with the docs' ranges in brackets where they give one. "In #318" is what PR #318's bills or scene had before the batch; "new" is what the batch adds. Building work and programmes #318's floor needs are on its line, even where they sit off the floor (the roof fans, the collector outside, the visitor station in the corridor).

| Group | What | One-time, in #318 | One-time, new | One-time, all | Yearly, in #318 | Yearly, new | Yearly, all |
| --- | --- | --- | --- | --- | --- | --- | --- |
| water and first aid | 3 G1902s and valves, flow alarms, 3 drains and runs, the 120 gal heater, 2 sinks fitted out, drench hoses, first aid, AED, burn kits and the burn station | $15,082 | $46,206 | $61,288 ($54,693-67,882) | - | $926 | $926 ($304-1,508) |
| fire | Class D set, 4 ABC, sand, 6 blankets, landing plates, the fire alarm's lab side, hot-work blankets, the battery pail; round 18 priced 2 more | $35,169 | $17,113 | $52,282 ($43,036-61,528) | - | $1,542 | $1,542 ($632-2,452) |
| PPE, gowning and respiratory | #483's boards, glasses, gloves, coats, ESD gear, #485's shoes and grounders, respirators and the PAPR; round 18 priced 3 more | $84 | $15,880 | $15,964 ($14,650-17,210) | - | $5,784 | $5,784 ($5,122-6,447) |
| chemical storage and spills | the two cabinets, #371's base cabinets, trays, cans, one acid/caustic kit, powder and oil kits, the fridge, SDS and labels; round 18 priced 4 more | $4,993 | $12,448 | $17,441 ($17,006-17,876) | - | $328 | $328 ($228-428) |
| sharps | glass and tip boxes, blade banks, 3 dropped-vial kits, cut gloves, chip bins, 753 coated jars; round 18 priced 3 more | - | $7,108 | $7,108 ($5,863-8,352) | - | $294 | $294 ($188-400) |
| gas | the bank's brackets, changeovers, 4 panels, excess-flow valve, hand truck, labels, rental; round 18 priced 6 more | - | $14,021 | $14,021 ($11,818-16,224) | - | $871 | $871 ($580-1,161) |
| electrical and lockout | isolation boards with the disconnects, tray switches, valves, stations, locks, EPOs, e-stops, GFCIs, labels; round 18 priced 5 more | - | $43,518 | $43,518 ($28,340-58,697) | - | $150 | $150 (as given) |
| egress and emergency information | exit and directional signs, emergency drivers, maps, placards, key box, phone, cameras, UPS, floor tape; round 18 priced 4 more | - | $45,442 | $45,442 ($23,770-67,114) | - | $454 | $454 ($334-574) |
| visitors | the gallery glazing, stanchions, the PPE station, signs, the beacon | - | $7,513 | $7,513 ($6,078-8,948) | - | $991 | $991 ($783-1,199) |
| monitoring and detection | #379's O2 monitors, the 23 AirGradients plus 1, 6 roof and 2 Shuttle H2 heads, controller, alarms, leak sensing, Shuttle 2's O2 sensor; round 18 priced 1 more | $27,050 | $42,984 | $70,034 ($59,655-84,213) | - | $2,152 | $2,152 (as given) |
| grounding and static | 6 bond plates, 7 ground bars, straps, clamps, lift shoes, 8 tray strips, meters, liners; round 18 priced 3 more | - | $27,784 | $27,784 ($20,331-35,236) | $300 | - | $300 (as given) |
| exhaust | tray enclosures and canopies, monitors, ports, 10 duct docks, downcomers, headers, the wet collector and fans, H2 roof fans and Shuttle vents, the hood monitor; round 18 priced 7 more | - | $184,867 | $184,867 ($114,356-255,378) | - | $2,878 | $2,878 ($2,070-3,686) |
| working at height | harnesses, lanyards, drop zone, hard hats, tethers, gear cabinet, lift rental; round 18 priced 1 more | - | $1,867 | $1,867 ($1,847-1,887) | - | $3,098 | $3,098 ($1,862-4,334) |
| programmes | the CIH baseline and sampling, arc-flash study, training, medical, hood tests, H2 calibration, SDS service; round 18 priced 60 more | $445 | $65,471 | $65,916 ($44,420-87,412) | - | $15,006 | $15,006 ($8,054-21,958) |
| **#318's floor** |  | **$82,823** | **$532,221** | **$615,044** ($445,864-787,957) | **$300** | **$34,473** | **$34,773** ($22,759-46,747) |
| **Needs PR #344's building** | S2 fitted out, the break room's fridge, the powder room's balance enclosure, AirGradients, footwear tester, respirator cabinet and signs, the respirator wash station and fit-test kit, the lift bay, the plant room's placard and bollards, the powder room's alarm device | - | **$20,407** | **$20,407** ($16,701-24,113) | - | **$546** | **$546** |

- **Notes on "in #318":** of its $82,294, $16,218 was never priced in #318's bills: the two floor drains and plumbing runs (#483's estimates, $11,000), #371's hood-base cabinets (#482's, $4,993) and the battery pail (#481's CellSafe, $225). The two G1902 mixing valves are at #483's $1,073.04 each; `notes/safety.md` had them at $994. The yearly $300 is #485's conductive liners, which the vacuum SOP already used. #318's 23 AirGradients are in #318, but their $2,000 a year of replacements is new (#487).
- **The ranges are wide where the docs are:** the roof fans ($5,000-30,000), the fire-alarm work ($3,000-21,000), the duct docks ($20,000-35,000) and the exposure baseline ($14,000-25,000) make most of the spread.
- **PR #344's line** counts each room's items once, at the 6,000 ft² layout. PR #344's 13-unit array is not in it: aspirating hydrogen detection ($15,000 a detector, one per 3-4 units), 352 tray switches ($88,000-141,000), 11 more isolation boards, 13 fire-alarm inputs and 26 more arc-flash labels (#471, #474, #477, #481).

**The largest lines on #318's floor:**

| Line | Item | One-time | In #318? |
| --- | --- | --- | --- |
| L018 | Class D: 9 Amerex B570s (7 on posts, 2 on the MiR250s), 2 Amerex 680Rs, 2 Super… (point-of-use) | $34,500 (as given) | yes, priced |
| L395 | Duct dock: 2 in nose, conductive lip seal, two 16 mm cylinders, NC damper, flow… (exhausted-enclosures-combitac-exhaust) | $27,500 ($20,000-35,000) | new |
| L401 | Wet collector for aluminium dust, about 640 m³/h (or 2 of about 350 m³/h) (exhausted-enclosures-combitac-exhaust) | $25,000 ($20,000-30,000) | new |
| L021 | Oxygen monitors: 8 PureAire 99028 with strobes, posts, signs (point-of-use) | $21,760 ($21,760-25,560) | yes, priced |
| L268 | Roof-deck hydrogen heads, %LEL, catalytic bead or MPS, calibrated on hydrogen (hydrogen-detection) | $21,000 ($15,000-27,000) | new |
| L253 | Dust hazard analysis (DHA) by a qualified person, before commissioning… (powder-grounding-bonding) | $20,219 ($12,957-27,481) | new, priced in round 18 |
| L303 | Personnel exit doors, 36 in, side-hinged, free egress (egress-and-emergency-info) | $19,865 ($9,176-30,554) | new, priced in round 18 |
| L348 | Baseline exposure assessment by a CIH: air (ten metals), wipes, IPA; design… (exposure-monitoring) | $19,500 ($14,000-25,000) | new |

### The arithmetic, and what was dropped

| Step | One-time | Yearly |
| --- | --- | --- |
| The 456 extracted rows, as the docs count them | $509,754 | $33,285 |
| less 26 rows (or parts of rows) dropped as duplicates or not a safety cost (below) | -$7,415 | -$6,515 |
| less rows moved to conditional, as extracted | -$5,168 | -$410 |
| less options, as extracted (the dissipative floor, the gallery screen) | -$15,050 | |
| less rows moved to PR #344's line, as extracted | -$11,083 | |
| plus 23 count changes on #318's floor (below) | $13,702 | -$302 |
| plus 99 of the 102 lines round 17 left unpriced, priced in round 18 (cash; the staff time and the 3 fit-out lines apart) | $136,179 | $8,716 |
| plus the gallery glazing repriced in round 20: one rack bay of glass and the staff door, 82 ft², not the first proposal's 175 ft² | -$5,875 |  |
| **= #318's floor** | **$615,044** | **$34,773** |
| PR #344's line: the moved rows at its counts ($12,313) plus lines built from the rows' unit prices for its rooms ($8,094) | $20,407 | $546 |

**Dropped** ($7,415 one-time, $6,515 a year):

| Row | Topic | Item | Count | One-time | Yearly | Why |
| --- | --- | --- | --- | --- | --- | --- |
| a007 | #483 | Plumbing runs, hot and cold (or tempered) water to each fixture, drain | 2 of 3 | $5,000 | - | duplicate: #473's per-sink plumbing (branch, drop, trap, vent, waste) replaces #483's two sink runs; #483's run to the west G1902 stays (decision 8) |
| a009 | #483 | Hands-free stainless hand-wash sink, knee valve, wall mounted | 1 of 2 | $376 | - | duplicate: the door sink is #473's S1, the accessible one (ADA §606: sensor faucet); #483's knee-valve sink stays at the powder boundary (west) only (decision 8) |
| a037 | #483 | NFPA 704 placard, 15 in rigid | 1 of 3 | $92 | - | duplicate: #483's placard on the building's outside door is #477's placard outside exit W; #483's at the people's door and the powder area's clean side stay |
| a042 | #483 | Evacuation map, printed and framed | 1 of 2 | $30 | - | duplicate: #477's 11 x 17 in maps hang at both exits; #483's west-board map is 5 m from exit W's. #483's map at the people's door stays |
| a049 | #483 | Over-the-glasses visitor specs (Uvex Ultra-spec 2001 OTG) | 6 | $57 | - | superseded: #475's 24 visitor over-the-glasses specs replace #483's 6 (decision 10) |
| a066 | #483 | Disposable visitor lab coats, polypropylene, box of 25 (Uline S-10483) | 1 | $39 | - | superseded: #475's 12 reusable visitor coats replace #483's disposable polypropylene ones, which charge up and melt (decision 10) |
| a072 | #483 | Noise survey of the machining cell (the lathe, the blow-off) | 1 | - | - | same survey (unpriced in #483): #487's noise survey, inside the baseline's cost |
| a074 | #483 | SDS station: a QR code to the SDS folder on each board | 3 | - | - | same item (unpriced): #486's SDS QR codes, about 50, include #483's three boards |
| a076 | #483 | Exit signs (not modelled; for the building) | - | - | - | same item (unpriced in #483): #477's exit signs |
| a077 | #483 | Emergency lighting (not modelled; for the building) | - | - | - | same item (unpriced in #483): #477's emergency drivers and wall packs |
| a078 | #483 | Fire alarm pull stations (not modelled; for the building) | - | - | - | same item (unpriced in #483): #477's pull stations |
| a082 | #472 | Exposure assessment: objective data now, air sampling at commissioning | 1 | - | - | same survey (unpriced in #472): #487's baseline exposure assessment by a CIH |
| a116 | #486 | Acid and caustic spill kit | 2 | - | - | duplicate (unpriced): #486's two acid/caustic kits are the hood's kit (decision 4) and the ICP-MS station's (conditional) |
| a204 | #482 | Chemical spill kit, 20 gal drum, with acid and base neutralizer, betwe | 1 | $270 | - | duplicate: one acid and caustic kit for the hood and the cabinets, #483's KIT311 with Spill-X (decision 4); #482's $50 a year of restock is kept on that kit's line |
| a241 | #470 | Microbulk argon tank on its own pad, filled and rented by the supplier | 1 | - | $6,240 | not a safety cost: the microbulk argon tank is the gas supply, costed in PR #344's facility/utilities.md (gas-cylinders.md says so) |
| a265 | #485 | Tray ground strip: bare 304 stainless flat bar, about 25 x 3 mm, along | 3 of 11 | $90 | - | height: trays P, Q and S exist only with 10.5 m Shuttles; the model's 9.15 m units have 8 powder trays (the row's own note) |
| a269 | #485 | Conductive, spark-resistant spill scoop (aluminium bronze, FM approved | 2 | $553 | - | duplicate: the aluminium-bronze scoop is in each of #483's two metal-powder spill kits (Ampco S-43); add #485's clip lead to it (unpriced). floor_cleaning's StaticTec brush and pan (already ordered) go in #476's dropped-vial kits |
| a276 | #485 | Footwear tester (static-dissipative footwear) at each entry to the pow | 1 of 2 | $511 | - | duplicate: on #318's floor the powder zones' tester is #483's Desco 19282 at the clean-side board; #485's second tester (the powder room's door) goes to PR #344's line |
| b012 | #473 | Deck-mounted eyewash on S2 (optional) | 0 | - | - | not added (decision 8): #473's optional deck eyewash on S2; #483's drench hoses stay |
| b046 | #476 | First-aid kit with laceration supplies (ANSI Z308.1-2021 Class B) | - | - | - | merged (no total in the row; $88 a kit): #476's laceration supplies go into #483's two Class B cabinets, no new cabinet (decision 6) |
| b096 | #475 | Visitor door in the south wall, with a vision panel and a closer | 1 | - | - | merged (unpriced): the visitors' door is #483's people's door (decision 1) |
| b105 | #487 | Respirator medical evaluation and fit test (yearly) | 2 | - | $275 | duplicate: the respirator medical evaluation and fit test are billed once, in respiratory-protection (decision 9) |
| b127 | #481 | TWO SOURCES labels on the powered trays | 24 | $120 | - | duplicate: #474's P8 labels every panel, tray and Shuttle's energy sources, which is the need #481's TWO SOURCES tray labels meet |
| b128 | #481 | Lockout devices: breaker lockouts, plug lockouts, personal locks, tags | 1 | $90 | - | duplicate: #474's two lockout stations, padlocks, lock-offs and devices cover #481's kit |
| b138 | #481 | Voltage tester with a proving unit for qualified persons | - | - | - | duplicate (unpriced): #474's two voltage testers and proving units |
| b143 | #478 | General first-aid cabinet, ANSI Z308.1 Class B | 1 | $187 | - | duplicate: #483's two Class B first-aid cabinets cover first aid (decision 6); #478 listed its cabinet only because no other issue covered first aid |

**Count changes on #318's floor** (the registry's or a decision's count, against the row's):

| Line | Row | Item | Count | One-time | Yearly |
| --- | --- | --- | --- | --- | --- |
| L104 | a111 | Hood airflow monitor with local and remote (dashboard) alarm | 3 -> 1 | -$2,410 | - |
| L106 | a113 | Hood tests: ASHRAE 110 tracer gas as installed, then face ve | 4 -> 2 | - | -$700 |
| L174 | a186 | Calibration tubes, or sample-draw detection, for any gas-det | None -> 6 | +$1,200 | - |
| L225 | a251 | Sign 'No eating or drinking in this area', 14 x 10 in alumin | 1 -> 3 | +$37 | - |
| L259 | b003 | Point-of-use water heater, 4 gal, 120 V, 1.44 kW | 1 -> 2 | +$220 | +$18 |
| L260 | b004 | Thermostatic mixing valve, ASSE 1070, set to about 105 °F | 1 -> 2 | +$210 | - |
| L261 | b005 | Touch-free soap dispenser | 1 -> 2 | +$132 | +$195 |
| L262 | b006 | Touch-free paper towel dispenser (no air dryer) | 1 -> 2 | +$111 | +$180 |
| L263 | b007 | Step-on waste can, 18 gal | 1 -> 2 | +$165 | - |
| L264 | b008 | Signs: HAND WASH ONLY on each sink; NOT FOR HAND WASHING on  | 1 -> 2 | +$15 | - |
| L265 | b009 | Plumbing per sink: cold branch and drop, trap, vent or AAV,  | 1 -> 2 | +$5,500 | - |
| L266 | b011 | 120 V GFCI receptacle per sink | 1 -> 2 | +$550 | - |
| L268 | b014 | Roof-deck hydrogen heads, %LEL, catalytic bead or MPS, calib | 4 -> 6 | +$7,000 | - |
| L289 | b035 | Blade container (blade bank) | 2 -> 3 | +$18 | +$18 |
| L296 | b042 | Lidded steel chip bins, one per metal plus a spare of each | 0 -> 4 | +$96 | - |
| L297 | b043 | Chip hooks | 0 -> 2 | +$75 | - |
| L352 | b102 | AirGradient ONE, new: the machining cell, outside the powder | 2 -> 1 | -$230 | -$77 |
| L355 | b108 | Baseline medical exam with spirometry for each powder worker | None -> 2 | +$110 | - |
| L378 | b139 | Fire blanket, wool, about 66 × 90 in, quick-release pouch | 4 -> 6 | +$220 | +$44 |
| L379 | b140 | Hydrogel burn kit, small: 12 × 16 in face mask, 4 × 16 and 4 | 4 -> 6 | +$233 | +$20 |
| L383 | b145 | Landing plate: four firebricks in a steel tray on a steel st | 3 -> 4 | +$220 | - |
| L384 | b146 | Signs: FIRE BLANKET - NOT FOR METAL FIRES; BURNS - COOL AT T | 8 -> 12 | +$80 | - |
| L385 | b147 | New post at the Meltio cell (as notes/safety.md's: 1-5/8 in  | 0 -> 1 | +$150 | - |

### Conditional and options (not in the totals)

| Line | Item | Count | One-time | Yearly | Only if |
| --- | --- | --- | --- | --- | --- |
| C001 | Hood airflow monitor with local and remote (dashboard) alarm, one per  (#486) | 2 | $2,410 | - | the ICP-MS hood (with that station) and the BN coating hood (both on the floor plan since round 21 V2; still listed here, not in the totals) |
| C002 | Hood tests: ASHRAE 110 tracer gas as installed, then face velocity and (#486) | 2 | $350 each | $700 | the ICP-MS and BN coating hoods' yearly tests |
| C003 | Ladder safety system on the roof-access fixed ladder: 40 ft cable kit (#484) | 1 | $799 | - | only if the building's roof ladder or hatch lacks a ladder system or guardrail |
| C004 | Ladder safety system sleeve, one per climber (#484) | 2 | $1,381 ($1,230-1,532) | - | only if the building's roof ladder or hatch lacks a ladder system or guardrail |
| C005 | Roof-hatch guardrail with a self-closing gate (#484) | 1 | $1,868 ($1,675-2,060) | - | only if the building's roof ladder or hatch lacks a ladder system or guardrail |
| C006 | Skylight screens on the way to rooftop units (#484) | - | $460 each | - | count on the building tour |
| C007 | Room cameras, if any are added, on columns or walls at 12-14 ft over a (#484) | 0 | unpriced | - | room cameras, if any are added |
| C008 | The ICP-MS hood's ventilated acid cabinet (HEMCO base): concentrated H (#482) | 1 | unpriced | - | ICP-MS station: its acid cabinet (in that station's price, on request) and trays |
| C009 | Polyethylene trays in the ICP-MS hood's acid cabinet: one for concentr (#482) | 2 | $284 | - | ICP-MS station: its acid cabinet (in that station's price, on request) and trays |
| C010 | Chemical spill kit, 20 gal drum, with acid neutralizer, at the ICP-MS  (#482) | 1 | $270 | $50 | ICP-MS station: its own acid spill kit, only when the station is built (decision 4) |
| C011 | Wall bracket with chain, one-cylinder: two each for the ICP-MS's 180 L (#470) | 4 | $283 | - | ICP-MS station: its dewar, dolly, brackets, helium and rental |
| C012 | Dewar dolly for the ICP-MS's 180 L liquid-argon dewar (#470) | 1 | $283 | - | ICP-MS station: its dewar, dolly, brackets, helium and rental |
| C013 | Ventilated (exhausted) gas cabinet, one cylinder (#470) | 1 | $2,695 | - | only with an argon-balance forming gas; both #470 and #471 recommend the nitrogen blend |
| C014 | Hydrogen detector close above the forming-gas cylinder (#470) | 1 | $349 | - | only with an argon-balance forming gas |
| C015 | Liquid-cylinder rental for the ICP-MS's 180 L dewar, while it stays (#470) | 1 | unpriced | $360 | ICP-MS station: its dewar, dolly, brackets, helium and rental |
| C016 | ICP-MS 180 L liquid-argon dewar, a new one every 2-3 weeks, until the  (#470) | 1 | unpriced | - | ICP-MS station: its dewar, dolly, brackets, helium and rental |
| C017 | Small helium cylinder for the ICP-MS's collision cell (skip the option (#470) | 1 | unpriced | - | ICP-MS station: its dewar, dolly, brackets, helium and rental |
| C018 | Operational permit for a flammable compressed gas: only if the forming (#470) | 0 | unpriced | - | only with an argon-balance forming gas |
| C019 | S3: receiving sink (as S2) (#473) | 1 | $670 ($320-1,020) | - | S3, receiving's sink: only if receiving's door is an everyday way out (PR #344's buildings) |
| C020 | Gray-water pump, only where the slab can't be cut (#473) | 2 | $2,640 ($1,580-3,700) | - | only where the slab can't be cut (per sink) |
| C021 | Hearing protection for visitors in the bay, only if it measures over 8 (#475) | 0 | unpriced | - | only if the air or noise results call for it |
| C022 | Follow-up exam if the respirator questionnaire calls for one (#487) | 0 | $55 each | - | only if the air or noise results call for it |
| C023 | Audiograms: a baseline, then yearly (#487) | 0 | $50 each | - | only if the air or noise results call for it |
| C024 | Urinary nickel (biological monitoring), only if the air calls for it (#487) | 0 | $103 each | - | only if the air or noise results call for it |
| C025 | Cr(VI) medical surveillance (#487) | 0 | unpriced | - | only if the air or noise results call for it |
| C026 | NOISE sign and earplug dispenser at the plant, only if the survey find (#487) | 1 | $290 | - | only if the noise survey finds 85 dBA at the plant |
| C027 | Special-purpose GFCI (UL 943C) on a 400 V wet load (#481) | 1 | $4,100 | - | 0-1: a special-purpose GFCI on a 400 V wet load |
| C028 | Lithium-ion charging cabinet (#481) | 1 | $3,275 ($2,950-3,600) | - | 0-1: a lithium-ion charging cabinet |
| O001 | Static-dissipative seamless epoxy floor with a copper grounding grid u (#485) | 1400 | $14,500 ($8,000-21,000) | - | decision 11: the ESD floor is a building finish, listed as an option with its range; nothing if the bare slab measures u |
| O002 | Gallery screen (optional): the dashboard and the VLMs' stream cameras (#475) | 1 | $550 ($400-700) | - | #475 calls the gallery screen optional |

Also conditional: fire-rated gallery glazing, if the west wall is a fire barrier ($12,300-24,600 instead of the $3,690-6,560 in the bill; #475's question 1), and a second cryogen PPE set with the ICP-MS station ($632, #483).

### Priced in round 18

Round 17 left 102 lines on #318's floor without a price. Round 18 priced every one, at the same midpoint-and-range convention, from the pages linked in [`out/pricing_r18.json`](out/pricing_r18.json) and merged by [`price_r18.py`](price_r18.py) (each line's `urls`, `vendor`, `price_basis` and `cost_kind` in [`out/bill.json`](out/bill.json)).

- **Staff time** (in-house hours: writing, inspecting, training, drills, on call) is priced by role and kept out of the cash totals, as round 17's yearly figure was "before people's time":
  - safety and administrative time at $59.84-77.54 an hour: BLS OEWS May 2025, SOC 19-5011, the Provo-Orem median ($39.60) and 75th percentile ($51.32), times 1.511 for BYU's payroll benefit rate for regular staff (51.1 %, its 2025 rate sheet; BLS ECEC's private-college figure, 45.8 % of wages, is the cross-check);
  - controls and software programming $89.19/h (BLS OEWS May 2025 Utah 15-1252 mean $62.43/h / 0.700, BLS ECEC June 2026); maintenance hours $37.09/h (Utah 49-9071 mean $25.96/h / 0.700); the round-18 normalisation put batch B's two in-house lines (its $50.75/h facilities rate) and batch C's chemical hygiene officer on these rates.
  - Where a doc gives no head count for a training, 3-6 people (the operator and cover, 1-4 remote operators or students).
- **Contractors:** electricians at $90-120/h billed. BLS OEWS May 2025, SOC 47-2111 Electricians, Utah mean $31.39/h (BLS API series OEUS490000000000047211103, read 2026-12-01; a re-check the same day hit the API's daily limit), built…
- **Already paid elsewhere, priced at $0 with the line that carries it:** the horn/strobes (in the fire-alarm work, L311), the cylinder chains (L196's brackets), the Shuttles' lowered disconnect handles (the isolation boards, L133), the on-call line L128 (the rota, L326) and three rules or records inside other lines. The sprinklers (L073) come with the building's shell; a building without them would add $4,600-32,400 for this floor's share.

| Group | Lines priced | Cash, one-time | Cash, yearly | Staff, one-time | Staff, yearly |
| --- | --- | --- | --- | --- | --- |
| programmes | 60 | $35,573 | $5,834 | $64,946 | $91,238 |
| exhaust | 7 | $42,994 | $1,528 | $5,351 | $535 |
| gas | 6 | $1,960 | $256 | $334 | - |
| electrical and lockout | 5 | $9,755 | - | - | - |
| chemical storage and spills | 4 | $246 | - | $254 | - |
| egress and emergency information | 4 | $35,319 | - | - | - |
| PPE, gowning and respiratory | 3 | $464 | - | - | - |
| grounding and static | 3 | $9,850 | - | - | - |
| sharps | 3 | $18 | - | $2,854 | - |
| fire | 2 | - | - | - | - |
| working at height | 1 | - | $1,098 | - | - |
| monitoring and detection | 1 | - | - | $2,497 | $1,159 |
| **in #318's totals** | **99** | **$136,179** | **$8,716** | **$76,236** | **$92,932** |
| electrical fit-out (not a safety cost; outside the totals) | 3 | $60,244 | - | - | - |

The largest of them (one-time, or yearly where that is what it costs):

| Line | Item | Count | One-time | Yearly | Kind | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L326 | On-call rota for alarms | 1 | - | $51,754 ($34,368-69,140) | staff | staff time: lights-out hours = 128 h a week x 52 = 6,656 h a year on standby, paid at 1 h per 12 h (Davis… | [1](https://davistech.edu/policies-and-procedures/on-call-pay-policy/) |
| L094 | Chemical hygiene officer, an employee (not a consultant), and a deputy | 1 | - | $12,250 ($6,822-17,679) | staff | staff time: the chemical hygiene officer 2-4 h a week at round 11's size (doc) = 104-208 h a year, plus the… |  |
| L362 | Transformers T1 (480-208Y/120 V) and T2 (480-400Y/230 V), 112.5 kVA… *(fit-out, outside the totals)* | 2 | $30,165 ($24,930-35,400) | - | cash | installed: equipment $22,470-28,840 (T1 480D-208Y/120 112.5 kVA ventilated $6,388 Eaton V48M28T1216 at Platt… | [1](https://www.standardelectricsupply.com/Square-D-EXN112T3H-Distribution-Transformer) [2](https://www.standardelectricsupply.com/Hammond-Power-Solutions-SG3A0112KY0C) |
| L253 | Dust hazard analysis (DHA) by a qualified person, before… | 1 | $20,219 ($12,957-27,481) | $1,922 ($1,096-2,748) | mixed | DHA by an outside qualified person: 'Most DHAs will fall somewhere between $5,000 to $25,000', the firm's own… | [1](https://www.hallam-ics.com/blog/making-a-business-case-for-dhas-a-cost-benefit-analysis) |
| L404 | Heated make-up air for the added 1,280 m³/h (750 cfm) | 1 | $16,250 ($10,499-22,000) | $1,360 ($720-2,000) | cash | installed. Low: Rupp Air R1D-500-15D direct gas-fired heated make-up air unit, 1,000 cfm, 86,400 Btu/h… | [1](https://hvacdirect.com/rupp-air-modular-direct-gas-fired-heated-make-up-air-unit-r1d-500-15d.html) [2](https://www.pickcomfort.com/make-air-unit-cost-typical-prices-what-drives-price/) |
| L363 | Panelboards LP-N (208Y/120 V, 2 sections), LP-S (208Y/120 V), PP-4… *(fit-out, outside the totals)* | 3 | $21,004 ($15,237-26,770) | - | cash | installed: equipment $12,361-20,052 (Square D NQ/NF interiors, MH68 boxes, NC68S trims, LAL36400/JDL36225… | [1](https://www.standardelectricsupply.com/Square-D-NF442L4C-Panelboard-Interior) [2](https://homedepot.com/p/Square-D-QO-225-Amp-42-Space-42-Circuit-3-Phase-Main-Breaker-Load-Center-QO342MQ225/205071139) |
| L303 | Personnel exit doors, 36 in, side-hinged, free egress | 2 | $19,865 ($9,176-30,554) | - | cash | installed, built up per door. Low: a 3070 hollow-metal door and welded frame cut into a metal-panel or CMU… | [1](https://latestcost.com/cost-install-metal-door-frame/) [2](https://zoro.com/von-duprin-rim-exit-device-aluminum-36inw-series-99-99eo-3-us28/i/G8694192) |
| L096 | Chemical inventory built by extending the lab's records (jar store… | 1 | $12,896 ($7,181-18,610) | $860 ($479-1,241) | staff | staff time: 3-6 weeks of software (doc) = 120-240 h; stocktakes 1-2 h a quarter (doc) = 4-8 h plus the yearly… |  |
| L251 | Written monitoring and testing schedule, and its logs | 1 | $1,099 ($957-1,241) | $2,579 ($1,436-3,722) | staff | staff time: about 2 days to write (doc, powder-grounding-bonding.md §8, ours) = 16 h; 2-4 h a month to run… |  |
| L095 | SOPs on BYU's template, written around the human touchpoints of each… | 14 | $6,060 ($3,590-8,529) | $1,504 ($838-2,171) | staff | staff time: 14 SOPs at 4-8 h each, 60-110 h in all (doc, chemical-hygiene-plan.md §2.1/§9); review 1-2 h each… |  |
| L407 | Controls: the docks' exhaust sequence, interlocks, and alarms to… | 1 | $7,631 ($4,207-11,055) | $703 ($357-1,049) | mixed | mixed: I/O modules and wiring, and at the top an alarm dialer (cash: AutomationDirect Productivity2000 16-pt… | [1](https://www.automationdirect.com/productivity/p2000/hardware/discrete-outputs) [2](https://www.cdw.com/product/sensaphone-sentinel-scd-1200-monitoring-system-with-cellular-modem/6861078) |
| L354 | DustTrak photometer (II 8530 or DRX 8533) on a tripod | 1 | $7,875 ($6,050-9,700) | $600 ($400-800) | cash | purchase: DustTrak II 8530 'Starting at: $5,950.00' (Compliance Safety Supply, for sale) to a used DRX 8533… | [1](https://compliancesafetysupply.com/product/tsi-dusttrak-ii-for-sale/) |

Every other line, with its source, is in [`out/pricing_r18.json`](out/pricing_r18.json). No line is left unpriced.

## Questions

The 198 questions in `out/questions_1.json` and `out/questions_2.json`, merged by subject into 75 ([`out/questions.json`](out/questions.json)). Each appears once, under its main audience; the topics it comes from follow it. Two were settled by the batch and are not asked: where the respirator cabinet goes, and the doors and walls #483 hadn't drawn.

### For EHS

1. Lab Standard or general industry: is the split right (atomizing, sieving and the metal printers under hazard communication; the doser, resin printing and the PCB line under 1910.1450)? Does 1910.1450's exposure determination and medical consultation reach the powder floor? Would UOSH accept one plan that is also the hazard communication program? *(#486, #487.)*
2. If BYU runs the lab: does its plan reach an off-campus building, who is the chemical hygiene officer, and is there a campus chemical inventory and SDS service to feed instead of building one? *(#486.)*
3. May unpaid students and remote operators be held to the training, with access gated in the job queue? Who is trained enough to clean up glass with powder in it, and does a student need more than the procedure, the vacuum SOP and PPE training? *(#486, #476.)*
4. Should nickel-bearing powders (the feedstock, 316L) count as particularly hazardous substances, though nickel is only 'suspected' (H351)? *(#486.)*
5. Hoods: what face velocity and test schedule for the ducted hoods (the fume hood now; the ICP-MS and BN coating hoods later)? Is the ductless hood on tray M, inside a Shuttle and returning its air into it, acceptable at all? *(#486.)*
6. Which limits does the university hold the lab to: OSHA's PELs, or the lower of the PEL and the ACGIH TLV (aluminium: 5 against 1 mg/m³ respirable)? That decides whether routine sampling is needed. *(#487.)*
7. The baseline exposure assessment (billed once, #487's, $14,000-25,000): will the university's industrial hygienist do it and the follow-ups, at what charge and with which accredited lab, or does the lab hire a CIH? Which tasks and agents at commissioning (total and respirable dust; Al, Cu, Ni, Cr, Mn; fibres and cristobalite on the insulation jobs; Cr(VI) on stainless)? Do the SDSs' objective data settle Cr(VI), beryllium and lead, or does the CIH want air samples in the first runs? *(#472, #487. Also for: vendors.)*
8. Noise: a survey of the machining cell, the rePowder and the baths (#487 prices it inside the baseline; #483's earplugs and earmuffs until then). Visitors' hearing protection in the bay only if it measures over 85 dBA. *(#483, #487, #475.)*
9. The respirator program: will the university's program enrol staff, student employees, unpaid students and visiting researchers? Is a lab annex enough? Who pays for the evaluations and fit tests (billed once here, #472's, about $380 a year for three wearers)? *(#472, #487.)*
10. Is the full-face P100 required or voluntary use, now that DAL's SOP asks for it before opening the chamber or handling powder? Can the atomizer SOP's full-face rule step down for the crucible hour once the arms' vacuuming and the settle are measured? *(#472, #487.)*
11. Is a hooded PAPR acceptable in place of the full face for the long tasks, with the maker's APF 1,000 for its hood? *(#472.)*
12. How often should someone wearing a respirator 15-20 h a week be medically re-evaluated? Is the P100 rule (new after each heavy task, otherwise weekly) right for combustible metal fines? *(#472.)*
13. Respirator care and doffing: is a wash sink of its own needed, or wipes at the cabinet and a weekly wash elsewhere? (Settled for #318's floor: the wash station is in PR #344's gowning or control room.) #472 wants the respirator on first and off last; #452's doffing order (No. 32) has no respirator step: which order? *(#472, #483.)*
14. Emergency water: is a strong-acid hazard at the Shuttles' openings really avoided by the vial rule? Is the west G1902 wanted, or the cheaper G1760 eye/face wash? Are floor drains wanted under the showers, and where do they go (#379 asked this too)? *(#483, #379.)*
15. Hand-wash sinks: may a hand sink tee off the emergency tempered water, or must the emergency loop serve emergency fixtures alone? Settled for now: separate, each sink on its own 4 gal heater, and #483's 120 gal heater sized for the emergency units only, as #483 has it; is that sizing right (with a plumber)? Is #483's 14 x 10 in knee-valve bowl at the powder boundary big enough for the SDS's 'hands and face', or should it be #473's 21 x 20 in? A sink at every everyday exit, or the powder boundary only? Paper towels only, and into which bin if they show powder? *(#473, #483, the merge.)*
16. Powder garments, after the hazard assessment: FR and antistatic coveralls (Portwest UFR21), the lab's AS10 antistatic coats (not FR), or an NFPA 2112 lab coat (not rated antistatic)? A coverall comes off slower than No. 32's front-stud coat. *(#483.)*
17. Floors: does Utah's R614-4-1 (conductive floors and footwear 'in the processing of metal powders') cover the whole floor or only the powder areas, and does a static-dissipative floor meet it? Will a bare slab under 10^8 ohm do? (The floor is listed as an option: $8,000-21,000 powder side, $22,000-56,000 whole floor.) *(#486, #485.)*
18. Bonding, for the dust hazard analysis: is a Shuttle tray 'movable process equipment' that must be bonded before use, and is a lift-mounted shoe on a tray strip read at 1 ohm acceptable? 1 ohm on machine readings, or NFPA 77's 10 ohm and 1 megohm? May static grounds use the equipment grounding conductor (the CombiTac's PE, the lift's PE), or dedicated conductors? Who may do the yearly bond, footwear and floor tests, and what records? *(#485. Also for: fire marshal.)*
19. Must every aluminium container be conductive and covered (NFPA 484 (2015) 12.4.1.4), which would rule out the glass jars? Should the lab's own cuts and the atomizer's filter fines be MIE-tested (the 30 mJ line decides the bonding rules)? *(#485. Also for: fire marshal.)*
20. Tools and materials: stainless spatulas for aluminium, or every hand tool spark-resistant? ESD-grade printed parts at the doser? Static-dissipative cut gloves? Do plastisol-coated jars charge differently from bare glass? Is about 25 % RH acceptable in the powder room, and an ionizer at the doser's balance? *(#485, #476. Also for: fire marshal.)*
21. Floor cleaning: sprung shoes on unit 3 would need plates at its 45 spots; a DHA and cost question. *(#485.)*
22. Lockout on a tray: is P1, the UPS's output switch with the battery still charged inside, an acceptable energy-isolating device? Once a tray is on Kardex's cart, may its CombiTac plug count as 'cord and plug' so P1 is its only lock? *(#474.)*
23. Inside a Shuttle: is a unit with inert-gas suppression a permit-required confined space (1910.146), for a technician on a ladder or the extractor, or for a jar broken in the column? Who may enter: Kardex's technicians only, or trained staff too, with the suppression locked out? *(#474, #484, #476. Also for: Kardex.)*
24. Which tasks at the opening are minor servicing under (a)(2)(ii) (a tipped jar, a sieve swap, a window wipe), done under the light curtain and safety-rated stops? Is a dashboard and on-call post enough notice to remote operators under (c)(9), and who may remove an absent person's lock in a lab that runs round the clock? *(#474.)*
25. Which loads should the EPO cut (the rePowder mid-melt, a MIDI build, a Shuttle mid-move, the glovebox's purge each react differently), and should it also close the argon? Is the floor round an emergency shower an indoor wet location under NEC 210.8(B) (settled for now: a splash shield between the hood's shower and charger 1)? *(#481. Also for: fire marshal.)*
26. An active tray's electronics run from its UPS while unplugged, so their earth floats in transit: #485 left this to the electrical topic (#466), and electrical-safety.md doesn't mention it. Is a floating earth on a tray in transit acceptable? *(#485, #481.)*
27. Ceiling work: is the lift's footprint plus 3 m enough as a drop zone for work 9-11 m up with tethered tools, and should it grow over open powder? Guardrails only in a scissor, or clip in? Is a second person at the ground controls enough for rescue, or do the roof ladder and the units' insides need a kit and a drill? MEWP training every 3 years and a yearly harness check, for a lift rented a week or two a year? *(#484.)*
28. Dropped powder and glass: is every dropped jar of Al-family powder a call to RMS ('any visible layer'), or may trained staff clean up below an agreed amount and report? Scoop and natural-bristle brush (NFPA 484 11.5.1) alongside the SOP's 'never sweep', and a Group E vacuum on residue with glass slivers? May the powder-glass can (bag in a 1 gal steel can, lid set on) wait by the family's pail? Clean blades: biohazard stream, chemical pickup or trash? *(#476. Also for: fire marshal.)*
29. The lab fridge: must every new lab fridge be flammable-rated even when nothing flammable is planned for it? Would the College permit a flammable in it? *(#479.)*
30. Where the food rule ends: may closed drinks be kept in a walled-off control room entered after de-gowning, or is the break room the only place? *(#479.)*
31. For BYU Risk Management: do the closed in-use vessels outside the cabinets (the sieve cell's few hundred mL, the machining cell's two 0.7 L vessels, the EDM's 65 mL jar) need the College's permission under its cabinet rule? *(#482.)*
32. Fire blankets and burns: blankets at the hot stations (settled: on the B570 posts, superseding #483's 'no fire blankets'), or stop, drop and roll? Is a cold, untempered hand spray on the hood's G1902 supply acceptable, and is the one water outlet 2.3-2.8 m from the DED far enough? How many people need first-aid training, which kit class per station, and does a fire watch mean hot work always needs two people? *(#478, #483.)*
33. Visitors: may they stand in the railed bay while the robots run (no lane, a forbidden zone), or must the robots stop (R15.08)? Conductive shoe covers (settled for now), heel grounders, or nothing? Minors: age and ratio? Is the escort's paper log enough to account for visitors at the assembly point? *(#475, #485. Also for: fire marshal.)*
34. Campus policy: may cameras that see people at the exits be used, privately, for emergencies? Who may view them? *(#477.)*

### For a fire-protection engineer

1. Area classification (with the dust hazard analysis): which areas are Class II Division 1 or 2, and is any area Class I Division 2 Group B for hydrogen? Is a Shuttle's interior classified once exhaust is drawn from its trays (the CombiTac, the dock's sensors, the flow switch)? Is the electrical bay acceptable in the powder stations' room if it is unclassified? Must a PAPR there be intrinsically safe, and where may its batteries charge? Is the lab fridge, now in the chemical corner at (410, -10720), outside any classified area, and how often should its coils be cleaned? *(#472, #479, #481, #480, #471. Also for: fire marshal.)*
2. Sprinklers over the Shuttles: may heads be left out over enclosed steel units (a head over the middle of a roof, up to 1.82 m above it, can't be reached from the floor or a lift)? Does ESFR's 36 in apply to a closed VLM as to open storage (the 9.15 m units meet it either way; it decides PR #344's 13-unit array)? Does a break room built inside a 36 ft ESFR building need heads under its lid? *(#484, #479. Also for: fire marshal.)*
3. The Shuttles' suppression in maintenance: how is it locked out (a supervised valve, a trouble signal, a fire watch), and does that differ for nitrogen and argon? *(#474. Also for: fire marshal, Kardex.)*
4. Hydrogen: are 10 % and 25 % of the LEL the right setpoints, with full exhaust and the Shuttle's water off at 10 %, power cut from outside the unit and evacuation at 25 %? Should a Shuttle holding powder trays and chilled water be treated as an enclosure needing its own vent and detection, given that the trays' UPSs keep them live after a power cut? *(#471. Also for: fire marshal, Kardex.)*
5. Does a wet collector still need the DN100 passive flap valve on its inlet, or a chemical barrier? Is one valve on the header enough for all the powder branches (six downcomers, the hand-weighing enclosure, the sieving cell)? *(#480. Also for: fire marshal.)*
6. Five signals on one floor: #477's fire-alarm horn/strobes (4), #471's amber hydrogen horn/strobes (2 inside, 2 outside), the eight PureAire O2 strobes, #483's three shower flow alarms and #475's tour beacon. Are their colours and tones distinct enough (IFC 916.8 asks it of hydrogen)? *(#477, #471, #483, #475, the merge.)*

### For the fire marshal (and the city)

1. Occupancy and control areas: is the lab floor F-1, B (a higher-education lab under IFC chapter 38, sprinklered throughout, NFPA 45 per 100 ft²) or S-1? Which occupant load factor? One control area holding the powder, the IPA and the acids, or more? Which NFPA 45 edition does Utah call up? Does a 3,000 ft² version need a second exit? *(#482, #479, #477. Also for: EHS.)*
2. Permits, in one application if possible: the operational permit for Class I liquids, the hazardous-materials permits and management plan; compressed gases (our reading: none for the inert cylinders, the 180 L dewar or a 1,500 L tank outside; one for an argon-blend forming gas); and the hot work program permit (IFC 105.5.25 item 6), so the lab signs its own, and who may authorize them. *(#482, #470, #478.)*
3. Will a hazardous materials inventory statement produced live from the inventory, by control area, satisfy the permit, and how often updated? Do mixtures made on site (atomized lots, doser charges) count by their main component? SDS stations at the entrances and a printed set for the fire department, or a paper cabinet too? Is a jar or two of SAC305 paste worth listing? *(#486, #479.)*
4. Powder and liquids inside the Shuttles: does a tray of powder jars count as storage in that control area, and toward a cabinet's allowance if the tray is enclosed? Who sets the powder each exhausted tray may hold against the 25 lb open-use limit? Would you accept a capped 20 mL vial of 1 M nitric acid in a tray, the Form Wash's IPA on tray G, and a 2 m³ helium cylinder on tray M (its restraint, size limit and sensor)? *(#486, #480, #482, #470. Also for: EHS, Kardex.)*
5. Flammable storage: does 5003.9.8's 0.5 gal / 5 lb threshold apply container by container (a 1 L bottle of Weck's beside a 5 gal acid-waste container)? Vent the flammable cabinets at all, and does the hood's duct count as a safe location outdoors (NFPA 30 9.5)? Reagent IPA in 4 L glass (9.4.3.4), or metal? For the city: does a Provo M1 site's 25 ft setback reach a 45 gal cabinet indoors? *(#482.)*
6. Oxygen: what do the manifold, the nitrogen generator and the 180 L dewar need, and who rules (CB 154's booth was ruled to need none with two cylinders)? Is an O2 alarm acceptable in place of mechanical ventilation for the bank and the dewar (IFC 5307.2.1), on standby power and monitored round the clock, with low-level exhaust in a small plant room? Is a sensor wanted inside Shuttle 2, at its service door ($2,500 in the bill, for tray M's helium)? *(#486, #470, #484, #379. Also for: EHS, Kardex.)*
7. Forming gas: is 5 % H2 in nitrogen accepted as non-flammable, and would a single argon-balance cylinder be a flammable gas for the permit and the inventory, needing a gas cabinet or exhausted enclosure (conditional in the bill: $2,695 and a $349 detector)? *(#470, #471.)*
8. Cylinders: may restraints be fixed to pallet-rack uprights, or only to walls or slab-anchored stands, and two per cylinder? Is a taped keep-out in the robots' map enough to protect the bank, or a physical barrier? May the reserve cylinders live on the argon pad outside? Do the gas lines need seismic bracing and flexible connections at the Shuttles, and is the bank's stand designed to the IBC's seismic rules (5003.9.9)? May the argon emergency shut-off ever be padlocked, or must lockout be at P3's valves? *(#470, #474.)*
9. Is hydrogen detection required here, or voluntary (through the DHA, for the Shuttles, or for an H-2/H-3 powder room); if voluntary, may it send a supervisory signal? Which sensors and listings at the roof and inside the Shuttles (catalytic bead, MPS or electrochemical; UL 2075 or FM 6320)? Remote calibration through a tube or sample draw at 36 ft, and what bump-test and calibration intervals? *(#471, #484.)*
10. The pre-plan and what is at the door: what goes in the key box and the pre-plan; where the assembly point, key box and NFPA 704 placards go, and the 704 numbers (with W); a metal-powder fire with no water; an annunciator or readouts for hydrogen and how responders check for it before re-entry; and what to say about water on a lithium-ion fire beside aluminium powder (the chargers, a MiR carrying jars, the UPSs in the Shuttles). *(#483, #477, #471, #481. Also for: EHS.)*
11. Robots and the alarm: is a 3.0 m aisle shared by robots acceptable as an exit route if they never stop in it and leave it on alarm? Robots in the fire-alarm sequence, or simply stopped? Pull stations (not required, as read) that also trigger the robots' and Shuttles' safe states? Should an alarm return a presented tray and close the shutter, or freeze everything, and does it change when the column's own detection or suppression trips? *(#477. Also for: Kardex.)*
12. Battery emergency lighting or generator-fed (NEC 700), and must the alarm switch lights on where occupancy sensors control them? Does IFC 403-405 require a written fire safety and evacuation plan or drills? Which dispatch centre serves the address, and what 10-digit number should a remote caller use? With a standby generator, what labelling at panels fed through the transfer switch, and may lockout be downstream of it? *(#477, #474.)*
13. If the powder room (PR #344) is H-2 or H-3: two exit access doors for 1,008 ft²? Does 5004.9's emergency alarm apply, and does a pull station meet it? May visitors enter it, and does the bay count toward its occupant load? How close to its door may a sink and its splash be, and may the sink's pipes run in its wall? *(#477, #475, #473.)*
14. The gallery (its glazing now in rack W's bay 0): is the west wall a fire barrier, so the glazing must be fire-rated ($12,300-24,600 instead of $3,690-6,560), and how large may it be? Is its occupant load standing space or part of the offices, how many exits, and does it stay Group B? *(#475.)*
15. Dust collection: are the tray enclosures and their 2 in branches a dust collection system under IFC 2203 and NFPA 484, with velocity and cleanout rules inside the VLM? A wet collector listed for aluminium indoors, or outside (the bill has it outside), and which listing? If indoors, what venting, hydrogen detection and return-air monitoring? Do a recirculating HEPA balance enclosure or the ductless hood on tray M count as indoor dry collectors? Does the dock's face seal and sliding joint fall under the 18 in flexible-hose rule? May the fume system carry the furnace vent, resin, IPA and flux together, and how high its stack? Does the powder fan need standby power if the lab is F-1 with control areas? *(#480, #471, #487. Also for: EHS, fire-protection engineer.)*
16. May a dust alarm (the AirGradients) stay a process alarm on the dashboard, or must any dust signal reach the fire alarm panel? May an unlisted monitor stand beside a classified area? *(#487. Also for: EHS.)*
17. Hot work in a powder building: allowed at all, and on what terms (how clean, how far the powder goes, the collector and the Shuttles' suppression)? How far beyond 35 ft above and around the 30 ft Shuttles, and must powder trays leave a unit first? Are the induction melt, the 650 °C furnace and quench, and the printers process equipment outside NFPA 51B? For a melt breach, a dry-sand tray under the chamber door, and are the rePowder's bonded floor plates an acceptable surface for molten metal? *(#478. Also for: EHS.)*
18. Must alcohol-damp Al and Cu chips stand in covered steel bins, and for how long? Is a MiR250 a powered industrial truck under IFC 309 (the bill adds a fourth ABC unit for the chargers, decision 7)? Any limit on where an electric lift parks and charges, relative to the powder room and the argon users? *(#476, #481, #484.)*
19. May respirators and spare filters be kept inside the powder room, and do PAPR batteries and alcohol wipes in the cabinet change what may stand at the powder boundary? *(#472. Also for: fire-protection engineer.)*

### For Kardex

1. Lockout: does the main switch lock in OFF with an auxiliary contact, and where are the drive cabinet and main switch on a 9.15 m Shuttle (served from inside or only from a lift)? How is the lift parked or blocked for entry; is it counterweighted? Which lockout does the suppression offer? What is Kardex's own lockout procedure (ask before the order)? May anyone but Kardex's technicians enter the column? *(#474, #481, #476.)*
2. Service access (Kardex and Modula, in writing, before the order): how does a technician reach the drive, belts, sensors and the column's top on a 9.15 m unit; a lift outside, how much floor, rated anchors; what in-unit fire protection needs at height? The swinging side service panel (#484; round 18 measured the floor, [`out/service_panels.json`](../out/service_panels.json)): (a) where on the side is it, front or back, how wide is its leaf and which way does it swing; (b) how much clear floor must stand in front of it, and how deep; (c) may it be ordered on the back of Shuttle 1's west side, where 2.50 m of the 3.12 m side is clear 1 m deep (the sieving cell stands only at the front 0.62 m, 20 mm off the skin), and on the back of Shuttle 2's east side, where 1.87 m is clear 800 mm deep (the Aconity, 669 mm off the skin, covers the front 1.23 m)? (d) Or into the 800 mm gap between the units, clear for 2.35 m? (e) If neither, does "Customer has no lateral access to the unit" on the order sheet still allow every service from the opening and the back, and what does it change? Only an answer that puts the panel at the front of an outer side would move a machine: the Aconity could go east (820 mm to the packaging station), the sieving cell only with the rePowder. *(#484, the merge.)*
3. Detection and venting: the aspirating detector's test points at the floor; an O2 sensor inside at the service door; a roof penetration for a hydrogen sample pipe (one pipe could serve the aspirating smoke detection too) and a top vent and fan on each unit (the trays' heat already needs 460-790 m³/h a unit). *(#484, #470, #471.)*
4. Grounding and the exhaust dock: may shoes be fitted to a Shuttle's lift, and is the lift earthed through its supply cable? Are a tray's bearing surfaces bare metal or coated? Dock windows in the column side walls, as PR #331's Kardex question 7 asks: the CombiTac dock's in every powered slot and both bays (about 290 × 165 mm, about 140 mm of depth behind the tray's side, a 75 mm stroke; [`notes/coupling.md`](../notes/coupling.md)), and at the 8 exhausted slots and both bays a second, for the duct dock's nose (Ø64 mm and two rod holes)? *(#485, #480.)*
5. Drops and alarms: how rare is a dropped jar with pocketed racks and the height check? Does a powder cloud in a unit trip the aspirating detection and so the suppression (with Fike)? On an alarm from the column's own detector, should a tray move at all, and what do the shutter and the extractor do when power fails? *(#476, #477.)*
6. Liquids in a tray: may the Form Wash's IPA and a capped acid vial ride in a unit designed as it is? And a sound level at 1 m in the quote. *(#482, #487.)*

### For Stäubli

From the docs' text; no topic's question list names Stäubli.

1. No CombiTac module carries exhaust (largest bore 8 mm; the large bores are single couplings): confirm, and whether a 2 in duct nose may sit in the slot's side wall beside the CombiTac frame. *(#480.)*
2. May the CombiTac's two spare poles carry a bond loop that proves the tray body's bond through the coupling, and what is the PE contact's resistance as a static ground path? *(#485.)*
3. If a Shuttle's interior is classified (Class II) once trays are exhausted, which CombiTac modules are rated for it? *(#480, the merge.)*

### For BYU Facilities (and the landlord)

1. Plumbing: tempered water at 20 gpm to three G1902s and two drench hoses, three floor drains, the 120 gal 140 °F heater (480 V three-phase, about 25 A) for the emergency units only; each hand sink's own cold branch, drain and 4 gal heater, and the tempered feed to the door sink's drench hose (unpriced). Can S1 back onto the restroom core's wet wall? Where the slab can't be cut, will the plumbing official accept a gray-water pump and an air admittance valve? The break room's and the respirator wash sink's drains (PR #344). *(#483, #473, #479, #472, the merge.)*
2. Two 36 in exterior exit doors cut into the west and east walls at the aisle's ends (#477, in racking bays opened for them): a quote. The visitors' door is the people's door. *(#477, the merge.)*
3. Is the lab floor an ADA 'employee work area' (203.9), or must one sink per room meet 606 (why S1 has a sensor faucet)? Who does the arc-flash study and owns its labels, and does our feeder change the landlord's labels? For the city: would a conditional use need a noise study for the roof fans, the collector and chillers at night? A break room built as a room in the high bay (PR #344): walls, door, lid, light, a sprinkler head. *(#473, #481, #487, #479.)*

### For vendors

1. MiR: the 1 m hazard-zone marking where two docks share floor and speed and sound zones at the crossing; the blue spot light's input range against 48 V; a padlockable cover for the battery lever; a bare-metal bond point MiR approves on the anodized top plate; evacuation zones and a fire-alarm input in today's Fleet. *(#483, #474, #485, #477.)*
2. Machine makers: FANUC's EDM breaker locks and its discharge time; the Aconity's, InssTek DED's and Haas's main switches take a padlock; each closes its argon or forming gas on a hydrogen alarm where it can; Meltio a house-argon inlet; Malvern's Aero S extraction flow and the SnowPods' exhaust; every maker's sound level at 1 m in the quote. *(#474, #471, #470, #480, #487.)*
3. Inert: may the PureLab's purifier regenerate with 5 % H2 in nitrogen (or argon under 3 % H2)? Ansul or Amerex: is the Class D agent listed for aluminium powder before more is bought? Vertiv: do the GXT5LI and PSI5 take a hard-wired remote EPO, and does a GFCI downstream of a GXT5 trip on battery? Formlabs: Form 4 resin storage per its SDS. *(#470, #471, #483, #481, #479.)*
4. Quotes and suppliers: conductive covered stainless containers for aluminium (quote-only); the analytical lab's digestion recovery for every element ordered; a tray box with the lockout switch built in (PR #344's 352 trays). *(#485, #487, #474.)*

## For handoffs.md

[`handoffs.md`](handoffs.md)'s placeholders, from this bill (*ours*):

| Placeholder | Figure |
| --- | --- |
| `{SAFETY_ONE_TIME_USD}` | $615,044 ($445,864-787,957), #318's floor, de-duplicated, cash. Of it $82,823 was already in PR #318. Round 18: plus $76,236 ($42,671-109,802) of staff time |
| `{SAFETY_YEARLY_USD}` | $34,773 ($22,759-46,747) a year, cash. Round 18: plus $92,932 ($57,317-128,548) a year of staff time |
| `{SAFETY_VLM_ONLY_ONE_TIME_USD}` | $106,092 ($72,284-139,900): the duct docks, ports, downcomers and enclosure monitors, tray switches and isolation boards with their status I/O, the Shuttles' H2 heads, leak sensors, valves and vents, Shuttle 2's O₂ sensor, the hose loops, tray and lift grounding, work-at-height gear and training, and the 12 tray AirGradients |
| `{SAFETY_VLM_ONLY_YEARLY_USD}` | $3,318 ($2,818-3,818) a year: the lift rental, MEWP refreshers, 12 tray AirGradients' replacements |

The two floor-area placeholders are geometry, not a bill figure; they are not settled here.

