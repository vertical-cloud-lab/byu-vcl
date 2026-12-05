# Which equipment could go on fixed shelves (issue 505)

2026-12-05. For [issue 505](https://github.com/vertical-cloud-lab/byu-vcl/issues/505). Sterling asked: what equipment
could go on fixed shelving, and especially what wouldn't work in the vertical lift module (VLM) but could on a fixed
shelf, judged on vibration and disturbance of samples, size and weight, power and utilities, access and hazards.

This is a brainstorm and research note, not a design. It compares one position on the fixed racks in
[`../README.md`](../README.md) (a 48 × 48 in pallet on a beam level, placed by a man-up order picker, served by a
ceiling gantry) with one tray in PR #318's Kardex Shuttle XP 500. It changes no benchmark.

- [`equipment.tsv`](equipment.tsv) is the table, one row per instrument, with its sources (in progress).
- [`render_table.py`](render_table.py) writes the table below from the TSV.
- [`vlm_vibration.py`](vlm_vibration.py) summarizes the only measured VLM tray vibration we have (section 2.1).

*Ours* marks our own arithmetic. "Not published" or "not found" means we looked and found no number; we have not
guessed one.

## 1. A tray and a pallet position, side by side

| | Kardex Shuttle XP 500 tray (PR #318) | Fixed pallet position (this PR's racks) |
| --- | --- | --- |
| Footprint | 2450 × 864 mm tray (2.12 m²); inside 2426 × 840 mm ([PR #318 README L2947](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/README.md?plain=1#L2947)) | 48 × 48 in pallet, 1219 × 1219 mm (1.49 m²); two per 120 in beam level ([`geom.py`](../geom.py)) |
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
