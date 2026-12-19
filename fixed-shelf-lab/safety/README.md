# Safety review: fixed shelves, moving robots (issue 505)

2026-12-05. For [issue 505](https://github.com/vertical-cloud-lab/byu-vcl/issues/505). Sterling asked: "Look into
safety issues (see #318 and its many associated PRs). For example, a human being up high and explosion risk (reminds
me of someone working on a city electrical line up high)."

This compares the concept in [`../README.md`](../README.md) with PR #318's design. In the concept, instruments sit on
fixed 48 x 48 in pallets in 11.6 m racks. A wire-guided Crown SP 1500-class man-up order picker places the pallets
and lifts a technician to them, and a ceiling gantry with a hanging UR12e moves samples. In #318's design, the
instruments ride powered trays inside two Kardex Shuttles, and UR12e arms on MiR250s work at the openings. This page
builds on #318's safety batch ([index](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/README.md))
and doesn't redo it.

- [`controls.tsv`](controls.tsv) lists, one per row, what each design needs that the other doesn't, counted for
  layout A (2 rack systems, 96 pallets, 2 gantries, 1 truck).
- [`numbers.json`](numbers.json) holds the headline numbers for the video, each with its source.

This is planning research, not engineering or legal advice. Every figure has a link. *Ours* marks our own arithmetic,
and *stand-in* marks a figure we could not verify.

## Short answer

The sources for each point are in the sections below.

- **The lineman comparison fits the height, not the voltage.** OSHA's line-work rule, 29 CFR 1910.269, does not cover
  installations under Subpart S, which is where 120/208 V lab instruments fall. Below 300 V its minimum approach
  distance is simply "Avoid Contact" ([1910.269](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.269),
  (a)(1)(ii)(B) and Table R-6). What carries over from line work is everything around the voltage: a second person on
  the ground, a rescue plan drilled like pole-top rescue, and first aid within 4 minutes.
- **The worst new hazard is hands-on instrument work at height from a truck built for order picking.** Crown's manual
  says "Your stockpicker is designed for orderpicking". A platform that won't come down needs "someone on the floor"
  at the manual lowering valve.
  - Removing the forks is a modification that needs Crown's written approval (1910.178(a)(4)). Crown has already told
    the team the forks "are not designed to be removed".
  - An ITSDF ruling says people may not step off an elevated platform into the racking. So everything a technician
    services must be reachable from the platform. The concept's power and data box sits at the back of a 48 in
    pallet, about 1.2 m from the platform edge, out of reach.
- **Getting down takes about 25 s if the truck works:** about 10.2 m at 80 fpm, or about 10 s with Crown's Xpress
  Lower option (*ours*, from the spec sheet). Nobody knows how long a rescue takes if the truck fails. Crown doesn't
  publish the speed of the manual lowering valve. OSHA warns that hanging in a harness can lead to "unconsciousness,
  followed by death, in less than 30 minutes".
- **The explosion risk turns on where powder and hydrogen can go, and the truck makes that matter more.**
  - Crown lists a UL EE rating as an option, so a standard SP is presumably type E, which may not enter any
    classified location.
  - With Crown's UL EE option it may enter Class I Div 2 and Class II Div 2.
  - Only an EX truck may enter Class II Div 1 or air with hazardous concentrations of aluminium dust, and Crown lists
    no EX SP.
  - No truck of any type may be used in hazardous concentrations of hydrogen (1910.178(c)(2)).

  So keep open powder on the floor in its own room, and keep the aisles unclassified.
- **Hydrogen from wet aluminium rises to the roof, which is where the gantry parks.** The parked beam is 0.75 m below
  the roof steel. Move the park down and away from the truck's lane. Treat any hydrogen warning as "lower the truck,
  power down the gantry".
- **The racks are far over the fire code's 12 ft line for high-piled combustible storage.** The uprights are 11.6 m
  (38 ft). Whether racks of working instruments count as "storage" is the fire marshal's call. If they do, IFC
  chapter 32 applies, which for racks this tall can mean in-rack sprinklers. The VLM has a different fire problem and
  a different fix: Kardex sells inert-gas suppression inside the unit.
- **The fixed shelf removes much of #318's VLM-only safety work:**
  - no UPS on every tray, so no two-source lockout;
  - no moving power, gas, water or exhaust couplings;
  - no closed 78 m³ box, where 11-13 g of wet aluminium makes 10 % of the LEL;
  - nobody ever inside a lift module.

  In exchange, it puts people at height a lot. For layout A, if every pallet above floor reach needs as much hands-on
  upkeep as #318's average powered tray, that is about **3,100-3,600 lifts and 1,600-1,900 hours a year** (an
  *estimate*, [section 9](#9-hours-at-height-an-estimate)).
- **One design change removes most of this: the truck brings the pallet down to a floor maintenance bay, and nobody
  works at height.** The operator still rides up, since that is what a man-up truck is. But they go up only to place
  and pick pallets, which is the truck's intended use. A driverless narrow-aisle truck (Jungheinrich's EKX 516a lifts
  to 13 m) would take people off the mast entirely.

## 1. What #318's batch and the facility docs already settle

| Topic | Settled | Where |
| --- | --- | --- |
| Who enforces | UOSH enforces 29 CFR 1910, adopted by reference. The city enforces the 2024 IBC and IFC with Utah amendments and the 2023 NEC from 2026-07-01 | [facility zoning-and-safety.md L136-L138](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a30dab/facility/zoning-and-safety.md?plain=1#L136-L138) |
| Electrical | 208Y/120 V. An arc-flash study and labels. UOSH enforces 1910.331-.335 and measures against NFPA 70E. A tray with a UPS has two sources | [electrical-safety.md L74, L294](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/electrical-safety.md?plain=1#L74) |
| Work at height | A rented 32 ft scissor lift for ceiling items, harnesses, a drop zone. Rescue is "lowering the platform from the ground controls", so nobody goes up to help | [working-at-height.md L322](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/working-at-height.md?plain=1#L322) |
| Powder | Open powder only in inerted enclosures or under local exhaust. Dust no deeper than 1/32 in. Class D extinguishers and sand. Bonds of 10 ohm or less, re-checked "after each movement" (NFPA 660). A dust hazard analysis | [facility L215-L222](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a30dab/facility/zoning-and-safety.md?plain=1#L215-L222), [powder-grounding-bonding.md L69](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/powder-grounding-bonding.md?plain=1#L69) |
| Hydrogen | A by-product of wet aluminium. %LEL heads at the roof deck. A warning at 10 % of the LEL (0.4 % H₂) and an alarm at 25 % | [hydrogen-detection.md L61-L62](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/hydrogen-detection.md?plain=1#L61-L62) |
| Inert gas | Argon is 1.38 times as dense as air and pools. O₂ monitors, a gas bank | [gas-cylinders.md L236](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/gas-cylinders.md?plain=1#L236) |
| Seismic | Seismic Design Category D (Lehi). USGS gives a 43 % chance of an M6.75+ earthquake on the Wasatch Front in 50 years | [facility README L193, L277](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a30dab/facility/README.md?plain=1#L193) |
| VLM fire | The array gets its own gas suppression, with aspirating smoke detection | [egress-and-emergency-info.md L103](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/egress-and-emergency-info.md?plain=1#L103) |
| VLM-only cost | Exhaust docks and downcomers, lockouts on every tray and Shuttle, in-unit hydrogen and leak sensing, and work at height, which only the VLM needs: about $106,000 once and $3,300 a year | [PR 410 note L65-L67](https://github.com/vertical-cloud-lab/byu-vcl/blob/54f49f8/vertical-lab/notes/vertical_lab_worth_it.md?plain=1#L65-L67) |

## 2. A person at height beside live instruments

### 2.1 What line work does, and what carries over

| Line-work practice | The rule | Carries over to a technician on the truck? |
| --- | --- | --- |
| Minimum approach distance | Table R-6: 0.050-0.300 kV "Avoid Contact"; 0.301-0.750 kV 0.33 m ([1910.269](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.269)) | **In spirit.** 1910.269 itself doesn't apply: it excludes installations "covered by subpart S" ((a)(1)(ii)(B)). NFPA 70E's boundaries do the job here (2.3) |
| Insulated, dielectric-tested aerial devices | Electrical tests "in conformance with the requirements of ANSI A92.2" ([1910.67(c)(3)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.67)) | **No.** They protect against a boom touching a kV line. At a pallet the hazard is a hand on a live part, and an order picker's mast isn't insulated. Don't count the platform as insulation |
| Two people present | Only for lines "energized at more than 600 volts" ((l)(2)(i)(A)) | **Yes, for rescue rather than voltage.** Crown's manual needs someone on the floor to lower a stuck platform (2.4) |
| Rescue training, first aid nearby | Training in "pole-top and manhole rescue" ((a)(2)(i)(B)); at a fixed site a trained person reaches each worker "within 4 minutes" ((b)(1)(ii)) | **Yes.** A written platform-rescue plan, drilled, with the second person trained in first aid |
| Fall protection in the bucket | "Each employee working from an aerial lift shall use a travel restraint system or a personal fall arrest system" ((g)(2)(iv)(C)(1)) | **Yes.** The SP's own tether and harness, which Crown says to attach before operating |

### 2.2 Which rules cover the truck, and what they allow

- **It is a powered industrial truck, not a MEWP.** OSHA's eTool lists order pickers under Class II, electric narrow-aisle
  trucks ([OSHA](https://www.osha.gov/etools/powered-industrial-trucks/types-fundamentals/types/classes)). OSHA has
  written that "A platform attached to the forks of a forklift would not be considered an aerial lift"
  ([2002-03-08](https://www.osha.gov/laws-regs/standardinterpretations/2002-03-08-0)). So 1910.178 and ANSI/ITSDF B56.1
  govern it. The MEWP standards (ANSI/SAIA A92.20/.22/.24) don't.
- **B56.1 allows this truck to lift a person.** "Only operator-up high lift trucks have been designed to lift
  personnel" (4.17.1). Fall restraint must be "in place and properly used" (4.17.2(c)), and overhead protection
  provided "as indicated to be necessary by the operating conditions" (4.17.2(e)). "An emergency lowering means
  operable from the ground shall be provided" (7.38.4(a)). All three come from B56.1a-2018, in
  [Cal/OSHA's excerpts](https://www.dir.ca.gov/oshsb/documents/Excerpts-from-ANSI-ITSDF-B56.1a-2018-Safety-Standard-for-Low-Lift-and-High-Lift-Trucks.pdf).
- **OSHA has no specific rule for elevating personnel on a truck any more.** 1910.178(m)(12) is "[Reserved]", removed
  by 68 FR 32638 in 2003 ([1910.178](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.178)). OSHA
  instead relies on B56.1 4.17.2(c) and the general duty clause
  ([2004-06-28](https://www.osha.gov/laws-regs/standardinterpretations/2004-06-28)). "Falling from an elevated powered
  industrial truck platform would be considered a recognized hazard", and harnesses are "the appropriate form of fall
  protection" ([2002-12-12](https://www.osha.gov/laws-regs/standardinterpretations/2002-12-12)).
- **Intended use: order picking.** Crown's manual says "Your stockpicker is designed for orderpicking"
  ([SP 1500 Operator Manual](https://crown.com/content/dam/crown/pdfs/en-us/operator-manuals/man-up-trucks/SP%201500%20(english).pdf),
  p. 11). Nothing in it covers servicing fixed equipment from the platform. Crown should say in writing whether that
  is within intended use (question C1).
- **Removing the forks is a modification.**
  - 1910.178(a)(4): "Modifications and additions which affect capacity and safe operation shall not be performed by
    the customer or user without manufacturers prior written approval." (q)(6) also forbids "the elimination of any
    parts".
  - ITSDF reads B56.1 the same way: removing a guard "is a modification of equipment and requires manufacturer
    approval" ([interpretation 1-96](https://www.itsdf.org/forms/interpretations/2316_B56-1-Interpretations-recent.pdf)).
  - A Crown representative's first answer was "The SP forks are not designed to be removed" (the chat quoted in
    [issue 505](https://github.com/vertical-cloud-lab/byu-vcl/issues/505#issuecomment-7428734676)).
  - If the maker says no, a registered professional engineer's written approval makes the violation de minimis. But
    the engineer must first "address all safety and/or structural issues contained in the manufacturer's disapproval"
    ([OSHA 2004-03-30](https://www.osha.gov/laws-regs/standardinterpretations/2004-03-30-0)).
  - Without forks, the manual's own instruction has nothing to stand on: "If you must step onto a pallet, stay to the
    center, between the supporting forks" (p. 18).
- **Work only from the platform.** ITSDF was asked: "is it acceptable for personnel to leave the work platform when
  elevated and enter into the racking or other storage location?" It replied: "No."
  ([interpretation 1-67](https://www.itsdf.org/forms/interpretations/26_B561interpretations.pdf), 2001; the question
  was about an extra work platform on an order picker).
  - A 48 in pallet on a 42 in frame puts the pallet's back about 1.2 m from the platform edge.
  - So isolation switches, power and data, and anything serviced must face the aisle.
- **No extra electrical devices or new battery types without Crown.** The manual's decal reads "This truck is EE
  rated. Adding electrical devices could cause a fire or explosion, as well as void the EE rating. Written approval
  must be obtained from Crown prior to adding electrical device(s)" (p. 108). The same goes for "a new type of
  electric power source" (p. 108). Bolting a battery-powered arm to the truck, an idea earlier in the issue thread,
  falls under this.
- **Keep the gates interlocked.** The spec sheet offers "Side gates raised travel and lift/lower functionality –
  programmable" (option 27,
  [spec sheet](https://www.crown.com/content/dam/crown/pdfs/en-us/specifications/SP-1500-Spec-Sheet-EN-US.pdf)). Don't
  order it for this use.

### 2.3 Electrical work at a pallet

- **The rule is to de-energize first.** "Live parts to which an employee may be exposed shall be deenergized before
  the employee works on or near them", unless that "introduces additional or increased hazards" or is infeasible
  ([1910.333(a)(1)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333)). Lockout and tagging
  follow (1910.333(b)(2)).
- **NFPA 70E boundaries.** The 2024 table is Table 130.4(E)(a), reproduced by
  [UConn EHS](https://ehs.media.uconn.edu/wp-content/uploads/sites/3238/2025/04/ApproachBound2024Access.pdf).
  208 V phase to phase falls in the 151-750 V row:
  - limited approach boundary: 3.1 m (10 ft) for exposed movable conductors, 1.0 m (3 ft 6 in) for fixed circuit
    parts;
  - restricted approach boundary: 0.31 m (1 ft).

  A 120 V-only circuit is in the 50-150 V row, where the restricted boundary is "Avoid Contact". A technician on the
  platform works within 1 m of everything on the pallet's face. So any exposed live part in an open instrument puts
  them inside the limited approach boundary: qualified persons only.
- **Energized work needs a permit.** NFPA 70E requires an energized electrical work permit for energized work, except
  voltage testing, troubleshooting and visual inspection ([Fluke](https://www.fluke.com/en-gb/learn/blog/safety/energized-electrical-work-permits),
  citing 130.2(B)(3) of the 2018 edition).
- **Arc flash at these voltages is small, but not zero.** By 70E's table method, panelboards rated 240 V and below,
  with at most 25 kA available and a clearing time of 0.03 s, are PPE category 1 with a 485 mm (19 in) arc-flash
  boundary ([UConn EHS, 2024 tables](https://ehs.media.uconn.edu/wp-content/uploads/sites/3238/2025/04/2024-NFPA-70E-Tables-Accessible-1.pdf)).
  The real difference from the floor is the reaction: a shock or flash that makes someone step back on the floor
  happens here at an open platform edge, held only by the tether.
- **Lockout must be possible from the floor.**
  - If the isolation point is on the pallet, the lock goes on at 10 m, and someone has to ride up again to take it off.
  - Instead, give each pallet circuit a labelled, lockable breaker at floor level. The technician locks out before
    going up, then tests before touching at the pallet (#318 cites 1910.333(b)(2) for the test:
    [electrical-safety.md L330-L331](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/electrical-safety.md?plain=1#L330-L331)).
  - A UPS on a pallet brings back #318's two-source problem.
- **Rule for the platform:** no energized work at height beyond voltage testing and visual checks.

### 2.4 Falls, rescue and getting down

- **The truck ships with the fall protection.** The SP comes with a "Retractable tether and body harness" (spec sheet,
  standard equipment). The manual says "Before operating the truck attach the harness and lanyard" (p. 18) and "The
  anchorage bar is intended for one person" (p. 57). So one person rides, and the second stays on the floor.
- **Getting down from the top.**
  - The SP 1510's highest operator stand height is 408 in (10,363 mm), and the lowered stand height is 206 mm (spec
    sheet).
  - Standard lowering is 80 fpm (0.41 m/s) at every voltage. Xpress Lower gives 205 fpm (1.04 m/s) under 680 kg,
    falling to 110 fpm at 1,135 kg.
  - From the top that is about **25 s**, or **10 s** with Xpress Lower (*ours*: 10.16 m / 0.41 and / 1.04 m/s), plus
    the cushioned stop.
- **If the truck won't lower.** The manual says: "If you cannot lower the platform, have someone on the floor assist
  you by using the manual lowering valve. Stay in contact with the person on the floor" (p. 77).
  - It also warns of slack chains: "A slack chain condition can cause serious injury by allowing the platform to drop
    suddenly" (p. 77).
  - The valve is drawn "inside" on p. 29 and "under rear cover", next to the battery access, on p. 33.
  - The manual gives no lowering speed for it.
  - HSE's [HSG76](https://www.hse.gov.uk/pubns/priced/hsg76.pdf) asks for the same ground-level emergency lowering
    (p. 74). It adds a procedure for when "the operator be blocked in an elevated position", and says any escape
    harness should be "inspected regularly", with regular training.
- **If neither works,** the person waits for the fire department or a MEWP.
  - OSHA: "suspension in a fall arrest device can result in unconsciousness, followed by death, in less than 30
    minutes", so "Rescue suspended workers as quickly as possible"
    ([SHIB 03-24-2004, updated 2011](https://www.osha.gov/sites/default/files/publications/SHIB032404.pdf)).
  - The employer "must provide for prompt rescue"
    ([1910.140(c)(21)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.140)).
  - With the forks off, the front of the platform is an open edge with nothing below. Ask Crown whether the tether's
    length keeps a person from going over it (question C3).
- **A fire under the truck.** The battery, lead-acid or V-Force lithium-ion (option 29), rides in the power unit at
  the foot of the mast. A battery fire puts the operator above it, and the lowering valve is next to the battery
  access.

## 3. Explosion and fire

### 3.1 Combustible aluminium powder

- **Settled:**
  - NFPA 660 (2025) "combines and supersedes" NFPA 61, 484, 652, 654, 655 and 664
    ([Exponent](https://exponent.com/article/new-nfpa-consolidated-standard-combustible-dusts)). Utah's IFC still
    names 484 ([facility L137](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a30dab/facility/zoning-and-safety.md?plain=1#L137)).
  - The facility doc's rules apply unchanged: a dust hazard analysis, housekeeping, Class D, and open powder only in
    enclosures.
- **New with the fixed shelf: powder at height spreads downwards.** A spill at 10 m falls through open pallet levels
  onto every instrument below, onto the truck and into the aisle. Then it has to be cleaned up at height with a
  combustible-dust vacuum.
  - Rule: no open powder at height.
  - Powder stations go on the floor, in the powder room. Closed metal cans can ride on pallets, as #318 already
    requires lids on in transit
    ([powder-grounding-bonding.md L121](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/powder-grounding-bonding.md?plain=1#L121)).

### 3.2 Hydrogen under the roof

- **Hydrogen goes up, fast.** It is "14 times lighter than air and rises at a speed of almost 20 meters per second"
  ([DOE](https://www.energy.gov/sites/prod/files/2017/03/f34/fcto_h2_safety.pdf)). Its lower explosive limit is 4 %
  ([NOAA CAMEO](https://cameochemicals.noaa.gov/report?key=CH8729)). #318 covers where it comes from: wet aluminium,
  about 1.3 L per gram.
- **Better than the VLM:** open racks have no closed box. In a Shuttle, the top 0.5 m of a closed 78 m³ unit reaches
  10 % of the LEL from 11-13 g of aluminium
  ([hydrogen-detection.md L57](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/hydrogen-detection.md?plain=1#L57)).
  #318 singles out chilled-water leaks "above all at the CombiTac docks" (L49). Fixed piping has no docks.
- **Worse: the gantry parks where hydrogen collects.**
  - The beam's centre parks at 12.95 m, under roof steel at 13.7 m ([`geom.py`](../geom.py)).
  - Up there are its drives, brakes and a UR12e whose datasheet gives IP54 and no hazardous-location rating
    ([UR12e datasheet](https://www.universal-robots.com/manuals/latest/en/datasheets/ur12e/)).
  - The technician on the platform is the next-highest thing.
- **Controls:**
  - %LEL hydrogen heads at each park (#318's type).
  - At the 10 % warning: the gantry drives down and powers off, the truck lowers and won't rise, and #318's high
    exhaust runs.
  - Better still, park the gantry low, at the end of the row.

### 3.3 Area classification, and which truck may enter

OSHA's table is 1910.178(c)(2) ([1910.178](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.178)).
Crown lists "UL EE Rating" as option 35 for the SP, so the standard truck is presumably type E (question C5)
([spec sheet](https://www.crown.com/content/dam/crown/pdfs/en-us/specifications/SP-1500-Spec-Sheet-EN-US.pdf)). The
manual warns against driving "a type E or ES truck into an area restricted to EE or EX trucks" (p. 37).

| Location (NEC Art. 500 terms) | Trucks OSHA allows | The SP |
| --- | --- | --- |
| Hazardous concentrations of hydrogen | **None**: trucks "shall not be used in atmospheres containing hazardous concentration of ... hydrogen" ((c)(2)(i)) | no |
| Class I Div 2 (gas normally contained; e.g. near a hydrogen source) | "DY, EE, or EX" ((c)(2)(iv)) | only with the UL EE option |
| Class II Div 1 (dust in suspension), or hazardous concentrations of "metal dust, including aluminum" | "Only approved ... EX" ((c)(2)(vi)(a), (ii)(a)) | **no**: Crown lists no EX SP |
| Class II Div 2 (dust not normally in suspension) | "DY, EE, or EX" ((c)(2)(vii)) | only with the UL EE option |

"No repairs shall be made in Class I, II, and III locations" ((q)(2)). The aisles should therefore stay unclassified.
That holds if no powder station or hydrogen source sits in the racks, and it is the strongest reason for keeping
powder on the floor. The area classification itself belongs to the dust hazard analysis and the fire marshal.

### 3.4 Static on the truck and the person

The SP runs on polyurethane tyres (spec sheet 3.1). #318 found MiR250s "floating on their tyres until on a plate",
and set metal bonds of 10 ohm or less, re-checked "after each movement"
([powder-grounding-bonding.md L69, L121](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/powder-grounding-bonding.md?plain=1#L69)).
A person on an insulated platform opening a powder container would be an uncontrolled charge source.

- Rule: never open powder on or from the truck.
- If that ever changes, the truck needs sprung ground shoes and a bond check like #318's lift shoes ([bill](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/out/bill.json) L240), and
  the rider needs static-dissipative footwear on a dissipative mat (question C5).

### 3.5 Fire protection: tall open racks against enclosed VLMs

- **High-piled storage.** The 2024 IFC as Utah adopts it defines high-piled combustible storage as combustibles "on
  pallets, in racks or on shelves where the top of storage is greater than 12 feet (3658 mm) in height"
  ([UpCodes, IFC 2024 Utah](https://up.codes/viewer/utah/ifc-2024/chapter/2/definitions)).
  - The definition's high-piled storage area includes "operating aisles".
  - The official may apply 6 ft to "Group A plastics", which could take in filament spools and plastic labware.
  - Chapter 2 also defines "automated rack storage", which may describe both the gantry and the VLM.
- **Is it storage at all?** We found no code text saying whether racks of operating instruments are storage. It is
  the fire code official's call (question F1).
- **If it is storage,** IFC chapter 32 governs. In the 2021 text, *shelf* storage "15 feet (4572 mm) or more in
  height shall be protected in an approved manner with special fire protection, such as in-rack sprinklers"
  (§3207.2.1). For *rack* storage, the notes to Table 3206.2 let the official require "additional in-rack sprinklers"
  ([UpCodes, IFC 2021 Utah](https://up.codes/viewer/utah/ifc-2021/chapter/32/high-piled-combustible-storage); the
  2024 text was not checked).
- **Sprinklers versus solid decks.** Solid pallet decks at eight levels would shield a fire low in the rack from the
  roof sprinklers. That is our reasoning, not a code finding, so ask about in-rack protection or detection at each
  pallet.
- **The VLM's version of the problem.** Kardex: "Sprinkler heads are designed for open warehouse layouts", and "The
  enclosed structure limits airflow, which can allow heat and smoke to build up undetected". It offers Fike IG-100
  nitrogen suppression and Xtralis sampling "inside the VLM"
  ([Kardex, 2025-11-06](https://kardex.com/en-us/blog/vlm-warehouse-fire-suppression-system)). That fix brings its
  own question: whether the inside of a suppressed unit is a permit-required confined space
  ([lockout-tagout.md L576](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/lockout-tagout.md?plain=1#L576)).
- **The parked gantry and the sprinklers.** A beam parked 0.75 m below the roof steel may block ceiling sprinklers
  (question F3).

### 3.6 Batteries and heated instruments

- **Truck charging.** "Battery charging installations shall be located in areas designated for that purpose" ((g)(1)).
  They need ventilation, fire protection and protection from trucks ((g)(2)), and no sparks or flames nearby ((g)(11))
  ([1910.178](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.178)). Risk Logic adds that
  chargers should not be "placed within storage racking", and recommends 10 ft (3.0 m) from combustibles
  ([Risk Logic](https://risklogic.com/lift-trucks-choosing-the-correct-type-and-recommendations-for-associated-hazards)).
  What NFPA 505-2024 says about lithium-ion trucks was not verified.
- **3-D printers.** Purdue's EHS says "Never leave printers unattended during operation"
  ([Purdue](https://www.purdue.edu/operations/ehs/3d-printer-safety/)). At 10 m in a lights-out lab, nobody is near.
  In the VLM, a printer sits inside the unit and its suppression, if fitted.
  - Rule: put printers and other heaters on the low levels, or in enclosures with detection, automatic suppression and
    a power cut tied to the fire alarm.

### 3.7 A person at height can't run

On the floor, a person walks away from a fire, a gas alarm or a dust cloud. On the platform they wait at least 25 s,
and much longer if the truck fails, then walk to an exit. So the fire alarm, the hydrogen warning and the O₂ alarm
should all mean "lower now". The rescue plan must cover a fire below the platform, including the truck's own battery.

## 4. Robots and people: the gantry above the truck

- **The standards.**
  - ISO 10218-2:2025 covers robot cells, including lab automation: "Applications for the automation of laboratories
    are not considered as medical or healthcare of a person".
  - It excludes "lifting or transporting people" and "multi-purpose lifting devices or machinery, e.g. cranes, forklift
    trucks" ([ISO](https://committee.iso.org/standard/73934.html)).
  - ANSI/A3 R15.06-2025 is the US adoption of ISO 10218 parts 1 and 2
    ([A3](https://www.automate.org/news/new-ansi-a3-r15-06-2025-american-national-standard-for-industrial-robot-safety-now-available-for-purchase)).
  - So the gantry cell is in scope, but the truck and the person on it are not. The interlock between them needs its
    own risk assessment.
- **The arm and the gantry's own axes.**
  - The UR12e is "In compliance with EN ISO 13849-1 (PLd Category 3)", mounts in "Any orientation" and weighs 33.5 kg
    ([datasheet](https://www.universal-robots.com/manuals/latest/en/datasheets/ur12e/)).
  - A category 1 stop leaves it "in a power off state with brakes engaged"
    ([UR12e manual](https://www.universal-robots.com/manuals/EN/PDF/SW5_20/user-manual-UR12e-PDF_online/733-429-00_UR12e_User_Manual_en_Global.pdf),
    p. 171).
  - To free someone clamped by it, "two or more people are required to do the forced back-driving" (p. 176). At 13 m
    that means the truck or a MEWP.
  - The X beam, carriage and climbing Z axes are custom, and UR's rating covers none of them.
- **Gravity-loaded Z axes.** "Should a person be able to stay completely or partially below the vertical axis", DIN
  and DGUV suggest "a holding brake in combination with a redundant brake system", with cyclic brake tests
  ([Stöber](https://www.stoeber.de/en/hot-topics/safety-technology/), citing DGUV information sheet No. 005 (2012)
  and ISO 16090-1 Annex G). Here a
  person is below the Z axes every time the truck is raised.
- **Dropped objects.**
  - The parked beam is 0.46 m above the truck's overhead guard at full lift ([`geom.py`](../geom.py)). An overhead
    guard "cannot protect against every possible impact" (B56.1a-2018 4.5.1.2, Cal/OSHA excerpts above).
  - OSHA keeps people from under an elevated truck: "No person shall be allowed to stand or pass under the elevated
    portion of any truck" ((m)(2)). The same logic says nobody should be under a parked gantry.
  - So park the gantry beside the truck's lane, not above it.
- **Performance level of the interlock.**
  - ISO 13849-1:2023 "does not specify the safety functions or required performance levels"
    ([ISO](https://committee.iso.org/standard/73481.html)).
  - ISO 10218-2:2025's default for a protective stop is "PL d or SIL 2"
    ([IBF summary](https://www.ibf-solutions.com/en/seminars-and-news/news/new-standards-for-industrial-robots-en-iso-10218-1-and-2)).
  - Holding the gantry still while a person is raised under it protects against crushing. Expect at least PL d, with
    the risk assessment setting the final level.
  - Sense the truck's position and its platform height, plus a monitored safe-park position on the gantry.
- **Restart.** The concept releases the gantry "the moment it leaves". OSHA's technical manual allows no servicing
  during automatic operation "unless there is safeguarding that will prevent operation or cause a stop (and not allow
  restart)" ([OSHA OTM](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4)). The 2025 ISO 10218 revised
  "start interlock, restart interlock and reset" (IBF, above).
  - Release only once the truck is out, the aisle entry is closed or sensed clear, and someone resets from outside
    the zone with a view of it.
  - Add floor-level presence sensing under each gantry.

## 5. Truck operations and racks

- **Very narrow aisles and pedestrians.**
  - HSG76 says to "separate pedestrian activities from areas where trucks are operating, where reasonably
    practicable". It adds: "Drivers should not operate if a pedestrian is in their immediate area", and "Site-specific
    control measures are particularly important in racking aisles" ([HSG76](https://www.hse.gov.uk/pubns/priced/hsg76.pdf)).
  - Crown's in-aisle pedestrian detection "alerts the operator"; the page doesn't say it stops the truck
    ([Crown AU](https://www.crown.com/en-au/forklifts/man-up-order-pickers/sp-1500-stockpicker.html)).
  - Wire guidance only steers, and the operator drives and lifts
    ([issue 505](https://github.com/vertical-cloud-lab/byu-vcl/issues/505#issuecomment-7428746220)).
  - In layout A the open floor in front of the racks is the aisle. Close it with gates or light curtains while the
    truck works.
- **Seismic design.** IBC 2209.1: racks "shall be in accordance with RMI ANSI/MH 16.1", seismic per ASCE 7 15.5.3
  ([UpCodes, IBC 2021 Utah](https://up.codes/viewer/utah/ibc-2021/chapter/22/steel); the 2024 text was not checked).
  The [RMI FAQ](https://og.mhi.org/rmi/faq) says:
  - it recommends the current edition, MH16.1-2023;
  - the permit needs calculations "sealed" by a registered design professional, covering the building too if the rack
    connects to it;
  - in Seismic Design Category D, loads should be contained "such that the pallet can be tilted to 20 degrees" without
    anything falling off, which for instruments means restraints;
  - FEMA 460 has "special considerations for racks accessible to the general public", which matters if #318's visitor
    bay carries over.
- **Tying the racks to the building.** The concept ties them to the roof steel ([`geom.py`](../geom.py)). RMI: "It is
  generally not a good idea to tie racks to the wall", and "The seismic analysis of the rack and the building being
  tied together is extremely complex, and the connection is best avoided". It suggests "heavy- duty anchor patterns
  with larger base plates or cross aisle tie configurations" instead.
  - The uprights are 11.6 m on 1.07 m frames, a 10.9:1 height-to-depth ratio (*ours*).
  - HSG76: "where ratios are greater than 10:1, the manufacturer should provide specific guidance" (p. 112).
- **Impact and inspection.**
  - Use "renewable column guards", and guard corner uprights in a conspicuous colour (HSG76 para. 639).
  - Inspect "As a minimum ... annually", and after an earthquake (RMI).
  - Display load plaques (RMI).

## 6. Inert gas at height

- **Argon falls, so a leak at height reaches everyone.** Argon is 1.38 times as dense as air and pools (#318,
  [gas-cylinders.md L236](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/gas-cylinders.md?plain=1#L236)).
  A leak at a pallet 10 m up drains down through the levels into the aisle. The technician on the platform is at the
  source, and the person on the floor stands in the pool.
- **What the fixed shelf needs:**
  - a padlockable isolation valve with a bleed for every pallet's gas drop, at floor level (#318's P3 valve, bill L134);
  - an excess-flow valve on each drop;
  - hard-piped risers guarded against the truck;
  - O₂ monitors at floor level in the aisle, and a personal O₂ monitor on the rider.
- **What the VLM needs instead:** gas through the dock couplings, a flexible hose loop at each Shuttle (L215) and an
  O₂ sensor inside the unit (L213). The fixed shelf has no moving gas couplings, but it has more joints, at height.

## 7. Better and worse than the VLM

| | Fixed shelf | VLM (#318) |
| --- | --- | --- |
| **Power** | **Better:** hardwired branch circuits, so an emergency power-off cuts everything | Each powered tray has its own UPS, so two sources; pulling a tray leaves outlets live ([electrical-safety.md L74](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/electrical-safety.md?plain=1#L74)) |
| **Couplings** | **Better:** none move. Power is wired, and gas, chilled water and exhaust are piped, permanently | Shuttle 1's dock mates 9,400 times a year ([upkeep.md L201](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/upkeep.md?plain=1#L201)); #318 singles out chilled-water leaks at the docks as a hydrogen source |
| **Enclosed volume** | **Better:** open racks, nobody enters a machine | A closed 78 m³ box (11-13 g of wet Al to 10 % of the LEL); inside a suppressed unit may be a confined space |
| **Exhaust** | **Better:** ducted for good | Duct docks and tray ports (#318 bill L394-L395) |
| **Seeing a problem** | **Better:** every instrument is in view of cameras and the gantry | Trays out of sight until presented |
| **Hands-on service** | **Worse:** at height on a truck, about 1,600-1,900 h a year for layout A (*estimate*) | At the opening, both feet on the floor |
| **Rescue** | **Worse:** a second person on the floor; about 25 s to get down; stuck platform means the manual valve | Nobody at height for routine work |
| **Vehicle** | **Worse:** truck rules (training, daily checks, pedestrian separation in a narrow aisle), the fork modification, the intended-use question | MiR250s on the floor (in #318 already) |
| **Classified areas** | **Worse:** the truck may never enter hydrogen or aluminium-dust atmospheres, and needs EE even for Div 2 | The units stay put; the MiRs carry closed lids |
| **Structure** | **Worse:** 11.6 m racks at 10.9:1, tied to the roof against RMI's advice, SDC D, impact, yearly inspection | Kardex designs, anchors and services the units |
| **Fire** | **Worse, probably:** likely a high-piled storage review and in-rack protection; a fire in an open rack spreads up | Its own suppression and aspirating detection, a question of confined space instead |
| **Robots over people** | **Worse:** the gantry parks above the raised truck, in the hydrogen layer | Arms work at floor level |
| **Powder** | **Worse if powder goes up:** a spill falls through every level | A spill stays on its tray, inside the unit |
| **Both** | A MEWP for ceiling items (the order picker isn't one); Class D; the arc-flash study; #318's roof hydrogen heads | |

**What [`controls.tsv`](controls.tsv) adds up to** (*ours*, layout A, low to high):
- **Fixed shelf only:**
  - $96,000-249,000 once in cash;
  - $3,000-8,000 a year in cash;
  - $103,000-133,000 a year of staff time, of which $97,000-126,000 is the second person on the floor (1,620 h at
    #318's $59.84-77.54 an hour).
- **Fixed shelf, conditional or optional:** another $40,000-151,000 for in-rack sprinklers, the UL EE option, a
  PE's fork analysis, Xpress Lower and truck bonding.
- **VLM only,** at #318's counts: $89,000-221,000 once, $40,000-120,000 of it the unpriced in-unit suppression (a
  stand-in). PR 410 counted about $106,000 without it.
- **The floor-bay change** (section 8) costs $19,000-63,000 once, and removes most of the fixed-only staff time.

## 8. Design changes that remove the worst hazards

In order of how much each removes. [`controls.tsv`](controls.tsv) prices what is needed if they are *not* made.

1. **A floor maintenance bay.** The truck, used as intended, with its forks on, brings the pallet down to a bay with
   power and data at floor level. All hands-on work happens there.
   - **Removes:** energized work at height, the fork modification and its approval, most of the at-height hours, and
     the rescue load beyond the ride itself.
   - **Costs:** each pallet needs an interlocked plug-in power and data connection that is disconnected before a lift,
     which gives back a little of the hardwired gain, plus truck time for every visit.
2. **Automate the moves.** A driverless narrow-aisle truck takes people off the mast entirely. Jungheinrich's EKX
   516a lifts 1,600 kg to 13,000 mm on "wire guidance in combination with RFID transponders". Its "personal
   protection scanners" give "360° safety", so it can run "without fencing and Area Access Control"
   ([Jungheinrich](https://www.jungheinrich.co.uk/automation/mobile-robots/automated-vna-storage/ekx-514a-516ka-516a-108390)).
   That moves the design towards an automated storage system, which is what a VLM already is.
3. **If people must still go up:**
   - keep the forks;
   - work only from the platform;
   - put the isolation and service points on the aisle face;
   - lock out at floor level, and do no energized work at height beyond testing;
   - have two people, a drilled rescue plan, a personal gas monitor and interlocked gates.
4. **Powder on the floor only.** Keep the racks and aisles unclassified so an E or EE truck may enter. Only closed
   metal cans ride on pallets.
5. **Move the gantry's park** low and beside the truck's lane.
   - Fit hydrogen heads at the park, with an interlock.
   - Give the Z axes redundant brakes and brake tests.
   - Make the truck-gantry interlock at least PL d, with a manual reset from outside the zone and floor presence
     sensing.
6. **Freestanding racks.**
   - Anchor them, designed to MH16.1-2023 for SDC D by the rack maker's engineer. Ties to the roof only if the
     building's engineer accepts the loads.
   - Fit column guards and instrument restraints, and inspect yearly.
7. **See the fire marshal before the layout is fixed.**
   - Settle whether the racks are high-piled storage.
   - Put printers and other heaters low, or in suppressed enclosures.
   - Consider aspirating smoke detection along the racks.
8. **Inert gas:** floor-level isolation and excess-flow valves on every drop, and O₂ monitors on the floor and on the
   rider.

## 9. Hours at height (an estimate)

#318's upkeep model has "a person at a Shuttle's opening" for 495 planned visits plus 24 repairs a year, 270 person
hours, across its 12 powered trays
([upkeep.md L101](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/upkeep.md?plain=1#L101)).
That is about 43 visits and 22.5 hours per powered tray per year (*ours*).

In the fixed racks, level 0's deck is 0.47 m up, and only level 0 is plainly workable from the floor. Level 1's deck
is at 1.87 m, so an instrument on it is over head height. Levels 2-7 run from 3.27 m to 10.27 m ([`geom.py`](../geom.py)).
Taking 6 or 7 of the 8 levels as needing the truck:

| Case | Pallets above reach | Lifts a year | Hours at height a year | Same hours for the person on the floor |
| --- | --- | --- | --- | --- |
| #318's own 12 powered trays, moved to pallets | 9-10.5 | 390-450 | 200-240 | 200-240 |
| **Layout A, 96 pallets, each like an average #318 powered tray** | 72-84 | **3,100-3,600** | **1,600-1,900** | 1,600-1,900 |

- Layout A's figure is about 0.8-0.9 of a 2,080-hour work year, for the rider and again for the person on the
  floor (*ours*).
- The ride itself adds little: 14-28 s up (71-140 fpm unloaded, spec sheet) and about 25 s down per lift, about 34-46
  hours a year at 3,100 lifts (*ours*).
- The big assumption is that a pallet of an OT-2, a printer, a balance and a small arm needs as much hands-on upkeep
  as a #318 tray. The printers' filament changes could make it more.
- With the floor maintenance bay (section 8), the hours at height fall to the rides alone.

## 10. Questions

**For BYU Risk Management and Safety (EHS):**
- S1. Will EHS accept a powered industrial truck as the access to energized equipment at height, or require pallets
  to come down to a floor bay?
- S2. Who trains and evaluates truck operators (1910.178(l)), and every 3 years after that?
- S3. Is a second trained person on the floor required for every lift? What rescue time does EHS expect, given OSHA's
  "less than 30 minutes"?
- S4. Is the 70E rule "no energized work at height beyond testing" acceptable? Who are the qualified persons?
- S5. Will the dust hazard analysis classify any part of the racks or aisles? If it does, the truck can't go there.

**For the fire marshal:**
- F1. Are 11.6 m racks of operating instruments (with plastics: filament, labware) high-piled combustible storage
  under IFC 2024? If so, what protection: in-rack sprinklers, detection at each pallet?
- F2. Does "automated rack storage" apply to the gantry, the VLM, or both?
- F3. Does a gantry beam parked 0.75 m below the roof steel obstruct the ceiling sprinklers?
- F4. Where may the truck's charger go, and does a lithium-ion truck change that?
- F5. Does the hydrogen interlock at the gantry's park need to follow IFC §916?

**For Crown (or Raymond, Toyota):**
- C1. Is servicing fixed equipment from the SP platform within its intended use? Please answer in writing.
- C2. Will Crown approve a truck without forks, or a fork-mounted deck, in writing (1910.178(a)(4))?
- C3. Without forks, does the standard tether keep a person from going over the open front edge?
- C4. How fast is the manual lowering valve, and can a floor person reach it if the battery compartment is involved
  in a fire?
- C5. What is the standard truck's fire-safety type designation (E?), and what does the UL EE option cost? Is a
  static-dissipative platform mat or ground shoe available?
- C6. Does in-aisle pedestrian detection (or ProximityAssist) stop the truck, or only warn? Is it offered in the US?

**For the rack maker's engineer and the building's structural engineer:**
- R1. Can 11.6 m racks on 42 in frames (10.9:1) stand anchored, or with cross-aisle ties, for SDC D, without ties to
  the roof?
- R2. If the roof ties stay, will the building take the rack's seismic loads, and who seals that analysis?
- R3. Can the gantry's Z rails be rack-supported, or must they stand on their own?

## Sources opened for this page

OSHA [1910.178](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.178),
[1910.269](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.269),
[1910.333](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333),
[1910.140](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.140),
[1910.67](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.67), the
[PIT eTool](https://www.osha.gov/etools/powered-industrial-trucks/types-fundamentals/types/classes), the
[Technical Manual](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4), and interpretations
[2002-03-08](https://www.osha.gov/laws-regs/standardinterpretations/2002-03-08-0),
[2002-12-12](https://www.osha.gov/laws-regs/standardinterpretations/2002-12-12),
[2004-03-30](https://www.osha.gov/laws-regs/standardinterpretations/2004-03-30-0) and
[2004-06-28](https://www.osha.gov/laws-regs/standardinterpretations/2004-06-28);
[SHIB 03-24-2004](https://www.osha.gov/sites/default/files/publications/SHIB032404.pdf). Crown's
[SP 1500 spec sheet](https://www.crown.com/content/dam/crown/pdfs/en-us/specifications/SP-1500-Spec-Sheet-EN-US.pdf)
and [operator manual](https://crown.com/content/dam/crown/pdfs/en-us/operator-manuals/man-up-trucks/SP%201500%20(english).pdf),
and its [AU product page](https://www.crown.com/en-au/forklifts/man-up-order-pickers/sp-1500-stockpicker.html).
ITSDF B56.1 interpretations [1-67](https://www.itsdf.org/forms/interpretations/26_B561interpretations.pdf) and
[1-96](https://www.itsdf.org/forms/interpretations/2316_B56-1-Interpretations-recent.pdf).
[B56.1a-2018 excerpts](https://www.dir.ca.gov/oshsb/documents/Excerpts-from-ANSI-ITSDF-B56.1a-2018-Safety-Standard-for-Low-Lift-and-High-Lift-Trucks.pdf).
[HSE HSG76](https://www.hse.gov.uk/pubns/priced/hsg76.pdf). [RMI FAQ](https://og.mhi.org/rmi/faq). NFPA 70E 2024
tables via UConn EHS ([approach](https://ehs.media.uconn.edu/wp-content/uploads/sites/3238/2025/04/ApproachBound2024Access.pdf),
[arc flash](https://ehs.media.uconn.edu/wp-content/uploads/sites/3238/2025/04/2024-NFPA-70E-Tables-Accessible-1.pdf)).
[ISO 10218-2:2025](https://committee.iso.org/standard/73934.html), [ISO 13849-1:2023](https://committee.iso.org/standard/73481.html).
UR12e [datasheet](https://www.universal-robots.com/manuals/latest/en/datasheets/ur12e/) and
[manual](https://www.universal-robots.com/manuals/EN/PDF/SW5_20/user-manual-UR12e-PDF_online/733-429-00_UR12e_User_Manual_en_Global.pdf).
[Kardex](https://kardex.com/en-us/blog/vlm-warehouse-fire-suppression-system).
UpCodes: [IFC 2024 Utah definitions](https://up.codes/viewer/utah/ifc-2024/chapter/2/definitions),
[IFC 2021 Utah chapter 32](https://up.codes/viewer/utah/ifc-2021/chapter/32/high-piled-combustible-storage),
[IBC 2021 Utah chapter 22](https://up.codes/viewer/utah/ibc-2021/chapter/22/steel).
[A3 on R15.06-2025](https://www.automate.org/news/new-ansi-a3-r15-06-2025-american-national-standard-for-industrial-robot-safety-now-available-for-purchase).
[DOE hydrogen fact sheet](https://www.energy.gov/sites/prod/files/2017/03/f34/fcto_h2_safety.pdf).
[NOAA CAMEO hydrogen](https://cameochemicals.noaa.gov/report?key=CH8729).
[Jungheinrich EKX](https://www.jungheinrich.co.uk/automation/mobile-robots/automated-vna-storage/ekx-514a-516ka-516a-108390).
Secondary: [Fluke](https://www.fluke.com/en-gb/learn/blog/safety/energized-electrical-work-permits),
[Exponent](https://exponent.com/article/new-nfpa-consolidated-standard-combustible-dusts),
[Risk Logic](https://risklogic.com/lift-trucks-choosing-the-correct-type-and-recommendations-for-associated-hazards),
[Stöber](https://www.stoeber.de/en/hot-topics/safety-technology/),
[IBF](https://www.ibf-solutions.com/en/seminars-and-news/news/new-standards-for-industrial-robots-en-iso-10218-1-and-2),
[Purdue EHS](https://www.purdue.edu/operations/ehs/3d-printer-safety/).
