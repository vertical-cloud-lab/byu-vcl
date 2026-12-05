# Which equipment could go on fixed shelves (issue 505)

2026-12-05. For [issue 505](https://github.com/vertical-cloud-lab/byu-vcl/issues/505). Sterling asked: what equipment
could go on fixed shelving, and especially what wouldn't work in the vertical lift module (VLM) but could on a fixed
shelf, judged on vibration and disturbance of samples, size and weight, power and utilities, access and hazards.

This is a brainstorm and research note, not a design. It compares one position on the fixed racks in
[`../README.md`](../README.md) (a 48 × 48 in pallet on a beam level, placed by a man-up order picker, served by a
ceiling gantry) with one tray in PR #318's Kardex Shuttle XP 500. It changes no benchmark.

- [`equipment.tsv`](equipment.tsv) is the table, one row per instrument, with its sources.
- [`render_table.py`](render_table.py) writes the table below from the TSV.
- [`vlm_vibration.py`](vlm_vibration.py) summarizes the only measured VLM tray vibration we have (section 2.1).

*Ours* marks our own arithmetic. "Not published" or "not found" means we looked and found no number; we have not
guessed one.

## The short answer

- **What gains most from a fixed shelf:**
  - anything that runs for hours and mustn't be moved partway: the CubXL's corrosion runs, settling,
    crystallization, curing, long electrochemistry;
  - anything that has to be re-levelled and re-warmed after a move: balances, the SEM;
  - anything that wants plumbing a tray can't carry: helium for the XRF, water and a drain for the polisher and the
    mounting press, argon and exhaust for an ICP-MS;
  - heat: the furnace.

  Details in section 5.
- **What doesn't fit a VLM tray but fits a rack level:**
  - the zwickiLine standing upright, and a tabletop Instron in a taller bay;
  - the stencil printer facing front (a tray takes it only turned 90°);
  - two desktop LPBF machines (0.80 and 0.86 m tall) and a powder DED (0.84 m), though their powder keeps them on the
    floor anyway.
- **What is worse on a fixed shelf:** passive stores, which the VLM packs tighter and brings to a person, and anything
  touched weekly that can't get one of level 0's few positions.
- **What belongs on neither:**
  - open powder and hydrogen: the floor, by the safety review;
  - heavy and tall machines;
  - the most sensitive metrology (AFMs, interferometers, stylus profilers): a quiet floor. A tall rack sways at
    1-3.5 Hz, right where air isolators amplify.
- **Vibration is unmeasured where it matters.**
  - No VLM maker publishes acceleration or jerk.
  - The only tray measurements (1-4 m/s² while it moves) can't see below 0.5 mm/s.
  - Nobody has measured a pallet rack with a truck and a gantry working.

  Measure a level-0 and a level-7 deck before deciding.
- **A hybrid** puts storage in Shuttles, the instruments at fixed positions at working height, and powder, quiet
  metrology and heavy machines in floor rooms. It keeps the campaign's gain (fixed instruments don't wait for each
  other) without the 45 ft building, the truck or the gantries. It isn't priced or simulated (sections 6 and 7).

## 1. A tray and a pallet position, side by side

