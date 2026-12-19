# What the #318 lab needs from a building, added up

Sterling asked on [PR #344](https://github.com/vertical-cloud-lab/byu-vcl/pull/344) (2026-11-17) for totals of the lab
in the latest [PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318): power, water and other liquids, inert
gas, and every other high-level need, floor area and ceiling height included. He then asked what those totals mean for
the sites in this folder.

**The lab** is PR #318 at [`61dbd78`](https://github.com/vertical-cloud-lab/byu-vcl/tree/61dbd78/vertical-lab)
(round 11, 2026-11-14). Every figure comes from #318's own files, linked at that commit, unless it says otherwise.
- #318 labels its figures *published* (read on the maker's page), *snippet* (seen only in a search result) or
  *estimate* (its own), and this page keeps those labels.
- **#318 often has no figure at all.** Where this page fills a gap, or does its own arithmetic, it says *ours*.
- **Two later changes are folded in (2026-12-01),** from PR #318's safety hand-off: the clear height follows round 14,
  which draws the Shuttles 9.15 m tall (§7, §9), and the safety equipment comes from PR #318's safety docs (round 17,
  [`vertical-lab/safety/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/66ca58e/vertical-lab/safety)). The
  rest is still round 11, apart from the powder: round 14 also doubled the jar store, from 753 jars to 1,506
  ([`vlm.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3b1c730/vertical-lab/vlm.py)), and the powder figures
  here count that since 2026-12-05 (§9).
