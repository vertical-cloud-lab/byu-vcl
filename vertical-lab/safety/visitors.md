# Visitors and tours: visitor PPE, a dress code and a safe viewing route

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

*For [#468](https://github.com/vertical-cloud-lab/byu-vcl/issues/468), one of the standard lab items the vertical lab
([#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303), [PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318))
doesn't cover yet.* It will be combined with the other items opened the same day and with
[#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)'s eyewash, showers, extinguishers, PPE and gowning. So
it covers visitors only: who comes in, what they wear, where they stand, who goes with them, how they sign in, what
they're told and which signs they pass. Anything physical is listed in [`placements/visitors.tsv`](placements/visitors.tsv)
for the combining step. No scene file is changed.

**The building assumed** (from [#343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343) and
[PR #344](https://github.com/vertical-cloud-lab/byu-vcl/pull/344)):
- **About 36 ft clear,** from [the Newmark feedback on #343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343#issuecomment-6837686929).
  The two VLMs are the model's **9.15 m units, about 30 ft** ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at
  10.97 m. The 36 ft row of the
  [height table in `facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off),
  13 units of 10.5 m, is PR #344's array at its own height.
- *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:* this note
  first said 10.5 m units. The gallery's glass now shows a unit's top from 2.1 m back under a 9 ft head, not 1.7 m
  (§3), so a 9 ft head is enough with more room to spare.
- **3,000 to 10,000 ft²,** from [the 2026-11-28 request](https://github.com/vertical-cloud-lab/byu-vcl/issues/343#issuecomment-7236695997),
  answered in [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md).
  PR #344's 20,000 ft² plan is the large case.

Read from public pages on 2026-12-01. **Nobody was contacted and nothing was ordered.** *Ours* marks our own estimate or
choice; *(snippet)* marks a fact seen only in a search result. Positions are in the lab model's frame, in mm, as the
floor in [`out/tray_plan.json`](../out/tray_plan.json) gives them: x runs along the aisle, y across it. The aisle is
x -10,200 to 10,200 and y -5,400 to -2,400, and the Shuttles' fronts are at y -1,562. This is planning, not legal or
safety advice. The questions at the end are for the people who decide.

## Short answer

- **There are three ways to see the lab, from the cheapest to the rarest:**
  1. **A gallery behind glass,** outside the lab's west wall, looking down the aisle's 20 m length. The robots keep
     working, and nobody needs PPE or the dress code. This is the tour for most visitors.
  2. **A railed viewing bay inside,** 4.5 × 3.0 m, on the one patch of floor no robot uses: between the machining cell
     and the Meltio cell, behind the wire EDM. Up to 8 visitors go in with an escort, in the dress code and visitor PPE.
     The robots keep working.
  3. **An escorted floor walk,** for up to 4 visitors, only with the mobile robots parked on their chargers and the VLMs
     idle. All floor closer to the machines than the bay is inside some robot's lane, dock, turning circle or reach.
- **The dress code, for anyone past the gallery:** closed-toe shoes, long pants or a skirt to the ankle, long hair tied
  back, and nothing loose or dangling. It comes from the appendix to OSHA's lab standard, which is non-mandatory. Anyone
  who doesn't meet it stays in the gallery.
- **The visitor PPE station,** outside the bay's door: 24 pairs of visitor glasses, 12 reusable coats in five sizes,
  conductive skid-resistant shoe covers, hair ties, a bench and bins. It is sized for a floor group of 8.
- **Every visitor is escorted** by a trained lab member. One escort takes up to 20 in the gallery, 8 in the bay or 2 on a
  floor walk, and a floor walk also needs a second person at the fleet.
- **Sign-in comes first, then a five-minute briefing, then PPE.** The log is how the escort accounts for visitors at the
  assembly point ([#467](https://github.com/vertical-cloud-lab/byu-vcl/issues/467)). It is personal data, so it stays
  out of this repo and the streams.
- **Cost:** about **$2,400** for the bay, the station, the signs and the beacon (ours, from vendor prices). The gallery's
  glazing, one rack bay of glass and the staff door, is about **$3,700-6,600**, or **$12,300-24,600** if the wall has to
  be fire-rated. After that, about
  **$20 of consumables per floor group** and about an hour of an escort's time per tour.
- **A note for PR #344:** `footprint.py` draws a "visitor gallery" in the south-west office block. That block is about
  70 ft from the #318 floor, and the floor's west end faces the mechanical room instead. The gallery has to touch the
  floor's west end. In 3,000 ft² there is no room for a gallery at all, so tours there are the floor walk or remote.

## What other docs already settle

| What | Where | What it means here |
|---|---|---|
| Staffing: one person on the weekday day shift (31 h a week) for round 11; 5-6 FTE, or 2.5-3 with crucible robots, for ten alloys a day | [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#short-answer) | Escorts are the scarce part. A tour takes the lab's one person off the lab, so tours are booked ahead, and most visitors see the gallery or a remote tour |
| A "visitor gallery" in the support rooms (1,980 ft² together with the offices and control room) | [`facility/footprint.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/footprint.py#L185-L190), [`needs.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#6-floor-area) | The room is budgeted, but drawn in the wrong place (above) |
| 3,000 ft²: the lab floor alone, with offices on campus. 6,000 ft²: a control room and lockers. 10,000 ft²: a control room and offices | [`facility/small-high-bay.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md) | [The table by building size](#what-each-building-size-allows) |
| Robots: a risk assessment for every cell, speed and separation rules for the mobile robots, one emergency-stop network, interlocked doors | [`facility/zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#robots-and-machines) | The bay and the floor walk are inputs to that risk assessment, not a substitute for it |
| Lasers: the printers are Class 1 in normal use, and service with the beam exposed needs a laser-controlled area | [the same, §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#lasers-heat-and-molten-metal) | No bay visits or floor walks during laser service |
| Powder: antistatic clothing and a static-dissipative floor | [the same, §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion) | Visitors' shoe covers mustn't insulate them from the floor ([§4](#4-the-visitor-ppe-station)) |
| Running remotely: "The stream cameras let someone look before anyone walks in" | [the same, §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely) | The same cameras can give remote tours, and they put visitors on camera |
| Where powder lands: each source plus 600 mm, the Shuttles' openings, and the whole aisle | [`notes/floor_cleaning.md`](../notes/floor_cleaning.md#where-the-powder-lands) | Visitors never stand in a powder zone, and the aisle is one |
| Showers at the fume hood and the ICP-MS hood, O2 monitors at every argon user, three ABC extinguishers on the racking | [`README.md`, round 16](../README.md), [`notes/safety.md`](../notes/safety.md) | The bay stays clear of them, and the briefing says what their alarms sound like |
| The machining cell has its own pedestal UR10e | [`notes/machining.md`](../notes/machining.md) | The bay keeps 1.5 m from the cell's footprint |
| BYU's engineering lab safety plan (2024) | [the PDF in this repo](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf) | It has no rule on visitors, minors or dress (searched 2026-12-01). If BYU ran the lab, its campus-wide policies would need checking; this doc doesn't assume them |

The sibling issues cover the rest, and this doc points to them instead of repeating them:
- staff gowning, eyewash, showers, extinguishers and first aid: [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452);
- egress, maps, door cards, the assembly point and what the robots do on an alarm: [#467](https://github.com/vertical-cloud-lab/byu-vcl/issues/467);
- work at height on the 30 ft units: [#456](https://github.com/vertical-cloud-lab/byu-vcl/issues/456);
- food and drink: [#459](https://github.com/vertical-cloud-lab/byu-vcl/issues/459);
- hand-wash sinks at the exits: [#462](https://github.com/vertical-cloud-lab/byu-vcl/issues/462);
- lockout for contractors' work: [#455](https://github.com/vertical-cloud-lab/byu-vcl/issues/455).

## 1. Who comes, and how many

Nothing in the repo counts visitors, so this table is *ours*:

| Visit | Typical size | Where they go |
|---|---|---|
| Prospective students, a class section, outreach | 10-30 | the gallery; a class over 20 splits in two |
| Sponsors, collaborators, people from other labs | 2-8 | the gallery, then the bay |
| A reviewer or inspector who has to see a station close up | 1-4 | the floor walk |
| Contractors and service engineers | 1-3 | not a tour: they work under the lab's lockout ([#455](https://github.com/vertical-cloud-lab/byu-vcl/issues/455)) and contractor rules, and are escorted until trained |

**The design numbers** are 20 in the gallery at a time, **8 in the bay** and 4 on a floor walk. Below, "a typical tour"
means 10 people, 8 of whom go on to the bay.

## 2. The dress code

It applies to **everyone past the gallery**: staff, students, contractors and visitors alike. Staff then add
[#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)'s gowning.

| Rule | Why here | Source |
|---|---|---|
| **Closed-toe shoes** covering the whole foot, with solid uppers, not mesh or perforated | dropped jars, cups and crucible parts; powder on the floor; the units' wheels | App. A §5.1, item 7: "always wear long pants and closed-toe shoes". For employees, foot protection is also covered by 29 CFR 1910.136 |
| **Long pants,** or a skirt or dress to the ankle | skin covered against powder and splashes | App. A §1.3: "long pants or other clothing that covers the legs" |
| **Long hair tied back; no loose clothing, scarves, lanyards or dangling jewellery** | the UR arms, the VLM openings, the lathe and the EDM are all moving machinery | App. A §6: "Personnel should not wear loose-fitting clothing, jewelry, or unrestrained long hair around machinery with moving parts" |
| *Recommended:* a natural-fibre outer layer (cotton or wool), not fleece | synthetics charge up near combustible powder, and they melt | the AlSi10Mg SDS asks for antistatic clothing ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#3-safety-systems-wed-build-in)). For visitors this is advice, not a rule (ours) |
| No food, drink or gum | | [#459](https://github.com/vertical-cloud-lab/byu-vcl/issues/459) sets the rule; the briefing repeats it |

"App. A" is [Appendix A to OSHA's laboratory standard, 29 CFR 1910.1450](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450AppA):
the National Research Council's 2011 recommendations, printed with the standard and **non-mandatory**. It is the
nearest thing to a national rule on what to wear in a lab.

**The escort checks the code at sign-in.** Anyone who doesn't meet it stays in the gallery. There are no loaner shoes,
since a shoe cover over a sandal protects nothing (ours).

## 3. Where visitors go

### The gallery: behind glass, and the default

- **Where:** outside the lab's west wall, in rack W's bay 0 (y -9,124 to -6,457), the bay south of exit W's. Round 19
  (#318): the combining step settled it there ([README](README.md), "Gallery and viewing bay"), because #477's west exit
  takes bay 1 and an exit can't lead out through the gallery room; this page and `placements/visitors.tsv` still said
  "across the aisle's west end, y -6,900 to -900" until PR #489 noticed. The rest of this section was written for that
  first spot: from bay 0 the view is up the aisle's west end at a slant and across the EOS strip, not straight down the
  aisle.
- **Why there:**
  - **In the model's floor, the only clear view at eye height is straight down the aisle.** Racking lines the west,
    north and east sides, and the EOS, the machining cell and the Meltio cell fill the south side
    (`out/tray_plan.json`; the plans in [`notes/safety.md`](../notes/safety.md)).
  - From the west end, a visitor sees the whole 20.4 m of the aisle, the units docking along both rows, and both
    9.15 m units standing over the north row.
- **What has to change for it:** rack W's shelves come out of bay 0 (y -9,124 to -6,457, up to 3.6 m), so that
  visitors don't look through stored goods. Its uprights stay, and so does the ABC extinguisher hung there on
  the aisle's axis ([`notes/safety.md`](../notes/safety.md)), which is small and on an upright.
- **The robots keep working.** The glass is the separation, so nobody in the gallery needs PPE or the dress code.
- **How tall the glass has to be** (ours, from geometry): with eyes at 1.6 m, the top of the nearer 9.15 m unit is
  12.8 m away. It shows under a **9 ft (2.74 m) head** to anyone standing within 2.1 m of the glass, and under a 10 ft
  head within 2.7 m. (From the glazing's south end the unit's corner is 12.8 m off on the slant, 11.6 m of that
  straight out from the glass. The sight line rises 1.14 m to a 9 ft head and 7.55 m to the unit's top, so
  1.14 × 11.6 / (7.55 − 1.14) = 2.1 m. For PR #344's 10.5 m units it was 1.7 and 2.3 m.)
- **The glazing:**
  - **It has to be safety glazing.** A pane is in a hazardous location when it is over 9 ft², its bottom edge is under
    18 in, its top edge is over 36 in and a walking surface is within 36 in (IBC §2406.4.3, (snippet):
    [summary](https://interstateibc.org/glazing-hazardous-location/)). A gallery window meets all four.
  - **If the west wall is a fire barrier,** the glazing has to be fire-rated as well, at about three or four times the
    cost ([§8](#8-what-it-costs-item-by-item)). It would be one if it bounds a control area or an H room
    ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)).
    Ask before designing it.
- **Its size and occupancy:**
  - **Keep it under 750 ft², or under 50 people.** An accessory room that small isn't an assembly occupancy: it stays
    Group B with the offices (IBC §303.1.2, (snippet):
    [an ICC-based training deck](https://bsd.dli.mt.gov/_docs/Training/2024-IBC-Full-day-Bldg-Areas-Fire-Areas-and-Mixed-Occupancies.pdf)).
  - **Ask how its occupant load would be counted.** As standing space, at 5 ft² net a person (IBC Table 1004.5), even
    300 ft² counts as 60 people. That would need a second exit, since Group B allows one exit only up to 49 (IBC
    Table 1006.2.1).
  - A gallery 3 m deep and 6-8 m long (200-260 ft²) holds 20 people standing comfortably (ours).
- **A screen,** optional: the lab's dashboard and the VLMs' stream cameras, which show inside the units, where no
  visitor can see.
- **The gallery's door into the lab is for staff only.** Visitors reach the bay by the visitor corridor outside the south
  wall, never through the lab.

### The viewing bay: inside, with no robots

- **Where:** x 1,900 to 6,400, y -12,800 to -9,800 (4.5 × 3.0 m), just inside a visitor door in the south wall at
  x 4,150.
- **Why there:** it is the only floor in the plan big enough for a group that no robot uses.
  - **No dock, turning circle, lane or charger comes within 3 m.** The nearest docks, the fume hood's and the DED's, are
    on the aisle 3.9 m north, and their 1.8 m turning circles come to about 3.0 m. The chargers are 3.6 m away, and the
    machining cell's dock is 5.1 m to the north-west, with its lane running west from there.
  - **It keeps 1.5 m from the machining cell's footprint,** whose pedestal UR10e reaches 1.3 m. It keeps 1.0 m from the
    wire EDM's back and from the Meltio cell's side, which leaves service passages round both.
  - **It is outside every powder zone.** The nearest, the DED's, ends at about y -7,600.
  - **It keeps clear of the safety equipment.** It is 2.6 m from the fume hood and doesn't block the path to its shower,
    and the nearest O2 monitor, the DED's, is about 2.4 m north of it.
- **What it shows:** the backs of the fume hood, the DED and the EDM up close; the lathe and its arm through the
  machining cell's guarding; the Meltio cell; the 9.15 m units above the south row; and the aisle through the gaps
  between the south row's machines. That is less than the gallery shows, but it is from inside the room.
- **The robots keep working.** Three things keep them out of the bay, and the visitors' good behaviour is not one of
  them:
  1. the bay is in no lane;
  2. it is a **forbidden zone in the fleet's map,** with 0.5 m to spare. MiR's maps support forbidden zones ((snippet):
     [MiR250 user guide](https://jk.solemedia.de/fileadmin/daten/Bilder/Intralogistik/MiR_Transportsystem/MiR100_MiR200/mir250_user_guide_12_en.pdf));
  3. the MiR250s' own scanners and protective fields.
- **It is marked by a belt-stanchion rail and a yellow floor line.**
  - OSHA requires permanent aisles and passageways to be marked where mechanical handling equipment is used
    (29 CFR 1910.176(a)), and yellow is its colour for caution (1910.144(a)(3)).
  - German guidance on driverless vehicles says the same: marked routes where people and vehicles share an area, and
    physical prevention where people must not go at all ([DGUV](https://publikationen.dguv.de/widgets/pdf/download/article/5227),
    (snippet)).
- **Whether visitors may stand in a working robot area at all** is for the user's risk assessment under
  ANSI/A3 R15.08-3-2026, the user part of the mobile-robot standard
  ([ANSI](https://blog.ansi.org/ansi/ansi-a3-r15-08-1-2020-r2026-mobile-robot-safety/), (snippet)). It is
  [question 3](#9-questions-for-a-safety-professional-or-the-fire-marshal) at the end.
- **The bay is closed** during any alarm, any laser service and any work at height on the units
  ([#456](https://github.com/vertical-cloud-lab/byu-vcl/issues/456)). The tour beacon ([§7](#7-signs-and-floor-marking-on-the-route))
  shows when.
- **If the lab is a Group H room,** the visitor door has to swing outward (IBC §1010.1.2.1, on the direction of swing).

### The floor walk: robots parked

- **It is for up to 4 visitors** who need to see something close: a VLM presenting a tray, a docked unit, a station.
- **Before it starts:** the fleet is paused, the units are parked on their chargers (x -3,411 to 11, y -6,725 to
  -6,238), the VLMs are idle and the beacon is green.
  - **One escort walks with the group and a second stays at the fleet.**
  - Pausing the fleet is an operational step, not a safety function. The emergency stops and interlocks stay as they
    are ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely):
    safety functions stay local and hard-wired).
- **The route:** from the bay through the 1.1 m gap between the fume hood and the DED, then along the aisle's centre
  line. It keeps 1 m from every VLM opening and stays out of every taped powder zone. Shoe covers come off at the bay's
  door.
- **It costs lab time:** while a walk is on, no unit moves (ours: 20-30 minutes a walk). So walks are rare.

### What each building size allows

| Size | Gallery | Bay | Notes |
|---|---|---|---|
| **3,000 ft²** (74 × 41 ft) | **None.** The building has no support rooms; the offices are on campus | probably none, since the floor fills the building | a vision panel in a door at the aisle's west end, the floor walk, and remote tours as the default |
| **6,000 ft²** (100 × 60 ft) | The figure puts the control room along the north wall, behind the north row. Its view would be the backs of the glovebox and the rePowder, with the 9.15 m units beside it. Move the control room to the west end, or glaze a corridor there | behind the EDM, as above | |
| **10,000 ft²** (125 × 80 ft) | as for 6,000 ft². The 50 ft array's high bay needs its own window if it is to be seen | as above | |
| **20,000 ft²** (`footprint.py`) | drawn in the south-west office block, about 70 ft from the floor, while the floor's west end faces the mechanical room. Swap them | as above | a note for PR #344 |

## 4. The visitor PPE station

**Where:** in the visitor corridor outside the bay's door (x 2,600 to 5,500, y about -13,300). Visitors put PPE on there
before the door and take it off there on the way out.

**How it fits with #452:**
- It is the visitors' entrance and nobody else's, so it doesn't duplicate
  [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)'s staff gowning stations. If #452 puts a tacky mat or
  a gowning point at this door as well, visitors use them too.
- **Visitors never cross #452's powder boundary,** never stand in a powder zone and touch nothing. So they need none of
  the staff's ESD coats, wrist straps, face shields or gloves.
- **Hearing protection** only if the lathe ([#367](https://github.com/vertical-cloud-lab/byu-vcl/issues/367)) or the
  dust collector puts the bay over 85 dBA. Measure it once they are running.

**Quantities, for a floor group of 8** (a typical tour of 10, two of whom stay in the gallery):

| Item | Stock | Why that many |
|---|---|---|
| **Visitor safety glasses,** ANSI Z87.1+, that fit over prescription glasses | **24** | one group wearing them, one group's worth being washed, and 8 spare. Washed after every use |
| **Reusable coats,** in a colour staff don't wear, checked against [#377](https://github.com/vertical-cloud-lab/byu-vcl/pull/377)'s colour code (ours), so a visitor stands out in person and on camera | **12:** 2 S, 3 M, 3 L, 2 XL and 2 2XL | so all 8 find their size. Not disposable polypropylene, which charges up and melts. If #452 picks an FR or antistatic coat for staff, use that fabric |
| **Shoe covers, conductive and skid-resistant** | **150 pairs** (one case), one pair per visitor per entry | an insulating cover defeats the static-dissipative floor, and a smooth one slips (ours). A case lasts about 19 groups |
| **Hair ties** | 100 | for anyone with nothing to tie their hair back with |
| **A bench** | 1 | so covers go on sitting down, not standing on one foot (ours) |
| **Bins:** used covers, a coat hamper and a tray for used glasses | 3 | on the exit side of the station |

**Upkeep (ours):** the escort restocks after each tour (about 10 minutes). Coats are washed weekly while in use. Glasses
are washed and checked after each tour, and about 10 pairs are replaced a year.

## 5. The escort rule

- **Every visitor is escorted, from sign-in to sign-out.** An escort is a lab member trained on the lab's hazards and
  emergency procedures, who knows every emergency stop on the route and can pause the fleet.
- **The ratios (ours):** one escort to 20 visitors in the gallery and **one to 8 in the bay**. On a floor walk, one to
  2, plus a second person at the fleet.
- **The escort counts the group in and out,** and carries the log on an evacuation.
- **Minors** go to the gallery and the bay only, with their own adult as well as the escort (ours). If BYU ran the lab,
  its policy on minors would decide.
- **The lab's supervisor is responsible for visitors,** in App. A's words:
  - "Ensure that visitors follow the laboratory rules and assumes responsibility for laboratory visitors" (§2.4, item 5);
  - "Ensure that PPE is available and properly used by each laboratory employee and visitor" (§2.4, item 6);
  - "Unauthorized persons should not be allowed in the laboratory" (§5.1, item 20).
- **Escorts are the bottleneck.** With one person on the day shift
  ([`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#short-answer)), a tour
  takes the lab's only person away for about an hour (ours). So:
  - book tours ahead, perhaps one a week (ours);
  - offer a remote tour to anyone who doesn't need to be in the room: the stream cameras, and
    [#437](https://github.com/vertical-cloud-lab/byu-vcl/issues/437)'s menu of remote demos.

## 6. Sign-in and the briefing

**Sign-in happens at the visitor entrance, before anything else.**
- **What it records:** name, organisation, time in and out, the escort, and three ticks: dress code checked, briefing
  given, and told about the livestream.
- **Why:** an emergency action plan has to include procedures to account for all employees after an evacuation
  (29 CFR 1910.38(c)(4)). The log extends that to visitors, and the escort takes it to
  [#467](https://github.com/vertical-cloud-lab/byu-vcl/issues/467)'s assembly point.
- **How:** a paper log first, and a tablet form if tours grow. A commercial visitor-management service costs about
  $99-362 per location a month ((snippet): [Envoy](https://envoy.com/pricing)), which this scale doesn't need.
- **The log is personal data.** Keep it out of this public repo, the streams and any public dashboard, and only for as
  long as the operator's records policy says.

**The briefing takes about five minutes,** in the gallery, before anyone goes to the bay. Its content is ours, drawn from
§3 and the hazards in [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md).
The same text is on a laminated card in the gallery, at the PPE station and with the escort:
1. Stay with your escort and inside the yellow line. Touch nothing.
2. The robots move on their own and won't always stop for you. The bay is outside their reach, so don't lean over the
   rail.
3. **On any alarm, leave with your escort** by the visitor door and go to the assembly point. The oxygen alarm is a horn
   and a strobe at each argon user (the PureAire monitors in [`README.md`](../README.md), round 16).
4. Argon is invisible, has no smell and collects near the floor.
5. A metal-powder fire is never fought with water. Leave it to the staff and their Class D extinguishers.
6. The printers' lasers are enclosed. Nobody visits while one is open for service.
7. No food, drink or gum ([#459](https://github.com/vertical-cloud-lab/byu-vcl/issues/459)).
8. **The lab is livestreamed,** so you may appear on camera.
9. Where the exits are, and the nearest eyewash and shower ([#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452),
   [#467](https://github.com/vertical-cloud-lab/byu-vcl/issues/467)).

## 7. Signs and floor marking on the route

New signs follow ANSI Z535.2's format, which OSHA's sign rule, 29 CFR 1910.145, accepts.

| Where | Sign |
|---|---|
| The visitor entrance | NOTICE: All visitors must sign in. Escort required |
| The visitor entrance, or the gallery | NOTICE: This lab is livestreamed. You may appear on camera |
| The bay's door, corridor side | Mandatory: safety glasses, closed-toe shoes and long pants; tie long hair back. With the ISO 7010 eye-protection and footwear symbols |
| The bay's door | NOTICE: Authorized staff and escorted visitors only |
| The bay's two northern stanchions | CAUTION: Automated robots beyond this rail. Stay inside the yellow line |
| The bay's floor, two signs | Stay inside the yellow line |
| The gallery wall | the tour route, drawn on [#467](https://github.com/vertical-cloud-lab/byu-vcl/issues/467)'s evacuation map |
| Over the bay's door | **The tour beacon** (ours). Red: the bay is closed (an alarm, laser service, work at height). Green: a floor walk is on and the fleet is parked. Off: normal. It shows the lab's state; it isn't a safety device |

**Floor marking:** a 3 in yellow line round the bay and from the door to it (1910.176(a), 1910.144(a)(3)). The aisle's
own tape is #318's.

## 8. What it costs, item by item

Prices are vendors' list prices from 2026 search results, before tax and shipping. Coordinates are in the lab frame, in
mm.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| **Gallery glazing,** one rack bay, about 2.67 × 2.14 m of glass (61 ft²) from a 0.6 m sill to 2.74 m (9 ft), with a staff door. First proposed as about 6 m × 2.74 m, door included (175 ft²) | Recommended (ours). Once it's there, safety glazing is required (IBC §2406.4.3) | 1 bay: 61 ft² of glass and a 3 × 7 ft staff door (21 ft², ours), 82 ft² | the west wall, x -12,900, y -9,124 to -6,457 (rack W's bay 0; round 19) | **$3,700-6,600** as framed interior glass at $45-80/ft² ((snippet): [Doors22](https://doors22.com/how-much-do-glass-office-walls-cost/); the page itself, read in round 20, gives $100-300 a linear foot installed instead, about $900-2,600 for the bay's 8.75 ft, so this is on the high side). **$12,300-24,600** if it must be fire-rated, at $150-300/ft² ((snippet): [LatestCost](https://latestcost.com/fire-rated-glass-cost-per-square-foot/)). Round 20: was $8,000-14,000, or $26,000-53,000 rated, for the first proposal's 175 ft² | cleaning |
| Rack W's shelves taken out across the aisle | Recommended (ours) | 2 bays | x -12,800 to -11,800, y -5,400 to -2,400 | $0, less storage | none |
| Gallery screen, optional | Recommended (ours) | 1 | the gallery wall | about $400-700 (ours) | none |
| **Bay stanchions,** black and yellow belts, 10 ft | Recommended: a marked passageway (1910.176(a)) | 6 posts (3 cartons of 2) | the bay's corners and north side | **$357** ([Uline H-3736B/Y](https://www.uline.com/Product/Detail/H-3736B~Y/Crowd-Control/Uline-Black-Crowd-Control-Posts-with-Retractable-Belt-Black-Yellow-10), $119 a carton) | look over monthly |
| **Yellow floor tape,** 3 in × 36 yd | Required: permanent passageways marked (1910.176(a)), in yellow (1910.144(a)(3)) | 2 rolls | the bay's edge, and from the door to the bay | **$35** ([Uline S-16870](https://www.uline.com/Product/Detail/S-16870/Safety-Reflective-Tape/Uline-Heavy-Duty-Vinyl-Safety-Tape-3-x-36-yds-Yellow)) | re-tape about yearly (ours) |
| **Forbidden zone** over the bay, with 0.5 m to spare | Recommended (the R15.08-3 risk assessment) | 1 | x 1,400 to 6,900, y -12,900 to -9,300 | $0, in the fleet's map | re-check after every map edit |
| **Visitor glasses,** Z87.1+, fitting over glasses | Required for anyone exposed to eye hazards: 1910.133(a)(1) for employees, App. A §2.4 item 6 for visitors | 24 | PPE station | **$48** ([Uline S-7022 Visitor Specs](https://www.uline.com/Product/Detail/S-7022/Safety-Glasses/Visitor-Specs), $2 each) | washed after use; about 10 replaced a year, $20 |
| Glasses dispenser, 32 pairs | Recommended | 1 | PPE station, on the wall | **$182** ([Uline H-3572](https://www.uline.com/Product/Detail/H-3572/Safety-Glasses/Safety-Glasses-Dispenser-13-x-8-1-2-x-18)) | none |
| **Visitor coats,** reusable | Recommended (App. A §2.4, item 6) | 12: 2 S, 3 M, 3 L, 2 XL, 2 2XL | PPE station | **$420** ([Uline lab coats](https://www.uline.com/BL_1204/Lab-Coats), about $35 each) | washed weekly in use, about $1-2 a coat (ours) |
| Coat rack, 48 in | Recommended | 1 | PPE station, on the wall | **$335** ([Uline H-2515](https://www.uline.com/Product/Detail/H-2515/Clothing-Racks-and-Accessories/Wall-Mounted-Coat-Rack-48)) | none |
| **Shoe covers,** conductive and skid-resistant | Recommended: the static-dissipative floor ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)) | 150 pairs (300 covers) | PPE station | **$113** ([Transforming Technologies SC1207C](https://www.testequity.com/product/10069555-SC1207C)) | about $0.75 per visitor per entry |
| Dispenser for covers and hair ties, two compartments | Recommended | 1 | PPE station, on the wall | **$108** ([Uline H-8473](https://www.uline.com/Product/Detail/H-8473/Head-Protection/All-Purpose-Acrylic-Dispenser-Dual-Compartment-12-x-12-x-6)) | restocking |
| Hair ties | Recommended (App. A §6) | 100 | in the dispenser | about $10 (ours) | restocking |
| Bench, 48 in | Recommended (ours) | 1 | PPE station | **$170** ([Uline H-3009ST](https://www.uline.com/Product/Detail/H-3009ST/Lockers-and-Equipment/Locker-Room-Bench-48-x-9-x-17-Standard)) | none |
| Bins: used covers, a coat hamper, a glasses tray | Recommended | 3 | PPE station, exit side | about $60 (ours) | emptied after each tour |
| **Sign-in log** | Recommended: 1910.38(c)(4) accounts for employees, and the log extends it to visitors (ours) | 1 | the visitor entrance | about $20 for a paper log (ours); a tablet and stand, about $500-700 (ours) | 2 minutes a visitor; kept private |
| Briefing card, laminated | Recommended (App. A §2.4, item 5) | 3 | gallery, PPE station, escort | about $30 (ours) | reviewed yearly with #467's plan |
| **Signs** ([§7](#7-signs-and-floor-marking-on-the-route)) | Required where a sign warns of a hazard (1910.145); recommended otherwise | 9 | as in §7 | about $250, at $12-38 a sign ([Zoro](https://www.zoro.com/lyle-safety-sign-safety-glasses-blackyellow-u4-1649-ra14x10/i/G9636392), [Staples](https://www.staples.com/caution-signs-safety-glasses-required-10x14-040-aluminum/product_562408), [Uline](https://www.uline.com/Product/Detail/S-9962A/Workplace-Signs/Safety-Glasses-Required-Sign-Aluminum)) | checked yearly |
| **Tour beacon,** red and green, with a key switch | Recommended (ours) | 1 | over the bay's door | about $250: [Banner TL50GRQ](https://steinerelectric.com/Catalog/SignalingAlarms-And-Security/Stack-Lights-And-Accessories/Assembled-Stack-Lights/Banner-Engineering-TL50GRQ-TL50-Indicator-Tower-Light24-VAC-18-30-VDC50-mm-DiaSurface-MountGreen-Red-Lens-495277), $106, plus a switch and wiring (ours) | needs 24 V DC and the fleet's status |
| Escort training | Recommended (ours) | every escort | | | about 1 h a year each |

**Totals:**
- **Up front, without the glazing: about $2,400.** With the optional tablet and screen, up to about $3,800.
- **The glazing:** about $3,700-6,600 for the bay's glass and the staff door, or $12,300-24,600 if fire-rated (round 20;
  the first proposal's 175 ft² was $8,000-14,000, or $26,000-53,000).
- **Per floor group of 8 (ours):** about $6 of covers and $8-16 of coat washing, so **about $15-20.** At one tour a week
  with a floor group, that is about $1,000 a year with the glasses and tape, plus about 60 hours of escort time.

## 9. Questions for a safety professional or the fire marshal

1. **The gallery wall:** is the lab's west wall a fire barrier (bounding a control area or an H room), so that the
   glazing must be fire-rated? If so, how large may the glazing be?
2. **The gallery's occupancy:** is its occupant load counted as standing space or as part of the offices? How many exits
   does it need, and does it stay Group B under IBC §303.1.2?
3. **The bay:** may visitors stand inside the lab while the mobile robots run, given that the bay is in no lane, is a
   forbidden zone in the fleet's map and is railed? Or must the robots stop whenever a visitor is on the floor (the
   R15.08-3 risk assessment)?
4. **An H room:** if the lab is classed H-2 or H-3, may visitors enter it at all? Does the bay count toward its occupant
   load and exit distances?
5. **Shoe covers:** are conductive disposable covers right on a static-dissipative floor, or should visitors wear heel
   grounders, or nothing over their own shoes?
6. **Minors:** what age limit and ratio, if any, for the gallery and the bay under the operator's policy?
7. **Accounting:** is a paper log carried by the escort enough to account for visitors at the assembly point
   ([#467](https://github.com/vertical-cloud-lab/byu-vcl/issues/467))?

## Not done

- **Nothing is in the scene yet.** The combining step adds the props from [`placements/visitors.tsv`](placements/visitors.tsv),
  and no figure was rendered.
- **The bay was checked by hand** against the floor's rectangles in `out/tray_plan.json` and the round-16 safety plans,
  not with `places_check` or an arm audit.
- **The racking's real bay spacing** at the aisle's west end wasn't looked up, so "two bays" of rack W is an estimate.
- **Sound at the bay** wasn't measured or modelled.
- **BYU's campus-wide policies** on visitors and minors weren't searched.
