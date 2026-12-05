# Compressed gas cylinders: restraints, carts, storage and gas cabinets (#458, for #303 and PR #318)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

*If we were to build the vertical cloud lab* of [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303) and
[PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318), how would it store, move, restrain and pipe its
compressed gases? This is one of a set of single-topic safety notes opened on 2026-12-01 (#452-#469), to be combined
later, so it stays on cylinders, dewars and their gas panels. Hydrogen from wet aluminium powder is
[#464](https://github.com/vertical-cloud-lab/byu-vcl/issues/464)'s; flammable-liquid cabinets are
[#457](https://github.com/vertical-cloud-lab/byu-vcl/issues/457)'s; eyewashes, extinguishers and PPE are
[#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)'s.

Everything was read from public pages and this repo on 2026-12-01. **Nobody was contacted and nothing was ordered.**
*Ours* marks a figure worked out here; "(snippet)" a fact seen only in a search result. Code sections are the **2024
IFC with Utah amendments, in force from 2026-07-01** ([facility README](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md#everything-else-a-building-has-to-provide)).

**Building assumptions**, as #458 sets them: about **36 ft clear** (the Newmark feedback on
[#343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343)), with the Shuttles at the model's 9.15 m, about 30 ft
([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m (the 10.5 m units of the height table in
[`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off)
are PR #344's 13-unit array at its own height);
and a floor of **3,000 to 10,000 ft²** (the 2026-11-28 request on #343), laid out as in
[`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md#1-what-3000-10000-ft-holds-from-the-new-estimates)
and its `small_footprint.py`.

The placements are in [`placements/gas-cylinders.tsv`](placements/gas-cylinders.tsv), for the combining step to turn
into props. No scene file is edited here.

## Short answer

- **Few cylinders, once the argon tank is in.** The lab's gases are already listed in
  [`facility/needs.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases): argon,
  nitrogen from a generator, one helium cylinder a year for the XRF, and half a cylinder a year of 5 % H₂ forming gas for
  the glovebox's purifier. **No oxygen, CO₂ or fuel gases.** With the supplier's microbulk argon tank outside, which
  [`facility/utilities.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md#3-argon-and-nitrogen-a-tank-on-our-own-pad)
  already chose, the cylinders indoors come down to **a gas bank of eight positions** (two argon in reserve, two
  nitrogen as the generator's buffer, one forming gas, three for swaps and empties), **one helium cylinder on tray M**,
  and, until house argon reaches them, **the ICP-MS's 180 L liquid-argon dewar and the Meltio cell's three bottles**
  (*ours*).
- **No gas here needs a ventilated gas cabinet, excess-flow control or toxic-gas detection by code.** Nothing is toxic,
  highly toxic, pyrophoric or an oxidizer, and inert gases have no quantity limit
  ([facility README](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md#codes-that-decide-the-building)).
  **The forming gas is the one to choose carefully.** 5 % H₂ in nitrogen is classed non-flammable; 5 % H₂ in argon is
  flammable, because argon dilutes less than nitrogen does ([§3](#3-hydrogen-and-forming-gas)). Buying the nitrogen
  blend, if Inert allows it for the PureLab's purifier, keeps the whole lab free of flammable gas. If it must be the
  argon blend, one cylinder is far under the code's limits and needs separation, no ignition sources and a
  flow-restricting orifice, not a cabinet.
- **No detection beyond the oxygen monitors already planned**
  ([`notes/safety.md`](../notes/safety.md#oxygen-monitors-where-argon-and-nitrogen-are-used): eight PureAire units, one
  of them at the cylinder manifold), with three changes. The manifold's monitor moves with the bank into a plant
  room, where it matters more: in the 6,000 ft² layout's 20 × 18 ft room, **one argon cylinder emptying can take the
  bottom 2 m to about 18 % O₂** (*ours*, [§5](#5-oxygen-and-the-other-gas-detection)). A sensor goes inside Shuttle 2
  if the helium cylinder rides on tray M, as `safety.md` already asks Kardex. A hydrogen detector only if a flammable
  forming gas or pure hydrogen comes in.
- **Restraints:** every cylinder held by **two chains or straps, at about a third and two thirds of its height**, to a
  wall or a floor-anchored stand. The code asks for one or more restraints (IFC §5303.5.3); two is practice where the
  ground shakes, and the site is Seismic Design Category D. **Valve caps on** whenever a cylinder isn't connected
  (IFC §5303.6). **FULL / IN USE / EMPTY** tags, and empties restrained in their own signed row
  ([§4](#4-restraints-carts-caps-and-full-or-empty)).
- **Where:** cylinders stay where the truck leaves them, and gas reaches the floor by pipe. In the 3,000 ft² layout that
  is the west-end bank `setup_lab.py` already draws, just inside the west door (round 19: 490 mm further north than
  the scene's, its first position 154 mm clear of the grade-level door's north jamb, which it stood in before;
  [`small_layout_check.py`](small_layout_check.py)); in the 6,000 and 10,000 ft² layouts it
  is the plant room beside receiving and the argon pad. **A cylinder cart never enters the 3 m MiR aisle or a dock**
  ([§6](#6-where-it-goes)).
- **Cost:** about **$11,000-16,000** one-off for the bank's brackets, its two switchover manifolds, the point-of-use
  panels, an excess-flow valve, carts, tags and signs (*ours*, [§7](#7-the-list)), on top of the gas supply and the O₂
  monitors already costed elsewhere. Recurring: cylinder rental (about $30-60 a month) and a weekly ten-minute
  walk-round.

## 1. What is already settled

Cited here, not redone:

| Topic | Settled in | What it says |
|---|---|---|
| Argon supply | [`utilities.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md#3-argon-and-nitrogen-a-tank-on-our-own-pad) | No R&D park here has argon on tap. A microbulk or bulk tank on our own pad, filled and rented by the supplier: about $470 a month plus $50 telemetry and the gas, weeks to install |
| Tank setbacks | [facility README](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md#codes-that-decide-the-building) | 1 ft from buildings, 5 ft from lot lines, 10 ft from air intakes and exits, 15 ft from combustibles (IFC Table 5504.3.1.1). A 1,500 L tank on a 7 × 7 ft pad |
| Shut-off and labels | [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen) | Relief valves, an emergency shut-off where the line enters the building, labelled piping, "every cylinder chained (IFC §5303.5.3)" |
| Quantities | [`needs.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases) | About 5 m³ of argon a day for round 11 (15-20 cylinders a month), about 50 m³ for ten a day; the gases listed above |
| Oxygen monitors | [`notes/safety.md`](../notes/safety.md#oxygen-monitors-where-argon-and-nitrogen-are-used), `safety_other.py` | PureAire 99028 at the manifold, the glovebox, the rePowder, the MIDI, the DED, the EOS and the ICP-MS dewar, sensors 12 in up for argon; one at 5 ft by the N₂ generator. Alarms at 19.5 and 18.0 % |
| Indoor inert gas | facility README | IFC §5307.2-5307.2.1: ventilation or gas detection, or where approved an oxygen-depletion alarm. §5307 is "Compressed Gases Not Otherwise Regulated": it has no quantity threshold, its ventilation is §5004.3's 1 cfm/ft², and it doesn't cover cryogens ([UpCodes](https://up.codes/viewer/utah/ifc-2024/chapter/53/compressed-gases#5307.1)) |
| Tier II, pressure vessels | [`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what) | EPCRA Tier II above about 3,240 L of liquid argon. DOT cylinders and dewars are exempt from Utah's pressure-vessel inspections; a receiver is not ([BYU's lab plan](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf), p. 14: inside diameter 6 in or more) |
| Seismic | [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#electrical-and-seismic) | Seismic Design Category D; "Everything tall anchored: the Shuttles, racks, tanks and cylinders" |
| Colours | [`notes/colour_coding.md`](../notes/colour_coding.md), [`notes/colour_sources.md`](../notes/colour_sources.md) | In the US only medical gases have legal colours. A cylinder is identified by its label, not its paint |
| Empties | [`notes/waste.md`](../notes/waste.md) | Argon and helium cylinders go back to the gas supplier |
| The argon line | [`setup_lab.py`](../setup_lab.py) `utilities()` | Four cylinders at the west end, the line along the north cable tray 150 mm under it, round the backs of the Shuttles, a drop to 1.8 m at each user; the DED's down the west end to the south tray |

## 2. Every gas, and how it should arrive

| Gas | Who uses it | How much | In #318 now | Recommended |
|---|---|---|---|---|
| **Argon, 5N** | rePowder (8 bar), Aconity MIDI (6 bar), MX-Lab DED (shielding and powder carrier), PureLab glovebox, EOS M 400-4 (7 bar, 15-20 m³/h while flooding) | about 5 m³ a day, 50 m³ for ten a day ([`needs.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases)) | four cylinders at the west end feed the line | **The microbulk tank outside feeds the line.** Two cylinders stay on an automatic changeover manifold as the reserve: about 19 m³, four days of round 11 or nine hours of ten a day (*ours*), for a late delivery or a tank fault |
| **Argon for the ICP-MS** | Agilent 7850, 20 L/min at 500-700 kPa | a 180 L liquid-argon dewar every 2-3 weeks ([`notes/icpms.md`](../notes/icpms.md)) | the dewar behind the bench | **From the house line** once the tank is in: 500-700 kPa is inside the line's 8 bar, and it ends a fortnightly dewar run across the floor. Until then the dewar stays, restrained and on a dolly |
| **Argon for the Meltio cell** | wire-laser DED | three 50 L bottles on the cell ([`notes/scaleup.md`](../notes/scaleup.md)) | not modelled (`safety.md`) | **Ask Meltio for a house-line inlet.** If the bottles stay, they sit in the cell's own rack, restrained the same way |
| **Nitrogen** | every dock's coupling; tray K's purge-only glovebox | the UHPN2-1100 gives 0.5-1.1 L/min (1.6 m³ a day, *ours*); tray K's first purge needs about 2.4 m³ | the generator between the Shuttles, no buffer | **Two cylinders on a changeover regulator as the generator's buffer** ([below](#the-nitrogen-generators-buffer)) |
| **Helium** | S2 PUMA XRF, loose powder in helium mode | one cylinder a year ([`needs.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases)) | on tray M, inside Shuttle 2 | **A cylinder of 2 m³ or less, strapped twice to the tray** ([§5](#5-oxygen-and-the-other-gas-detection)) |
| **Helium for the ICP-MS cell** | the 7850's collision cell. Agilent's data sheet: "He (collision) cell gas line Included; H2 (reaction) cell gas line Optional" ([5994-2866EN](https://hpst.cz/sites/default/files/download/2021/02/datasheet-typical-specs-7850-icp-ms-5994-2866en-agilent.pdf), snippet) | a few mL/min | not in `icpms.md` | **one small cylinder at the station; don't buy the H₂ option**, which would bring pure hydrogen ([§3](#3-hydrogen-and-forming-gas)) |
| **Forming gas, 5 % H₂** | regenerating the PureLab's purifier, up to 12 h every 120 days | half a 50 L cylinder a year | not modelled | **5 % H₂ in nitrogen if Inert allows it** ([§3](#3-hydrogen-and-forming-gas)); one cylinder in the bank with its own line to the glovebox |
| **Liquid nitrogen** | none in #318; the glovebox's first purge "needs a dewar or a bigger generator" | | | **Not needed** if the buffer is cylinders. A dewar would follow the ICP-MS dewar's rules, its O₂ sensor at 5 ft |
| **CO₂** | none ([`needs.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases)) | | | none. Never on the powder (the SDS, [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#3-safety-systems-wed-build-in)). A CO₂ cylinder would fall under §5307.2 like argon; §5307.3's CO₂ detection is for beverage systems over 100 lb. The AirGradient ONEs already read room CO₂ ([`notes/airgradient.md`](../notes/airgradient.md)) |
| **Oxygen, fuel gases** | none | | | none. If one ever comes (a torch in the workshop, an ICP-MS option), it brings the separation rule in [§4](#separation-of-oxidizers-from-flammables) |
| **Fire-suppression gas** | only PR #344's array, at its own heights: the 50 ft one, or 13 units of 10.5 m under 36 ft, in the 10,000 ft² layout | | | sold with the array as its own listed cylinder bank (Kardex's ENGEL uses nitrogen; argon where trays hold magnesium, [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen)). Out of scope here, except that its room needs the same restraints and oxygen monitoring |

### The nitrogen generator's buffer

`setup_lab.py` draws the Parker Balston UHPN2-1100 alone in the 800 mm gap between the Shuttles. At 1.1 L/min it makes
about 1.6 m³ a day, and tray K's first purge would take it 36 h. Two ways to buffer it:

- **A receiver tank on its outlet.** A pressure vessel: if its inside diameter is 6 in or more, Utah wants an ASME
  stamp, a certificate and inspections ([BYU's lab plan](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf),
  p. 14; [`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what)).
- **Two nitrogen cylinders on a changeover regulator**, teed into the generator's outlet with a check valve.
  **Recommended:** a 50 L cylinder holds about 8.6 m³ (*ours*, from a typical 2,640 psi fill), three first purges; it
  needs no state inspection, and it carries the docks through a generator or compressor fault. They sit in the gas bank,
  and their line runs beside the argon line to the gap.

### Permits, by the fire code's tables

- **Compressed gases** (IFC Table 105.5.9): a permit over 6,000 ft³ of inert gas, 200 ft³ of flammable gas or 504 ft³
  of oxidizing gas. The bank's four argon and nitrogen cylinders hold about 1,300 ft³ (*ours*): no permit. One
  argon-blend forming-gas cylinder (about 300 ft³) would need one; the nitrogen blend doesn't.
- **Cryogenic fluids** (Table 105.5.11): inert, over 60 gal inside or 500 gal outside. The ICP-MS's 180 L dewar is
  48 gal and a 1,500 L microbulk tank 396 gal, both under; a 2,000 L tank (528 gal) is over.
- The lab expects operational permits for its dust and hazardous materials anyway
  ([`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what)).

## 3. Hydrogen and forming gas

- **The only hydrogen in the design is the purifier's forming gas** (5 % H₂, half a 50 L cylinder a year). Hydrogen
  *made* by wet aluminium powder is [#464](https://github.com/vertical-cloud-lab/byu-vcl/issues/464)'s.
- **Whether a blend is flammable is set by ISO 10156**, the method suppliers use to class mixtures for the label. Each
  inert gas dilutes by its own coefficient, and argon counts for only about half as much as nitrogen: hydrogen's
  threshold is 5.5 % and argon's coefficient 0.55 ([ISO 10156:2017](https://law.resource.org/pub/us/cfr/ibr/inc/iso/iso.10156.2017.pdf)).
  - 5 % H₂ in **nitrogen** is under the threshold: sold as UN1956, "Non-Flammable Gas"
    ([an N₂ 95 % / H₂ 5 % SDS](https://www.oxygenservicecompany.com/wp-content/uploads/2020/12/Nitrogen-95-Hydrogen-5-SDS.pdf)).
  - 5 % H₂ in **argon** is over it. The limit in argon works out at about 3.1 % (*ours*); suppliers still use the
    1996 edition's 2.9 %, and Linde's sheet for "HYDROGEN (>2.9%) in ARGON" ships it as UN1954, a **flammable gas**
    ([Linde SDS](https://www.physics.purdue.edu/primelab/safety/MSDS/SDS/hydrogen%20in%20argon%20%20-%20Linde.pdf)).
- **What a flammable cylinder would bring:** IFC Chapter 58, which below the quantity limit needs only Chapter 50's
  general rules and §5803 ([§5803.1](https://up.codes/viewer/utah/ifc-2024/chapter/58/flammable-gases-and-flammable-cryogenic-fluids#5803.1));
  an operational permit, since a 50 L cylinder holds about 300 ft³ (*ours*) and the threshold is 200 ft³; no ignition
  sources near it; and the separation rule if an oxidizer ever comes. One cylinder is far under the maximum allowable
  quantity per control area, 1,000 ft³ of flammable gas class 1A (hydrogen's), doubled with sprinklers and again in a
  gas cabinet ([Table 5003.1.1(1)](https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions#5003.1.1)
  notes d and e), so **a cabinet is optional, not required**. NFPA 45 allows 6.0 ft³ of flammable-gas cylinder volume
  per 500 ft² of lab (as [Illinois EHS](https://drs.illinois.edu/Page/SafetyLibrary/CompressedGasCylinderSafety)
  summarises it); a 50 L cylinder is 1.8 ft³. OSHA's hydrogen standard starts at 400 ft³ of hydrogen
  (29 CFR 1910.103(a)(2)(i)(b)); a 5 % cylinder holds about 15 ft³ (*ours*).
- **So:** ask Inert whether the PureLab's purifier may be regenerated with 5 % H₂ in nitrogen, or with argon holding
  under 3 % H₂. Either keeps the lab free of flammable gas. Where the cylinder stands: in the 3,000 ft² layout the
  bank is 2 m from the glovebox; in the larger ones it is 25-30 m away in the plant room (*ours*), so either a 1/4 in
  line along the north tray, or, with the non-flammable blend, the cylinder restrained beside the glovebox and swapped
  every two years with the aisle closed to the MiRs. If it must be 5 % in argon: a restrictive flow orifice in
  the cylinder valve (a supplier option), stainless tubing to the glovebox, the purifier's regeneration exhaust ducted
  out, and a hydrogen detector at the cylinder. **Not** in a Shuttle: `notes/instruments_r7.md` already keeps the
  purifier out of tray K for this reason.
- **Pure hydrogen** has no user. If one comes (the ICP-MS's optional reaction gas, a reducing furnace), it is a new
  hazard review: a gas cabinet or an outdoor bank, detection, and the permit, and above the quantity limit leak
  detection with an emergency shut-off or excess-flow control (IFC §5005.1.12).

## 4. Restraints, carts, caps and full or empty

### Restraints

- **The code:** compressed gas containers "shall be secured to prevent falling caused by contact, vibration or seismic
  activity", by one of: "a fixed object with one or more restraints"; a "cart or other mobile device designed for the
  movement of" cylinders; or "a rack, framework, cabinet or similar assembly designed for such use" (IFC §5303.5.3).
  Portable cryogenic containers "subject to shifting or upset shall be secured" (§5503.5.2).
- **Two restraints per cylinder** (*recommended*): chains or straps at a third and two thirds of its height, each
  cylinder on its own pair, so that taking one out doesn't loosen the next. That is the rule where earthquakes are
  planned for: "two chains or straps at 1/3 and 2/3 height of the cylinder to prevent toppling due to seismic hazards"
  ([UW EHS](https://www.ehs.washington.edu/chemical/compressed-gases-and-cryogens)); "at least 2 restraints" for
  cylinders over 26 in ([Stanford's lab design guidelines](https://ehs.stanford.edu/manual/laboratory-standard-design-guidelines),
  §5.3). Utah's universities ask for less: one chain or strap two thirds up
  ([SUU](https://www.suu.edu/erm/eohs/compressed-gas-cylinders.html)), or "a strong strap or chain" (a University of
  Utah lessons-learned sheet written after an earthquake inspection). The site is Seismic Design Category D, so two.
- **Fixed to the building or to a floor-anchored stand,** never to a Shuttle, a MiR, a pipe or conduit, or a pallet
  rack's upright (racking isn't designed for the side load; a question for the fire marshal below).
- **On a tray:** tray M's helium cylinder moves with the tray. Two straps to the tray's frame, plus a cradle at its
  foot, so that it can't slide when the Shuttle accelerates the tray.
- **The dewar:** two straps at the station, and its dolly when it moves.

### Carts

- **A cylinder hand truck "designed for the secure movement of containers"** (IFC §5305.10.1), each cylinder on it
  "individually restrained" (§5003.10.3.1). One at the bank. The 180 L dewar moves on its own dolly or liquid-cylinder
  truck (§5505.5.1), closed (§5505.5.2). No rolling a cylinder on its base, no dragging, no lifting by the cap.
- **Not on a MiR250.** A MiR's top module isn't designed to move cylinders, which is what the code asks of a cart.
  Every cylinder is moved by a person.

### Caps

- **Valve protection caps stay "in place except when … in use or are being serviced or filled"** (IFC §5303.6): on in
  storage, in transit and on empties. OSHA's in-plant rule is CGA P-1 (29 CFR 1910.101(b)), and its oxygen and
  fuel-gas rule has caps "hand-tight, except when cylinders are in use or connected for use" (1910.253(b)(2)(iv)).
- **A cap hook at each position** of the bank (*ours*), so the cap waits beside its cylinder, not on the floor.

### Full or empty

- **The code treats an empty as full:** cylinders holding residual gas count "as full for the purposes of the controls
  required" (IFC §5301.1). Restrained, capped, in the bank, like the others.
- **A three-part tag on every cylinder** (FULL / IN USE / EMPTY), torn down as it changes state. The IFC has no
  empty-marking rule; CGA P-1 asks for an empty label, and that "charged and empty cylinders should be stored
  separately" ([CGA P-1-1965](https://law.resource.org/pub/us/cfr/ibr/003/cga.p-1.1965.pdf), §3.1.11 and §3.3.4,
  the edition OSHA incorporates).
- **Empties in their own signed row** (EMPTY CYLINDERS), never beside a full cylinder of the same gas, so nobody
  connects an empty. Close the valve with a little pressure left in (25 psi is common practice), so no air gets in.

### Separation of oxidizers from flammables

- **Nothing to separate today:** no oxidizer is on the list, and inert gases need no separation from anything
  (NFPA 55-2023 Table 7.1.10.2, "Separation of Gas Cylinders, Containers, and Tanks by Hazard Class").
- **If an oxidizer comes:** the IFC separates incompatible materials, for "any amount of compressed gases", by "not
  less than 20 feet", a "noncombustible partition extending not less than 18 inches … above and to the sides", or gas
  cabinets (IFC §5003.9.8). OSHA separates oxygen from fuel gas by "20 feet (6.1 m) or by a noncombustible barrier at
  least 5 feet (1.5 m) high having a fire-resistance rating of at least one-half hour" (29 CFR 1910.253(b)(4)(iii)).
  Keep it 20 ft from the aluminium powder too, and out of the gas bank.

### Labels and piping

- **The supplier's label identifies the gas:** portable cylinders are marked to CGA C-7 (IFC §5303.4.2). Colour
  doesn't ([`notes/colour_sources.md`](../notes/colour_sources.md): only medical gases have legal colours in the US).
- **Piping labelled** with the gas name and a flow arrow at each valve, each wall or floor it passes through, and every
  20 ft (IFC §5303.4.3), to ASME A13.1 (§5003.2.2.1). Three or four lines can run together along the north tray
  (argon, nitrogen, forming gas, and the ICP-MS's helium if it comes from the bank), so the labels matter.
- **No closed lockers:** a cylinder isn't kept "in unventilated enclosures such as lockers and cupboards"
  (29 CFR 1910.253(b)(2)(ii)). A cylinder locker that isn't an exhausted gas cabinet is no help.

## 5. Oxygen and the other gas detection

**How much one cylinder can do** (*ours*, a well-mixed room losing air as the gas comes in, O₂ = 20.9 % × e^(−V_gas /
V_room)). Argon is 1.38 times as dense as air and pools, so the table takes only the bottom 2 m of each room as the
room; that is an assumption, not a standard. One full argon cylinder is about 9.5 m³; the ICP-MS dewar about 143 m³:

| Where | Bottom 2 m | One argon cylinder empties | The ICP-MS dewar empties |
|---|---|---|---|
| 3,000 ft² floor, open (74 × 41 ft) | 564 m³ | 20.5 % | **16.2 %** |
| 6,000 ft² layout's plant room (20 × 18 ft) | 67 m³ | **18.1 %** | (not there) |
| 10,000 ft² layout's plant room (42 × 25 ft) | 195 m³ | 19.9 % | (not there) |

- **A plant room holding the bank needs its own O₂ monitor** (moved from the manifold's place on the floor), its
  sensor 12 in up, alarming at the door as well as inside, and an exhaust pick-up near the floor. In the 6,000 ft²
  layout's room one cylinder alone can take the bottom layer below 19.5 %.
- **The dewar is the biggest store indoors,** fifteen cylinders' worth. Its monitor is already planned. Piping the
  ICP-MS from the tank ([§2](#2-every-gas-and-how-it-should-arrive)) removes it.
- **Inside a Shuttle.** A 9.15 m Shuttle holds about 78 m³ (2.78 × 3.07 × 9.15 m, *ours*). A full 8.2 m³ helium cylinder
  emptying into it gives 18.8 % if mixed (20.9 % × e^(−8.2/78)), and less at the top, where helium collects. Keeping
  tray M's cylinder to about 2 m³ (an 80 ft³ size) holds it at about 20.4 %; the limit, for 19.5 %, is about 5.4 m³ (78
  × ln(20.9/19.5)). *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear
  roof:* this said 90 m³, 19.1 % and 6 m³, for a 10.5 m unit. The 2 m³ cylinder still holds. `safety.md` already asks
  Kardex about an O₂ sensor inside, at the service door. The cylinder is one more reason.
- **An excess-flow valve where the house line enters** (*recommended*, not required for an inert gas): the
  microbulk tank can feed a broken line far faster than any machine draws. Set it well above the peak legitimate draw
  (the EOS flooding at 15-20 m³/h plus the rest, about 30 m³/h for ten a day, *ours*) so that only a break trips it.
  It backs up the manual shut-off already planned there.
- **No toxic-gas detection** (nothing toxic) and **no CO₂ detection** (no CO₂).
- **Hydrogen detection only with a flammable gas**: at the forming-gas cylinder and over the purifier's exhaust,
  close above the source. Hydrogen rises, and a 36 ft ceiling is too high and too diluted to catch a small leak.
- **Ventilation or detection.** The code takes ventilation, gas detection or an approved O₂ alarm for inert gases
  indoors (§5307.2-5307.2.1, settled above). That rule doesn't reach cryogens, and Chapter 55 has no oxygen rule of its
  own; NFPA 55's 2026 edition adds monitoring language (US Chemical Safety Board, snippet), so the dewar's monitor is
  good practice now and may become a rule. The alarms go to people on call and drive the lab to a safe state, as
  [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#running-it-remotely)
  already says: here, closing the bank's outlet valve.

## 6. Where it goes

**Three rules** (*ours*):
1. **Cylinders are stored where the truck leaves them:** in or beside receiving, or in a plant room next to it, on the
   side of the building with the grade-level door and the argon pad.
2. **Gas reaches the lab floor by pipe,** overhead with the cable trays, ending in a point-of-use panel (isolation
   valve, regulator, gauge) at each user's drop.
3. **No cylinder cart enters the MiR aisle or a dock.** In #318's frame (x along the aisle, y away from it, mm, Shuttle
   1 at the origin; `warehouse.py`) the aisle is y −2,400 to −5,400 and x −10,200 to 10,200; the north docks are at
   y −1,932 and the south docks at y −5,868.

**The 3,000 ft² layout** (74 × 41 ft, the door on the west wall 16-30 ft from its south corner, the pad outside the
west wall's south end, `small_footprint.py`):
- **The bank stays where `setup_lab.py` puts it,** at the west end of the north row: four positions at x −9,900 to
  −9,120, y −160, drawn as cylinders 230 mm across and 1.5 m tall. In this building that is 0.7 m from the west wall
  and just north of the door. Eight positions need about 2.2 m of wall (*ours*), so it grows north along the wall,
  to about y +1,900.
- **The delivery path:** in through the door's northern half (y −2,400 to +60 in #318's frame), turn north, and the bank
  is two metres away. The aisle's west end lies in the door's southern half, so the door is marked: cylinders in the
  north half only.
- **The pad's line** comes through the west wall at the bank, with the emergency shut-off on the wall.

**The 6,000 ft² layout** (100 × 60 ft, the door on the east wall into receiving, the plant room south of receiving,
the pad outside the east wall by the powder room):
- **The bank goes in the plant room** (20 × 18 ft, with the chiller, the compressor, the N₂ generator and the 400 V
  transformer), on its east wall. The pad's line runs up the outside of the east wall past the powder room and comes
  in at the bank, with the shut-off there. A door between receiving and the plant room, so a cylinder
  goes from the truck to the bank without crossing the lab.
- **The west-end position becomes a panel,** or goes: the house line now enters from the east, so its isolation
  valve and gauge stand where it reaches the floor, by the packaging station's end of the north tray.
- **The ICP-MS is near:** at `notes/icpms.md`'s suggested spot, the station's east end lands about 3 ft from the
  west walls of the powder room and the plant room in this layout (*ours*), so piping it from the house line is short.

**The 10,000 ft² layout** (125 × 80 ft, the door on the north wall into receiving and staging, plant and electrical on
the east side, the pad outside the east wall):
- **The bank goes in the plant room's north-west corner,** across the passage from receiving: the passage between
  receiving (x 52-80 ft) and the array (from x 83 ft) is 3 ft wide in the figure, tight for a hand truck turning
  with a cylinder. Widen it to 5 ft, or give the plant room its own door on the receiving side.
- **The array's own suppression bank,** if it comes, stands beside the array, not in the gas bank.

**In any layout:**
- **Point-of-use panels at the drops** `setup_lab.py` already draws: the glovebox (x −7,300), the rePowder (−3,640), the
  MIDI (7,300) and the DED (3,900), each at the top of its drop at 1.8 m. Add the EOS and the ICP-MS once they go on
  the house line.
- **The line goes round the backs of the 9.15 m Shuttles** at 4.15 m, as `setup_lab.py` routes it, hung from the
  building. **Where it meets a Shuttle** (the nitrogen into each Shuttle's side cavity at 2.6 m), a flexible hose loop,
  so the building and a 30 ft Shuttle can move differently in an earthquake without shearing the line (the facility
  README leaves open whether the Shuttles are braced to the building).
- **Bollards** where a forklift works near the bank (receiving, the plant room): "guard posts or other approved
  means" (IFC §5303.5.2, built to §312).
- **Keep the bank out of the floor-cleaning robot's map** ([`notes/floor_cleaning.md`](../notes/floor_cleaning.md)),
  as a keep-out zone, so no robot touches a cylinder.

## 7. The list

Prices seen on 2026-12-01 on the vendors' pages (Airgas shows a list price in its page source until a ZIP code is
entered). "*ours*" means no vendor price was checked. Counts are for the 3,000 ft² layout; the larger ones are the
same plus the bollards and the plant room's door.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| Wall brackets with chains, one high and one low per pair of positions | restraint **required** (IFC §5303.5.3: "one or more restraints"); two per cylinder **recommended** (UW EHS, Stanford §5.3; SDC D) | 8 two-cylinder brackets for the bank; 4 one-cylinder for the dewar and the ICP-MS's helium | the bank ([§6](#6-where-it-goes)); the ICP-MS station | $178.47 each two-cylinder ([Justrite 35268](https://www.cplabsafety.com/gas-cylinder-support-bracket-chain-2-cylinder-capacity-wall-mount-steel-justrite/jp-35268)), $70.79 one-cylinder ([Justrite 35254](https://www.dkhardware.com/justrite-35254-gas-cylinder-storage-bracket-wall-mount-1-cylinder-capacity-chain-strap-steel-product-8280167.html)): about $1,710. Or a floor rack where there's no wall: $825 for six ([Uline H-9680](https://www.uline.com/Product/Detail/H-9680/Gas-Cylinder-Storage/Gas-Cylinder-Rack-6-Cylinder-Capacity)) | check every chain weekly |
| Straps and a foot cradle for tray M's helium | **required** (§5303.5.3) | 1 | tray M, in Shuttle 2 | about $100 (*ours*) | check at each swap |
| Cylinder hand truck | **required** if cylinders go on carts (IFC §5305.10.1, §5003.10.3.1) | 1 | at the bank | $296.17 for one cylinder ([Saf-T-Cart 750-10](https://www.airgas.com/p/STC750-10)), $401.66 for two ([750-20](https://www.airgas.com/p/STC750-20)) | look over wheels and chain monthly |
| Dewar dolly | **required** to move the dewar on anything but its own wheels (IFC §5505.5.1) | 1, until the ICP-MS is on house argon | the ICP-MS station | $283 ([Harper 8547](https://www.airgas.com/p/HRP8547)); $1,411 for a two-wheel liquid-cylinder truck ([Saf-T-Cart LCT-12-6](https://www.airgas.com/p/STCLCT-12-6)) | none |
| Valve caps, and a cap hook per position | caps **required** (IFC §5303.6); hooks **recommended** | 8 hooks | the bank | caps come with the cylinders; hooks about $50 in all (*ours*) | none |
| FULL / IN USE / EMPTY tags | **recommended** (CGA P-1 §3.1.11, §3.3.4) | one per cylinder delivered | every cylinder | $21.18 a pack, card; $53.40, plastic ([Accuform card](https://www.airgas.com/p/A81MGT206CTP), [plastic](https://www.airgas.com/p/A81MGT206PTP)) | about $50-100 a year (*ours*) |
| Signs: COMPRESSED GAS over the bank, EMPTY CYLINDERS over its last three positions; an NFPA 704 placard at a plant-room door | 704 sign **required** where the fire marshal asks (IFC §5003.5); the rest **recommended** | 3-4 | the bank; the plant-room door | about $20-40 each (*ours*) | none |
| Automatic switchover manifold, argon reserve | **recommended**: lights-out runs don't stop for an empty | 1 | the bank | $2,803 ([Matheson SwitchPro, two cylinders, brass](https://store.mathesongas.com/switchpro-automatic-switchover-system-2-cylinder-brass/)); up to $12,928 for a larger one ([Victor VM1000](https://www.airgas.com/p/VIC1132-4130)) | check the switch-over monthly |
| The same for the nitrogen buffer, with a check valve into the generator's outlet | **recommended** | 1 | the bank; the tee at the N₂ generator | $2,803 (the same SwitchPro) | the same |
| Point-of-use panel: isolation valve, regulator, gauge | **recommended** | 4 now; 6 with the EOS and the ICP-MS | each drop ([§6](#6-where-it-goes)) | about $300-800 each (*ours*) | leak-check yearly |
| Emergency shut-off where the house line enters | already in [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen) | 1 | the wall at the bank | (costed there) | operate it yearly |
| Excess-flow valve on the house line, behind the shut-off | **recommended** (not required for an inert gas; IFC §5005.1.12 asks for it only for flammable class 4 gases above the MAQ) | 1 | where the house line enters | $1,149 ([Matheson 6290](https://store.mathesongas.com/6290-excess-flow-valve-ss/)); $1,088 ([Parker FS190SBP](https://www.zoro.com/parker-excess-flow-shut-off-valve-316-ss-fs190sbp/i/G5918740/), snippet) | test at commissioning |
| Pipe labels | **required** (IFC §5303.4.3: name and flow arrow at valves, penetrations and every 20 ft; §5003.2.2.1: ASME A13.1) | about 40 | the argon, nitrogen and forming-gas lines | about $5 each (*ours*) | relabel after any change |
| Forming gas as 5 % H₂ in **nitrogen**, with a restrictive flow orifice in its valve | **recommended**: it stays a non-flammable gas, under every flammable-gas rule and permit ([§3](#3-hydrogen-and-forming-gas)) | half a cylinder a year | the bank | no public price found for the orifice | ask Inert first |
| Ventilated (exhausted) gas cabinet | **not required**: nothing is toxic, highly toxic or pyrophoric (cabinets: IFC §5003.8.6; required for highly toxic gases at any amount, Table 5003.1.1(2) note g). Optional for an argon-blend forming gas | 0 (1 if wanted) | the bank's end | $2,695 for one cylinder ([USA Safety](https://www.usasafety.com/1-cylinder-exhaust-vent-gas-cabinet.html)), plus its exhaust duct | a yearly exhaust check |
| Hydrogen detector | **not required**; only with an argon-blend forming gas | 0 (1 if needed) | close above the forming-gas cylinder | $348.54 ([Macurco HD-11](https://absupply.net/macurco-hd11-hydrogen-gas-detector.aspx)) | bump-test and calibrate as Macurco says |
| O₂ monitor in the room that holds the bank | the manifold's unit, moved: §5307.2 asks for ventilation (1 cfm/ft², §5004.3) or detection, and §5307.2.1 accepts an O₂ alarm "where approved" | 0 new (moved, in the 6,000 and 10,000 ft² layouts) | the plant room, sensor 12 in up; a horn and strobe outside its door | already in [`safety.md`](../notes/safety.md#the-arms-the-docks-the-bill) ($2,375); $2,255 on [PureAire's page](https://www.pureairemonitoring.com/product-category/oxygen-monitors-o2/) today | as PureAire's manual says |
| O₂ sensor inside Shuttle 2 | **recommended** if helium rides on tray M | 1 | Shuttle 2's service door | about $2,500 with its horn and strobe (PureAire, as above) | the same |
| Flexible hose loop where the dock supply line enters each Shuttle | **recommended** for SDC D | 2 | each Shuttle's side cavity at 2.6 m | about $100-300 each (*ours*) | look at it yearly |
| Bollards | **required** where vehicles could hit the bank (IFC §5303.5.2, which points to §312) | 0 in 3,000 ft²; 2 in the larger layouts | receiving's side of the plant-room door | about $200-400 each, set in concrete (*ours*) | none |
| Cylinder rental | | 8-10 cylinders, and the dewar while it stays | | about $3 a month per high-pressure cylinder and $30 per liquid cylinder on Maine's 2024 Airgas contract ([price sheet](https://www.maine.gov/dafs/bbm/procurementservices/sites/maine.gov.dafs.bbm.procurementservices/files/inline-files/2024%20MA%20231005-040%20Prices.pdf)); $6.25 at [ASU](https://cfo.asu.edu/gas-services-information) | about $30-60 a month for the cylinders, $30 for the dewar |
| A cylinder SOP and training | **required** to train on the hazards (29 CFR 1910.1200); the SOP on BYU's [template](../../byu-engineering-sop-template.md) | 1 | | staff time | a weekly ten-minute walk-round: chains, tags, caps, pressures, alarms |

**Total, one-off:** about **$11,000-16,000** for the required and recommended rows (*ours*), most of it the two
switchover manifolds and the point-of-use panels; **about $2,500 more** for a sensor inside Shuttle 2 if the helium
rides there. The gas supply itself and the O₂ monitors already planned are costed in `utilities.md` and `safety.md`.

## 8. Questions for a safety professional or the fire marshal

1. **Forming gas:** if the purifier is regenerated with 5 % H₂ in argon, is that one cylinder a flammable gas for the
   permit and the inventory statement, and is a 5 % H₂ in nitrogen blend accepted as non-flammable?
2. **Permits:** our reading of Tables 105.5.9 and 105.5.11 is no permit for the inert cylinders (about 1,300 ft³),
   the 180 L dewar (48 gal) or a 1,500 L tank outside (396 gal), and one for an argon-blend forming gas. Is that
   right, and is a cylinder bank on the tank's pad counted with the tank?
3. **Oxygen depletion:** is an O₂ alarm acceptable in place of mechanical ventilation for the bank and the dewar
   (IFC §5307.2.1)? Should it be on standby power and monitored round the clock, and should a small plant room have
   low-level exhaust as well?
4. **Restraints:** may restraints be fixed to pallet-rack uprights, or only to the building's walls or to stands
   anchored in the slab? Are two per cylinder expected here?
5. **Inside a Shuttle:** is a helium cylinder that rides on a tray inside a 30 ft Shuttle acceptable? What restraint,
   size limit and sensor would you want?
6. **Outdoors:** may the reserve cylinders live on the argon pad, behind its screen, instead of indoors? What
   setbacks and weather cover would apply?
7. **Seismic:** do the gas lines need seismic bracing and flexible connections where they meet the Shuttles, and is
   the bank's stand designed to the IBC's seismic rules like other hazardous-material shelving (IFC §5003.9.9)?
8. **Robots:** is a marked keep-out zone in the robots' map enough to protect the bank from a MiR, or do you want a
   physical barrier on the floor?

## Sources

Read on 2026-12-01. The IFC text is UpCodes' copy of Utah's 2024 code; ICC's own site wasn't readable from the runner.
Every IFC section cited here has the same number in the 2021 edition; the 2024 edition split flammable gas into 1A/1B
in Table 5003.1.1(1) and added "complying with Section 916" to §5307.3.2.

- **Code adoption:** [Utah Code §15A-5-103](https://le.utah.gov/xcode/Title15A/Chapter5/C15A-5-S103_2026050620260701.pdf)
  adopts the 2024 IFC from 2026-07-01; Utah's amendments to Chapters 50-64 concern explosives only (§15A-5-206, snippet).
- **IFC 2024 (Utah), on UpCodes:** [Chapter 1](https://up.codes/viewer/utah/ifc-2024/chapter/1/scope-and-administration#105.5.9)
  (Tables 105.5.9 and 105.5.11, permits); [Chapter 50](https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions)
  (§5003.1.1 quantities, §5003.2.2.1 piping, §5003.8.6 gas cabinets, §5003.9.8 separation, §5003.10.3.1 carts,
  §5005.1.12 excess flow); [Chapter 53](https://up.codes/viewer/utah/ifc-2024/chapter/53/compressed-gases) (§5301.1,
  §5303.4.2-5303.4.3, §5303.5.2-5303.5.3, §5303.6, §5305.10.1, §5307); [Chapter 55](https://up.codes/viewer/utah/ifc-2024/chapter/55/cryogenic-fluids)
  (§5503.5.2, §5505.5.1-5505.5.2); [Chapter 58](https://up.codes/viewer/utah/ifc-2024/chapter/58/flammable-gases-and-flammable-cryogenic-fluids)
  (§5803.1, §5808); [Chapter 60](https://up.codes/viewer/utah/ifc-2024/chapter/60/highly-toxic-and-toxic-materials)
  (§6004.1.2: the 200 ft/min face velocity is for toxic and highly toxic gases only).
- **OSHA (UOSH adopts all of 29 CFR 1910):** [1910.101(b)](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-H/section-1910.101)
  (CGA P-1); [1910.103(a)(2)(i)(b)](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-H/section-1910.103)
  (hydrogen systems from 400 ft³); [1910.253](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-Q/section-1910.253)
  ((b)(2)(ii) lockers, (b)(2)(iv) caps, (b)(4)(iii) oxygen and fuel gas); 1910.1200 (hazard communication).
- **NFPA 55-2023:** Table 7.1.10.2 and §7.1.9.2, from NFPA's [TIA 24-4 extract](https://docinfofiles.nfpa.org/files/AboutTheCodes/1/TIA_1_24_4.pdf).
  NFPA 55's 2026 monitoring language: the [US Chemical Safety Board's status summary](https://www.csb.gov/assets/recommendation/Status_Change_Summary_NFPA_%28FFG_R11%29_O-ARAR.pdf) (snippet).
  NFPA 45's flammable-gas limit: [Illinois DRS](https://drs.illinois.edu/Page/SafetyLibrary/CompressedGasCylinderSafety) (NFPA 45's section number not checked).
- **CGA P-1-1965**, the edition OSHA incorporates: [law.resource.org](https://law.resource.org/pub/us/cfr/ibr/003/cga.p-1.1965.pdf).
- **Two restraints:** [UW EHS](https://www.ehs.washington.edu/chemical/compressed-gases-and-cryogens);
  [Stanford lab design guidelines](https://ehs.stanford.edu/manual/laboratory-standard-design-guidelines);
  in Utah, [SUU](https://www.suu.edu/erm/eohs/compressed-gas-cylinders.html) and the University of Utah's
  [lessons-learned sheet](https://earth.utah.edu/safety/documents/lessons-learned/Unsecured%20Compressed%20Gas%20Cylinders%20-%20Lessons%20Learned.pdf).
- **Forming gas:** [ISO 10156:2017](https://law.resource.org/pub/us/cfr/ibr/inc/iso/iso.10156.2017.pdf);
  [Linde's SDS for hydrogen over 2.9 % in argon](https://www.physics.purdue.edu/primelab/safety/MSDS/SDS/hydrogen%20in%20argon%20%20-%20Linde.pdf);
  [an SDS for 5 % hydrogen in nitrogen](https://www.oxygenservicecompany.com/wp-content/uploads/2020/12/Nitrogen-95-Hydrogen-5-SDS.pdf).
- **Agilent 7850 cell gases:** [data sheet 5994-2866EN](https://hpst.cz/sites/default/files/download/2021/02/datasheet-typical-specs-7850-icp-ms-5994-2866en-agilent.pdf) (snippet).
- **This repo:** [`facility/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/a8c4d41/facility) on PR #344's stack
  (`utilities.md`, `zoning-and-safety.md`, `needs.md`, `sites.md`, `small-high-bay.md`, `small_footprint.py`);
  [`notes/safety.md`](../notes/safety.md), [`safety_other.py`](../safety_other.py), [`setup_lab.py`](../setup_lab.py),
  [`warehouse.py`](../warehouse.py), [`notes/icpms.md`](../notes/icpms.md), [`notes/instruments_r7.md`](../notes/instruments_r7.md),
  [`notes/scaleup.md`](../notes/scaleup.md); [BYU's lab safety plan](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf).
- **Prices:** the vendors linked in [§7](#7-the-list).
