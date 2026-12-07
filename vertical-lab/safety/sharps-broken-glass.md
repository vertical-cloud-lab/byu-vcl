# Sharps, broken glass, and a dropped vial of powder (#465, #303, PR #318)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

Asked on [#465](https://github.com/vertical-cloud-lab/byu-vcl/issues/465): where the vertical lab's sharps and glass
come from; how many sharps containers and broken-glass boxes it needs, where, and where they are emptied
([#368](https://github.com/vertical-cloud-lab/byu-vcl/issues/368)); and what happens when **a robot or a VLM drops a
glass vial of powder**: the cleanup, the kit, and who is allowed to do it.

This is one of a set of safety notes that will be combined with each other and with
[#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452) (eyewash, showers, extinguishers, PPE and gowning). It
stays on its own topic and points to the others where they meet. Anything physical is listed in
[`placements/sharps-broken-glass.tsv`](placements/sharps-broken-glass.tsv); no scene file is changed.

Nobody was contacted and nothing was ordered. It is planning, not a ruling: BYU Risk Management and Safety (RMS), the
fire marshal and a safety professional decide. Prices are list prices seen on 2026-12-01.

**What it builds on, not redone here:**
- [`notes/waste.md`](../notes/waste.md) (#368, PR #371): every waste stream, BYU's pickup route, the powder point, the
  chemical waste station at the fume hood, and BYU's own rules for broken glass and sharps.
- [`notes/floor_cleaning.md`](../notes/floor_cleaning.md) (#366): the NFPA 484 spill rules, the lab's vacuum SOP, and
  the rule that **a visible spill is a person's job**.
- [`notes/safety.md`](../notes/safety.md) (PR #379): the Class D extinguishers at every powder station and on every
  MiR250.
- PR #344's [`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md)
  (housekeeping, ignition control, "spill kits, and a waste accumulation area", remote operation),
  [`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md),
  [`utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/utilities.md) and
  [`sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/sites.md), and the stacked
  [`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md).

## Short answer

- **Four streams, not one bin.** Each one goes to a different place:
  1. **Clean broken glass** goes in a lined box marked "Broken Glass". A person tapes it shut and takes it to the
     outside dumpster. BYU doesn't recycle glass ([`waste.md`](../notes/waste.md#who-picks-it-up-and-how), from
     RMS's FAQ).
  2. **Blades and other sharps** go in a rigid, closable sharps container. BYU treats sharps as "always
     biohazardous" (same source), so RMS decides how a container of clean blades leaves.
  3. **Glass with powder or chemical on it** never goes in the Broken Glass box, which ends in a dumpster. Glass with
     powder goes in a **lidded 1 gal steel can** and joins the combustible-metal waste at the powder point. Glass with
     chemical residue goes to the chemical waste station. This stream is new: `waste.md` left "broken glass jars" out
     of its table.
  4. **Sharp metal** (machining chips, EDM wire, broken tensile halves, used inserts) is recycled scrap
     ([`waste.md`](../notes/waste.md#metal-to-reuse-or-recycle)). It needs tools and gloves to handle, not a sharps container.
- **Pipette tips aren't sharps** ([`waste.md`](../notes/waste.md#ordinary-trash-if-risk-management-agrees): ordinary
  trash if RMS agrees). They pierce bags, though, so they go in a lidded box rather than a loose bag.
- **How many, on round 11's floor (3,000 ft²):**
  - 2 Broken Glass boxes (hood, packaging) and 2 blade containers;
  - 3 dropped-vial kits on the existing B570 posts;
  - 2 steel cans at the powder point, and a can with tongs inside each of the 2 enclosures;
  - a tip box at the hood.

  In a **6,000-10,000 ft²** building, add the machining cell's set and a box at receiving.
  [§3](#3-how-many-and-where) has the details and [the bill](#the-bill) has the costs.
- **A dropped vial or jar of powder is a spill with glass in it, so a person cleans it up.**
  - **Robots:** the robot stops, stays where it is, fences off the spot and calls a person. It never picks up glass and
    never drives through it ([`floor_cleaning.md`](../notes/floor_cleaning.md): "The robot's part is to see the spill,
    keep away and call the person").
  - **The person** takes the glass out with tongs, then the bulk with a conductive scoop and a natural-bristle brush
    (NFPA 484 11.5.1). The residue goes to the family's Group E vacuum (11.5.2). It stays dry the whole way: no wet
    paper towel on aluminium.
  - **The waste** goes in a steel can, which waits at the powder point for RMS.
- **Inside a VLM it is a different job.** Only Kardex service or someone Kardex has trained does it, under lockout,
  with the array's gas suppression locked out. Debris on an upper tray of a 9.15 m unit is also a working-at-height
  job ([#455](https://github.com/vertical-cloud-lab/byu-vcl/issues/455),
  [#456](https://github.com/vertical-cloud-lab/byu-vcl/issues/456)).
- **Cheapest prevention:** plastisol-coated glass jars (the coating holds the pieces and most of the powder), plastic
  bottles for anything that rides a MiR, jars always in pockets, and the gripper's object detection set to stop a
  move that loses its object.

## The building this assumes

- **About 36 ft clear,** which a commercial broker on #343 called the usual maximum for this kind of building
  ([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/343#issuecomment-6837686929)). The VLMs are the
  model's **9.15 m units**, about 30 ft ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m. The 13 units of
  10.5 m for the 352 trays in the
  [height table](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/sites.md#height-is-a-variable-not-a-cut-off)
  in `sites.md` are PR #344's array at its own height.
- *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:* this note
  first said 10.5 m units and 58 trays. A jar can still fall several metres inside a unit; no item or count changes.
- **3,000-10,000 ft² of floor** (the [2026-11-28 request](https://github.com/vertical-cloud-lab/byu-vcl/issues/343#issuecomment-7236695997)).
  [`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md#short-answer):
  - 3,000 ft² holds round 11's floor and nothing else;
  - 6,000 ft² adds the EOS, the Meltio cell, a powder room, a plant room and receiving;
  - 10,000 ft² adds the array, if the building has a high bay;
  - on the same floor, two 9.15 m Shuttles hold about 48 trays (PR #344's slot rule, its 9.2 m row) against 14 at the
    3.95 m drawn before round 14.

**What that changes here.**
- A jar that falls inside a 9.15 m unit can fall several metres, not one, and its debris can rest on a tray far above
  the floor.
- More trays at the openings means more glass handed between trays and robots.
- The containers follow the **work areas**, not the floor area. A 3,000 ft² building has round 11's areas. The
  machining cell (#367) stands south of the south row, in the band the EOS and the Meltio cell take, so it is counted
  here from 6,000 ft² (ours). Until it is built, the cups and plugs are bought in, as chapter 1 already assumes
  ([`machining.md`](../notes/machining.md)).
- In a small building the chemical waste station, the powder point and the lab floor share one room. That makes the
  rule "unwanted material stays in the room where it was made" (RMS, in
  [`waste.md`](../notes/waste.md#the-waste-station-where-waste-waits-and-how-the-arms-and-mirs-move-it)) easy to keep.

## 1. Where sharps and glass come from

| Source | What it is | Where in the lab | How much | Its stream |
|---|---|---|---|---|
| **Powder and feedstock jars** | Clear glass, black caps ("Keep them all a normal black lid with transparent glass", [`alloy_print.md`](../notes/alloy_print.md)). Tray O: atomized lots, each run's five sieve fractions in jars of up to 125 mL. Tray N: feedstock jars of up to 500 mL, the elements and master alloys, with lids coloured by element ([`tray_plan.md`](../notes/tray_plan.md); [README](../README.md)). [`waste.md`](../notes/waste.md) names magnesium and an Al-Li master alloy among the lab's metals | Both stores are in Shuttle 2. Jars move by MiR250 + UR10e between the openings, the sieve cell, the Aconity, the doser and packaging | 753 jars in round 11 (489 lots, 264 feedstock), up to 1,506 with more racks. A lot's jar holds one fraction of a 300 g run ([`waste.md`](../notes/waste.md)). Ten a day is about 8 times the jar traffic ([`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#short-answer)) | Broken with powder in it: the **powder-glass can**. Broken and clean (new, or washed): the **Broken Glass box** |
| **20 mL vials** | Glass, 61 mm tall and 28 mm across ([`multidoser.md`](../notes/multidoser.md)): the doser's vials on tray B, the CubXL's stock vials (seawater, sulfide stock, 1 M HNO₃) in its 9-vial holder, and the powder-reactivity vial ([`cubxl_corrosion.md`](../notes/cubxl_corrosion.md)) | Trays A and B, at the openings | Not counted in the repo | With powder: the powder-glass can. With seawater, sulfide or acid: chemical waste, at the hood. Never mix the sulfide with the acid ([`waste.md`](../notes/waste.md)) |
| **Microscope slides** | Glass slides carrying polished coupons into the six OpenFlexure microscopes ([`instruments_char.md`](../notes/instruments_char.md)) | Their tray, at an opening | Not counted | Broken Glass box. The coupon is kept as the record, then scrapped as metal |
| **Pipette tips (#365)** | Plastic. The CubXL uses 3 new tips a spot and about 17 a night under its tip rule, dropped into a Ø 30 mm tip waste on its deck ([`cubxl_pipettes.md`](../notes/cubxl_pipettes.md), [`cubxl_corrosion.md`](../notes/cubxl_corrosion.md)); the OT-2 uses more for the ICP-MS dilutions | Tray A | Tens a night | **Not sharps.** Ordinary trash if RMS agrees, in a lidded tip box. A tip with visible powder goes in the metal pail |
| **Glassware at the hood** | Beakers and cylinders for Weck's reagent (made 25 mL at a time), the acid, the seawater ([`waste.md`](../notes/waste.md#solvents-and-chemicals)), and the IPA jars at the EDM's rinse ("clear glass", [`alloy_workflow.md`](../notes/alloy_workflow.md)) | Fume hood, south row; the EDM | Not counted | Empty ("under 3 % left", BYU; 40 CFR 261.7(b)(1)) and broken: the Broken Glass box. With residue: chemical waste |
| **Blades** | Utility knives at packaging and receiving; razor blades if carbon tape is cut by hand (SEM stubs, [`dal_workflow.md`](../notes/dal_workflow.md)); the BN station's scraper ([`atom_bn.md`](../notes/atom_bn.md)) and tray D's strike-off blade ([`alloy_powder.md`](../notes/alloy_powder.md)), which are kept tools; the needle gripper's four heads of 0.8 mm needles for the crucible insulation ([`atom_crucible.md`](../notes/atom_crucible.md)) | Packaging, the hood, the atomizer cell | A few a month | Blade container. The needle heads are a hazard while the gripper is being serviced: guard them when it is off the arm |
| **Machining chips (#367)** | About 6.4 kg a day at 67 pairs (1.5 kg Al, 4.9 kg OFE Cu, which comes off in "long tubular chips"), damp with the alcohol lubricant. A conveyor drops them into a bin per metal. People empty the bins and clear the chip jams (0.4 % of Al parts) ([`machining.md`](../notes/machining.md)) | Machining cell | 1.6 t a year at one a day | Scrap, kept clean and separate by metal |
| **Inserts and tools** | Carbide or PCD inserts, changed weekly for Cu and monthly for Al ([`machining.md`](../notes/machining.md)); drills | Machining cell | 60 or more a year (ours: weekly for Cu, monthly for Al) | A small labelled can, then carbide recycling or back to the vendor |
| **Wire EDM** | 0.25 mm brass wire, chopped into its bin, 51 kg a year at one a day ([`waste.md`](../notes/waste.md#metal-to-reuse-or-recycle)); cut edges on the sections | Wire EDM | | Brass scrap |
| **Metallographic prep and testing** | The EDM sections in place of a diamond saw, so there are no cut-off wheels ([`alloy_prep.md`](../notes/alloy_prep.md)). SiC papers and cloths go to the trash; the polishing slurry carries aluminium swarf ([`waste.md`](../notes/waste.md)); broken tensile halves have jagged fracture faces ([`alloy_workflow.md`](../notes/alloy_workflow.md)) | Trays F and E; the Instrons | | Specimens become scrap by family. The only glass here is the etch glassware, which is covered above |
| **Instruments** | The balance's glass top door (the doser design replaces it with an antistatic plate, [`multidoser.md`](../notes/multidoser.md)) and the XRD's zero-background silicon holder, which is brittle | Doser station, tray D | Rare | Broken Glass box if clean, otherwise the powder-glass can |

So the glass that matters is **in the powder route**. The jars and vials that break are most likely to have powder in
them, and the powder decides how they are cleaned up and where they go.

## 2. The streams, their containers, and where they are emptied

| Stream | What goes in | Container | Who empties it, and where it goes | Basis |
|---|---|---|---|---|
| **Clean broken glass** | Glass with no powder and no chemical residue: new jars, washed glassware, slides, empty bottles | Lined cardboard box marked "Broken Glass", benchtop or floor size | A trained person tapes it shut when it is ¾ full and takes it to the **outside dumpster**. Never custodial staff, and never the lab trash | BYU: broken glass in a box marked "Broken Glass" ([`waste.md`](../notes/waste.md#who-picks-it-up-and-how)); OSHA 1910.22(a)(3): walking-working surfaces kept "free of hazards such as sharp or protruding objects" |
| **Sharps** | Utility knife, razor and scalpel blades, needles | Rigid, puncture-resistant, closable container; a blade bank for utility blades | Closed when ¾ full. **RMS decides the route**: BYU says sharps are "always biohazardous", so ask whether clean blades go through its biohazard stream, the chemical pickup or the trash | BYU's FAQ ([`waste.md`](../notes/waste.md#who-picks-it-up-and-how)); 1910.22(a)(3) |
| **Glass with powder (new)** | A broken jar or vial with powder, the glass fines swept up with the powder, the cut-resistant gloves used for that cleanup | **1 gal unlined steel can, lid set on, not hammered tight**, one for each alloy family, labelled in words ("Al family alloy powder, lot …, with broken glass") | Carried to the **powder point** and stood beside its family's pail. It leaves with the next RMS pickup, which lists it ([`waste.md`](../notes/waste.md#who-picks-it-up-and-how)) | "Nothing powder-contaminated goes into ordinary trash" (DAL, in [`waste.md`](../notes/waste.md#ordinary-trash-if-risk-management-agrees)); the liners' "lid set on but not crimped" rule, so that trace hydrogen vents; glass would cut a liner or a bag |
| **Glass with chemicals** | Broken vials or glassware that hold seawater, sulfide stock, acid, Weck's reagent or IPA | A rigid, labelled container per class at the chemical waste station (RMS supplies containers, [`waste.md`](../notes/waste.md#who-picks-it-up-and-how)) | The day-shift person who already consolidates the bottles there ([`waste.md`](../notes/waste.md#the-waste-station-where-waste-waits-and-how-the-arms-and-mirs-move-it)) | Classes kept apart: the acid away from the sulfide, the oxidizer away from IPA ([`waste.md`](../notes/waste.md)) |
| **Plastic tips and tubes** | CubXL and OT-2 tips, 0.5 mL tubes | A lidded box at the hood's waste station. The deck's tip waste is emptied into it when tray A is at the opening, 5 m across the aisle | The person, with the trash, if RMS agrees; otherwise collected | [`waste.md`](../notes/waste.md#ordinary-trash-if-risk-management-agrees) |
| **Sharp metal** | Chips by metal; EDM wire; broken tensile halves; used inserts | Chips in a **lidded steel bin per metal**; inserts in a 1 qt can | To scrap recycling by metal and family ([`waste.md`](../notes/waste.md#metal-to-reuse-or-recycle)); inserts to a carbide recycler | Chips handled with a chip hook and gloves, never bare hands, never compressed air (1910.242(b), and never on metal powder); chips damp with alcohol are kept covered (ours; see questions) |

## 3. How many, and where

Each station's count is set by where the glass or blades are made, so nothing waits in an aisle. Scene coordinates
(mm, `setup_lab`'s floor) are in the [placements file](placements/sharps-broken-glass.tsv).

| Where | What | Why there |
|---|---|---|
| **The gap between the Shuttles** (x 1,415-2,215; the B570 on its post at (1,750, -1,150), [`safety.md`](../notes/safety.md#whats-in-the-lab-now)) | A dropped-vial kit on the B570's post, above the extinguisher. Nothing on the floor | Every jar, vial and slide changes hands at the two openings. The floor in front of them stays clear for Kardex's extraction table ([`safety.md`](../notes/safety.md)), and the B570 leaves 175 and 305 mm on either side in the gap, too little to reach a box behind it. So clean glass from the openings goes 5 m across the aisle to the hood's box |
| **The powder point** (x -6,220 to -4,505, y -1,222 to 490) | Two 1 gal steel cans, Al and Cu, beside their families' pails, which is where the filled cans wait. The west kit on the fire point's B570 post at (-5,150, -1,400) | The combustible-metal waste waits here ([`waste.md`](../notes/waste.md#the-waste-station-where-waste-waits-and-how-the-arms-and-mirs-move-it)); the kit covers the glovebox, the rePowder and the sieve cell |
| **The Aconity's post** (the B570 at (5,380, -1,250)) | The east kit | It covers the MIDI, its depowdering box, Shuttle 2's opening and the packaging station, 5.4 m away |
| **The fume hood** (x 890-2,110, south row) | East of the hood, in the 1.1 m before the DED: a floor-size Broken Glass box, the tip box and a blade container. RMS's containers for glass with chemicals go in the hood's cabinets | The etch glassware is here, and so is the chemical waste station, where a person already handles waste every day shift ([`waste.md`](../notes/waste.md#the-waste-station-where-waste-waits-and-how-the-arms-and-mirs-move-it)) |
| **The packaging station** (x 9,006-11,094) | A benchtop Broken Glass box and a blade container | Jars are filled, labelled and packed here; boxes are opened with knives |
| **Inside the glovebox and the depowdering box** | A 1 qt steel can with a lid and 300 mm tongs in each | Glass inside a box can cut its gloves and breach the inert atmosphere. The pieces stay inside until the box's next planned transfer out |
| **Machining cell** (x -5,055 to 357; 6,000 ft² and up) | Lidded steel chip bins (one per metal, plus a spare of each), 2 chip hooks, cut-resistant gloves, an insert can and a blade container | Chips, inserts and deburring blades |
| **Receiving** (6,000 ft² and up) | A floor-size Broken Glass box and a blade container | Deliveries arrive in glass and get opened with knives |
| **Each MiR250** | Nothing new. The B570 already rides there, and the MiR's payload has 3 kg of margin with a part held ([`out/safety.json`](../out/safety.json)) | The kit stays on the posts |

**Totals.** On round 11's floor (3,000 ft²): 2 Broken Glass boxes, 2 blade containers, 3 kits, 2 standing cans, 2 cans
inside the enclosures and 1 tip box. At 6,000-10,000 ft²: 3 boxes and 4 blade containers, plus the machining set.
**Ten a day** (7,500-9,500 ft² of lab floor alone) adds a kit at each further powder cell, by the same rule.

## 4. When a robot or a VLM drops a glass vial of powder

### What it is

A 20 mL vial, a 125 mL lot or a 500 mL feedstock jar breaks, and the floor or a tray ends up with:
- **glass:** shards, and fines mixed into the powder;
- **combustible metal powder:** Al-family powders are flammable solids that give off flammable gas with water (H228
  and H261, [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#3-safety-systems-wed-build-in)).
  Fine aluminium's minimum ignition energy is 3-5 mJ ([`floor_cleaning.md`](../notes/floor_cleaning.md)). Magnesium and the Al-Li master
  alloy in tray N are worse ([`waste.md`](../notes/waste.md#combustible-metal-fines-liners-filters-lpbf-leftovers-characterization-powder));
- **sometimes a toxic dust:** for example Cr-bearing alloys, Ni and Cu. That is for the respiratory program
  ([#453](https://github.com/vertical-cloud-lab/byu-vcl/issues/453)).

The two hazards pull in opposite directions:
- **Glass** is normally swept up and its fines picked up with a damp paper towel.
- **Aluminium powder must stay dry:** water makes hydrogen, and damp fines self-heat (PR 80, the AlSi10Mg SDS,
  [`waste.md`](../notes/waste.md)). The vacuum SOP also says "NEVER sweep".

NFPA 484 settles the order for both:
- the bulk first, with "conductive, nonsparking scoops and soft brooms as well as brushes that have natural fiber
  bristles" (11.5.1);
- a listed Class II, Group E vacuum for the residue only (11.5.2, 13.4.2; [`floor_cleaning.md`](../notes/floor_cleaning.md#the-rules-nfpa-660-484-652-the-nec-and-the-labs-sop)).

The glass is simply taken out before either step.

### Who may do what

| Who | May | May not |
|---|---|---|
| **The robots** (units 1 and 2, and unit 3 if it is built) | Stop. Hold position. Fence off the spot. Record it. Call the person. After the person has removed the glass and the bulk, unit 3 (or units 1 and 2, [option D](../notes/floor_cleaning.md)) may do the residue pass | Pick up glass or a broken jar. Drive through the spot. Resume the job. A drop is never auto-recovered |
| **A remote user** | See the alarm and the camera view | Clear the alarm or restart: that takes a local reset ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely)) |
| **A trained person on the floor** | The whole floor procedure below | Go inside a VLM, unless also Kardex-trained and under lockout |
| **Kardex service, or a person Kardex has trained** | A drop inside a Shuttle | |
| **RMS (EHS)** | Called for every drop, because the vacuum SOP says "For any visible layer on the floor: restrict access, ventilate, and call EHS" ([`floor_cleaning.md`](../notes/floor_cleaning.md)); takes the waste | |
| **Anyone else** (visitors, untrained students, custodial staff) | Leave the area | Touch anything |

**"Trained" means** all of these:
- the lab's powder SOPs (PR 80's vacuum SOP, DAL's lab-safety page);
- this procedure;
- PPE training (1910.132(f));
- the Class D extinguishers (1910.157(g));
- hazard communication (1910.1200).

Practise once a year on a mock spill of sand and broken plastic (ours). The training records belong to
[#454](https://github.com/vertical-cloud-lab/byu-vcl/issues/454).

### What the robot does (software; recommended, ours)

1. **Notice.**
   - The Robotiq 2F-85 reports whether it holds an object. A lost object in the middle of a move stops the arm.
   - The MiR250's mast camera sees the arm, the station and what the gripper holds
     ([`base_cameras.md`](../notes/base_cameras.md)). The bay camera sees the tray at the opening.
2. **Stop and hold.** The MiR doesn't drive away through the spot: wheels crush glass, spread powder and carry it to
   other trays.
3. **Fence it off.** The fleet software marks a forbidden zone 1 m round the spot, as unit 3 keeps 1 m from a visible
   spill ([`floor_cleaning.md`](../notes/floor_cleaning.md#the-persons-part-a-visible-spill)). Other units reroute
   or wait.
4. **Record and call.** It saves the frames and messages the on-call person with the jar's lot and contents from the
   store's record (`r8_store.py` tracks every jar). It marks the lot lost, which also keeps the hazardous-materials
   inventory honest ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)).
5. **Nothing resumes** until the person has cleaned up and reset it locally, and found out why the jar fell (the
   grip, a collision, a nest).

### What the person does on the floor

Before going in, look at the camera view: "The stream cameras let someone look before anyone walks in"
([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely)).

1. **Find out what it is.** Read the alloy family and the lot from the message or the jar's label, and read that
   SDS. Magnesium, the Al-Li master alloy and the Cr- and Ni-bearing powders get the strictest version of each step.
2. **Secure the area.**
   - Confirm the robots are stopped and the zone is on.
   - If an arm is still moving near the spot, use the emergency stop.
   - Put a cone and tape about 1 m round the spot. Sign: "Metal powder and broken glass. Do not walk through".
   - Stop drafts: shut nearby doors and keep fans off the spill.
   - Call RMS, as the SOP says.
3. **Have the fire point ready.** The station's B570 and the MiR's own are within reach
   ([`safety.md`](../notes/safety.md)). Class D agent or dry sand only, never water, CO₂ or ABC.
4. **Put on PPE.**
   - Nitrile gloves, with **ANSI/ISEA 105 cut level A4 or higher** gloves over them (1910.138(a): "severe cuts or
     lacerations").
   - Safety goggles, a cotton or FR lab coat (antistatic clothing, as the SDS asks), and closed shoes.
   - A respirator as the respiratory program says ([#453](https://github.com/vertical-cloud-lab/byu-vcl/issues/453)).
   - The general PPE rules are [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)'s; bonding and the
     person's own grounding are [#460](https://github.com/vertical-cloud-lab/byu-vcl/issues/460)'s.
5. **Take out the large glass with tongs, never by hand,** even gloved. It goes straight into the family's steel can,
   which has a conductive bag inside. OSHA's wording for contaminated glass is the practice to follow: "shall not be
   picked up directly with the hands ... using mechanical means, such as a brush and dust pan, tongs, or forceps"
   (1910.1030(d)(4)(ii)(D), the bloodborne-pathogen rule; it doesn't bind here, but it is the standard method).
6. **Take up the bulk next: the powder and the glass fines together.**
   - Use the family's conductive, non-sparking scoop and natural-bristle brush (NFPA 484 11.5.1).
   - Push the powder into the scoop in short, slow strokes. That is not the sweeping the SOP forbids, and it raises no
     cloud.
   - Tip it into the can's bag.
7. **Then the residue,** with that family's Group E vacuum (the 118EXP at the powder point; NFPA 484 11.5.2), or by
   unit 3's pass.
   - The liner may now hold glass slivers. Seal it wearing cut-resistant gloves and write "contains glass" on its
     label.
8. **Check.** Shine a flashlight low across the floor to catch slivers. The floor must not stay "obscured" by dust
   (NFPA 484 11.4.1), which is the colour check [`floor_cleaning.md`](../notes/floor_cleaning.md) gives the camera.
9. **Never:**
   - water or a damp towel on Al-family powder;
   - an ordinary vacuum;
   - compressed air;
   - a plastic broom.
   One procedure for every family, so Cu-family spills (no hydrogen) are cleaned dry too.
10. **Pack it up.**
    - Twist the bag shut and set the lid on the can, not hammered tight.
    - Label it in words: the family, the lot, "with broken glass", the date (RMS's labels name every component in
      English).
    - Carry it to the powder point, beside its family's pail.
    - The used gloves and wipes go in the can or the metal pail, never the trash.
11. **Record it.**
    - The log and RMS's pickup request ([`waste.md`](../notes/waste.md#who-picks-it-up-and-how)).
    - A near-miss report.
    - The cause fixed before the job restarts.
    - The kit restocked the same day.
12. **If someone is cut,** stop the cleanup, use the first-aid kit (1910.151(b); the kits are #452's and
    [#463](https://github.com/vertical-cloud-lab/byu-vcl/issues/463)'s), and report it.

**Glass with no powder** (a slide, a clean vial) is the ordinary case: tongs, brush and pan, a damp towel for the
fines, the Broken Glass box.

**Inside the glovebox or the depowdering box:** use the tongs inside it, put the pieces in its can, and check the
gloves for cuts before the next use. The can comes out through the antechamber with the box's next planned transfer.

### When it happens inside a VLM

How a jar could fall inside: it isn't seated in its pocket, or it rides too high for its slot. Racks with a pocket for
each jar ([`multidoser.md`](../notes/multidoser.md): `props.pocket_block`) and Kardex's height check at the opening
([README](../README.md)) make it rare. Nobody has asked Kardex how rare.

1. **The unit stops,** on its own fault or by hand. **Don't run trays to shake it loose:** moving trays grind glass
   into the powder, and the column's drives are not rated for metal dust.
2. **Lock it out** ([#455](https://github.com/vertical-cloud-lab/byu-vcl/issues/455)). That includes the array's gas
   suppression, which needs "a lockout for maintenance"
   ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen)).
   A powder cloud inside a unit may also trip its aspirating smoke detection, which would start that suppression:
   ask Kardex and Fike.
3. **Kardex service, or a person Kardex has trained,** works through the service door:
   - The fallen jar is found from the store's record, which shows the missing jar's tray.
   - Debris on an upper tray of a 9.15 m unit is a working-at-height job
     ([#456](https://github.com/vertical-cloud-lab/byu-vcl/issues/456)).
   - Whether going into the column is a permit-required confined space (1910.146) is a question below.
4. **Clean the trays at the opening.** Once the column is clear, bring each tray below the drop to the opening one at
   a time. Look at each with the bay camera, which sees 94 % of a presented tray
   ([`tray_plan.md`](../notes/tray_plan.md)). Clean each one by the floor procedure.

### The kit (one per powder area; on the B570's post, above it)

A wall cabinet or bag, its bottom over 1.15 m so the extinguisher's hose top (1,044 mm,
[`out/safety.json`](../out/safety.json)) and its clear zone stay free:
- the procedure on one card;
- cut-resistant gloves (A4 or higher, two pairs in each of two sizes), nitrile gloves, goggles, and the respirators
  the program names;
- 300 mm plastic tongs;
- a conductive non-sparking scoop and a natural-bristle brush **for each family**, labelled with the family's colour
  ([`colour_coding.md`](../notes/colour_coding.md)). The lab has already ordered a StaticTec STS1345 ESD brush and
  dustpan ([`floor_cleaning.md`](../notes/floor_cleaning.md));
- two 1 gal unlined steel cans with lids (Al, Cu), each with a conductive bag inside, and spare bags;
- labels and a marker;
- a flashlight;
- two cones, barrier tape and the sign.

Not in the kit: paper towels, water, a dustpan for general use, or any vacuum.

## 5. Making drops rarer and smaller (recommended, ours)

- **Plastisol-coated glass jars** for the stores, bought as jars are bought. The coating "retains contents if the
  bottle is accidentally broken" (DWK). They come in clear, so the look stays the same: a 500 mL clear coated jar
  ([DWK W217928](https://www.dwk.com/wheaton-safety-coated-straight-sided-jar-clear-poly-vinyl-lined-500-ml-w217928)),
  or about $6-8 a coated jar ([Flinn AP4378](https://www.flinnsci.com/bottle-wide-mouth-glass-pvc-coated-500-g500-ml/ap4378),
  amber). Whether the coating charges differently from bare glass is for the dust hazard analysis (#460).
- **Plastic (HDPE or PP) for anything that rides a MiR** where the chemistry allows: the waste bottles, the IPA jars,
  the seawater. Coated glass where it doesn't.
- **A jar travels in a pocket**, in a rimmed tray on the MiR's deck, never only in the gripper while the base drives.
  The waste bottles already ride that way ([`waste.md`](../notes/waste.md#the-waste-station-where-waste-waits-and-how-the-arms-and-mirs-move-it)).
- **The 2F-85's object detection** checked on every grasp and every move, and any regrasp logged.
- **Lids on while moving.** The doser and sieve stations open a jar only in their own nests.

## The bill

| Item | Required or recommended | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| Broken Glass box, lined (floor size) | **Required at BYU** (glass goes in a box marked "Broken Glass", RMS FAQ in [`waste.md`](../notes/waste.md#who-picks-it-up-and-how)); OSHA 1910.22(a)(3) | 1 (2 from 6,000 ft²) | East of the fume hood; receiving | $79-85 ([Flinn AP8830](https://www.flinnsci.com/glass-disposal-container-floor-model/ap8830)) | A box every few months; 5 min to tape and carry to the dumpster |
| Broken Glass box, benchtop | Required at BYU, as above | 1 | Packaging | $59-65 ([Flinn AP8829](https://www.flinnsci.com/glass-disposal-container-benchtop-model/ap8829/)); 6 for $79 (Scienceware, [School Specialty](https://www.schoolspecialty.com/scienceware-glass-disposal-box-for-benchtop-model-small-2-mil-thickness-12-lb-cardboard-polypropylene-clear-pack-of-6-581598)) | As above |
| Blade container (blade bank) | **Required at BYU** (sharps in a sharps container; RMS sets the route); 1910.22(a)(3) | 2 (4 from 6,000 ft²) | Fume hood; packaging; receiving; machining cell | $16 ([Uline H-839](https://www.uline.com/Product/Detail/H-839/Utility-Knives-and-Cutters/Blade-Disposal-Container)); $19 for 1,000 blades ([Uline S-18775](https://www.uline.com/Product/Detail/S-18775/Blades-and-Dispensers/Jumbo-Blade-Disposal-Container)); 1 qt sharps containers $42 for 10 ([Uline S-15307](https://www.uline.com/Product/Detail/S-15307/First-Aid/Sharps-Container-1-Quart)) | One a year each; RMS's route |
| 1 gal unlined steel can with lid, for glass with powder | Recommended (ours; "nothing powder-contaminated" in the trash, DAL; glass cuts liners) | 2 standing + 2 in each kit, so 8, and a carton in stock | Powder point; kits | $156 for 34 ([Uline S-7342](https://uline.com/product/detail/S-7342)), about $4.60 each | Used per drop; leaves with RMS's pickup |
| Dropped-vial kit (contents in [§4](#the-kit-one-per-powder-area-on-the-b570s-post-above-it)) | The tools are **required** for any combustible-metal spill (NFPA 484 11.5.1); the kit is recommended (ours); "spill kits" ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#chemicals)) | 3 (+1 per added powder cell) | B570 posts: fire point (-5,150, -1,400), VLM gap (1,750, -1,150), Aconity (5,380, -1,250) | About $150-300 each (ours: a wall cabinet, cones, tape and sign, a scoop and brush per family, a flashlight, bags, labels; the gloves, cans and tongs are in their own rows) | Monthly look, with the extinguisher's monthly check (1910.157(e)(2)); restock after each use |
| Cut-resistant gloves, ANSI/ISEA 105 A4+ | **Required** where cuts are a hazard: 1910.132(d) hazard assessment and 1910.138(a) | 4 pairs per kit (two sizes) and a box of 12 at packaging; from 6,000 ft², a box of 12 each at the machining cell and receiving | Kits; packaging; machining; receiving | $11.69 a pair ([BDG on Zoro](https://www.zoro.com/bdg-cut-resistant-coated-gloves-cut-level-a4-nitrile-sandy-s-1-pr-99-1-9778-7-k/i/G201843748/)) to $28.55 ([Ansell 97-505](https://www.zoro.com/ansell-cut-resistant-coated-gloves-a4-cut-level-nitrile-s-1-pr-97-505/i/G0063752/)) | About a pair a month per person handling chips or blades; powder-soiled pairs go to the can |
| Plastic tongs, 300 mm | Recommended, as 1910.1030(d)(4)(ii)(D)'s method | 1 per kit + 1 in each enclosure = 5 | Kits; glovebox; depowdering box | About $10-20 each (lab suppliers; not priced here) | None |
| 1 qt steel can with lid, inside each enclosure | Recommended (ours: glass cuts glovebox gloves) | 2 | Floor glovebox; MIDI depowdering box | A few dollars ([Uline S-7343](https://www.uline.com/Product/Detail/S-7343/Hazardous-Materials-Packaging/Unlined-Metal-Paint-Can-with-Lid-1-Quart)) | Out with the box's next transfer |
| Lidded tip box | Recommended (tips aren't sharps, but they pierce bags; [`waste.md`](../notes/waste.md#ordinary-trash-if-risk-management-agrees)) | 1 | East of the fume hood | A benchtop glass box serves, $59-65 (Flinn, above) | Emptied with the trash, if RMS agrees |
| Lidded steel chip bins, one per metal plus a spare of each | Recommended (ours; chips damp with alcohol; NFPA 484's machining and storage text to be checked) | 4 | Machining cell | $24 each, sold by 5 ([Uline S-7344](https://www.uline.com/Product/Detail/S-7344/Hazardous-Materials-Packaging/Steel-Pail-with-Lid-5-Gallon), the powder point's pail) | Emptied daily or so (6.4 kg of chips a day at 67 pairs, [`machining.md`](../notes/machining.md)) |
| Chip hooks | **Required in effect:** no compressed air (1910.242(b)) and no hands; guarding against flying chips (1910.212(a)(1)) | 2 | Machining cell | $30-45 ([Penn Tool CP450/CP660](https://penntoolco.com/precise-chip-removal-tools)) | None |
| Used-insert can, labelled | Recommended (ours) | 1 | Machining cell | A few dollars (Uline S-7343, above) | Sent to a carbide recycler a few times a year; carbide scrap pays |
| Plastisol-coated jars | Recommended (ours) | 753 when bought (264 × 500 mL, 489 × 125 mL); 1,506 with more racks | Trays N and O | About $6-8 each ([Flinn AP4378](https://www.flinnsci.com/bottle-wide-mouth-glass-pvc-coated-500-g500-ml/ap4378); [DWK](https://www.dwk.com/wheaton-safety-coated-straight-sided-jar-amber-poly-vinyl-lined-500-ml-w217964), $95 for 12) | None; they replace plain jars |
| First-aid kit with laceration supplies | **Required:** 1910.151(b); ANSI/ISEA Z308.1-2021 | Combined with #452 and #463 | By the lab door; machining cell | $88 for a Class B kit ([First Voice on Zoro](https://www.zoro.com/first-voice-2021-ansi-standard-first-aid-kit-25-50-people-ansi-2021-class-b/i/G022631050/)) | Monthly check, restock |
| Robot response to a drop (lost-grip stop, forbidden zone, call, lot marked lost, local reset) | Recommended (ours); part of every cell's risk assessment (R15.06, R15.08: [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#robots-and-machines)) | Fleet-wide | Software | Integration time, a few days (ours) | Test it in the yearly drill |
| Training and a yearly drill | **Required:** 1910.132(f), 1910.157(g), 1910.1200(h) | Everyone allowed to clean up | | Staff time | About 1 h per person a year, plus the drill |
| Inside-a-VLM procedure | Recommended; lockout under 1910.147 (#455) | Every Shuttle | Shuttles | Kardex service rates (quote) | Only after a drop |

**Roughly:** about $1,500 for round 11's floor, and about $600 more for the machining cell and receiving (ours, from the
rows above). Coated jars cost about $4,500-6,000 for all 753; plain jars cost less, and the difference wasn't priced.

## Questions for a safety professional or the fire marshal

1. **Is every dropped jar or vial of Al-family powder a call to RMS?** The vacuum SOP says so for "any visible layer".
   Or may trained staff clean up below an agreed amount and report afterwards? And what does "ventilate" mean for a
   powder spill, when a fan would raise dust?
2. **Is the powder-glass can acceptable?** That is, glass with powder in a conductive bag inside a 1 gal steel can, its
   lid set on but not crimped. May it wait beside the family's pail until the pickup, or must it go into RMS's *Solid
   Material* bucket?
3. **Clean blades.** BYU says sharps are always biohazardous. Do blade banks of clean utility and razor blades go
   through the biohazard stream, the chemical pickup, or the trash?
4. **The method with glass in it.** Is scoop and natural-bristle brush (NFPA 484 11.5.1) acceptable alongside the SOP's
   "NEVER sweep"? May a Group E vacuum take residue with glass slivers in it, and does that liner need handling of its
   own?
5. **Static.** Should the cut-resistant gloves be static-dissipative? Do plastisol-coated jars charge differently from
   bare glass, for the dust hazard analysis?
6. **A jar broken inside a 9.15 m Shuttle.** Is going into the column a permit-required confined space (1910.146), with
   the gas suppression locked out? Does a powder cloud trip the aspirating detection? Does Kardex allow anyone but
   its own service inside?
7. **Chips.** Must alcohol-damp Al and Cu chips stand in covered steel bins, and for how long before recycling? Which
   NFPA 484 machining and storage requirements apply to this cell?
8. **Who is trained enough** to clean up glass with powder in it, and does a student need more than this procedure,
   the vacuum SOP and PPE training?

## Sources

- **This repo** (PR #318's branch): [`notes/waste.md`](../notes/waste.md), [`notes/floor_cleaning.md`](../notes/floor_cleaning.md),
  [`notes/safety.md`](../notes/safety.md), [`out/safety.json`](../out/safety.json), [`notes/tray_plan.md`](../notes/tray_plan.md),
  [`notes/machining.md`](../notes/machining.md), [`notes/cubxl_pipettes.md`](../notes/cubxl_pipettes.md),
  [`notes/cubxl_corrosion.md`](../notes/cubxl_corrosion.md), [`notes/multidoser.md`](../notes/multidoser.md),
  [`notes/instruments_char.md`](../notes/instruments_char.md), [`notes/alloy_print.md`](../notes/alloy_print.md),
  [`notes/alloy_workflow.md`](../notes/alloy_workflow.md), [`notes/alloy_prep.md`](../notes/alloy_prep.md),
  [`notes/atom_crucible.md`](../notes/atom_crucible.md), [`notes/base_cameras.md`](../notes/base_cameras.md),
  [`notes/colour_coding.md`](../notes/colour_coding.md), [`powder_point.py`](../powder_point.py) (the point's layout).
- **PR #344 and the branch stacked on it:** [`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md),
  [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md),
  [`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/utilities.md) (nothing
  here needs a utility beyond what it lists),
  [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/sites.md),
  [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md).
- **BYU:** RMS's FAQ and ULM procedures, as read for [`waste.md`](../notes/waste.md#sources) (BYU's pages refuse
  scripts; check them from campus).
- **Rules:** OSHA 29 CFR 1910.22(a)(3), 1910.132(d) and (f), 1910.138(a), 1910.146, 1910.147, 1910.151(b),
  1910.157(e)(2) and (g), 1910.212(a)(1), 1910.242(b), 1910.1030(d)(4)(ii)(D) (as practice), 1910.1200(h); 40 CFR
  261.7(b)(1); NFPA 484 (2022) 11.4.1, 11.5.1-11.5.2, 13.4.2, as quoted in [`floor_cleaning.md`](../notes/floor_cleaning.md);
  ANSI/ISEA 105-2016 (cut levels A1-A9); ANSI/ISEA Z308.1-2021 (first-aid kits).
- **Vendors** (list prices, 2026-12-01): those linked in the bill.
