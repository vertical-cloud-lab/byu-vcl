# Respirators and a respiratory protection program for the vertical lab (#453)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

*For the vertical lab of [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303) and
[PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318): who would wear a respirator, which one, whether the
rule makes it mandatory, what a written program takes and costs, and where respirators are kept and cleaned.*

This is one of a set of pages, one per standard lab item the design doesn't cover yet, to be combined later with each
other and with [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452) (eyewash, showers, extinguishers, PPE
and gowning). So it stays on respirators. Gowning and the rest of the PPE are #452's, hand-wash sinks
[#462](https://github.com/vertical-cloud-lab/byu-vcl/issues/462)'s, exhausted weighing enclosures
[#461](https://github.com/vertical-cloud-lab/byu-vcl/issues/461)'s, grounding
[#460](https://github.com/vertical-cloud-lab/byu-vcl/issues/460)'s and battery charging
[#466](https://github.com/vertical-cloud-lab/byu-vcl/issues/466)'s; this page points to them where they meet.

- **Read on 2026-12-01** from public pages and this repo. **Nobody was contacted and nothing was ordered.**
- **Planning research, not legal or medical advice.** The university's industrial hygienist, an occupational-health
  clinic and the fire marshal would settle each point
  ([questions](#7-questions-for-a-safety-professional-or-the-fire-marshal)).
- *(ours)* marks our own estimate or reading; *(snippet)* a fact seen only in a search result.
- **Building assumptions,** from [#343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343): about 36 ft clear,
  with the Shuttles at the model's 9.15 m, about 30 ft ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m
  (the 13 units of 10.5 m in the [height
  table](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off)
  are PR #344's array at its own height),
  and a floor of 3,000 to 10,000 ft²
  ([`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)).
  Neither changes who wears a respirator. They change how many powder boundaries there are, so how many cabinets
  ([§5](#5-where-respirators-are-kept-and-cleaned)).
- *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:* "34 ft"
  became "30 ft", and the 10,000 ft² row in §5 now names PR #344's array. Who wears what doesn't change.

| File | What |
| --- | --- |
| this page | the people, the tasks, the choice of respirator, the rule, the program, storage and cleaning, the table, the questions |
| [`placements/respiratory-protection.tsv`](placements/respiratory-protection.tsv) | what needs placing (cabinets, a charging shelf, a wash station, a used-filter can, signs), for the combining step to add as props |

## Short answer

1. **Who.** One person, the weekday day-shift person the lab is planned around (31 of 40 h a week,
   [`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#short-answer),
   [`notes/upkeep.md`](../notes/upkeep.md)), and whoever covers for them: **two or three wearers from the start**, 5-6
   at ten a day. Their respirator tasks are the ones that open a powder path. [`upkeep.py`](../upkeep.py) books 14
   of them: the atomizer's weekly clean, the Aconity's weekly chamber clean and its filter change, the depowdering
   box's filter, the vacuum liners, the sieves and so on. That is **about 290 h a year (5.5 h a week)** *(ours)*. If the
   atomizer SOP's rule is read as written, the crucible hour counts too, and the total is **about 870 h a year**.
   Spills, repairs and, at scale, the EOS's 100 kg containers come on top
   ([§1](#1-who-would-wear-one-and-when)).
2. **Required, not voluntary, for those tasks.** The lab's own atomizer SOP already asks for "the full-face P3
   respirator before the chamber opens" ([`notes/atomizer_automation.md`](../notes/atomizer_automation.md)). A
   respirator the employer requires brings the whole written program for its wearers (29 CFR 1910.134(c)(1), which Utah
   adopts by reference). Voluntary use under Appendix D fits only the leftovers, such as an N95 for restocking sealed
   jars. Air sampling at commissioning decides whether any task can step down
   ([§3](#3-mandatory-or-voluntary)).
3. **Which.**
   - **A full-face respirator with P100 filters** (APF 50) for the atomizer chamber, the LPBF filter changes, spills,
     and any open copper or 316L powder.
   - **A half mask with P100 filters** (APF 10) for short, contained jobs: sieves, the doser's funnels, glovebox gloves,
     pump oil.
   - **A powered air-purifying respirator (PAPR) with a hood** for the person who spends hours a week at the atomizer,
     and for anyone who can't pass a fit test or wears a beard. In a Class II Division 1 area, only an intrinsically
     safe one.
   - **N95s** for voluntary use only.
   - **None of them in an oxygen-deficient atmosphere.** When an O₂ monitor alarms, people leave.
   - **No organic-vapour cartridges planned.** IPA stays in closed vessels and under extraction. If sampling ever
     calls for them, a cartridge change schedule comes with them ([§2](#2-which-respirator-for-each-task)).
4. **The program** ([§4](#4-what-a-written-program-takes)): an administrator, an exposure assessment, a medical
   evaluation, an annual fit test (quantitative for a full face used at APF 50), training, cleaning and storage rules,
   filter rules, records and a yearly review. About **$150-350 a year for an occasional wearer and about $2,000 for
   the main one**, most of it P100 filters and PAPR parts, plus 3-4 h of each wearer's time *(ours)*. **The
   universities near the sites already run programs:** BYU's Risk Management has one, with an administrator, and asks
   for medical clearance, training and fit testing every year; the U of U's EHS pays for medical evaluations and fit
   tests, and the PI buys the respirators. So the lab writes an annex to whichever program applies, rather than one of
   its own.
5. **Where** ([§5](#5-where-respirators-are-kept-and-cleaned)): **a respirator cabinet on the clean side of each powder
   boundary,** beside #452's gowning station: one in a 3,000 ft² building, two at 6,000-10,000 ft² (the lab floor and
   the powder room). The respirator comes off last, after the coat and gloves. It is wiped at the boundary, and
   washed at a small sink beside the cabinet, not at #462's hand-wash sink. Loaded filters go into the grounded metal
   pail as powder waste.
6. **Cost** ([§6](#6-the-table)): **about $6,300-7,000 up front** for three wearers (three full faces and a spare,
   four half masks, one intrinsically safe PAPR with a spare battery, the cabinet, the wash kit and a fit-test kit),
   and **about $2,500-4,000 a year**, before the exposure assessment, which needs a quote.

## 1. Who would wear one, and when

### The people

- **Round 11, the scale-up and three each: one person on the weekday day shift** (`needs.md`'s *People* row). In
  `upkeep.md`'s modelled year they work 31 of 40 h a week: 13 at the atomizer's crucible, 18 on upkeep.
- **Ten a day: 5-6 FTE, or 2.5-3 with crucible robots** (the same row).
- **Their cover.** `upkeep.md` names the one person as a single point of failure: "anyone trained to cover the
  crucible covers the upkeep too". Whoever covers does the same powder tasks, so needs the same respirator, medical
  clearance and fit test. **Plan on two or three enrolled wearers from the first day** *(ours)*.
- **Vendors** (AMAZEMET, Aconity, EOS, and others; `upkeep.py` books an 8 h visit a year each). Their employers
  equip, clear and fit-test them. The lab tells them the hazard and the house rules, and where the spare filters are.
- **Not the arms' work.** The design already keeps people away from most powder: the arms vacuum the atomizer's
  chamber, and "in the automated cell a person stays out of the enclosure while the arms work and the dust settles
  (the SOP's 60 s settle, the vacuum SOP's 60 s after switching off)"
  ([`notes/atomizer_automation.md`](../notes/atomizer_automation.md)). That engineering control comes first. A
  respirator covers what is left to people, and is not a reason to let an arm's job slide back to a person.

### The tasks

Each row is a person's task in [`upkeep.py`](../upkeep.py)'s `TASKS` (key in brackets) that opens a powder path, or
one of the other jobs this issue names. Hours a year are *(ours)*, from the task's interval and duration at round 11's
modelled year: 667 atomizer runs, about 600 sievings and 309 prints.

| Task | Where | How often | Person-hours a year | What's in the air | Respirator |
| --- | --- | --- | --- | --- | --- |
| **The crucible hour** (strip and rebuild, every run) | rePowder: "furnace cold, lid open, chamber door open", the nut put on "through the chamber's left door" ([`crucible_automation.md`](../notes/crucible_automation.md)) | every run | about 585 (13.3 h a week after the ramp) | graphite; BN flakes; alumina-silica insulation, "dusty" (the same note); what settled in the chamber | by the SOP's rule as written, full face P100, as the chamber is open; **a PAPR is the practical choice for 13 h a week**. Sampling may let it step down ([§3](#3-mandatory-or-voluntary)) |
| Atomizer weekly clean (`rp_clean`) | rePowder: chamber, cyclone and powder catch | weekly, 1.5 h | 78 | "the most metal and the finest powder in the lab" ([`notes/safety.md`](../notes/safety.md)) | full face P100, or the PAPR |
| Aconity chamber clean (`ac_weekly`) | Aconity MIDI: chamber, laser window, recoater blade | weekly, 1 h | 52 | AlSi10Mg in the build chamber; spatter and condensate | full face P100, or the PAPR |
| Vacuum liners (`waste`) | the stations' vacuums; the family pails | weekly, 1 h | 52 | fines when the liner is sealed ("a gooseneck twist and conductive tape or two steel ties", [`notes/waste.md`](../notes/waste.md)) | half mask P100; full face if a liner is over the SOP's 25 % |
| Sieving cell IPA and wash-module filter (`sv_ipa`) | sieving cell, inside its downdraft enclosure | weekly, 0.5 h | 26 | IPA vapour; the filter cake, about 2 g of fines a run (`waste.md`) | half mask P100 under the enclosure's extraction |
| Doser and press clean (`dose_clean`) | tray B at Shuttle 1's opening | weekly, 0.5 h | 26 | powder left in funnels, cup nests and the die | half mask P100 (or #461's exhausted enclosure, which might remove the need) |
| DED service (`pm_ded`) | MX-Lab DED: nozzle, window, powder feeders | 4-weekly, 1 h | 13 | open feeders; whatever families it runs | full face P100 |
| Atomizer insulation (`rp_insulation`) | rePowder | every 60 runs, 1 h | 11 | used refractory ceramic fibre (`waste.md`: "bag it: refractory ceramic fibre should not be shed into the air") | full face P100 |
| LPBF circulation filter (`ac_filter`) | Aconity MIDI: "the old one wetted (passivated) first" | every 1,000 build hours, 3 h | about 7.5 | the filter's condensate: the finest, most reactive dust in the lab | **full face P100 or the PAPR**, FR clothing (#452) |
| Depowdering box filter (`dp_filter`) | chapter 5's depowdering box | 4-weekly, 0.5 h | 6.5 | fines from depowdering | full face P100 |
| Mastersizer clean (`ld_clean`) | tray at the opening: "Aero S hopper and venturi" | 4-weekly, 0.5 h | 6.5 | dry-dispersed fines | half mask P100 |
| Recoater blade (`ac_blade`) | Aconity MIDI | every 40 prints, 0.5 h | 4 | powder on the blade and the bed | half mask P100 |
| Glovebox gloves and box filters (`gb_halfyear`) | the floor glovebox and tray K's | twice a year, 1.5 h | 3 | fines on the old gloves and in the box filters | half mask P100 |
| Atomizer pump oil (`rp_pump_oil`) | rePowder's vacuum pump | quarterly, 0.5 h | 2 | oil mist carrying fines | half mask P100: P-series is oil-proof, an N95 is not |
| Finest sieves replaced (`sv_replace`) | sieving cell | twice a year, 0.5 h | 1 | fines in the cloth | half mask P100 |
| **Total, the 14 upkeep tasks** | | | **about 290 (5.5 h a week)** | | |
| **Visible spills** | anywhere on the floor | unplanned | | "For any visible layer on the floor: restrict access, ventilate, and call EHS" (the vacuum SOP, section 8, in [`notes/floor_cleaning.md`](../notes/floor_cleaning.md)); the bulk comes up with non-sparking scoops and natural-bristle brushes | full face P100 or the PAPR, and only people enrolled and fit-tested |
| **The explosion-proof vacuum** (#366) | the stations' vacuums; unit 3 on the floor | each use | | emptying and sealing liners; a wet separator's sludge, daily if one is chosen (NFPA 484 in `floor_cleaning.md`) | half mask P100; full face for sludge. If the floor is a person's job instead of unit 3's (option E), that is 9.3 h a week more vacuuming (`floor_cleaning.md`): one more reason for the robot |
| **The EOS M 400-4** (scale-up) | its unpacking station, the EOS zone | per build | | powder "by the 100 kg in EOS's containers", handled by people, with no MiR dock ([`notes/scaleup.md`](../notes/scaleup.md)) | full face P100 or the PAPR |
| **Repairs** | wherever `upkeep.py`'s failures land (a recoater crash, a melt fault) | unplanned | | as for the planned task at that machine | as for that task |
| Restocking feedstock and lots (`store_n`, `store_o`) | trays N and O at the opening | weekly | 52 | sealed jars | none; N95 if someone asks (voluntary) |
| **Machining** (#367) | the turning cell | daily | | an enclosed lathe; chips, not dust; IPA in two closed 0.7 L vessels, "the IPA steps only while people are in" ([`notes/machining.md`](../notes/machining.md)) | **none expected.** The enclosure, and a mist collector if the alcohol MQL needs one, are the controls; hearing protection is #452's |

**Not in the list:** loading a crucible charge (solid feedstock, not powder), the jars in the Shuttles (sealed, moved
by the arms), and the arms' own work. **The VLMs' height doesn't add a respirator task:** a jar broken in a Shuttle
comes to the opening on its tray, and the rare job inside a 30 ft unit is fall protection's question
([#456](https://github.com/vertical-cloud-lab/byu-vcl/issues/456)) before it is a respirator's.

## 2. Which respirator for each task

### What is in the air, and its limit

| Material | Where | OSHA limit (8 h) | Other limit | Notes |
| --- | --- | --- | --- | --- |
| Aluminium (AlSi10Mg and the lab's own Al alloys) | most powder tasks | 15 mg/m³ total, 5 respirable ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#uosh-which-parts-of-29-cfr-1910-matter)) | | the main powder; flammable solid, water-reactive (its SDS) |
| Copper | the Cu family at the atomizer; OFE Cu at #367's lathe | 1 mg/m³ (dusts and mists) | | a fifth of aluminium's respirable limit, a fifteenth of its total |
| 316L (Ni 10-14 %, Cr 16-18 %, Mn up to 2 %) | the EOS and the DED, if they run it | Ni 1 mg/m³; Cr metal 1 mg/m³; Mn 5 mg/m³ ceiling | NIOSH REL for nickel 0.015 mg/m³, as a carcinogen | a laser melting stainless may make some hexavalent chromium, which has its own standard (1910.1026); a question for sampling |
| Refractory ceramic fibre (the atomizer's alumina-silica insulation) | the crucible hour, `rp_insulation` | none of its own | NIOSH REL 0.5 fibres/cm³ | fibre heated past about 1,000 °C can turn partly to cristobalite (crystalline silica); the copper runs come near that, so sample the used insulation |
| Graphite, boron nitride | the crucible hour | synthetic graphite 15 total, 5 respirable | | low toxicity; dust |
| Isopropanol | sieve wash, #367's baths | 400 ppm | | in closed vessels and under extraction; its smell is noticed far below the limit |
| Argon, nitrogen | the stations' gas, the N₂ generator | none: they displace oxygen | | **no air-purifying respirator helps**; leave on an O₂ alarm |

The limits for copper and 316L's nickel are 5 to more than 300 times tighter than aluminium's respirable one. That,
rather than aluminium, is
what pushes the open-powder tasks to a full face or a PAPR once the lab runs more than one family.

### The respirators

APF is the assigned protection factor, from 1910.134's Table 1: the workplace concentration a respirator is trusted
to cut down to the limit. A half mask is trusted to cut it tenfold, a full face fiftyfold.

| Respirator | APF | Fit test | For | Why |
| --- | --- | --- | --- | --- |
| **Full facepiece, P100 filters** (3M 6800 or FF-402 with 2091 or 7093) | 50 | yearly, **quantitative** (a qualitative test only clears a fit factor of 100, so only APF 10: 1910.134(f)(6)) | the SOP's chamber work, LPBF filters, spills, the DED, open Cu or 316L | the SOP's "full-face P3"; covers the eyes too; APF 50 is the margin the tighter limits need |
| **Half mask, P100 filters** (3M 6500QL or 7500 series) | 10 | yearly, qualitative is enough | short, contained jobs (the table's "half mask" rows) | cheaper, lighter, easy to fit-test in-house |
| **PAPR with a hood** (3M Versaflo TR-800 with an S-series hood, or similar) | 25; 1,000 for a hood the maker has tested to that level (Table 1, note 4) | none for a loose-fitting hood | the crucible hour and the weekly cleans for the main wearer; anyone who fails a fit test or has a beard | blown air is far easier to wear for hours than breathing through filters; no seal, so no fit test and no facial-hair rule (1910.134(g)(1)(i)(A) applies to tight-fitting facepieces only) |
| **N95 filtering facepiece** (3M 8210, or 8511 with a valve) | 10 | none needed for voluntary use | voluntary use only | the cheapest; no oil resistance, so not for the pump oil |

**Why P100 and not N95 on the elastomerics.** 1910.134(d)(3)(iv) accepts any NIOSH-certified particulate filter, but:
the condensate in an LPBF filter is far finer than the powder; P100 stops 99.97 % at the most penetrating size,
N95 95 %; P-series filters are oil-proof (the pump oil); and a pair costs only a few dollars more.

**A PAPR is an electrical device.** The dust hazard analysis decides which areas are classified. Where Group E metal
dust is present in hazardous quantities the area is Class II **Division 1** (`floor_cleaning.md`, quoting the NEC and
OSHA's technical manual). A PAPR worn there should be listed intrinsically safe for it. 3M's Versaflo TR-800 is: with
its TR-830 battery it is classified by UL as intrinsically safe for "Class I, II, III; Division 1 (Includes Division
2); Groups C, D, E, F, G; T4" (3M's TR-800N user instructions). The same instructions say its charger is not
intrinsically safe, and that batteries and filters are changed "in non-hazardous locations only". 3M's Versaflo FAQ
says the cheaper TR-600 is not intrinsically safe *(snippet)*, so a TR-600 stays in unclassified areas. Its batteries
charge
on the clean side, outside any classified area (#466).

**No vapour cartridges.** IPA is the only solvent in quantity: under about 20 L on site (`needs.md`), in closed vessels,
under the sieving cell's extraction and the hood. Respirators aren't the control for it. If sampling ever finds a need,
1910.134(d)(3)(iii)(B) requires a cartridge change schedule (or an end-of-service-life indicator), worked out from the
maker's service-life data.

**Particulate filters have no fixed change schedule in the rule**: they are changed when breathing through them gets
harder, or when they are damaged or soiled. For combustible metal fines the lab's own rule should be stricter
*(ours)*: new P100s after every LPBF filter change, spill and Cu-family clean, and otherwise weekly. Loaded filters
are powder waste, into the grounded metal pail (`waste.md`: "anything with visible powder goes in the metal pail").
Never blow a filter clean.

**What a respirator doesn't do.** It doesn't stop powder settling on skin and clothing (#452's coats and gloves), and
it doesn't replace laser eyewear for printer service (#452), hearing protection (#452) or the oxygen monitors
([`notes/safety.md`](../notes/safety.md)).

## 3. Mandatory or voluntary?

### The rule

Utah runs its own OSHA plan. UOSH adopts all of 29 CFR 1910 by reference (R614-1-4), so 1910.134 applies as written
([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what)).

- **The trigger, (c)(1):** "In any workplace where respirators are necessary to protect the health of the employee or
  whenever respirators are required by the employer, the employer shall establish and implement a written
  respiratory protection program with worksite-specific procedures."
- **Voluntary use, (c)(2):** the employer may allow respirators where they aren't required, if their use won't itself
  create a hazard, and must give users Appendix D. For voluntary elastomerics or PAPRs, the program still needs the
  parts that make sure the user "is medically able to use that respirator, and that the respirator is cleaned, stored,
  and maintained". **Exception:** people whose only respirator is a voluntary filtering facepiece (an N95) needn't be
  in the written program.
- **The estimate, (d)(1)(iii):** the employer identifies the hazard with "a reasonable estimate of employee
  exposures", and "where the employer cannot identify or reasonably estimate the employee exposure, the employer
  shall consider the atmosphere to be IDLH". So an exposure assessment isn't optional: without one, the rule's
  default is the most protective respirator there is.

### What that means here

1. **The SOP has already decided the atomizer.** "The full-face P3 respirator before the chamber opens" is a
   respirator required by the employer, so (c)(1) applies to everyone who opens that chamber, whatever the
   concentration turns out to be.
2. **For the rest, it depends on the estimate, and there are no measurements yet.** The lab doesn't exist, so the
   estimate has to come from objective data: published measurements at similar operations, and the makers' own
   instructions. What there is points the same way:
   - **NIOSH's health hazard evaluation of a metal powder-bed and DED facility** (HHE 2023-0034-3409, February 2025;
     316L, Inconel 718, Ti-6Al-4V and AlSi10Mg among its powders) found that "none of the personal breathing zone
     concentrations of elements exceeded their respective occupational exposure limits", and still recommended that
     "all staff present in the PBF room should wear PAPRs", because the particle counts gave no reason to drop the
     company's rule. Management and workers ranked "cleaning/bag swap on dry tiger vacs" (a dry vacuum's liner) as the
     task with the highest exposure potential, ahead of sieving and loading powder. Of the wipes taken from PAPRs,
     some kept on the clean side of the change room, "all samples showed contamination with metals".
   - **NIOSH's guide for metal AM** (publication 2020-114) lists manual powder loading, sieving outside the machine
     and "removing/installing high efficiency particulate air (HEPA) filters" as the tasks with the higher potential
     for exposure.
   - **A Swedish LPBF plant** (Ljunggren et al. 2019; Hastelloy X, a nickel-based superalloy) found exposure peaks at
     sawing parts off the plate and removing excess powder. After the plant required PAPRs with P3 filters for open
     powder handling, the workers' biomonitoring no longer rose over the working week.
   - **Makers and agencies:** SLM Solutions' facility paper asks for a "NIOSH full face respirator or powered air
     purifying respirator (PAPR)" whenever the machine's doors are open or powder is handled; the UK HSE found its
     sites issuing loose-fitting powered respirators with P3 filters (and warns that respirators come after
     containment and extraction, not instead of them); Finland's FIOH says "use a powered air-purifying respirator
     with particle filters" during metal 3D printing work.

   Most of §1's tasks are on those lists: the filter changes, the vacuum liners, the sieves, loading the EOS. And
   (d)(1)(iii) treats an exposure the employer can't estimate as IDLH. So until there are measurements, the respirator
   is "necessary to protect the health of the employee" for those tasks as well.
3. **So: required use for the tasks in §1's table from the first day** *(ours)*, then **air sampling at
   commissioning** for each task: personal breathing-zone samples for total and respirable dust and the metals, fibres
   on the insulation jobs, and Cr(VI) where stainless is melted. Where results are well under the limits, the
   hygienist may let a task step down to voluntary use, or to a half mask. Where they aren't, the task keeps its
   respirator and gets an engineering fix: more extraction, a glovebox, or the arm.
4. **Voluntary use for the rest:** a box of N95s at each cabinet, the Appendix D sheet beside it, and nothing else
   needed for those wearers.

### Students

**OSHA, and so UOSH, covers employees.** OSHA's interpretations say its coverage "does not extend to unpaid students"
(1999) and that "if a student receives no monetary or other compensation for work performed, it is Federal OSHA's view
they are not an employee" (2017; the same letter notes some states treat them as employees of public universities).
Paid students are employees: BYU's Laboratory and Chemical Safety Program says "OSHA considers graduate students who
get paid for working in a lab as employees".

**It shouldn't matter here.** Whoever does §1's tasks needs the same respirator, clearance and fit test, paid or not.
BYU's own procedure already speaks of "employees/students" for voluntary use, and other universities' programs cover
"employees, students and visitors" (Utah State) or "all employees, students, volunteers, and contractors" (Florida).
The U of U's program page names only employees. **Enrol every wearer, and ask the program to confirm it takes unpaid
students** ([question 1](#7-questions-for-a-safety-professional-or-the-fire-marshal)).

## 4. What a written program takes

| Element | Rule | What it means here | Who |
| --- | --- | --- | --- |
| **A written program**, specific to the worksite | (c)(1) | the university's program plus a lab annex: §1's task list, §2's choices, the filter rule, §5's storage and cleaning | the administrator and the lab |
| **An administrator**, "qualified by appropriate training or experience" | (c)(3) | runs the program, and evaluates it every year | the university's program administrator; a lab respirator lead for the annex |
| **An exposure assessment** | (d)(1)(iii) | §3: objective data first, sampling at commissioning, again when a process changes | the industrial hygienist |
| **A medical evaluation** before the fit test or first use | (e)(1)-(e)(2) | the Appendix C questionnaire, reviewed by a physician or other licensed health care professional, with an exam if they want one | an occupational-health provider |
| **Re-evaluation** when symptoms, the clinician, the fit test or a change in work call for it | (e)(7) | not on a fixed calendar in the rule; BYU's and the U's programs repeat it every year ([below](#a-university-program-or-the-labs-own)) | the same |
| **Fit testing** before first use, with any new facepiece, and yearly | (f)(2) | qualitative for half masks; **quantitative for a full face used at APF 50** ((f)(6)-(f)(7): fit factor 500); none for a loose-fitting PAPR hood | the program, or a clinic |
| **Use rules** | (g) | no facial hair under a tight-fitting seal; a seal check each time it goes on (Appendix B-1); leave the area to change filters or wash | each wearer |
| **Cleaning, storage, inspection, repair** | (h), Appendix B-2 | §5 | each wearer; the lead checks |
| **Filters** | (d)(3)(iii)-(iv), (j) | NIOSH-labelled P100s; the lab's change rule (§2) | the lead keeps stock |
| **Training**, before use and yearly | (k) | the hazards, fit, use, limits, care; Appendix D for voluntary users | the program, plus a lab-specific half hour |
| **Program evaluation** | (l) | yearly: ask the wearers, check the task list against the year's work | the administrator |
| **Records** | (m) | medical records kept as 1910.1020 says (the length of employment plus 30 years); fit test records until the next test | the program |
| **At no cost to the wearer** | (c)(4) | respirators, filters, training and medical evaluations | the lab or the university |

### Cost per wearer per year

*(ours)*, from the prices in [§6](#6-the-table). The exposure assessment and the administrator's time are the
program's, so they are left out.

| | Occasional wearer (the cover) | Main wearer (the day-shift person) |
| --- | --- | --- |
| Medical evaluation, yearly under BYU's and the U's rules | $25-29 online ([3M RespExam](https://respexam.com/faq.asp)), or $0 if the university pays (the U does) | the same |
| Fit test, yearly | $50-150 per mask model in Utah ([BlueHive](https://bluehive.com/states/utah/services/respirator-fit-testing/)); quantitative for the full face; $0 if the university does it | the same, for two facepieces; none for the PAPR's hood |
| Respirators, spread over their life | a full face ($295) and a half mask ($43): about $70 a year over five years | the same, plus the PAPR ($2,324-2,707, and a $1,595 spare battery) |
| P100 filters ($15 a pair) | about 10 pairs: $150 | about 60 pairs (weekly, plus heavy tasks): $900 |
| PAPR hoods and HE filters | none | 4-6 of each: $780-1,170 |
| Wipes, bags, N95s | about $50 | about $150 |
| Time | 3-4 h: training, the fit test, the questionnaire | the same, plus the daily wipe and weekly wash |
| **A year** | **about $150-350** after the respirators | **about $1,900-2,400** after the PAPR |

OSHA proposed in July 2025 to drop the medical evaluation for filtering facepieces and loose-fitting PAPRs ([Federal
Register](https://www.govinfo.gov/content/pkg/FR-2025-07-01/html/2025-12235.htm)). Whether that became final wasn't
checked, and the universities' own rules would still apply.

### A university program, or the lab's own?

**The program follows the employer, not the building.** An off-campus lease is still a worksite of whoever employs the
people in it.

| If the lab is run by | Its program | What it gives | What's left to the lab |
| --- | --- | --- | --- |
| **BYU** (`zoning-and-safety.md`'s "if BYU runs it" row) | Risk Management's Respiratory Protection Program, with a named program administrator ([risk tip](https://risk.byu.edu/risk-tip/inhalation-hazard-protection-fundamentals)) | "Employees must be medically cleared, trained, and respirator fit tested prior to respirator use", and again "on an annual basis" ([respiratory protection](https://risk.byu.edu/risk-tip/respiratory-protection)). The supervisor fills in a Respirator Request/Hazard Assessment Form; "Risk Management will provide respirators and cartridges as needed"; voluntary users fill in a Voluntary Use Respirator Request Form and read Appendix D ([procedure](https://risk.byu.edu/00000176-909b-deb6-a77f-f4fb13420001/respiratory-training-and-fit-test-request-procedures)). Single-strap dust masks: "Do NOT USE on campus" | the request form for §1's tasks, the annex, the cabinet and stock. The written program itself sits behind a BYU login and wasn't read. Who pays for the evaluations and fit tests wasn't found; the lab safety program says "the department must provide, at no cost to the employee, the proper respiratory protective equipment" ([program](https://risk.byu.edu/00000177-ac92-d076-ab7f-aed6c1b00001/laboratory-and-chemical-safety-program)) |
| **The U of U** (`small-high-bay.md`'s "part of the U" option) | EHS's Respiratory Protection Program ([guidelines](https://www.ehs.utah.edu/guidelines/respiratory-protection/)), for "all employees who are required to wear air-purifying respirators" and voluntary users | "A DOEH physician will review respirator medical questionnaires. Quantitative fit testing is completed at the RedMed clinic" ([clearance](https://www.ehs.utah.edu/guidelines/respirator-medical-clearance-fit-testing/)). EHS will "fund medical evaluations and fit tests"; medical evaluations "upon initial employment and annually thereafter" ([SOP, 2017](https://d2vxd53ymoe6ju.cloudfront.net/wp-content/uploads/sites/4/20170602091127/Respiratory-Protection-SOP-04.14.2017-signed.pdf)) | the PI will "purchase and provide approved respirators and replacement cartridges" (the same SOP); the annex |
| **Neither** (a company or consortium of its own) | its own | nothing | everything in the table above: a written program (one commercial service lists one at $250, undated: [price sheet](https://leadingageil.org/resources/enews/NATIONALFIT.pdf)), a qualified administrator, a clinic for evaluations and fit tests, and training. UOSH's consultation service is free and issues no citations ([OSHA](https://www.osha.gov/stateplans/ut)) |

**Both universities ask for more than OSHA:** a medical evaluation every year, where 1910.134(e)(7) asks for one only
when something changes. Plan on the stricter rule.

**Recommended** *(ours)*: join the university's program. The lab's own part is small: the annex (§1-§2 and §5 of this
page, cut down), one person as the lab's respirator lead (stock, the filter rule, records, the cabinet), and the
commissioning samples.

## 5. Where respirators are kept and cleaned

**The rule.** "All respirators shall be stored to protect them from damage, contamination, dust, sunlight, extreme
temperatures, excessive moisture, and damaging chemicals" (1910.134(h)(2)(i)). Cleaning is Appendix B-2: take it
apart, wash in warm water (43 °C, 110 °F, at most) with a mild detergent, rinse, disinfect if it is shared, air-dry.

**So not at the stations.** The fines that brushing and vacuuming stir up "settle all over the booth"
([`notes/atom_sleeve.md`](../notes/atom_sleeve.md)). A respirator hung there collects what it is meant to keep out.

### At the powder boundary, on the clean side

**One respirator cabinet on the clean side of each powder boundary, at #452's gowning station.** It holds:
- a labelled bag or bin for each wearer's own respirator (exclusive use: 1910.134(h)(1));
- spare P100 filters and a spare facepiece in each size;
- the PAPR, its hood and its charger on a shelf, outside any classified area (one 120 V outlet; #466);
- a box of N95s and the Appendix D sheet, for voluntary users;
- cleaning wipes, a small mirror for the seal check, the log.

**How many.**

| Building ([`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)) | Powder boundaries | Cabinets |
| --- | --- | --- |
| about 3,000 ft² (round 11's floor; no powder room, stock in cabinets) | one: the lab floor | 1 |
| about 6,000 ft² (adds a 440 ft² powder room on an outside wall, the EOS and the Meltio cell) | two: the lab floor and the powder room | 2 |
| about 10,000 ft² (the same, bigger rooms, PR #344's array: 8 units of 15.15 m, or 13 of 10.5 m under 36 ft) | two | 2 |
| ten a day (20,000-25,000 ft², [`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#short-answer)) | as #452 draws them | one per gowning station |

**Where in the scene.** The powder boundary isn't drawn yet. #452 sets it, and the cabinet goes on its clean side.
In the current scene ([`out/safety.json`](../out/safety.json), coordinates in mm), the powder stations run along the
north row (their Class D units stand at x -8,050 by the glovebox, -5,150 by the rePowder, 1,750 between the Shuttles
and 5,380 by the Aconity, all near y -1,200), with the DED's at (4,900, -6,650) and the EOS's at (-9,450, -9,550). The
aisle's west end, where `safety_other.py` hung an ABC unit (at -11,833, -3,714) "on
the paths people walk to the exits" ([`notes/safety.md`](../notes/safety.md)), is the likely entry. The combining step
should fit the cabinet with the same
`places_check` the extinguishers used, clear of docks, lanes and pivot circles.

### The order at the boundary

This has to fit #452's doffing sequence (its "No. 32" dirty-side logic) and #462's "coat off, gloves off, tacky mat,
wash hands". **The respirator goes on early and comes off last** *(ours)*: it keeps protecting while a dusty coat comes
off.

- **In:** wash hands; coat on (#452's ESD coat); respirator from the cabinet, put on, seal-checked (Appendix B-1);
  gloves on; across the mat into the powder side.
- **Out:** outer gloves off on the dirty side; coat off, rolled inward, on the dirty side; respirator's outside wiped
  with a damp wipe; **loaded filters off and into the grounded can**, with the wipe; across the mat; **respirator
  off by the straps**; inner gloves off; wash hands (#462); then the respirator is cleaned and stored.

**NIOSH's version, for a PAPR and a coverall** (the health hazard evaluation in [§3](#3-mandatory-or-voluntary),
adapted from CDC's healthcare sequence), takes the hood off earlier: outer gloves wiped and off, then the hood off
and bagged "for storage in the clean side", then the suit, the boot covers and the inner gloves, then hands washed.
Either way the facepiece or hood is wiped and bagged before it reaches the cabinet. That matters: NIOSH found metal
on every PAPR it wiped, including those kept on the clean side, and recommends wet-wiping them after every use and
not storing them where powder is handled.

**The combining step should check this against #452's order:** if #452 puts the respirator anywhere else in the
sequence, one of the two pages changes.

### Cleaning

- **Daily, at the cabinet:** wipe the facepiece inside and out (3M 504-type wipes), let it dry, bag it.
- **Weekly, or after a dusty job:** wash it as Appendix B-2 says.
- **Not at #462's hand-wash sink,** which is for hands: a small sink beside the cabinet with warm water (a mixing valve
  holding it under 43 °C) and a drying rack *(ours)*. It can share #462's plumbing run. Wiping first keeps the
  powder out of the drain (`waste.md`: solids shouldn't reach one).
- **Shared respirators** (the spare, the PAPR if two people use it) are cleaned and disinfected before someone else
  wears them ((h)(1)(ii)).

### For spills

The spill respirators are the wearers' own, fit-tested ones, from the cabinet. A spare pair of P100s goes in #452's
metal-powder spill kit. There is no "emergency respirator" in the rule's sense
((h)(2)(ii)): a spill isn't an IDLH atmosphere, and an O₂ alarm means leaving, not putting on a respirator.

## 6. The table

| Item | Required or recommended | Count | Location | Rough cost | Recurring cost or effort |
| --- | --- | --- | --- | --- | --- |
| A written program: the university's, plus a lab annex | **Required:** 1910.134(c)(1), since the atomizer SOP requires a respirator | 1 | the university's program; the annex beside the lab's SOPs | staff time; a commercial service lists a written program at $250 (undated, [price sheet](https://leadingageil.org/resources/enews/NATIONALFIT.pdf)) | reviewed yearly ((l)), and whenever a task changes |
| Program administrator, and a lab respirator lead | **Required:** (c)(3) | 1 + 1 | the university; the lab | staff time | the lead: about 20-40 h a year *(ours)*: stock, records, the cabinet, the yearly review |
| Exposure assessment: objective data now, air sampling at commissioning | **Required:** (d)(1)(iii) (without an estimate, the rule assumes IDLH) | each of §1's tasks once, again after a change | §1's tasks | a quote: staff time if the university's hygienist does it | after any process change |
| Medical evaluation | **Required:** (e)(1); yearly under BYU's and the U's rules | 3 wearers (5-6 at ten a day) | online, or the university's provider | $25-29 each online ([3M RespExam](https://respexam.com/faq.asp)); $0 if the university pays | yearly |
| Fit test | **Required:** (f)(2), yearly; quantitative for a full face used at APF 50 ((f)(6)-(f)(7)) | each wearer, each facepiece | the university (the U: its clinic), or a Utah clinic | $50-150 per mask model in Utah ([BlueHive](https://bluehive.com/states/utah/services/respirator-fit-testing/)) | yearly, about 0.5 h a wearer |
| Training | **Required:** (k) | each wearer | the university's course, and half an hour on the lab's tasks | staff time | yearly, 1-2 h a wearer |
| Full-face respirator, 3M 6800 (sizes as fit-tested) | **Required** for the SOP's chamber work; chosen under (d) | 3 + 1 spare | the cabinet | $295 ([Uline H-1471](https://www.uline.com/Product/Detail/H-1471/3M-Reusable-Respirators/3M-6800-Full-Face-Respirator-Medium)); $177-231 at Zoro *(snippet)* | parts as they wear; a new one every few years *(ours)* |
| P100 filters, 3M 2091 | **Required:** (d)(3)(iv), a NIOSH particulate filter; the lab's change rule (§2) | about 80 pairs a year *(ours)* | the cabinet | $15 a pair ([Uline S-17120](https://www.uline.com/Product/Detail/S-17120/Reusable-Respirators/3M-2091-Particulate-Filter-P100)) | about $1,200 a year |
| Half mask, 3M 6502QL (sizes as fit-tested) | Recommended, for §1's short jobs | 3 + 1 spare | the cabinet | $43 ([Uline H-9542](https://www.uline.com/Product/Detail/H-9542/Reusable-Respirators/3M-6502QL-Half-Face-Respirator-Medium)) | a new one every few years |
| PAPR, intrinsically safe: 3M Versaflo TR-800-ECK (blower, S-433L hood, TR-6710N HE filter, TR-830 battery, charger) | Recommended: the long tasks, beards, failed fit tests; intrinsically safe because of Class II Division 1 areas | 1 (2 at ten a day) | the cabinet's shelf; the charger on the clean side, outside classified areas (#466) | $2,324-2,707 ([Enviro Safety Products](https://envirosafetyproducts.com/3m-versaflo-tr-800-eck-powered-air-purifying-respirator-easy-clean-kit.html), $2,386 on sale; Zoro, Airgas *(snippets)*) | HE filters $95 ([TR-6710N](https://www.uline.com/Product/Detail/S-26523/Reusable-Respirators/3M-TR-6710N-HE-Filter)) and hoods $100 ([S-433L](https://www.uline.com/Product/Detail/S-25664)), 4-6 of each: $780-1,170 a year *(ours)* |
| Spare intrinsically safe battery, 3M TR-830 | Recommended: a charged spare for a full shift | 1 | the cabinet's shelf | $1,595 ([Uline S-26518](https://www.uline.com/Product/Detail/S-26518/Reusable-Respirators/3M-TR-830-Intrinsically-Safe-Battery)) | a new one every few years *(ours)* |
| N95s, 3M 8210, and the Appendix D sheet | Recommended for voluntary use; Appendix D **required** for voluntary users ((c)(2)(i)) | a box of 20 at each cabinet | the cabinet | $28 a box ([Uline S-5688](https://www.uline.com/Product/Detail/S-5688/Disposable-Masks/3M-8210-N95-Industrial-Respirator)); Appendix D free ([OSHA](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134AppD)) | a few boxes a year |
| Respirator cabinet | **Required** in effect: storage that keeps out dust and contamination ((h)(2)(i)) | 1 (3,000 ft²); 2 (6,000-10,000 ft²) | the clean side of each powder boundary, at #452's gowning station | about $180 for a three-shelf wall cabinet ([Durham 052-50](https://www.tractorsupply.com/tsc/product/durham-mfg-spill-control-respirator-cabinet-052-50), *snippet*); or $145 for a one-respirator wall case ([Allegro 4500](https://zoro.com/allegro-industries-respirator-wall-case-blackyellow-4500/i/G0355783), *snippet*) | none |
| Storage bags | Recommended ((h)(2)) | one a respirator | in the cabinet | $8.69 each, zip ([Allegro 2000](https://zoro.com/allegro-industries-respirator-storage-bag-clear-vinyl-2000/i/G702693545), *snippet*) | when worn |
| Respirator cleaning wipes, 3M 504 | Recommended ((h)(1), Appendix B-2) | at each cabinet | the cabinet | $60-95 a box of 100 ([Uline S-19288](https://www.uline.com/Product/Detail/S-19288/Reusable-Respirators/3M-504-Respirator-Cleaning-Wipes); Zoro *(snippet)*) | 3-5 boxes a year *(ours)* |
| Wash station: a small sink with tempered water (43 °C at most), a drying rack, a cleaning kit | Cleaning **required** ((h)(1)); a sink of its own recommended *(ours)* | 1 a cabinet | beside the cabinet, on the clean side | kit $134 ([Allegro 4001](https://www.zoro.com/allegro-industries-respirator-cleaning-kit-4001/i/G3408745), *snippet*); the sink and its plumbing in #462's contractor quote | a weekly wash, about 15 min a wearer *(ours)* |
| Qualitative fit-test kit, 3M FT-30 | Recommended only if the program doesn't fit-test half masks itself | 1 | the office or control room, not the lab floor | $540 ([Uline S-20379](https://www.uline.com/Product/Detail/S-20379/Reusable-Respirators/3M-FT-30-Fit-Test-Kit-Bitter)) | refills $38 ([3M fit test kits](https://www.uline.com/BL_673/3M-Fit-Test-Kits)) |
| Used-filter can: lidded, grounded steel | Recommended: loaded filters are combustible metal waste (`waste.md`) | 1 a boundary, or #371's metal pail if it is at the doffing point | the dirty side, at the doffing point | in the waste station's list | emptied with the powder waste |
| Signs: "Respirator required for the listed tasks" at the boundary; "Respirators" on the cabinet | Recommended | 2 a boundary | the boundary; the cabinet | about $20 each *(ours)* | none |

**About $6,300-7,000 up front** for three wearers with one cabinet (two cabinets add about $300), of which the PAPR
and its spare battery are about $4,000-4,300. Leaving out the fit-test kit and the spare battery: about $4,200-4,800.
**About $2,500-4,000 a year:** filters $1,200, PAPR parts $780-1,170, wipes and N95s $250-600, and $240-540 for
medical evaluations and fit tests if the university doesn't pay for them. Not priced: the exposure assessment, and the
wash station's sink and plumbing. People's time: 3-4 h a year for each wearer, 20-40 h for the lead *(ours)*. Prices
were read on 2026-12-01; those marked *snippet* came from search results, as the shop's page refused automated
reading.

## 7. Questions for a safety professional or the fire marshal

**For the industrial hygienist (or the university's respiratory protection program):**
1. Will the university's program enrol this lab's people: staff, student employees, unpaid students and visiting
   researchers? Is a lab annex to the university's written program enough, or does the lab need its own?
2. Which tasks should be sampled at commissioning, and for what? We'd propose total and respirable dust and the metals
   (Al, Cu, Ni, Cr, Mn) on §1's tasks, fibres and cristobalite on the insulation jobs, and Cr(VI) wherever stainless is
   melted (the DED, an LPBF filter after 316L).
3. Can the atomizer SOP's full-face rule step down for the crucible hour once the arms' vacuuming and the settle are
   measured, or does any open chamber keep it?
4. Is a hooded PAPR acceptable in place of the full face for the long tasks, and is the maker's APF 1,000 evidence for
   its hood accepted here?
5. How often should someone wearing a respirator 15-20 h a week be medically re-evaluated?
6. Is the filter rule in §2 (new P100s after each heavy task, otherwise weekly) right for combustible metal fines?
7. Is a sink of its own needed for respirators, or are wipes at the cabinet and a weekly wash elsewhere enough?

**For the fire marshal (and whoever does the dust hazard analysis):**

8. Which areas will be Class II Division 1 or 2? Must a PAPR worn there be listed intrinsically safe, and where may its
   batteries charge?
9. May respirators and spare filters be kept inside the powder room, or only outside its control area as §5 assumes?
10. Does anything in the respirator cabinet (PAPR batteries, wipes with alcohol) change what may stand at the powder
    boundary?

## Sources

**This repo** (PR #318's branch unless a link says otherwise):
- [`notes/atomizer_automation.md`](../notes/atomizer_automation.md): the SOP's full-face P3 rule and the 60 s settle;
  [`notes/atom_sleeve.md`](../notes/atom_sleeve.md): fines "settle all over the booth";
  [`notes/crucible_automation.md`](../notes/crucible_automation.md): the crucible hour, the chamber door open, the
  dusty insulation.
- [`upkeep.py`](../upkeep.py) `TASKS` and [`notes/upkeep.md`](../notes/upkeep.md): every person's task, interval and
  duration; the one person's 31 h week.
- [`notes/safety.md`](../notes/safety.md): the stations, their coordinates, the O₂ monitors and their signs.
- [`notes/floor_cleaning.md`](../notes/floor_cleaning.md) (#366): the vacuum SOP's spill rule, NFPA 484's vacuum and
  wet-separator rules, Division 1 for Group E dust.
- [`notes/machining.md`](../notes/machining.md) (#367): the enclosed lathe, the closed IPA vessels.
- [`notes/waste.md`](../notes/waste.md): liners, the metal pail, refractory ceramic fibre to be bagged.
- [`notes/scaleup.md`](../notes/scaleup.md): the EOS's 100 kg containers handled by people.
- PR #344:
  [`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md)
  (UOSH, R614-1-4, 1910.134, the aluminium limit, the powder room),
  [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md) (people, IPA on site),
  [`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/utilities.md) (water and drains, read for the wash station),
  [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md) (the height table) and
  [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md) (3,000-10,000 ft²; the stacked branch).

**The rule:**
- OSHA, 29 CFR 1910.134: https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134; Appendix D:
  https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134AppD; Appendix B-1 and B-2 (seal checks, cleaning):
  https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134AppB1, https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134AppB2
- OSHA Table Z-1 (copper, nickel, chromium, manganese, graphite, isopropanol):
  https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1000TABLEZ-1
- NIOSH, refractory ceramic fibres, publication 2006-123 (REL 0.5 fibres/cm³): https://www.cdc.gov/niosh/docs/2006-123
- Utah's state plan: https://www.osha.gov/stateplans/ut; R614-1-4:
  https://www.law.cornell.edu/regulations/utah/Utah-Admin-Code-R614-1-4
- OSHA on students: https://www.osha.gov/laws-regs/standardinterpretations/1999-03-05,
  https://www.osha.gov/laws-regs/standardinterpretations/2017-04-10-0
- OSHA's July 2025 proposal on medical evaluations:
  https://www.govinfo.gov/content/pkg/FR-2025-07-01/html/2025-12235.htm

**The universities:**
- BYU Risk Management: https://risk.byu.edu/risk-tip/respiratory-protection,
  https://risk.byu.edu/risk-tip/inhalation-hazard-protection-fundamentals,
  https://risk.byu.edu/00000176-909b-deb6-a77f-f4fb13420001/respiratory-training-and-fit-test-request-procedures,
  https://risk.byu.edu/00000177-ac92-d076-ab7f-aed6c1b00001/laboratory-and-chemical-safety-program
- University of Utah EHS: https://www.ehs.utah.edu/guidelines/respiratory-protection/,
  https://www.ehs.utah.edu/guidelines/respirator-medical-clearance-fit-testing/,
  https://d2vxd53ymoe6ju.cloudfront.net/wp-content/uploads/sites/4/20170602091127/Respiratory-Protection-SOP-04.14.2017-signed.pdf
- Utah State EHS: https://research.usu.edu/ehs/training-and-resources/respiratory-protection; University of Florida EHS:
  https://www.ehs.ufl.edu/departments/occupational-safety-risk/industrial-hygiene-occupational-safety/respirator-protection-policy/

**Metal AM exposure:**
- NIOSH HHE 2023-0034-3409 (February 2025): https://www.cdc.gov/niosh/hhe/reports/pdfs/2023-0034-3409.pdf
- NIOSH publication 2020-114: https://stacks.cdc.gov/view/cdc/86045
- Ljunggren et al. 2019, Safety and Health at Work: https://pmc.ncbi.nlm.nih.gov/articles/PMC6933169/
- SLM Solutions, preparing the AM facility (archived):
  https://web.archive.org/web/20231022061609/https://www.slm-solutions.com/fileadmin/Content/Additive_Manufacturing/SLMSolutionsWhitePaper_PreparingTheAMFacility.pdf
- HSE RR1195: https://www.hse.gov.uk/Research/assets/docs/rr1195.pdf
- FIOH (2025):
  https://www.ttl.fi/sites/default/files/2025-04/control-approach_exposure-control-in-metal-3d-printing-work.pdf

**Equipment:** 3M's TR-800N user instructions, May 2025 (Uline's copy), for the intrinsic-safety listing and its
conditions: https://img.uline.com/is/content/uline/IH-12623VNDpdf. Prices: the links in [§6](#6-the-table); costs of
evaluations and fit tests: https://respexam.com/faq.asp,
https://bluehive.com/states/utah/services/respirator-fit-testing/,
https://leadingageil.org/resources/enews/NATIONALFIT.pdf.

