# A chemical hygiene plan for the vertical lab, and what goes with it

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

*If we were to build the vertical lab* in the [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303)
visualizations ([PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318)) in one of the
[#343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343) buildings:
- Does OSHA's Laboratory Standard (29 CFR 1910.1450) apply to it, or do the general industry rules?
- What would its chemical hygiene plan say?
- How would it keep its chemical inventory, safety data sheets (SDSs), container labels and training records?

Asked on [#454](https://github.com/vertical-cloud-lab/byu-vcl/issues/454). It is one of a set of issues opened together,
one per standard lab item the design doesn't cover yet, to be combined later. So this page keeps to the plan and its
records, and leaves the hardware to the others: [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)
eyewashes, showers, extinguishers, PPE and gowning; [#453](https://github.com/vertical-cloud-lab/byu-vcl/issues/453)
respirators; [#457](https://github.com/vertical-cloud-lab/byu-vcl/issues/457) flammable and corrosive storage;
[#458](https://github.com/vertical-cloud-lab/byu-vcl/issues/458) gas cylinders;
[#461](https://github.com/vertical-cloud-lab/byu-vcl/issues/461) exhausted enclosures and tray-dock exhaust;
[#467](https://github.com/vertical-cloud-lab/byu-vcl/issues/467) egress, door cards and the fire department's key box;
[#468](https://github.com/vertical-cloud-lab/byu-vcl/issues/468) visitors;
[#469](https://github.com/vertical-cloud-lab/byu-vcl/issues/469) exposure monitoring and medical surveillance.
Anything physical this page needs is listed in [`placements/chemical-hygiene-plan.tsv`](placements/chemical-hygiene-plan.tsv)
for the combining step, not added to the scenes.

**The building assumed:** 3,000-10,000 ft² (the 2026-11-28 request on #343) at about 36 ft clear (the Newmark feedback
on #343), with the vertical lift modules (VLMs, the Kardex Shuttles) at the model's 9.15 m, about 30 ft
([`vlm.py`](../vlm.py) `UNIT_H`, [`kardex_height.md`](../notes/kardex_height.md)). The 10.5 m units in
[`sites.md`'s height table](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/sites.md#height-is-a-variable-not-a-cut-off)
are PR #344's 13-unit array at its own height.
[`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)
lays out three such buildings (3,000, 6,000 and 10,000 ft²). The plan barely depends on which: the size changes how
many entrances need an SDS station (§4), and little else. The height matters in one way: a 9.15 m Shuttle holds about
three and a half times the trays of the 3.95 m one #318 drew before round 14 (48 against 14 in two units, by PR #344's
slot rule at 9.2 m), and every tray's chemicals count against the control area the Shuttle
stands in, since "one Shuttle can't be split between them"
([`small-high-bay.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md#what-changes-when-the-building-is-small)).
The inventory's limit check (§3) is what keeps that honest. Nobody handles a tray at height: the Shuttle brings it to
the access opening. *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear
roof:* this paragraph first said 10.5 m units and four times the trays; nothing else in the plan depends on it.

Read from this repo and public pages on 2026-12-01. **Nobody was contacted and nothing was ordered.** This is planning
research, not legal or safety advice: a safety professional (BYU Risk Management and Safety, if BYU runs the lab), UOSH
and the fire marshal would settle each point. *Ours* marks our own estimates.

## Short answer

- **The Lab Standard covers the lab's chemistry, not its powder plant** (§1).
  - **Laboratory use:** the two hoods (Weck's tint etch; the ICP-MS station's HNO₃, HCl and aqua regia), the OT-2 and
    CubXL electrolytes, the doser's charges, the characterization and metallography trays, and resin printing.
  - **General industry**, meaning hazard communication (1910.1200) and the rest of subpart Z: the atomizer, its coating
    hood and sieving, the metal printers, machining and the EDM, the jar store and the gases. They make powder
    and parts the way production does, in machines rather than containers one person handles.
  - This is the line [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#uosh-which-parts-of-29-cfr-1910-matter)
    already drew, now station by station.
  - **Robots don't take the lab out of scope:** people still refill, unjam, clean and service everything, so the plan
    is written around those moments.
- **Write one plan for the whole floor:** the chemical hygiene plan for the lab-use stations, which is also the written
  hazard communication program for the rest. If BYU runs the lab, it supplements BYU Engineering's 2024 lab safety
  plan and chemical hygiene plan (already in this repo), with SOPs on BYU's template.
- **The skeleton** (§2): about 14 SOPs written around the human touchpoints; control criteria that start from the
  substitutions the design already made (no HF anywhere); continuous monitors and annual tests on both hoods, with
  stricter rules for the ductless hood on tray M, which returns its air into the VLM; a prior-approval list the job
  queue enforces; a named clinic for medical consultation; a chemical hygiene officer.
- **The inventory is mostly built** (§3). The jar store already records all 1,506 jars by seat, and the bay's camera
  takes stock whenever a tray is presented. Add the liquids, gases and consumables at a receiving step (*no SDS, no
  entry*), plus hazard fields on every record. The same records then give hazard communication's list, the fire
  code's inventory statement by control area, the Tier II totals, the labels, and a check that refuses a run past a
  room's limit.
- **SDSs** (§4): one library tied to the inventory, on a tablet at each entrance (one station in 3,000 ft², three in
  6,000-10,000 ft²), by QR code at every tray, hood and cabinet, and in the remote dashboard, with paper at the powder
  room and for the fire department.
- **Labels** (§5): printed from the inventory record for every secondary container. Powder the lab makes is a chemical
  "developed in the laboratory", and a lot sent elsewhere needs a full SDS and label.
- **Training** (§6) by role: operator, student, remote operator, visitor and maintenance. Remote operators touch
  nothing but start what others meet, so the job queue only takes jobs their training covers.
- **What exists** (§7): only three SDSs in all three repos, and the AlSi10Mg one is another vendor's stand-in for
  the powder the lab actually holds. BYU Engineering's 2024 plan, its SOP template and hazard forms are here, and
  DAL's SOPs sit in open pull requests, none signed off. BYU's plan has no chemical hygiene officer, hood checks,
  prior-approval list or annual review: the parts §2 drafts.
- **Cost** (§9): mostly people's time. About 100-190 h to finish the plan and its SOPs, 3-6 weeks of software
  for the inventory, then 2-4 h a week for the chemical hygiene officer. About $5,000-9,000 of hardware (SDS stations, a
  label printer, an anemometer, hood monitors where the hoods lack them), $800-2,000 a year of hood tests, and $0-1,800
  a year if an inventory or SDS service is bought rather than built.

## 1. Does the Lab Standard apply?

**What it covers.** The Lab Standard applies to "all employers engaged in the laboratory use of hazardous chemicals"
((a)(1)), and *laboratory use* needs all four of these ((b)):
1. "Chemical manipulations are carried out on a 'laboratory scale'", which means containers "designed to be easily and
   safely manipulated by one person", and "excludes those workplaces whose function is to produce commercial quantities
   of materials";
2. "Multiple chemical procedures or chemicals are used";
3. "The procedures involved are not part of a production process, nor in any way simulate a production process";
4. "Protective laboratory practices and equipment" are "available and in common use".

Where it applies, it takes the place of most of subpart Z for that work but keeps the exposure limits ((a)(2), (c)).
Where it doesn't, the employer "shall comply with the relevant standard in 29 CFR part 1910, subpart Z, even if such
use occurs in a laboratory" ((a)(3)(i)). For most chemicals here that means hazard communication, 1910.1200
([eCFR](https://www.ecfr.gov/current/title-29/section-1910.1450)).

**OSHA's own reading settles the two hard cases:**
- **Pilot plants and production-like work are out.** The 1990 preamble: "pilot plant operations are typically closely
  connected with production processes. Such operations would fall outside the scope of the standard", though "a blanket
  exemption for pilot plants is inappropriate" (55 FR 3311-3312,
  [govinfo](https://www.govinfo.gov/content/pkg/FR-1990-01-31/pdf/FR-1990-01-31.pdf)). And in 1991: "Most quality
  control laboratories and pilot plants would not qualify for coverage because they simulate or are related to the
  production process", while bench-scale work on process substitutes is research and covered
  ([1991-02-08](https://www.osha.gov/laws-regs/standardinterpretations/1991-02-08)).
- **Automation is in.** The final rule dropped the requirement that containers be handled by hand, because "laboratory
  work frequently involves automated procedures. It was not OSHA's intention to exclude such operations from coverage"
  (55 FR 3316).

**In Utah, UOSH enforces both.** Utah adopts 29 CFR 1910 by reference, now the July 1, 2025 edition with the 2026
hazard communication corrections (R614-1-4, amended effective 2026-05-22,
[filing](https://rules.utah.gov/wp-content/uploads/b20260415.pdf); see also
[`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what)).
Two Utah rules go further and belong in the plan:
- **Flammable solids, R614-4-1** ([LII](https://www.law.cornell.edu/regulations/utah/Utah-Admin-Code-R614-4-1)), which
  the facility docs don't list. In "the processing of metal powders", "floor surfaces shall be electrically conductive
  and employees shall be equipped with conductive footwear"; aluminium and magnesium powders are "stored in tightly
  sealed containers and shall be brought to ambient temperatures prior to opening"; a "flame permit system" governs
  spark- or flame-producing devices; dust collectors go "outdoors or in detached rooms". #460 (grounding and bonding)
  and #463 (hot work) should take these up.
- **Reporting, R614-1-5** ([LII](https://www.law.cornell.edu/regulations/utah/Utah-Admin-Code-R614-1-5)): UOSH must be
  told "within 8 hours" of any fatality, serious injury or "occupational disease incident", and people are instructed
  "in a language and vocabulary that the employees can understand".

**`zoning-and-safety.md` already drew the line** ([§2, "UOSH"](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#uosh-which-parts-of-29-cfr-1910-matter)):
"Atomizing, printing, bulk powder and bulk gases fall under hazard communication", and the etching and polishing bench
"may count as a laboratory". Since then the design has added an ICP-MS station with its own acid hood
([`notes/icpms.md`](../notes/icpms.md), round 14), so here is the same line drawn station by station:

| Station (where in #318) | What is handled | Lab scale? | Production, or simulating it? | Reading |
|---|---|---|---|---|
| **The fume hood** (floor; Labconco 4 ft, 440 CFM): metallography's tint etch | Weck's reagent (KMnO₄ and NaOH in water), mixed fresh, about 25 mL a session; the 1 M HNO₃ diluted from concentrate "in the fume hood only"; IPA rinses ([`r8_store.py`](../r8_store.py), [`notes/cubxl_corrosion.md`](../notes/cubxl_corrosion.md)) | yes: bottles and dishes | no | **Lab Standard** |
| **The ICP-MS station** (floor, south row's east end): its 6 ft trace-metals hood on an acid cabinet | HNO₃ and HCl in 1 L PFA bottles, aqua regia for the copper alloys, a graphite hot block to 450 °C, 2 % HNO₃ dilutions; no HF ([`notes/icpms.md`](../notes/icpms.md)) | yes | no: analysis | **Lab Standard** |
| **Tray A: the OT-2 and the CubXL** | mL of 1 M and 2 % HNO₃, artificial seawater, seawater with sulfide (from Na₂S, kept away from acid), NaCl solutions, a metals standard, in 20 mL vials and 0.5 mL tubes ([`notes/cubxl_corrosion.md`](../notes/cubxl_corrosion.md)) | yes | no | **Lab Standard** (a robot handles; people refill and maintain) |
| **The multi-doser and vacuum press** (tray B) | elemental and master-alloy powders (Si, AlSi10Mg, Ni, Cu) dosed into Al and Cu cups ([`notes/alloy_charge.md`](../notes/alloy_charge.md)) | yes: jars of 30-500 mL | no: research charges | **Lab Standard**, with the combustible-dust controls that apply everywhere |
| **Characterization and metallography trays** (D, E, F, K, L, M: SEM, XRD, XRF, particle size, VHX, polisher, furnace, mount press, quench, the tray glovebox) | gram samples, alumina and OP-U suspensions, phenolic mounting powder; ethanol or methanol for ultrasonic cleaning ([`notes/alloy_prep.md`](../notes/alloy_prep.md)) | yes | no | **Lab Standard** |
| **Resin printing** (two Form 4s, Form Wash and Cure) | photopolymer resin cartridges; "several litres" of IPA in the Form Wash | yes | not really: fixtures for the lab | **Lab Standard**, read conservatively |
| **The PCB line** (reflow, stencil, LumenPnP) and the FDM printers | solder paste, flux; filament | yes | a small assembly line | **Either.** Treat as hazard communication; the plan covers it anyway |
| **The atomizer** (AMAZEMET rePowder), its boron-nitride coating hood, its sieving cell (IPA sieve wash) and the packaging bench | melts of 300 g (684 g for promoted alloys) under argon ([`notes/waste.md`](../notes/waste.md)), then fines and sieve fractions; BN spray (propane and butane), ethanol and acetone in the coating hood ([`notes/atom_bn.md`](../notes/atom_bn.md)) | the jars are, the machine isn't | **yes: it is a powder-making machine**, whatever the batch size | **Hazard communication** (general industry) |
| **The metal printers:** LPBF (the Aconity MIDI, the two SnowPods on tray I; the EOS M 400-4 for scale-up), the powder DED, the Meltio cell | powder in machine hoppers and cartridges (the SnowPods' 316L comes sealed; the EOS's "by the 100 kg"); the Meltio cell feeds wire | no | **yes: the production processes the lab is trying alloys for** | **Hazard communication** |
| **The wire EDM and machining** (#367's charge cups, with IPA cleaning) | dielectric water and resin, cutting fluid, IPA | partly | yes: machining | **Hazard communication** |
| **The jar store** (trays N, O, P and Q in the Shuttles), receiving, the powder room or cabinets | stock in closed jars: about 80 kg of powder for 753 jars ([`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#short-answer)), and the store has since doubled to 1,506 ([`notes/tray_plan.md`](../notes/tray_plan.md)) | storage, not use | | **Hazard communication**, and the fire code |
| **Gases** (the argon manifold or microbulk tank, the N₂ generator, helium, forming gas, the ICP-MS's 180 L liquid-argon dewar) | cylinders, dewars, piping | | utilities | **Hazard communication**, and 1910.101 for cylinders (#458) |

**What the split means in practice:**
- **Hazard communication reaches the lab-use areas too, in part.** In laboratories it asks only that incoming labels
  stay on, SDSs are kept and readily accessible, and people are trained (1910.1200(b)(3)), and the Lab Standard repeats
  the first two ((h)(1)).
- **The general-industry areas need all of hazard communication:** a written program with a list of the hazardous
  chemicals present, workplace labels, SDSs and training (1910.1200(e)-(h)).
- **So write one document for the whole floor:** a chemical hygiene plan for the lab-use stations that is also the
  written hazard communication program for the rest, run the same way everywhere. People move between the hood and the
  atomizer in the same hour; two rulebooks would be followed as one anyway. OSHA accepts a comprehensive plan "if all
  requirements of the Laboratory Standard … are met"
  ([1991-04-24](https://www.osha.gov/laws-regs/standardinterpretations/1991-04-24)), and a plan folded into other
  manuals "as long as ALL information in 29 CFR 1910.1450 is covered, easily identified and readily accessible"
  ([1990-09-07](https://www.osha.gov/laws-regs/standardinterpretations/1990-09-07)). If BYU runs the lab it is a
  lab-specific supplement to BYU Engineering's 2024 lab safety plan and chemical hygiene plan, already in this repo
  (§7).
- **The two rules also draw "hazardous" differently.** The Lab Standard's hazardous chemical is one classed as a health
  hazard or simple asphyxiant ((b)), so on the definition's face argon counts and a powder that is only a flammable
  solid does not; hazard
  communication covers physical hazards too. One plan avoids having to decide, container by container, which rule a
  jar falls under.
- **Robots don't take the lab out of scope.** OSHA meant automated work to be covered (above), and the exclusion for
  uses "which provide no potential for employee exposure" ((a)(3)(ii)) gives dip-and-read tests and commercially
  prepared kits as its examples. Here people refill the doser and the OT-2, clear jams, change filters, clean up
  spills and service every machine. The plan is written around those moments, not around the robots' routine.
- **Powder the lab makes is a chemical "developed in the laboratory".** Where its composition is known, the employer
  decides whether it is hazardous and trains people on it ((h)(2)(i)). An atomized lot sent to another lab or a
  partner makes the lab its manufacturer: it then needs a full SDS and a shipping label under hazard communication
  ((h)(2)(iii); 1910.1200(b)(3)(iv)), and DOT rules for the powder
  ([`zoning-and-safety.md` §2, "Shipping"](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what)).
- **Students and remote operators.** OSHA covers employees. A 1999 letter is titled "OSHA coverage does not extend to
  unpaid students" ([1999-03-05](https://www.osha.gov/laws-regs/standardinterpretations/1999-03-05)), and "a student
  receiving compensation in exchange for performing work activities would be considered an employee"
  ([2017-04-10](https://www.osha.gov/laws-regs/standardinterpretations/2017-04-10-0)). The plan covers both anyway (§6).
  A remote operator is never in the work area, but sets up what others meet there, so §6 gives them their own training
  and permissions.

## 2. The plan, element by element

The standard asks for a written plan that is "readily available to employees" ((e)(2)), with eight elements
((e)(3)(i)-(viii)) and a review "at least annually" ((e)(4)). Below is the skeleton, with what this lab would put in
each. It is a draft for the person who will own the plan, not a plan in force.

### 2.1 Standard operating procedures ((e)(3)(i))

**One SOP per process, written on BYU Engineering's SOP template** ([`byu-engineering-sop-template.md`](../../byu-engineering-sop-template.md):
scope, prequalifications, chemicals used, physical and chemical hazards, engineering controls, PPE, step-by-step
procedure, waste collection, training required, spill and release procedure, and the lab layout). For an automated
station **the SOP covers the people, not the robot's routine**: loading and refilling, starting and stopping, clearing
a fault, a spill, maintenance, and what the station does on an alarm. The robot's own program is a controlled record
referenced by the SOP, and changing it is a prior-approval item (§2.5).

| SOP | Covers | Builds on |
|---|---|---|
| Receiving a chemical | barcode, SDS check, inventory entry, label, put-away (§3) | new |
| Metal powder handling | jars, doser loading, glovebox transfers, sieving, the explosion-proof vacuums, no water, Class D response; the alloy families kept apart (aluminium and copper oxide are a thermite pair: [`notes/waste.md`](../notes/waste.md)) | the AlSi10Mg SDS; [`notes/safety.md`](../notes/safety.md); §7's SOPs from digital-alloy-lab |
| The atomizer | charging, the argon chamber, opening after a run, crucible and plate changes, boron-nitride coating in its own hood, the refractory fibre bagged, the IPA sieve wash | AMAZEMET's training; [`notes/atomizer_automation.md`](../notes/atomizer_automation.md) |
| LPBF, DED and Meltio powder handling | filling, depowdering, sieving, filter changes, inerting | the makers' manuals |
| Metallography | polishing slurries, ethanol or methanol cleaning, Weck's reagent mixed fresh (about 25 mL a session), the tint etch in the hood, Weck's kept away from IPA and organics | [`r8_store.py`](../r8_store.py) |
| ICP-MS digestion | HNO₃, HCl, aqua regia made only as needed and never sealed, the hot block, the acid cabinet, the dilutor | [`notes/icpms.md`](../notes/icpms.md) |
| Electrolytes on the OT-2 and CubXL | nitric acid stocks, artificial seawater, sulfide-spiked seawater kept away from acid (the two make H₂S) | [`notes/cubxl_corrosion.md`](../notes/cubxl_corrosion.md) |
| Resin printing | resin (a skin sensitizer), the IPA wash, curing, resin waste | Formlabs' guidance; [`SOP/3d-printing-sop.md`](../../SOP/3d-printing-sop.md) covers only FDM |
| Machining and the EDM | cutting fluid, dielectric water and resin, IPA cleaning only while people are in | [`notes/machining.md`](../notes/machining.md) |
| Gases and cryogens | cylinder changes, the dewar, oxygen alarms | #458; [`notes/safety.md`](../notes/safety.md#oxygen-monitors-where-argon-and-nitrogen-are-used) |
| Hoods and enclosures | use, sash height, the checks in §2.3 | new |
| Waste | every stream, its container and pickup | [`notes/waste.md`](../notes/waste.md) |
| Spills, fires and alarms | powder, acid and solvent spills; Class D; oxygen alarm; who is called; the robots' safe state | #452, #464, #467; [`zoning-and-safety.md` §3, "Running it remotely"](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely) |
| Remote operation | starting, pausing and stopping jobs; what a remote user may never do | [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely) |

About 14 SOPs, *ours* 4-8 h each to write and 1-2 h each a year to review.

### 2.2 Criteria for control measures ((e)(3)(ii))

The standard asks for the *criteria* used to choose engineering controls, PPE and hygiene practices, "particular
attention" going to extremely hazardous chemicals. Proposed:

1. **Eliminate or substitute first.** The design has already done the big ones: Keller's reagent (HF) was dropped for
   Weck's reagent, and "nothing in the lab uses HF" ([`r8_store.py`](../r8_store.py); [`notes/icpms.md`](../notes/icpms.md):
   "No HF anywhere"); the sieves are washed in IPA, not water, because wet aluminium fines make hydrogen
   ([`needs.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#4-water-and-other-liquids)).
   Keep it so: bringing HF back is a prior-approval item (§2.5).
2. **Enclose open powder.** Any open handling of metal powder happens in an inert enclosure (the gloveboxes, the
   atomizer's chamber) or under local exhaust (the sieving cell's downdraft, #461's enclosures)
   ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)).
3. **A ducted hood for anything volatile, corrosive or heated.** Acids and Weck's reagent go in the fume hood, the
   hot block in the ICP-MS hood, and the boron-nitride spray (propane and butane, which carbon can't hold) in its own
   coating hood ([`notes/atom_bn.md`](../notes/atom_bn.md)). **The ductless hood on tray M returns its air into the VLM**
   ([`notes/instruments_r7.md`](../notes/instruments_r7.md)), so it gets a written list of what its filters are rated
   for, and nothing else goes in it.
4. **Keep people away while robots work with chemicals,** and schedule the chemical steps people would otherwise share
   a room with, as the machining cell already does with its IPA ([`notes/machining.md`](../notes/machining.md)).
5. **Measure, then add controls.** If monitoring (#469) finds an exposure at half its OSHA limit or ACGIH value
   (*ours*, the usual action level), the task gets a better engineering control before anyone reaches for a
   respirator (#453).
6. **PPE last,** chosen per task (#452).
7. **Hygiene:** no food or drink on the floor (#459), hand-washing at the exits and the powder boundary (#462).
8. **Particularly hazardous substances get §2.8's extra steps,** found automatically from their SDS hazard codes.

### 2.3 Fume hood and exhaust checks ((e)(3)(iii))

The plan must require that "fume hoods and other protective equipment are functioning properly" and say how that is
made sure of. OSHA leaves the how to others: its non-mandatory Appendix A now says only that hoods "should be
maintained, monitored and routinely tested for proper performance" (the "60-100 lfm" and "every 3 months" often quoted
are from the version replaced in 2013, [78 FR 4324](https://www.federalregister.gov/documents/2013/01/22/2013-00788/occupational-exposure-to-hazardous-chemicals-in-laboratories-non-mandatory-appendix-technical)).
The consensus standards supply the numbers:
- **NFPA 45 (2024)**, the fire standard for labs that use chemicals (it covers any lab unit with more than 4 L of
  flammable or combustible liquid, as the IPA here is, 1.1.3): hoods, *including ductless ones*, inspected and tested "when
  installed or modified and at least annually thereafter" (7.14.2); a failed test means "immediate suspension of all
  activities inside the hood" (7.14.3); an airflow measuring device on every chemical fume hood (7.8.7.1); a sign or log
  of the last test (7.13.2); 80-120 fpm "generally" contains (A.7.4.7)
  ([Public.Resource.Org copy](https://law.resource.org/pub/us/cfr/ibr/inc/nfpa/nfpa.45.2024.pdf)).
- **ANSI/ASSP Z9.5-2022** (paywalled; quoted by [TSI's LC-125](https://greenlabs.caltech.edu/documents/29173/LC-125_Lab-Guidelines-and-Standards_RevC_US.pdf)):
  a flow alarm on every hood, calibrated "at least annually" (4.3.3); a tracer-gas test "as installed" (7.2.3.4.7,
  the ASHRAE 110 method); routine tests "at least annually" (7.3.5), a hood more than "10% below the designated average
  face velocity" labelled out of service or restricted; the date of the last test posted on the hood (7.5); a design
  face velocity of 80-100 fpm, and below 60 fpm "not recommended" (4.3.1).

What the design has, and the check each gets (*ours*, to the standards cited). The upkeep model already budgets a
yearly face-velocity certification by a vendor ([`upkeep.py`](../upkeep.py)); the rest is new:

| Device | Where | Check | How often |
|---|---|---|---|
| **Fume hood** ("chimney"): Labconco XStream 4 ft, ducted, 440 CFM, 18 in sash stop, on vented solvent and acid cabinets | floor, south row, by the DED | an airflow monitor read before every use, by the robot and the dashboard as well, so a job won't start on a failed hood; face velocity and a smoke test; the sash stop marked | continuous; annually and after any change; ASHRAE 110 at commissioning |
| **ICP-MS hood:** HEMCO 6 ft trace-metals, about 690 cfm sash open, on a ventilated acid cabinet; the autosampler cover's 50-100 L/min and the ICP-MS's own exhaust drop | floor, against the east wall north of exit E, in rack E's bays 2 and 3 (round 21 V2: `icpms.FLOOR`) | the same, plus the acid cabinet's exhaust and the scrubber | the same |
| **Boron-nitride coating hood:** a second Labconco XStream | floor, south row, against the wire EDM's east side (round 21 V2: `atom_bn_station.FLOOR`); [`notes/atom_bn.md`](../notes/atom_bn.md) draws it at the atomizer | the same | the same |
| **Ductless hood:** Sentry Air 24 in | tray M, inside Shuttle 2 | filter-saturation sensor or the maker's change interval; face velocity (Sentry Air: 100 fpm with HEPA, 60 with carbon); the approved-chemicals list | each use; at every filter change; annually |
| **Sieving cell's downdraft enclosure, its wash module's hood; the machining cell's extracted enclosure and slot hood** | floor | capture velocity at the work face | quarterly (*ours*) and annually |
| **Gloveboxes and the depowdering box:** Inert PureLab HE (argon), tray K's (nitrogen), the MIDI's depowdering box (argon) | floor; tray K | O₂ and H₂O readings, pressure, gloves; a leak test | continuous; the upkeep model's weekly inspection and six-monthly gloves; a leak test yearly |
| **Dust collectors and the atomizer enclosure's exhaust** | outside or by the atomizer | differential pressure, interlocks | continuous; to #461's design and NFPA 660 |
| **Oxygen monitors** (eight) | per [`notes/safety.md`](../notes/safety.md#oxygen-monitors-where-argon-and-nitrogen-are-used) | bump test and calibration | to the maker's schedule |

Every check is logged against the device's asset number ([`notes/naming.md`](../notes/naming.md)), and a dated tag on
each hood shows the last test (NFPA 45 7.13.2; Z9.5 7.5). A remote user sees the same status, and **a hood whose
monitor is in alarm takes its station out of the job queue**: NFPA 45's "immediate suspension", done by software.
**The AirGradient monitors are not part of this:** their particle reading is "an alarm for powder escaping", not an
exposure measurement ([`notes/airgradient.md`](../notes/airgradient.md)); exposure is
#469's.

### 2.4 Information and training ((e)(3)(iv), (f))

Training happens "at the time of an employee's initial assignment to a work area where hazardous chemicals are present
and prior to assignments involving new exposure situations", with refreshers at the employer's discretion ((f)(2)).
It covers the standard and the plan, exposure limits, signs and symptoms, where the SDSs are, how releases are
detected, the hazards and the protective measures ((f)(3)-(4)). §6 turns that into a matrix by role.

### 2.5 Prior approval ((e)(3)(v))

The plan names the work that needs the chemical hygiene officer's (or the lab supervisor's) approval *before* it runs.
In a cloud lab this is enforced in the job queue as well as on paper: a job that needs an approval can't be submitted
without one. Proposed:
- **A new chemical, element or supplier:** its SDS reviewed, its hazard codes entered, its storage and waste
  decided, before the first container is accepted (§3). Pyrophoric or water-reactive fines need it most: of DAL's
  feedstock, the Al-Li master alloy, Mg, Zr, Ti and Ce ([`r8_store.py`](../r8_store.py)).
- **Any particularly hazardous substance** (§2.8).
- **Any HF, perchloric acid, or other acid not in the ICP-MS SOP;** any new etchant.
- **More than an SOP's quantities:** a bigger melt, more IPA, a new bulk container.
- **A new or changed robot program that handles a chemical,** run first attended, with water or an inert stand-in where
  possible, before it may run unattended.
- **Running a chemical step with nobody on site,** where its SOP doesn't already allow it. (A lone-worker policy was
  left out of this set of issues on purpose; this item covers only the chemical side.)
- **Bypassing an engineering control:** a hood alarm, an interlock, a glovebox opened with powder inside.
- **Hot work near powder** (#463).
- **Opening or breaking anything with a beryllium window:** the XRD's and XRF's X-ray tubes go back to their makers whole
  ([`notes/waste.md`](../notes/waste.md)).
- **Changing an inert gas** (nitrogen for argon or back), since magnesium burns in nitrogen
  ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen)).

### 2.6 Medical consultation and examinations ((e)(3)(vi), (g))

Anyone who works with hazardous chemicals gets the chance of medical attention, at no cost, when they develop signs or
symptoms of an exposure, when monitoring finds them routinely above an action level (or the PEL) for a substance with
surveillance rules, or after a spill, leak or explosion that makes a hazardous exposure likely ((g)(1)-(2)). The
physician is given the chemical's identity, the conditions of the exposure and the symptoms ((g)(3)), and writes an
opinion that leaves out findings unrelated to the exposure ((g)(4)). For this lab the plan would:
- **Name the clinic** (an occupational-medicine provider near the building, or the university's) and how to reach it
  out of hours.
- **List the likely triggers:** breathing symptoms after powder work (the AlSi10Mg SDS carries H334, a respiratory
  sensitizer), a metal-powder flash or burn, an acid splash at either hood, resin on skin
  (sensitization), an oxygen alarm with someone in the room, fume from an opened melt, skin reactions to nickel (in the
  feedstock, and in the SnowPods' 316L).
- **Route every incident to the chemical hygiene officer,** who decides whether (g)(1)(iii) applies, and who reports
  to UOSH within 8 hours where R614-1-5 requires it.
- **Leave surveillance to #469** (which metals, how often) **and respirator medical evaluations to #453.**
- **Keep the records as [1910.1020](https://www.ecfr.gov/current/title-29/section-1910.1020) requires** ((j)):
  medical records for the length of employment plus 30 years, exposure records for 30 years, apart from the plan's
  other files.

### 2.7 Who is responsible ((e)(3)(vii))

The plan names a **chemical hygiene officer**, "an employee who is designated by the employer, and who is qualified by
training or experience" ((b)), and optionally a committee. It can't be an outside consultant
([2008-02-15](https://www.osha.gov/laws-regs/standardinterpretations/2008-02-15)). Roles, by title only:

| Role | Does |
|---|---|
| **Chemical hygiene officer** (BYU's 2024 plan names none, §7, so the lab names its own either way) | owns the plan and its annual review; grants prior approvals; reviews SOPs; keeps the inventory honest against the fire code's limits; investigates incidents |
| **Lab supervisor** (the PI or lab manager) | makes sure people are trained before access; approves jobs within the SOPs; first call for the on-site operator |
| **Operator on site** (one person, 08:00-16:00 on weekdays, for round 11 ([`notes/upkeep.md`](../notes/upkeep.md)); 5-6 at ten a day ([`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#short-answer))) | runs the SOPs, receives and logs chemicals, does the daily checks, answers local alarms |
| **On call** when the lab runs lights-out. **The design has nobody** ("nobody is on call", [`notes/upkeep.md`](../notes/upkeep.md)); [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely) asks for "someone reachable round the clock", and so does this plan | answers remote alarms; decides whether anyone goes in; the fire department's contact |
| **Remote operator** | submits jobs within their permissions; stops a job on any doubt; can't override a local safety function |

### 2.8 Particularly hazardous substances ((e)(3)(viii))

"Select carcinogens", reproductive toxins and acutely toxic substances get extra provisions "where appropriate": a
designated area, containment such as hoods or gloveboxes, safe removal of contaminated waste, and decontamination.
**Let the inventory find them:** any product whose SDS carries H300, H310 or H330 (fatal if swallowed, on skin or
inhaled), H340 or H350 (may cause genetic defects or cancer) or H360 (may damage fertility or the unborn child) is
flagged, and its jobs need approval.
- **Cobalt** would be caught if an alloy ever used it: cobalt powder is listed H350i and H360Fd
  ([Cobalt Institute's GHS table, March 2026](https://www.cobaltinstitute.org/wp-content/uploads/2026/03/GHS_classification_table_March_2026.pdf)).
  It is not in DAL's feedstock today ([`r8_store.py`](../r8_store.py)).
- **The atomizer's alumina-silica insulation** is refractory ceramic fibre, which [`notes/waste.md`](../notes/waste.md)
  already bags so it isn't shed into the air; its SDS will say whether it is a listed carcinogen.
- **Beryllium** is only in the X-ray tubes' windows, sealed; §2.5 keeps it that way.
- **Nickel is the near miss.** It *is* in the feedstock, and its usual classification is H351, *suspected* of causing
  cancer, with H372 and H317 (ECHA's C&L inventory, snippet), a category-2 code the screen above skips. So are the
  category-2 codes of Weck's reagent's permanganate, if its SDS carries any. *Ours:* flag H341, H351 and H361 for the
  officer's review rather than handle them automatically (§10).

For a flagged powder the designated area is the inert glovebox or the doser's enclosure, marked as such; its waste
goes out sealed; its tray and tools are decontaminated before anything else uses them.

### 2.9 Records and the annual review ((e)(4), (j))

One place for all of it: the inventory (§3), training (§6), hood checks (§2.3), approvals (§2.5), incidents, and the
plan's own revisions with the date of each annual review. Exposure and medical records stay apart (§2.6). **The
inventory's history is itself a 30-year record:** an SDS may be thrown away only if "some record of the identity …
where it was used, and when it was used is retained for at least thirty (30) years" (1910.1020(d)(1)(ii)(B)), so
closed records are archived, not deleted.

## 3. A chemical inventory from what the lab already tracks

**Why the plan needs one.** The Lab Standard doesn't ask for an inventory in so many words, but everything around it
does: hazard communication's written program needs "a list of the hazardous chemicals known to be present"
(1910.1200(e)(1)(i)); the fire code (the 2024 IFC in Utah since 2026-07-01) can ask with the permit for a Hazardous
Materials Management Plan and Inventory Statement (§5001.5.1-5001.5.2;
[UpCodes](https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions)), and the quantity
limits per control area decide the building
([`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what),
[`small-high-bay.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md#what-changes-when-the-building-is-small));
Tier II counts the gases; and the SDS library (§4) and labels (§5) are only as good as the list behind them.

**What the lab already tracks** (PR #318's design):
- **Every powder jar, by seat.** [`r8_store.py`](../r8_store.py) lays out the jar store: trays N and Q hold the
  feedstock DAL buys for its aluminium alloys (Al, Mn, Cr, Zr, Mg, Si, Cu, Ti, Fe, Ni, Ce, Sc, Li as an Al-Li master
  alloy, Er, Zn, Sn, in 100-500 g lots, lids coloured by element), trays O and P every atomized lot under its
  six-character run ID and its sieve fractions, "each with its run's label" (DAL #157). 1,506 jars when full
  ([`notes/tray_plan.md`](../notes/tray_plan.md)). Each seat's record has the jar's size, place, content, label and
  lid colour, but no mass, dates, hazard class, owner or parent lot.
- **A stocktake every time a tray is presented.** The jar trays are passive, and "the bay's overhead camera takes the
  inventory whenever a tray is presented, the only time a jar can come or go" ([`r8_store.py`](../r8_store.py)).
- **Labels already printed.** The packaging station's Primera LX500c prints each jar's label in colour, with DAL's
  powder-SOP fields (sample ID, alloy, mass, date, lab) and a QR code that is still a placeholder
  ([`notes/instruments_lab.md`](../notes/instruments_lab.md)); a Zebra ZD621t prints the shipping label.
- **Where every tray and machine is.** The Shuttles' controller knows which tray is in which slot. The registry gives
  every station, tray and child part an asset number that is never reused, and its QR code ("`VCL-0037 halite`") is
  read by the wrist camera before the arm acts ([`notes/naming.md`](../notes/naming.md#labels)). Kardex's own inventory
  software isn't in the design.
- **Records in MongoDB,** as DAL keeps them ([`notes/dal_workflow.md`](../notes/dal_workflow.md)), and genealogy for
  the charges: a cup and its plug "share a heat and lot" ([`notes/machining.md`](../notes/machining.md)).
- **An alloy-family colour code** for powder tools and lids ([`notes/colour_coding.md`](../notes/colour_coding.md)).
- **Every waste stream and its container,** and every delivery to the waste station logged by bottle, station, volume
  and time ([`notes/waste.md`](../notes/waste.md)).
- **The idea of a live inventory against the limits** is already on #344: "Summing pounds by hazard class and control
  area gives the fire code's inventory statement, and can refuse a run that would push a room over its limit"
  ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)).

**So reuse it: one inventory, keyed by the code on each container,** which for a jar is the label's QR code, made real.
The powder records exist. What is missing is a receiving step (today a person restocks tray N weekly at the opening,
with no SDS check), everything that isn't a jar (the IPA, acids, Weck's reagent, electrolyte stocks, resin cartridges,
boron-nitride cans, oils, cylinders and dewars) and the hazard fields on every record. Proposed record:

| Field | Example | Why |
|---|---|---|
| ID (the QR code or barcode on the container) | the jar label's code; a cylinder tag | what the robots and people scan |
| Product identifier, as on the SDS; components and CAS numbers | "AlSi10Mg powder": Al, Si about 10 %, Mg 0.2-0.5 % | hazard communication's list; label text |
| Supplier, SDS revision and link | the PDF in the library (§4) | SDS access |
| GHS classes and H-codes; signal word | flammable solid, H228; water-reactive, H261; H334, H373 | labels; §2.8's flag |
| Fire-code class | flammable solid; water-reactive class 1-3; flammable liquid IB; oxidizer; corrosive; inert or flammable gas | the HMIS and the limits per control area |
| Quantity and unit; container size and type; whether it is in storage, in a closed system or in open use | 150 g in a 125 mL glass jar, in storage | the totals; the HMIS lists exactly these: product, component, CAS number, location, container size, hazard class, and the amounts in storage, closed use and open use |
| Location | building, control area, room, Shuttle, tray and seat, cabinet or hood | where it is; which limit it counts against |
| Parent ID | the feedstock lot an atomized lot came from | genealogy, and labels for mixtures made here |
| Dates | received, opened, made, expires | stale stock; fresh-made reagents like Weck's |
| Owner | a project or role, never a person's name in this repo | who to ask |
| Status | in use, quarantined, waste | the hand-off to #371's waste streams |

**What comes out of it:**
- **The hazardous-chemical list** for the hazard communication program, and the SDS index at every entrance (§4).
- **The HMIS by control area and hazard class,** and a check that refuses a put-away or a run past a room's limit.
- **Tier II totals** for argon and nitrogen ([`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what)).
- **Flags:** particularly hazardous substances (§2.8), expired or long-opened stock, a container in the wrong cabinet
  (#457's segregation).
- **Labels,** printed from the record (§5).

**How a container gets in: receiving.** Nothing goes further than the receiving bench without an ID, an inventory
record and a matched SDS: *no SDS, no entry*. In the 6,000 and 10,000 ft² layouts that is the receiving room by the
grade-level door; in 3,000 ft², a bench by that door
([`small-high-bay.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)).
A secondary container gets its own ID with the source as its parent; an emptied one is closed out, or handed to waste.

**Stocktakes:** the jars count themselves at the bay. Liquids, cylinders and the cabinets need a person, about 1-2 h a
quarter at this size (*ours*), and a full reconciliation once a year with the plan's review.

**Build or buy.** Extending the lab's own records costs software time, not licences, and keeps one source of truth with
the robots. A commercial chemical inventory (§9) brings receiving screens, barcode printing and regulatory lists
ready-made, but would have to be kept in step with the robots' records. If BYU runs the lab, ask first whether a
campus inventory system and SDS service already exist (§10): the lab would then feed that, not replace it.

## 4. SDS access

**The rule.** SDSs must be kept and "readily accessible during each work shift to employees when they are in their
work area(s)", and electronic access is fine "as long as no barriers to immediate employee access in each workplace are
created" (1910.1200(g)(8); in labs, (b)(3)(ii) and 1910.1450(h)(1)(ii)). They "may be kept in any form" ((g)(10)).

**The design:**
- **One library, tied to the inventory.** Every product's current SDS as a PDF, keyed by the product and its revision,
  linked from every container record (§3). A commercial SDS service is worth having as well, for search and for
  revisions as suppliers issue them (§9).
- **A station at each entrance.** A tablet in a locked wall enclosure, kiosk mode, showing a search, the list of what is
  in the building (from the inventory, so it is never out of date), and the emergency summary. It caches the library,
  so it works without the network, and it runs from the lab's UPS so it works through a power cut. How many depends on
  the building ([`small-high-bay.md`'s layouts](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)):
  - **3,000 ft²:** one, at the personnel door beside the grade-level door, which serves both;
  - **6,000 and 10,000 ft²:** three: the personnel entrance by the control room and lockers, receiving at the
    grade-level door, and outside the powder room's door.
- **A QR code at the point of use.** On every tray end, cabinet and hood, next to the naming scheme's own code
  ([`notes/naming.md`](../notes/naming.md#labels)): it opens that location's SDSs, which the inventory knows. A phone
  is a convenience; the stations are the guarantee.
- **For remote operators:** the same library in the dashboard, against each job's chemicals.
- **Paper where electronics fail worst:** a binder of the metal powders' SDSs outside the powder room (or at the powder
  cabinets in the 3,000 ft² layout), and a printed hazard summary for the fire department, which #467's key box and
  pre-plan hold.

## 5. Labels on secondary containers

**The rules.**
- **Keep the supplier's label on and legible** (1910.1450(h)(1)(i); 1910.1200(b)(3)(i)). The lab's barcode goes beside
  it, never over it.
- **Every other container in the workplace** carries either the full shipped label or the product identifier with
  "words, pictures, symbols, or combination thereof, which provide at least general information regarding the hazards"
  (1910.1200(f)(6)). Stationary process containers may use a sign or batch ticket instead ((f)(7)), and a container
  "intended only for the immediate use" of the person who filled it needs none ((f)(8)). That is the rule in the
  general-industry areas. In the lab-use areas the Lab Standard asks only that incoming labels stay on; labelling every
  secondary container there as well is the plan's choice, so that the whole floor works one way. OSHA has said as
  much: a lab under the Lab Standard "does not have a specific labeling requirement for secondary containers"
  ([2014-11-10](https://www.osha.gov/laws-regs/standardinterpretations/2014-11-10-0)).
- **A label may come off only if the container is re-marked at once** ((f)(9)), and it must be "legible, in English, and
  prominently displayed" ((f)(10)).
- **The 2024 update's deadlines for employers:** workplace labels, the written program and training for *substances*
  by 2026-11-20, now past; for *mixtures* by 2028-05-19 ((j), as extended in
  [January 2026](https://www.federalregister.gov/documents/2026/01/15/2026-00653/hazard-communication-standard)). A lab
  opening after those dates simply starts on the current rule.
- **Chemicals made here:** see §1 on (h)(2). A lot shipped out needs a full shipped label and an SDS.

**What gets a label here,** printed from its inventory record:

| Container | Label |
|---|---|
| **Powder jars** (feedstock repacked, atomized lots and sieve fractions) | the label the packaging station already prints (sample ID, alloy, mass, date, lab, the family stripe), plus pictograms and a signal word from the components (an aluminium-based powder: flammable solid, water-reactive), and the QR code made real. A mixture takes the hazards of its components, the worst first |
| **Weck's reagent, electrolyte and acid working bottles, OT-2 and CubXL reservoirs** | identifier and concentration, pictograms, date made, barcode. On a vial too small, the barcode on the vial and the full label on its rack |
| **Wash baths and stationary vessels** (the Form Wash, the sieve-wash vessel, the machining cell's IPA baths, the ICP-MS acid bottles in their tray) | a sign at the vessel ((f)(7)), since the vessel doesn't move |
| **Waste containers** | the waste label [`notes/waste.md`](../notes/waste.md) already specifies, plus the barcode that closes the source record |
| **Cylinders and dewars** | the supplier's label and a barcode tag; nothing over the cylinder's own marking (#458) |

**How:** the packaging station's colour printer already does the jars, so GHS's red-framed pictograms cost nothing
extra there ([`notes/colour_bom.md`](../notes/colour_bom.md): "No new printer is needed for the jars"). Add one
portable label printer for bottles, vials' racks and cylinders, used at receiving and at the hoods, on polyester
labels that survive IPA and dilute acids (§9). The label carries human-readable text *and* the code the robots read,
so a person never has to trust a camera's reading. **Colour is a help, not the label:** the alloy-family code ([`notes/colour_coding.md`](../notes/colour_coding.md))
helps sorting, but hazard communication needs the words and pictograms, and a colour-blind reader needs them too.

## 6. Training by role, and its records

**The roles.** *Operator:* on-site staff who run and maintain the floor. *Student:* an on-site researcher, paid or
not. *Remote operator:* schedules and watches jobs from elsewhere and touches nothing. *Visitor:* escorted, handles
nothing (#468 sets the route and PPE). *Maintenance:* in-house technicians and outside service engineers (Kardex,
AMAZEMET, the hood certifier); outside ones are another employer's employees, so the lab must tell their employer
what they may be exposed to (1910.1200(e)(2)).

● required before the work; ○ the part that applies, or awareness only; – none.

| Training | Operator | Student | Remote operator | Visitor | Maintenance | When | Rule or reason |
|---|---|---|---|---|---|---|---|
| **Institutional lab safety and chemical hygiene** (BYU's, if BYU runs it) | ● | ● | ● (online) | – | ● in-house; ○ vendors | before access | 1910.1450(f)(2); the host's plan |
| **This lab's plan and hazard communication:** the chemicals here, where the plan and SDSs are, labels, signs and symptoms, limits, how releases show | ● | ● | ● | ○ a briefing at sign-in | ● in-house; ○ vendors: a briefing and the SDSs for their machine | at assignment; when a new hazard arrives; *ours*: yearly refresher | 1910.1450(f)(3)-(4); 1910.1200(h) |
| **SOP sign-off,** station by station (the human touchpoints of §2.1) | ● each station they run | ● each station they use | ○ the stations they may schedule | – | ● the stations they service | before first use; when the SOP changes | (e)(3)(i), (f)(4)(ii) |
| **Combustible metal powder:** no water, Class D, static, housekeeping, the vacuum | ● | ● if they enter powder areas | ○ | ○ (escorts know) | ● | at assignment; yearly | NFPA 660 (2025), which took in NFPA 484; Utah R614-4-1; OSHA's combustible-dust emphasis program |
| **Gases, cryogens and oxygen alarms** | ● | ● | ○ what an alarm means remotely | ○ leave on an alarm | ● | at assignment | 1910.101; the SDSs |
| **Spills, fires and alarms;** the robots' safe state | ● | ● | ● the remote half: stop, safe state, call | ○ follow the escort | ● | at assignment; yearly drill | (f)(4)(i)(C) |
| **Hazardous waste** | ● | ○ if they make waste | – | – | ○ | at assignment; yearly | 40 CFR 262.16-262.17 (generator rules); [`notes/waste.md`](../notes/waste.md) |
| **DOT hazmat** (packing powder or waste to ship) | ○ whoever ships | – | – | – | – | within 90 days of hire; every 3 years | 49 CFR 172.704 |
| **Prior approval and job permissions** | ● | ● | ● | – | – | before their first job | (e)(3)(v) |
| Respirators, lockout, lasers, robots, working at height | per #453, #455, the laser safety officer, the robot risk assessments, #456 | | | | | | |

**Remote operators are the cloud lab's own case.** They are never in the work area, but their jobs make the hazards
the operator meets. So they learn the hazards of what they schedule, and **the job queue enforces it**: a job can only
use the stations and hazard classes its submitter is trained and approved for. They can stop a job and never override
a local safety function ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely)).

**Students.** Paid students are employees and covered; unpaid ones aren't, under OSHA (§1). The plan trains them
the same, because the hazards don't check the payroll, and if BYU runs the lab its own plan sets who counts (§10).
Utah adds that instruction be "in a language and vocabulary that the employees can understand" (R614-1-5).

**Training records.** The Lab Standard and hazard communication don't require training records, but the rules around
them do, and without records nobody can show the training happened:
- **Respirator fit tests** are kept until the next one (1910.134(m)(2), #453);
- **Hazardous-waste training records**, for a large quantity generator, until closure for current staff and three years
  for former staff (40 CFR 262.17(a)(7)); a small generator still has to make sure people know the procedures;
- **DOT hazmat training** for the past three years, while employed and 90 days after (49 CFR 172.704(d));
- **Lockout training is certified,** with each person's name and dates (1910.147(c)(7)(iv), #455).

Keep them in the same system as the inventory, keyed by a person's ID (never a name in this repo), dated, and **wire
them to access:** the door badge and the job queue check that a person's training is current. A lapse locks the
station or the job, not the person out of the building. Visitors sign the log at the station by the entrance (#468).

## 7. What already exists to build on

Surveyed on 2026-12-01 across 177 branch tips: byu-vcl `main` and PR #318, and digital-alloy-lab (DAL) and
powder-doser, each `main` plus every open pull request's branch. In short:
- **Only three SDSs exist in all three repos,** all loose at byu-vcl's root, and **the AlSi10Mg one is a stand-in:**
  it is Heeger Materials' sheet, while the lab's powder came from MSE Supplies (DAL's
  [`alloy-workflow-review.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ecac08e/alloy-workflow-review.md),
  line 23). So the lab has no SDS for the powder it actually holds, though three DAL SOPs cite this one as if it were.
  The stand-in also carries more than the facility docs quote: H334 (may cause allergy or asthma symptoms if inhaled)
  and H373, besides H228 and H261.
- **DAL defers to "the byu-vcl repo SDS folder"**, which doesn't exist
  ([#88](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6630e76/powder-master-alloy-shopping-list.md),
  line 699). §4's library is that folder, made real and indexed by the inventory.
- **Almost every procedure is on an unmerged branch,** and **none records an approval.** The one SOP in BYU's
  template format has a blank sign-off; the powder-disposal SOP was drafted by AI and asks for EHS approval; the vacuum
  SOP's gates (the dust hazard analysis, EHS and PI sign-off) were still open in September.
- **Two rulings are on record for CB 154** (DAL [#178, `SOP/lab-safety.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb54/SOP/lab-safety.md)):
  metal-powder waste goes to Risk Management's *Solid Material* bucket, and the inert-gas booth may hold "at most 2"
  argon or nitrogen cylinders, not manifolded, and no dewar, so needs no oxygen detection (the College's industrial
  hygienist, 8 October 2026). **The vertical lab goes past that ruling** (a four-cylinder manifold, a nitrogen
  generator, the ICP-MS's 180 L dewar), so it needs a new one (§10), with the oxygen monitors
  [`notes/safety.md`](../notes/safety.md#oxygen-monitors-where-argon-and-nitrogen-are-used) already proposes.
- **One draft contradicts the no-HF rule:** DAL #263's single-track metallography SOP etches in Keller's reagent
  ([`02-single-track-melt-pool.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a3b2c16/thermo-calc-measurements/sops/02-single-track-melt-pool.md),
  line 32). §2.5's prior approval is where that gets caught.
- **No training records exist anywhere,** only video indexes. **Exposure data** is area PM2.5 from the AirGradients in
  CB 154 ([`docs/airgradient/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f1deaa4/docs/airgradient/README.md)),
  not personal sampling (#469).

### BYU Engineering's plan, and what it leaves to each lab

[*Laboratory & Shop Safety Plan (Including Chemical Hygiene Plan)*](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf),
23 pages, dated 26 March 2024. It covers every laboratory and shop in the College of Engineering, with OSHA's chemical
hygiene plan folded in (p. 3). If BYU runs the vertical lab, this page becomes the lab's part of it.
- **Its process:** a job hazard analysis by a review team, then written SOPs, then documented training, then review
  (p. 4). It provides a risk matrix (p. 6) and the hierarchy of controls (pp. 6-7), and job hazard analyses and SOPs
  are reviewed "at least every other year" (pp. 7-8).
- **What each lab must have:**
  - SOPs in any format, the template optional, each with an emergency section (p. 8);
  - training based on the hazard analysis, SOPs and SDSs; no courses or frequency are set, and departments keep the
    records (pp. 8, 18);
  - current SDSs "with an accompanying inventory", electronic copies allowed (p. 9);
  - compatible, earthquake-restrained storage, and small quantities (p. 9);
  - labels on containers the lab fills, with the name and the hazards from the SDS, and on the holder when the container
    is too small (p. 10). Risk Management hosts an online label maker (p. 10);
  - waste to Chemicals Management (p. 10); a spill kit and spill procedures (p. 11);
  - medical consultation on the three OSHA triggers (p. 17), with no way to request it written down.
- **What it leaves out, measured against 1910.1450(e):** no chemical hygiene officer and no committee; no hood checks
  or frequency; no prior-approval list beyond radiation and biosafety approvals; nothing for particularly hazardous
  substances; no annual review of the plan. **Those are exactly the parts §2 drafts,** so the lab's supplement is not
  a repeat of the college plan but its missing half.
- **Its forms:** Appendix A, a hazard checklist (p. 19); the SOP template, Appendix B (pp. 20-21; also
  [`byu-engineering-sop-template.md`](../../byu-engineering-sop-template.md)); hazard-evaluation methods, Appendix C
  (pp. 22-23); and the one-page [hazard checklist](../../byu-engineering-safety-and-health-hazard-checklist.pdf) and
  [risk matrix](../../byu-engineering-safety-and-health-risk-assessment-matrix-v2.pdf) from 2017.

### The files

**SDSs** (byu-vcl `main`, [`f1deaa4`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f1deaa4); the same on this
branch):

| File | Product, maker, revision | Headline | Use in the plan |
|---|---|---|---|
| [`AlSi10Mg-sds-from-heegermaterials [not MSE supplies].pdf`](../../AlSi10Mg-sds-from-heegermaterials%20%5Bnot%20MSE%20supplies%5D.pdf) | AlSi10Mg powder, Heeger Materials, rev. 4, 2024-03-26 | Warning; H228, H261, H334, H373; handle and store under inert gas; Class D or dry sand only | a placeholder until MSE Supplies' sheet replaces it. Its own sections disagree (§2.1 against §3; §13 copied from another maker; §14 gives no UN number) |
| [`aluminum-1100-wire-sds-0217200 SDS Alum 041116.pdf`](../../aluminum-1100-wire-sds-0217200%20SDS%20Alum%20041116.pdf) | wrought 1XXX aluminium, Malin Co., v1, 2015 | Warning; H228. Not combustible as supplied, but fines and dust are; molten aluminium and water explode | keep; a scan with no text layer, so re-key it into the inventory |
| [`silicon-powder-mcmaster-carr-sds-2014400 SDS SI101 011020.pdf`](../../silicon-powder-mcmaster-carr-sds-2014400%20SDS%20SI101%20011020.pdf) | silicon powder SI-100/101, Atlantic Equipment Engineers via McMaster-Carr, rev. 2016 | combustible dust; not water-reactive. It allows CO₂, which the AlSi10Mg sheet forbids: for a blend, the stricter rule wins | check the bottle: DAL's notes disagree on the maker |

**Procedures in byu-vcl** (`main` unless noted):

| File | What | Note |
|---|---|---|
| [`byu-engineering-sop-template.md`](../../byu-engineering-sop-template.md) (and `.docx`) | BYU's SOP template | every SOP in §2.1 |
| [`SOP/3d-printing-sop.md`](../../SOP/3d-printing-sop.md), [`SOP/tpu.md`](../../SOP/tpu.md) | FDM printing on the H2D | the extinguisher's location is still a placeholder |
| [`potentiostat/ezstat-pro/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f1deaa4/potentiostat/ezstat-pro/README.md) | the CubXL's potentiostat | its safety section is electrical only, silent on the electrolytes it plans |
| [`docs/lab-supplies.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f1deaa4/docs/lab-supplies.md) | supply orders | leaded 63/37 solder was ordered: lead belongs in the inventory |
| [`cb154-annotated.pdf`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f1deaa4/cb154-annotated.pdf) | CB 154's floor plan | the template's "lab layout" attachment for today's lab |
| PR #318's notes: [`safety.md`](../notes/safety.md), [`waste.md`](../notes/waste.md), [`floor_cleaning.md`](../notes/floor_cleaning.md), [`atomizer_automation.md`](../notes/atomizer_automation.md), [`icpms.md`](../notes/icpms.md), [`colour_coding.md`](../notes/colour_coding.md), [`lab_r8.md`](../notes/lab_r8.md) | the design's own safety rules | throughout §2 |
| PR #258: [`SOP/sem-eds-polishing-sop.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/c6a3050/SOP/sem-eds-polishing-sop.md) | polishing for SEM and EDS | the metallography SOP's start |

**Procedures in digital-alloy-lab** (`main` has none; all on open pull requests):

| Pull request: file | What | Note |
|---|---|---|
| #253: [`SOP/atomizer-sop.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d/SOP/atomizer-sop.md) | the atomizer run day, as a checklist | the newest; grounding, hearing protection, full-face P3, venting before opening, no compressed air, Class D, the Al/Cu thermite pair |
| #178: [`atomizer-training/sop.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb54/atomizer-training/sop.md), [`daily-sop.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb54/atomizer-training/daily-sop.md), [`manual.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb54/atomizer-training/manual.md), [`equipment.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb54/atomizer-training/equipment.md), [`README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb54/atomizer-training/README.md); [`SOP/lab-safety.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/93fdb54/SOP/lab-safety.md) | the full atomizer SOP, roles on a run day, the maker's manual distilled, consumables, the training videos; the CB 154 rulings | the videos are the nearest thing to training evidence |
| #187: [`powder-dispensing-sop.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/fc594f9/powder-dispensing-sop.md) | weighing and blending by hand | the only SOP on BYU's template; sign-off blank |
| #186: [`vacuum-operating-sop.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/19f638c/vacuum-operating-sop.md), [`powder-disposal-sop.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/19f638c/edison/powder-disposal-sop/powder-disposal-sop.md) | the explosion-proof vacuum; emptying and disposal | gates open; the disposal SOP awaits EHS |
| #181: [`SOP/atomized-powder-sem-prep-sop.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8376ea5/SOP/atomized-powder-sem-prep-sop.md) | SEM stubs and cross-sections of powder | a draft nobody has run |
| #264: [`alloy-corrosion/protocol.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/249056b/alloy-corrosion/protocol.md), [`copper/protocol.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/249056b/alloy-corrosion/copper/protocol.md) | the CubXL corrosion tests | Na₂S gives H₂S with acid; concentrated HNO₃ only in the hood; later HCl, NaOH and H₂SO₄ "each needs its own SOP entry" |
| #263: [`thermo-calc-measurements/sops/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a3b2c16/thermo-calc-measurements/sops/02-single-track-melt-pool.md) (five drafts) | DSC, single-track metallography, density, hardness, outside ICP | SOP 02's Keller's reagent breaks the no-HF rule |
| #294: [`desktop-lpbf/safety.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/safety.md) | a desktop LPBF cell's safety review, with an SOP outline | laser, argon, powder, condensate fire |
| #302, #179, #172, #175, #220: the [collection cup](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/05ee31b/atomizer-collection-cup/procedure.md), the [charge process sheet](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/32a0ee9/atomizer-charge/process-sheet/process_sheet.md), the [rePowder reference's safety notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c/atomizer-charge/repowder-reference/README.md), [sieving](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/da674fe/docs/sieve-order.md), the [bronze run plan](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/25cc027/atomizer-runs/2026-10-630-bronze-run-plan.md) | building and testing the cup; machining and cleaning charges (IPA, heptane); the maker's rules; sieving with bonding and a P100; BN coating in the hood | the BN spray is extremely flammable and contains methanol |
| #106: [`explosibility-extraction/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/e56c00e/edison-trajectories/explosibility-extraction/README.md) | the Bureau of Mines' metal-powder explosibility data (RI 6516, 1964) | for the dust hazard analysis |
| #117: [`onr-yip/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d1ca727/near-term-submissions/onr-yip/README.md), line 446 | a summary of the BN Spray II SDS | read but not stored: fetch it at receiving |

**In powder-doser** (`main` and open pull requests), nothing is an SDS or a full SOP. What bears on the plan:
[`docs/candidate-powders.md`](https://github.com/vertical-cloud-lab/powder-doser/blob/8fc099f/docs/candidate-powders.md)
(handling and storage of the candidate powders), the new-student
[`ORIENTATION.md`](https://github.com/vertical-cloud-lab/powder-doser/blob/e9be13e/docs/ORIENTATION.md) (#198), the
firmware's safety notes ([#100](https://github.com/vertical-cloud-lab/powder-doser/blob/d3a42d7/hardware/test-module/firmware/README.md):
the "!" stop doesn't cut motor power), and the paper draft's safety section
([#97](https://github.com/vertical-cloud-lab/powder-doser/blob/9ecde75/paper/main.tex)), which lists the test
powders, barium chloride (toxic) among them.

**Gaps: no SDS in any of the three repos** for the AlSi10Mg actually in use; argon, nitrogen, helium, forming gas and
liquid argon; IPA, ethanol, methanol, acetone and heptane; HNO₃, HCl, aqua regia's parts, NaOH, KMnO₄ (Weck's), Na₂S,
FeSO₄, potassium ferricyanide and the seawater salts; the BN spray; the Form 4 resins; SAC305 paste and the leaded
solder; the polishing suspensions and mounting compound; pump oil; the quartz sand that buries used filters; indicating
silica gel (the blue kind is cobalt chloride); and DAL's other feedstock (Mn, Cr, Zr, Mg, Cu, Ti, Fe, Ni, Ce, Sc, Er,
Zn, Sn, Al-Li, Al-Sc, Al-Zr) and the bronzes. Each comes from its actual supplier at receiving (§3): the point of
*no SDS, no entry*.

## 8. How this was made, and what's missing

- **Read, not re-run.** The design facts come from PR #318's branch at
  [`0425020`](https://github.com/vertical-cloud-lab/byu-vcl/tree/0425020/vertical-lab) (notes, `r8_store.py`,
  `safety_other.py`, `setup_lab.py`'s floor plan, `out/tray_plan.json`), and the building facts from PR #344 at
  [`13e3002`](https://github.com/vertical-cloud-lab/byu-vcl/tree/13e3002/facility) and its stacked branch at
  [`a8c4d41`](https://github.com/vertical-cloud-lab/byu-vcl/tree/a8c4d41/facility). Nothing was rendered.
- **The regulations** were read on eCFR and osha.gov on 2026-12-01. Paragraph references are to 29 CFR 1910.1450 unless
  another rule is named.
- **The placements** ([`placements/chemical-hygiene-plan.tsv`](placements/chemical-hygiene-plan.tsv)) give each item's
  frame. `scene_mm` is PR #318's floor in millimetres: +x east along the main aisle, +y north, the origin at
  Shuttle 1's centre, as `setup_lab.py` and `safety_other.py` use it. `small_footprint_ft` is the illustrative 3,000,
  6,000 and 10,000 ft² buildings of
  [`small_footprint.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small_footprint.py)
  in feet: x east, y north, from the building's south-west corner. #318's scene has no walls or doors, so the
  entrance stations are placed in the building frames, and the combining step decides which to draw. `tray` means on
  the named tray; `not placed` means the item's station isn't on the floor plan yet.
- **Not done:**
  - no SDS was fetched for the products the lab lacks (§7's gap list); each comes from its actual supplier at receiving;
  - the training hours and stocktake times are *ours*, not measured;
  - whether a ductless hood belongs inside a VLM at all is left as a question (§10), not answered;
  - a lone-worker policy, left out of this set of issues on purpose, though §2.5's chemical steps with nobody on site
    would lean on one.

## 9. What it takes

Paragraph references are to 1910.1450 unless named. "Required" means a rule asks for it; "recommended" means the plan
proposes it as the way to meet one. Prices are list prices seen on 2026-12-01, without tax or shipping; hours, and
prices without a link, are *ours*.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| **The written plan**, with the hazard communication program as a chapter | **Required:** 1910.1450(e)(1)-(3); 1910.1200(e)(1) for the general-industry areas | 1 | the SDS stations, the dashboard, a printed copy in the control room | staff time: 40-80 h to finish this skeleton | yearly review ((e)(4)): 8-16 h |
| **Chemical hygiene officer**, an employee | **Required:** (e)(3)(vii); not a consultant ([2008-02-15](https://www.osha.gov/laws-regs/standardinterpretations/2008-02-15)) | 1, and a deputy | | staff time | 2-4 h a week at round 11's size |
| **SOPs** on BYU's template | **Required:** (e)(3)(i) | about 14 | each station (§2.1) | 4-8 h each, 60-110 h in all | 1-2 h each a year |
| **Chemical inventory**, built by extending the lab's records (the jar store, the registry, MongoDB) | **Recommended;** it produces required lists: 1910.1200(e)(1)(i), IFC §5001.5.2, 40 CFR 370; and a 30-year identity record (1910.1020) | 1 | | 3-6 weeks of software. Bought instead: [ChemInventory](https://www.cheminventory.net/pricing/) free to $99 a year; [Quartzy](https://www.quartzy.com/pricing) Academia $50 a month; [ChemicalSafety](https://chemicalsafety.com/pricing/) $1,099 a year with barcode labels; [eLabFTW](https://www.elabftw.net/) free, self-hosted | stocktakes 1-2 h a quarter; a yearly reconciliation |
| **SDS library**, plus an SDS service | **Required:** access ((h)(1)(ii); 1910.1200(g)(8)); the service **recommended** | 1 | | the library: staff time | [SDS Manager](https://sdsmanager.com/pricing/) free to 200 SDSs; [ChemicalSafety](https://chemicalsafety.com/sds-pricing/) $699 a year for 1,000; [VelocityEHS](https://www.ehs.com/pricing/) by quote |
| **SDS stations:** a tablet in a lockable wall enclosure, kiosk mode, offline cache, on the UPS | **Recommended** way to meet 1910.1200(g)(8) | 1 (3,000 ft²); 3 (6,000-10,000 ft²) | each entrance ([TSV](placements/chemical-hygiene-plan.tsv)) | [Compulocks Apex enclosure](https://www.cdw.com/product/ipad-10th-11th-a16-gen-apex-enclosure-wall-mount-black/8500115) $114.99 and a tablet (about $350): about $465 each | a new tablet every 4-5 years |
| **Printed SDS sets** | **Recommended** backup | 1-2, and the fire department's set (#467) | outside the powder room | [Uline S-15383 SDS center](https://www.uline.com/Product/Detail/S-15383/Safety-Compliance/SDS-Compliance-Center) $86 | reprint on revisions |
| **Jar labels with pictograms** | **Recommended** (lab-use areas); **required** where hazard communication applies: 1910.1200(f)(6) | every jar | the packaging station | none new: its Primera LX500c already prints them ([`notes/colour_bom.md`](../notes/colour_bom.md): $64 for 750 labels) | as now |
| **Portable label printer** for bottles, racks and cylinders | **Recommended;** serves 1910.1200(f)(6) | 1 | receiving, carried to the hoods | [Brady M611 kit](https://www.cdw.com/product/brady-m611-label-printer-b-w-thermal-transfer/8325083) $1,089.99; or [Zebra ZD421t](https://www.cdw.com/product/zebra-zd421-203dpi-thermal-transfer-desktop-printer/6480133) $723.94 with [polyester labels](https://www.cdw.com/product/zebra-label-polyester-2-x-1.25in-thermal-transfer-z-ultimate-3000t/1173274) at $525.99 for 16,560; [Avery GHS labels](https://www.avery.com/products/labels/60505) $83.76 for 500 | labels, $100-300 a year |
| **QR codes** at trays, hoods, cabinets and doors | **Recommended** | about 50 | ([TSV](placements/chemical-hygiene-plan.tsv)) | from the label printer | |
| **Hood airflow monitors**, alarmed locally and to the dashboard | **Required in effect** ((e)(3)(iii)); NFPA 45 7.8.7.1; Z9.5 4.3.3 | 3 ducted hoods; a filter sensor on the ductless one | on each hood | usually a factory option; as a retrofit, [Dwyer 670](https://usa.alphacontrols.com/products/670-fume-hood-monitor) $1,205 | calibrated yearly with the hood test |
| **Hood tests:** tracer gas (ASHRAE 110) as installed, then face velocity and smoke yearly | **Required in effect** ((e)(3)(iii)); NFPA 45 7.14.2; Z9.5 7.2.3.4.7, 7.3.5 | 4 hoods, and the enclosures | | the commissioning test with the hoods | $200-500 a hood a year ([one vendor's figure](https://rdlaboratoryequipment.com/blogs/all/must-meet-fume-hood-certification-requirements), not verified): $800-2,000; [`upkeep.py`](../upkeep.py) already has the visit |
| **Thermoanemometer** for the quarterly in-house checks | **Recommended** | 1 | control room | [TSI VelociCalc 9545-A](https://trutechtools.com/tsi-9545a-velocicalc-air-velocity-meter/) $1,768.50; [Alnor AVM440-A](https://www.globaltestsupply.com/product/alnor-avm440-a-velometer-thermal-anemometer-articulated-probe-humidity) $1,769 | yearly calibration |
| **Designated-area signs** | **Required** where particularly hazardous substances are used ((e)(3)(viii)(A)) | 2 | the glovebox's glove side; tray B's end | under $50 | |
| **Acid and caustic spill kits** | **Recommended** (the spill SOP) | 2 | beside the fume hood and the ICP-MS hood | not priced here | restock after use |
| **Training:** the plan, hazard communication, station sign-offs | **Required:** (f); 1910.1200(h) | everyone on site, and remote operators | | 4-8 h a person to start, about 1 h a station | a 1-2 h refresher a year |
| **Training records, wired to the badge and the job queue** | **Recommended;** records **required** for fit tests (1910.134(m)), hazardous waste (40 CFR 262.17(a)(7)), DOT (49 CFR 172.704(d)), lockout (1910.147(c)(7)(iv)) | 1 | | software time, with the inventory | |
| **Occupational-medicine provider** | **Required:** (g) | 1 | near the building | an agreement; visits not priced here | as needed |
| **Exposure, medical and chemical-identity records** | **Required:** 1910.1020, 30 years | | | archive storage | |

## 10. Questions for a safety professional or the fire marshal

None of these has been asked.

**For a safety professional (or BYU Risk Management and Safety):**
1. Is §1's split right: the atomizer, sieving and the metal printers under hazard communication, the doser, resin
   printing and the PCB line under the Lab Standard? Would UOSH accept one plan that is also the hazard communication
   program?
2. If BYU runs the lab, does its plan reach an off-campus building, who would be the chemical hygiene officer, and is
   there a campus chemical inventory and SDS service the lab should feed instead of building its own?
3. May unpaid students and remote operators be held to §6's training, with access gated in the job queue?
4. Should nickel-bearing powders (the feedstock, 316L) count as particularly hazardous, though nickel is only
   "suspected" (H351)?
5. What face velocity and test schedule for the three ducted hoods, and is a ductless hood inside a Shuttle, returning
   its air into the VLM, acceptable at all?
6. CB 154's inert-gas booth was ruled to need no oxygen detection with at most two cylinders, no manifold and no dewar
   (§7). What do the vertical lab's manifold, nitrogen generator and 180 L dewar need, and who rules on it?
7. Does Utah's R614-4-1 (conductive floors and footwear "in the processing of metal powders") cover the whole floor or
   only the powder areas, and does a static-dissipative floor meet it?

**For the fire marshal:**
1. Will an HMIS produced live from the inventory, by control area, satisfy the permit, and how often do you want it
   updated?
2. Do mixtures made on site (atomized lots, doser charges) count in the inventory by their main component, or does
   each need classing from tests?
3. Are SDS stations at the entrances, plus a printed set for the fire department, what you want at the door, or do you
   want a cabinet of paper SDSs as well?
4. Does a tray of powder jars inside a Shuttle count as storage in that control area, and may it count toward a
   cabinet's allowance if the tray is enclosed? (The same question as [`small-high-bay.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md#what-changes-when-the-building-is-small); asked once, it settles both.)
