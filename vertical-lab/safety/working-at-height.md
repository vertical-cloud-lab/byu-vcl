# Working at height around 30 ft VLMs: service access, aerial lifts and fall protection

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

byu-vcl #456, for the vertical lab (#303, PR #318). It is one of a set of standard lab items the design doesn't cover
yet, opened together on 2026-12-01, to be combined later with each other and with #452 (eyewash, showers,
extinguishers, PPE and gowning). Physical items are listed in
[`placements/working-at-height.tsv`](placements/working-at-height.tsv) for the combining step; no scene file is
changed here. This is planning research, not engineering or legal advice: a safety professional and the fire marshal
decide, and the questions for them are at the end. Nothing was ordered and nobody was contacted.

**Left to the sibling issues:** lockout procedures (#455), where hydrogen detectors go (#464), battery-charging rules
(#466), and egress and robots on alarm (#467). The lone worker is left out, as asked, but every job below needs a
second person on the floor for rescue.

## The building this assumes

- **36 ft clear,** the most these buildings usually have (Newmark Mountain West, in
  [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md)).
- **Shuttles of 9.15 m (30 ft),** the model's ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m, with 20
  LED high-bays at 10.2 m ([`setup_lab.py`](../setup_lab.py), round 14: `Z_CEIL`, `LIGHT`). A 9.15 m unit needs 31.5 ft
  to the sprinkler deflectors under NFPA 13's 18 in, or 33 ft under ESFR's 36 in
  ([`kardex_height.md`](../notes/kardex_height.md)), so a 36 ft building takes it under either. Its roof is 1.82 m
  (6.0 ft) under the roof steel (10.97 − 9.15 m, ours). The tallest unit under 36 ft with NFPA 13's 18 in would be
  about 10.5 m (10,450 mm on Kardex's grid); that is PR #344's height for its 13-unit array
  ([height table](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/README.md#height)), not the
  model's pair.
- **3,000-10,000 ft² of floor** (the 2026-11-28 request on #343): the model's two units at the small end (about 48
  trays by PR #344's slot rule, its 9.2 m row), and at about 10,000 ft² PR #344's array, thirteen units of 10.5 m at
  that array's own height for its 352 trays (1,672 ft² of floor)
  ([`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md#what-the-high-ceiling-buys-in-a-small-building)).
  At 3,000 ft² there is no receiving room or workshop, so a lift comes in for the job and leaves; from about 6,000 ft²
  there is receiving and staging behind a grade-level door, where one can park.
- **The model's floor** (the 3.0 m main aisle at y = -2,400 to -5,400 mm, the north row's fronts at -1,562 mm, the
  south row's at -6,238 mm) is used below where positions matter.
- **Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:** this note
  first assumed 10.5 m units, copied from PR #344's table. A unit's roof now has 1.82 m over it, not 18-20 in. Nobody
  works up there all the same, and the lift class doesn't change: the roof items still need the 32 ft scissor.

## Short answer

1. **Nobody works on a Shuttle's roof.** Under 36 ft, a 9.15 m unit's roof is 1.82 m (6.0 ft) below the roof steel, less
   under the sprinkler pipe and joists. That is room to kneel, but the roof is an unprotected edge 30 ft up and nothing
   up there is a rated anchor (section 5). The top of a unit is the maker's technician's, under the service contract,
   but neither Kardex nor Modula publishes how the technician gets there. Kardex shows side service panels; Modula's
   technicians climb to 45 ft "via ladder or lift"; the European standard has a clause on carrying people in the lift
   during maintenance, while the US one (ANSI MH24.2) says the units aren't for people. **Ask both in writing before the
   order, and prefer the unit whose routine work is done from the floor or the opening.** Ours is the floor at the
   service panel, the lockouts of the drive and the gas suppression, an O₂ check at the door, and the robots kept away.
2. **Nothing but sprinklers over the array,** since nothing there can be reached. Whether even heads are needed over
   enclosed units with their own suppression is the first question for the fire marshal.
3. **Everything else at the roof is rare work for one rented 32 ft electric scissor** (Genie GS-3246 class,
   $738-1,244 a week in Provo). Sprinklers are inspected from the floor, LED high-bays last 6-11 years, and the O₂
   sensors and cameras are already low. Two rules keep it that way: put serviceable items over an aisle (10 of the
   model's 20 lights are; move the other two rows, or rent a boom for them), and bring gas-sensor calibration down to
   the floor (#464). Buy a lift only if it's needed more than about a month a year.
4. **Fall protection by task:** guardrails on the scissor (a mobile scaffold, through 1910.27(a)); a harness on a short
   restraint lanyard to the basket in a boom (1910.67(c)(2)(v)); a ladder safety system on a roof ladder over 24 ft
   (1910.28(b)(9)); rooftop units 15 ft from the edge (1910.28(b)(13)). Training before anyone goes up (1910.30,
   ANSI A92.24), checks before each use (1910.140(c)(18), A92.22), and a second trained person on the floor for
   rescue.
5. **The robots stay out** of a barricaded zone, the lift's footprint plus about 3 m, set as a forbidden zone in the MiR
   fleet's map before the lift moves, with nearby arms locked out and the restart done by a person on site.
6. **Cost:** about $5,000-6,500 to set up (gear, a barricade, training for three people and a competent person, a
   charging outlet), $2,000-5,000 more if the building's roof ladder or hatch lacks a ladder safety system or a rail,
   and about $1,500-2,500 a year in rentals (section 7).

## 1. What the other docs already settle

| Point | Settled in |
|---|---|
| UOSH, not federal OSHA, inspects, and Utah adopts all of 29 CFR 1910, so every OSHA rule below applies as written | [`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what) |
| Kardex asks for only 20 mm of room over a unit ("unit height + 20mm ... is the absolute minimum"); the drive bay at the top (260 mm in the model) is the model's own figure, since Kardex publishes none | [`kardex_height.md`](../notes/kardex_height.md) |
| 18 in between the sprinkler deflectors and the top of a unit under NFPA 13, 36 in under ESFR | [README, height](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/README.md#height) |
| Kardex service twice a year, a vendor visit from 08:00 Tuesday-Thursday in the upkeep model | [`upkeep.md`](../notes/upkeep.md) |
| Trays come out for maintenance at the front, on Kardex's extraction table, once the MiR250 drives off | [`maintenance.md`](../notes/maintenance.md) |
| The array has its own gas suppression (Kardex's ENGEL system uses nitrogen) with a pre-discharge alarm and a lockout for maintenance, and aspirating smoke detection inside the units | [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen) |
| O₂ monitors stand on posts with the argon sensor 12 in up, and the nitrogen one at 5 ft on Shuttle 1's side; whether one is wanted inside a Shuttle, at its service door, is open | [`safety.md`](../notes/safety.md#the-other-safety-assets-ordinary-extinguishers-showers-o2-monitors) |
| The roof must carry exhaust fans and make-up air units, and the lease should give rights to the roof | [`zoning-and-safety.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#4-what-else-to-look-for-in-a-building) |
| No crane or hoist is specified; the scissor lift tables at the Shuttles' openings are for loading trays, not people | [`needs.md` §7-8](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#7-ceiling-height) |
| A risk assessment for every robot cell, fixed and mobile (ANSI/A3 R15.06, R15.08); safety functions stay local; alarms park the robots | [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#robots-and-machines) |
| Charging goes in an area set aside for it, outside every powder zone | [`floor_cleaning.md`](../notes/floor_cleaning.md) |

## 2. The tops of the Shuttles: what Kardex and Modula publish

Searched on 2026-12-01: maker pages, catalogues, dealer copies of order sheets, standards catalogues. Kardex's manuals
sit behind a [request form](https://info.kardex.com/kardex-manuals/), which was not filled in, and Modula publishes no
installation or service manual.

- **A 9.15 m unit is standard for both.** Kardex's Shuttle 250/500 comes in 2,550-30,050 mm in 100 mm steps,
  "Heights of up to 40 meters are possible on request"
  ([Kardex](https://www.kardex.com/products/vertical-lift/kardex-shuttle)).
  The Modula Lift runs 3,300-21,000 mm in 200 mm steps
  ([2025 catalogue](https://modula.us/wp-content/uploads/2025/11/USA_MODULA_CAT-LIFT_SEPT2025_WEB.pdf); its web page
  says 20,000), so 9,100 or 9,300 mm (ours, from those steps), the Modula Next 3,700-16,100 mm, and the Modula Slim
  only up to 7,000 mm, so the Slim is out. Neither
  maker names a height above which it adds access features.
- **Where the drive is, neither says.** Both lift the extractor on toothed belts. A Kardex visit includes "Belt and
  chain tension checks with adjustments as needed" and a "Control drawer inspection"
  ([Kardex](https://www.kardex.com/en-us/blog/vertical-lift-module-maintenance)); Modula's lift drive is a Bonfiglioli
  gearmotor with a brake and an inverter
  ([Bonfiglioli](https://www.bonfiglioli.com/vietnam/vi/stories/success-stories/modula-a-story-of-a-successful-partnership)).
  The model's 260 mm drive bay at the top is its own guess ([`kardex_height.md`](../notes/kardex_height.md)).
- **Built-in access: only side panels are published.** Kardex's order sheet lists "Side Service Panels : … One side
  Swing / one side Fixed (Standard Maintenance and Side Panels)", and has a box for "Customer has no lateral access to
  the unit" ([order
  sheet](https://products.storemorestore.com/hubfs/StoreMoreStore/Kardex-Vertical-Lift-Module/VLM-Option-1-96x34-Light-Specification-Sheet.pdf)).
  Nothing public, from either maker, on ladders, platforms or doors at height, guardrails or anchors on the roof, or
  fall arrest. The only figure for the room over a unit is Kardex's 20 mm.
- **The makers' own people do work at height.** Modula's field-technician posting asks for the "Ability to safely
  operate drill, hand tools, forklift, scissor lift, and work at heights (via ladder or lift)", lists "Climbing / 45
  feet", and warns of being "occasionally exposed to high, precarious places"
  ([posting](https://career.com/job/modula-inc/field-technician-texas/j202501180037538673469)).
- **The standards point two ways.** EN 15095, the European standard for storage lifts, covers hazards "during
  installation, starting up, operation, maintenance, testing and dismantling", and its §5.2.3.5 is about carrying
  people in the lift during installation, maintenance and troubleshooting ([AFNOR's amendment
  notice](https://www.boutique.afnor.org/en-gb/standard/nf-en-15095-in1/poweroperated-mobile-racking-and-shelving-carousels-and-storage-lifts-safet/fa156350/32729);
  its text is not public). The US standard, ANSI MH24.2-2023 "Power-Operated Vertical Carousels and Vertical Lift
  Modules", says the units "are not designed as passenger lifts and are not intended for human occupancy or transport"
  ([MHI catalogue](https://og.mhi.org/downloads/learning/standards/standardsCatalog_August2023.pdf); its requirements
  were not read). So a European technician may ride the extractor to the top in some conditions, and whether a US one
  may is a question.
- **Service:** Kardex "visit[s] your facility 2x a year" ([cost
  guide](https://www.kardex.com/en-us/blog/how-much-does-a-vertical-lift-module-cost)),
  as [`upkeep.md`](../notes/upkeep.md) models, by certified technicians, who must do all the work in the first two years
  to keep the warranty ([Kardex
  Remstar](https://info.kardex-remstar.com/knowledge/who-can-perform-maintenance-on-kardex-remstar-equipment)).
  Modula's are "always performed by certified technicians"
  ([Modula](https://modula.us/sales-and-support/maintenance-services/)). So the work at the top of a unit is the
  maker's, under the service contract, and nothing up there is ours to do.
- **A warning from a smaller machine.** In an Oregon fatality inside a 12 ft vertical carousel, the investigators found
  "Work being performed inside of an energized machine that was not treated as a confined space", and recommend:
  "When selecting and installing equipment, ensure that maintenance can be performed without exposing employees to
  hazards" ([OR-FACE 2017-22-1](https://stacks.cdc.gov/view/cdc/164913/cdc_164913_DS1.pdf)).

### What that leaves the owner to do

1. **Ask both makers, in writing, before the order** (PR #331's quote requests are the place): on a 9.15 m unit in the
   US, how does a technician reach the drive, the belts, the sensors and the top of the column? An internal ladder,
   and with what fall protection? Riding the extractor under EN 15095 §5.2.3.5, and does the US procedure allow it? A
   lift outside the unit, and how much floor beside or in front of it? Are there rated anchors on the unit? What does
   the in-unit fire protection (Kardex offers water or gas) need at height?
2. **Make the answer a selection criterion.** Prefer the unit whose routine work (belt tension, sensors, the control
   drawer) is done from the floor or the access opening, and whose top-of-column work has access and fall protection
   built in. A method that puts a person on the roof is out: under 36 ft it has 1.82 m to the roof steel, but it is an
   unprotected edge 30 ft up with no rated anchor (section 5).
3. **Keep the floor the method needs.** The front stays clear for extraction already
   ([`maintenance.md`](../notes/maintenance.md)). The side whose panel swings needs its own clear floor, which a row
   of thirteen units side by side has only at its ends. The model's two Shuttles stand 800 mm apart, a gap the MiRs
   turn in; whether a panel can swing into it, and how wide a gap the array needs, are Kardex's figures to get before
   the array is laid out. Round 18 measured #318's floor ([`../out/service_panels.json`](../out/service_panels.json)):
   the back 2.50 m of Shuttle 1's west side is clear 1 m deep and the back 1.87 m of Shuttle 2's east side 800 mm
   deep, since the sieving cell and the Aconity stand only at the sides' fronts. So the panel's place along the
   side decides it; that is Kardex question 2 in [`README.md`](README.md#for-kardex).
4. **Own the lockouts, the gas and the floor** while the technician works (section 6), and put the confined-space
   question to the safety professional before the first visit, not during it.

## 3. Ceiling items at about 36 ft

Most of what hangs from the roof needs a person only every few years, and some of it never needs to be up there at
all. The table is what each item needs, and how to keep it off a lift.

| Item | In the design | How often someone goes up | From where | How to keep it off the lift |
|---|---|---|---|---|
| **Sprinklers** (the building's, ESFR in several candidates) | at the roof | Inspected **from the floor** once a year (NFPA 25 §5.2.1.1). A lift only to replace a damaged, painted, loaded or corroded head, and for the sample test: fast-response heads such as ESFR at 20 years, standard heads at 50, then every 10 (NFPA 25 §5.3.1) | the sprinkler contractor's lift, over open floor | Nothing over the array can be reached at all (below). Lay branch lines so heads sit over aisles and the gaps between units where the code allows |
| **LED high-bays** | 20 UFO fixtures, 150 W, at 10.2 m on a 4.0 × 3.6 m grid (`setup_lab.LIGHT`, ours) | Rarely: an LED fixture is rated 50,000-100,000 h to 70 % output, 6-11 years if it burns round the clock for the cameras, and drivers usually fail first | a scissor in the aisle reaches the rows at y = -1,800 and -5,400 mm (0.6 m and 0 m outside the aisle); the rows at +1,800 and -9,000 mm are 4.2 m and 3.6 m outside it, behind the north and south rows | Move those two rows over floor a scissor can stand on (a back corridor, a gap), or accept a boom rental for them. Buy fixtures with a 10-year warranty |
| **Cameras** (#363) | PR #370's hang from each Shuttle's bay roof, about 1.7-1.8 m up ([`security_cameras.md`](../notes/security_cameras.md)); PR #374's ride the MiR250s, up to 1.8 m | never at height | the floor | Already off the lift. If room cameras are added (to look before anyone walks in, which `zoning-and-safety.md`'s remote-operation rules count on), put them on columns or walls at 12-14 ft over an aisle, where a platform ladder reaches: from the roof steel a camera sees the tops of the Shuttles |
| **Exhaust** | The hood's duct to the roof steel ([`setup_lab.py`](../setup_lab.py)); fans and make-up air units on the roof or the ground ([`utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/utilities.md)) | Fans: belts, bearings and filters, monthly to yearly, **on the roof**. In the room: dampers. Fire dampers where a duct crosses a rated wall (the powder room's) are tested a year after installation, then every 4 years (NFPA 80, chapter 19; §19.4 in the 2010 edition, §19.5.1 in 2019) | the roof (below); a lift for dampers | Put duct crossings and their access doors low and over an aisle. Put rooftop units at least 15 ft from the roof edge (below) |
| **O₂ sensors** | 12 in up for argon, at 5 ft for nitrogen ([`safety.md`](../notes/safety.md)) | never at height | the floor | Already off the lift. Argon sinks, so nothing about it belongs high |
| **Hydrogen sensors** (#464) | not yet placed | Hydrogen rises, so #464 may put heads high. Catalytic and electrochemical heads are typically bump-tested and calibrated every 3-6 months, per their makers | a lift each time, if a head is at the roof | Choose heads with a calibration tube run down to about 5 ft, or an aspirated (sample-draw) unit with the sensor at the floor, like the array's aspirating smoke detection. Keep any head over an aisle |
| **Aspirating smoke detection** inside the units | `zoning-and-safety.md` §3 | The detector and its test points are at the floor; the pipes inside the unit are the maker's | the floor | Ask for the test points at the floor |
| **Cable trays, the argon line, the dock supply** | 2.6-4.3 m round the backs of the Shuttles; hangers to the roof steel ([`services.md`](../notes/services.md)) | Changes, not routine | a platform ladder, or the scissor | Nothing to add |

**Nothing can be serviced over a unit's roof.** A 9.15 m Shuttle leaves 1.82 m (6.0 ft) between its roof and the roof
steel. That is room to kneel, but not a place to work: the roof is an unprotected edge 30 ft up (section 5). A 32 ft
scissor beside a unit puts its deck only 0.63 m above the unit's roof (9.78 − 9.15 m, ours), so a person reaches over
the edge, not to the middle of a 2.78 × 3.07 m roof, and the compact booms reach only 12-14 ft up and over (section 4).
So a sprinkler head, light or sensor over the middle of a unit is out of reach once the units are in. NFPA 13 keeps
the 18 in under the deflectors (36 in under ESFR) clear of storage as well. So: nothing but the sprinklers goes over
the units, and whether heads are needed over enclosed steel units that have their own suppression is the first
question for the fire marshal. (Before the 2026-12-01 recheck this said 18-20 in, for PR #344's 10.5 m units.)

## 4. Which lift

### Scissor or boom

- **A 32 ft electric slab scissor does nearly everything.** Its platform rises to 32 ft and a person works to 38 ft,
  so the roof steel at 36 ft is within reach. It carries two people and 700 lb indoors, it is the cheapest to rent, and
  its guardrails are the fall protection. It only goes straight up, so it has to stand under the work, which is why
  section 3 puts serviceable items over an aisle: from the model's 3.0 m aisle it reaches 10 of the 20 lights. A
  unit's top at 30 ft is lower than the lights (10.2 m) and the roof steel (10.97 m), so the roof items, not the units,
  set this class (ours).
- **A compact electric articulating boom** reaches up and over, for the lights behind the rows or a head over a
  machine. Of the compact electric booms checked, only Genie's Z-30/20N (36 ft working height) and Z-33/18 (38 ft 10 in)
  reach a
  36 ft ceiling; JLG's E300AJP and the Z-30/20N RJ fall about a foot short. The Z-33/18 weighs 8,094 lb, about half the
  others, and goes 14 ft 1 in up and over, so it is the one to rent. It needs a harness and lanyard (section 5).
- **Not a mast lift or a ladder.** One-person mast lifts stop well short of 36 ft, and no portable ladder belongs at
  that height.
- **Rent the anti-entrapment option.** Each maker sells a guard that stops the platform before it pins the operator
  against something overhead (Genie PCON, JLG SkySense, Skyjack SGLE). Under the roof steel, with joists, sprinkler
  pipe and duct above the rails, that is the likeliest way to be hurt on a scissor.

Specification sheets read on 2026-12-01; rental rates quoted for Provo for 2026-12-02 to 04.

| Lift | Platform / working height | Width × length | Weight | Floor loading | Indoor capacity | Battery | New | Rent: day / week / 4 weeks |
|---|---|---|---|---|---|---|---|---|
| **Genie GS-3246** ([sheet](https://www.genielift.com/docs/default-source/product-specifications/slab-scissor-lifts-%28ansi%29-or-electric-and-bi-energy-lifts-%28ce%29/en/2025/gs-3232-gs-3246-product-specifications---2025---en-us.pdf)) | 32 ft 1 in / 38 ft 1 in | 3 ft 10 in × 8 ft | 5,218 lb | up to 2,227 lb a tire; 210 psf overall | 700 lb, 2 people | lead-acid; AGM or lithium optional; 115 V charger | about $31,500 (a 2024 unit with 29 h, [eLiftTruck](https://www.eliftruck.com/for-sale/Genie/GS3246)) | any 32 ft electric scissor: $328-565 / $738-1,244 / $1,501-2,737 ([DOZR](https://dozr.com/rent/scissor-lift/32-ft-electric/Provo-UT)) |
| Genie GS-3232 (same sheet) | 32 ft 1 in / 38 ft 1 in | 32 in × 8 ft | 5,367 lb | 1,909 lb a tire; 307 psf | 500 lb, 2 | as the GS-3246 | $31,550 ([Aerial Titans](https://www.aerialtitans.com/es/products/new-2026-genie-gs-3232-e-drive-scissor-lift)) | as above |
| JLG ES3246 ([sheet](https://www.jlg.com/dfsmedia/e4042b10c9ce4595b4cc059f1299f079/201955-source)) | 32 ft / 38 ft | 46 × 94.3 in | 5,620 lb | 140 psi | 705 lb, 2 | lead-acid; AGM or lithium options; 120/240 V | $26,950 ([Aerial Titans](https://www.aerialtitans.com/products/new-2025-jlg-es3246/)) | as above |
| Skyjack SJIII 4632 ([sheet](https://www.skyjack.com/sites/default/files/literature-library/SJ4626_32.pdf)) | 32 ft / 38 ft | 46 × 91 in | 5,075 lb | 204 psf | 700 lb, 2 | lead-acid or AGM | not found | as above |
| **Genie Z-33/18**, boom ([sheet](https://www.genielift.com/docs/default-source/product-specifications/articulated-boom-lift/en/2022/zboomspec_z33_18_en-us_na_lr.pdf)) | 32 ft 10 in / 38 ft 10 in; 18 ft 3 in out, 14 ft 1 in up and over | 4 ft 11 in × 13 ft 8 in | 8,094 lb | 70 psi; 203 psf | 440 lb | 48 V lead-acid | not found | any 30 ft electric articulating boom: $270-835 / $725-1,834 / $1,649-4,037 ([DOZR](https://dozr.com/rent/articulating-boom-lift/Provo-UT)) |
| Genie Z-30/20N, boom ([sheet](https://www.genielift.com/docs/default-source/product-specifications/articulated-boom-lift/en/2026/z-3020n-z-3020n-rj---product-specifications-2026.pdf)) | 30 ft / 36 ft; 21 ft 5 in out, 12 ft 8 in up and over | 3 ft 11 in × 16 ft 9 in | 14,421 lb | 103 psi; 535 psf | 500 lb | 48 V lead-acid or AGM | not found; JLG's E300AJP, a foot short, is $64,850 ([Aerial Titans](https://www.aerialtitans.com/products/new-2026-jlg-e300ajp-articulating-boom-lift)) | as above |

Used, the GS-3246 sold at auction for a median $3,750 across 126 sales in 2026, and dealers ask $8,728 on average; the
Z-30/20N's median was $6,000, with dealers asking $26,104 (Construction Equipment Guide:
[GS-3246](https://www.constructionequipmentguide.com/auction-results/aerial-lifts/genie/gs-3246),
[Z-30/20N](https://www.constructionequipmentguide.com/auction-results/aerial-lifts/genie/z-30%7C20n)).
The Aerial Titans prices come from a search engine's copy of the page, since the site blocks automated reading; check
them before relying on them.

### Where it parks and charges

- **At 3,000 ft², nowhere.** That layout has no receiving room or workshop
  ([`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)), so a
  rented lift comes through the grade-level door for the job and goes back.
- **From about 6,000 ft², in receiving and staging,** behind the grade-level door it comes in by. A GS-3246 stands on
  1.2 × 2.4 m; with room to walk round it and plug it in, mark a bay of about 2.4 × 3.6 m (ours). Keep it out of the
  powder room and every powder zone (an ordinary lift isn't built for a combustible-dust location), out of the MiRs'
  aisle and turning spots, and clear of exits, the panels' working space, extinguishers, eyewashes and showers. Make
  the bay a forbidden zone in the MiR fleet's map, as the docks and chargers are kept clear now.
- **Charging:** the lift's own charger plugs into an ordinary outlet (Genie's label reads 115 V, JLG's 120/240 V), so
  one 120 V, 20 A GFCI receptacle at the bay (ours). Prefer lithium or AGM batteries: flooded lead-acid ones vent
  hydrogen while they charge and need watering. Where and how charging is ventilated is #466's.
- **The floor:** a GS-3246 puts up to 2,227 lb on one tire, a Z-30/20N weighs 14,421 lb (535 psf). A 6-7 in reinforced
  slab carries either (ours), but check the rating of trench covers, floor plates and the MiR docks' plates before a
  lift crosses them, and route the boom round them.
- **Doors:** the 14 × 16 ft grade-level doors take any of these. Check interior doors, such as the powder room's,
  against the stowed height on the sheet before planning a job behind them.

### Own or rent

**Rent.** Ceiling jobs at 36 ft are rare: a light or its driver, a sprinkler head, a damper every four years, a
camera move. In Provo a 32 ft electric scissor is $738-1,244 a week, so two weeks a year is $1,500-2,500. Owning one is
$27,000-32,000 new or about $9,000 used, then a frequent inspection every 3 months in service and an annual one by a
qualified mechanic (A92.22), a battery every few years, and floor a small building can't spare: about $3,000-5,000 a
year (ours). Buy a used one only if the lab finds itself renting for more than about a month a year.

## 5. Fall protection

### By task

| Task | Height | What the rules say | What we'd use |
|---|---|---|---|
| Ceiling item from a scissor lift | platform up to 32 ft | A scissor lift is a mobile scaffold, not an aerial lift: OSHA's letters say 1910.67 doesn't cover it ([1997](https://www.osha.gov/laws-regs/standardinterpretations/1997-07-15-1), [2000](https://www.osha.gov/laws-regs/standardinterpretations/2000-08-01-0)), and since 2016 scaffolds in general industry follow 29 CFR 1926 subpart L ([1910.27(a)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.27)), mobile ones at 1926.452(w). OSHA's [scissor-lift page](https://www.osha.gov/etools/scaffolding/scissor-lifts) lists 1910.27, 1910.28(b)(12) and 1910.29(b): the guardrails are the fall protection | The guardrails and the closed gate; feet on the deck, never on the rails. A harness only where the lift's maker provides a rated anchor and our rule asks for one |
| Ceiling item from a boom lift | platform up to about 30 ft | "A personal fall arrest or travel restraint system ... shall be worn and attached to the boom or basket" ([1910.67(c)(2)(v)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.67)); no "belting off to an adjacent pole, structure, or equipment" ((c)(2)(iii)) | A harness on a **short restraint lanyard** to the basket's anchor, so the person can't go over the rail at all. Fall arrest from a lanyard needs about 18 ft below the platform, so low in the room a person on an arrest lanyard would hit the floor before it stopped them |
| The roof-access ladder | 36-40 ft to the hatch | A fixed ladder over 24 ft installed on or after 2018-11-19 needs a ladder safety system or personal fall arrest; an older one may keep its cage until 2036-11-18, then needs one too ([1910.28(b)(9)(i)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.28)). The system must leave both hands free and connect within 9 in ([1910.29(i)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.29)) | Whatever the building has, checked on the tour; if it has only a cage, add a rail or cable system now rather than in 2036. A ladder safety system, not the cage, is what stops a fall |
| The roof hatch | at the roof | Guardrails round a hatchway ([1910.28(b)(3)(v)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.28)), with a self-closing gate where it is the way in ([1910.29(b)(13)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.29)) | A hatch rail with a self-closing gate, if the building lacks one |
| On the roof (fans, make-up air) | at the roof | Under 6 ft from the edge: guardrail, net, travel restraint or fall arrest. 6-15 ft: the same, or a designated area for infrequent and temporary work. 15 ft or more: the same or a designated area, none if the work is infrequent and temporary, and always a work rule keeping people 15 ft back ([1910.28(b)(13)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.28)). Skylights count as holes ((b)(3)(i)) | Units placed at least 15 ft from the edge, and screens over any skylight on the way to them |
| Inside a Shuttle, on the maker's ladder or platforms | up to about 9 m (the drive bay at 8.89-9.15 m) | Neither maker publishes its method (section 2). A fixed ladder inside that runs over 24 ft needs a ladder safety system or fall arrest like any other (1910.28(b)(9)). ANSI MH24.2 says the units are not for carrying people. The inside of a unit may be a confined space (1910.146; question 1) | The maker's written US method, agreed before the order. Nobody rides the extractor unless that method allows it and the safety professional agrees |
| Low items (trays, junction boxes, cameras on columns) | under about 14 ft | Inspect before each shift, tag out defects ([1910.23(b)(9)-(10)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.23)); a ladder to an upper landing reaches 3 ft above it ((c)(11)) | Platform ladders, or the scissor |

**Never the Shuttle's roof.** Even where a lower unit leaves room to climb on, its roof is an unprotected edge more
than 4 ft up, which needs a guardrail, a net or personal fall protection
([1910.28(b)(1)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.28)),
and nothing on it is a rated anchor.

### Anchors, harnesses and inspection

- **Anchors:** 5,000 lb for each person attached, or designed by a qualified person with a safety factor of two
  ([1910.140(c)(13)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.140)). In practice that
  means the lift's own anchor, a ladder safety system's carrier, or a roof anchor an engineer has rated. Never a
  sprinkler pipe, duct, cable tray, light hook, conduit or the Shuttle's cladding.
- **What a fall arrest system must do:** hold the arresting force to 1,800 lb, stop within 3.5 ft, let nobody fall more
  than 6 ft freely, and keep the person off the level below (1910.140(d)).
- **Inspection:** every harness, lanyard and lifeline before first use in each shift
  ([1910.140(c)(18)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.140)), and out of service
  for good after it has arrested a fall ((c)(17)). A competent person inspects and records everything at least once a
  year, or as its maker asks (ANSI Z359.2-2023 §4.4.15, as quoted in an [LJB
  checklist](https://kittyhawk.assp.org/wp-content/uploads/sites/361/2026/01/FP-Handout-03.-LJB-CP-Assessment-Checklist.pdf);
  MSA asks for every 6 months).
- **The lift:** a pre-start inspection before each day's use and at every change of operator; a frequent inspection
  after 3 months or 150 hours in service, whichever comes first; and an annual one no later than 13 months after the
  last. The last two are for "a person qualified as a mechanic" (ANSI/SAIA A92.22, as [JLG's
  manual](https://www.manualslib.com/manual/1085674/Jlg-1930es.html?page=21) and
  [Genie](https://www.genielift.com/en/aerialpros/inspection) restate it; the standard itself is paywalled). A boom's
  controls are also tested each day before use
  ([1910.67(c)(2)(i)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.67)). A rented lift comes with
  the frequent and annual inspections done; the pre-start is ours.

### Training and the program

- **Before anyone is exposed to a fall,** training by a qualified person in the hazards, the equipment and how to use,
  inspect and look after it ([1910.30(a)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.30));
  in the proper care and use of the equipment (b); again when someone shows they don't have the skill (c); "in a
  manner that the employee understands" (d).
- **"Only trained persons shall operate an aerial lift"**
  ([1910.67(c)(2)(ii)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.67)).
  A scissor's users are trained as scaffold users (1926.454, through 1910.27(a)). For either kind of lift: ANSI/SAIA
  A92.24 training, then familiarization on the model actually rented, for the operator and for anyone riding along.
  Sunbelt's in-person scissor and boom course is $275 a seat
  ([Sunbelt](https://training.sunbeltrentals.com/products/mewp-boom-3b-and-scissor-3a-lift-operator-certification.aspx));
  United Rentals' virtual one is $299 plus a hands-on check ([United
  Rentals](https://www.unitedrentals.com/training/equipment-operator-training/aerial-boom-lift-3b-scissor-lift-3a-operator-certification-virtual)).
- **A written ceiling-work procedure,** one page, in the lab's SOPs: the permit to go up, the drop zone, the robots'
  hold, the gear check, the rescue plan, and who signs the area back to the robots.
- **Contractors** (Kardex's technician, the sprinkler and HVAC firms) bring their own fall-protection program, but we
  still own the floor: the zone, the robots and the lockouts.

### Rescue

The employer "must provide for prompt rescue of each employee in the event of a fall"
([1910.140(c)(21)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.140)). ANSI/SAIA A92.22 also
requires a written rescue plan for anyone on a raised platform, covering a lift that breaks down as well as a fall from
it
([IPAF](https://www.ipaf.org/sites/default/files/2019-02/IPAF%20ANSI%20Standards%20User%20Guidance%20%28TE-730-0219-2-en-US%29.pdf);
[Genie](https://www.genielift.com/en/aerialpros/mewp-safe-use-rescue-plans)), and ANSI Z359.2 asks for one wherever
personal fall protection is used (§4.4.11 in the same LJB checklist).
From a lift, rescue is lowering the platform from the ground controls or the emergency lowering, so **nobody goes up
alone**: a second trained person stays on the floor, knows that model's lowering, and keeps the zone. That person is
also who calls 911: hanging in a harness after a fall can cause suspension trauma within minutes (OSHA's bulletin
SHIB 03-24-2004).

## 6. Dropped objects, and the robots

### The zone under the work

- **The rule:** anyone exposed to falling objects wears a hard hat, and the employer adds one of toeboards, screens or
  guardrails; a canopy; or a barricaded area people are kept out of
  ([1910.28(c)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.28)). A lift's platform has
  toeboards, but a tool can still go over the rail.
- **Ours:** a barricade round the lift's footprint plus about 3 m (10 ft) each way, more where the work is over open
  powder or an open tray. OSHA gives no distance; 3 m is our figure for work 9-11 m up, with tools tethered, and a
  question for the safety professional. A 1 kg spanner dropped from 10 m arrives at 14 m/s with about 100 J.
- **Tools tethered** to the person or the platform and parts carried in a lidded bag (ANSI/ISEA 121, dropped object
  prevention). Hard hats to ANSI Z89.1 for the person on the floor
  ([1910.135](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.135)).

### The robots stay out

Yes, they must. Three reasons:
- **A falling tool lands on a robot, a tray or open powder.** A spanner into a tray of aluminium powder is a dust cloud,
  the thing the powder rules exist to prevent (`zoning-and-safety.md` §3).
- **A robot that touches the lift's base shakes the platform 10 m up.** The MiR250's scanners (about 0.2 m up) and its
  depth cameras (to 1.8 m) would usually stop it, but a stop is not a guarantee, and a chain or tape barrier can pass
  over the scanners' plane.
- **The floor person's attention belongs to the lift,** not to traffic.

How:
1. **A forbidden zone in the MiR fleet's map,** covering the barricade and the lift's route from its parking spot, set
   before the lift moves. The scheduler holds every job whose path or station is inside it. That is what keeps robots
   out; the barricade is the backstop.
2. **Any fixed arm whose reach enters the zone** is stopped and locked out (#455).
3. **Work in front of a Shuttle** (the light row at y = -1,800 mm hangs 0.24 m in front of the Shuttles' faces, over
   their docks): that Shuttle's opening closed and its trays held, since its dock and opening are under the work.
4. **Restart is local.** A person on site clears the zone, removes the forbidden zone, and resets, as
   `zoning-and-safety.md`'s remote-operation rules already ask for after an alarm.

### Inside a Shuttle

Top-section work inside a unit is the maker's, under its procedures. Ours, before the door opens: the unit in its
service state with the drive locked out (#455); the gas suppression locked out, as `zoning-and-safety.md` §3 already
asks; an O₂ reading at the service door (the open question in [`safety.md`](../notes/safety.md)); and no robot at
that unit's opening or dock until the door is shut again. A part dropped inside falls down the shaft onto the
extractor or the trays, so the maker's procedure decides where the extractor is parked, and the trays under the work
should hold nothing open: no jar without its lid, no powder.

## 7. What it adds up to

Prices read on 2026-12-01 unless marked; "ours" is an estimate. Counts are for one building of 6,000-10,000 ft²
with three people trained.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| 32 ft electric slab scissor (Genie GS-3246 class), with the anti-entrapment option, **rented** | Recommended: the way ceiling work meets 1910.27(a)/1926.452(w) and ANSI A92.22 | 1, when needed | the lift bay in receiving (TSV) | $738-1,244 a week ([DOZR](https://dozr.com/rent/scissor-lift/32-ft-electric/Provo-UT)); $26,950-31,550 to buy new ([Aerial Titans](https://www.aerialtitans.com/products/new-2025-jlg-es3246/)) | about 2 weeks a year, $1,500-2,500 (ours); its pre-start check each day it's used (A92.22) |
| Compact electric boom (Genie Z-33/18), **rented** | Recommended, only for items over machines; in it a harness and lanyard are required (1910.67(c)(2)(v)) | 0-1, when needed | delivered for the job | $725-1,834 a week ([DOZR](https://dozr.com/rent/articulating-boom-lift/Provo-UT)) | as needed |
| Full-body harness, front and back D-rings (3M DBI-SALA ExoFit 1107813) | Required for boom work and a ladder safety system (1910.67(c)(2)(v); 1910.28(b)(9)) | 2 | gear cabinet | $249.95 each ([Global Industrial](https://www.globalindustrial.com/p/hi-visibility-orange-vest-style-harness-1107813-w-front-back-d-ring-x-large)) | checked before each use (1910.140(c)(18)); a competent person yearly (Z359.2); out of service after a fall |
| 4 ft restraint lanyard (3M 1231104) | Required with the boom (1910.67(c)(2)(v)) | 2 | gear cabinet | $165.95 each ([Global Industrial](https://www.globalindustrial.com/p/1231104-web-lanyard-4l-310-cap-lbs)) | as the harness |
| Ladder safety system on the roof-access ladder (3M Lad-Saf 40 ft cable kit 6118040, a sleeve 6160054 per climber) | Required on a fixed ladder over 24 ft installed since 2018-11-19, and on every one from 2036-11-18 (1910.28(b)(9)(i)); only if the building's lacks one | 0-1 kit, 2 sleeves | the roof-hatch ladder | $799 ([Global Industrial](https://www.globalindustrial.com/p/dbi-sala-lad-saf-40-ft-vertical-safety-system-galvanized-steel-cable-6118040)) and $615-766 a sleeve ([EnviroSafety](https://envirosafetyproducts.com/products/3m-dbi-sala-6160054-lad-saf-x3-detachable-cable-sleeve-9-5mm-1-each)), plus installing | inspected as its maker asks |
| Roof-hatch guardrail with a self-closing gate (Bilco Bil-Guard 2.0) | Required round a hatchway (1910.28(b)(3)(v), 1910.29(b)(13)); only if missing | 0-1 | the roof hatch | $1,675-2,060 by hatch size ([Big Rock Supply](https://www.bigrocksupply.com/Bilco-RL2-S-36-in-x-30-in-Bil-Guard-2-0-Hatch-Railing-System.html)) | none |
| Skylight screens on the way to rooftop units | Required where people pass skylights, or guardrails (1910.28(b)(3)(i)) | count on the tour | roof | $460 each ([Fall Protect](https://store.fallprotect.com/products/flat-skylight-screens)) | none |
| Barricade kit: 8 posts with chain, 2 signs | Required: one of 1910.28(c)'s three ways; we use the barricade | 1 | stored in the lift bay | posts $38, chain $10 per 8 ft ([Uline](https://www.uline.com/BL_8934/Plastic-Crowd-Control)); about $400 with signs (ours) | none |
| Hard hats (MSA V-Gard 475367, Type I Class E) | Required where objects can fall (1910.28(c), 1910.135) | 4 | gear cabinet | $26.19 each ([Zoro](https://www.zoro.com/msa-full-brim-hard-hat-type-1-class-e-ratchet-4-point-gray-475367/i/G0009913)) | replaced as MSA asks |
| Tool tethers (Ergodyne Squids 3182, 10 lb) and a lidded parts bag | Recommended (ANSI/ISEA 121) | 2 kits | gear cabinet | $55-75 a kit ([Tractor Supply](https://www.tractorsupply.com/tsc/product/squids-3182-tool-tethering-kit-10-lb-45kg-19652-1863838)) | checked with the harnesses |
| Gear cabinet and inspection log | Recommended | 1 | beside the lift bay | about $400 (ours) | the log, kept |
| MEWP operator training, scissor and boom (ANSI/SAIA A92.24), and familiarization on each rented model | Required: for a boom, "Only trained persons shall operate an aerial lift" (1910.67(c)(2)(ii)); for a scissor, scaffold training (1926.454, through 1910.27(a)); ANSI A92.22 and A92.24 | 3 people | Sunbelt, in person | $275 a seat ([Sunbelt](https://training.sunbeltrentals.com/products/mewp-boom-3b-and-scissor-3a-lift-operator-certification.aspx)) | again when skills slip or the model changes (1910.30(c)); every 3 years is common practice (ours) |
| Fall-protection training: authorized person for each user, one competent person | Required for users (1910.30(a)); a competent person to inspect is recommended (Z359.2) | 3 + 1 | Guardian | $360 a person ([authorized](https://guardianfall.com/training/courses/edu-100-authorized-person-1)); $1,150 ([competent](https://guardianfall.com/training/courses/edu-120-competent-person-1)) | the yearly inspection of the gear |
| Written ceiling-work procedure and rescue plan | Required: prompt rescue (1910.140(c)(21)) and a rescue plan (A92.22) | 1 | the lab's SOPs | a few days' writing (ours) | reviewed yearly, with a rescue drill (ours) |
| Lift bay with a 120 V, 20 A GFCI receptacle | Recommended | 1 | receiving and staging (TSV) | $500-1,500 for the circuit (ours) | none |
| Calibration tubes, or sample-draw detection, for any gas head at the roof | Recommended | per #464 | under each head (TSV) | $100-300 a head (ours) | saves a lift at every calibration |
| The two light rows a scissor can't reach moved over reachable floor; LED fixtures with a 10-year warranty | Recommended | 10 fixtures (model) | TSV | nothing, if decided before installation (ours) | saves boom rentals |
| Kardex's and Modula's written answer on reaching the top of a 9.15 m unit in the US | Recommended, as a selection criterion | 2 makers | PR #331's quote requests | none | once, before the order |
| Clear floor at each unit's swinging side service panel | Recommended (the maker's panels) | 2 or 13 | TSV | none | kept clear |

## 8. Questions for a safety professional or the fire marshal

For a safety professional:
1. **Inside a Shuttle.** If the maker's method puts a technician inside a unit (on a ladder, or riding the
   extractor), with one way in, little room and a gas system that can flood the unit with nitrogen: is that a
   permit-required confined space entry (1910.146)? The Oregon carousel case (section 2) suggests treating it as one.
   If so, whose permit governs, ours or the maker's?
2. **The drop zone.** Is the lift's footprint plus 3 m enough for work 9-11 m up with tethered tools? Should it grow
   over open powder?
3. **Harnesses in scissor lifts.** Guardrails only, as the lift makers allow, or our own rule to clip in?
4. **Rescue.** Is a trained second person at the lift's ground controls enough, or do the roof ladder and the inside
   of the units need a rescue kit and a drill?
5. **Training cycle.** MEWP operator training renewed every 3 years and a competent person's yearly check of the
   harnesses: right for a lab that rents a lift a week or two a year?

For the fire marshal:
1. **Heads over the Shuttles.** Once the units are in, a head over the middle of a unit's roof, up to 1.82 m above
   it, can't be reached from the floor or a lift beside the unit (section 3). May heads
   be left out over enclosed steel units that have their own gas suppression and aspirating smoke detection, or must
   the branch lines run over the aisles and the gaps between units?
2. **ESFR over an enclosed unit.** Does ESFR's 36 in apply to a closed VLM, as to open storage? The model's 9.15 m
   units meet it either way (33 ft needed under ESFR, `kardex_height.md`). It decides only PR #344's 13-unit array
   under 36 ft: units of 10.05 m or 10.45 m on Kardex's grid, and how much room is left over each one.
3. **Gas detectors at the roof.** Will you accept hydrogen detection by sample draw, or heads with calibration tubes
   to the floor, so nobody goes up for each test (#464)?
4. **The lift indoors.** Any limit on where an electric lift parks and charges in the building, relative to the powder
   room and the argon users (#466)?
