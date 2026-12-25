# Hydrogen detection: where wet aluminium powder can make hydrogen

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

For the vertical lab ([#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303),
[PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318)), asked on
[#464](https://github.com/vertical-cloud-lab/byu-vcl/issues/464). This is one of a set of standard lab items that the
design didn't cover yet. It will be combined with the others and with
[#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452) (eyewash, showers, extinguishers, PPE and gowning), so
it stays on hydrogen. Everything that has to be placed is listed in
[`placements/hydrogen-detection.tsv`](placements/hydrogen-detection.tsv). No scene file is changed here.

Read on 2026-12-01 from this repo and public pages. **Nobody was contacted and nothing was ordered.** This is planning
research, not engineering or legal advice. For a real building, the fire marshal, the building official and a
fire-protection engineer would settle each point. "(ours)" marks our own estimate; "(snippet)" marks a fact seen only in
a search result. The 2024 IFC was read on UpCodes' GSA edition, and §916 on the 2025 California Fire Code, which is
based on it. Utah's amendments weren't checked.

**The building assumed**, as [#343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343) now stands:
- **About 36 ft clear** (the Newmark feedback), with the Shuttles at the model's 9.15 m (30 ft, `vlm.UNIT_H`) under
  roof steel at 10.97 m (`setup_lab.Z_CEIL`, [`notes/kardex_height.md`](../notes/kardex_height.md)). The 10.5 m units
  in the height table in [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off)
  are PR #344's 13-unit array at its own height, not the model's pair.
- **Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:** the
  volumes and the in-unit sensors were already at 9.15 m. Only the 10.5 m alternative is gone, so the gap over a unit
  is 1.82 m, not 0.5-1.8 m.
- **3,000-10,000 ft² of floor** (the 2026-11-28 request,
  [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)).
  At 36 ft that is about 3,060-10,190 m³ of air.

## Short answer

- **Hydrogen is a by-product here, not a process gas.** It comes from aluminium fines meeting water,
  2 Al + 6 H₂O → 2 Al(OH)₃ + 3 H₂. That is about 1.3 L of hydrogen per gram of aluminium at sea level and 20 °C, and
  1.6 L at Provo's altitude. The one hydrogen-bearing process gas is the forming gas that regenerates the glovebox's
  purifier. The design already keeps water off powder; detection checks that those rules held.
- **No code found requires hydrogen detection for this lab as drawn** (IFC 2024 §916, §1207, §5808 and chapter 67
  were checked). It is recommended here. If the fire marshal or
  the dust hazard analysis asks for it, IFC §916 sets how it is built (below).
- **Wet powder can occur in six places:**
  - wet waste: polishing slurry, EDM filters, the quench, LPBF condensate wetted by Aconity's procedure, spent alkaline
    etchant;
  - spills cleaned with water, and sprinkler or hose water in a fire;
  - wet collectors and immersion vacuums;
  - sinks and drains;
  - chilled-water leaks, above all at the CombiTac docks, which bring chilled water to every powered tray inside the
    Shuttles, beside trays of powder;
  - the process gases: wet compressed air, and forming gas.
- **Two kinds of sensor:**
  - **At the roof deck, about 36 ft up:** %LEL detectors, catalytic bead or MPS, calibrated on hydrogen. One goes in
    the joist bay above each cluster of sources: 4-9 by building size, counting one in a powder room where there is
    one.
  - **Inside the top of every Shuttle:** a ppm hydrogen sensor, electrochemical or MPS. A 9.15 m unit is a closed
    78 m³ box. Its top 0.5 m reaches 10 % of the LEL from about 11-13 g of fully reacted aluminium. That means 2 sensors
    for #318's Shuttles, or 15 with the 13-unit array (or an aspirating pipe system for the array).
- **Setpoints:**
  - an early notice at 1 % of the LEL (400 ppm), on the ppm sensors only;
  - a **warning at 10 % of the LEL (0.4 % H₂)**;
  - an **alarm at 25 % of the LEL (1.0 % H₂)**, which is IFC §916.8's default.
  - A sensor fault acts as a warning.
- **Interlocks:**
  - **At the warning:**
    - the high exhaust runs at full speed;
    - the alarming Shuttle's chilled water shuts: new valves at its riser, and the valves every dock already has;
    - docking stops in that unit;
    - no new melt starts.
  - **At the alarm:**
    - power to that Shuttle and its docks is cut from outside the unit;
    - the forming gas shuts;
    - people leave.
  - **Before either:** leak sensors at each Shuttle's riser and floor pan shut its water before hydrogen can form.
- **Alerting.** The controller drives the local horns, strobes and interlocks by wire. It sends readings to the lab's
  dashboard and a supervisory signal to the monitored fire alarm (with the fire marshal's approval, §916.10), and
  pages whoever is on call. This follows the remote-operation rules
  [`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4e3f8d0/facility/zoning-and-safety.md#running-it-remotely)
  already sets. Only a local reset clears an alarm.
- **Cost (ours):** about **$30,000-60,000 for #318's floor**, installed, before the exhaust fans. About
  **$100,000-150,000 with the 13-unit array**, most of it leak sensors, valves and vents for 13 more units. Upkeep is
  about $3,000-6,000 a year: a bump test and calibration about every 6 months, with a lift at 36 ft unless remote
  calibration works, and new sensors every 2-5 years. The [table at the end](#what-to-buy-and-do) has the details.

## 1. What is already settled

[`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4e3f8d0/facility/zoning-and-safety.md#water-and-aluminium-make-hydrogen)
already deals with water and aluminium. It says:
- **"No water piping over powder,"** and a room that keeps water out if water-reactive powder goes over its limit. IFC
  2024 §6704.1.3 asks for this in a water-reactive storage room: waterproof materials, and no water piping except
  approved sprinklers. §6704.1.2 asks for liquid-tight floors
  ([UpCodes ch. 67](https://up.codes/viewer/general-services-administration/ifc-2024/chapter/67/water-reactive-solids-and-liquids)).
  Chapter 67 has nothing on ventilation or gas detection.
- **Sieves are washed in IPA, not water,** in a closed, grounded vessel under extraction (DAL #234).
- **Wet sludge and polishing slurry are kept in vented containers** and settled before anything reaches a drain.
- **A wet collector is interlocked** so the process can't run without exhaust and water, and "its sump vented for
  hydrogen when it stops" (AA F-1).
- **A hose stream on powder** raises a dust cloud and makes hydrogen. Hence the pre-plan with the fire department.
- **Chilled-water lines are kept away from molten metal,** with leak detection.
- **Alarms go to people on call** (oxygen, smoke, gas, dust collector, power) and to the dashboard. Every alarm
  drives a safe state: stop atomizing, close the gas valves, park the robots, keep the exhaust running. Safety
  functions are local and hard-wired, and a remote user can't reset them.

The vertical-lab notes on this branch add:
- **[`notes/waste.md`](../notes/waste.md):** waste powder is kept dry. A liner pail's lid is "set on but not
  crimped", so trace hydrogen can vent. A sealed can of wet aluminium dust is "a pressure and fire hazard". Water is
  used on purpose in only one place: LPBF condensate, wetted inside the MIDI's filter housing by Aconity's procedure,
  "with the container vented afterwards for the hydrogen".
- **[`notes/floor_cleaning.md`](../notes/floor_cleaning.md):** an immersion vacuum for aluminium uses mineral oil,
  "since water makes hydrogen". NFPA 484-2022 13.2.4.5.9-.13 asks that a wet separator's hydrogen be vented at all
  times, its sludge go out daily into covered, vented metal containers, and the unit be emptied or parked safely if it
  sits idle 24 h. That clause text was read for that note, not re-checked here.
- **[`notes/safety.md`](../notes/safety.md#oxygen-monitors-where-argon-and-nitrogen-are-used):** eight PureAire O2
  monitors, with their sensors at 12 in for argon and 5 ft for nitrogen. It leaves open whether a sensor is wanted
  inside a Shuttle, since the docks bring nitrogen into the units out of reach of any floor monitor. Hydrogen raises
  the same question at the other end of each unit.

So this page doesn't repeat the dry-handling rules. It adds the check that they held: where hydrogen would come from,
where it goes, what sees it and what happens next.

## 2. Where wet powder can occur

| Source | Where | Water, and aluminium | What already controls it | What detection adds |
|---|---|---|---|---|
| **Wet waste** ([#368](https://github.com/vertical-cloud-lab/byu-vcl/issues/368), [`notes/waste.md`](../notes/waste.md)) | Polishing water and slurry in the PX500's waste tank on a tray, emptied weekly (772 L a year). The EDM's 550 L deionised-water tank and its paper filter cartridges, which hold aluminium and brass sludge (28 kg of resin and cartridges a year). The 8 L quench beside the furnace on tray F. The MIDI's wetted condensate. Spent Weck's etchant at pH about 13.4, in the chemical waste station under the fume hood | Fines in water, sometimes warm (quench) or alkaline (etchant), which [`notes/waste.md`](../notes/waste.md) says speeds the reaction | Settling, vented containers, uncrimped lids, waste kept where it's made | A ceiling sensor over the south row (EDM, DED, hood). The Shuttles' own sensors cover the trays' tanks. **A vented cap on every wet-waste container with aluminium in it**, the etchant included, so none can pressurize |
| **Spills cleaned with water** | Anywhere powder is open: the rePowder and sieving cell, the MIDI and its depowdering, the DED, the EOS, the packaging station, a tray with open powder | A mop, a wet wipe on visible powder, a shower's 20 gpm, or sprinkler and hose water in a fire | Dry clean-up only: scoops, natural-bristle brushes, a Group E vacuum (NFPA 484 11.5.1-11.5.2, in [`notes/floor_cleaning.md`](../notes/floor_cleaning.md)) | Ceiling sensors over each powder station. After a fire, readings for the fire department before anyone goes back in |
| **Wet collectors and immersion vacuums** | Not chosen yet. The facility docs allow "a listed wet-type collector indoors", and [`notes/floor_cleaning.md`](../notes/floor_cleaning.md) lists immersion vacuums | A water bath makes hydrogen as long as it holds fines; an oil bath doesn't | Hydrogen vented at all times; sludge out daily; the process interlocked to exhaust and water | If one is indoors: a ceiling sensor over it, and its vent fan proven by an airflow switch that alarms on the same controller. If collection is dry and outdoors: nothing here |
| **Sinks and drains** | The hoods' cup sinks if they have them, the showers' floor drains, the restrooms | Fines in a trap, or a drain cleaner (alkaline) on them | "No powder goes down a drain" ([`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#4-water-and-other-liquids)); polishing water settled first | Little: a trap holds grams. The south-row ceiling sensor covers the hood. A label at each sink: no powder, no wipes with powder |
| **Chilled-water leaks: the CombiTac docks** | Every powered dock carries chilled water in and out through two Stäubli LCT06 couplings, up to 8.5 L/min, from the ThermoFlex 900 beside the Shuttles ([`notes/coupling.md`](../notes/coupling.md), [`notes/services.md`](../notes/services.md)). Today only the XRD's tube uses it, but every dock carries it. The supply enters each Shuttle's right-hand side cavity at 2.6 m, where the risers run to the docks. The same column holds trays of open or jarred powder: the multi-doser, vacuum press, Mastersizer, XRF in loose-powder mode, the tray glovebox, and the jar trays (N, O, P and Q in [`notes/safety.md`](../notes/safety.md#open)) | A leak drips down the column onto the trays below. A closed loop holds the chiller's reservoir and the lines; the facility version has a central loop | Couplings "leakproof, shut-off on both sides". A 2/2 valve on water in and out under every dock, with a pressure sensor on the coupling's side, shut before every undocking | **The most important place for detection.** A sensor in the top of each Shuttle, **leak sensors at each Shuttle's riser and on its floor pan**, and a pressure-decay check at every docking (the sensors are already there). Any leak shuts the unit's water. Jars stay closed in storage |
| **Chilled-water leaks: the floor machines** | The rePowder's heat exchanger and its induction coil's cooling water, the MIDI's ~15 kW chiller, the EOS, the DED's laser, the Meltio's head and plate ([`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#4-water-and-other-liquids)) | A leak inside a chamber, onto melt or powder | The makers' own flow and leak interlocks; lines kept away from molten metal | A ceiling sensor over each of these, and a leak sensor under each chiller and at each machine's water entry |
| **Process gases** | Compressed air at every dock (6 mm, up to 15 bar) and at the sieve tipper, air knives and vacuum press; argon at 5N; nitrogen at 99.9999 % ([`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases)) | Undried air carries condensate onto powder. Argon and nitrogen are dry | #318 doesn't size the compressor or its dryer | **A refrigerated or desiccant dryer and a drain trap** on any air that touches powder (ours). Detection doesn't add much |
| **Forming gas** | 5 % H₂, a 50 L cylinder, regenerating the PureLab's purifier for up to 12 h every 120 days ([`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases)) | About 0.5 m³ of hydrogen in a full cylinder (ours) | The balance gas isn't chosen | See below |

**The forming gas depends on its balance gas.**
- **With argon it is a flammable gas.** Linde's SDS for hydrogen over 2.9 % in argon, and Air Liquide's for 5 % H₂ in
  argon, both class it Flammable Gas 1 (snippets;
  [Linde](https://www.physics.purdue.edu/primelab/safety/MSDS/SDS/hydrogen%20in%20argon%20%20-%20Linde.pdf),
  [Air Liquide](https://sg.airliquide.com/sites/al_sg/files/2026-01/20260034_alphagaz-tm-mix-series-5-h2-ar-bal_r1.pdf)).
- **With nitrogen it ships as non-flammable**, UN1956, class 2.2
  ([SDS](https://www.oxygenservicecompany.com/wp-content/uploads/2020/12/Nitrogen-95-Hydrogen-5-SDS.pdf), snippet).
- **Either way, a leak doesn't rise like hydrogen.** With argon the mix weighs 38 g/mol against air's 29 and sinks, so
  the glovebox's O2 monitor, with its sensor at 12 in, sees a leak first. With nitrogen it weighs 27 and mixes.
- **So, if the glovebox can use it (ask Inert),** choose the nitrogen mix, duct the purifier's regeneration vent to
  the exhaust, and close the cylinder whenever no regeneration is running. A ceiling sensor over the glovebox is then
  optional.

**Not on the list, but in the same sensors' reach:**
- **Every powered tray carries a lithium iron phosphate UPS** ([`notes/ups.md`](../notes/ups.md)). These don't gas
  in normal use. A cell that fails vents a gas rich in hydrogen (ours, from the battery literature, not checked
  here). So the sensors in the Shuttles' tops are also an early warning for a failing UPS, which is out of sight
  inside a unit.
- **Acid digestions for the ICP-MS** make hydrogen from aluminium in HCl, inside the hood. The hood's exhaust carries
  it away, so no sensor is needed.

## 3. How much it takes

The reaction is slow in neutral, cool water. The oxide film holds it off, sometimes for hours. It runs faster when
the fines are fine, warm or alkaline ([`notes/waste.md`](../notes/waste.md)). So a leak onto powder is more likely to
make hydrogen over hours than in a burst, and the question is where that hydrogen collects. At 1.3-1.6 L per gram
(ours, from the equation above):

| Space | Volume | Hydrogen for 10 % of the LEL (0.4 %) | Aluminium that makes it, fully reacted |
|---|---|---|---|
| One 9.15 m Shuttle, mixed through | 2.78 × 3.07 × 9.15 m = 78 m³ (less the trays) | 310 L | about 200-230 g |
| **Its top 0.5 m, if hydrogen layers there** | 4.3 m³ | **17 L** | **about 11-13 g** |
| A 3,000 ft² building at 36 ft, mixed through | 3,060 m³ | 12 m³ | about 8-9 kg |
| **Its top 0.5 m, under the roof deck** | 140 m³ | **560 L** | **about 350-420 g** |
| A 10,000 ft² building at 36 ft, top 0.5 m | 465 m³ | 1.9 m³ | about 1.2-1.4 kg |
| A full forming-gas cylinder, for comparison | | 0.5 m³ of hydrogen in all | |

The two bold rows are why the sensors go where they do. Hydrogen is 14 times lighter than air and rises. It spreads
along the highest surface it meets: the roof deck between the joists, and the inside of a Shuttle's roof. A few grams
of wet fines inside a closed Shuttle, or a few hundred under a roof, can make a layer that a floor-level monitor would
never see. A full jar store is about 80 kg of powder
([`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)),
which would make about 107 m³ of hydrogen if it all reacted (ours). That is why closed jars, and no water in the
column, matter more than any sensor.

## 4. Sensors: what kind, and where

### What kind

| Type | Measures | Good at | Weak at | Life, upkeep |
|---|---|---|---|---|
| **Catalytic bead (pellistor)** | 0-100 % LEL of any flammable gas, by burning it on a hot bead | The standard for flammable gas in air. Fast. Reads hydrogen well | Needs oxygen to read (it reads low in argon- or nitrogen-diluted air). Poisoned by silicones and lead, and inhibited by sulfur compounds and halocarbons. Also reads IPA vapour, so it can false-alarm over the Form Wash or the sieve wash | 3-5 years. Calibrated on hydrogen at the maker's interval, commonly every 3-6 months (ours; none of the pages read stated one) |
| **Electrochemical** | Hydrogen in ppm, typically 0-1,000 or 0-2,000 ppm | Sees a slow rise long before it matters: 400 ppm is 1 % of the LEL. Fairly selective | Its range ends below 10 % of the LEL, so it is an early warning, not the alarm. Cross-sensitive to CO. The electrolyte dries out in very dry air, and Utah winters are dry, so check the humidity rating | 2-3 years (typical) |
| **MPS** (NevadaNano's molecular property spectrometer) | %LEL, and which flammable gas it is | Isn't poisoned, and needs no calibration, by the makers' claims (PureAire's hydrogen model: "zero calibration", "15+ years") | Newer, with fewer makers and models, and no independent check of those claims found. Costs more per head | Sold as factory-calibrated for life. Still bump-tested yearly (§916.11) |
| Infrared | %LEL of hydrocarbons | Doesn't poison | **Can't see hydrogen**, which has no C-H bond to absorb | |
| Thermal conductivity, solid-state | %vol, or a rough ppm | Thermal conductivity for high concentrations in inert gas | Neither suits an LEL alarm in room air. Solid-state heads drift with humidity and temperature | |

**Recommendation (ours):**
- **At the roof deck:** **%LEL, catalytic bead or MPS, calibrated on hydrogen.** This is where a flammable layer
  would form. The air is normal there, since argon and nitrogen sink. MPS costs more per head and less in lift time at
  36 ft.
- **Inside the top of each Shuttle:** **ppm, electrochemical or MPS.** A unit is a closed box with a few slow possible
  sources. A ppm sensor sees 50-100 ppm, where an LEL sensor's resolution is about 1 % of the LEL (400 ppm). And after
  a Shuttle's own nitrogen or argon suppression discharges (the facility doc's "array's own gas suppression"), a
  catalytic bead inside would read low.
- **For the 13-unit array: an aspirating pipe system** instead of 13 heads, with a hole in the top of each unit.
  The facility doc already puts aspirating smoke detection inside the units, and Honeywell's VESDA Sensepoint XCL
  takes a hydrogen cartridge on the same kind of pipe network (0-1,000 ppm, snippet). The VESDA ECO it replaced was
  used for hydrogen in battery rooms (snippet). The sensor is at the floor, so calibration needs no lift. **But a pipe
  mixes the air from every hole on it:** one unit's 400 ppm reads as 400 divided by the holes on that pipe. So use a
  few short pipes, and set the early notice by the holes per pipe. The roof heads between the rows give the warning
  and alarm, as over #318's Shuttles.
- **Every head and the controller** should be suited to the gas and installed to the maker's instructions
  (§916.3). §916 doesn't name a listing. Ask which one the fire marshal wants: UL 2075 for gas detectors, or FM
  6310/6320 for flammable gas. None of the product pages read for this note stated UL 2075. Use heads rated Class I,
  Division 2, Group B (hydrogen's group) if the area classification calls for it. It normally won't, since every
  source here is a fault, not normal operation.

### Where

IFC §916.6: "Sensors shall be installed in approved locations where leaking gases are expected to accumulate"
([2025 CFC §916](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-9-fire-protection-and-life-safety-systems/section-916-gas-detection-systems)).
PNNL's Hydrogen Safety Panel puts it as "at the high point in the potential source area"
([h2tools](https://h2tools.org/hydrogen-leak-detection), snippet). A DOE review adds: near the ceiling, clear of
lights and piping, not in exhaust ducts
([DOE 2021](https://www.hydrogen.energy.gov/pdfs/review21/scs027_tchouvelev_2021_p.pdf), snippet). So:

- **At the roof, about 36 ft up:**
  - The head goes **in the joist bay, within about 12 in of the deck's underside** (ours). It doesn't go under a
    joist's bottom chord. Hydrogen pools against the deck between joists, and a 36 ft clear height is measured to
    the underside of the steel, so the deck is higher still.
  - **One head above each cluster of sources** (below), in the bay directly over it. A head isn't put beside a roof
    fan, which would draw clean air past it, or over a high-bay light's heat.
  - **If the roof slopes,** one more head goes at its high side, where a layer ends up.
- **Inside each Shuttle:**
  - The head goes **in the top section, under the cladding's roof** (in the model, the 260 mm drive bay;
    [`notes/kardex_height.md`](../notes/kardex_height.md)), on the side away from the extractor's path. Its cable
    leaves through the roof.
  - For the 9.15 m units that is about 9.0 m up: inside the drive bay (8.89-9.15 m), 125 mm under the inside of the
    25 mm roof panel, so within the top 0.5 m that §3 counts. **The 1.82 m between a Shuttle's top and the roof
    steel** (10.97 − 9.15 m) is where a ceiling head over the Shuttles catches anything that leaks out through the
    roof seams.
  - Kardex has to agree to the penetration. It is the same question as the aspirating smoke detection the facility
    doc puts inside the units, and one sample pipe could serve both.
- **A powder room** (the 6,000 and 10,000 ft² options): one head at its own ceiling, over the stock.

**The clusters, on #318's floor** (scene coordinates are in the TSV):

| Ceiling head over | Sources under it | 3,000 ft² | 6,000 ft² | 10,000 ft² |
|---|---|---|---|---|
| The two Shuttles (Timp and Nebo) | the docks' water, trays of powder, the UPSs, anything out of the roof seams | 1 | 1 | 1 |
| The rePowder, the sieving cell and the powder point | open powder, the induction coil's water, the waste pails | 1 | 1 | 1 |
| The Aconity MIDI | the wetted condensate, its chiller, vacuum 3's pail | 1 | 1 | 1 |
| The south row: wire EDM, DED, fume hood | the EDM's tank and filters, the DED's powder and cooling, the etchant waste | 1 | 1 | 1 |
| The EOS M 400-4 | 100 kg of powder, its chiller | | 1 | 1 |
| The glovebox and gas manifold | forming gas; counted firm since round 19 (#318), as the registry draws it, until Inert confirms the nitrogen-balance mix and a ducted regeneration vent (§3) | 1 | 1 | 1 |
| The powder room, at its own ceiling | the stock | | 1 | 1 |
| The 13-unit array, between its rows | as for the Shuttles, at 352 trays | | | 2 |
| **Roof heads** | | **5** | **7** | **9** |
| **Shuttle tops** | | **2** | **2** | **2, plus a pipe hole in each of the 13 array units** |

**One count per layout (round 19, #318):** **5, 7 and 9** roof heads at 3,000, 6,000 and 10,000 ft². This page had
the glovebox's head in brackets, 4-5 / 6-7 / 8-9, while the combined registry draws it and the bill prices it (6 on
#318's own floor: the four clusters, the EOS and the glovebox; `../point_of_use_batch.py`, [`README.md`](README.md)), so
each layout was really at the top of its range. It stays firm: the two things that would make it unnecessary, a
nitrogen-balance forming gas the glovebox accepts and its purifier's regeneration vent ducted to the exhaust, are both
questions for Inert (§3), and a head is $2,500-4,500 installed. If Inert confirms both, every count drops by one
(4 / 6 / 8, and 5 on #318's floor). At 6,000 and 10,000 ft², where the gas bank is in the plant room, the head goes over
the glovebox and its vent; a forming-gas cylinder of the argon blend gets its own detector at the bank
([`placements/gas-cylinders.tsv`](placements/gas-cylinders.tsv)).

## 5. Setpoints

The LEL of hydrogen is 4.0 % by volume in air
([h2tools](https://h2tools.org/sites/default/files/2025-10/Hydrogen%20Safety%20Considerations%20for%20California_CHBC_CHS.pdf), snippet).

| Level | Hydrogen | On which sensors | Why this number |
|---|---|---|---|
| **Early** | 400 ppm (1 % of the LEL), sustained for 5 minutes (ours) | The ppm sensors in the Shuttles | Something in that unit is reacting. It costs nothing to look |
| **Warning** | **10 % of the LEL, 0.4 %, 4,000 ppm** | All | OSHA counts anything over 10 % of the LFL as a hazardous atmosphere for confined-space entry ([1910.146(b)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.146)). It is well below anything that can burn |
| **Alarm** | **25 % of the LEL, 1.0 %, 10,000 ppm** | All | IFC §916.8's default alarm point: "a gas concentration exceeding 25 percent of the lower flammability limit (LFL)". IFC §1207.6.1.1 designs battery-room ventilation to the same 25 % |
| **Fault** | sensor failure, a cable break, under-range, the controller on battery | All | §916.5: without standby power, a failure must raise a trouble signal. §5808.5.2, for hydrogen rooms, turns the exhaust on at a fault |

- **Alarms latch.** Only a local reset at the controller clears them, after the reading has fallen.
- **The 25 % alarm still leaves a margin of four.** That is why everything is switched off at 25 % and not later: a
  spark there can't yet light the mixture.
- **The ppm sensors in the Shuttles top out at 1,000-2,000 ppm** (2.5-5 % of the LEL). So a unit's warning and alarm
  come from the roof head over it, for #318's Shuttles and the array alike. That head sits 0.5-1.8 m above the
  units' roofs. Choose each sensor's range for the setpoint it serves.

## 6. Interlocks

The controller does these by relay, locally. None waits for the network.

| Event | Ventilation | The tray docks and Shuttles | Machines, gases, robots |
|---|---|---|---|
| **Water leak** at a Shuttle's riser or floor pan, or a dock's pressure-decay check fails | | **That unit's chilled water shuts:** a valve on its supply and return at the riser, outside the unit, plus every dock's 2/2 valves. The tray isn't undocked wet | The chiller's own low-level alarm also counts as a leak |
| **Early** (a Shuttle's ppm sensor) | That unit's top vent fan on, if fitted | No tray from that unit goes to the opening until someone has looked | Message only |
| **Warning** | **The high exhaust to full speed.** Each Shuttle's top vent fan on | **The alarming unit:** chilled water shut (as above); docking and undocking stop; the extractor finishes its move and parks. The unit's opening stays shut | No new melt or build starts. A rePowder already pouring finishes under argon. The forming gas closes if a regeneration is running. Robots finish their move and park outside the zone |
| **Alarm** | As at warning, and kept running on standby power | **Power to the alarming unit is cut from outside it:** the unit's 208 V disconnect on its back, and the dock circuits at their breaker. The trays' UPSs are told to shut down over the network. Nothing is switched inside the unit | The machines in the zone go to their own safe states. The forming gas and that zone's argon close where the machine allows (a question for the makers). Robots stop where they are, outside the zone. People leave |
| **Fault** | High exhaust to full speed | No docking in a unit whose sensor is faulty | Message to on-call |

**The ventilation needs three things (ours, after IFC §5808.4-5808.5 for hydrogen rooms and IMC exhaust practice):**
- **An exhaust pick-up at the roof's high point**, since hydrogen rises: roof fans, or a duct from the joist bays.
  Make-up air comes in low. §5808 sends the details to the IMC and NFPA 2 chapter 6.
- **Fans that can't light hydrogen:** spark-resistant construction, with the motor out of the airstream. **An
  airflow switch** proves each fan, and loss of airflow is a fault.
- **A vent at each Shuttle's top** (ask Kardex). Holding the trays' idle heat to a 5 K rise already takes about
  460-790 m³/h of air per unit ([`notes/ups.md`](../notes/ups.md)). If that air leaves from the top, it also clears any hydrogen. The
  same fan runs harder at an early notice.

**Why the docks' existing hardware almost covers it.** Each dock already has a 2/2 valve on water in and out, a
pressure sensor on the coupling's side, and a sequence that shuts the valves and checks for 0 bar before the head
pulls back ([`notes/coupling.md`](../notes/coupling.md)). Two things are new. The controller's relay goes into the
same valve logic ("hold shut"). And there is a pressure-decay check after every docking: open, close, and watch the
coupling side's pressure for a few seconds. A dock that loses pressure is a leak before it is a puddle.

## 7. How the alarms reach people

This plugs into the alerting plan already in
[`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4e3f8d0/facility/zoning-and-safety.md#running-it-remotely)
and [`notes/safety.md`](../notes/safety.md) (the O2 monitors' horns and strobes):

1. **Locally, by wire.** Each head feeds one gas-detection controller, which drives the interlocks above. Its alarm
   signals are distinct from fire and CO alarms (§916.8), so a hydrogen strobe isn't read as a fire. A horn and
   strobe go in each zone and at each entrance. §5808.5 asks for alarms "both inside and outside" for hydrogen rooms.
   Signs at the alarms say what they mean (§916.9).
2. **To the lab's dashboard.** Every reading every few seconds, over Modbus or BACnet. Shown beside the stream camera
   of that zone and the O2 monitors' readings, so someone can look before anyone walks in.
3. **To people.**
   - **At early:** a message to on-call.
   - **At warning:** a call to on-call. "Someone reachable round the clock" is already a rule for running
     lights-out.
   - **At alarm:** a supervisory signal through the building's fire alarm to its monitoring station, which calls the
     fire department and on-call. **§916.10: gas detection "shall not be connected to fire alarm systems unless
     approved"**, so this needs the fire marshal's agreement. In a Group H room, the code's own alarm systems
     must be supervised by an approved supervising station (§5004.10). Without approval, a separate auto-dialler does
     the same job.
4. **For the fire department.** A readout or annunciator at the main entrance, beside the key box, showing which
   zones are in alarm. And a page in the pre-plan: hydrogen collects at the roof and in the Shuttles' tops; no water
   on powder; ventilate before going in. After a fire in which sprinklers wetted powder, the roof heads tell
   responders whether hydrogen is building up.
5. **Power.** The controller and heads run on standby power, or the system raises a trouble signal (§916.5). In an H
   room, required detection and alarms need emergency or standby power under IFC §1203 (§5004.7, §1203.2.7). The
   exhaust fans go on the standby generator the facility docs already plan for.
6. **Testing.** The whole system is inspected and tested at least once a year (§916.11), and calibrated at
   installation and at the maker's interval. The annual test runs every interlock: the water valves shut, a unit's
   docking is refused, the fans go to full speed, the call goes out.

## 8. What this doesn't cover

- **Fire detection and suppression in the Shuttles,** and their automatic shut-down on fire detection (IFC
  §3209.4.2). That is in the facility docs and Kardex's suppression question.
- **O2 monitors:** already in [`notes/safety.md`](../notes/safety.md).
- **Showers, eyewashes, extinguishers and PPE:** [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452).
- **The dust hazard analysis:** it should list hydrogen from wet powder as a hazard and cite this system as a
  safeguard, but writing it isn't done here.
- **Lone work:** left out, as asked.

## What to buy and do

Costs are rough, in 2026 USD. "Installed" adds our own allowance for conduit, cable and a lift at 36 ft. Not checked
with any installer.

| Item | Required or recommended | Count | Location | Rough cost, with a vendor link | Recurring cost or effort |
|---|---|---|---|---|---|
| Roof-deck hydrogen heads, %LEL, catalytic bead or MPS | **Recommended.** No code found requires them here. If the fire marshal requires detection: IFC §916 (sensors where gas accumulates, §916.6; alarm at 25 % of the LFL, §916.8) | 5 (3,000 ft²), 7 (6,000), 9 (10,000): round 19 counts the glovebox's firm (§4) | In the joist bay over each source cluster, within about 12 in of the deck (§4) | Catalytic: [CTI GG-LEL2-H2](https://www.keepsupply.com/cti-gg-lel2-h2-gas-sensor-hydrogen-0-100-lel-4-20-ma-output-explosion-proof-housing), 0-100 % LEL, 4-20 mA (CTI lists the GG-LEL2 line at $1,275-2,051, snippet); [ACI Q5-H2-100L-0-X](https://www.kele.com/product/gas-and-specialty-sensors/toxic-combustible/aci/q5h2100l0x), about $1,050-1,100 (snippet). MPS: [PureAire 98001](https://www.pureairemonitoring.com/mps-lel-flammable-gas-monitor/), $2,765, the O2 monitors' maker. About $2,500-4,500 each installed (ours) | Bump test and calibration on hydrogen at the maker's interval, about every 3-6 months for catalytic beads, with a lift or remote calibration. New sensors every 3-5 years (catalytic) or 5+ (MPS) |
| Shuttle-top hydrogen heads, ppm, electrochemical or MPS | **Recommended** (ours: the only place a slow leak onto powder is hidden) | 2 (#318's Shuttles) | Inside each unit's top section, cable out through the roof (Kardex to agree) | [CTI GG-H2-EC-1000](https://www.keepsupply.com/gg-h2-ec-1000-cti-gas-sensor-hydrogen-0-1-000-ppm-electrochemical-4-20-ma-output), 0-1,000 ppm, 4-20 mA, $1,249 (snippet; a new cell $444); [ACI Q5-H2-1000P-O-X](https://www.keepsupply.com/q5-h2-1000p-o-x-automation-components-inc-aci-smart-sensor-hydrogen-0-1000-ppm-3-spdt-relays-nema-4x-4-20ma-2-10v-or-modbus-rtu-130484), with Modbus, $1,700 (snippet). About $1,800-2,500 each installed (ours) | Calibration about every 6 months from the unit's roof walkway or a lift. New sensors every 2-3 years (electrochemical) |
| Aspirating hydrogen detection for the array | **Recommended** in place of 13 heads, only with the 13-unit array | 1 detector per few units, a hole in each unit's top | Detectors at the array's end at floor level; pipes to each unit's top | Quote only: [VESDA Sensepoint XCL](https://buildings.honeywell.com/gb/en/products/by-category/sensors/air-quality-sensors/vesda-sensepoint-xcl-xrl-replacement-h2-gas-sensor) with its hydrogen cartridge (XCL-LB-H2, 0-1,000 ppm, snippet), which replaced the discontinued VESDA ECO. About $10,000-20,000 if it shares the smoke detection's pipes (ours) | One sensor calibrated at floor level. Filters and pump checked each quarter |
| Gas-detection controller, multi-channel, with relays, Modbus or BACnet, and a battery | **Recommended.** With required detection: §916.4-916.5 (permanent power; standby power or a trouble signal); §1203.2.7 | 1 (8-16 channels) | Control room or main entrance, beside the fire alarm panel | [Macurco DVP-120M](https://buildingcontrolsgroup.com/products/dvp-120m), 12 analog and 87 Modbus inputs, 3 relays, $1,913; [Honeywell Touchpoint Plus](https://www.keepsupply.com/tpplbawa4nnbnnn-honeywell-tppl-controller-basic-wall-mount-ac115-220-150w-4-x-ma-input-with-battery-backup) with battery backup, $4,404 (snippet). About $4,000-8,000 installed, with relay modules and programming (ours) | Batteries every 3-5 years. The annual interlock test (§916.11) |
| Horn and strobe, hydrogen-specific colour and tone, and signs | **Recommended.** Distinct from fire and CO signals (§916.8); signs (§916.9); inside and outside, after §5808.5 | 4-6: each zone and each entrance | Entrances, the north row, the south row, the powder room | [Macurco HS-A](https://www.kele.com/product/gas-and-specialty-sensors/gas-accessories/macurco/hs-a), amber, 24 V, $203 (snippet). Amber keeps it apart from the fire alarm's strobes; pick a colour the O2 monitors' strobes don't use. Signs about $20 each (ours) | Tested yearly with the system |
| Entrance annunciator or readout for the fire department | **Recommended** (ours; for the pre-plan) | 1 | Main entrance, by the key box | [CTI EM2-24](https://www.keepsupply.com/em2-24-calibration-technologies-gas-detection-entrance-monitor-lcd-24vdc-does-not-include-sensor-or-power-supply) entrance monitor, $993 (snippet), or a repeater panel from the controller's maker | None beyond the yearly test |
| Leak sensors: a cable on each Shuttle's floor pan, spots at its riser and under each chiller | **Recommended** (ours; extends the facility doc's "leak detection" at molten metal to powder) | Per Shuttle: 1 cable and 1 spot. Per chiller: 1 spot (about 6 on #318's floor) | Shuttle floor pans and riser cavities; under the ThermoFlex 900, the rePowder's and MIDI's chillers, the EOS's | [RLE LD310](https://www.kele.com/product/leak/leak-detection/rle-technologies/ld310) controller with 2 relays, $267-312 (snippet), and [SC-50](https://www.kele.com/product/leak/leak-detection/rle-technologies/sc-50) cable, $531 for 50 ft (snippet). About $800-1,200 per Shuttle installed (ours) | Test each sensor yearly; dry and reset after a trip |
| Normally-closed shut-off valves on each Shuttle's chilled-water supply and return | **Recommended** (ours). IFC §6704.1.3 keeps water piping out of a water-reactive storage room. The Shuttles aren't one, but their trays hold the same powder | 2 per Shuttle | At the riser's entry to each unit's side cavity, outside the unit | Normally closed, so it shuts on power loss: [ASCO Redhat 8210G004LF](https://zoro.com/redhat-24v-dc-brass-solenoid-valve-normally-closed-1-in-pipe-size-8210g004lf-24dc/i/G7718691), 24 VDC, $314 for 1 in (snippet). About $600-900 each installed (ours) | Exercise yearly |
| Pressure-decay check at every docking | **Recommended** (ours) | Every powered dock | The docks' existing valves and coupling-side sensors ([`notes/coupling.md`](../notes/coupling.md)) | Software only | Review flagged docks weekly |
| High exhaust: spark-resistant roof fans or a duct from the joist bays, with airflow switches | **Recommended.** An H room needs exhaust anyway, on standby power (§5004.7). In a hydrogen room, §5808.5 turns the exhaust on at detection | 1-2 | Roof's high point, make-up air low | About $5,000-15,000 per fan with curb and controls (ours; get a mechanical engineer's sizing) | Belts and bearings yearly; airflow switch tested with the system |
| A top vent and fan for each Shuttle | **Recommended** (ours; ask Kardex) | 1 per Shuttle | Shuttle roof, ducted to the high exhaust or the room's top | About $1,000-2,000 each (ours) | Filter and fan yearly |
| Standby power for the controller, heads, alarms and fans | **Required** for an H room's own exhaust, alarms and detection (IFC §5004.7, §1203). For this voluntary system, §916.5's trouble signal is the minimum; standby power is recommended | Circuits on the standby system | Panel | Within the facility's generator (not priced here) | Generator tests, already in the facility plan |
| Vented caps and uncrimped lids on wet waste with aluminium in it | **Recommended**, after NFPA 484 for wet-collector sludge and [`notes/waste.md`](../notes/waste.md) | About 6 containers: polishing sludge, EDM filters, quench changes, condensate, spent etchant | Where each waste is made | About $20-60 each (ours) | Checked at each waste pick-up |
| A dryer and drain trap on compressed air that touches powder | **Recommended** (ours) | 1 | At the compressor | Usually part of the compressor package | Drain checks monthly |
| Nitrogen-balance forming gas, the regeneration vent ducted to exhaust, and an auto shut-off valve | **Recommended** (ours). The argon mix is a flammable gas on its SDS | 1 cylinder, 1 valve | The glovebox and its cylinder | The mix costs about the same as the argon one. The valve is about $300-800 (ours) | Close between regenerations; the valve is tested yearly |
| Calibration gas (hydrogen at about 50 % of the LEL in air) and a regulator, plus remote-calibration adapters for the roof heads | **Recommended** by the makers. §916.11: calibration at the maker's interval | 1-2 cylinders a year, 1 regulator, 1 adapter per roof head | Kept with the controller | [Portagas 2 % H₂ in air](https://www.gasdetectorsusa.com/GDUSA/Product.asp?pid=2453) (50 % of the LEL), 100 L, $158, with a 0.5 L/min regulator, $136. For the ppm heads, [Sensidyne 500 ppm H₂](https://sensidyne.com/shop/hydrogen-h2-500-ppm-in-air-103-sl/), 103 L, $271 | Cylinders yearly; lift rental about $400-800 a day twice a year if remote calibration isn't allowed (ours) |
| The pre-plan page, alarm-response procedure and a yearly drill | **Recommended.** The facility doc's pre-plan with the fire department | | | Staff time | About a day a year |

**Totals (ours):**
- **#318's floor in a 3,000-6,000 ft² building: about $30,000-60,000** before the exhaust fans. That covers 5-7 roof
  heads, 2 Shuttle heads, the controller, alarms, the annunciator, leak sensors, 4 valves and 2 Shuttle vents. The
  range is mostly catalytic against MPS roof heads.
- **A 10,000 ft² building with the 13-unit array: about $100,000-150,000.** The extra is mostly leak sensors, valves
  and vents for 13 more units, and the aspirating system.
- **The exhaust fans: $5,000-30,000** for 1-2, unless the building's own roof fans can be used.
- **Upkeep: about $3,000-6,000 a year** for calibration, gas, new sensors and lift time.

## Questions for a safety professional or the fire marshal

1. **Is hydrogen detection required here, or voluntary?** Would the fire marshal require it through the dust hazard
   analysis, or for the Shuttles, or for an H-2/H-3 powder room? If it is voluntary, may it send a supervisory signal
   through the fire alarm (§916.10)?
2. **Are 10 % and 25 % of the LEL the right setpoints?** And are these the right actions: full exhaust and the
   Shuttle's water off at 10 %, power cut from outside the unit and evacuation at 25 %?
3. **Which sensors and listings will they accept** at the roof and inside the Shuttles: catalytic bead, MPS or
   electrochemical, to UL 2075 or FM 6320? Does any area here need Class I, Division 2, Group B equipment?
4. **At 36 ft, is remote calibration through a tube acceptable,** or must the gas be applied at the head? And what
   bump-test and calibration intervals do they expect?
5. **Should a Shuttle that holds powder trays and carries chilled water be treated as an enclosure** that needs its
   own vent and detection? Is cutting its power at 25 % of the LEL the right call, given that the trays' UPSs keep
   them powered?
6. **Wet or dry dust collection:** if any wet collector or immersion vacuum is indoors, what venting and detection
   will the dust hazard analysis ask for?
7. **Forming gas:** is a nitrogen-balance 5 % mix treated as a non-flammable gas here, and would a single argon-balance
   cylinder need a gas cabinet or exhausted enclosure?
8. **Fire response:** what do they want at the entrance (an annunciator, readouts) and in the pre-plan? And, given
   sprinklers over the Shuttles, how should responders check for hydrogen before re-entry after a fire?