| | Kardex Shuttle XP 500 tray (PR #318) | Fixed pallet position (this PR's racks) |
| --- | --- | --- |
| Footprint | 2450 × 864 mm tray (2.12 m²); inside 2426 × 840 mm ([PR #318 README L2946](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2946)) | 48 × 48 in pallet, 1219 × 1219 mm (1.49 m²); two per 120 in beam level ([`geom.py`](../geom.py)) |
| Height for goods | 727.5 mm on Kardex's order sheet, plus 20 mm clear; perhaps about 856 mm with a taller opening (an estimate) ([kardex_opening.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/kardex_opening.md)). Slots are set in 25 mm steps, so a short load takes a short slot | 1.40 m level pitch, less a 0.14 m pallet and a 5 in (0.127 m) beam: 1.13 m to the next beam (*ours*, from [`geom.py`](../geom.py)), less 4-6 in of "vertical loading clearance" ([Interlake Mecalux](https://argo.webstaurantstore.com/documents/pdf/buying_guide/interlake_mecalux_-_selective_pallet_rack_guide.pdf)): about **1.0 m** of goods (*ours*). Beam levels can be moved per bay, so one bay can be taller |
| Load | 500 kg a tray (236 kg/m² over the tray) on the Strong tray; 70 t for the whole unit ([kardex_opening.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/kardex_opening.md), [tray_plan.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/tray_plan.md)) | 5,610 lb a beam pair ([Global Industrial](https://www.globalindustrial.com/p/120-pallet-rack-beam-5575-lbs-cap)), so about 1,270 kg a pallet position with its pallet, about 850 kg/m² (*ours*). The listing adds: "These ratings apply to static (non- seismic) conditions only"; Lehi is Seismic Design Category D. The truck sets a lower limit: the SP 1510 with the 171 in mast the concept uses carries "1100 kg (2,420 lb)" at a 24 in load centre, pallet included ([Crown](https://www.crown.com/content/dam/crown/pdfs/en-us/specifications/SP-1500-Spec-Sheet-EN-US.pdf)). Ratings are for "uniformly distributed, static loads"; RMI calls an object on small feet a point load, and Interlake says "Avoid placing loads with feet or runners that create concentrated pressure points on the beams" ([RMI FAQ](https://og.mhi.org/rmi/faq), [Interlake](https://www.interlakemecalux.com/beam-load-capacities)), so an instrument sits on a pallet or deck, never on the beams |
| Power | Through a docking coupling, in the slot and at the opening only, with a UPS riding on the tray for the 6-8 s in transit. Nothing on a tray needs three-phase; no machine more than one 30 A leg ([voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md), [services.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/services.md)) | A fixed, hardwired drop: any voltage and phase the building has, with a lockable breaker on the floor (safety review, [section 2.3](../safety/README.md#23-electrical-work-at-a-pallet)) |
| Gas, water, drain, exhaust | "Kardex's trays carry power, not plumbing" ([PR #318 README L2899](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2899)). PR #318 adds docks for chilled water, gas and exhaust; helium and drains don't go through them | Hard-piped, nothing that moves (safety review, [section 7](../safety/README.md#7-better-and-worse-than-the-vlm)) |
| Heat | Inside a closed unit. "A 650 °C furnace running inside the machine needs Kardex's say-so, and probably ventilation" ([PR #318 README L2904](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2904)) | Into the room's air, and up through the levels above |
| Motion | Moves whenever the tray is called. Kardex's 2026 order sheet for this unit: 0.96 m/s vertically at full load, 0.60 m/s in and out, the extractor set to 70 % on delivery ([POF](https://products.storemorestore.com/hubfs/StoreMoreStore/Kardex-Vertical-Lift-Module/VLM-Option-1-96x34-Light-Specification-Sheet.pdf)). Per-tray speeds down to 10 %. Acceleration and jerk not published (section 2.2) | Never moves. The truck, the gantry, the building and the neighbours on the rack shake it (section 2.3) |
| Access | Every tray comes to the opening, about 833 mm up, so a person works with both feet on the floor | Only level 0 (deck 0.47 m) is workable from the floor. Level 1's deck is 1.87 m up, levels 2-7 run from 3.27 to 10.27 m, by truck only (safety review, [section 9](../safety/README.md#9-hours-at-height-an-estimate)). Layout A has 12 level-0 positions out of 96 (*ours*) |
| Hazards | A closed 78 m³ box for hydrogen; powder stays inside the unit | Open powder and hydrogen sources belong on the floor, and printers and other heaters on the low levels (safety review, sections [3.1](../safety/README.md#31-combustible-aluminium-powder), [3.2](../safety/README.md#32-hydrogen-under-the-roof), [3.6](../safety/README.md#36-batteries-and-heated-instruments)) |

## 2. Vibration and disturbance

### 2.1 What a VLM tray feels: the measurements we have

The only measurements are on [ac-dev-lab issue 216](https://github.com/AccelerationConsortium/ac-dev-lab/issues/216)
(2025). A REED R7000SD vibration meter sat on the tray on its magnetic base and logged once a second.
[`vlm_vibration.py`](vlm_vibration.py) reads the attached logs.

| VLM | Who logged it | What was on the tray | Readings while the tray moved |
| --- | --- | --- | --- |
| Kardex, at Johnstone Equipment | Johnstone, shared 2025-09-04 ([comment](https://github.com/AccelerationConsortium/ac-dev-lab/issues/216#issuecomment-3254249248)) | the meter | velocity up to 15.8-17.0 mm/s (means 4-6 mm/s over the readings of 0.5 or more); acceleration up to 3.1-4.2 m/s² (0.32-0.43 g; means 1.6-1.7 m/s²) |
| The same Kardex | the Acceleration Consortium, 2025-09-29, three cycles ([comment](https://github.com/AccelerationConsortium/ac-dev-lab/issues/216#issuecomment-3349756025)) | an OpenFlexure microscope, a UPS on battery, a phone | acceleration up to 1.3, 4.3 and 1.0 m/s² (means 0.7-1.2) |
| Modula, at CMTS | the Acceleration Consortium, posted 2025-10-01 ([comment](https://github.com/AccelerationConsortium/ac-dev-lab/issues/216#issuecomment-3357808003)) | the meter | at most 0.4 m/s², under the meter's 0.5 m/s² range |
| MSK, at CMTS | the same | the meter | up to 6.6-7.7 m/s² (0.7-0.8 g); a 15.3 m/s² reading was "me lifting the vibration meter" |

What the thread says about it:
- "The VLM vibrates with the most intensity when going in and out of the open port, not really when going up or
  down."
- "The speed of the VLM can be reduced to reduce vibration by the manufacturer upon order. Many companies,
  especially in research/aerospace tend to do this."
- "The microscope itself, despite the vibrations, did not falter in its focus. Although the sample shook, it was very
  very fine and was still usable even while it was in the VLM."
- "lighter loads must be secured due to rapid accelerationa and decelerating motions."
- A stored tray, while another tray moved: "when the tray was placed in storage it read ~0 m/s^2". The tester
  added that the two moves didn't happen at the same time
  ([comment](https://github.com/AccelerationConsortium/ac-dev-lab/issues/216#issuecomment-3361292526)).

What these numbers can't tell us:
- **The meter's range starts at 0.5 m/s² and 0.5 mm/s, its band is 10 Hz to 1 kHz, and it logs one reading a
  second** ([REED](https://www.reedinstruments.com/product/reed-r7000sd-data-logging-vibration-meter)). So "~0" for
  a stored tray means under 500 µm/s, not still. That is ten times the 50 µm/s of VC-A, the usual line for
  microbalances (section 2.4). Whether a stored tray is quiet enough for sensitive work is unmeasured.
- **It doesn't see the tray's own speeding up and slowing down**, which is below 10 Hz, so there is no jerk here.
  The logs don't say whether the meter read RMS or peak.
- **One Kardex, model not recorded**, possibly not a Shuttle XP 500.

So the tray is shaken at roughly 1-4 m/s² and 5-17 mm/s every time it comes out, mostly at the opening. Nothing is
measuring then, so the question isn't the instrument's reading in transit. It is what the trip does: a balance
re-levelled and re-warmed, a liquid sloshed, a powder bed settled, a stage or a sample shifted, a cell's convection
stirred, a turbo pump spinning while the tray accelerates.

### 2.2 What Kardex publishes about the motion

- **Speeds, but no acceleration or jerk.** No VLM maker we checked publishes either: Kardex (product page, knowledge
  base, blog, the 2014 brochure, the 2021 factsheet, two 2026 order sheets), Modula, Hänel, SSI Schaefer, Weland and
  Ferretto. Hänel describes "a soft start control with frequency converter" and an extractor that moves "jolt-free"
  at up to 0.5 m/s, without numbers ([Hänel](https://www.haenel.de/en/products/lean-lift/design-high-speed-drive)).
- **The 2014 brochure** gives "Vertical speed individually adjustable up to 2.0 m/s" and "Storage/retrieval speed
  adjustable up to 0.7 m/s", the figures PR #318 used, and "slower speeds for fragile items"
  ([Shuttle XP brochure](https://www.supplycore.com/wp-content/uploads/2022/01/Shuttle-XP-Vertical-Lift-Module-1108-1.pdf)).
- **The 2026 order sheet** for a Shuttle 500 with 2450 × 864 mm trays is slower: 57.61 m/min (0.96 m/s) vertically
  at 100 % load, 90.01 m/min with an empty extractor, and 0.60 m/s in and out. It adds: "100% extractor speed is not
  recommended for some storage goods. All delivered units have a pre-defined setting of 70%"
  ([Kardex Shuttle POF](https://products.storemorestore.com/hubfs/StoreMoreStore/Kardex-Vertical-Lift-Module/VLM-Option-1-96x34-Light-Specification-Sheet.pdf)).
- **Speed is set per tray.** Kardex: "trays carrying sensitive goods like liquids, fragile electronics, or precision
  instruments can be set to 10% speed", and trays can be set to "manual extraction mode"
  ([Kardex blog, 2025](https://www.kardex.com/en-us/blog/vertical-lift-module-safety)).

So the VLM's answer to a delicate tray is to slow that tray down. At 10 % a tray's trip takes about ten times as long
(*ours*), and no figure says how much gentler 10 % is, since no acceleration is published at any speed. The campaign
replay in this PR used the twin's transit times, not slowed trays.

### 2.3 What a fixed rack feels

A pallet on a fixed rack never travels, but the rack isn't still. Four things shake it.

| Source | What we found | Where |
| --- | --- | --- |
| The rack itself | Storage racks 4-8 m tall, hit with a hammer: first modes 1.15-3.45 Hz, damping 2.5-3.5 %, "quite low". A 4.9 m, four-level pallet rack model: 3.5 Hz across the aisle, and in earthquake runs "the response of the top/third shelf was the most intense". **No figure for an 11.6 m selective rack**; a taller rack would usually sway at a lower frequency (*our inference*) | [Bernuzzi et al. 2022](https://re.public.polimi.it/retrieve/8b15654b-7b4b-4846-a72e-825776632b10/Structural%20Contr%20%20%20Hlth%20-%202022%20-%20Bernuzzi%20-%20Modal%20identification%20of%20storage%20racks%20for%20cheese%20wheels%20%282%29.pdf) (cheese racks, not pallet racks); [Sideris, Filiatrault et al. 2008](https://www.iitk.ac.in/nicee/wcee/article/14_12-01-0009.PDF) |
| The truck | **No measured floor vibration from a forklift on a slab-on-grade found.** On a suspended fab floor, AGVs exceeded VC-B until viscoelastic dampers went in along their bay. Brownjohn et al. found forklifts "the most onerous form of loading" on factory floors (search extract; the PDF was blocked) | [Lee, Wang and Su 2013](https://ir.lib.nycu.edu.tw/items/0bf1d9e4-bc5e-48fc-bc36-d3eb05d547c6); [Brownjohn et al. 2014](https://ore.exeter.ac.uk/repository/handle/10871/19265) |
| The gantry and its arm | A UR e-Series linear move defaults to 1.2 m/s² (search extract). Whatever the gantry hangs from takes its reaction forces, and whether the Z rails are rack-supported is open (safety review, question R3). Nothing measured | [UR script manual](https://www.universal-robots.com/manuals/EN/HTML/SW5_23/Content/prod-scriptmanual/all_scripts/movej_qa14v105t0r.htm) |
| Neighbours on the rack | Scroll pumps vibrate at 4.5-7 mm/s rms at their inlet (Edwards nXDS, Agilent IDP-3 and IDP-10; search extracts). On a slab, a pump skid's vibration fell below VC-C within 6 ft. On a rack, a pump on the same level has no slab between it and the next pallet. NIH: "Remove noisy microscope equipment (such as pumps, power racks, and compressors) to a different room". **No measured figure for 3-D printers or benchtop CNCs** | [Agilent IDP-3](https://agilent.com/cs/library/datasheets/public/IDP-3_5991-7601EN_DataSheet_LR.pdf); [Wise 2016](https://shareok.org/bitstream/11244/44924/1/2016_Kevin_Dale_Wise_Thesis.pdf); [NIH 2013](https://orf.od.nih.gov/TechnicalResources/Documents/News%20to%20Use%20PDF%20Files/2013%20NTU/Facility%20Design%20Criteria%20for%20Electron%20Microscopes%20%20Part%20II%20%20ll%20April%202013%20News%20to%20Use%20508.pdf) |

**Isolating an instrument on a shelf is harder than on a floor.** Air and elastomer isolators sit at about 1-3.5 Hz
(Thorlabs IsoPlate under 3.5 Hz, TMC CleanBench about 1.2 Hz; search extracts), right where the measured racks
sway. Near its own frequency an isolator amplifies, so it could make sway worse (*our inference*). Only platforms
tuned below the rack's modes avoid that:
- Minus K's BM-1, negative stiffness with no air or power: "1/2 Hz or less Vertical natural frequency", up to
  1,000 lb ([Minus K, via News-Medical](https://www.news-medical.net/Minus-Ks-BM-1-Bench-Top-Vibration-Isolation-Platform)).
- Herzan's TS-150LP, active: "Isolation begins at about 0.7 Hz, increasing rapidly to at least 40dB beyond about
  10Hz", 0-150 kg on 400 × 450 mm. But it corrects only "amplitudes of 20 μm" up to 20 Hz, so it can't follow a
  rack's sway, only trim it ([manual](https://mmrc.caltech.edu/Asylum/Manuals/Manual-TS-150_-TS-140_-TS-300LP.pdf)).
- Accurion's i4, active: "The isolation effect starts at 0.6 Hz"
  ([Park Systems](https://parksystems.com/en/avi/products/active-vibration-isolation/product_bit/Accurion-i4)).

So a fixed shelf trades the trip for a tall, lightly damped structure that the truck, the gantry and the neighbours
all touch. For the instruments that care about micrometres per second, the floor of a quiet room is still best, and
level 0, the stiffest place on the rack, is the best place on it. **Measure before deciding.** Put a seismic
accelerometer on a level-0 and a level-7 deck while the truck and the gantry work. The R7000SD can't do it: its floor
is 0.5 mm/s.

### 2.4 What instruments tolerate

**The generic vibration criteria** are one-third-octave RMS velocities, over 8-100 Hz in Newport's and NIH's
versions ([Newport](https://www.newport.com/t/environmental-vibration-criteria),
[Motion Control Tips' table](https://www.motioncontroltips.com/what-are-vibration-criteria-and-vc-curves/),
[NIH 2013](https://orf.od.nih.gov/TechnicalResources/Documents/News%20to%20Use%20PDF%20Files/2013%20NTU/Facility%20Design%20Criteria%20for%20Electron%20Microscopes%20%20Part%20II%20%20ll%20April%202013%20News%20to%20Use%20508.pdf)).
Gordon's original papers are paywalled, so the wording below is from those secondary tables.

| Curve | µm/s | Suitable for |
| --- | --- | --- |
| Workshop (ISO) | 800 | "Distinctly perceptible vibration. Appropriate to workshops and non-sensitive areas." |
| Office (ISO) | 400 | "Perceptible vibration. Appropriate to offices and non-sensitive areas" |
| Residential day (ISO) | 200 | "... microscopes less than 40x" |
| Operating theatre (ISO) | 100 | "... microscopes to 100X and for other equipment of low sensitivity" |
| VC-A | 50 | "Adequate in most instances for optical microscopes to 400X, microbalances, optical balances ..." |
| VC-B | 25 | "Appropriate for inspection and lithography (including steppers) to 3 µm line widths" |
| VC-C | 12.5 | "... optical microscopes to 1000X, inspection and lithography inspection equipment (including moderately sensitive electron microscopes) to 1 µm detail size" |
| VC-D | 6.25 | "Suitable in most instances for the most demanding equipment including electron microscopes (TEMs and SEMs) and E-Beam systems" |
| VC-E | 3.12 | "A challenging criterion to achieve ..." |

**What the makers say.** Most give no number at all. The ones that do:

| Instrument | The maker's floor limit | Isolation | About moving it |
| --- | --- | --- | --- |
| Park NX10 AFM | "Floor Vibration Level VCD (6.25 µm/sec)" | Acoustic enclosure with a granite table: 700 × 830 × 1303 mm, 300 kg | "Do not move the acoustic enclosure with the NX10 main system inside it"; "The AVIS can be damaged by shock" ([manual](https://www.parksystems.com/content/dam/parksystems/product/manual/nx10/NX10UsersManualv2.3.2.pdf)) |
| Bruker Dimension Icon AFM | "should not exceed vibration criteria D (VC-D) in any direction" | "A vibration isolation table (AVH-1000 or VT-1000) is required"; about 590 kg with the hood ([Bruker facilities guide, KTH copy](https://www.nanophys.kth.se/nanolab/afm/icon/bruker-help/Content/Maintenance%20Guide/Facilities/)) | not stated |
| Zygo NewView 9000 interferometer | "VC-C or better" | "Included and required" ([specs](https://www.lambdaphoto.co.uk/pdfs/Zygo/LAMBDA_NewView9000Specs.pdf)) | not stated |
| Keyence VK-X3000 laser confocal | "1.5×10⁻³ m/s² or less"; its table "VC-B (when white light interference is in use, VC-E is recommended)" | an anti-vibration stand recommended | lock the revolver and XY stage for transport ([manual](https://protowiki.oasis.ucsb.edu/images/9/9c/User%E2%80%99s_Manual_VK-X3000.pdf)) |
| KLA P-7 stylus profiler | "Floor Vibration ≤ 250 µ-inch/sec, 1 to 100 Hz" (6.35 µm/s) | "Best results using a solid workbench or isolation table" ([brochure](https://daytam.atauni.edu.tr/wp-content/uploads/2021/02/brosur-profilometre.pdf)) | not stated |
| KLA iMicro nanoindenter | not published | ships in an "Acoustic and environmental isolation cabinet with built-in passive vibration isolation" ([KLA](https://www.kla.com/wp-content/uploads/iMicro.pdf)) | not stated |
| Tabletop SEMs: Hitachi TM4000, Thermo Phenom XL G2, JEOL JCM-7000 | none published. JEOL: install far from "a road, busy corridor, railroad, elevator, air conditioner" ([install guide, hosted copy](https://cmc-concrete.com/_files/ugd/df6185_009860d6c55143e78b58fc7714211b99.pdf)) | Hitachi: "A table with caster is not suitable" | Hitachi: "It is advisable not to install or relocate the instrument by yourselves" ([TM4000 III brochure](https://hte.hitachi-hightech.com/hubfs/Product%20Page%20-%20TM4000/Hitachi_TM4000_Series_III_Brochure.pdf?hsLang=en)) |
| A&D HR-202i balance | none: "solid and free from vibration"; "Corners of rooms are best" | none | "Calibrate the balance before using and after moving it to another location"; warm up at least 1 h ([manual](https://www.aandd.jp/products/manual/balances/hr-i.pdf)) |
| Mettler Toledo XPR micro balances | none: "Avoid vibrations" | none | acclimatize "At least 24 hours", warm up "At least 4 hours"; after a short move, "Level the balance. Perform an internal adjustment" ([manual](https://www.mt.com/dam/P5/labtec/04_Micro_And_Ultra_Micro_Balances/03_Documentations/06_Guides/UM_XPR_Microbalances_en.pdf)) |
| Sartorius Cubis micro balances | none: "No vibrations", "No 'heavy traffic' areas (personnel)" | none | warm up 2 h ([manual](https://cdn.shopify.com/s/files/1/0489/6990/8374/files/MCE3.6PM-S00_Manual.pdf)) |

Bruker's DektakXT and KLA's D-series profilers also have figures, but the copies we found are marked confidential,
so they are left out.

**Two readings of this table:**
- **For the VLM, "don't move it" matters more than the µm/s limits,** because the VLM moves the instrument itself.
  A balance has to be re-levelled, re-adjusted and warmed up after a move. Hitachi wants its own service to relocate
  an SEM. Park says the AFM's isolation can be damaged by shock. JEOL names elevators among the things to keep an SEM
  away from.
- **For the fixed rack, the µm/s limits are the question,** and section 2.3 says they are unmeasured there.
  - VC-C to VC-E tools (AFMs, interferometers, stylus profilers, nanoindenters, SEMs at high magnification) need
    isolation wherever they go. Their enclosures and tables are often taller than a level (1303 mm for Park) or
    heavier than a tray (590 kg for the Icon). They belong on the floor of a quiet room.
  - VC-A tools (microbalances, optical microscopes to 400×) are the middle ground. A fixed level 0 is better than a
    moving tray, if the rack measures quiet enough.

### 2.5 Samples that mustn't be disturbed

| Sample | What disturbs it | The number, where there is one | Source |
| --- | --- | --- | --- |
| Open liquid in a vessel | sideways acceleration | A 1 m move at 1 m/s and 2 m/s² (0.2 g) sloshed 3 L of water in a 97.5 mm radius pot to 16°. Its damping ratio was 0.005, so the slosh dies slowly | [Moriello et al. 2018](https://cris.unibo.it/retrieve/handle/11585/636756/e1dcb339-bacc-7715-e053-1705fe0a6cc9/PP%20Manipulating%20liquids%20with%20robots%20A%20sloshing-free%20solution.pdf) |
| 96-well plate, 100 µL | sideways acceleration | Surface tension holds it: "the free surface exhibits proportionally small level changes up to 750 rpm" on a 1 mm orbit. Bigger wells slosh more | [arXiv 2104.03558](https://arxiv.org/pdf/2104.03558) |
| Plate in a reader | the stage's own motion | a settle delay of 100-1000 ms "allows time for the meniscus motion to cease" | [Molecular Devices](https://www.moleculardevices.com/sites/default/files/en/assets/user-guide/br/flexstation3-user-guide-0112-0127g.pdf) |
| Settling: hydrometer, ESR | vibration, tilt | no number: "Avoid vibration of the sample"; ESR tubes "free from external influences such as vibrations" | [hydrometer sheet](https://ftka.umpsa.edu.my/media/attachments/2026/04/26/smg-03--fine-analysis-hydrometer-test-updated.pdf), [ESR recommendation](https://research.unipd.it/bitstream/11577/3303193/2/10.1515_cclm-2019-0204.pdf) |
| Crystallization | vibration starts nucleation | no number: "vibration can cause nucleation" (more, smaller crystals); crystallization incubators "sit on vibration absorbing pads" | [MIT X-ray facility](https://chemistry.mit.edu/facilities-and-centers/x-ray-diffraction-facility/growing-quality-crystals), [MiTeGen](https://www.mitegen.com/?p=9685) |
| Setting cement | moving it | ASTM C31: "Specimens shall not be transported until at least 8 h after final set" | [ASTM C31-19, Caltrans copy](https://dot.ca.gov/-/media/dot-media/programs/construction/documents/policies-procedures-publications/cpd/cpd20-2-attachment-3-astm-c31-c31m-19.pdf) |
| Epoxy cold mounts | the specimen drifting before the resin gels | none; 8-24 h before demoulding. Vibration is used on purpose to degas before that | [Kemet](https://www.kemet.co.uk/blog/metallography/metallographic-cold-mounting-resin-selection-and-defect-free-results) |
| Loose powder | vibration | convection and segregation start near Γ = a/g ≈ 1, but "there is no such single threshold"; flow and density tests: "The base must be free of vibration" | [Pöschel et al.](https://arxiv.org/abs/cond-mat/9711234), [Ph. Eur. 2.9.36](https://moodle2.units.it/pluginfile.php/761966/mod_resource/content/0/2.9.36%20Powder%20flow.pdf) |
| Electrochemistry | convection, drift | EIS "must be at a steady state throughout the time required to measure the EIS spectrum". Vibrating an electrode at 13-36 Hz and 0.57-2.3 mm raised mass transfer 1.2-5 times, a far bigger motion than a tray's | [Gamry](https://www.gamry.com/application-notes/EIS/basics-of-electrochemical-impedance-spectroscopy/), [Liu et al. 1982](https://iopscience.iop.org/article/10.1149/1.2124331) |
| Weighing and dosing | moving it | Quantos: "The instrument should be leveled and adjusted each time it is moved to a new location" | [Mettler Toledo](https://www.mt.com/content/dam/product_organizations/laboratory_weighing/quantos/documentation/en/OI_Quantos_11781172K_EN_May2013.pdf), [Sartorius](https://www.sartorius.com/resource/blob/578794/6f7b4dfa1853afb68638c625fdd8408a/reliable-weighing-results-white-paper-en-sartorius-pdf-data.pdf) |
| Creep on a lever-arm frame | floor vibration, tilt | none; ZwickRoell builds in "Vibration isolation through Sylomer damper" | [ZwickRoell Kappa LA](https://www.zwickroell.com/-/media/files/sharepoint/vertriebsdoku_pi/88_952_kappa-la_pi_e.pdf) |

What this means:
- **The comparisons with the VLM are rough.** The meter saw vibration above 10 Hz, while sloshing and settling are
  driven by the slower push of the tray starting and stopping, which nobody measured. Still, the Kardex readings,
  about 0.1-0.4 g, sit where a 0.2 g move sloshed an open pot for tens of seconds, and below the Γ ≈ 1 where powder
  beds start to churn.
- **The clear cases for a still shelf are runs that take hours and must not be moved partway:** settling,
  crystallization, setting and curing, creep, long electrochemistry. So are balances and dosers, which must be
  re-levelled after every move.
- **In the VLM these are only disturbed when their tray is called,** which is rare for a tray of their own. The
  trouble is sharing. PR #318's CubXL shares tray A with the OT-2, so every OT-2 job moves a running cell, and the
  campaign replay found VLM jobs waiting because "instruments that share a tray wait for each other". The VLM's
  fixes are a tray of its own, or a tray slowed to 10 %. The fixed shelf's is never moving it.

## 3. How each instrument was judged

**Fits the VLM?** Yes if it fits a Shuttle XP 500 tray as PR #318 set them up:
- inside 2426 × 840 mm;
- at most 727.5 mm tall (about 856 mm only with a taller opening, an estimate);
- at most 500 kg with everything else on the tray;
- single-phase power through the docking coupling, no machine on more than one 30 A leg;
- other services only through PR #318's docks: chilled water, gas, exhaust, but no helium and no drain.

"Only with the taller opening" means it needs that unconfirmed option. The column also says when an instrument opens
only at the opening, and when moving it is the problem.

**Fits a fixed shelf?** Yes if it fits a 48 × 48 in pallet (1219 × 1219 mm) under about 1.0 m of goods height (more
in a bay whose beams are moved up), and weighs, with its pallet, under the truck's 1,100 kg (the beams take about
1,270 kg). It sits on a pallet or deck, never on the beams. Power, gas, water, drains and exhaust can all be piped to a
position that never moves, so services never rule a fixed shelf out. Hazards can.

**Best level:**
- **Floor**: off the rack, on the slab, in a room or bay of its own: the powder room, a quiet room for metrology, the
  hood bay. Open powder and hydrogen go here (safety review).
- **Low**: level 0 (deck 0.47 m), the only level a person can work at from the floor, and the stiffest place on the
  rack. Anything a person touches weekly goes here. Level 1's deck is at 1.87 m, over head height, so it suits only
  what the safety review keeps low (printers, heaters) and a person rarely touches.
- **High**: levels 2-7 (decks 3.27-10.27 m), reached by the truck only: closed instruments that the gantry serves and
  a person rarely touches, and storage.

**Touched by a person** comes from PR #318's upkeep model where the instrument is in it, otherwise from the maker.

**The floor maintenance bay helps access, at the cost of moving the pallet.** The safety review's main fix is a bay
on the floor where the truck brings a pallet down for hands-on work
([section 1](../safety/README.md#1-what-318s-batch-and-the-facility-docs-already-settle)). With it, a rarely touched
instrument can live on any level. But every visit is a truck ride: the pallet moves, and its piped services are
disconnected first. So the instruments that are on a fixed shelf *because* they shouldn't be moved, or because of
their plumbing, belong where they never come down: level 0 or the floor.

## 4. The table

[`equipment.tsv`](equipment.tsv) has the same rows; `python3 render_table.py` writes them here. "PR 318 README L*n*"
links a line of PR #318's README at `cf85d25`.

### 4.1 PR #318's tray instruments

<!-- table:trays -->
| Instrument | Size, weight, power | Utilities and heat | Vibration sensitivity | Touched by a person | Fits the VLM? | Fits a fixed shelf? | Best level | Why | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Opentrons OT-2 liquid handler (tray A)** | 630 × 570 × 660 mm, 48 kg; 100-240 V, about 100-180 W running | None; open plates, reservoirs, tips and waste | Not published. Open liquids slosh when moved (2.5); Kardex lists liquids among goods to slow to 10 % | Weekly: tips, electrolyte, waste (with the CubXL); pipettes checked twice a year | Yes (PR 318's tray A); its open liquids want the tray slowed | Yes | Low (level 0) | Better fixed: nothing sloshes and the deck stays where it was calibrated. Weekly restocking and open liquids keep it at level 0, since a spill at height falls through every level below. | [Opentrons](https://opentrons.com/products/ot-2-robot); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [Kardex blog](https://www.kardex.com/en-us/blog/vertical-lift-module-safety) |
| **CubXL corrosion set-up: Ursa CubXL with a NuVant EZstat Pro (tray A)** | Not published ("Benchtop", 400 × 300 mm work area); about 100 W gantry, 30 W potentiostat, 150 W PC counted by PR 318, not published | None; electrolyte in, waste out | Not published. Hours-long potentiodynamic and EIS runs need a steady cell (2.5) | Weekly: electrolyte, waste, tips; potentiostat on its dummy cell twice a year | Yes, but it shares tray A with the OT-2, so every OT-2 job moves a running cell | Yes | Low (level 0) | The clearest gain: long runs stay still while the gantry serves the OT-2 beside them. Weekly liquids keep it at level 0. | [Ursa Labs](https://ursalabs.ai); [CubOS](https://github.com/Ursa-Laboratories/CubOS); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 tray plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/tray_plan.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **A&D HR-202i analytical balance (on the multi-doser, tray B)** | 217 × 442 × 316 mm, about 7.9 kg; AC adapter, about 11 VA | None | VC-A (50 µm/s) is the usual line for microbalances; A&D gives no number: "solid and free from vibration" | A daily reference-weight check by the arm; the doser around it cleaned weekly | Yes, but A&D: "Calibrate the balance before using and after moving it to another location", and PR 318 found no room for a granite block on tray B | Yes | Low (level 0), on a platform tuned below the rack's sway; with the doser, the floor | Better fixed: a balance that never moves stays level, warm and calibrated. On a rack, sway is the risk (2.3), and the powder around it sends it to the powder room anyway. | [A&D HR-i manual](https://www.aandd.jp/products/manual/balances/hr-i.pdf); [VC curves (Newport)](https://www.newport.com/t/environmental-vibration-criteria); [PR 318 multidoser.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/multidoser.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Multi-doser v5: 13 powders on a chain carousel over the HR-202i (tray B)** | 854 mm tall; about 400 W | None; open metal powders | The balance inside it is the sensitive part; whether it reads true with the carousel running is open (powder-doser T8a) | Weekly: funnels, cup nests, the press die | Only with the taller opening (854 > 727.5 mm) | By size, yes | Floor (powder room) | Open powder: the safety review keeps it on the floor and the aisles unclassified. | [PR 318 tray plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/tray_plan.md); [PR 318 multidoser.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/multidoser.md); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
| **Specac Atlas Autotouch 15T press with an Edwards RV3 pump (tray B)** | 425 × 405 × 545-640 mm, 95 kg; 110 V model; the pump 550 W | Vacuum pump for evacuable dies; heated platens take cooling water | Not sensitive. The rotary-vane pump is a source | The die cleaned weekly with the doser | Yes (PR 318's tray B) | Yes; Specac wants a bench at least 25 mm thick and/or 150 kg | Floor or low, with the doser | It presses the doser's powder, so it goes where the doser goes. Its pump shakes whatever shares its level. | [Specac](https://specac.com/product/autotouch-press-high-throughput-xrf-press/); [Specac manual](https://specac.com/wp-content/uploads/2022/03/Autotouch-8T-15T-25T-Press-Manual.pdf); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md) |
| **Hitachi TM4000PlusII tabletop SEM with Oxford AZtecOne EDS (tray D)** | 330 × 614 × 547 mm, 54 kg; pump 144 × 270 × 216 mm; 500 VA single phase, EDS 400 VA | Turbo pump and diaphragm pump; no gas; a PC | None published; VC-D (6.25 µm/s) is the generic line for SEMs. Hitachi: "A table with caster is not suitable" | Filament every 100 h of use (30 min to cool, then pump-down); yearly service | By size and power, yes; whether its running turbo tolerates the lift's accelerations is "a question for Hitachi" (PR 318) | Yes | Low (level 0), or the floor for high magnification | Clearly better fixed: the turbo never rides a moving tray, and Hitachi doesn't want it relocated or on casters. Filament changes keep it within reach. | [Hitachi TM4000 III brochure](https://hte.hitachi-hightech.com/hubfs/Product%20Page%20-%20TM4000/Hitachi_TM4000_Series_III_Brochure.pdf?hsLang=en); [TM4000PlusII sheet](https://matcl.umd.edu/files/2022/06/TM400PlusII-2.pdf); [PR 318 README L2840](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2840); [PR 318 ups.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/ups.md); [VC curves (Newport)](https://www.newport.com/t/environmental-vibration-criteria); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Rigaku MiniFlex 600-C benchtop XRD (tray D)** | 620 × 460 × 722 mm, about 80-90 kg; 1.0-1.1 kVA single phase, PC 0.7 kVA | 600: an external chiller; 600-C: built in. Radiation enclosure | Not published | Yearly service and radiation survey; chiller fluid twice a year | Yes, with 5.5 mm to spare | Yes; the plain 600 can keep its chiller on the floor with fixed lines | High (levels 2-7) possible; low if its chiller needs tending | One of the few that could go high: closed, rarely touched by hand, samples by the gantry. Its yearly visits fit a floor bay. | [Rigaku brochure](https://rigaku.com/hubfs/2024%20Rigaku%20Global%20Site/Resource%20Hub/Knowledge%20Library/Brochures/BR_23_MiniFlex_Rev0723_226325528_SinglePgs_low-res.pdf?hsLang=en); [PR 318 README L2834](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2834); [PR 318 README L2890](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2890); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Plastometrex PLX-Benchtop indentation plastometer (tray E)** | Not published (about 500 × 500 mm, scaled from photos by PR 318); about 200 W counted, not published | None known | Not published. Its stylus traces micrometre-deep indents; stylus profilers ask for about 6 µm/s (KLA P-7) | None by hand in PR 318's model | On estimates only | Yes, on estimates | Low (level 0), away from pumps and printers | Not moving it is better; whether a rack level is quiet enough is unmeasured (2.3). | [PR 318 README L2847](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2847); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [KLA P-7 brochure](https://daytam.atauni.edu.tr/wp-content/uploads/2021/02/brosur-profilometre.pdf) |
| **KLA iMicro nanoindenter (tray E)** | Not published (about 540 × 520 × 520 mm estimated; the hood adds about 0.3 m open); about 300 W counted, not published | None known | High. Ships in an "Acoustic and environmental isolation cabinet with built-in passive vibration isolation"; no number | Berkovich tip every 600 indents, with the tray pulled out | On estimates; the hood opens only at the opening | Yes; the hood could open in place under about 1.0 m | Floor; or level 0 on an active isolator | Among the most sensitive here, and its passive isolation would sit near the rack's sway frequencies (2.3). Fixed beats moved; a quiet floor beats both. | [KLA iMicro](https://www.kla.com/wp-content/uploads/iMicro.pdf); [PR 318 README L2892](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2892); [PR 318 README L2905](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2905); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Malvern Mastersizer 3000 with Aero S dry dispersion (tray E)** | Optics 690 × 300 × 450 mm, 30 kg; Aero S 260 × 180 × 380 mm, 10.5 kg; 100-240 V; extractor about 1200 W counted | Compressed air (0-4 bar dispersion), a vacuum extractor; Class 1 laser | Not published. The Aero S feeds powder on a vibrating tray | Monthly: cell windows, hopper and venturi | Yes, with air and the extractor through docks | By size, yes | Floor (powder room) | Dry metal powder blown through air: the powder rule sends it to the floor, where air and an extractor are easy. | [Malvern brochure](https://www.malvernpanalytical.com/br/assets/MRK1872-07-EN_MS3000_Broch_BrandUpdate_LR_web_tcm55-17232.pdf); [Malvern manual](https://ougfc.montana.edu/eal-lres/documents/Mastersizer-3000-user-manual-English-MAN0474-2-1.pdf); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
| **Bambu Lab H2D and A1 mini FDM printers (tray C)** | H2D 492 × 514 × 626 mm, 31 kg, 1320 W max at 110 V (average 1050 W); A1 mini 347 × 315 × 365 mm, 5.5 kg, 150 W | H2D: chamber exhaust with HEPA and carbon filters; up to about 1 kW of heat | A source, not sensitive; no figure found. The H2D's start-up resonance check errors if the frequency has shifted since the last calibration (Bambu wiki, search extract) | Monthly nozzles and rods; filament as used | Yes (PR 318's tray C) | Yes | Low (level 0), in their own bay | Safety review: printers and heaters low, never unattended at height. On a shared rack their toolheads shake the neighbours; in a VLM they shake only their own tray. | [Bambu H2D specs](https://bambulab.com/en/h2d/tech-specs); [Bambu A1 mini specs](https://bambulab.com/en/a1-mini/tech-specs); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [safety review 3.6](../safety/README.md#36-batteries-and-heated-instruments) |
| **LECO PX500 grinder-polisher (tray F)** | Not published by LECO (533 × 711 × 635 mm is a reseller's figure for the series); 230 V only, about 740 W (search extract) | Water and a drain; on a tray, tanks instead | Not sensitive; a rotating platen | Consumables every 40 polishes; on a tray, tanks emptied and filled weekly because "the coupling has no drain" | Yes, with water and waste tanks | Yes, with piped water and a gravity drain | Low (level 0) or floor | Clearly better fixed: piped water and drain end the weekly tank swaps. Its papers need hands every 40 polishes, and a leak at height wets every level below. | [LECO brochure 209-254](https://www.leco.com/wp-content/uploads/documents/brochures/209-254-PX-series.pdf); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Nabertherm NAT 15/65 forced-convection furnace, 650 °C (tray F)** | 470 × 790 × 460 mm, 60 kg; 2.8 kW single phase, 208/240 V | Air in at the rear wall; up to 2.8 kW of heat | Not sensitive | A system accuracy test every quarter; a uniformity survey every year | By size, yes; running it inside "needs Kardex's say-so, and probably ventilation" | Yes, hardwired at 208 V | Low (levels 0-1), not under metrology | Better fixed: its heat goes to the room, not into a closed unit. Heaters go low (safety review), and rising heat warms the levels above. | [Nabertherm](https://nabertherm.com/en/products/labor/ovens-and-forced-convection/forced-convection-chamber-furnaces-tabletop-design); [PR 318 README L2904](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2904); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [safety review 3.6](../safety/README.md#36-batteries-and-heated-instruments) |
| **LECO MX400 mounting press (tray F)** | 205 × 610 × 535 mm, 47-51 kg; 115 V 10-12 A, heater 900-1200 W | Water at most 20 °C, 20-30 psi, at least 2.0 L/min, and a gravity drain for "hot water and periodic steam"; or LECO's air-cooled recirculator | Not sensitive | Hopper refilled every 60 mounts | Yes, with the recirculator | Yes, with water and drain | Low (level 0) | A fixed position takes the facility water and drain LECO specifies; the hopper refills keep it within reach. | [LECO MX400 brochure](https://www.leco.com/wp-content/uploads/documents/brochures/209-277-001-MX400.pdf); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **PR 318's tray glovebox, N2 purge-only (tray K)** | 1390 × 830 × 810 mm, about 140 kg (estimates) | N2 purge; a 550 W antechamber pump; O2 and H2O sensors | Not sensitive itself; a balance inside is | Gloves and O-rings weekly | Only with the taller opening (810 mm) | No: 1390 mm is wider than a 1219 mm pallet. A double-wide skid across a 120 in bay is a question for the rack maker and Crown | Floor | Wider than a pallet, and its gloves need hands weekly. Fixed gas lines would suit it if it fitted. | [PR 318 instruments_r7.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/instruments_r7.md); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Keyence VHX-7000 digital microscope with EA-300 LIBS (tray K)** | 630 × 625 × 716 mm as arranged, 43.4 kg; controller 430 VA, stand 130 VA | None | Not published. VC-A covers optical microscopes to 400×, VC-C to 1000× | None by hand | Yes (PR 318's tray K) | Yes | Low (levels 0-1) | Works either way. Fixed, it stays focused and calibrated between samples; at high magnification the rack's sway argues for low. | [Keyence VHX-7000 datasheet](https://boisestate.edu/coen-imfl/wp-content/uploads/sites/690/2023/12/VHX-7000_Datasheet.pdf); [PR 318 instruments_r7.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/instruments_r7.md); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [VC curves (Newport)](https://www.newport.com/t/environmental-vibration-criteria) |
| **ZwickRoell zwickiLine Z5.0 tensile tester (tray L)** | TS: 408 × 480 × 789 mm, 70 kg; TN: 1289 mm tall, 83 kg; about 500 VA | None; 55 dB(A) | Not published. Specimen fracture is a shock source | Grip faces every 300 tests; a yearly verification | Only the TN lying on its side (PR 318) | The TS upright; the TN in a taller bay | Low (level 0) or floor | Upright in a taller bay beats lying on its side. Fractures snap into whatever it stands on, so not beside metrology. | [ZwickRoell PI 02 396](https://www.zwickroell.com/fileadmin/content/Files/SharePoint/user_upload/PI_EN/02_396_zwickiLine_Z0_5_up_to_Z5_0_Materials_Testing_Machine_PI_EN.pdf); [PR 318 instruments_r7.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/instruments_r7.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Mitutoyo HM-220 micro-Vickers (tray L)** | 315 × 671 × 595 mm, about 43 kg; 39 VA, plus a PC | None | Not published in Mitutoyo's bulletin | A yearly verification | Yes (PR 318's tray L) | Yes | Low (level 0), or floor | Micro-indents are read in micrometres: a still mount helps, and a quiet floor helps more. | [Mitutoyo bulletin](https://www.mitutoyo.com/webfoo/wp-content/uploads/2055_HM-200-1.pdf); [PR 318 instruments_r7.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/instruments_r7.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Bruker S2 PUMA XRF with XY autochanger (tray M)** | 670 × 710 × 610 mm, 108 kg; at most 600 VA; vacuum pump about 300 W counted | Optional helium, vacuum or N2; Peltier detector, no LN2; Ethernet | Not published | Helium cylinder swapped every 120 h of use, because "the coupling carries no He" | Yes (PR 318's tray M) | Yes | High (levels 2-7) with helium piped from the floor; low otherwise | Clearly better fixed: piped helium ends the 120-hour cylinder swaps, and it is otherwise closed and rarely touched. | [Bruker S2 PUMA](https://www.bruker.com/en/products-and-solutions/elemental-analyzers/xrf-spectrometers/s2-puma-series2.html); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Makera Carvera desktop CNC (tray M)** | 580 × 520 × 540 mm (840 mm with the lid open), about 50 kg; 400 W | Built-in dust collector; optional cyclone; air assist from a compressor | A source (milling); not published | End mills every 80 faces; chips cleared | Yes; the lid opens only at the opening | Yes; the lid opens in place | Low (level 0), in its own bay | Chips and tools need hands, and milling shakes the rack: keep it off levels that carry metrology. | [Makera Carvera](https://www.makera.com/products/carvera); [PR 318 instruments_r7.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/instruments_r7.md); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **PCB line: DDM Novastar SPR-45VA stencil printer, Opulo LumenPnP v4, Puhui T-962A reflow oven (tray H)** | SPR-45VA 762 × 889 × 406 mm, about 68 kg, 120 V 2 A; LumenPnP 707 × 673 × 342 mm, 144 W; T-962A 430 × 370 × 260 mm, 1500 W | The stencil printer needs compressed air at 80 psi; the oven's fumes | Not published. The pick-and-place gantry is a mild source | Monthly nozzles and stencils | The stencil printer only turned 90° (889 mm deep against 840) | Yes, facing front on the 1219 mm pallet | Low (levels 0-1) | The deeper pallet takes the printer as designed, with piped air. The oven's 1.5 kW and fumes keep it low. | [DDM Novastar via Pentalogix](https://pentalogix.com/pdf/SPR_45VA_Stencil_Printers.pdf); [Opulo](https://www.opulo.io/products/lumenpnp); [PR 318 README L3018](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L3018); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Formlabs Form 4 (two), Form Wash and Form Cure (tray G)** | Form 4 398 × 367 × 554 mm, 18.3 kg, 480 W each, 844 mm to open; Wash 315 × 293 × 405 mm (714 open); Cure 337 × 356 × 404 mm, about 1 kW | Resin in an open tank; litres of IPA in the Wash | Not published. The open resin tank sloshes when moved | Monthly tanks and IPA; resin as used | Yes, but the Form 4 and the Cure open only at the opening; "Solvent and resin on a moving tray are open questions" | Yes, and the Form 4 opens in place | Low (level 0) | Better fixed than moved, but flammable IPA, resin and the Cure's heaters belong low. | [Formlabs specs](https://formlabs.com/3d-printers/tech-specs/); [PR 318 README L2979](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2979); [PR 318 README L3012](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L3012); [PR 318 README L3015](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L3015); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **SnowX SnowPod desktop LPBF with NitroPod (tray I)** | 360 × 360 × 660 mm, 40 kg (a review); 700 W; pre-release | N2 from its NitroPod (99.9 % at 3 L/min); sealed powder cartridges; H13/H14 filters | Not published | Monthly filters and chamber | Yes, 67.5 mm under 727.5 | By size, yes | Floor (powder room) | Metal powder, even in sealed cartridges, falls under the safety review's powder rule unless the dust hazard analysis says otherwise. | [PR 318 README L2959](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2959); [PR 318 README L3001](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L3001); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
| **Sample and powder-jar stores, passive (trays J, N, O, P, Q, S)** | e.g. 489 jars of 125 mL in a 150 mm slot; 264 jars of 500 mL in 225 mm | None | Closed jars: a shaken powder settles and segregates (2.5) | Weekly restocking | Yes, and densely: slots set to the load in 25 mm steps | Yes, but a 1.0 m level holding 150 mm of jars wastes most of its height (ours) | VLM. On racks, high for closed archives only | Clearly worse fixed: the VLM packs short loads tightly and brings them to a person; the rack wastes volume and puts restocking at height. | [PR 318 tray plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/tray_plan.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
<!-- /table:trays -->

### 4.2 PR #318's floor machines

<!-- table:floor318 -->
| Instrument | Size, weight, power | Utilities and heat | Vibration sensitivity | Touched by a person | Fits the VLM? | Fits a fixed shelf? | Best level | Why | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Instron 68SC-2 tabletop universal tester** | 460 × 615 × 1410 mm, 62 kg; 100-240 V single phase | None | Not published. Fractures shock the frame | Yearly verification; grips as worn | No: 1410 mm | Only in a bay with a taller level | Floor, or low in a tall bay | Taller than any tray, and a rack bay can be made taller by moving beams. Fractures jolt the rack, so the floor is simpler. | [PR 318 README L2871](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2871); [PR 318 README L2895](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2895); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md) |
| **Instron 68FM-100 floor universal tester** | 1140 × 786 × 2287 mm, 799-861 kg; three phase 208/240/400 V preferred, up to 4.2 kVA | None | Instron: "fortified against shock and vibration" (a durability claim) | Yearly verification | No | No: 2.3 m tall | Floor | Too tall and heavy for either. | [Instron 6800 floor models](https://www.instron.com/wp-content/uploads/2024/06/6800-Series-Floor-Model-Universal-Testing-Machines.pdf); [PR 318 README L2871](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2871) |
| **FANUC ROBOCUT α-C400iC wire EDM** | 2120 × 2540 × 1970 mm, about 2200 kg; 200 V three phase, about 13 kVA | Deionized dielectric water in a tank | Not published | Wire every 120 h of cutting, resin every 200 h, weekly cleaning | No | No | Floor | Far beyond both, and touched every few days. | [PR 318 README L2875](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2875); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [FANUC America](https://www.fanucamerica.com/products/robocut/robocut-a-c400ic) |
| **Inert PureLab HE 2GB glovebox** | 2000 × 1067 × 1921 mm; weight not published; 20 A at 100-120 V | A 17 m³/h rotary-vane pump; working and regeneration gases | Not sensitive | Gloves and O-rings weekly; pump oil twice a year | No | No | Floor | Wider and taller than either, and people work its gloves. | [Inert datasheet](https://www.inertcorp.com/files/4015/1682/2106/Inert_PureLab_DataSheet_2018.pdf); [PR 318 README L2877](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2877); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Agilent 7850 ICP-MS station (PR 318's, with its acids in a fume hood)** | 730 × 600 × 595 mm, 100 kg; 200-240 V, 30 A single phase (search extract); chiller 2.9 kW | Argon about 20 L/min, a chiller, an exhaust duct; acids | Not published | Argon dewar every 2-3 weeks; cones and tubing by use | By size, yes; by services, no. Sterling: "very risky to put high-hazard chemicals on a tray" | Yes for the instrument, with argon, exhaust and chilled water piped; the acids stay in the floor hood | Low (level 0) beside the hood, or floor | Its services are exactly what a fixed position can take and a tray can't. The digestion and the acids stay on the floor. | [PR 318 icpms.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/icpms.md); [Agilent 5900 user guide (services)](https://icp-oes.help.agilent.com/en/Manuals/Agilent_5800-5900_UG_EN.pdf) |
| **Labconco 4 ft fume hood** | 1219 × 958 × 2581 mm with its cabinet, about 260 kg | Ducted exhaust | Not sensitive | Daily use by people; yearly face-velocity certification | No | No | Floor | Built into the room. | [PR 318 instruments_r7.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/instruments_r7.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **Sieving cell: a sieve shaker and an ultrasonic IPA bath (PR 318)** | 100-240 V single phase | IPA for the bath; powder | A strong source | Weekly IPA change; sieves by use | No (PR 318 put it on the floor) | By size, perhaps | Floor (powder room) | Open powder, a solvent bath and a shaker: everything the rack shouldn't carry. | [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
<!-- /table:floor318 -->

### 4.3 The digital alloy lab

The atomizer, its collection cup, desktop laser powder-bed fusion (LPBF), and the lab-scale rows of
[digital-alloy-lab PR 321](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/321)'s advanced-manufacturing
list.

<!-- table:dal -->
| Instrument | Size, weight, power | Utilities and heat | Vibration sensitivity | Touched by a person | Fits the VLM? | Fits a fixed shelf? | Best level | Why | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **AMAZEMET rePOWDER ultrasonic atomizer** | Size and weight not published ("depend on the system's configuration"); 400 V three phase and 230 V, 32 A plugs, up to about 60 A | Argon about 10 L/min, O2 under 50 ppm; vacuum; cooling | Its sonotrode runs at 20, 40 or 60 kHz; nothing published on what reaches the frame or floor | Every run: the crucible (about 13 h a week); weekly cleaning | No | No | Floor | Powder, three-phase power, argon and a person every run. | [AMAZEMET rePOWDER](https://amazemet.com/repowder); [AMAZEMET FAQ](https://amazemet.com/faq/); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
| **Blue Power / Indutherm AUG 3000 gas atomizer (PR 321's small atomizer)** | Size and weight not published; generator 30 kW | Inert gas for melting and atomizing; water-cooled spray tower and cyclone | Not published | A person every run | No: 30 kW is far beyond the coupling | Size not published | Floor (powder room) | Molten metal, fine powder and 30 kW, whatever its size. | [Blue Power brochure, Nürnberg Messe copy](https://images.nuernbergmesse.de/files/2e3b6b49-8ba5-8ede-3e2a-82bec7773122.pdf); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
| **The atomizer's collection cup (DAL PR 302's lab-built 316L pot)** | A pot on a 3 in tri-clamp under the cone; 816 g of shot in the run that cracked the glass cup | None; two clamp-on thermocouples | Not sensitive | Off every run, capped and carried away | Once cool and capped, yes (a closed can) | Once cool and capped, yes (a closed can) | Floor while hot; then any level, closed | The safety review lets closed metal cans ride on pallets; open or hot, it stays with the atomizer. | [DAL PR 302](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/302); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
| **The lab's own desktop LPBF printer (DAL issue 260, being designed)** | Not settled | Inert gas; powder | Not known | Powder in and out every build | Unknown | Unknown by size | Floor (powder room) | Whatever its size, it handles open powder. | [DAL issue 260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260); [DAL PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
| **Desktop LPBF on the market: Mastrex MX100, Lasefinity FusionX, Kings DiMetal-100, Sharebot MetalONE, One Click Metal MPRINT** | MX100 560 × 560 × 800 mm, 125 kg, 120 V; FusionX 600 × 650 × 860 mm, 120 kg; DiMetal-100 about 1000 mm tall, 140 kg; MetalONE 1050 × 600 × 1500 mm, about 315 kg; MPRINT 1100 × 800 × 1900 mm, 440 kg, 230 V | N2 or Ar; filters; MetalONE's bigger lasers need a chiller | Not published by any of them | Powder in and out every build; filters | No: all taller than 727.5 mm | MX100 and FusionX by size; the rest too tall | Floor (powder room) | Several would fit a level that a tray can't, but open powder keeps them on the floor. | [Tech-Labs MX100](https://www.tech-labs.com/products/mastrex-mx-100-metal-3d-printer); [Lasefinity](https://lasefinity.com/fusionx); [All3DP on the DiMetal-100](https://all3dp.com/4/kings-3ds-140-kg-dimetal-100-proves-desktop-sized-isnt-always-desktop-friendly/); [Sharebot flyer](https://multistation.com/voy_content/uploads/sites/4/2023/08/flyer_metalone.pdf); [One Click Metal](https://oneclickmetal.com/technical-specifications/); [PR 318 README L3001](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L3001) |
| **Aconity MIDI LPBF** | 2450 × 1500 × 2320 mm, 1450 kg without powder; 400 V three phase, 32 A | Ar or N2 at 6 bar; compressed air 6 bar | Not published | Weekly chamber and window; recoater blade every 40 prints | No | No | Floor | Far beyond both. | [Aconity](https://aconity3d.com/products/aconity-midi/); [PR 318 voltage.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/voltage.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json) |
| **InssTek MX-Lab powder DED** | 680 × 684 × 835 mm, 250 kg without its base; 220 V single phase, 15 (20) A | Gas and chiller not published; powder feeders | Not published | Monthly nozzle, window, feeders | No: 835 mm (only an estimated taller opening) | By size and weight, yes | Floor (powder room) | Fits a level, not a tray, but it blows powder. | [PR 318 instruments_lab.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/instruments_lab.md); [PR 318 upkeep model](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json); [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
| **Meltio M450 wire DED (now redirected to the M600)** | 560 × 600 × 1400 mm, 250 kg; 208/230 V single phase or 400 V three phase, 2-5 kW peak | Chiller included; argon | Not published | Monthly | No: 1400 mm | Only in a tall bay | Floor, or low in a tall bay | Wire, not powder, so the powder rule doesn't bar it; its height and argon make the floor simpler. | [Meltio M450 specs (archived)](https://web.archive.org/web/20240406021413id_/https://meltio3d.com/wp-content/uploads/2023/07/Meltio-M450-Technical-specifications_.pdf); [PR 318 README L3007](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L3007) |
| **Arc melters: Edmund Bühler MAM-1, AM 500; Arcast Arc 200** | MAM-1 430 × 650 × 780 mm, 230 V; AM 500's generator 400 V three phase, up to 800 A; Arc 200 208-240 V, 20 kVA | Cooling water (Arc 200: 12 L/min at 5 bar), argon, vacuum pumps | Not published | A person every melt | No: 780 mm and up, water | MAM-1 by size | Floor | Hot work with a person at it, water, argon and big currents. | [Edmund Bühler MAM-1](https://www.edmund-buehler.de/en/materials-science/arc-melting/compact-arc-melter-mam-1); [AM 500](https://www.edmund-buehler.de/en/materials-science/arc-melting/arc-melter-am-500); [Arcast Arc 200](https://www.arcastinc.com/arc200_arc_melter.html) |
| **Indutherm VTC 200 vacuum tilt caster** | Size not published; 15 kW, 3 × 400 V | Optional chiller and vacuum pump | It makes vibration: an "advanced sweep mode vibration system" shakes the flask | A person every cast | No | No | Floor | Molten metal, three phase, and a built-in shaker. | [Indutherm](https://www.indutherm.de/en/VTC-200-V-TI/VTC200VTI) |
| **Bench rolling mill (Durston DRM C130 as an example)** | 500 × 390 × 540 mm, 130 kg; 1.1 kW, 110 V | None | Not published ("near-silent") | A person every pass | No: people work it | By size | Floor | Hand-fed, with large forces into its stand. | [Otto Frei](https://ottofrei.com/products/durston-power-mill-drm-c130-single-sided-combination-flat-wire) |
| **Carver 4386 heated bench press (12 t)** | 483 × 406 × 1041 mm, 118 kg; 115 V, 12.18 A | Optional platen cooling water | Not published | A person every pressing | No: 1041 mm | Only in a tall bay | Floor | Hand-loaded; Carver "strongly recommends the use of a safety shield". | [Carver](https://www.carverpress.com/products/benchtop-manual/heated/4386) |
| **Hielscher UIP1000hdT ultrasonic processor (cavitation erosion)** | Size not published; 1000 W at 20 kHz; 115 V 16 A or 230 V 8 A | "no forced cooling, such as compressed air or water is needed"; a liquid bath | Not published | Per test | Small enough; an open bath on a moving tray is the problem | Yes | Low (level 0) | An open liquid test that runs for hours: still and low. | [Hielscher](https://www.hielscher.com/i1000_p.htm) |
| **Q-Lab Q-FOG CRH cyclic corrosion cabinet** | 3280-3650 × 1070-1250 × 1260-1310 mm, 333-378 kg plus up to 544 kg of specimens; 230 V 32 A, or three phase | Deionized water, a 32 mm drain, a vent, compressed air | Not published | Specimens in and out; salt solution | No | No | Floor | Far too big, wet and plumbed. | [Q-Lab specifications](https://www.q-lab.com/sites/default/files/Specification_Bulletins/LF-8110_Q-FOG_Specifications.pdf) |
| **Foerster SIGMATEST 2.070 conductivity meter** | 211 × 102 × 40 mm, 0.62 kg; battery | None | Not sensitive | Handheld | Yes, in storage | Yes, in storage | Any (stored) | A handheld tool: store it anywhere a person or the arm can fetch it. | [Foerster](https://www.foerstergroup.com/FOERSTER/downloads/product/sigmatest/FOERSTER_FLY_SIGMATEST_2070_EN.pdf) |
| **Tinius Olsen IT406 Charpy tester (406 J, 300 ft-lbf)** | 2108 × 508 × 1854 mm, 736 kg | None | Its accuracy holds only "When the system is installed and levelled"; a 27 kg pendulum makes the shock | A person every test, unless automated | No | No | Floor | Tall, heavy and an impact machine. | [Tinius Olsen](https://www.tiniusolsen.com/wp-content/uploads/2021/08/Metal-Impact-Brochure-A4-email.pdf) |
| **Heavy processing: Quintus QIH 15L HIP, FCT HP D 25 SPS, Gleeble 3800, Struers Xmatic** | QIH 15L 3580 kg; HP D 25 60 kW (search extract); Xmatic 2420 × 750 mm footprint; Gleeble not published | Argon at up to 30,000 psi (HIP); vacuum; water cooling | Not published | Every run | No | No | Floor | Pressure vessels, tonnes and production-line footprints. | [Quintus datasheet](https://hasmak.com.tr/yeni/tozmetalurji/tozpdf/Mini-HIPper-Press-Datasheet.pdf); [Struers Xmatic](https://www.struers.com/Products/Grinding-and-Polishing/Grinding-and-polishing-equipment/Xmatic); [Gleeble 3800](https://www.gleeble.com/products/gleeble-3000-series/gleeble-3800) |
| **NETZSCH LFA 467 HT laser flash** | Size, weight and power not in the spec sheet | External chiller; a turbo-pumped vacuum; purge gas; an InSb detector with an optional refill device | Not published | Detector refills unless automated | Not known | Not known by size; its services suit a fixed position | Low (level 0), if it fits | A chiller, vacuum and gas favour fixed lines; size unknown. | [NETZSCH spec sheet](https://analyzing-testing.netzsch.com/_Resources/Persistent/f/9/0/2/f902a7aebecc31191c0f0d9d2ba6d9cb9f9d0e7b/Technical_Specifications_en_LFA_467_Hyperflash_LFA_467_HT_Hyperflash.pdf) |
<!-- /table:dal -->

PR 321's list has 79 rows, from gram-scale discovery to production plants. Here is where each went:

| PR 321 rows | What they are | Here |
| --- | --- | --- |
| E001-E003, E006, E024, E025, E029, E031, E041, E045, E053, E057, E062, E063, E071, E073, E076, E078 | lab-scale equipment | in the tables (E073, the PLX, in 4.1) |
| E014, E015, E035, E037, E038, E049, E054, E064, E075 | sand printers, a full-size LPBF, cold spray, a WAAM cell, a sheet tester, a mill simulator, a high-rate frame, a robot-fed tensile cell | floor; too big for either, not looked up further |
| E017-E020, E023, E028, E032, E036, E044 | production plant | off-site |
| E004, E005, E010-E013, E016, E022, E026, E027, E030, E033, E039, E040, E042, E043, E046-E048, E050-E052, E056, E058, E059, E066-E070, E077 | services, facilities elsewhere (BYU's own included), or publications | not equipment for this lab |
| E007-E009, E021, E034, E055, E060, E061, E065, E072, E074, E079 | crucible furnace and molds, spark OES, press and sinter, a quench dilatometer, immersion and corrosion baths, test fixtures, tribometers, robotic serial sectioning | **not researched here**; no figures |

### 4.4 Precision metrology a lab like this would want

<!-- table:metrology -->
| Instrument | Size, weight, power | Utilities and heat | Vibration sensitivity | Touched by a person | Fits the VLM? | Fits a fixed shelf? | Best level | Why | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **AFM: Park NX10 in its acoustic enclosure** | Enclosure with granite table 700 × 830 × 1303 mm, 300 kg; 1000 VA | None stated | "Floor Vibration Level VCD (6.25 µm/sec)"; enclosure and active isolation recommended | Tips and samples by hand, per session | No: 1303 mm; and "Do not move the acoustic enclosure with the NX10 main system inside it" | No: taller than a level | Floor (quiet room) | VC-D, isolation and a person per session: the floor, away from the truck. | [Park NX10 manual](https://www.parksystems.com/content/dam/parksystems/product/manual/nx10/NX10UsersManualv2.3.2.pdf); [VC curves (Newport)](https://www.newport.com/t/environmental-vibration-criteria) |
| **AFM: Bruker Dimension Icon** | Microscope 594 × 638 × 406 mm, 125 kg; about 590 kg with its hood and table; 600 W | Clean dry air or N2 at 5.5 bar for the air table | "should not exceed vibration criteria D (VC-D)"; "A vibration isolation table (AVH-1000 or VT-1000) is required" | Per session | No: 590 kg with the hood | No: about 1.2 m on its table | Floor (quiet room) | Same as the Park. | [Bruker facilities guide, KTH copy](https://www.nanophys.kth.se/nanolab/afm/icon/bruker-help/Content/Maintenance%20Guide/Facilities/) |
| **Small AFMs: Nanosurf CoreAFM, NaioAFM** | CoreAFM 350 × 395 × 242 mm, 30.5 kg, 50 W; NaioAFM 204 × 204 × 160 mm, 6.5 kg | None | Not published. Built-in isolation; Nanosurf: "glitches can still occur when distortions are too severe" | Tips per session | By size, yes; moving one between scans isn't how they're used | Yes | Low (level 0) on a sub-hertz platform, or floor | Small enough for either; still sensitive enough that a quiet floor is safer. | [Nanosurf CoreAFM brochure](https://apellaser.ro/wp-content/uploads/2023/12/Brosura-CoreAFM.pdf); [NaioAFM brochure](https://www.messe.de/apollo/hannover_messe_2019/obs/Binary/A905696/888761_01546198_original.pdf) |
| **White-light interferometer: Zygo NewView 9000** | Benchtop 640 × 560 × 750 mm, 91 kg; on its stand 1510 mm tall, 229 kg; 100-240 V, power not published | Dry air at 4.1-5.5 bar for the table | "VC-C or better"; isolation "Included and required" | Per session | No: about 750 mm benchtop | Benchtop, by size | Floor (quiet room) | VC-C with a required isolator; its air table's few-hertz mode would sit on the rack's sway. | [Zygo specs](https://www.lambdaphoto.co.uk/pdfs/Zygo/LAMBDA_NewView9000Specs.pdf) |
| **Laser confocal: Keyence VK-X3000** | Head 13 kg, base 17 kg, controller 3 kg; 150 VA | None | "1.5×10⁻³ m/s² or less"; table "VC-B (when white light interference is in use, VC-E is recommended)" | Per session | By size, yes; Keyence wants the revolver and stage locked to move it | Yes | Floor, or level 0 on a sub-hertz platform | VC-B to VC-E: the floor first. | [Keyence VK-X3000 manual](https://protowiki.oasis.ucsb.edu/images/9/9c/User%E2%80%99s_Manual_VK-X3000.pdf) |
| **Stylus profiler: KLA P-7** | 570 × 670 × 430 mm, 80 kg; 430 VA | Vacuum, 500 mm Hg at 27 L/min | "Floor Vibration ≤ 250 µ-inch/sec, 1 to 100 Hz" (6.35 µm/s) | Per session | By size, yes | Yes | Floor, or level 0 on a sub-hertz platform | Near VC-D: the floor first. | [KLA P-7 brochure](https://daytam.atauni.edu.tr/wp-content/uploads/2021/02/brosur-profilometre.pdf) |
| **Microbalances: Mettler Toledo XPR micro, Sartorius Cubis micro** | Cubis micro: two modules, about 6.4 kg, 30 W; XPR: 12 V DC, 2.25 A | None | VC-A; Sartorius: "No vibrations", "No 'heavy traffic' areas (personnel)" | Daily checks | Yes by size, but Mettler wants 24 h to acclimatize, 4 h to warm up and a re-level after any move | Yes | Floor or level 0, on a sub-hertz platform | Clearly better fixed than moved; the rack's sway is the open question. | [Mettler XPR manual](https://www.mt.com/dam/P5/labtec/04_Micro_And_Ultra_Micro_Balances/03_Documentations/06_Guides/UM_XPR_Microbalances_en.pdf); [Sartorius Cubis manual](https://cdn.shopify.com/s/files/1/0489/6990/8374/files/MCE3.6PM-S00_Manual.pdf); [VC curves (Newport)](https://www.newport.com/t/environmental-vibration-criteria) |
<!-- /table:metrology -->

### 4.5 Other things a lab like this would want

<!-- table:others -->
| Instrument | Size, weight, power | Utilities and heat | Vibration sensitivity | Touched by a person | Fits the VLM? | Fits a fixed shelf? | Best level | Why | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Long, still incubations: settling, crystallization, curing, setting** | Small: plates, tubes, moulds, jars | Sometimes temperature control | High: "vibration can cause nucleation"; ASTM C31 bans transport until 8 h after final set (2.5) | Start and end only | Yes, on a tray of their own that is rarely called, or slowed to 10 % | Yes | Any level, closed; low if open | Clearly better fixed: hours to weeks of stillness, with the gantry fetching them when done. | [MIT X-ray facility](https://chemistry.mit.edu/facilities-and-centers/x-ray-diffraction-facility/growing-quality-crystals); [ASTM C31-19 (Caltrans copy)](https://dot.ca.gov/-/media/dot-media/programs/construction/documents/policies-procedures-publications/cpd/cpd20-2-attachment-3-astm-c31-c31m-19.pdf) |
| **Long electrochemical and immersion corrosion runs (cells, multichannel potentiostats)** | Benchtop | Electrolyte in, waste out | EIS "must be at a steady state throughout the time required" | Weekly liquids | Yes, on a tray of its own | Yes | Low (level 0) | Clearly better fixed for runs of hours or days; liquids keep them low. | [Gamry](https://www.gamry.com/application-notes/EIS/basics-of-electrochemical-impedance-spectroscopy/) |
| **Creep and stress-relaxation frames** | Usually tall floor frames; lever-arm models | Furnaces on some | ZwickRoell builds in "Vibration isolation through Sylomer damper" | Start and end; weeks between | No | No: tall, and a lever arm on a swaying rack | Floor | Weeks of dead load want the floor. | [ZwickRoell Kappa LA](https://www.zwickroell.com/-/media/files/sharepoint/vertriebsdoku_pi/88_952_kappa-la_pi_e.pdf) |
| **Utilities: chillers, vacuum pumps, N2 generator, gas cylinders and dewars** | e.g. Agilent G3292A chiller 368 × 702 × 576 mm, 85 kg, 2.9 kW; DS402 forepump 164 × 541 × 242 mm, 35 kg | They are the utilities | Pumps are sources: scroll pumps 4.5-7 mm/s at the inlet (search extracts) | Weekly to quarterly; cylinders swapped | No | Pumps and chillers by size; cylinders no | Floor, piped up to their users | This is what fixed shelving makes possible: services on the floor, hard-piped to fixed positions, with the vibration left on the slab. | [Agilent IDP-3](https://agilent.com/cs/library/datasheets/public/IDP-3_5991-7601EN_DataSheet_LR.pdf); [PR 318 icpms.md](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/notes/icpms.md); [NIH 2013](https://orf.od.nih.gov/TechnicalResources/Documents/News%20to%20Use%20PDF%20Files/2013%20NTU/Facility%20Design%20Criteria%20for%20Electron%20Microscopes%20%20Part%20II%20%20ll%20April%202013%20News%20to%20Use%20508.pdf) |
| **Bulk consumables and spares: filament, gloves, pallets of closed powder cans** | Boxes and drums | None | Not sensitive | As restocked | Yes, densely | Yes | High (levels 2-7) | What pallet racking is built for: rarely touched, brought down by the truck. | [safety review 3.1](../safety/README.md#31-combustible-aluminium-powder) |
<!-- /table:others -->

## 5. Where the fixed shelf is clearly better, and clearly worse

**Clearly better on a fixed shelf:**
1. **The CubXL corrosion set-up** (level 0). Its potentiodynamic and EIS runs take hours, and EIS "must be at a steady
   state throughout" (Gamry). In PR #318 it shares tray A with the OT-2, so every OT-2 job moves a running cell.
2. **Long, still work of any kind**: settling, crystallization, curing and setting, immersion and cavitation tests,
   long electrochemistry (level 0 if open, any level if closed). ASTM C31 forbids moving setting cement until 8 h
   after final set.
3. **The SEM** (level 0, or the floor). Its turbo never rides a moving tray, and Hitachi wants neither casters nor
   relocation by the user.
4. **Balances** (level 0 on a sub-hertz platform, or the floor). After every move they must be re-levelled,
   re-adjusted and re-warmed; Mettler asks for 24 h to acclimatize a microbalance.
5. **Instruments that want plumbing.** The S2 PUMA gets piped helium in place of a cylinder swap every 120 h. The
   PX500 gets water and a drain in place of weekly tank swaps. The MX400 gets LECO's facility water and drain. An
   ICP-MS gets argon, exhaust and chilled water, with its acids kept in the floor hood.
6. **Heat.** The NAT furnace's 2.8 kW goes to the room, not into a closed unit that needs Kardex's say-so.
7. **Too tall or too deep for a tray, small enough for a level.** This covers the zwickiLine TN standing upright, the
   Instron 68SC-2 in a taller bay, and the stencil printer facing front. The Form 4 and the Carvera open in place.

**Clearly worse on a fixed shelf:**
1. **Passive stores**: sample and powder jars, lots, consumables. The VLM sets each slot to its load in 25 mm steps
   and brings every tray to a person at 833 mm. A 1.0 m level holding 150 mm of jars wastes most of its height, and
   restocking anything above level 0 takes the truck.
2. **Anything touched weekly that can't get a level-0 position.** On the VLM every tray comes to the person. On the
   rack only level 0 is workable from the floor, and it is scarce: 6 bay levels a lab. By this table's best levels,
   PR #318's hands-on trays want 5-8 of them (*ours*):
   - level 0: A, C, F, G and M's CNC;
   - level 0 unless they go to the floor: D, E and L;
   - level 0 or 1: H and K's microscope.

   Powder trays B and I go to the floor.
3. **Vibration sources next to sensitive neighbours.** Printers, the CNC, tensile fractures and pumps all shake one
   shared structure on a rack. In the VLM each sits on its own tray, and a stored tray read below the meter's floor
   while another moved. On a rack, give sources bays of their own and keep metrology away from them.

**Neither: the most sensitive metrology.** VC-C to VC-E tools (AFMs, white-light interferometers, stylus profilers)
are no better on a rack than on a tray. The rack sways at 1-3.5 Hz, which is where air isolators amplify, and the
tray moves. They go on the floor of a quiet room in both designs.

## 6. A hybrid

Put each instrument where its own limits are met:
- **Shuttles for storage**, and for closed, short instruments that a person rarely touches and the arm serves at the
  opening. The MiniFlex, with 5.5 mm to spare, is one. A Shuttle that carries only passive stores needs no docking
  coupling and no UPS on each tray (*ours*), which drops several of the VLM-only safety items.
- **Fixed positions at working height for what shouldn't move or needs plumbing:**
  - the OT-2 and the CubXL, the SEM, the balance, the polisher, the mounting press, the furnace, the printers, and
    the XRF with piped helium;
  - one level is enough for today's lab;
  - a second tier for closed, rarely touched instruments would top out about 2.9 m up (*ours*: level 1's deck at
    1.87 m plus 1.0 m of goods). That is under the fire code's 12 ft line, though over the 6 ft the official may
    apply to Group A plastics ([safety review 3.5](../safety/README.md#35-fire-protection-tall-open-racks-against-enclosed-vlms));
  - the flat lab's mobile manipulators (PR #410) serve them, or a short gantry over one row.
- **The floor, in rooms of their own:**
  - a powder room: the doser and press, the Mastersizer, the SnowPods, sieving, the atomizer, any LPBF or DED;
  - a quiet room: AFMs, the interferometer, the profiler, microbalances, the SEM at high magnification;
  - the hood bay: the ICP-MS's acids and the corrosion baths;
  - the heavy machines: the Instron 68FM-100, the wire EDM, the floor glovebox, the Aconity.

This drops most of what made the fixed racks hard: the 45 ft building, the truck, the gantries, the high-piled
storage question, the work at height and the second person on the floor.

## 7. Does this change the PR's conclusions?

The numbers stand. This changes what they mean.

- **The campaign's gain comes from fixing the instruments, not from height.** The fixed layouts serve 99.9 % of
  outside jobs in 2.3-2.5 h, against 93.8 % in 8.3 h for the VLM, because "pallets never move, so they no longer wait
  for each other" ([campaign](../bench/campaign/README.md)). Benches did the same: 99.9 % in 2.4 h. The instruments
  this table finds better fixed are better at any fixed position, high or low.
- **The height pays mostly for storage, which the VLM does better.** The campaign uses 16 of a lab's 48 bay levels,
  all on levels 0-2, and the hands-on instruments roughly fill level 0 (section 5). What suits levels 2-7 is storage
  and closed, rarely touched instruments. A Shuttle packs those more densely and brings them to a person. Yet the
  height is what needs the 45 ft building, the truck, the gantries (31-43 % of capital) and the safety staff time
  ([price](../bench/price/README.md)).
- **So the price and safety conclusions hold, and they suggest a fourth option:** the hybrid in section 6, built from
  the PR's own pieces. It isn't priced or simulated here. The price model already has its lines: a Shuttle at $210k
  mid, and PR #410's flat lab at $0.35M capital for today's 43 instruments.
- **There is one mismatch inside the PR.** The campaign replay puts the doser (tray B) on level 0, the SnowPods
  (tray I) on level 1 and the particle sizer (tray E) on level 2. The safety review puts open powder on the floor in
  a room of its own. Under that rule, those stations leave the gantry's reach, and their samples have to reach the
  floor by another robot or by a person. The replay doesn't model that. Re-running it was out of scope.

## 8. What we couldn't find

- **Motion.** No VLM maker publishes acceleration or jerk, and nobody says how much gentler Kardex's 10 % speed is.
- **Vibration where it matters:**
  - a pallet rack with a man-up truck, a gantry or busy neighbours on it;
  - any modal figure for an 11.6 m selective rack;
  - a stored VLM tray below 0.5 mm/s;
  - whether level 0 meets VC-A.
- **Instrument figures:**
  - the CubXL's size and weight (Ursa publishes none);
  - the PLX-Benchtop's and the iMicro's sizes (PR #318 scaled them from photos);
  - the rePOWDER's size and weight;
  - the AUG 3000's size and supply;
  - LECO's own PX500 dimensions (only a reseller's);
  - the NETZSCH LFA 467's size and power;
  - the tray glovebox, which is PR #318's estimate.
- **Vibration tolerance for most instruments.** Every "not published" in the table, among them the TM4000, the
  MiniFlex, the S2 PUMA, the VHX, the HM-220, the zwickiLine, the Mastersizer, the iMicro and the PLX. Whether the
  TM4000's running turbo tolerates the lift's accelerations is still "a question for Hitachi" (PR #318).
- **Left out on purpose.** Bruker's DektakXT and KLA's D-series site specs, whose copies are marked confidential.
- **Not researched.** PR 321's rows E007-E009, E021, E034, E055, E060, E061, E065, E072, E074 and E079 (section 4.3).

**Noticed in passing: level 7 may be out of the truck's reach.** Crown lists a lift height of 402 in (10,210 mm)
for the SP 1510 with the 171 in mast the concept uses
([spec sheet](https://www.crown.com/content/dam/crown/pdfs/en-us/specifications/SP-1500-Spec-Sheet-EN-US.pdf)).
Level 7's beams are at 10.13 m ([`geom.py`](../geom.py): 0.33 m plus seven 1.40 m pitches), so the fork tops rise
only 80 mm above them (*ours*). A pallet hangs below its fork tops, and Interlake asks 4-6 in of loading clearance.
Whether a pallet can be set on level 7 is a question for Crown. The PR uses the 408 in operator stand height, which
is a different figure.
