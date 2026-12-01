# Exposure monitoring and medical surveillance: the air, the noise, and who gets checked (#469, #303)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

*If we were to build a facility like this* (the [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303)
visualizations, [PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318)), what would we measure in the air and
in the noise, when, and which medical checks would follow? Asked on
[#469](https://github.com/vertical-cloud-lab/byu-vcl/issues/469), one of a set of issues opened on 2026-12-01, one per
standard lab item the design doesn't cover yet. They will be combined later, so this page stays on its topic and points
to its siblings for the rest: respirators and their program (#453), exhausted enclosures (#461), hydrogen detection
(#464), egress and alarms (#467), and eyewash, showers, extinguishers, PPE and gowning (#452).

- **Read on 2026-12-01** from public pages and this repo. **Nobody was contacted and nothing was ordered.** This is
  planning research, not industrial-hygiene or medical advice. A certified industrial hygienist (CIH), an
  occupational-medicine physician and the fire marshal would settle each point.
- **The building**, as the issue asks: about **36 ft clear** (the Newmark feedback on #343), with the VLMs at the
  model's **9.15 m, about 30 ft** ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m; the 13 units of 10.5 m
  in [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/sites.md#height-is-a-variable-not-a-cut-off)
  are PR #344's array at its own height,
  and **3,000-10,000 ft² of floor** (the 2026-11-28 request on #343, worked out in
  [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)).
- *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:* the VLMs
  were 34 ft (10.5 m) here, and the high-surface cleaning row now says 30 ft. No sample, count or cost depends on it.
- **Labels** as in the facility folder: *published* (read on the maker's or regulator's own page), *snippet* (seen only
  in a search result) and *ours* (our estimate or arithmetic).
- **Short names for the facility docs**, all on PR #344's branch:
  [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md),
  [`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md),
  [`utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/utilities.md) and
  [`sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/sites.md), plus
  [`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md) on the
  branch stacked on it.
- **DAL** is [digital-alloy-lab](https://github.com/vertical-cloud-lab/digital-alloy-lab), the alloy lab whose work the
  vertical lab automates, and **CB 154** is the lab's room on campus today, with DAL's atomizer in its own enclosure.

## Short answer

- **What to sample:** respirable and inhalable dust on the people, with the filters run for **aluminium, silicon,
  magnesium, copper, manganese, iron, zinc, nickel, chromium and titanium**, which is what DAL's alloys hold (§2.1).
  **No cobalt, beryllium or cadmium** is in any of them, and lead only as traces. Hexavalent chromium only when a
  chromium-bearing alloy is melted or printed in air.
- **ACGIH's limits bind, not OSHA's:** aluminium 1 mg/m³ respirable against OSHA's 5; manganese 0.02 against a
  ceiling of 5. **And aluminium isn't always first:** for the C63000 bronze, copper and manganese reach their TLVs
  first; for Al-HS1 and the campaign's 5 % Mn alloys manganese does, at about 0.4 mg/m³ of dust (§2.2).
- **A baseline survey by a CIH** at design review, at commissioning before lights-out, and 3-6 months later. Sample
  by task: the robots leave people the liner and filter changes, the spills, and **the high surfaces of a 36 ft room**
  (§2.3). **About $25,000** (about $14,000 if the university's own hygienist does it), then **$1,500-4,000 a year**
  (§3).
- **Noise probably doesn't trigger hearing conservation.** The loudest published source is the ATEX vacuum, 78 dB(A)
  at 1 m, and people spend minutes, not hours, beside it. The atomizer's induction and ultrasonics aren't published,
  and DAL's SOP already asks for hearing protection there. A day of the survey settles it; the trigger is 85 dBA over
  8 hours (1910.95). At 3,000 ft² the compressor and chiller share the lab room, so buy quiet ones (§4).
- **Medical surveillance required by rule:** a **respirator medical evaluation and a yearly fit test** for anyone
  DAL's SOP puts in a full-face P3 (1910.134; #453 runs the program), about $100-175 a person a year, and
  **audiograms** only if the survey finds 85 dBA. None of the lab's metals has an OSHA surveillance standard of its
  own. **Recommended:** a baseline exam with spirometry for each powder worker (§5).
- **Real-time monitors:** keep #318's 23 AirGradient ONEs and add **three more** (the machining cell, the
  powder-room door, the clean side), **an outdoor reference** for inversions and smoke, and **a rented DustTrak** to
  calibrate them. They stop at about 500 µg/m³, half aluminium's TLV, so they are leak detectors, not exposure meters.
  They **feed the dashboard and an on-call notice that holds powder steps at that station,** not the fire, O₂ or
  hydrogen alarms (§6). The current lab's own unit, in CB 154, passed 25 µg/m³ in one episode in five months, so a threshold near there
  stays quiet.

## 1. What the other docs already settle

| Settled | Where |
|---|---|
| **UOSH, not federal OSHA, enforces,** and it adopts all of 29 CFR 1910 by reference (Utah Admin. Code R614-1-4) | [`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what) |
| **Atomizing, printing and bulk powder come under hazard communication (1910.1200) and the general-industry limits,** not the lab standard (1910.1450), which covers only "laboratory use". The etching and polishing bench may count as a laboratory | [`zoning-and-safety.md`, "UOSH"](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#uosh-which-parts-of-29-cfr-1910-matter) |
| **A respirator worn for powder handling or filter changes** needs a written program, medical evaluation and fit testing (1910.134) | the same; the program itself is #453's |
| **OSHA's aluminium limit:** 15 mg/m³ total and 5 mg/m³ respirable, 8-hour average | the same |
| **OSHA on the lab standard's scope:** "Most quality control laboratories and pilot plants would not qualify" as laboratory use, and anything outside it falls under the full Subpart Z standards | [OSHA interpretation, 1991-02-08](https://www.osha.gov/laws-regs/standardinterpretations/1991-02-08); [1910.1450(a)(3)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450) |
| **Open powder only in inerted enclosures or under local exhaust;** dust collectors outside, or a listed wet collector indoors; no more than 1/32 in of dust on any surface | [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion); flows and enclosures are #461's |
| **Alarms go to people on call and to the dashboard, and each drives a safe state:** stop atomizing, close the gas valves, park the robots, keep the exhaust running. Safety functions stay local and hard-wired | [`zoning-and-safety.md`, "Running it remotely"](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely) |
| **People:** one person on the weekday day shift (31 h a week) in round 11; 5-6 FTE at ten a day | [`needs.md`, Short answer](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#short-answer) |
| **Exhaust:** about 2,000-4,000 CFM beyond the hood's 440 CFM in round 11, 4,000-8,000 CFM at ten a day (*ours* there) | [`needs.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#5-heat-cooling-and-exhaust) |
| **The plant:** the N₂ generator, the air compressor and a ThermoFlex 900 chiller stand in the 800 mm gap between the Shuttles in #318. At 3,000 ft² the chiller stands along one wall of the lab room; from 6,000 ft² there is a plant room | [`needs.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#1-what-is-in-the-lab); [`small-high-bay.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md) |
| **An AirGradient ONE on every powered tray and floor station, 23 in all,** with its data path (MQTT to the lab's HiveMQ, then MongoDB). "Read its PM channel as an alarm for powder escaping, not as an exposure measurement." Not rated for a classified dust area | [`notes/airgradient.md`](../notes/airgradient.md#inside-a-shuttle-tray-dust-airflow-and-what-it-does-not-cover); [README, round 14](../README.md) |
| **O₂ monitors** at every argon user and at the N₂ generator (PureAire 99028, alarms at 19.5 and 18.0 %) | [`notes/safety.md`](../notes/safety.md#oxygen-monitors-where-argon-and-nitrogen-are-used) |
| **DAL's atomizer SOP:** "wear hearing protection while the ultrasonics or the induction generator run"; "put on the full-face P3 respirator before opening the chamber or handling powder"; a 60 s settle | [DAL `SOP/atomizer-sop.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/863a73d/SOP/atomizer-sop.md), steps 3-4; [`notes/atomizer_automation.md`](../notes/atomizer_automation.md) |
| **What stays a person's job at the atomizer:** sealing and carrying the vacuum's liner, swapping argon cylinders, the pump's oil and filters, the HEPA into sand, drilling out a closed nozzle | [`notes/atomizer_automation.md`](../notes/atomizer_automation.md#what-stays-a-persons-job-and-why) |
| **BYU's lab plan already promises a medical consultation** after symptoms, when monitoring calls for medical surveillance, and after a spill, leak, explosion or similar event, at no cost to the employee | [BYU Engineering lab safety plan and chemical hygiene plan](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf), p. 17 |

So this page adds the measuring: what, how, when, and what it costs.

## 2. What to sample

### 2.1 The materials, and what is in them

From DAL's repo and the three SDSs in this repo's root.
Where DAL gives a range, the table gives the specification's limits; "≤" is a maximum.

| Material | Where in the lab | What is in it besides aluminium, wt % | Size | Source |
|---|---|---|---|---|
| **AlSi10Mg powder** | blend feedstock, LPBF benchmark | Si 9-11, Mg 0.2-0.45, Fe ≤0.55, Mn ≤0.45, Ti ≤0.15, Zn ≤0.1, Cu, Ni and Sn ≤0.05 each, Pb ≤0.03 | 15-45 µm | [DAL `alloy-workflow-review.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ecac08e/alloy-workflow-review.md) |
| **Silicon powder** | blend feedstock | Si 98-99.5; one lot by EDS also Fe 1.1, Al 1.5, Ca 0.4 | about 40 µm; one lot 100-200 mesh | [DAL `sem-eds-feedstock`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9ae2c34/preliminary-data/sem-eds-feedstock/README.md); [SDS](../../silicon-powder-mcmaster-carr-sds-2014400%20SDS%20SI101%20011020.pdf) |
| **1100 aluminium wire** | blend feedstock | Al over 98.9; Cu 0.05-0.20, Ni under 0.06, Pb under 0.03 | wire | [SDS](../../aluminum-1100-wire-sds-0217200%20SDS%20Alum%20041116.pdf) |
| **6063 bar** | atomizer charges | Si 0.2-0.6, Mg 0.45-0.9, Fe ≤0.35; Cu, Mn, Cr, Zn and Ti ≤0.10 each | bar | [DAL `composition_spread.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14d236c/atomizer-charge/composition_spread.py) |
| **4047** | atomized in October | Si 11-13, Fe ≤0.8, Cu ≤0.3, Zn ≤0.2, Mn ≤0.15, Mg ≤0.1, Cr and Ti ≤0.05 | | the same; [DAL `runs.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13/atomizer-runs/runs.csv) |
| **C63000 nickel-aluminium bronze** | atomized five times, 2026-10-27 to 11-13, about 4.5 kg charged | **copper the balance, Al 9-11, Ni 4-5.5, Fe 2-4, Mn ≤1.5,** Si ≤0.25, Zn ≤0.30 | median 104 µm by volume; 188 g under 63 µm; 0.016 % by mass under 20 µm | [DAL provenance](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13/atomizer-runs/2026-10-27-nab-k7m2q9/provenance.md); [run plan](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/25cc027/atomizer-runs/2026-10-630-bronze-run-plan.md) |
| **Additions for the aluminium campaign**, shipped about 2026-11-14 | weighed into blends by the doser | **chromium, titanium and tin powders (0-45 µm); zinc and manganese (0-150 µm);** erbium, scandium; magnesium as pieces | as listed | [digital-alloy-lab#146](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/146) |
| **Planned** for the campaign | the same | Al-Zr and Al-Li master alloys, iron, cerium, nickel powder (for Cu-10Ni). Upper bounds in its design space: Mn 5, Cr 2, Zr 2, Mg 6, Si 12.6, Cu 6, Ti 0.5, Fe 2, Ni 5, Ce 12, Sc 0.8, Li 3, Er 3, Zn 7, Sn 2 | | [DAL design space](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8f19443/powder-acquisition/design-space-and-minimum-feedstock-set-2026-10.md) |
| **Commercial LPBF baselines** (planned) | the Aconity | EOS Al5X1: Mg 2.5-4.2, Zr 0.6-1.8, Mn 0.1-1.0. Höganäs Al-HS1: **Mn 4.8,** Cr 0.8, Zr 0.8. A Scalmalloy-type: Sc 0.68-0.84 | | [DAL `alloys.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9495d4a/al-campaign-paper/data/alloys.csv) |
| **A stainless powder** for the first prints (grade not stated), and stainless or Ti-6Al-4V build plates as options | LPBF | **chromium and nickel** (molybdenum in 316L); Ti, Al, V | | [DAL `alloy-workflow-review.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ecac08e/alloy-workflow-review.md); [`plate-materials.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d/desktop-lpbf/plate-materials.csv) |
| **Charge cups and plugs** | the machining cell (#367) | 4N-5N aluminium and OFE copper | bar | [`notes/machining.md`](../notes/machining.md) |
| **Atomizer plates and sonotrode** | consumables | tungsten-coated carbon fibre (the W wears through), molybdenum, a tungsten alloy | | [DAL provenance](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13/atomizer-runs/2026-10-27-nab-k7m2q9/provenance.md) |

**So, element by element:**

- **Aluminium:** everything.
- **Silicon, magnesium, iron, zinc, titanium, tin:** in most alloys, and as powders.
- **Copper:** the bronze, the copper cups, up to 6 % in the campaign.
- **Manganese:** up to 1.5 % in the bronze, 4.8 % in Al-HS1, up to 5 % in the campaign, and as a powder. **The bronze
  run plan names Mn and Zn as its most volatile elements at 1,300 °C**, so the melt's condensate, and the HEPA dust
  that collects it, will be richer in manganese than the alloy is.
- **Nickel:** 4-5.5 % in the bronze, a stainless powder, nickel powder planned.
- **Chromium:** a chromium powder on hand, up to 2 % in the campaign, 0.8 % in Al-HS1, stainless. DAL's own shopping
  list flags "Cr(VI) potential on heating" ([DAL](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6630e76/powder-master-alloy-shopping-list.md)). Nothing
  hexavalent is stocked.
- **Cobalt: none,** in any material found.
- **Beryllium: none.** Beryllium copper is explicitly excluded in DAL, and the only beryllium in the lab is the X-ray
  tubes' windows ([`notes/waste.md`](../notes/waste.md)).
- **Lead:** trace only, as specification limits of 0.03-0.05 % (1100, AlSi10Mg, the copper reference alloys).
- **Cadmium: none.** Scandium, zirconium, lithium, erbium and cerium are in or planned for the campaign.

**Other dusts and fumes** in the same notes:

- **Boron nitride spray** (methanol carrier) on the crucibles, under extraction ([`notes/atom_bn.md`](../notes/atom_bn.md)).
- **Graphite** from the crucible, nozzle, seal and nut ([`notes/atom_crucible.md`](../notes/atom_crucible.md)).
- **The furnace's alumina-silica refractory ceramic fibre insulation**, which "should not be shed into the air"
  ([`notes/waste.md`](../notes/waste.md)). Fibres are sampled differently (NIOSH 7400).
- **Polishing:** SiC papers, alumina, diamond, colloidal silica, in wet processes.
- **Dry sand** for Class D fires and for the vacuum's HEPA: it is quartz, though coarse and handled rarely.
- **IPA** at the machining cell, the sieve wash and the Form Wash.

**Don't take the limits from these SDSs.** The AlSi10Mg SDS gives "No limit" from OSHA and "5 mg/m3 (Fumes)" from
ACGIH for aluminium, and 0.3 mg/m³ "as SiO2" for silicon. The silicon SDS gives an ACGIH TLV of 10 mg/m³. The 1100
SDS gives none at all. §2.2 has the current values. The AlSi10Mg SDS does carry **H334** (may cause allergy or asthma
symptoms or breathing difficulties if inhaled) and **H373** (organ damage through prolonged or repeated exposure), which
matter for §5.

### 2.2 The limits: OSHA's PELs against ACGIH's TLVs

8-hour averages in mg/m³ unless marked. R is the respirable fraction, I inhalable, T OSHA's "total dust". OSHA's PELs
are 29 CFR 1910.1000 Table Z-1, which UOSH enforces ([Table Z-1](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1000TABLEZ1);
OSHA's [annotated table](https://www.osha.gov/annotated-pels/table-z-1) lists Cal/OSHA's and NIOSH's values beside them
and links to ACGIH's pages). NIOSH's are from its [Pocket Guide](https://www.cdc.gov/niosh/npg/). ACGIH's are its current
TLVs, read on ACGIH's substance pages and in OSHA's
[chemical database](https://www.osha.gov/chemicaldata/496), which gives each TLV's year; ACGIH's spring 2026 list
proposes no change to any of them. The TLVs are copyrighted, so check them against ACGIH's booklet before use.

| Substance | OSHA PEL | ACGIH TLV | NIOSH REL | In the lab |
|---|---|---|---|---|
| **Aluminium** metal and insoluble compounds | 15 T, 5 R | **1 R** | 10 T, 5 R | everything |
| **Silicon** | 15 T, 5 R | none of its own; ACGIH's guidance for particles not otherwise specified is 10 I, 3 R | 10 T, 5 R | most alloys, a powder |
| **Copper**, dusts and mists | 1 | 1 | 1 | the bronze, the cups |
| Copper, fume | 0.1 | 0.2 | 0.1 | melting the bronze |
| **Manganese** | 5 (ceiling) | **0.02 R, 0.1 I** | 1 (short-term 3) | the bronze, Al-HS1, the campaign, a powder |
| **Nickel**, metal and insoluble compounds | 1 | 1.5 I (the metal, A5); 0.2 I (insoluble compounds, A1: a confirmed human carcinogen) | 0.015 (a potential carcinogen) | the bronze, stainless, a powder planned |
| Nickel, soluble compounds | 1 | 0.1 I | 0.015 | |
| **Chromium** metal | 1 | 0.5 I | 0.5 | a powder, the campaign, stainless |
| Chromium(III) compounds | 0.5 | **0.003 I** (2018); a skin and respiratory sensitizer if water-soluble | 0.5 | oxidized fines and fume |
| **Chromium(VI)** | 0.005, action level 0.0025 (1910.1026) | 0.0002 I (short-term 0.0005); A1, a sensitizer | 0.0002 | if chromium is melted in air |
| Cobalt | 0.1 | 0.02 I (2019); a sensitizer | 0.05 | **none** |
| Iron oxide | 10 (fume) | 5 R | 5 | most alloys |
| Zinc oxide | 5 (fume); 15 T, 5 R (dust) | 2 R (short-term 10 R) | 5 | evaporates from the bronze |
| Magnesium oxide fume | 15 T | 10 I | none | the Al-Mg alloys |
| Zirconium | 5 | 5 (short-term 10) | 5 (short-term 10) | the campaign |
| Crystalline silica (quartz) | 0.05 R, action level 0.025 (1910.1053) | 0.025 R | 0.05 R | the dry sand |
| Graphite, synthetic | 15 T, 5 R | 2 R | none | the crucibles |
| Refractory ceramic fibres | none of their own | 0.2 fibres/cm³ | 0.5 fibres/cm³ (not re-checked) | the furnace's insulation |
| Particles not otherwise regulated (boron nitride, scandium, erbium) | 15 T, 5 R | 10 I, 3 R (a guideline, not a TLV) | none | |
| Lead | 0.05, action level 0.03 (1910.1025) | 0.05 | 0.05 | traces |
| Isopropanol | 400 ppm | 200 ppm (short-term 400) | 400 ppm (short-term 500) (not re-checked) | the machining cell, washes |

**Three things follow:**

- **ACGIH's limits are the ones that bind,** by a factor of 5 for aluminium (1 against 5 mg/m³ respirable), 250 for
  manganese (0.02 respirable against a ceiling of 5) and about 170 for chromium(III). Utah enforces the PELs, but the
  PELs date mostly from 1971, and OSHA itself suggests employers look at the newer limits
  ([annotated tables](https://www.osha.gov/annotated-pels)). This page plans to the lower of the two (§8 asks the
  university which it uses).
- **Aluminium isn't always the element that binds.** Divide each element's TLV by its share of the alloy, and the
  smallest result is the dust concentration at which the first element reaches its limit (*ours*; maximum
  contents, ACGIH's values above):

  | Alloy | First to reach its TLV | At this much dust | Then |
  |---|---|---|---|
  | AlSi10Mg, 4047, 6063, 1100 | aluminium | about 1.1 mg/m³ R | manganese at 4.4 |
  | C63000 bronze | **copper and manganese, together** | 1.25 (Cu); 1.33 R (Mn) | nickel, as insoluble compounds, at 3.6 I |
  | Höganäs Al-HS1, or the campaign's 5 % Mn | **manganese** | **0.4 mg/m³ R** | aluminium at 1.1 R |
  | The campaign's 2 % Cr, or Al-HS1's 0.8 % | **chromium, if its oxidized fines count as Cr(III)** | 0.15-0.4 I | as chromium metal, 25-60 I |
  | A 316L-type stainless | chromium (as Cr(III)); Cr(VI) in any fume | 0.02 I | manganese at 1.0 R |

  And the condensate is richer in the volatile elements than the alloy, so for the bronze, manganese and zinc come
  first in the chamber's and the HEPA's dust.
- **So the analysis panel is: aluminium, silicon, magnesium, copper, manganese, iron, zinc, nickel, chromium and
  titanium,** from every filter, plus zirconium and scandium once the campaign uses them. Chromium(VI) only when a
  chromium-bearing alloy is melted or printed. No cobalt, beryllium or cadmium is needed. **Whether chromium in an
  oxidized metal fine counts as chromium metal or chromium(III)** is a question for the CIH (§8).

### 2.3 Where it would come from, task by task

The robots do most of the powder work in #318, so most rows are an arm's job. A person's exposure comes from the rows
marked "person", from upsets, and from what escapes and drifts. Finland's occupational health institute puts the
highest particle exposure in metal printing in post-processing (cutting and grinding printed parts, "almost always
performed manually"), and the dusting risk in sieving and loading powder; its checklist starts with "utilize automation
and closed systems as much as possible" ([FIOH, *Exposure control in metal 3D printing work*](https://www.ttl.fi/sites/default/files/2025-04/control-approach_exposure-control-in-metal-3d-printing-work.pdf)).
In #318 the post-processing is automated and mostly wet (wire EDM, machining with alcohol, wet polishing).

| Task | Where | Done by | What gets airborne | Sample |
|---|---|---|---|---|
| **Opening the atomizer chamber, brushing and vacuuming the powder out** | rePowder | the arms; people stay out through the 60 s settle ([`notes/atomizer_automation.md`](../notes/atomizer_automation.md)) | fines from the powder and the melt's condensate | area at the door; task if a person ever does it |
| **Sealing and carrying the vacuum's liner; the HEPA into sand; the pump's oil and filters** | rePowder, waste pails | person | the liner's and the filter's dust; dry sand is quartz | task |
| **Sieving** | sieving cell, a downdraft enclosure | arm; a person changes screens | fines | area at the open front; task for screens |
| **Depowdering, build-plate removal, filter changes** | Aconity MIDI (the EOS M 400-4 at scale-up) | arm; a person changes the filters | fines and condensate. A filter change opens the printer's whole fume path, so sample the first one (*ours*) | task |
| **Antechamber transfers** | the glovebox and tray K | arm | little, unless the antechamber is opened dirty | area |
| **Filling and closing jars** | packaging bench | arm | fines | area |
| **Turning aluminium and OFE copper with alcohol MQL; IPA baths; vacuum drying** ([`notes/machining.md`](../notes/machining.md)) | machining cell | arm | IPA vapour and mist; few metal fines (chips are coarse) | area; IPA badge |
| **Boron nitride spraying, graphite work, drilling out a closed nozzle** | the atomizer's furnace | arm, under extraction; a person drills | BN, graphite | task for the drilling |
| **Cleaning the high surfaces:** the Shuttles' roofs at about 30 ft (9.15 m), the cable trays at 4.3 m, the joists | everywhere | a person on a lift (#456) | settled fines, stirred back into the air at the person's face | task. **In a 36 ft room this may be the dirtiest job in the lab:** fines that escape settle on every high surface, and the 1/32 in housekeeping rule covers those too |
| **Spill clean-up** | anywhere | a person, or the floor-cleaning MiR250 with the stations' ATEX vacuums (#366) | the spill | task whenever it happens during the survey |
| **Etching (Weck's), polishing, ICP-MS digestion** | trays, the fume hood | arm, person | mists inside a hood | under the chemical hygiene plan; no routine air sampling |
| **DED and wire EDM** | south row | the machines | fume inside the DED's enclosure; the EDM works under deionised water | area at the DED's door |

### 2.4 How to sample

- **Respirable dust:** a cyclone on the lapel (for example SKC's aluminium cyclone at 2.5 L/min), weighed by NIOSH 0600
  and then digested for metals. This is what aluminium's TLV and OSHA's respirable limit are written for.
- **Inhalable dust:** an IOM sampler at 2 L/min, what ACGIH's inhalable TLVs for nickel, cobalt and chromium are written
  for. OSHA's "total dust" is a 37 mm closed-face cassette, which catches less of a coarse powder than the IOM, so
  wear both if the CIH wants to compare against both.
- **Metals:** by ICP (NIOSH 7300, 7302 or 7303, or OSHA ID-125G) from the same filters. Name every element in §2.1
  when ordering, and ask which of them the lab's digestion recovers.
- **Hexavalent chromium,** only if §2.1 has chromium that is melted or printed: a separate PVC filter, NIOSH 7605 or
  OSHA ID-215.
- **IPA:** passive badges, or charcoal tubes by NIOSH 1400.
- **Surfaces:** wipes for metals (NIOSH 9102), with a template so results compare.
- **In real time:** a DustTrak beside each AirGradient for the correction factors (§6). A condensation particle counter
  (TSI's P-Trak) on the printers and the DED during the baseline would show the ultrafine condensate that neither the
  AirGradients nor the filters size (*ours*; the CIH may bring one).

## 3. The baseline survey, and sampling after it

### Who and when

- **Who:** a CIH. If BYU runs the lab, the university's own safety office would normally do it; the College of
  Engineering already has an industrial hygienist ([`notes/safety.md`](../notes/safety.md#the-bill-outsafetyjson-bom)).
  Otherwise a consultant (§7 has rough rates).
- **Free, for a small employer:** UOSH's consultation service samples air and noise at no charge for Utah employers with
  up to 250 staff ([UOSH](https://laborcommission.utah.gov/divisions/uosh/consultation)). A company running the lab
  might qualify; the university, with far more staff, wouldn't.
- **When, three times:**
  1. **At design review:** the CIH reads the dust hazard analysis and the exhaust design (#461), and sets the exposure
     groups below. Cheap, and it decides where the sampling goes.
  2. **At commissioning:** with the real powders, the exhaust balanced, the enclosures certified, and **before the lab
     runs lights-out**. Two or three working days, covering every task in §2.3 at least once.
  3. **Three to six months later,** once the jobs that come round less often (an Aconity filter change, a sieve-screen
     change, cleaning the high surfaces) have happened at least once.

### The exposure groups

Automation moves exposure from the routine shift to the jobs people still do. In round 11 one person covers all of them,
so group the samples by **task**, not by job title:

| Group | Who | Sample |
|---|---|---|
| **Operator, routine** | the day-shift person | full-shift personal samples, paired respirable and inhalable; one or two days |
| **Powder tasks** | the same person, or a technician | task samples (15-60 min) for each row of §2.3 marked "person" |
| **Maintenance and upsets** | a technician | task samples on filter changes, nozzle drilling, high-surface cleaning, and any spill clean-up during the survey |
| **Clean side** | the control room, offices, visitors' route | area samples and surface wipes; they should read like background |

### What it covers

- **Air, personal:** paired respirable (cyclone) and inhalable (IOM) or total (37 mm cassette) samples on the
  person, analysed for every element in §2.1 from the same filter, as in §2.4.
- **Air, area:** at six or so AirGradient spots (the rePowder, the sieving cell, the Aconity's depowdering, the
  packaging bench, the machining cell, the clean side), **side by side with the AirGradient and a DustTrak**, so each
  powder gets its own correction factor (§6).
- **Surface wipes** for metals on the clean side, the MiR250s' top modules, the VLM openings and door handles, to show
  whether powder is being carried out of the powder area.
- **IPA** with passive badges, at the machining cell's alcohol MQL and baths, the sieve-wash module and the Form Wash.
- **Noise:** a sound-level map and a full-shift dosimeter on the operator (§4).
- **Not this page's:** hood face velocities and the enclosures' capture (#461), and fit testing (#453). The CIH would
  normally check all of these on the same visits.

**About 70 lab analyses** (*ours*): 12 full-shift personal (3 days × 2 people × 2 samplers), 30 task (15 tasks × 2),
12 area, 4 IPA badges, 10 wipes, and blanks.

### After the baseline

Use AIHA's exposure control categories, which grade each group by how close the upper end of its exposures (its 95th
percentile) comes to the limit (AIHA, *A Strategy for Assessing and Managing Occupational Exposures*, 4th ed., 2015).
The bands are AIHA's; the follow-up in each is common practice, written here as *ours*. Neither is a rule:

| 95th percentile, against the lower of PEL and TLV | What follows |
|---|---|
| under 10 % | no routine sampling; re-check every 2-3 years or at a change |
| 10-50 % | re-sample that group once a year |
| 50-100 % | improve the controls, sample twice a year, consider medical surveillance |
| over 100 % | controls first; respirators until they work; medical surveillance |

**Re-sample whenever** an alloy family is added (above all one with Ni, Co or Cr), an enclosure or the exhaust
changes, the EOS or the Meltio cell arrives, or the lab moves to ten a day.

### What it costs

*Ours*, from §7's prices:

| | Cost |
|---|---|
| **The CIH's time:** a day at design review, three on site at commissioning, two at the follow-up, about four writing up (80 h) | about **$10,000-11,500** at the medians of federal contract ceiling rates, $129/h for an industrial hygienist and $144/h for a CIH ([GSA CALC](https://api.gsa.gov/acquisition/calc/v3/api/ceilingrates/?keyword=industrial%20hygienist)). A private consultant may charge more; travel is extra |
| **Analyses at the first visit:** about 60 filters, each weighed ($30) and run for ten metals ($95), at an AIHA-accredited public lab ([WOHL's fee schedule](https://www.slh.wisc.edu/wp-content/uploads/2026/11/2026-Fee-Schedule.pdf)), plus badges and wipes | about **$9,000** |
| **Analyses at the follow-up:** about 30 filters | about **$3,750** |
| **A DustTrak** for the baseline month | **$1,200-2,100** rented |
| **The baseline in all** | **about $25,000**, or **about $14,000** if the university's own hygienist does the work and only the analyses and the rental are paid |

**After the baseline,** about **$3,500-4,000 a year** if both groups land in the 10-50 % band (a day of the CIH's
time and about 16 filters), or about **$1,500 a year** averaged if everything lands under 10 %. At ten a day, with
5-6 people and more groups, about $6,000-8,000 a year.

## 4. Noise

### The rule

- **OSHA 29 CFR 1910.95:** a permissible limit of **90 dBA as an 8-hour average, with a 5 dB exchange rate**, and an
  **action level of 85 dBA** (a dose of 50 %). At or above the action level an employer must run a **hearing
  conservation program**: monitoring, audiometric testing (a baseline within 6 months of first exposure, then yearly),
  hearing protectors at no cost, yearly training and records (1910.95(c)-(m)). Monitoring itself starts as soon as
  information shows anyone *may* reach 85 dBA (1910.95(d)(1)). Hearing protectors are mandatory above 90 dBA, and at
  85 dBA for anyone without a baseline audiogram yet or with a threshold shift. Above 90 dBA, feasible engineering or
  administrative controls come first (1910.95(b)). Impulse noise should stay under 140 dB peak.
- **NIOSH and ACGIH are stricter:** 85 dBA over 8 hours with a **3 dB** exchange rate. Planning to that costs nothing
  here.
- **Ultrasound** has limits of its own. Health Canada's Safety Code 24 (Table 5) allows **75 dB in the 16 and 20 kHz
  one-third-octave bands** and 110 dB from 25 to 50 kHz, independent of time ("subjective effects can occur almost
  immediately") ([Health Canada](https://www.canada.ca/en/health-canada/services/environmental-workplace-health/reports-publications/radiation/guidelines-safe-use-ultrasound-part-industrial-commercial-applications-safety-code-24.html)).
  ACGIH has a TLV for it too, not read here. The lab runs up to three ultrasonic sources: the rePowder's 40 kHz tower,
  the machining cell's 37/80 kHz baths and, if the sieves are cleaned ultrasonically, a sieve bath (Retsch's is 35 kHz,
  [`notes/alloy_print.md`](../notes/alloy_print.md)).
- **At the property line:** city noise limits, such as Provo R&BP's 85 dBA by day and 55 dBA at night, apply to what
  leaves the building: roof fans, the dust collector, chillers outside
  ([`zoning-and-safety.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#city-by-city)).

### The sources

| Source | Where in #318 | Level | Label |
|---|---|---|---|
| **Nilfisk CFM 118 EXP**, the ATEX vacuum | the atomizer, other powder stations, floor cleaning (#366) | **78 dB(A) at 1 m** | *snippet* (a Nilfisk CFM sheet) |
| **rePowder:** induction coil (10 kW, 7 kHz) and ultrasonic tower (40 kHz) | north row | not published. A 7 kHz coil whine is audible; the 40 kHz tone isn't, but its subharmonics can be. DAL's SOP already asks for hearing protection while they run | [`notes/alloy_atomize.md`](../notes/alloy_atomize.md) for the frequencies |
| **Retsch AS 200 control,** the sieve shaker | the sieving cell, inside its downdraft enclosure | **63-67 dB(A)** at the workplace in the AS 200 basic/digit manual's examples (quartz, five sieves). The tapping model, which #318 doesn't use, gives 83 dB(A) | *snippet* ([AS 200 manual](https://www.manualsdir.com/manuals/571197/retsch-as-200.html?page=6), [AS 200 tap data](https://www.retsch.com/files/452798/product-data-sheet-as-200-tap.pdf)) |
| **ThermoFlex 900 chiller** | the plant gap; at 3,000 ft², on the lab room's wall | **under 58 dBA** for the low-noise TF900-LN; the standard model's figure wasn't found | *snippet* ([Thermo Fisher](https://www.thermofisher.com/order/catalog/product/TF900-LN)) |
| **Air compressor** (10-15 CFM at 6-7 bar, `needs.md`) | the plant gap | **not chosen yet.** Specify an enclosed scroll or rotary-screw unit with a published level of 70 dB(A) or less at 1 m (*ours*); an open piston compressor would be the loudest thing in a small building | |
| **Pfeiffer HiScroll 12**, one per Shuttle | on the floor by each Shuttle | **47 dB(A)** | *published*, via [`notes/coupling.md`](../notes/coupling.md) |
| **Kardex Shuttles,** 2 in #318 (13 in the 36 ft array) | north row | not published; Kardex moved the XP to a toothed-belt drive to cut noise | *snippet* ([Thomasnet](https://news.thomasnet.com/fullstory/vertical-lift-module-utilizes-tooth-belt-drive-463623)); ask Kardex |
| **Haas ST-10 and its bar feeder** | the machining cell | not published (Haas lists noise as a hazard of every CNC machine) | [Haas](https://haascnc.com/service/online-operator-s-manuals/lathe-operator-s-manual/lathe---safety.html) |
| **Elmasonic P 60 H baths** (37/80 kHz), closed vessels | the machining cell | not published | |
| **Dust collector, exhaust fans, make-up air units** | outside or on the roof; a listed wet collector could be indoors | not chosen | |

### Does it trigger hearing conservation?

**Probably not, but only a survey can say.** The reasons (*ours*):

- **People are rarely beside the loud machines.** The robots do the work; a person spends minutes, not hours, at the
  vacuum or the atomizer. 78 dB(A) at 1 m for a whole shift would still be under 85 dBA.
- **What could push someone over** is a long job at a loud machine: a full material change at the atomizer ("vacuum
  everything, about 1 h", [`notes/atom_vacuum.md`](../notes/atom_vacuum.md)), with the induction or ultrasonics
  running nearby, or a shift spent beside an open piston compressor.
- **The room makes it worse than the machines' figures.** A 36 ft concrete-and-steel shell is reverberant, so the
  plant is heard across the floor. In the 3,000 ft² layout the chiller and compressor share the room with everything.

**The survey:** a Type 2 sound level meter with octave bands for the map, and a full-shift dosimeter on the operator
on a heavy day (a material change), plus one-third-octave bands up to 40 kHz at the rePowder and the baths for the
ultrasound. The CIH brings the instruments; it adds about a day to the baseline (§3).

**If it does trigger** (anyone at 85 dBA or more over 8 hours): a hearing conservation program, with audiograms
(§5), hearing protectors and yearly training, and signs at the loud areas (the placements file lists them).

### What to do in the design

- **Keep the plant out of the lab room** where the building allows it: the compressor, the dust collector's fan and the
  chillers in the plant room (6,000 and 10,000 ft²) or outside. At 3,000 ft², buy the quiet versions (the TF900-LN, an
  enclosed compressor) and put them on the wall farthest from the stations people use.
- **Ask every vendor for a sound level at 1 m** in the quote: Kardex, Haas, AMAZEMET, the compressor and the
  collector. #331's quote list is where it goes.
- **Keep DAL's hearing-protection rule at the rePowder** until the survey has measured it, with plugs at the station.

## 5. Medical surveillance

### Required by a rule, and whether each applies

| Trigger | The rule | Here? | What it takes |
|---|---|---|---|
| **A respirator someone is required to wear** (or a voluntary one that isn't a filtering facepiece) | **1910.134(e):** a medical evaluation by a physician or other licensed health-care professional before the fit test and first use, by the Appendix C questionnaire or an exam, with follow-ups when indicated. **(f):** a fit test before first use and every year. A voluntary filtering facepiece needs only Appendix D; a voluntary elastomeric or PAPR needs the evaluation but no fit test ([OSHA, 2018](https://www.osha.gov/laws-regs/standardinterpretations/2018-04-26)) | **Yes, under today's SOP:** DAL's full-face P3 before the atomizer chamber opens. Whoever opens it, changes a printer's filter or cleans up a spill. #453 decides who, and runs the program | the questionnaire reviewed, a fit test, a yearly re-fit |
| **Noise at or above 85 dBA over 8 hours** | **1910.95(g):** a baseline audiogram within 6 months of first exposure, after 14 h away from workplace noise, then yearly; a follow-up for a standard threshold shift | **Probably not** (§4), unless the survey says so | yearly audiograms |
| **Hexavalent chromium** at or above the action level (2.5 µg/m³) on 30 or more days a year, or with symptoms, or after an emergency | **1910.1026(k).** The standard doesn't apply where objective data show a material or process can't release 0.5 µg/m³ or more under any expected conditions (1910.1026(a)) | **Not today, but it could be:** a chromium powder is on hand and DAL flags "Cr(VI) potential on heating"; a stainless print or a chromium-bearing campaign melt would raise it. Sample Cr(VI) on the first such runs, or get objective data that they stay under 0.5 µg/m³ | an exam within 30 days, then yearly |
| **Beryllium** | **1910.1024.** It doesn't apply to materials under 0.1 % beryllium by weight, with objective data that exposure stays under the action level (1910.1024(a)(2)) | **No:** no material contains it, and DAL excludes beryllium copper. The X-ray tubes' beryllium windows are articles the lab doesn't process, which the standard exempts (1910.1024(a)(2)(i)). **Watch for A357-type aluminium powders:** they carry 0.04-0.07 % beryllium ([Metal AM](https://www.metal-am.com/velo3d-highlights-advantages-of-f357-aluminium-powder-for-additive-manufacturing/)), under 0.1 % but exempt only with objective data | |
| **Lead** above the action level (30 µg/m³) for more than 30 days a year | **1910.1025(j).** An initial determination is required wherever lead is present (1910.1025(d)) | **On paper only:** 0.03-0.05 % lead at most. At 1 mg/m³ of dust that is 0.5 µg/m³ of lead, under 2 % of the action level (*ours*); write that down as the initial determination | |
| **The lab standard's parts of the lab** | **1910.1450(g):** a medical consultation after symptoms, after monitoring routinely above an action level for a substance with surveillance requirements, or after a spill, leak or explosion | the etching bench and the ICP-MS hood, if they count as a lab. **BYU's plan applies the same three triggers to everyone** (p. 17) | a consultation, and an exam if the physician asks for one |
| **Aluminium, silicon, magnesium, copper, manganese, nickel** (and cobalt, which the lab doesn't use) | no OSHA standard of their own, so **no required surveillance** | | |

### Recommended, not required

- **A baseline exam for each person who works with powder**, at placement: a work and health history (asthma,
  skin allergy, smoking), a respiratory questionnaire and **spirometry**. It is the reference to compare against if a
  symptom shows up later, and it can be the same visit as the respirator evaluation.
- **Skin and breathing questions each year,** in the same visit as the respirator re-evaluation, for people who work
  with the bronze or other nickel and chromium alloys. Nickel is a common skin sensitizer, and the AlSi10Mg SDS itself
  carries H334, a breathing-allergy statement (§2.1).
- **Biological monitoring only if the air says so:** urinary nickel, or manganese, for an exposure group whose air
  results sit above half the TLV, read by the physician against the group's own baseline. Not routine.
- **A path after any release, fire or spill,** which BYU's plan already promises (§1): the consultation, and a note in
  the person's exposure record of what the AirGradients and the stream cameras showed.
- **Records:** exposure records are kept 30 years and medical records for the length of employment plus 30 years
  (29 CFR 1910.1020(d)). The MongoDB readings and the CIH's reports are exposure records.

### Costs

| | Per person | Source |
|---|---|---|
| Respirator medical evaluation: the Appendix C questionnaire, reviewed online | $17-22 | [RespiratorTest](https://respiratortest.com/online-respirator-medical-evaluation) |
| A follow-up exam if the questionnaire calls for one (any "yes" to Part A, questions 1-8) | a clinic visit; spirometry $35-75 | Utah estimates on [BlueHive](https://www.bluehive.com/provider/intermountain-health-murray-workmed) |
| Quantitative fit test, yearly | $75-150 | the same |
| Audiogram, only if the survey calls for it: a baseline, then yearly | $30-75 at a clinic; $25-60 in a mobile van | the same; [a vendor's 2026 survey](https://www.soundtrace.com/blog/how-much-does-hearing-conservation-program-cost) |
| A baseline exam with spirometry (recommended) | spirometry $35-75, plus the physician's visit | BlueHive |
| Urinary nickel, only if the air calls for it | about $103 a test | Quest's test through a reseller ([FindLabTest](https://www.findlabtest.com/lab-test/heavy-metal-testing/nickel-random-urine-quest-5215)) |

**So, a year:** about **$100-175 per respirator wearer** (the evaluation and a fit test), plus $30-75 if audiograms are
needed. For round 11's one or two people that is a few hundred dollars; for ten a day's 5-6, about $1,000 (*ours*).
#453 prices the respirators themselves and the program's time.

## 6. Real-time particle monitors

### What the design has, and what CB 154's unit shows

- **#318 has 23 AirGradient ONEs:** one on each of the 12 powered trays and 11 on the floor stations' junction boxes
  ([`notes/airgradient.md`](../notes/airgradient.md), [`airgradient.py`](../airgradient.py)). Each has a Plantower
  PMS5003 (PM1, PM2.5, PM10 and counts from 0.3 to 10 µm), a VOC and NOx index, CO₂, temperature and humidity, and
  publishes every 60 s.
- **The current lab has one in CB 154,** an AirGradient ONE (I-9PSL-DE, firmware 3.7.1). Its readings are archived on
  main in [`data/airgradient/CB-154/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f1deaa4/data/airgradient/CB-154)
  (#305). What they show (*ours*, from the archive's hourly and 5-minute files):
  - **Hourly, February to July 2026** (3,511 hours, winter inversions included): PM2.5 median 0.0 µg/m³ and maximum
    2.8 µg/m³ raw (0.2 and 7.1 corrected).
  - **Every 5 minutes, 2026-07-02 to 2026-11-29** (32,781 readings): median 0.0, 99.9th percentile 2.5, maximum
    **58.3 µg/m³** raw. It passed 12 µg/m³ five times and 35 µg/m³ twice, and four of those five were one
    35-minute episode on 2026-07-27 (19:45-20:20 UTC). The archive doesn't record what caused it.
  - CO₂ median 425 ppm, maximum 686: the room breathes outdoor air.
  - So **a clean, well-ventilated lab reads almost zero,** and an escape shows up as a step. That is what makes these
    units useful.

### What they can and can't see

- **They size particles of 0.3-10 µm by light scattering, and turn counts into mass with a factory assumption** made
  for ordinary room and outdoor aerosol, not metal powder:
  - **The printing powder itself is invisible to them.** A 15-63 µm cut settles before it reaches the sensor's
    inlet, or is too large to count. That is the inhalable fraction, the one ACGIH sets nickel, cobalt and chromium
    limits on.
  - **They do see the fines and the fume:** satellites, what a brush or a vacuum stirs up, the smoke from a melt. That
    is the respirable fraction, the one aluminium's TLV is set on.
  - **The mass is off by a factor that depends on the powder** (aluminium is 2.7 g/cm³, copper 8.9). Co-locating each
    unit with filter samples and a DustTrak during the baseline (§3) gives each station its own factor.
  - **They stop at about 500 µg/m³** (the PMS5003's effective range for PM2.5, its
    [datasheet](https://cdn-shop.adafruit.com/product-files/3686/plantower-pms5003-manual_v2-3.pdf)), **half of
    aluminium's respirable TLV.** They can't measure an exposure at the limit even in principle, which is why
    `notes/airgradient.md` reads them as an alarm for escaping powder.
- **DAL's 60 s settle clears the powder, not the fines** (*ours*, from Stokes' law). A particle at the respirable
  cut-off, 4 µm aerodynamic (about 2.4 µm of aluminium), falls about 3 cm in 60 s and 1.7 m in an hour. A 30 µm
  aluminium grain falls more than 4 m in the same 60 s. What the respirator rule protects against is still in the air,
  and the station's AirGradient is what shows when it has gone.
- **The room clears slowly** (*ours*, well mixed). With `needs.md`'s 2,000-4,000 CFM of exhaust, a 36 ft room changes
  its air 1.1-2.2 times an hour at 3,000 ft² (a time constant of 27-54 min), and only 0.33-0.67 times an hour at
  10,000 ft² (90-180 min). The tall room dilutes a release, but it takes hours to clear. Re-entry after an alarm should
  go by the monitors, not the clock.
- **Outdoor air comes in.** Winter inversions and summer wildfire smoke raise PM2.5 along the Wasatch Front for days.
  CB 154's building kept almost all of it out; a warehouse's make-up air units, with coarser filters, may not. Without
  an outdoor reference every inversion would look like a leak.

### Where they go

| Where | Count | Status |
|---|---|---|
| Every powered tray, on its UPS | 12 | in #318 ([`notes/airgradient.md`](../notes/airgradient.md)) |
| Every floor station, on its junction box, 1.2-1.5 m up | 11 | in #318 |
| **The machining cell** (#367), which round 16 placed after the station drops were drawn. Its alcohol MQL and baths also show on the VOC index | **+1** | this page |
| **Outside the powder room's door,** lab side (6,000 and 10,000 ft² layouts; at 3,000 ft² the powder stays in cabinets) | **+1** | this page |
| **The clean side of the door** between the lab floor and the control room, offices or gowning | **+1** | this page |
| **Outdoors at the make-up air intake,** an AirGradient Open Air (O-1PST): the reference the alarms subtract | **+1** | this page |
| The EOS M 400-4 and the Meltio cell, if they come: on their stations' drops like the rest | +1 each | later |
| **A portable DustTrak** on a tripod, for calibration and for chasing an alarm | 1 | this page |

- **Siting** follows `notes/airgradient.md`: breathing height (EPA's 3-6 ft), 20 cm or more above any surface, out of
  any exhaust or supply stream, on the side where people stand, and outside any classified dust area.
- **The outdoor unit** works below its parts' ratings on the coldest nights: they stop at about -10 °C
  ([`notes/airgradient.md`](../notes/airgradient.md#specifications)), and Utah winter nights go colder. Expect gaps then,
  and let the alarms fall back to each unit's own baseline when the reference is missing.
- **The passive trays** (J samples, N and O jars) have no unit. The powered trays' units in the same Shuttle breathe
  the same column air, so a dropped jar inside a Shuttle still shows.
- [`placements/exposure-monitoring.tsv`](placements/exposure-monitoring.tsv) lists the new items with scene
  coordinates where the #318 scene has the spot.

### Do they feed the alarm plan?

**Yes, as a process alarm, not a life-safety alarm** (*ours*; thresholds to be set at commissioning from a few weeks of
the lab's own readings):

| Tier | Trigger | What happens | Why this tier |
|---|---|---|---|
| **Record** | always | every reading to MongoDB, tagged with the station's current task from the robots' logs | the trend is what the CIH works from, and the task tag is what explains a spike |
| **Notice** | a station's 5-minute PM2.5, minus the outdoor reference, above about **25 µg/m³** (CB 154 passed that once in five months) | a message to the on-call person and the dashboard, with a camera still. The station finishes its current step but doesn't open the next powder container until someone acknowledges | an escape is a containment failure to look into, not an emergency |
| **Stop powder work** | about **250 µg/m³** for a minute at one station, or two neighbouring stations at the notice level | that station's safe state as `zoning-and-safety.md` describes it: close and stop the enclosure, stop the sieve, keep the exhaust running, park the MiR250 outside the yellow line. Nobody goes in without a respirator until the readings are back at baseline | a large release; the sensor saturates not far above |
| **Never** | | evacuation, the fire alarm panel, gas shut-off | the units are Wi-Fi, unlisted, uncalibrated for these powders and not rated for classified areas. Fire, O₂ and hydrogen (#464) stay hard-wired, as `zoning-and-safety.md` says |

- **Not an explosion alarm either.** Aluminium powder needs 40-125 g/m³ to explode, depending on its size (40, 60 and
  125 g/m³ at 16, 33 and 88 µm, [KIGAS 2014](https://koreascience.kr/article/JAKO201431057369623.pdf); NIOSH measured
  90-120 g/m³, [Cashdollar and Zlochower](https://stacks.cdc.gov/view/cdc/8762/cdc_8762_DS1.pdf)). That is about 40,000
  times aluminium's TLV. The explosion hazard is settled dust, which housekeeping and the dust hazard analysis handle.
- **The VOC index** flags an IPA release at the machining cell, the sieve-wash module or the Form Wash. It is a
  relative index, not ppm: a notice, not a measurement.
- **The dust collector leaking** is better caught at the collector, by its differential pressure and a broken-bag
  detector on the clean side, than by a room monitor. That sits with #461 and `zoning-and-safety.md`'s "dust collector"
  alarm.

## 7. The table

Counts are for round 11 (one person on the day shift) in any of the three floor sizes, unless the row says otherwise.
Costs are rough, from public pages on 2026-12-01; nothing was quoted.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| **Baseline exposure assessment** by a CIH: air (respirable and inhalable, ten metals), wipes, IPA; at design review, commissioning and 3-6 months later | **Recommended:** it is how compliance with the PELs (1910.1000 Table Z-1) is shown. **Required** for Cr(VI) if a chromium alloy is melted or printed in air (1910.1026(d)), and as a written initial determination for lead (1910.1025(d)) | 1 survey, 2 visits | the whole lab, by task (§2.3) | about $25,000; about $14,000 with the university's own CIH (§3); free from UOSH for an employer of up to 250 | none once done; repeat at any change in §3 |
| **Noise survey:** a map, a dosimeter on the operator on a heavy day, ultrasound bands at the rePowder and the baths | **Required** once anyone may reach 85 dBA (1910.95(d)(1)); recommended anyway, to settle DAL's rule | with the baseline | rePowder, the plant, the machining cell | about a day of the CIH's time, $1,000-1,200 (inside the baseline) | again when loud equipment is added |
| **Periodic air sampling** | **Recommended** (AIHA's bands, §3); required for Cr(VI) only at its action level | per exposure group | where the baseline says | | $1,500-4,000 a year (round 11); $6,000-8,000 (ten a day) |
| **AirGradient ONE** on the trays and stations | **Recommended;** already in #318 ([`notes/airgradient.md`](../notes/airgradient.md)) | 23 | 12 trays, 11 stations | $230 each, $5,290 ([AirGradient](https://www.airgradient.com/indoor/)), already in #318's bill | the PM sensor's MTTF is at least 3 years (its datasheet): budget a third of the units a year, about $2,000 (*ours*) |
| **AirGradient ONE, new** | **Recommended** (*ours*, §6) | 3 (2 at 3,000 ft²) | the machining cell; outside the powder-room door; the clean side | $230 each, $690 | as above |
| **AirGradient Open Air,** outdoor reference | **Recommended** (*ours*, §6) | 1 | at the make-up air intake | $225 ([AirGradient](https://www.airgradient.com/outdoor/)) | as above |
| **DustTrak** (II 8530, 0.001-400 mg/m³, or DRX 8533) | **Recommended** (*ours*): calibrates the AirGradients and chases alarms | 1 | the control room, carried to stations | rented for the baseline at $1,200 (8530) or $2,100 (8533) a month ([Field Environmental](https://www.fieldenvironmental.com/equipment-rentals/air-rentals/air-quality/particulate-monitors-personal/tsi-dusttrak-ii-aerosol-monitor.html)); new by quote only; a used DRX 8533 about $9,500 ([Raeco](https://raecorents.com/products/dusttrak-drx-8533-by-tsi-area-particulate-monitors)) | if bought, TSI's yearly factory calibration (by quote) |
| **Respirator medical evaluation and fit test** | **Required** for anyone required to wear one (1910.134(e), (f)); the evaluation also for a voluntary elastomeric (1910.134(c)(2)) | 1-2 now; 5-6 at ten a day | online, then a Utah clinic | $17-22 evaluation; $75-150 fit test | a fit test every year; re-evaluation when indicated |
| **Audiograms** | **Required** only if anyone reaches 85 dBA (1910.95(g)) | none expected | a clinic or mobile van | $25-75 each | yearly |
| **Baseline medical exam with spirometry** | **Recommended** (*ours*, §5) | each powder worker | a Utah clinic | spirometry $35-75, plus the visit | at placement; again as the physician advises |
| **Cr(VI) medical surveillance** | **Required** only at its action level on 30 or more days a year (1910.1026(k)) | none expected | | | |
| **Exposure and medical records** | **Required** (1910.1020(d)) | | the CIH's reports; the AirGradient readings in MongoDB | | exposure records 30 years; medical records for employment plus 30 years |
| **Earplug dispenser and sign at the rePowder** | **Recommended:** DAL's SOP rule | 1 | the rePowder's station | $270 ([Uline H-5103](https://www.uline.com/Product/Detail/H-5103/Hearing-Protection/Leight-Source-Wall-Mount-Earplug-Dispenser)), a sign about $20 | refills, $83 per 500 pairs ([Uline](https://www.uline.com/Product/Detail/S-20737/Hearing-Protection/Laser-Lite-Earplug-Refill-Uncorded)) |
| **Noise sign and dispenser at the plant** | only if the survey finds 85 dBA there | 0-1 | the plant gap, or the plant room's door | as above | as above |

The placements are in [`placements/exposure-monitoring.tsv`](placements/exposure-monitoring.tsv).

## 8. Questions for a safety professional or the fire marshal

None of these has been asked.

1. **Which limits does the university hold a lab to:** OSHA's PELs, or the lower of the PEL and the ACGIH TLV? For
   aluminium that is 5 against 1 mg/m³ respirable, and it decides whether routine sampling is needed at all.
2. **Lab standard or general industry for the powder floor?** Does 1910.1450's exposure determination and medical
   consultation apply to the atomizing and printing, or only to the etching bench and the ICP-MS hood, with
   1910.1000 and hazard communication for the rest?
3. **Will the university's industrial hygienist do the baseline and the follow-ups,** at what charge, and with which
   accredited lab? Or does the lab hire a consultant?
4. **Is the full-face P3 required use or voluntary,** now that DAL's SOP asks for it before opening the chamber or
   handling powder, and once the arms open the chamber and people stay out through the settle? That decides who needs a 1910.134 medical evaluation (#453 asks the same).
5. **Can a dust alarm stay a process alarm on the dashboard,** as §6 proposes, or does the fire marshal want any dust
   signal tied to the fire alarm panel? May an unlisted monitor stand beside a classified area?
6. **Would objective data from the SDSs settle the substance-specific standards** (hexavalent chromium, beryllium,
   lead) for the alloys in §2.1, or does the CIH want air samples for them during the first runs? And is chromium in
   an oxidized metal fine judged against the chromium-metal TLV (0.5 mg/m³) or the chromium(III) one (0.003)? For a
   2 % Cr alloy that is the difference between 25 and 0.15 mg/m³ of dust (§2.2).
7. **If a listed wet collector returns air to the room,** what monitoring of that air would they want?
8. **For the city:** would a conditional use need a noise study for roof fans, the dust collector and chillers at night?

## How this was made, and what's missing

- **Repo docs:** the facility folder on PR #344's branch at
  [`13e3002`](https://github.com/vertical-cloud-lab/byu-vcl/tree/13e3002/facility) and the stacked branch at
  [`a8c4d41`](https://github.com/vertical-cloud-lab/byu-vcl/tree/a8c4d41/facility); the vertical-lab notes on PR #318's
  branch at [`0425020`](https://github.com/vertical-cloud-lab/byu-vcl/tree/0425020/vertical-lab); BYU Engineering's lab
  safety plan in this repo's root; the SDSs in this repo's root; digital-alloy-lab for the alloys.
- **CB 154's numbers** were computed from main's archive at
  [`f1deaa4`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f1deaa4/data/airgradient/CB-154), field `pm02` (raw
  PM2.5) and `pm02_corrected`:

  ```bash
  for f in $(git ls-tree -r --name-only origin/main -- data/airgradient/CB-154/5min); do git show origin/main:$f; done \
    | awk -F, '$1!="timestamp" && $5!="" {n++; if ($5>12) a++; if ($5>25) b++; if ($5>35) c++; if ($5>m) m=$5}
               END {print n" readings; >12: "a"; >25: "b"; >35: "c"; max "m" ug/m3"}'
  ```

- **The settling and air-change figures** are Stokes' law (unit-density spheres at the aerodynamic diameter, no slip
  correction) and a well-mixed room at 36 ft clear; both are *ours*.
- **Not done, or not verified:**
  - ACGIH's TLV for ultrasound (Health Canada's guideline is quoted instead), and noise figures for the Kardex
    Shuttles, the Haas ST-10 and its bar feeder, the rePowder, the standard ThermoFlex 900 and the baths. Ask each
    maker.
  - Prices are list prices or ranges from public pages and snippets on 2026-12-01; no quote was asked for. An
    industrial hygienist's and a clinic's real prices come from a quote.
  - The alarm thresholds in §6 are a starting point from one room's data (CB 154), to be reset from the new lab's own
    readings during commissioning.
  - Whether the atomizing and printing floor falls under the lab standard is the safety office's call (§8).