- **Gage's analysis of Newmark's shortlist (2026-12-04) is checked against this page** in
  [§9](#newmarks-shortlist-checked-against-this-page). Its two extra atomizers, which #318 doesn't have, are added in
  [§2](#beyond-318-two-more-atomizers).
- **Nobody was contacted.**

## Short answer

Four versions of the lab. The second and third each add to the one before; ten a day adds PR #332's machines to the
second, not the third.

- **Round 11, as rendered:**
  - two Kardex Shuttle XP 500s holding 15 trays, 12 of them powered;
  - the floor machines;
  - two MiR250 + UR10e units.
- **With the scale-up:** adds round 8's EOS M 400-4 and Meltio robot cell. #318 draws them, captioned "for scaling up".
- **With three each:** adds round 10's plan, never rendered: a third Shuttle and five more instrument trays
  ([`notes/three_each.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/notes/three_each.md)).
- **Ten a day:** [PR #332](https://github.com/vertical-cloud-lab/byu-vcl/blob/cc31ddc/vertical-lab/notes/bottleneck.md)'s
  rung R11, on top of the scale-up. That means 3 rePowders, 4 Aconity MIDIs and five floor cells with 7 cobots, among others.

| Need | Round 11, as rendered | + EOS and Meltio cell | + three each | Ten a day (#332) |
|---|---|---|---|---|
| **Electrical, connected** (sum of ratings) | **about 117 kVA** | **about 186 kVA** | about 201 kVA | **about 318 kVA** |
| **Electrical, running** (typical draws, all at once) | about 45 kW | about 76 kW | about 80 kW | about 134 kW |
| **Building total, with cooling, fans, lights, offices** (ours) | about 150 kVA | about 235 kVA | about 250 kVA | about 400 kVA |
| **Service to ask for**, with 25 % margin (ours) | **about 230 A at 480 V** (520 A at 208 V) | **about 350 A at 480 V** | about 380 A at 480 V | **about 600 A at 480 V**; ask for 800 A. With a plasma atomizer and a lab-size induction atomizer, which #318 doesn't have, about 1,080 A (Gage's analysis), or 1,160 A with their cooling (ours, [§2](#beyond-318-two-more-atomizers)) |
| **Safety equipment** (PR #318's safety docs, 2026-12-01; the sum is ours) | about 25 kVA connected, 3 kW running: the emergency showers' 18 kW water heater, two sink heaters, the dock exhaust's fans, the lift's charger, detectors and alarms. About 40 A more at 480 V: **about 270 A** | about 390 A | about 420 A | about 640 A: **an 800 A allocation still covers it** |
| **400 V for the European machines** | a transformer of about 30 kVA (the rePowder); PR #318's electrical bay draws a 480-400Y/230 V unit of 112.5 kVA, beside a 480-208Y/120 V unit of 112.5 kVA for the Shuttles, the docks and the 208 V machines | about 110 kVA (rePowder, EOS, Meltio): the same 112.5 kVA unit | the same | about 150 kVA: a bigger 400 V transformer (ours) |
| **Heat to remove** (ours: the running load) | about 45 kW, 13 tons of cooling | about 76 kW, 22 tons | about 80 kW, 23 tons | about 134 kW, 38 tons |
| **Argon** (ours; #318 gives no consumption) | about 5 m³ a day: one cylinder every two days, so microbulk | about 5 m³ a day, plus the EOS's flooding (up to 15-20 m³/h while it fills; use per build not published) and the Meltio cell's own three 50 L bottles | the same | about 50 m³ a day: bulk, or a 1,500 L microbulk tank refilled every 3-4 weeks |
| **Nitrogen** | a 0.5-1.1 L/min generator for the tray docks; a dewar for a glovebox's first 2.4 m³ purge | the same | the same | the same, more docks |
| **Other gases** | helium for the XRF (one cylinder a year); forming gas for the glovebox purifier (half a 50 L cylinder a year) | the same | the same | the same, used more |
| **Compressed air** (ours) | about 10-15 CFM at 6-7 bar | about 25-30 CFM (the EOS takes 7 bar, 20 m³/h) | the same | about 40-60 CFM |
| **Process cooling water** (ours) | about 25-30 kW, all from packaged chillers beside the machines | about 35-40 kW | the same | about 100 kW: worth a central loop with an outdoor chiller |
| **Water and drains** | **tempered water for three plumbed shower and eyewash units** (Guardian G1902) and for the drench hoses on **two hand-wash sinks**, from a dedicated heater of about 120 gal at 140 °F (18 kW at 480 V); a 4 gal point-of-use heater at each sink's own tap, kept apart from the emergency water; **a floor drain under each shower and a drain at each sink**, trenched to the sanitary line; under 100 L a week of process water (polisher, quench, EDM top-up); no process drain | the same | the same | the same, more |
| **Solvents and liquids on site** | **about 15-20 gal of Class IB flammable liquid**, nearly all IPA, counting stock, what is in the machines (the Form Wash's 14.4 L bucket is most of that) and waste awaiting pickup; mL-scale electrolytes and HNO₃, pump and hydraulic oils, the EDM's deionised water. One control area holds it: 120 gal, 240 in cabinets | the same | the same | about 30-35 gal of flammable liquid (two sieve-wash modules, the machining cell's IPA) |
| **Exhaust** (ours, beyond the hood's 440 CFM) | about 2,000-4,000 CFM, with matching heated make-up air. Inside it: the tray docks' two systems, 377 CFM each, *powder* to a wet collector outside the powder room's wall (indoors only if listed for this dust) and *fume* to a roof fan; and a hydrogen pick-up at the roof's high point on spark-resistant fans | the same | the same | about 4,000-8,000 CFM |
| **Detection, alarms and exits** (PR #318's safety docs) | nine O₂ monitors (#318's eight, and one inside Shuttle 2 for tray M's helium), one of them moving with the gas bank into the plant room; hydrogen heads within 12 in of the roof deck, 5, 7 or 9 by building size (3,000, 6,000 or 10,000 ft²), or one fewer each (4, 6 or 8) if Inert, the glovebox's maker, confirms that its purifier takes a nitrogen-balance forming gas and that the regeneration vent can be ducted to the exhaust, and a ppm sensor in each Shuttle's top; two personnel exits, each with a pull station, an EPO station and an exit sign; horns and strobes in every room; battery drivers in about a third of the high-bay lights; a key box | the same (the 7 and 9 roof heads include one over the EOS) | the same | the same |
| **Lab floor** (machines and aisle, #318's own plan) | 2,371 ft² (18.8 × 10.3 m to the aisle's end) | 3,508 ft² (23.3 × 14.0 m) | about 3,900 ft² | about 7,500-9,500 ft² (ours; #332 says the plan has no room yet) |
| **Building, with support rooms** (ours) | **about 13,000 ft²** | **about 14,000-15,000 ft²** | about 15,000 ft² | **about 20,000-25,000 ft²** |
| **Clear height** | **about 31.5 ft, or 33 ft under ESFR**: since round 14 (2026-11-20) #318 draws 9.15 m (30 ft) Shuttles, with 18 in under the sprinkler deflectors (36 in for ESFR) and the cable tray and gas line round the units' backs at 4.15-4.3 m. #318 draws a 36 ft building. Round 11's 3.95 m Shuttles needed about 16-18 ft | the same; the EOS needs 3.3 m to install, and the Meltio cell is 3.0-3.16 m | the same | the same, unless the trays go into the 50 ft array (51-53 ft) |
| **Heaviest items** | wire EDM about 2.2-2.4 t, wanting at least 400 mm of concrete; a Shuttle with 15 loaded trays (its own mass not published) | EOS about 4.8-4.9 t; Meltio cell about 4 t | a third Shuttle | the same, more of them |
| **Doors** | a 9 × 10 ft dock door takes the biggest one-piece item (the EDM, 2.12 × 1.97 m); **two 36 in side-hinged personnel exits, one at each end of the main aisle**, since roll-up doors don't count as exits | **a grade-level door about 12 ft tall** for the Meltio cell (3.0 m) and the EOS (up to 2.49 × 2.63 m) | the same | the same |
| **Powder on site** | up to about 163 kg in the 1,506 jars when full, since round 14 doubled the store (81 kg in round 11's 753), plus about 164 kg made a year | plus EOS powder "by the 100 kg" | the same | about 8 times the jar traffic |
| **People** | one person on the weekday day shift (31 h a week) | the same | the same | 5-6 FTE, or 2.5-3 with crucible robots |
| **Network** | 26 Raspberry Pi 5 camera units on PoE, 10 Gbit to every dock, about 6 GB of data a day; about 50-100 Mbit/s up for the streams (ours) | the same | more cameras | about 67 GB a day |

**What it means for the sites ([§9](#9-what-the-totals-mean-for-the-sites)):**
- **Power was the wrong filter.** Ten a day needs about 600 A at 480 V, or about 640 A with PR #318's safety
  equipment, so every building in the list with a stated service has more than that, most of them two to six times.
  What matters is **how much of it the landlord gives our suite**: by floor area, a 20,000 ft² suite in Holbrook
  Bldg 5 would get about 320 A. Ask for an allocation of 800 A, plus room for a 400 V transformer. **800 A covers
  #318's lab, not the full plan:** a plasma atomizer and a lab-size induction atomizer, as Gage's analysis adds them,
  bring it to about 830-910 A, or 1,080-1,160 A at ten a day ([§2](#beyond-318-two-more-atomizers)). So ask for
  1,000-1,200 A where the building has it; Axia lists 2,400 A for its suite.
- **Height is a filter again for the lab as #318 now draws it.** Since round 14 (2026-11-20) its two Shuttles are
  9.15 m (30 ft) tall, which needs about 31.5 ft clear under ordinary sprinklers and 33 ft under ESFR. The 36 ft
  buildings take it, a 32 ft building only without ESFR, and anything lower only with shorter units and fewer trays.
  At round 11's 3.95 m it needed 16-18 ft, which every candidate has.
- **Area: about 13,000-15,000 ft² for #318's lab and 20,000-25,000 for ten a day,** less than the README's 20,000-40,000.
  The README is right that 20,000 ft² starts the lab, but 40,000 is only needed for an array or a second line.
- **What does decide between buildings:**
  - clear height, for the 9.15 m Shuttles (above);
  - a grade-level door for the EOS and the Meltio cell;
  - a slab we may cut, for the EDM's footing;
  - an outside wall for a powder room, since a full jar store passes the code's quantity limits for powder;
  - a pad for an argon tank;
  - zoning.

## 1. What is in the lab

From [`setup_lab.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/setup_lab.py) (`FLOOR_PLAN`,
`PASSIVE`) and [`out/tray_plan.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/out/tray_plan.json):

- **Two Kardex Shuttle XP 500s**, 3.95 m tall, holding **15 trays**:
  - **12 powered** (A-I, K-M), each with a UPS, a dock plate carrying power, Ethernet, compressed air, N₂ and chilled
    water, and stream cameras;
  - **3 passive since round 11** (J samples, N and O jars): no power, gas or cameras.
- **On the trays:**
  - the OT-2 and CubXL;
  - the multi-doser and vacuum press;
  - the H2D and A1 mini;
  - the SEM and XRD;
  - PIP, iMicro and Mastersizer;
  - polisher, furnace, mount press and quench;
  - two Form 4s, Form Wash and Cure;
  - the PCB line (reflow, stencil, LumenPnP);
  - two SnowPods;
  - the VHX and a tray glovebox;
  - the zwickiLine and HM-220;
  - the S2 PUMA, the Carvera and a ductless hood.
- **On the floor:**
  - the AMAZEMET rePowder and its chiller, and a sieving cell;
  - the Aconity MIDI;
  - the Inert PureLab HE glovebox;
  - the Instron 68FM-100 with a hot chamber, and a 68SC-2;
  - the InssTek MX-Lab DED;
  - the FANUC wire EDM;
  - a ducted fume hood;
  - a packaging bench;
  - two MiR chargers.
  - **The plant** (the N₂ generator, an air compressor and a ThermoFlex 900 chiller) stands in the 800 mm gap between
    the Shuttles.
  - **Argon** comes from a manifold of four cylinders, piped overhead to the glovebox, the rePowder, the Aconity and the
    DED. #318 calls this a "layout choice, not a design".
- **For scaling up** (round 8): the EOS M 400-4 and the Meltio robot cell, south of the rows.
- **Not in the latest #318:**
  - **The 50 ft array** (eight 15.15 m Shuttles): "not started", on an earlier side branch only. This folder's
    [height section](README.md#height) is about that array.
  - **The rail**, which was dropped for the mobile manipulators.

## 2. Electricity

Connected load is the sum of ratings. Running load uses typical draws where #318 or the maker gives them, and is
*ours* elsewhere. Neither is a diversified demand: an electrical engineer would size the service with code demand
factors.

| Item | Connected, kVA | Running, kW | Basis |
|---|---|---|---|
| Two Kardex Shuttle XP 500s | 17.2 | 2 | at most 8.6 kVA each (Kardex, [README](README.md#codes-that-decide-the-building)); 208 V three-phase ([`out/cabling.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/out/cabling.json)). Running: the lifts move now and then (*ours*) |
| Trays A-F | 7.0 | 2.3 | #318's own sum ([`out/services.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/out/services.json)): 7,015 W with everything on at its rating, 2,277 W with tray C printing and the furnace holding. Tray F alone is 3.65 kW, over its UPS |
| Trays G-M | 7.0 | 3 | #318 has ratings for 2.7 kW of it (the 1.5 kW reflow oven, the VHX's 430 VA, the tubes, lasers and spindles, the Pis). It never adds trays G-M up, and has no ratings for the Form 4s, Form Wash and Cure, SnowPods, LumenPnP, stencil printer, zwickiLine, HM-220, Carvera, tray glovebox or hood: 4 kW for those (*ours*) |
| AMAZEMET rePowder and its chiller | 29.5 | 12 | two 32 A plugs, 400 V three-phase and 230 V ([install call](../rePowder-BYU-Installation-Details.txt)); a 10 kW, 7 kHz coil ([`notes/alloy_atomize.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/notes/alloy_atomize.md)) |
| Aconity MIDI and its chiller | 17.5 | 8 | "208 V 3-phase 32 A (US option)", 11.5 kVA, and "a ~15 kW chiller" ([`lab_models/equipment.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/lab_models/equipment.py), no source); the chiller's input is not found, 6 kVA here (*ours*) |
| InssTek MX-Lab DED | 4.4 | 1 | 220 V, 15 (20) A; its base cabinet is not found |
| FANUC α-C400iC wire EDM | 13 | 6 | 13 kVA, 200 V three-phase (snippet); running *ours* |
| Instron 68FM-100 and its hot chamber | 7.2 | 3 | 4,200 VA three-phase for the frame ([Instron](https://www.instron.com/en/products/universal-testing-systems/6800-series/floor-models/), snippet); the 3119-608 chamber is not found, 3 kVA here (*ours*) |
| Instron 68SC-2 | 1.4 | 0.5 | 1,400 VA maximum (snippet) |
| Inert PureLab HE glovebox | 2 | 1 | not found (*ours*) |
| Two MiR chargers | 3.8 | 2 | 1.9 kW each (snippet). The UR10es run off the MiRs |
| N₂ generator, air compressor, ThermoFlex 900 | 5.5 | 3 | none rated in #318: 0.3, 3.7 and 1.5 kVA (*ours*) |
| Hood, sieve cell, packaging, network, lift table | 1.5 | 1 | *ours* |
| **Round 11, as rendered** | **117** | **45** | 91 kVA of it has a rating in #318 |
| EOS M 400-4 | 45 | 22 | 3 × 50 A, 45 kW maximum, 22 kW typical ([`notes/scaleup.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/notes/scaleup.md)) |
| Meltio robot cell | 20 | 7 | 400 V three-phase, 20 kW peak, 7 kW average |
| A bigger compressor for the EOS | 4 | 2 | *ours* |
| **+ EOS and Meltio cell** | **186** | **76** | |
| Shuttle 3, five trays, a roof fan, a third MiR charger | 15.3 | 4 | `three_each.md` option 1: 4,330 W of trays |
| **+ three each** | **201** | **80** | |
| Two more rePowders, three more MIDIs | 111.5 | 48 | as above |
| Seven cobots in five floor cells | 4.3 | 2.5 | 615 W maximum, 350 W typical each (UR10e) |
| A second furnace, CubXL, sieve-wash and hot frame, a third MiR unit | 12.2 | 6 | as above |
| A bigger compressor | 4 | 2 | *ours* |
| **Ten a day, on top of the scale-up** | **318** | **134** | not counting a bar-fed lathe for #332's 67 charge cups a day |
| Safety equipment, on top of any version (PR #318's safety docs, 2026-12-01) | 25 | 3 | the emergency showers' tempered-water heater, 18 kW at 480 V three-phase ([`point_of_use.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/notes/point_of_use.md)); a 1.44 kW, 4 gal heater at each of two hand-wash sinks ([`hand-wash-sinks.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/hand-wash-sinks.md)); the tray docks' 3 kW powder blower and 0.3 kW fume fan, which may already sit inside the fans below ([`exhausted-enclosures-combitac-exhaust.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md)); a 120 V, 20 A receptacle for the lift's charger ([`working-at-height.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/working-at-height.md)); detectors, alarms, the EPO and emergency-light drivers (*ours*) |

**The building adds its own loads** (*ours*):
- **Cooling for the running load:** at about 1.3 kW a ton, 17-50 kW.
- **Exhaust and make-up air fans:** 5-10 kW.
- **Lighting:** about 0.6 W/ft², 9-15 kW.
- **Offices and IT:** 5-10 kW.

That makes about 150, 235, 250 and 400 kVA for the four versions. With 25 % margin for the gaps and the continuous-load
rule, that is **about 230, 350, 380 and 600 A at 480 V**. The safety equipment adds about 25 kVA to each, about 40 A
with the margin: **about 270, 390, 420 and 640 A** (*ours*). An allocation of 800 A still covers ten a day.

**This replaces the README's "2,000-3,000 A at 480Y/277 V for ten a day".** That was a top-down guess of 0.8-1.5 MW of
process load, three to five times what the machines add up to. Even if every *ours* placeholder above were doubled, ten a
day would stay under 1,000 A.

**Voltages.**
- **400 V, from a 480-400 V transformer:**
  - the rePowder (PR #331's `lab_answers.md`: "the atomizer's 400 V needs a transformer");
  - the EOS;
  - the Meltio cell.
  - That is about 30 kVA for round 11 alone, about 110 kVA with the EOS and the Meltio cell, and about 150 kVA for ten a day.
- **208 V three-phase:**
  - the Shuttles;
  - the Aconity's US option;
  - the EDM;
  - the Instrons;
  - the tray docks, at 208Y/120 V with a 30 A breaker and 5 kVA continuous each.
- **#318 notes** that the wire EDM is the biggest single load, and that with the Shuttles, the rePowder and the trays
  "the line needs a three-phase panel of its own" ([`notes/services.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/61dbd78/vertical-lab/notes/services.md)).

**Where the transformers and panels go** (PR #318's
[`electrical-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/electrical-safety.md),
a layout, *ours* there):
- **An electrical bay behind the Shuttles,** in place of rack N's bays 5 and 6, facing south. PR #318's round 18 prices
  it at about $60,200 ($46,800-73,700) installed, as fit-out outside its safety totals
  ([`utilities.md` §4](utilities.md#4-rough-costs-and-lead-times-for-what-wed-build)):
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

**Standby power** (*ours*):
- **Each powered tray has its own UPS:** an Eaton 5PX1500, about 1,350 W. That makes every tray a two-source load:
  locking off its dock leaves its outlets live, so each tray gets a padlockable switch of its own and a label saying
  it has its own battery (PR #318's [`lockout-tagout.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/lockout-tagout.md), P1 and P8).
- **A building generator of about 30-60 kW** would cover:
  - the exhaust of a hazardous-materials room, which code requires on standby;
  - the high exhaust once a hydrogen alarm trips ([`hydrogen-detection.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/3b1c730/vertical-lab/safety/hydrogen-detection.md));
  - the oxygen, hydrogen and gas alarms;
  - the network and the stream cameras, so someone remote can see the room;
  - parking the robots safely.
  - That is well under the "tens to a few hundred kW" in [`utilities.md`](utilities.md).
- **Exit signs and emergency lights run on their own batteries,** not on the generator. Generator-fed egress lighting
  would be an NEC Article 700 system with its own transfer switch
  ([`egress-and-emergency-info.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/egress-and-emergency-info.md)).
- **Lockout goes downstream of the transfer switch,** or on both sources, and every panel is labelled with each source
  that feeds it ([`lockout-tagout.md` §2.6](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/lockout-tagout.md)).

### Beyond #318: two more atomizers

Gage's analysis of Newmark's shortlist (2026-12-04, on
[PR #344](https://github.com/vertical-cloud-lab/byu-vcl/pull/344#issuecomment-7444132027)) points out that **this page's
800 A is for #318's lab only.** #318 has no plasma atomizer, and its only induction atomizer is the rePowder. The
analysis adds two:
- **The machines:** a plasma atomizer of about 140 kVA and a lab-size induction atomizer of about 150 kVA, "from the
  earlier power estimate".
- **The arithmetic:** 290 kVA with 25 % margin is 362 kVA, about 440 A at 480 V.
- **The totals:** about 830 A for #318's lab with the EOS and the Meltio cell, and about 1,080 A at ten a day.

**Checked against this page:**
- **The arithmetic holds.** 362 kVA at 480 V three-phase is 436 A. Added to this page's 390 A and 640 A, which already
  count the safety equipment, it gives 826 A and 1,076 A.
- **One label is off.** The analysis's table gives "270 A (318 lab) to 640 A (ten a day), plus safety gear", but
  those figures already include the safety equipment's 40 A.
- **The two machines are placeholders.** Neither the models nor the 140 and 150 kVA are in #318, #332 or this folder;
  they come from an estimate outside the repo. So they stand like this page's *ours* figures until the machines are
  chosen.
- **Their cooling isn't in the 440 A** (*ours*). This page adds the chillers for the running load at about 1.3 kW a
  ton (above), and both machines put most of their power into cooling water. At half their rating on average, that is
  about 145 kW, 41 tons and 54 kW of chillers, about 80 A more with the margin: **about 910 A and 1,160 A.** At 30-70
  % of their rating the extra is 50-110 A.
- **Diversity could cut it back.** A torch and a melter seldom both run flat out, and an engineer's demand factors
  would show it. The 25 % margin is the continuous-load rule, kept here as elsewhere on this page.

**So the analysis is right,** and its "1,000-1,200 A realistic" brackets the totals with cooling:
- **800 A** covers #318's lab, ten a day included, and nothing more;
- **about 1,000-1,200 A** covers the two atomizers too;
- **2,000 A is comfortable.** Axia's 2,400 A, if it is really the suite's, clears all of it.
- **Still open:** which atomizers, and whether HIP comes in house. The analysis puts the range at about 830-1,500 A
  with those choices.

**The electrical work's cost.** Newmark put it at $450,000-700,000 (via the analysis); what that covers isn't stated.
This folder prices only part of it:
- **#318's electrical bay:** about $60,200 installed (T1, T2 and the three panelboards);
- **a 2,500 kVA pad-mount transformer:** from about $80,000, and often the utility's;
- **the 480 V switchboard, the distribution and the feeders:** not priced.

All three are in [`utilities.md` §4](utilities.md#4-rough-costs-and-lead-times-for-what-wed-build). Newmark's figure is
the first for the whole job.

## 3. Gases

**#318 gives no gas consumption anywhere: no volume per run, per day or per year, and no choice between cylinders
and bulk.** The argon below is *ours*, from per-run figures:

| User | What #318 or the maker says | Argon a day (*ours*) |
|---|---|---|
| rePowder | 5N, up to 8 bar ([install call](../rePowder-BYU-Installation-Details.txt)). Each run: three cycles of pumping to 0.4 mbar and back-filling with argon, then a pour under 200 mbar of argon over-pressure. About 10 L/min while atomizing ([AMAZEMET](https://amazemet.com/repowder/)). 667 runs a year are modelled | about 1 m³ a run, so about 2 m³ a day |
| Aconity MIDI | argon at 6 bar (`equipment.py`). The MIDI+ uses under 5 L/min while printing and under 30 L/min while purging ([ÖAW ESI](https://www.oeaw.ac.at/esi/facilities/material-synthesis-and-processing/laser-powder-bed-fusion-lpbf), snippet). #318 models 309 screening builds of 5 h and 30 full builds of 8 h a year | about 2.2 m³ a build, so about 2 m³ a day |
| MX-Lab DED | 5N argon, and a powder carrier gas | about 1 m³ a day at an hour of printing |
| Inert glovebox | on the argon manifold; its purifier is regenerated with forming gas | about 0.3 m³ a day |
| **Round 11** | | **about 5 m³ a day**, roughly 15-20 cylinders a month. Air Products suggests microbulk above 10 a month ([`utilities.md`](utilities.md#how-a-supplier-tank-works)) |
| EOS M 400-4 | inert gas at 7 bar and 15-20 m³/h while flooding the chamber (EOS's data sheets disagree on 15 or 20, and one labels it compressed air); use per build not published | add the EOS's flooding |
| Meltio cell | three 50 L argon bottles on the cell | its own bottles |
| **Ten a day** | 16.8 rePowder runs a day and four MIDIs about 80 % busy (#332) | **about 50 m³ a day**: a 1,500 L microbulk tank (about 1,250 m³ of gas) lasts 3-4 weeks; bulk is the other choice |

**Other gases.**
- **Nitrogen:** a Parker Balston UHPN2-1100 generator gives 0.5-1.1 L/min at 99.9999 % to every powered dock. It
  needs 60-125 psig air and has no compressor of its own.
  - **Its only modelled user** is tray K's purge-only glovebox. Its first purge needs about 2.4 m³, which would take
    the generator 36 h or more, so #318 says it needs a dewar or a bigger generator.
  - **The SnowPods make their own N₂.**
  - **No fire-protection nitrogen** is in #318; it would come only with a tall array.
- **Helium:** the S2 PUMA XRF runs loose powder in helium mode, from a cylinder on its tray swapped every 120 h of use,
  about once a year.
- **Forming gas (5 % H₂):** regenerates the PureLab's purifier for up to 12 h every 120 days. One 50 L cylinder covers
  5-6 regenerations, so about half a cylinder a year.
- **No oxygen, CO₂ or fuel gases.**

**Cylinders, once the tank is in** (PR #318's
[`gas-cylinders.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/gas-cylinders.md)):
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

**Compressed air.**
- **Each dock carries 6 mm air at up to 15 bar.**
- **Users with figures:**
  - the EOS: 7 bar, 20 m³/h;
  - the Aconity: 6 bar;
  - the N₂ generator: 60-125 psig;
  - the Mastersizer: 0-4 bar;
  - the rePowder's optimizer, on 6 mm push-fit;
  - the vacuum press's ejector.
- **Users with no figure:**
  - the polisher;
  - the sieve tipper and its knocker;
  - the quench basket's cylinder;
  - the Carvera's vise;
  - the air knives.
- **#318 doesn't size the compressor** ("our size") and doesn't say whether the air is house air or its own.
- **Estimate (*ours*):**
  - about 10-15 CFM for round 11 and 25-30 CFM with the EOS: a 7.5-10 hp rotary screw with a dryer;
  - about 40-60 CFM for ten a day.

## 4. Water and other liquids

- **Process cooling water.**
  - **In #318,** each machine brings its own packaged chiller and puts its heat into the room:
    - the rePowder's chiller and heat exchanger (a 1 in facility connection);
    - the Aconity's "~15 kW chiller";
    - the ThermoFlex 900 by the Shuttles: 900 W of cooling, 15.1 L/min, piped through the docks;
    - the Meltio's water-cooled head and plate;
    - the DED's laser cooling.
  - **The dock water's only user is the XRD's tube.** It runs through two Stäubli inserts at up to 8.5 L/min.
  - **Rough heat to water (*ours*):**
    - about 25-30 kW for round 11;
    - 35-40 kW with the EOS and the Meltio cell;
    - about 100 kW for ten a day, three rePowders and four MIDIs being most of it. At that size a central loop with an
      outdoor chiller or dry cooler keeps the heat out of the room.
- **Water in.**
  - **Little process water:**
    - weekly tank swaps for the polisher, because "the coupling has no drain or process water";
    - a 7.5 L quench tank;
    - deionised water for the EDM (its tank volume isn't given; the resin is changed every 200 h);
    - DI water and 20 mL electrolyte stocks for the corrosion work.
  - **Under 100 L a week (*ours*).**
  - **The real water need is emergency water,** tested weekly, plus restrooms (PR #318's
    [`point_of_use.md` §1.3, §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/notes/point_of_use.md)):
    - **three plumbed Guardian G1902 shower and eyewash units:** at the fume hood, and one at each end of the floor, so
      nobody crosses the robots' aisle to reach one;
    - **two hand-wash sinks** with two-head drench hoses, at the powder area's clean side and at the people's door. A
      3,000 ft² building needs one, since its exit is also the powder boundary
      ([`hand-wash-sinks.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/hand-wash-sinks.md));
    - a cold hand spray for cooling burns beside the hood's shower, teed off before its mixing valve
      ([`fire-blanket-burn-kit.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/fire-blanket-burn-kit.md)).
  - **Tempered water** (ANSI Z358.1: 60-100 °F). One shower runs 20 gpm for 15 minutes: 300 gal at 85 °F, about
    117 gal of it 140 °F water. So the showers and the drench hoses need **a dedicated heater of about 120 gal at
    140 °F**, with 18 kW of recovery on a 480 V three-phase circuit of about 25 A, in the mechanical room. A tankless
    unit would need about 100 kW in a Utah winter. Each sink's own tap gets **a 4 gal, 120 V point-of-use heater** and
    an ASSE 1070 valve at about 105 °F, so no hot-water loop crosses the floor. PR #318's safety README keeps the
    sinks apart from the emergency water for now, pending EHS ([its question 15](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/README.md#for-ehs)), and
    leaves the tempered feed to the door sink's drench hose unpriced.
  - **The runs:** three drops from the roof steel to the showers, kept off the Shuttles, and the sinks' branches along
    the walls; **no water line over a powder station** or the Shuttles' powder trays.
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
    plumbing official accepts it ([`hand-wash-sinks.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/hand-wash-sinks.md)).
- **Liquids on site.**
  - **IPA:**
    - a few hundred mL for the sieve wash, in a closed vessel under extraction, changed weekly;
    - a 65 mL jar for the EDM rinse;
    - "several litres" in the Form Wash.
  - **Altogether about 15-20 gal of Class IB flammable liquid** at one alloy a day, counting stock, what is in the
    machines and waste awaiting pickup, and 30-35 gal at ten a day (PR #318's
    [`flammable-corrosive-storage.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/flammable-corrosive-storage.md)).
    That is far under the code's 120 gal per control area (240 in cabinets, 480 sprinklered as well). Stock goes in a
    45 gal flammable cabinet and waste in the hood's solvent cabinet, and none of it in a VLM tray.
  - **Resin** for the Form 4s.
  - **Weck's reagent,** in 100 mL batches.
  - **Electrolytes:** 1 M and 2 % HNO₃, and artificial seawater, all in mL.
  - **Oils:** pump and hydraulic.
  - **No HF:** ICP-MS goes out to campus.
- **Vacuum:** every pump is local:
  - the rePowder's;
  - the vacuum press's;
  - the SEM's;
  - the gloveboxes' antechambers;
  - the Aconity's depowdering lance;
  - the Mastersizer's extractor.
  - There is no central vacuum.

## 5. Heat, cooling and exhaust

- **Heat into the room** is about the running load, 45-134 kW (13-38 tons), since #318's chillers sit indoors (*ours*).
  - **A warehouse shell is heated but rarely cooled,** so the cooling is fit-out.
  - **On a roof, the units need a deck that can carry them.**
- **Inside a Shuttle:**
  - **Trays A-F at their ratings give 7.0 kW.** Unventilated that is a 23 K rise; holding it to 5 K takes 4,200 m³/h.
  - **#318 recommends 700-1,400 m³/h of forced ventilation.**
  - **Shuttle 2's trays (G-M) have no heat budget,** though they hold two Form 4s, two SnowPods and a 1.5 kW reflow oven.
  - **Two questions for Kardex:**
    - how much heat a tray may give off;
    - whether a 650 °C furnace may run inside.
- **Exhaust:**
  - the Labconco 4 ft hood: 440 CFM;
  - the sieving cell's downdraft enclosure and the wash module's hood;
  - spraying the crucibles with boron nitride, "under extraction";
  - the DED's exhaust;
  - the Shuttles' ventilation, if ducted out;
  - **the tray docks' exhaust** (PR #318's
    [`exhausted-enclosures-combitac-exhaust.md` §5-6](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md)):
    160 m³/h (94 CFM) a tray, through a dock of its own beside each CombiTac, in two systems that never mix. *Powder*
    trays drop down the Shuttles' columns, rise at each Shuttle's back corner and cross the north corridor at 2.7 m
    ([as settled](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/README.md#one-count-and-one-spot)), to a wet collector outside on the exterior wall by the
    powder room (indoors only if listed for this dust): 640 m³/h (377 CFM) at about 5.8 kPa, on a 3 kW
    spark-resistant blower. *Fume*
    trays go to their own fan above the roof, 640 m³/h at about 0.9 kPa;
  - **a hydrogen pick-up at the roof's high point,** on spark-resistant fans proven by airflow switches, which run at
    full speed on a hydrogen warning ([`hydrogen-detection.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/3b1c730/vertical-lab/safety/hydrogen-detection.md)).
  - **#318 gives a flow only for the hood.** About 2,000-4,000 CFM in all for round 11, and 4,000-8,000 for ten a day
    (*ours*), each with matching make-up air, heated by gas in winter. The docks' 750 CFM is inside that.
- **Humidity and cleanliness:**
  - powder kept at about 25 % RH in a dehumidified room;
  - the atomizer's enclosure with its own dehumidifier and ducting, as in CB 154;
  - **so humidity can't be the static control** (PR #318's
    [`powder-grounding-bonding.md` §6-8](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/powder-grounding-bonding.md)):
    below about 30 % RH most surfaces insulate (NFPA 77). Bonding, conductive containers, footwear and **a
    static-dissipative floor under 10⁸ ohm** do the work. The floor costs about $8,000-21,000 for the powder side, or
    nothing if the bare slab already measures under 10⁸ ohm.
- **Vibration:**
  - the SEM and the nanoindenter are vibration-sensitive, and the extractor moves trays past them;
  - FANUC wants 2 µm or less at 10-20 Hz under the EDM.
  - **No other room criterion is given.**

## 6. Floor area

From the plan rectangles `setup_lab.py fit` checks (`out/tray_plan.json`), and the support rooms this folder's
[`footprint.py`](footprint.py) draws (an illustrative allocation, not a design):

| | ft² | Source |
|---|---|---|
| Machine footprints, round 11 (12 items and 2 chargers) | 403 | `out/tray_plan.json` |
| Machine footprints with the EOS and the Meltio cell | 642 | the same |
| The two rows, 18.8 × 10.3 m | 2,093 | the same |
| To the west end of the taped aisle | 2,371 | the same |
| With the EOS and the Meltio cell, 23.3 × 14.0 m | 3,508 | the same; the EOS asks for at least 6.5 × 6.0 m (420 ft²) to install, or 7.5 × 6.0 m (484 ft²) on EOS's US page |
| Three each: a third Shuttle where the Aconity stands, the row 3.6 m longer | about +400 | *ours* from `three_each.md`, which assumes the space exists and was never fit-checked |
| #318's warehouse version, 30 × 21 m | 6,781 | `warehouse.py` |
| Support rooms: mechanical and electrical 1,980; powder room 1,763; offices, control room, break room and gallery 1,836; workshop 1,320; receiving and staging 2,200 | 9,099 | [`footprint.py`](footprint.py) |

So:
- **Round 11:** about **13,000 ft²** (2,371 + 9,099 + about 10 % circulation).
- **With the EOS and the Meltio cell:** about **14,000-15,000 ft²**.
- **Ten a day:** about **20,000-25,000 ft²**. #332 says the plan has no room for three rePowders, four MIDIs and five
  floor cells. Those add about 4,000-6,000 ft² of floor with their aisles, plus a bigger powder room and receiving
  area (*ours*).
- **The aisle rules that set the floor:**
  - a 3.0 m aisle (MiR's figure for two MiR250s passing);
  - a 1,450 mm MiR corridor, a 1,800 mm pivot, and turns only at gaps between machines;
  - 864 mm of clear floor in front of a Shuttle to pull a tray out;
  - the chargers' 550 mm to each side and 2.8 m in front.
- **The safety equipment fits inside these figures** (PR #318's safety docs, 2026-12-01; *ours*: about
  21 m² (36 m² with #452's units and their clear floor) of fixtures on the lab floor, and 50-62 m² (0-9 m² at 3,000 ft²) of rooms and bays):
  - on the lab floor: a 36 in square kept clear at each of the three showers, 30 × 48 in in front of the accessible sink at the people's door, the
    cabinets and the PPE and spill stations;
  - the electrical bay takes rack N's bays 5 and 6, and each personnel exit takes one bay of the side racking;
  - a 4.5 × 3.0 m viewing bay for visitors, on floor no robot uses;
  - the showers' water heater goes in the mechanical room, and so does the gas bank (about 2.2 m of wall) in a
    building with one; #318's own floor, which draws no plant room, keeps the bank at its west end;
  - the lift parks in receiving, on about 2.4 × 3.6 m;
  - a break room of about 100 ft² (170 ft² at ten a day) and a visitor gallery of 200-260 ft² fit in the 1,836 ft² of
    offices, control room and gallery. **The gallery has to touch the lab floor's west end**
    ([`visitors.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/visitors.md)). #318 settles its glazing in rack W's bay 0,
    beside exit W, since an exit can't lead out through a gallery room
    ([`safety/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/README.md#one-count-and-one-spot)).
    [`footprint.py`](footprint.py) used to draw the offices in the south-west corner, about 70 ft from the floor, with
    the mechanical room at the floor's west end. Since 2026-12-01 the two are swapped, and the gas yard and the
    transformer moved with the mechanical room to the south-west.

## 7. Ceiling height

**Since round 14 (2026-11-20) #318 draws taller Shuttles, so the 16-18 ft below is round 11's.** The two units are now
9.15 m (30 ft 0.2 in) under roof steel at 10.97 m, a 36 ft building
([`notes/kardex_height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/notes/kardex_height.md)):
- **A 9.15 m unit needs** a room at least 9,170 mm tall (Kardex: the unit plus 20 mm), and **31.5 ft to the sprinkler
  deflectors** under NFPA 13's 18 in, or **33.0 ft** under ESFR's 36 in.
- **Under 36 ft** that leaves about 1.8 m (6 ft) between a unit's top and the roof steel. #318 hangs its high-bay
  lights there at 10.2 m, and PR #318's safety docs put hydrogen heads within about 12 in of the deck, in the joist bay
  over each cluster of sources ([`hydrogen-detection.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/3b1c730/vertical-lab/safety/hydrogen-detection.md)).
- **Under 32 ft** a 9.15 m unit fits only without ESFR: under ESFR the tallest is 8.75 m.
- **The cable tray and the argon line** no longer pass over the Shuttles. They jog round the units' backs at 4.15-4.3 m,
  with a flexible hose loop where a line meets a unit ([`gas-cylinders.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/gas-cylinders.md)).

- **#318 never states a ceiling height.** It draws:
  - the Shuttles at 3.95 m, Kardex's tallest step under #53's 13 ft;
  - the north cable tray at 4.3 m, over the Shuttles' roofs;
  - the argon and dock-supply lines at 4.15 m;
  - hangers up to 6.0 m;
  - the hood's duct "to the roof" at 6.2 m.
- **The tallest floor machines:**
  - the Meltio cell, 3.0 m published and 3.16 m as modelled;
  - the hood, 2.58 m with its collar;
  - the EOS, 2.36-2.63 m, needing at least 3.3 m to install;
  - the Aconity, 2.32 m;
  - the 68FM-100, 2.29 m.
- **So the lab as drawn needs about 16-18 ft clear (*ours*):**
  - the Shuttles' 3.95 m;
  - NFPA 13's 18 in (0.46 m) under the sprinkler deflectors, if the fire marshal treats a Shuttle as storage: 4.41 m (14.5 ft);
  - the cable tray, gas lines and ducts over the Shuttles.
  - 20 ft is comfortable.
- **Two things could change this:**
  - **The 50 ft array** needs 51-53 ft, but it isn't in the latest #318.
  - **Kardex's order sheet** in #318 carries a part number ending "…2450x864x6750", which #318 doesn't explain. If
    6,750 is a height, the unit on the sheet is 6.75 m. Ask Kardex (draft 2).
- **No crane or hoist is specified anywhere.** The UR10e needs two people or a small hoist, the 400 kg propeller of
  the scale-up a forklift or crane, and Kardex offers a factory crane and tray extraction as options.

## 8. Floor, weight, doors and logistics

- **Heaviest items:**
  - **EOS:** about 4.8-4.9 t on 4.2 × 1.6 m, about 720 kg/m² (147 psf) on average.
  - **Meltio cell:** about 4 t.
  - **Wire EDM:** about 2.2-2.4 t. FANUC wants at least 400 mm of concrete, so in a 6-7 in warehouse slab that means a
    cut-in footing.
  - **Aconity:** 1.45 t.
  - **68FM-100:** 0.8 t on 1.6 × 1.1 m, about 890 kg/m² (183 psf).
  - **Each MiR250 + UR10e unit:** about 300 kg with its ballast.
- **A Shuttle's own mass is not in #318.**
  - Its 15 trays are rated 228-500 kg each.
  - The known tray loads are at most 181 kg (tray M), about 0.9 t in all.
  - With every tray at the 500 kg maximum, the goods alone are 3.5-4.0 t a Shuttle, 410-470 kg/m² over its 8.55 m²
    (*ours*).
  - Ask Kardex for the unit's own mass (draft 2).
- **Slab, anchoring and seismic:** nothing in #318. The Shuttle stands on levelling feet, and MiR asks for a floor
  friction of μ 0.6-0.8.
- **Doors** (*ours*; #318 gives none):
  - **The Shuttles** are assembled in place, and the floor machines come in on pallet jacks and skates.
  - **The biggest one-piece items:**
    - the Meltio cell, 4.05 × 2.35 × 3.0 m;
    - the EOS, 4.18 × 1.61 × 2.36 m, or 5.14 × 2.49 × 2.63 m on EOS's US page;
    - the EDM, 2.12 × 1.97 m.
  - **A 9 × 10 ft dock door** takes the EDM.
  - **The Meltio cell and the EOS want a grade-level door about 12 ft tall.** The 14 × 16 ft doors at Holbrook Bldg 5
    and Mountain Point Bldg 3 are ample.
- **Tray loading:** a scissor lift table (2,440 × 915 mm, 1,000 kg, both assumed) at each Shuttle's opening.
- **The MiRs:** 12 docks and 2 chargers.
- **The EOS and the Meltio cell have no MiR dock.** Their materials come by forklift, powder in 100 kg containers.

## 9. What the totals mean for the sites

### Power

Each listed service converted to kVA at 480 V, and shared out by floor area. Shares by area are a way to frame the
question, not how landlords allocate, but a multi-tenant building's 4,000 A is for all its tenants.

| # | Site | Clear | Listed service | That is | A 20,000 ft² suite's share | The space offered, and its share |
|---|---|---|---|---|---|---|
| 1 | Holbrook Bldg 5, Lehi | 32 ft | 4,000 A, 480 V | 3,330 kVA | 270 kVA (320 A) | 31,000-46,368 ft²: up to 620 kVA (750 A) |
| 3 | 4425 N Thanksgiving Way, Lehi (sublease) | 26-33 ft | 2,400 A, 480 V | 2,000 kVA | 500 kVA (600 A) | the whole 75,300-80,098 ft²: all of it |
| 4 | 1657 N State St, Lehi (for sale) | 17-18 ft | 1,800 A, three-phase, voltage not given | 1,500 kVA at 480 V; 650 kVA at 208 V | | the whole building: all of it |
| 7 | American Fork Industrial Bldg 1 | 32 ft | 1,200 A, 480 V | 1,000 kVA | 600 kVA (730 A) | the whole 33,020 ft²: all of it |
| 11 | Provo Manufacturing Facility | 15-25 ft | 1,750 A, 480 V | 1,460 kVA | 190 kVA (230 A) | 25,000 ft²: 230 kVA (280 A) |
| | Vista Heights, Provo | 30 ft | 3,000 A | 2,490 kVA at 480 V | 230 kVA (270 A) | 43,974 ft²: 500 kVA (600 A) |
| 12 | Center Street Industrial, Springville | 36 ft | 2,000 A, 480 V | 1,660 kVA | 100 kVA (120 A) | 81,796 ft²: 420 kVA (500 A); build-to-suit, so it can be specified |
| 14 | Mountain Point Bldg 3, Bluffdale | 36 ft | 2,400 A, 480 V | 2,000 kVA | 400 kVA (480 A) | 27,081 ft²: 540 kVA (650 A) |
| 15 | Axia, Herriman | 36 ft | 4,000 A, 480 V; 1,600 A in a 2025 listing | 3,330 kVA | 290 kVA (350 A) | 28,177 ft² since the end bay was leased (Newmark, 2026-12-04): 2,400 A (2,000 kVA) listed for the suite, against a 400 kVA (480 A) share of 4,000 A by area |
| | Lone Peak "Fuji", Draper | 28 ft | 1,200 A, 480 V | 1,000 kVA | 380 kVA (460 A) | |

![The power a site could give the lab, against what the lab needs](out/needs_power.png)

- **Every building with a stated service has enough for ten a day** (about 500 kVA with margin, 530 with PR #318's
  safety equipment), so power stops being the filter.
- **A suite's share is the catch.** By floor area, a 20,000 ft² suite gets:
  - 270 kVA in Holbrook Bldg 5;
  - 190-230 kVA in the Provo buildings;
  - 100 kVA in Center Street.
  - Holbrook's share covers round 11 (about 190 kVA with margin, 220 with the safety equipment) and the Provo
    buildings' about cover it, but none covers the EOS and the Meltio cell (about 290 kVA, 325 with the safety
    equipment), and all fall well short of ten a day. Center Street's doesn't cover even round 11.
- **Whole-building deals avoid the question:**
  - 1657 N State St, if its 1,800 A is at 480 V;
  - American Fork Industrial Bldg 1;
  - the Thanksgiving Way sublease.
- **For everyone else, ask the landlord for an allocation of about 800 A at 480 V,** and for room for a 150 kVA
  480-400 V transformer.
- **Unstated services:**
  - **Millplace Park** (10,753 ft², "three-phase") needs at least about 520 A at 208 V for round 11. Ask.
  - **Lewis Landing,** **Holbrook Bldg 2**, **Catalyst** and **310 N Geneva Rd** don't state amps.

### Height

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

### Area

| Version | Building | Sites that hold it in the space offered |
|---|---|---|
| Round 11 | about 13,000 ft² | all but Millplace (10,753 ft², which takes the lab floor and most of the support rooms, not all) |
| + EOS and Meltio cell | about 14,000-15,000 ft² | the same |
| Ten a day | about 20,000-25,000 ft² | Holbrook Bldg 5 (from about 31,000) and Bldg 2 (29,724), Thanksgiving Way, 1657 N State St, AF Industrial 1, Mountain Point 3 (up to 27,081), Axia, 310 N Geneva Rd, Catalyst, Provo Manufacturing, Center Street |

### What decides between them

1. **A grade-level door about 12 ft tall for the EOS and the Meltio cell.**
   - **Have one:**
     - Holbrook Bldg 5 (eight, 14 × 16 ft) and Mountain Point 3 (14 × 16 ft);
     - Millplace (14 × 14 ft);
     - Thanksgiving Way, AF Industrial 1, 310 N Geneva Rd, Provo Manufacturing and Center Street (sizes not given);
     - Axia's drive-ins.
   - **1657 N State St lists dock-high doors only.** As the owner we could cut one.
2. **A slab we may cut,** conventionally reinforced and not post-tensioned, for the EDM's 400 mm footing and the
   trenches.
   - **New tilt-ups list 6-7 in:** 310 N Geneva Rd, Axia, Center Street.
   - **Ownership (1657 N State St) settles it.**
3. **An outside wall for a powder room.**
   - **The quantity:** when full, the 1,506 jars hold about 163 kg (359 lb), twice round 11's 81 kg in 753 jars.
     That is *ours*: 163 L of jars, at the 1 g/mL #318 allows (up to 500 g in a 500 mL jar). Each of the two
     feedstock racks holds 55 L and each of the two lot racks 26 L
     ([`r8_store.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3b1c730/vertical-lab/r8_store.py),
     [`setup_lab.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3b1c730/vertical-lab/setup_lab.py)'s
     `TALL_TRAYS`). The lab makes about 164 kg a year, and the EOS buys powder "by the 100 kg".
   - **The limit:** the code's 125 lb (57 kg) per control area for flammable solids, or 50 lb (23 kg) if the powder
     tests as water-reactive Class 2 ([README](README.md#codes-that-decide-the-building)). Each doubles in a
     sprinklered building and again in approved cabinets: 500 lb (227 kg), or 200 lb (91 kg).
   - **What the doubling changes** (*ours*): round 11's 81 kg fit a sprinklered control area as a flammable solid
     (250 lb, 113 kg). The 163 kg doesn't, so it needs the cabinets' doubling too, and #318 asks the fire marshal
     whether a Shuttle's tray counts toward a cabinet's allowance. As water-reactive Class 2 it is past even 200 lb.
   - **So:** cabinets, if the trays count and the powder is a flammable solid. Otherwise a store kept below the limit,
     or an H-2/H-3 room on an outside wall, which is now the likelier answer. All four jar racks are in Shuttle 2
     ([`vlm.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3b1c730/vertical-lab/vlm.py)'s `COLUMNS`: N and O
     under its access table, P and Q in its rear column), so the store can't be split between control areas without
     moving racks.
   - **Best placed for that:** an end unit or a whole building. That means 1657 N State St, AF Industrial 1, the
     Thanksgiving Way sublease, or an end bay at Holbrook or Mountain Point. **Axia's end bay is now leased** (Newmark,
     2026-12-04), so an H-2 room there goes on the rear wall of an interior unit
     ([`sites.md`](sites.md#15-axia-business-park-15897-s-axia-dr-herriman)).
4. **A pad for argon.**
   - **Round 11:** microbulk, a 7 × 7 ft pad for 1,500 L.
   - **Ten a day:** the same tank refilled every 3-4 weeks, or bulk.
   - **Under about 3,240 L of liquid argon** stays out of Tier II reporting ([`zoning-and-safety.md`](zoning-and-safety.md)).
   - **Yards:** Provo Manufacturing has one, and 1657 N State St and Fluke Industrial have land. In a multi-tenant park
     the pad goes in the truck court, with the landlord's consent.
5. **Cooling and exhaust on the roof or the ground.**
   - **Cooling:** 13-38 tons. It goes on the roof or the ground.
   - **Exhaust:** 2,000-8,000 CFM, with matching make-up air units.
   - **The roof:** a steel roof deck that can carry them, or ground space beside the building.
6. **Upload bandwidth.** The 26 stream cameras want about 50-100 Mbit/s up, all the time. Lehi Fiber (city-owned, open
   access) and Provo's Google Fiber are the easy cases ([`utilities.md`](utilities.md#2-who-supplies-the-outside-utilities-by-city)).
7. **Zoning,** as before: R&D permitted outright in Lehi's LI, BP and T-M zones, Holbrook's flex zone, and Provo's
   R&BP and Lindon's LI ([`zoning-and-safety.md`](zoning-and-safety.md#city-by-city)).
8. **Clear height, again** ([Height](#height)): about 31.5 ft for the 9.15 m Shuttles, or 33 ft under ESFR.
   - **As drawn:** Center Street, Mountain Point 3 and Axia (36 ft).
   - **Only without ESFR:** the 32 ft buildings. Holbrook, AF Industrial 1 and 310 N Geneva Rd list ESFR.
   - **Lower buildings:** shorter units holding fewer trays.

### So, Lehi first

- **Holbrook Industrial Park Bldg 5** stays first, if the landlord allocates about 800 A to the suite:
  - a 14 × 16 ft grade-level door;
  - 32 ft clear, which takes the 9.15 m Shuttles only without ESFR. It lists ESFR, so ask about the sprinklers over
    our suite; under ESFR, 8.75 m units hold 46 trays in two instead of 48;
  - PC-FLEX zoning that names labs and R&D;
  - 31,000-46,000 ft², room for ten a day;
  - an end bay would also take a powder room.
- **1657 N State St** is still worth a look:
  - **For it:** ownership settles the slab, the door and a powder room on an outside wall. Its 1,800 A covers ten a
    day if it is at 480 V; even at 208 V (650 kVA) it covers ten a day, safety equipment included, with about 20 % to
    spare.
  - **Against it:** height counts against it again. At 17-18 ft it takes Shuttles of 4.65-4.95 m, 10-11 trays each,
    against 24 at 9.15 m. It lists only dock-high doors, and a tenant is in place.
- **Millplace Park** is more than a pilot cell:
  - **What fits:** its 10,753 ft² holds the round-11 lab floor (2,371 ft²), the powder room and the mechanical room,
    with about 4,800 ft² left for offices and receiving.
  - **What doesn't:** the EOS and the Meltio cell.
  - **Height:** 24 ft takes 6.85 m Shuttles, 34 trays in two instead of 48.
  - **To ask:** its power.
- **Thanksgiving Way** has power to spare (2,400 A) but is a sublease of a whole 75,000-80,000 ft² building, far more
  than the lab needs.
- **Outside Lehi, Newmark's first choice is Axia,** in Herriman (below).

### Newmark's shortlist, checked against this page

Gage's analysis of the ten properties Newmark recommended on 2026-12-04 filters them on this page's totals. Its
buildings are in [`sites.md`](sites.md#newmarks-shortlist-axia-first). Where it agrees with this page, and where it
doesn't:

| Need | The analysis's filter | This page | Verdict |
|---|---|---|---|
| **Power** | at least 800 A dedicated, about 1,000-1,200 A realistic, with a plasma atomizer (about 140 kVA) and a lab-size induction atomizer (about 150 kVA): about 830 A without ten a day and 1,080 A with it | 800 A for #318's lab, ten a day included | **Right,** and this page now says so ([§2](#beyond-318-two-more-atomizers)). The atomizers' cooling adds about 80 A more (910 and 1,160 A), and its "270 to 640 A, plus safety gear" already includes the safety gear |
| **Floor area** | an 18,000-30,000 ft² suite | about 13,000 ft² for #318's lab, 14,000-15,000 with the EOS and the Meltio cell, 20,000-25,000 for ten a day ([§6](#6-floor-area)) | **Agrees.** The 18,000 ft² floor is room to grow, not a need: MOCA's 17,360-18,480 ft² bays take #318's lab with the EOS and the Meltio cell, though not ten a day. Its "the 318 lab uses about half" of Axia's 28,177 ft² checks. Neither figure counts the two extra atomizers' floor or a bigger powder room for them |
| **Clear height** | 36 ft ideal; 32 ft works with 8.75 m Shuttles (46 trays against 48) | 31.5 ft for the 9.15 m Shuttles, or 33 ft under ESFR; 8.75 m at most under a 32 ft ESFR roof ([§7](#7-ceiling-height)) | **Agrees,** with #318's [`kardex_height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/aff6d8f/vertical-lab/notes/kardex_height.md) too. 33 ft is the need; "36 ft" is because no listing falls between 32 and 36. And 46 against 48 is this folder's slot rule: #318's own 18 trays all sit under 3.75 m, so 8.75 m units keep every one ([`sites.md`](sites.md#the-decision-915-m-or-875-m-shuttles)) |
| **Powder room** | on an outside wall, with landlord consent for H-2, because a full jar store passes the 125 lb control-area limit | the same; at 163 kg (359 lb) it also passes the sprinklered 250 lb, and fits only with the cabinets' doubling, if the trays count ([§9](#what-decides-between-them)) | **Agrees** |
| **Doors** | a 9 × 10 ft dock door for the EDM; a drive-in door at least 12 ft tall for the EOS and the Meltio cell | the same ([§8](#8-floor-weight-doors-and-logistics)) | **Agrees.** Both also want a side-hinged personnel door at each end of the floor (draft 11) |
| **Slab** | conventionally reinforced, not post-tensioned | "a slab we may cut" | **Agrees;** "not post-tensioned" is now in item 2 above, as in [`zoning-and-safety.md`](zoning-and-safety.md) |
| **Yard** | a 7 × 7 ft pad for 1,500 L of microbulk argon; the wet dust collector on the outside wall | the same | **Agrees** |
| **Zoning** | industrial or manufacturing | R&D permitted outright, light manufacturing at least conditional ([`zoning-and-safety.md`](zoning-and-safety.md#city-by-city)) | **Agrees.** Hightech Park's Regional Commercial zone is the one that fails |

## 10. Gaps worth filling, and who to ask

| Gap | Who | Where |
|---|---|---|
| A Shuttle's own mass and floor load; the "6750" on the order sheet; heat allowed per tray; a 650 °C furnace inside | Kardex | draft 2 |
| The Aconity MIDI's supply and its chiller's input; argon per build | Aconity | |
| The rePowder's real draw (the call's transcript has "the optimizer takes up to, I think 60 number by itself. So the plug is enough easily enough for both", so the "60 A" may be mis-heard) and its argon per run | AMAZEMET | |
| The EOS's argon per build, and whether its 20 m³/h at 7 bar is inert gas or compressed air | EOS | |
| The glovebox's, the ThermoFlex's, the N₂ generator's and the 3119-608 chamber's electrical input | the makers | |
| The amps allocated to a suite, the transformer's size, room for a 400 V transformer | the landlord or broker | drafts 1, 11 |
| Which plasma and induction atomizers, and whether HIP comes in house: together they move the service from about 830 to 1,500 A (Gage's analysis) | the lab | |
| Argon at about 5, then 50 m³ a day: cylinders, microbulk or bulk | a gas supplier | draft 6 |
| The safety questions: a hand sink on the emergency tempered water; floor drains near powder; the H powder room's doors; hydrogen heads at 36 ft; an EPO; anything over the Shuttles' roofs | BYU EHS, the fire marshal, a fire-protection engineer | [the merged question list](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/README.md#questions) in PR #318's safety README, by who answers |

**What #318 didn't cover that a building would, and where it stands:**
- **Oxygen-depletion monitoring is now in #318:** eight PureAire O₂ monitors at the argon and nitrogen users and stores
  ([`notes/safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/notes/safety.md)), and
  the safety batch adds a ninth inside Shuttle 2, since tray M carries the XRF's helium
  ([`safety/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/README.md#one-count-and-one-spot)). The manifold's monitor moves with the gas bank into a plant room, where one argon cylinder emptying can take the bottom
  2 m of a 20 × 18 ft room to about 18 % O₂ ([`gas-cylinders.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/gas-cylinders.md)).
- **No registration of the X-ray instruments** (the MiniFlex XRD and the S2 PUMA XRF). Utah registers X-ray machines
  through DEQ's Division of Waste Management and Radiation Control. Whether benchtop analytical units need it was not
  checked here.

## How the totals were made, and their limits

- **2026-12-01:** the safety equipment and the round-14 heights came from PR #318's hand-off
  ([`handoffs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/safety/handoffs.md), blocks 344-N1 to N17), adapted where this page
  had moved on. [`footprint.py`](footprint.py) was re-run (Kardex's 100 mm grid, the 9.15 m Shuttles, the gallery
  beside the lab floor), and so was the power chart, whose dashed lines now include the safety equipment's 25 kVA.
- **2026-12-05:** the powder figures count round 14's doubled jar store. The jar volumes were summed from
  [`r8_store.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3b1c730/vertical-lab/r8_store.py)'s rack layout
  (each band's jars a row, from the rack's width and the jar's diameter, times its rows): 264 feedstock jars, 55.2 L,
  and 489 lot jars, 26.2 L, a rack, twice over with `setup_lab.py`'s racks P and Q, at 1 g/mL (*ours*). Round 11's
  two racks come to 81.4 L, the 80 kg this page had.
- **2026-12-05, later:** Gage's analysis of Newmark's shortlist was checked against this page
  ([§9](#newmarks-shortlist-checked-against-this-page)). Its two atomizers went into [§2](#beyond-318-two-more-atomizers)
  as the analysis gives them; their cooling, at half their rating, is *ours*. Axia's row in §9's power table now has
  the 28,177 ft² suite left after its end bay was leased.
- **Read, not re-run.** Python was blocked in this session, so nothing in #318 was re-run. The figures come from:
  - #318's committed JSON (`out/services.json`, `out/cabling.json`, `out/tray_plan.json`);
  - its notes and code, read with `jq`, `grep` and `awk`.
- **The site figures** come from this folder's [README](README.md#2-candidate-sites).
- **Connected and running loads.**
  - **Connected load** is the sum of the ratings.
  - **Running load** uses typical draws where #318 or the maker gives one, and everything at once.
  - **A real service** is sized from connected load with code demand factors, by an electrical engineer.
- **Where #318 has no figure,** this page uses a stated placeholder (*ours*), so the gap stays visible. That covers
  the Aconity's chiller, the hot chamber, the glovebox, the compressor, trays G-M's unrated items and others: about
  22 of round 11's 117 kVA. Another 4.2 kVA, the Instron frame, comes from Instron's page rather than #318.
- **The building's own loads** (cooling, fans, lighting, offices) aren't in #318. They are added here from rules of
  thumb, *ours*.
- **The argon figures are *ours*,** from per-run and per-build figures. #318 has no consumption figures.
- **Sources for the maker figures found this session:** the Instron 68FM-100's 4,200 VA, and the Aconity MIDI+'s argon
  use. Both came from search snippets; the pages returned HTTP 403.
- **Files:**
  - [`needs/loads.tsv`](needs/loads.tsv) is the load table behind §2, one row per item and version;
  - [`needs/site_power.tsv`](needs/site_power.tsv) and [`needs/power_svg.awk`](needs/power_svg.awk) draw the chart.
  - To redraw it:
    `awk -v n1=325 -v l1="..." -v n2=531 -v l2="..." -v xmax=3500 -f needs/power_svg.awk needs/site_power.tsv > out/needs_power.svg`,
    then `google-chrome --headless=new --hide-scrollbars --window-size=1000,542 --screenshot=out/needs_power.png file://$PWD/out/needs_power.svg`.
