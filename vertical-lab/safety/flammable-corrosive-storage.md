# Flammable and corrosive storage: cabinets, safety cans and segregation (#457, #303)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

*For the vertical lab in the [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303) visualizations
([PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318)).* This is one of a set of issues (#452-#469), one
per standard lab item the design doesn't cover yet, to be combined later. It covers where the flammable and corrosive
liquids live, and the oxidizer and sulfide that have to be kept apart from them. Eyewashes, showers, extinguishers and
PPE are [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452); the chemical inventory and SDSs
[#454](https://github.com/vertical-cloud-lab/byu-vcl/issues/454); gas cylinders #458; refrigerators (including
flammable-storage ones) #459; grounding at powder transfers #460.

Read on 2026-12-01 from public pages and this repo. **Nobody was contacted and nothing was ordered.** "(snippet)" marks
a fact seen only in a search result, "(est.)" an estimate of ours, and "(as read)" a figure machine-read from a scanned
copy of a standard that should be checked against a licensed one. This is planning research, not legal or engineering
advice: the fire marshal, the building official and BYU Risk Management (or the U's EHS) would settle each point.

Physical items to place are in [`placements/flammable-corrosive-storage.tsv`](placements/flammable-corrosive-storage.tsv),
for the combining step to add as props.

**What this builds on, and doesn't repeat:**
- [`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#chemicals)
  (PR #344): the codes in force (the 2024 IFC and IBC with Utah amendments, from 2026-07-01), the occupancy question
  (F-1/S-1 with control areas, or an H-2/H-3 room, decided by the powder), and "IPA in flammable-liquid cabinets, well
  under its 120 gal limit per control area". Its §2 lists the permits and the Hazardous Materials Inventory Statement.
- [`facility/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md#codes-that-decide-the-building):
  up to four control areas on a ground floor behind 1-hour barriers, each limit doubled by sprinklers and again by
  cabinets.
- [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md): IPA "altogether
  under about 20 L", Weck's reagent in 100 mL batches, electrolytes in mL.
- [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)
  (the branch stacked on PR #344): at 3,000-10,000 ft² sprinklers may not be required, so the limits may not double.
- [`../notes/waste.md`](../notes/waste.md) (#368, PR #371): every waste stream, BYU's containers, "one class a trip",
  and the waste station in the ducted fume hood's base, a vented solvent cabinet and a vented acid cabinet.
- [`../notes/icpms.md`](../notes/icpms.md): concentrated HNO₃ and HCl only in the ICP-MS station's own hood, on a
  ventilated acid cabinet; no HF anywhere.
- The 2026-11-20 decision on PR #318 that "it would be very risky to try to put high-hazard chemicals on a tray"
  ([README](https://github.com/vertical-cloud-lab/byu-vcl/blob/0425020/vertical-lab/README.md#L157)).

**The building assumed** (#343): about 36 ft clear (the Newmark feedback), with #318's two Shuttles at the model's
9.15 m, about 30 ft ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m; PR #344's array would be 13 Shuttles
of 10.5 m, at its own height (the height table in [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md));
3,000 to 10,000 ft² on one ground floor (the 2026-11-28 request); sprinklered or not, so both are worked out.
*Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:* the Shuttles
were 34 ft here; they are 30 ft, and the top tray rides about 28 ft up. No quantity or cabinet depends on it.

## Short answer

- **The liquids are small, and they don't decide the occupancy.** About 15-20 gal of Class IB flammable liquid, nearly
  all IPA, at one alloy a day and 30-35 gal at ten, counting stock, what is in the machines and waste awaiting pickup
  (est., [§1](#1-which-liquids-and-how-much)). One control area may hold 120 gal, 240 in cabinets, and 480 if the
  building is sprinklered too. Corrosives are a few gallons against 500. Each hazard class has its own limit, so the
  IPA takes nothing from the powder's. **The F-1/S-1-or-H question stays the powder's**, in an unsprinklered 3,000 ft²
  unit as much as in a sprinklered 10,000 ft² one ([§2](#2-what-the-code-allows)).
- **Cabinets all the same.** BYU's College of Engineering plan stores flammables "in Flammable Storage Cabinets unless
  permission by the College is otherwise granted". So: one 45 gal self-closing cabinet for stock solvents, #371's
  solvent cabinet in the hood's base for waste, listed safety cans to carry and pour, and a bonding wire for every pour
  from metal ([§3](#3-flammable-liquids-cabinets-and-safety-cans)).
- **Acids, bases and the oxidizer apart** ([§4](#4-corrosives-and-the-oxidizer-cabinets-trays-and-a-segregation-chart)).
  Concentrated HNO₃ and HCl stay in the ICP-MS hood's acid cabinet, on separate trays. The ducted hood's acid cabinet
  takes acid waste only. **Two changes to #371's waste station:**
  - **Weck's reagent moves out of the acid cabinet** into a small steel cabinet of its own, with the KMnO₄, NaOH and
    Na₂S. The IFC doesn't let incompatible materials share a cabinet once a container holds more than 0.5 gal
    (§5003.9.8), and the acid waste container holds 5 gal.
  - **The Form Wash's waste IPA leaves the 4 L glass bottle** for metal or approved plastic: glass is allowed only up
    to 1 qt for a Class IB liquid (NFPA 30 Table 9.4.3).
- **No flammable or corrosive stock in a VLM tray** ([§5](#5-may-a-flammable-or-corrosive-liquid-live-in-a-vlm-tray)).
  Kardex: "Volatile or combustible materials should never be stored in a VLM (unless the system has been specifically
  designed to handle such items)." A Shuttle isn't a listed cabinet, so it doubles nothing, and no sprinkler criteria
  for liquids inside one were found. Two liquids still ride in trays:
  - **The Form Wash on tray G has a 14.4 L (3.8 gal) bucket of IPA,** an open question in the README since the
    fabrication trays, and Formlabs says to empty it "before storing or transporting the Form Wash". Fill it with
    Formlabs' Resin Washing Solution instead (closed-cup flash point over 93.5 °C: a Class IIIB combustible, not a
    flammable liquid), a lever [`waste.md`](../notes/waste.md) already lists. Or take the Wash off the tray.
  - **Tray A's capped 20 mL vial of 1 M HNO₃ can stay**: 0.005 gal, in its own spill cup, apart from the sulfide
    stocks.
- **Cost** ([§7](#7-the-table)): about **$5,900** for what isn't in a design yet, plus about $5,000 for #371's two
  hood-base cabinets, which it drew but didn't price. About half an hour a month of checks.

## 1. Which liquids, and how much

| Liquid | Fire-code class | Where it is used, and how much | On hand (est.) | Sources |
|---|---|---|---|---|
| **IPA** | Flammable liquid, Class IB: flash point 12 °C (53 °F), boils at 82 °C. OSHA Category 2 | The Form Wash's bucket on tray G, **14.4 L (3.8 gal)**. The sieve cell's closed wash vessel, a few hundred mL (two cells at ten a day). The wire EDM's 65 mL rinse jar. The machining cell's two closed 0.7 L vessels, about 0.7 L fresh a day, and an alcohol mist of about 30 mL/h (#367). Wipes and swabs | In machines, about 4.5 gal. Stock, two to four weeks of use: 2-5 gal at one a day, 8-16 at ten. Waste, up to about 6 gal in the hood's solvent cabinet | [`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md); [`machining.md`](../notes/machining.md); [`waste.md`](../notes/waste.md); [Formlabs](https://formlabs.com/products/form-wash/) |
| **Ethanol, methanol** | Class IB | Cleaning mounts after polishing (the CB 154 SOP's step 6, "ethanol, methanol, ultrasonic", not modelled yet). Ethanol with 3 % acetone is CERN's alternative to IPA for the machining mist | Squeeze bottles; a gallon or so of each | [`alloy_prep.md`](../notes/alloy_prep.md); [`machining.md`](../notes/machining.md) |
| **Boron nitride spray** | Flammable aerosol: propane and butane, with ethanol and acetone | Sprayed on crucibles in the ducted hood. "The can is stored in the flammables cabinet" | A few cans, and #371's bin of used ones | [`atom_bn.md`](../notes/atom_bn.md); [`waste_station.py`](../waste_station.py) |
| **Weck's reagent** | Corrosive (pH about 13.4) and an oxidizer: 4 g KMnO₄ and 1 g NaOH in 100 mL water | Mixed fresh in the ducted hood, 25-100 mL a session | Its solids: KMnO₄ (a Class 2 oxidizer) and NaOH (corrosive), under 1 kg each. Spent etchant in its own bottle, 1.5 L a year at one a day and 19 L at ten | [`waste.md`](../notes/waste.md); oxidizer class: [FSU](https://safety.fsu.edu/safety_manual/oxidizers.pdf), [USDA](https://www.fs.usda.gov/t-d/pubs/htmlpubs/htm04712810/page17.htm) (snippets) |
| **Concentrated HNO₃ and HCl** | Corrosive. HNO₃ at 40-86 % is also a Class 2 oxidizer | Only at the ICP-MS station, in its own hood: 1 L PFA bottles | A stock bottle or two of each, 2.5 L | [`icpms.md`](../notes/icpms.md); FSU (snippet) |
| **1 M and 2 % HNO₃** | Corrosive (1 M is about 6 %) | Tray A: the CubXL's capped 20 mL vial of 1 M, 20 µL a tube. The ICP-MS station's 2 % leach bath | Made at the ICP-MS hood. Acid waste fills BYU's 5 gal *Acid Aqueous* container at 11 L a year at one a day, 131 L at ten | [`cubxl_corrosion.md`](../notes/cubxl_corrosion.md); [`waste.md`](../notes/waste.md) |
| **Sulfide** | Solid Na₂S: corrosive, and makes H₂S with any acid. Seawater with 0.1-10 mg/L S: neither | Tray A: 20 mL stocks | A small jar of Na₂S. Sulfide seawater waste, 2.3 L a year | [`waste.md`](../notes/waste.md) |
| **Salt stocks**: NaCl, artificial seawater, FeSO₄, the reference electrode's fill | Not hazardous at these strengths | Tray A, 20 mL vials | | [`cubxl_corrosion.md`](../notes/cubxl_corrosion.md) |
| **Resin, pump and hydraulic oil**; TPM or Resin Washing Solution if adopted | Combustible, Class IIIB (flash point 200 °F, 93 °C, or more; check each SDS) | Form 4 tanks on tray G; the rePowder's vacuum pump, 6 L a year | | [`waste.md`](../notes/waste.md); [RWS SDS](https://media.formlabs.com/m/6d7f4b73d93af2e1/original/-ENUS-Safety-Data-Sheet-Resin-Washing-Solution.pdf) (snippet) |

Polishing uses water-based alumina and colloidal silica. Check the SDS of any alcohol-based diamond suspension before it
comes in.

**How the IPA estimate is built.** The waste streams in `waste.md` that are IPA (the sieve wash, the bar rinse and wipes,
the Form Wash) come to about 55 L a year at one a day and 390 L at ten. The machining cell, which `waste.md` predates,
adds about 0.7 L a working day, roughly 175 L a year (est., 250 days). So the lab buys about 5 gal a month at one a day
and 12-16 at ten. Following BYU's plan ("Order more frequently rather than buying larger containers"), two to four
weeks of stock is enough.

**Totals against the code's limits** ([§2](#2-what-the-code-allows)):

| Class | One a day | Ten a day | Limit per control area, storage: base / in cabinets / sprinklered as well | Ten a day as a share |
|---|---|---|---|---|
| Flammable liquids, Class IB and IC | about 15-20 gal | about 30-35 gal | 120 / 240 / 480 gal | 29 / 15 / 7 % |
| of it in open use (the Form Wash with its lid up, pouring in the hood) | under 4 gal | under 5 gal | 30 gal; 60 sprinklered (cabinets don't apply) | 17 / 8 % |
| Corrosive liquids, waste included | under 10 gal | under 12 gal | 500 / 1,000 / 2,000 gal | 2 % or less |
| Class 2 oxidizers (KMnO₄, concentrated HNO₃) | under 20 lb | under 20 lb | 250 / 500 / 1,000 lb | 8 % or less |
| Combustible liquids, Class IIIB | tens of litres | the same | 13,200 gal, not limited if sprinklered | nil |

If the Form Wash moves to Resin Washing Solution, take about 4 gal off the flammable liquids and nearly all of the open
use.

## 2. What the code allows

**Maximum allowable quantities per control area,** from the 2024 IFC as Utah adopted it
([Table 5003.1.1(1)](https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions#table_5003.1.1-1),
[Table 5003.1.1(2)](https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions#table_5003.1.1-2)).
Utah's amendments (§15A-5-206) change nothing here for liquids, cabinets or Chapter 38
([le.utah.gov](https://le.utah.gov/xcode/Title15A/Chapter5/15A-5-S206.html)).

| Material | Group if exceeded | Storage | Use, closed | Use, open |
|---|---|---|---|---|
| Flammable liquid, Class IA | H-2 or H-3 | 30 gal | 30 gal | 10 gal |
| Flammable liquid, Class IB and IC | H-2 or H-3 | 120 gal | 120 gal | 30 gal |
| Combination of IA, IB and IC | H-2 or H-3 | 120 gal | 120 gal | 30 gal |
| Combustible liquid, Class II / IIIA | H-2 or H-3 | 120 / 330 gal | 120 / 330 gal | 30 / 80 gal |
| Combustible liquid, Class IIIB | none | 13,200 gal | 13,200 gal | 3,300 gal |
| Oxidizer, Class 2 (solid / liquid, both in lb) | H-3 | 250 / 250 lb | 250 / 250 lb | 50 / 50 lb |
| Corrosive (solid / liquid) | H-4 ([IBC §307.6](https://up.codes/viewer/utah/ibc-2024/chapter/3/occupancy-classification-and-use#307.6)) | 5,000 lb / 500 gal | 5,000 lb / 500 gal | 1,000 lb / 100 gal |

- **Two doublings, applied together.** Note d doubles each limit it is attached to in a building "equipped throughout
  with an approved automatic sprinkler system". Note e doubles the storage column "where stored in approved storage cabinets ... or in
  listed safety cans". For corrosives note e names cabinets but not safety cans. Class IIIB isn't limited at all in a
  sprinklered building (note f). Use and storage together may not pass the storage limit (note b).
- **Four control areas on a ground floor,** each at 100 % of these limits, behind 1-hour fire barriers
  ([Table 5003.8.3.2](https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions#table_5003.8.3.2)).
  The high bays in #343 are ground floors. A lab on a second storey would get 75 % in three control areas, still far
  above what this one holds.
- **Below these limits the code asks for little:** only §5001 and §5003 apply (§5004.1). Spill control and secondary
  containment begin at a 55 gal vessel or 1,000 gal in all (§5004.2), so the trays below are good practice, not code.

**What that means for the occupancy question** in
[`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md):
- **One control area holds every liquid the lab plans, with room to spare,** in each building size:
  - **Sprinklered,** at 3,000 or 10,000 ft²: the flammable liquids are about 7 % of their limit.
  - **Unsprinklered**, possible below 12,000 ft² of F-1, or in Group B ([`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)):
    no sprinkler doubling, so about 29 % with nothing in a cabinet and 15 % with the stock and waste in cabinets.
  - The 120 gal "combination" line covers the IPA, ethanol and methanol together. The lab has no Class IA liquid (no
    ether or pentane), and none should come in without a look at this table: its open-use limit is 10 gal.
- **Each class has its own limit,** so the IPA doesn't use up the powder's allowance for flammable solids, and the acids
  don't use up anything the IPA needs. The liquids neither push the lab into Group H nor require a second control area.
- **The liquids alone won't make it H.** Above the limits, open use or dispensing of Class I liquids would make an H-2
  room, and closed storage an H-3 one; corrosives an H-4. The lab is at least a factor of 3 below each.
- **If BYU or the U runs it as a teaching and research lab,** IFC Chapter 38 (IBC §428) is another route. A "higher
  education laboratory" in Group B may hold 100 % of these limits in each lab suite, up to six suites on each of the
  first two floors, but the building must be sprinklered throughout
  ([Table 3804.1.1](https://up.codes/viewer/utah/ifc-2024/chapter/38/higher-education-laboratories#table_3804.1.1),
  [§3804.1.1.9](https://up.codes/viewer/utah/ifc-2024/chapter/38/higher-education-laboratories#3804.1.1.9)). Only
  research "on a nonproduction basis" qualifies.
- **NFPA 45, if the building official applies it,** limits a lab unit by area. A Class D (low-hazard) unit may hold 1 gal
  of Class I liquid per 100 ft² in use and 2 counting storage, up to 75 and 150 gal; Class C, 2 and 4 (Table 9.1.1(b),
  as read, [NFPA 45-2024](https://law.resource.org/pub/us/cfr/ibr/inc/nfpa/nfpa.45.2024.pdf)). A 3,000 ft² Class D
  unit would hold 30 and 60 gal: enough at ten a day, with less to spare than the IFC's table. NFPA 45 also expects
  every new lab to be sprinklered (§6.1.1.1, as read).
- **OSHA** allows 120 gal of Category 2 liquid like IPA outside cabinets in one fire area of an industrial plant, and
  25 gal of Category 1 (1910.106(e)(2)(ii)(b)). It caps a cabinet at 60 gal of Category 1-3 liquid, half the IFC's
  120 gal (1910.106(d)(3)(i)) ([OSHA](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.106)).
- **Two things the liquids do add:**
  - **A permit:** more than 5 gal of Class I liquid in a building needs an operational permit (IFC §105.5, as printed
    in [San Jose's copy](https://sanjoseca.gov/home/showpublisheddocument/94007/638157932742470000), snippet), beside
    the hazardous-materials permits and the management plan that `zoning-and-safety.md` §2 already lists.
  - **A zoning check in Provo:** its M1 zone sets a 25 ft setback for Class I flammable liquids
    (`zoning-and-safety.md` §1). Ask the city whether that reaches a cabinet indoors.

## 3. Flammable liquids: cabinets and safety cans

**What a flammable-liquid cabinet must be:**
- **Built to the code.** Listed to UL 1275, or 18-gauge (0.044 in) steel, double-walled with a 1½ in air space. A
  liquid-tight sill at least 2 in high. Doors "well fitted, self-closing and equipped with a three-point latch". Red
  letters: "FLAMMABLE—KEEP FIRE AWAY". No more than 120 gal inside
  ([IFC §5704.3.2](https://up.codes/viewer/utah/ifc-2024/chapter/57/flammable-and-combustible-liquids#5704.3.2)).
  NFPA 30-2024 §9.5 says the same, and that nothing may be stored on top (as read,
  [NFPA 30-2024](https://law.resource.org/pub/us/cfr/ibr/inc/nfpa/nfpa.30.2024.pdf)).
- **At most 60 gal of Category 1-3 liquid in each cabinet** under OSHA (1910.106(d)(3)(i)). Neither the IFC nor
  NFPA 30-2024 limits how many cabinets stand in a room, beyond keeping their total within the control area's limit.
  The "three cabinets" rule people quote is OSHA's construction standard (1926.152), not general industry.
- **Venting is optional.** NFPA 30 doesn't require it. An unvented cabinet keeps its bungs in. A vented one must be
  "ducted directly to a safe location outdoors or to a treatment device" in noncombustible duct (§9.5, as read). #371
  vents both of the hood's base cabinets into the hood's exhaust; that is normal for an acid cabinet, and a question
  for the fire marshal for the solvent one ([§8](#8-questions-for-a-safety-professional-or-the-fire-marshal)).
- **Anchored.** The code's anchoring rule for shelving exempts cabinets (§5003.9.9), but a 65 in cabinet still wants
  anchoring in Seismic Design Category D (`facility/README.md`), and BYU's plan wants shelving secured to the wall.

**The lab's flammable storage:**
1. **Stock: one 45 gal self-closing cabinet** (Justrite Sure-Grip EX 894520, 43 × 18 × 65 in): fresh IPA, ethanol and
   methanol, unopened BN cans, the safety cans and bonding wires, on two polyethylene trays. It stands on the south
   row west of the ducted fume hood, beyond its shower, away from the base and oxidizer cabinet, with the spill kit
   between them (the TSV). 30 gal would do at one a day; 45 leaves room at ten.
2. **Waste: #371's solvent cabinet in the hood's base,** kept as drawn: the sieve-wash IPA with aluminium fines in its
   own grounded can, the rinse IPA, the Form Wash's IPA (while it still uses IPA), and the bin of used BN cans. It has
   to be a self-closing flammable cabinet, not a plain base cabinet.
3. **Nothing in the trays** ([§5](#5-may-a-flammable-or-corrosive-liquid-live-in-a-vlm-tray)), and nothing on a bench
   overnight but the closed in-use vessels at the sieve cell, the machining cell and the EDM jar. Whether those
   need the College's permission under its cabinet rule is a question for Risk Management.

**Containers and safety cans:**
- **Glass only up to 1 qt for a Class IB liquid.** Metal or approved plastic may go to 6.5 gal and a safety can to
  5.3 gal (NFPA 30-2024 Table 9.4.3, as read; OSHA's Table H-12 is stricter at 5 gal for a safety can). Glass up to
  1.3 gal is allowed only where the liquid's purity needs it (§9.4.3.4). So:
  - **Change in #371:** `waste_station.py` holds the Form Wash's waste IPA in "an amber 4 L bottle". Waste has no
    purity to protect. Use BYU's 5 gal *Flammable Solvents* container, which Environmental Management supplies, or a
    listed disposal can.
  - **Buy IPA in 1 gal metal cans or a 5 gal safety can,** not 4 L glass, unless a purity grade only comes in glass.
- **Safety cans count like a cabinet** for note e if listed to UL 30 (§5003.9.10). The IFC defines one as at most 5 gal,
  "having a spring-closing lid and spout cover"
  ([IFC definitions](https://up.codes/viewer/utah/ifc-2024/chapter/2/definitions#safety_can_)).
  - **Two Type I 1 gal cans** carry IPA to the sieve cell, the machining cell and the EDM jar. A person refills those
    on the day shift.
  - **A Type II 5 gal can** holds the bulk stock, if it is bought in 5 gal.
- **Pour only in the ducted hood,** with the containers bonded: Category 1-2 liquids may not be dispensed into a
  container "unless the nozzle and container are electrically interconnected" (OSHA 1910.106(e)(6)(ii)). A bonding
  wire lives in the stock cabinet and one at the hood. Grounding at powder transfers is #460.
- **IPA-wet wipes** go in a self-closing metal waste can, not the trash, as `waste.md` already says.
- **Keep it all off the exit routes,** and close every container when not in use.

## 4. Corrosives and the oxidizer: cabinets, trays and a segregation chart

**What a corrosives cabinet must be.** The code has no special corrosives cabinet. A "hazardous materials storage
cabinet" has an interior that doesn't react with what it holds, is listed to UL 1275 or built of 18-gauge double-walled
steel with a 2 in liquid-tight sill, has self-closing, self-latching doors and reads "HAZARDOUS—KEEP FIRE AWAY"
(§5003.8.7). An all-polyethylene cabinet resists acid well, but it isn't one: it doubles no limit and doesn't count as
separation under §5003.9.8. That is why the new cabinet below is steel with a liner and trays.

**Keeping incompatibles apart** (§5003.9.8). Containers of more than 5 lb or 0.5 gal of incompatible materials must be
20 ft apart, behind a noncombustible partition reaching 18 in above and beyond them, or in hazardous-materials cabinets,
and "Materials that are incompatible shall not be stored within the same cabinet or exhausted enclosure". Below the
threshold the rule doesn't apply, which is a reason to keep the oxidizer and the bases in bottles of 1 L or less and
jars of 1 kg or less.

**The lab's corrosive storage:**
1. **The ICP-MS hood's acid cabinet** (HEMCO's ventilated base, already in `icpms.md`'s design): the concentrated HNO₃
   and HCl stock, **on separate trays**, since the two together make aqua regia and the nitric is also an oxidizer. The
   1 L PFA working bottles stay in the hood.
2. **The ducted hood's acid cabinet** (#371): the *Acid Aqueous* waste container and the 2 % HNO₃ leach waste,
   **acid only**.
3. **New: a base and oxidizer cabinet,** 12 gal, blue steel with a liner, self-closing (Justrite 891222,
   23¼ × 18 × 35 in), on the south row between the stock cabinet and the hood's shower, beside the hood where the
   Weck's is mixed. A strong caustic wants the shower "immediately adjacent" (`notes/safety.md`), and it is. Inside, on
   two trays:
   - **lower shelf, the oxidizer tray:** the KMnO₄ jar, and the spent Weck's in its own bottle of 1 L or less (it was
     a shelf apart from the acid in #371's acid cabinet);
   - **upper shelf, the base tray:** NaOH, and the Na₂S jar kept dry and sealed.
   KMnO₄ and Na₂S mustn't meet, and every container here stays under §5003.9.8's threshold so that a tray apart is
   allowed. If the stock ever grows past 1 kg, the Na₂S needs a cabinet of its own.
4. **Tray A** keeps its 20 mL vials, each class in its own spill cup or pan: the 1 M HNO₃ vial in one, the sulfide
   stocks in another ([§5](#5-may-a-flammable-or-corrosive-liquid-live-in-a-vlm-tray)).

**Trays.** Every container sits in a polyethylene tray holding at least the biggest container on it plus 10 % (ours),
one class to a tray. The code requires none of this below its limits (§5004.1-§5004.2). On the MiRs, the IFC's rules
for carts carrying hazardous liquids ask for exactly what #371 already does: a liquid cart must hold a spill from its
largest container, and incompatible materials may not share a cart (§5003.10.3). They are written for corridors, and
#371's "one class a trip" with a spill tray on the deck meets them.

**The segregation chart.** "Shelf" means the two may share a cabinet, on their own trays. "Class" means no dangerous
reaction, but they live in different cabinets anyway. "✗" means never in the same cabinet or tray, with what happens if
they meet.

| | Flammables (IPA, ethanol, methanol, BN spray) | Oxidizers (KMnO₄, Weck's) | Concentrated HNO₃ | Other acids (HCl, dilute HNO₃, acid waste) | Bases (NaOH) | Sulfide (Na₂S, sulfide seawater) | Metal powder, IPA with Al fines | Combustibles (resin, oils, RWS) |
|---|---|---|---|---|---|---|---|---|
| **Flammables** | — | ✗ fire | ✗ fire | class | class | class | class | shelf |
| **Oxidizers** | ✗ fire | — | class | ✗ Cl₂ with HCl; heat | shelf | ✗ heat | ✗ fire | ✗ fire |
| **Concentrated HNO₃** | ✗ fire | class | — | shelf (aqua regia if mixed) | ✗ heat | ✗ H₂S | ✗ H₂, fire | ✗ fire |
| **Other acids** | class | ✗ Cl₂; heat | shelf | — | ✗ heat | ✗ H₂S | ✗ H₂ | class |
| **Bases** | class | shelf | ✗ heat | ✗ heat | — | shelf | ✗ H₂ | class |
| **Sulfide** | class | ✗ heat | ✗ H₂S | ✗ H₂S | shelf | — | ✗ H₂ | class |
| **Metal powder** | class | ✗ fire | ✗ H₂, fire | ✗ H₂ | ✗ H₂ | ✗ H₂ | — (Al apart from Cu) | class |
| **Combustibles** | shelf | ✗ fire | ✗ fire | class | class | class | class | — |

Where each lives: flammables in the stock cabinet and the hood's solvent cabinet; the oxidizers and bases in the new
cabinet; the concentrated HNO₃ and HCl in the ICP-MS hood's acid cabinet; acid waste in the ducted hood's acid cabinet;
the sulfide seawater on tray A; powder in the Shuttles' jar trays and at the powder point
([`waste.md`](../notes/waste.md)). The reactions are the ones `waste.md` names (permanganate and alcohol is a fire; acid
and sulfide make H₂S; a strong base on aluminium makes hydrogen, and burst a 4 L aluminium can of basic waste), plus
permanganate and hydrochloric acid, which make chlorine.

**How the waste streams of #368 map onto this** (`waste.md`'s table, which this doesn't change except where marked):

| Stream | Class | Container | Cabinet and tray | Never with |
|---|---|---|---|---|
| Sieve-wash IPA with Al fines | flammable, with metal fines | grounded metal safety can of its own | hood's solvent cabinet, lower shelf | water, acid, oxidizer |
| IPA from the bar rinse and wipes | flammable | BYU's *Flammable Solvents*; wipes in the self-closing can | hood's solvent cabinet | oxidizers |
| Form Wash IPA with resin | flammable | **its own metal or plastic container, not 4 L glass**; gone if the Wash moves to RWS | hood's solvent cabinet | oxidizers |
| Used BN cans | flammable aerosol | #371's bin | hood's solvent cabinet, upper shelf | heat, oxidizers |
| Spent Weck's etchant | oxidizer and base | its own bottle of 1 L or less | **the new base and oxidizer cabinet** (was the acid cabinet), oxidizer tray | acid, IPA, sulfide, aluminium |
| Acidified ICP leftovers, tube-leach acid | acid | BYU's *Acid Aqueous* | hood's acid cabinet | bases, sulfide, Weck's |
| Seawater with sulfide | sulfide | its own 1 L bottle | tray A, its own spill pan | acid, permanganate |

## 5. May a flammable or corrosive liquid live in a VLM tray?

**What the lab has already decided:**
- **No high-hazard chemicals on a tray** (2026-11-20, PR #318). Tray A's only acid is the capped 20 mL vial of 1 M HNO₃;
  the concentrated acids never leave the ICP-MS hood
  ([README](https://github.com/vertical-cloud-lab/byu-vcl/blob/0425020/vertical-lab/README.md#L157)).
- **The Form Wash on tray G is an open question:** "The Wash's bucket holds litres of IPA, a flammable vapour inside an
  enclosed, powered machine, with waste solvent to handle ... Both need Kardex and EHS to agree, and the tray moved
  gently" ([README](https://github.com/vertical-cloud-lab/byu-vcl/blob/0425020/vertical-lab/README.md#L2684)).
- The ductless hood on tray M "returns its air into the VLM", which is why Keller's reagent needed the ducted one.

**What the vendors say:**
- **Kardex,** under "Store Flammable Materials Responsibly": "Volatile or combustible materials should never be stored
  in a VLM (unless the system has been specifically designed to handle such items)." If the stored goods change after
  installation, "consult with Fike to review the fire protection system's design"
  ([Kardex blog, 2025-11-06](https://kardex.com/en-us/blog/vlm-warehouse-fire-suppression-system)).
- **Kardex also** lists explosion protection and fire protection (water or gas) as Shuttle options
  (`facility/README.md`), and says its systems "are planned and designed taking into account the explosion protection
  classes" ([controlled environments](https://www.kardex.com/en-us/applications/controlled-environments)). No ATEX
  Shuttle model and no rating for liquids was found.
- **Hänel and Modula:** nothing found on hazardous substances or explosion protection
  ([Hänel's special equipment](https://www.haenel.de/de/produkte/rotomat-lagerlift/sonderausstattungen-sonderloesungen/);
  [Modula](https://www.modula.us/automated-storage-solutions-for-cleanrooms-temperature-controlled-environments), snippet).
- **The closest product** is a fire-rated cabinet with motorised drawers, not a lift: asecos' V-MOVE-90, an
  EN 14470-1 Type 90 cabinet with electric vertical drawers and an exhaust connection
  ([asecos](https://www.asecos.com/Safety-storage-cabinets/V-LINE/V-LINE/EN_index_3071.html), snippet).
- **Formlabs:** "Always remove the wash bucket or empty solvent from the wash bucket before storing or transporting the
  Form Wash" ([Safety with Form Wash](https://formlabs.com/support/Safety-with-Form-Wash/)). Opentrons: keep corrosives
  away from the OT-2 (`icpms.md`), which the lab already does.

**What the code says:**
- **A Shuttle is neither a flammable-liquid cabinet (§5704.3.2) nor a hazardous-materials cabinet (§5003.8.7).** A
  liquid in a tray counts as open storage in its control area: it doubles nothing, and it is 30 ft of steel box with
  motors, lights and a tray station's electronics around it.
- **No sprinkler criteria for liquids inside a VLM were found.** FM Global sends ignitable liquids to Data Sheet 7-29 and
  automated storage to 8-34 as separate subjects
  ([DS 8-1 copy](https://www.lak.bremen.de/sixcms/media.php/13/Tegeler_Anlage%20FMDS0801.pdf), snippet), and nothing
  was found in NFPA 13 or NFPA 30 for liquids in an enclosed automated unit. The array's own suppression would be
  designed for what the trays hold, and the fire marshal may treat the units as high-piled or automated storage
  (IFC Chapter 32, §3209; `small-high-bay.md`).
- **BYU's plan:** "Do not store chemicals above shoulder level." A tray parked near the top, about 28 ft up (under the
  drive bay at 8.89 m), is above every shoulder, though it comes down to the opening to be worked. Ask Risk Management
  how they read it.

**So, the rule for the trays:**
1. **No stock, no waste and no open container of a flammable or corrosive liquid in any tray.** A tray holds only what
   its station uses, capped, at the smallest working volume, in a spill cup or pan of its own.
2. **Tray A** keeps the 20 mL vial of 1 M HNO₃ (0.005 gal) and the sulfide stocks, each in its own spill cup or pan
   (acid and sulfide make H₂S). Worth considering (ours): a leak sensor in tray A's drip pan, read through the tray's
   coupling, so that a spill holds the tray before the Shuttle moves it.
3. **Tray G: no IPA in the Form Wash.** Fill it with Formlabs' Resin Washing Solution (closed-cup flash point over
   93.5 °C, [SDS](https://media.formlabs.com/m/6d7f4b73d93af2e1/original/-ENUS-Safety-Data-Sheet-Resin-Washing-Solution.pdf),
   snippet) or TPM (111 °C, "not considered flammable", [Formlabs](https://formlabs.com/support/Tripropylene-glycol-monomethyl-ether-TPM/),
   snippet). Both are Class IIIB combustibles. Formlabs lists both for the Form Wash V2. `waste.md` already prefers
   RWS: it holds 20 % resin before it is spent, against IPA's 10 %, which halves the stream and likely takes it out of
   D001. Then no flammable liquid rides in a Shuttle at all. If IPA must stay, the Wash comes off the tray onto the
   floor beside the hood.
4. **The other IPA stays on the floor:** the sieve cell's wash vessel, the machining cell's two vessels and the EDM's
   jar are already floor stations. Keep them there.
5. **Anything else needs Kardex and Fike first,** since Kardex wants a system "specifically designed" for it.

## 6. What to place

The items are listed in [`placements/flammable-corrosive-storage.tsv`](placements/flammable-corrosive-storage.tsv)
(item, count, area or scene coordinates, mounting, utilities, notes). Coordinates are `setup_lab.py`'s floor frame in mm,
as `safety_other.PLACES` uses it: the south row's fronts at y −6,238, the ducted hood centred at x 1,500, its shower at
(450, −7,300). They are suggestions, and the combining step checks clearances.
- **New on the floor:** the 45 gal stock cabinet, the spill kit and the 12 gal base and oxidizer cabinet in a line on
  the south row west of the hood's shower; the wipes can east of the hood; a second spill kit at the ICP-MS station.
- **Already drawn, with changed contents:** the hood's solvent cabinet (the Form Wash waste out of glass) and acid
  cabinet (acid only), and the ICP-MS hood's acid cabinet (two trays).
- **In the trays:** spill cups on tray A; RWS in the Form Wash on tray G.

## 7. The table

Prices are list prices seen on 2026-12-01, before tax and freight.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| Flammable-liquid cabinet, 45 gal, self-closing, for stock solvents and new aerosol cans | **Required** by BYU's plan (p. 9: flammables in cabinets "unless permission by the College is otherwise granted"). Built to IFC §5704.3.2 / NFPA 30 §9.5; at most 60 gal of Category 1-3 inside (OSHA 1910.106(d)(3)(i)) | 1 | South row, west of the ducted hood | $1,875, Justrite 894520 ([Global Industrial](https://www.globalindustrial.com/p/flammable-cabinet-self-close-double-door-45-gallon-capacity-43w-x-18d-x-65h)) | Monthly look: doors close and latch, bungs in, nothing incompatible inside or on top. 5 min |
| The ducted hood's solvent cabinet, self-closing, for waste | **Required** (the same plan; §5704.3.2 doors). In #371's design, not priced there | 1 | Left half of the hood's base | About $2,500 (est., from the acid cabinet below) | Weekly, in #371's waste round |
| The ducted hood's acid cabinet, acid waste only | Recommended (corrosion, spills). In #371's design | 1 | Right half of the hood's base | $2,493, Labconco Protector 9901000 ([Core & Main](https://supply.coreandmain.com/Labconco-Protector-Acid-Storage-Cabinet-2-Doors-Manual-Close-9901000), snippet) | Weekly, in the waste round |
| Base and oxidizer cabinet, 12 gal, steel, self-closing: Weck's, KMnO₄, NaOH, Na₂S | **Required** to keep the Weck's out of the acid cabinet (IFC §5003.9.8: incompatibles "shall not be stored within the same cabinet"; the acid waste container holds 5 gal). Steel to count as a §5003.8.7 cabinet | 1 | South row, between the stock cabinet and the hood's shower | $1,260, Justrite 891222 ([Zoro](https://zoro.com/justrite-corrosive-safety-cabinet-12-gal-blue-891222/i/G2812652), snippet) | Monthly look. 5 min |
| Polyethylene trays, one class to a tray | Recommended (aqua regia, and the reactions in §4); the code's containment starts at 55 gal (§5004.2) | 9: 2 in the ICP-MS acid cabinet (HNO₃, HCl), 2 stock, 2 base and oxidizer, 3 in the hood's base | Inside the cabinets | $141.99 each, Justrite 29053 ([Zoro](https://www.zoro.com/justrite-safety-cabinet-tray-yellow-polyethylene-29053/i/G604258903/), snippet) | Wiped when a drip shows |
| Safety cans: Type I 1 gal (carrying IPA) and Type II 5 gal (bulk) | Recommended. Listed to UL 30 they count like a cabinet (IFC Table 5003.1.1(1) note e, §5003.9.10); container sizes, NFPA 30 Table 9.4.3 | 2 + 1 | In the stock cabinet | $55.22 each, Justrite 7110100 ([Hisco](https://www.hisco.com/Catalog/Cleanroom-Laboratory/Lab-Equipment-Supplies/Carboys-Jerricans/7110100-27725), snippet); $126.92, Justrite 7250130 ([Global Industrial](https://www.globalindustrial.com/p/safety-filling-can-type-2-with-flexible-nozzle-five-gallon-galvanized-steel)) | Monthly: lid springs and flame arresters. 2 min |
| Waste IPA out of the 4 L glass bottle, into metal or approved plastic | **Required**: glass only up to 1 qt for a Class IB liquid (NFPA 30-2024 Table 9.4.3) | 1 | The hood's solvent cabinet | Free (BYU's 5 gal *Flammable Solvents* container), or $240.71, Justrite 14765 ([Airgas](https://www.airgas.com/product/Safety-Products/Environmental/Safety-Cabinets-%26-Cans/p/JTR14765), snippet) | In the waste round |
| Bonding wires for pouring from metal | **Required** when dispensing Category 1-2 liquids into a container (OSHA 1910.106(e)(6)(ii)) | 2 | Stock cabinet; the hood | $57.56 each, Justrite 08496 ([TestEquity](https://www.testequity.com/product/10068325-08496), snippet) | Monthly continuity check. 1 min |
| Self-closing metal can for IPA-wet wipes, 6 gal | Recommended (`waste.md`: wipes "in a closed metal can, not the trash") | 1 | East of the ducted hood | $90.95, Justrite 09100 ([Airgas](https://newemarket.airgas.com/product/Safety-Products/Environmental/Safety-Cabinets-%26-Cans/p/JTR09100), snippet) | Emptied in the waste round |
| Chemical spill kits, 20 gal, with acid and base neutralizer | **Required**: "a spill kit adequate for the size of spill(s) they can safely clean up" (BYU's plan, p. 11) | 2 | Between the stock and base cabinets; at the ICP-MS station | $269.99 each, Brady SKH-20 ([Zoro](https://zoro.com/brady-spill-kit-chemhazmat-yellow-skh-20/i/G0547382), snippet); neutralizer not priced | Monthly check; restock after use, about $100 a year (est.) |
| Resin Washing Solution in the Form Wash on tray G, in place of IPA | Recommended: Kardex, volatile materials "should never be stored in a VLM"; Formlabs, empty the bucket before "storing or transporting" the Wash | 3 × 5 L to fill 14.4 L | Tray G | $75 per 5 L, $225 to fill ([Formlabs](https://formlabs.com/store/resin-washing-solution)) | Replaced at 20 % resin, half as often as IPA at 10 % (`waste.md`) |
| Spill cups or pans on tray A: the 1 M HNO₃ vial apart from the sulfide stocks | Recommended (acid and sulfide make H₂S) | 2 | Tray A, the CubXL's stock holder | Ours, printed or machined (est. under $50) | Checked when the stocks are changed |
| Operational permit for more than 5 gal of Class I liquid in a building | **Required** (IFC §105.5, snippet) | 1 | The lab | The city's fee, not looked up | Renewed as the city sets |

**Total:** about **$5,900** new (the stock and base cabinets, nine trays, cans, wires, the wipes can, two spill kits,
the RWS fill), plus about **$5,000** for #371's two hood-base cabinets. The ICP-MS hood's acid cabinet is in that
station's price. **Recurring:** about half an hour a month of checks, spill-kit restocking, RWS in place of IPA, and a
yearly look at the inventory against the limits in §2 when the Hazardous Materials Inventory Statement is updated
(#454).

## 8. Questions for a safety professional or the fire marshal

1. **Control areas.** Will the whole floor be one control area, with the powder, the IPA and the acids in it? The
   liquids use under a third of the flammable-liquid limit even unsprinklered and with nothing in a cabinet. Is there a
   reason to make the chemical storage or the ICP-MS station a control area of its own?
2. **Liquids in a Shuttle.** Kardex says volatile or combustible materials "should never be stored in a VLM" unless
   it is designed for them. Would you accept a capped 20 mL vial of 1 M nitric acid in a tray, and the Form Wash on its
   tray if its solvent were a Class IIIB liquid (Resin Washing Solution or TPM) rather than IPA? Do you treat 30 ft
   Shuttles as high-piled or automated storage under IFC Chapter 32, and does that change what may ride in them?
3. **Incompatibles in one cabinet.** Does §5003.9.8's 0.5 gal / 5 lb threshold apply container by container, so that a
   1 L bottle of Weck's reagent could share a cabinet with a 5 gal acid-waste container, or should they be in separate
   cabinets, as proposed here? Would a cabinet with a full divider and its own doors on each side count as two?
4. **Venting.** The waste station vents both of the hood's base cabinets into the hood's exhaust. Do you want the
   flammable cabinets vented at all, and if so, does the hood's duct count as "a safe location outdoors" under NFPA 30
   §9.5?
5. **Glass.** Will you accept reagent IPA in 4 L glass under NFPA 30 §9.4.3.4's purity exception, or should it come in
   metal?
6. **Group B and NFPA 45.** If BYU or the U runs the lab, would you treat it as a Group B higher-education laboratory
   under IFC Chapter 38, which needs sprinklers throughout, and would you apply NFPA 45's limits per 100 ft²? Which
   lab-unit class would you give it?
7. **The permit.** Can the operational permit for Class I liquids go in with the hazardous-materials permits and the
   management plan, as one application?
8. **For the city, on a Provo M1 site:** does M1's 25 ft setback for Class I flammable liquids reach a 45 gal cabinet
   indoors, or only bulk storage?
9. **For BYU Risk Management:** do the closed in-use vessels outside the cabinets (the sieve cell's few hundred mL, the
   machining cell's two 0.7 L vessels, the EDM's 65 mL jar) need the College's permission under the cabinet rule? How
   does "Do not store chemicals above shoulder level" apply to a Shuttle that brings each tray down to its opening?

## Sources not linked above

- BYU College of Engineering, *Lab Safety Plan and Chemical Hygiene Plan* (2024), in this repo:
  [PDF](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf), "Chemical storage" (p. 9) and
  "Chemical spills and spill kits" (p. 11).
- IFC §5003.8.7, §5003.9.8, §5003.9.9, §5003.10, §5004.1-§5004.2:
  [UpCodes, Utah 2024 IFC Chapter 50](https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions).
- The waste station's cabinets and containers: [`waste_station.py`](../waste_station.py) (`cabinet_contents`).
