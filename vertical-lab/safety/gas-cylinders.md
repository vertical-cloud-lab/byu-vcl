# Compressed gas cylinders: restraints, carts, storage and gas cabinets (#458, for #303 and PR #318)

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
[#343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343)), so the Shuttles top out at about 34 ft, the 10.5 m
units of the height table in [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off);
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
  of them at the cylinder manifold), with three changes: the manifold's monitor moves with the bank if the bank moves
  into a plant room, where **one argon cylinder emptying can take the bottom 2 m below 19.5 % O₂** (*ours*,
  [§5](#5-oxygen-and-the-other-gas-detection)); a sensor inside Shuttle 2 if the helium cylinder rides on tray M, as
  `safety.md` already asks Kardex; and a hydrogen detector only if a flammable forming gas or pure hydrogen comes in.
- **Restraints:** every cylinder held by **two chains or straps, at about a third and two thirds of its height**, to a
  wall or a floor-anchored stand. The code asks for one or more restraints (IFC §5303.5.3); two is practice where the
  ground shakes, and the site is Seismic Design Category D. **Valve caps on** whenever a cylinder isn't connected
  (IFC §5303.6). **FULL / IN USE / EMPTY** tags, and empties restrained in their own signed row
  ([§4](#4-restraints-carts-caps-and-full-or-empty)).
- **Where:** cylinders stay where the truck leaves them, and gas reaches the floor by pipe. In the 3,000 ft² layout that
  is the west-end bank `setup_lab.py` already draws, just inside the west door; in the 6,000 and 10,000 ft² layouts it
  is the plant room beside receiving and the argon pad. **A cylinder cart never enters the 3 m MiR aisle or a dock**
  ([§6](#6-where-it-goes)).
- **Cost:** about **$9,000-14,000** one-off for the bank, its two changeover manifolds, regulators, carts, tags and
  signs (*ours*, [§7](#7-the-list)), on top of the gas supply and the O₂ monitors already costed elsewhere. Recurring:
  cylinder rental and a weekly walk-round of ten minutes.

## 1. What is already settled

Cited here, not redone:

| Topic | Settled in | What it says |
|---|---|---|
| Argon supply | [`utilities.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md#3-argon-and-nitrogen-a-tank-on-our-own-pad) | No R&D park here has argon on tap. A microbulk or bulk tank on our own pad, filled and rented by the supplier: about $470 a month plus $50 telemetry and the gas, weeks to install |
| Tank setbacks | [facility README](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md#codes-that-decide-the-building) | 1 ft from buildings, 5 ft from lot lines, 10 ft from air intakes and exits, 15 ft from combustibles (IFC Table 5504.3.1.1). A 1,500 L tank on a 7 × 7 ft pad |
| Shut-off and labels | [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen) | Relief valves, an emergency shut-off where the line enters the building, labelled piping, "every cylinder chained (IFC §5303.5.3)" |
| Quantities | [`needs.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases) | About 5 m³ of argon a day for round 11 (15-20 cylinders a month), about 50 m³ for ten a day; the gases listed above |
| Oxygen monitors | [`notes/safety.md`](../notes/safety.md#oxygen-monitors-where-argon-and-nitrogen-are-used), `safety_other.py` | PureAire 99028 at the manifold, the glovebox, the rePowder, the MIDI, the DED, the EOS and the ICP-MS dewar, sensors 12 in up for argon; one at 5 ft by the N₂ generator. Alarms at 19.5 and 18.0 % |
| Indoor inert gas | facility README | IFC §5307.2-5307.2.1: ventilation or gas detection, or where approved an oxygen-depletion alarm |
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
| **Nitrogen** | every dock's coupling; tray K's purge-only glovebox | the UHPN2-1100 gives 0.5-1.1 L/min (1.6 m³ a day, *ours*); tray K's first purge needs about 2.4 m³ | the generator between the Shuttles, no buffer | **Two cylinders on a changeover regulator as the generator's buffer** ([below](#the-n-generators-buffer)) |
| **Helium** | S2 PUMA XRF, loose powder in helium mode | one cylinder a year ([`needs.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases)) | on tray M, inside Shuttle 2 | **A cylinder of 2 m³ or less, strapped twice to the tray** ([§5](#5-oxygen-and-the-other-gas-detection)) |
| **Helium for the ICP-MS cell** | the 7850's collision cell (He mode) | a few mL/min | not in `icpms.md` | one small cylinder at the station, **to confirm with Agilent** |
| **Forming gas, 5 % H₂** | regenerating the PureLab's purifier, up to 12 h every 120 days | half a 50 L cylinder a year | not modelled | **5 % H₂ in nitrogen if Inert allows it** ([§3](#3-hydrogen-and-forming-gas)); one cylinder in the bank with its own line to the glovebox |
| **Liquid nitrogen** | none in #318; the glovebox's first purge "needs a dewar or a bigger generator" | | | **Not needed** if the buffer is cylinders. A dewar would follow the ICP-MS dewar's rules, its O₂ sensor at 5 ft |
| **CO₂** | none ([`needs.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#3-gases)) | | | none. Never on the powder (the SDS, [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#3-safety-systems-wed-build-in)). The AirGradient ONEs already read room CO₂ ([`notes/airgradient.md`](../notes/airgradient.md)) |
| **Oxygen, fuel gases** | none | | | none. If one ever comes (a torch in the workshop, an ICP-MS option), it brings the separation rule in [§4](#separation-of-oxidizers-from-flammables) |
| **Fire-suppression gas** | only the 50 ft array, or the 13 units of 10.5 m under 36 ft, in the 10,000 ft² layout | | | sold with the array as its own listed cylinder bank (Kardex's ENGEL uses nitrogen; argon where trays hold magnesium, [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen)). Out of scope here, except that its room needs the same restraints and oxygen monitoring |

### The N₂ generator's buffer

`setup_lab.py` draws the Parker Balston UHPN2-1100 alone in the 800 mm gap between the Shuttles. At 1.1 L/min it makes
about 1.6 m³ a day, and tray K's first purge would take it 36 h. Two ways to buffer it:

- **A receiver tank on its outlet.** A pressure vessel: if its inside diameter is 6 in or more, Utah wants an ASME
  stamp, a certificate and inspections ([BYU's lab plan](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf),
  p. 14; [`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what)).
- **Two nitrogen cylinders on a changeover regulator**, teed into the generator's outlet with a check valve.
  **Recommended:** a 50 L cylinder holds about 8.6 m³ (*ours*, from a typical 2,640 psi fill), three first purges; it
  needs no state inspection, and it carries the docks through a generator or compressor fault. They sit in the gas bank,
  and their line runs beside the argon line to the gap.

## 3. Hydrogen and forming gas

- **The only hydrogen in the design is the purifier's forming gas** (5 % H₂, half a 50 L cylinder a year). Hydrogen
  *made* by wet aluminium powder is [#464](https://github.com/vertical-cloud-lab/byu-vcl/issues/464)'s.
- **Whether a blend is flammable is set by ISO 10156**, the method suppliers use to class mixtures for the label. Each
  inert gas dilutes by its own coefficient, and argon counts for only about half as much as nitrogen.
  - 5 % H₂ in **nitrogen** is under hydrogen's threshold: sold and labelled as a non-flammable compressed gas.
  - 5 % H₂ in **argon** is over it: the limit in argon is about 3 % (*ours*, from the standard's coefficients), so
    the cylinder is labelled and treated as a **flammable gas**.
- **What a flammable cylinder would bring:** IFC Chapter 58 for flammable gases; an operational permit for flammable
  compressed gas over 200 ft³ (a 50 L cylinder holds about 300 ft³, *ours*), where the inert gases' threshold is
  6,000 ft³; no ignition sources near it; and the separation rule if an oxidizer ever comes. One cylinder is far under
  the maximum allowable quantity per control area (1,000 ft³ of flammable gas, doubled with sprinklers and again in a
  gas cabinet), so **a cabinet is optional, not required**.
- **So:** ask Inert whether the PureLab's purifier may be regenerated with 5 % H₂ in nitrogen, or with argon holding
  under 3 % H₂. Either keeps the lab free of flammable gas. If it must be 5 % in argon: a restrictive flow orifice in
  the cylinder valve (a supplier option), stainless tubing to the glovebox, the purifier's regeneration exhaust ducted
  out, and a hydrogen detector at the cylinder. **Not** in a Shuttle: `notes/instruments_r7.md` already keeps the
  purifier out of tray K for this reason.
- **Pure hydrogen** has no user. If one comes (an ICP-MS reaction gas, a reducing furnace), it is a new hazard
  review: a gas cabinet or an outdoor bank, excess-flow control, detection, and the permit.

## 4. Restraints, carts, caps and full or empty

### Restraints

- **The code:** compressed gas containers "shall be secured to prevent falling caused by contact, vibration or seismic
  activity", by restraints to a fixed object, a cart designed for cylinders, or a rack or framework designed for them
  (IFC §5303.5.3). Liquid cylinders are covered by Chapter 55's own rules.
- **Two restraints per cylinder** (*recommended*): chains or straps at about a third and two thirds of its height, each
  cylinder on its own pair, so that pulling one out doesn't loosen the next. Ganged chains across a row let the row
  walk in an earthquake. The site is Seismic Design Category D.
- **Fixed to the building or to a floor-anchored stand,** never to a Shuttle, a MiR, a pipe or conduit, or a pallet
  rack's upright (racking isn't designed for the side load: a question for the fire marshal below).
- **On a tray:** tray M's helium cylinder moves with the tray. Two straps to the tray's frame, plus a cradle that holds
  it at the bottom, so that it can't slide out when the Shuttle accelerates the tray.
- **Liquid cylinders and the dewar:** the same two-point rule at the station, and a dolly when moving.

### Carts

- **A cylinder hand truck designed for it, with its own chain** (IFC §5303.10, for carts that move cylinders), one at
  the bank. A dewar dolly for the 180 L dewar while it remains. No rolling a cylinder on its base, no dragging, no
  lifting by the cap.
- **Not on a MiR250.** A MiR's top module isn't a cylinder cart, and the code wants carts "designed for" cylinders. Every
  cylinder is moved by a person; none is a robot's job.

### Caps

- **Valve protection caps on whenever a cylinder isn't connected**, in storage and in transit (IFC §5303.6; OSHA
  29 CFR 1910.101(b) points to CGA P-1). The cap comes off only once the cylinder is restrained at its position.
- **A cap hook at each position** of the bank (*ours*), so the cap waits beside its cylinder instead of on the floor.

### Full or empty

- **A three-part tag on every cylinder** (FULL / IN USE / EMPTY), torn down as it changes state.
- **Empties in their own row**, signed EMPTY CYLINDERS, still restrained and capped: an empty cylinder is still
  pressurized and still a projectile. Leave a little pressure in it (25 psi is the common practice) so that no air
  gets in and the supplier can tell.
- **Never mixed:** full and empty of the same gas in separate, signed rows, so nobody connects an empty.

### Separation of oxidizers from flammables

- **Nothing to separate today:** no oxidizer is on the list.
- **If one comes:** the code separates incompatible gases by **20 ft**, a non-combustible partition, or separate gas
  cabinets (IFC §5003.9.8), and OSHA separates oxygen from fuel gas by **20 ft or a non-combustible barrier at least
  5 ft high with a half-hour rating** (29 CFR 1910.253(b)(4)(iii)). Keep oxidizers from the aluminium powder by the
  same 20 ft, and out of the gas bank altogether.

### Labels and piping

- **The supplier's label identifies the gas** ([`notes/colour_sources.md`](../notes/colour_sources.md): only medical
  gases have legal colours in the US).
- **Piping labelled** with the gas and the direction of flow, to ASME A13.1, at each drop, each valve and each wall
  ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen)
  asks for "labelled piping"). Four lines can run together along the north tray (argon, nitrogen, forming gas, and
  helium if the ICP-MS takes its cell gas from the bank), so the labels matter.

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
- **Inside a Shuttle.** A 10.5 m Shuttle holds about 90 m³ (2.78 × 3.07 × 10.5 m, *ours*). A full 8.2 m³ helium
  cylinder emptying into it gives 19.1 % if mixed, and less at the top, where helium collects. Keeping tray M's
  cylinder to about 2 m³ (an 80 ft³ size) holds it above 20.4 %; the limit is about 6 m³. `safety.md` already asks
  Kardex about an O₂ sensor inside, at the service door. The cylinder is one more reason.
- **No toxic-gas detection** (nothing toxic) and **no CO₂ detection** (no CO₂).
- **Hydrogen detection only with a flammable gas**: at the forming-gas cylinder and over the purifier's exhaust,
  close above the source. Hydrogen rises, and a 36 ft ceiling is too high and too diluted to catch a small leak.
- **Ventilation or detection.** The code takes ventilation, gas detection or an approved O₂ alarm for inert gases
  indoors (§5307.2-5307.2.1, settled above). The alarms go to people on call and drive the lab to a safe state, as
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
- **The bank goes in the plant room,** on its east wall beside the pad's line, 20 × 18 ft with the chiller, the
  compressor, the N₂ generator and the 400 V transformer. A door between receiving and the plant room, so a cylinder
  goes from the truck to the bank without crossing the lab.
- **The west-end position becomes a panel,** or goes: the house line now enters from the east, so its isolation
  valve and gauge stand where it reaches the floor, by the packaging station's end of the north tray.
- **The ICP-MS is near:** the station's east end is about 2 ft from the powder room's wall and 8 ft from the plant
  room in this layout (*ours*), so piping it from the house line is short.

**The 10,000 ft² layout** (125 × 80 ft, the door on the north wall into receiving and staging, plant and electrical on
the east side, the pad outside the east wall):
- **The bank goes in the plant room's north-west corner,** across the passage from receiving: the passage between
  receiving (x 52-80 ft) and the array (from x 83 ft) is 3 ft wide in the figure, too narrow for a hand truck turning
  with a cylinder. Widen it to 5 ft, or give the plant room its own door on the receiving side.
- **The array's own suppression bank,** if it comes, stands beside the array, not in the gas bank.

**In any layout:**
- **Point-of-use panels at the drops** `setup_lab.py` already draws: the glovebox (x −7,300), the rePowder (−3,640), the
  MIDI (7,300) and the DED (3,900), each at the top of its drop at 1.8 m. Add the EOS and the ICP-MS once they go on
  the house line.
- **The line goes round the backs of the 10.5 m Shuttles** at 4.15 m, as `setup_lab.py` routes it, hung from the
  building. **Where it meets a Shuttle** (the nitrogen into each Shuttle's side cavity at 2.6 m), a flexible hose loop,
  so the building and a 34 ft Shuttle can move differently in an earthquake without shearing the line (the facility
  README leaves open whether the Shuttles are braced to the building).
- **Bollards** where a forklift works near the bank (receiving, the plant room), to IFC §312.
- **Keep the bank out of the floor-cleaning robot's map** ([`notes/floor_cleaning.md`](../notes/floor_cleaning.md)),
  as a keep-out zone, so no robot touches a cylinder.

## 7. The list

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| Two-point cylinder restraint (chain or strap pair on a wall bracket, or a floor-anchored stand) | **Required** to restrain (IFC §5303.5.3); two per cylinder **recommended** for SDC D | 8 bank positions, 1 on tray M, 1 at the ICP-MS (dewar), 1 at the ICP-MS (cell He) | the bank (§6); tray M; the ICP-MS station | about $60-150 a position (to verify) | check every week |
| Cylinder hand truck with its own chain | **Required** if carts are used (IFC §5303.10) | 1 | at the bank | about $300-600 (to verify) | inspect wheels and chain monthly |
| Dewar dolly | **Required** to move the 180 L dewar (IFC Ch. 55) | 1, until the ICP-MS is on house argon | ICP-MS station | about $300-600 (to verify) | none |
| Valve protection caps and a cap hook per position | caps **required** (IFC §5303.6); hooks **recommended** | 8 hooks | at the bank | caps come with the cylinders; hooks a few dollars | none |
| FULL / IN USE / EMPTY tags | **Recommended** (CGA P-1 practice) | about 100 a year (*ours*) | every cylinder | about $1 each (to verify) | one tag per cylinder |
| Signs: COMPRESSED GAS, EMPTY CYLINDERS, the NFPA 704 placard at the room | **Required** where the fire marshal asks for hazard signs (IFC §5003.5); the rest **recommended** | 3-4 | the bank, the plant-room door | about $20-40 each | none |
| Automatic changeover manifold, argon reserve (two cylinders) | **Recommended** (keeps lights-out runs going) | 1 | the bank | about $1,500-4,000 (to verify) | check the switch-over monthly |
| Changeover regulator, nitrogen buffer (two cylinders) with a check valve into the generator's outlet | **Recommended** | 1 | the bank; tee at the N₂ generator | about $1,500-3,000 (to verify) | the same |
| Point-of-use panel (isolation valve, regulator, gauge) | **Recommended** | 4 now, 6 with the EOS and the ICP-MS | each drop (§6) | about $300-800 each (to verify) | leak-check yearly |
| Emergency shut-off where the line enters the building | already in [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen) | 1 | the wall by the bank | (there) | test yearly |
| Pipe labels (ASME A13.1) | **Required** for hazardous-material piping (IFC §5003.2.2.1, to verify) | about 40 | every drop, valve and wall | about $5 each | none |
| Restrictive flow orifice in the forming-gas cylinder's valve | **Recommended** | 1 | the forming-gas cylinder | supplier option (to verify) | none |
| Forming gas as 5 % H₂ in **nitrogen** | **Recommended** (keeps the lab under the flammable-gas permit) | half a cylinder a year | the bank | about the same as the argon blend | ask Inert first |
| Ventilated gas cabinet | **Not required** (no toxic, highly toxic or pyrophoric gas); optional for an argon-blend forming gas | 0 (1 if wanted) | the bank | about $5,000-15,000 plus exhaust (to verify) | yearly face-velocity test |
| Hydrogen detector | **Not required**; recommended only with a flammable forming gas | 0 (1 if needed) | above the forming-gas cylinder | about $1,000-2,500 (to verify) | calibrate twice a year |
| O₂ monitor for the plant room | the existing manifold unit, moved (IFC §5307.2.1, as approved) | 0 new in 3,000 ft², moved in 6,000-10,000 ft² | the bank's room, sensor 12 in up | PureAire 99028, $2,375 ([`safety.md`](../notes/safety.md#the-arms-the-docks-the-bill)) | as PureAire's manual says |
| O₂ sensor inside Shuttle 2 | **Recommended** if helium rides on tray M | 1 | Shuttle 2's service door | about $2,600 with its strobe (`safety.md`'s prices) | the same |
| Flexible connections where lines enter the Shuttles | **Recommended** for SDC D | 2 | each Shuttle's side cavity at 2.6 m | about $100-300 each (*ours*) | inspect yearly |
| Bollards by the bank | **Required** where vehicles can hit it (IFC §5303.5.2, §312, to verify) | 0-2 | receiving side of the bank | about $200-400 each, set in concrete | none |
| Cylinder rental | | about 6-8 cylinders on site | | about $5-15 a cylinder a month (to verify) | about $50-120 a month |
| A cylinder SOP and training | **Required** to train on hazards (29 CFR 1910.1200); the SOP is BYU's [template](../../byu-engineering-sop-template.md) | 1 | | staff time | a weekly ten-minute walk-round: restraints, tags, caps, pressures, alarms |

## 8. Questions for a safety professional or the fire marshal

1. **Forming gas:** if the purifier is regenerated with 5 % H₂ in argon, is that one cylinder a flammable gas for the
   permit and the inventory statement, and is a 5 % H₂ in nitrogen blend accepted as non-flammable?
2. **Permits:** with the microbulk tank outside and six to eight cylinders indoors, which operational permits apply
   (compressed gases, cryogenic fluids)? Does the outdoor tank count towards the indoor limits?
3. **Oxygen depletion:** is an O₂ alarm acceptable in place of mechanical ventilation for the bank and the dewar
   (IFC §5307.2.1)? Should it be on standby power and monitored round the clock, and should a small plant room have
   low-level exhaust as well?
4. **Restraints:** may restraints be fixed to pallet-rack uprights, or only to the building's walls or to stands
   anchored in the slab? Are two per cylinder expected here?
5. **Inside a Shuttle:** is a helium cylinder that rides on a tray inside a 34 ft Shuttle acceptable? What restraint,
   size limit and sensor would you want?
6. **Outdoors:** may the reserve cylinders live on the argon pad, behind its screen, instead of indoors? What
   setbacks and weather cover would apply?
7. **Seismic:** do the gas lines need seismic bracing and flexible connections where they meet the Shuttles, and is
   the bank's stand designed to the IBC's seismic rules like other hazardous-material shelving (IFC §5003.9.9)?
8. **Robots:** is a marked keep-out zone in the robots' map enough to protect the bank from a MiR, or do you want a
   physical barrier on the floor?
