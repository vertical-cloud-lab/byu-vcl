# Electrical safety in the vertical lab's layout

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

byu-vcl [#466](https://github.com/vertical-cloud-lab/byu-vcl/issues/466), for [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303)
and [PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318). One of a set of issues, one per standard lab
item the design doesn't cover yet, to be combined later with each other and with
[#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452) (eyewash, safety showers, extinguishers, PPE and
gowning). This one covers electrical safety only:

- GFCI protection near water;
- NFPA 70E arc-flash labels, and the working space in front of panels (NEC 110.26), drawn on the layout;
- stored energy in the trays' UPSs, and where the lithium-ion batteries charge and are stored, with fire guidance;
- emergency power-off, a rule on extension cords and power strips, and who counts as a qualified person.

**Read on 2026-12-01 from public pages. Nobody was contacted and nothing was ordered.** As in the facility folder,
*snippet* marks a fact seen only in a search result and *ours* marks our own estimate or layout choice. This is
planning research, not an electrical design or legal advice. A licensed electrical engineer would design the system,
and the city's building official, electrical inspector and fire marshal would settle every point.

**Building assumptions.** About 36 ft clear, the most these buildings offer (Newmark's feedback on #343,
[`zoning-and-safety.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#4-what-else-to-look-for-in-a-building)),
with the Shuttles at the model's 9.15 m, about 30 ft ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m.
The 10.5 m units in the height table in
[`sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off)
are PR #344's 13-unit array at its own height. *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles
under a 36 ft (10.97 m) clear roof:* the drive bay is at 8.9-9.15 m, not 10.2-10.5 m (below, and question 8).
Floor options of 3,000 to 10,000 ft² ([`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md),
the 2026-11-28 request on #343). Utah enforces the **2023 NEC and the 2024 IFC** from 2026-07-01
([facility README](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md#codes-that-decide-the-building)).
The lab is #318's floor as `setup_lab.py` builds it (round 16): two Shuttles (drawn 9.15 m tall since round 14), the
floor machines, two MiR250 + UR10e units and a third for floor cleaning.

Files:
- [`electrical_plan.py`](electrical_plan.py) draws the plan, checks it, and writes the placements list. It uses the
  standard library only and reads #318's committed plan data (`out/tray_plan.json`, `out/safety.json`,
  `out/safety_other.json`, `out/floor_cleaning.json`).
- [`out/electrical_plan.png`](out/electrical_plan.png) (and `.svg`) is the plan; [`out/electrical_plan.json`](out/electrical_plan.json) holds the checks.
- [`placements/electrical-safety.tsv`](placements/electrical-safety.tsv) lists everything physical, for the combining
  step to add as props. No shared scene file (`props.py`, `setup_lab.py`) was edited.

## Short answer

- **Much of this is already settled; see [§1](#1-what-the-repo-already-settles).** The loads and the service are added up in
  `needs.md`, the codes are in the facility README, and #318's own dock design keeps the power contacts above the
  water and never makes or breaks them under load. What's new here is the layout, the labels, and the rules.
- **GFCI ([§2](#2-gfci-protection-near-water)).** These receptacles need GFCI:
  - the chargers' and the fume hood's junction boxes, 1.4 m and 0.7 m from the hood's emergency shower;
  - the ICP-MS station's receptacles, beside its shower;
  - a new receptacle box for the chiller, compressor and N₂ generator between the Shuttles;
  - the junction box over the wire EDM;
  - the polisher and quench branches on tray F.

  The NEC requires GFCI only on circuits of 150 V or less to ground, so the 480 V and 400 V machines would need
  special-purpose units if they need any.
- **Found on the plan.** The fume hood's emergency shower's spray area comes within **33 mm of MiR charger 1's plate
  and 85 mm of the MiR250 charging there**. That needs a GFCI on the chargers' circuit and either a splash shield or
  a new spot for the charger.
- **Working space ([§3](#3-working-space-in-front-of-panels-and-the-electrical-bay)).** The plan puts the panels and
  both transformers in an **electrical bay behind the Shuttles**, where two bays of rack N now stand. In front of each
  item is a hatched working space, 36 in at 208Y/120 V and 42 in at 480 V and 400 V. The check finds every one clear:
  no machine, rack, docked or charging MiR250, pivot spot or safety asset stands in it. The same areas become
  forbidden zones on the MiRs' map.
- **#318's Shuttle disconnects are drawn too high.** Each box sits 2.39-2.85 m up, which puts its handle above
  NEC 404.8(A)'s 2.0 m. Bring each handle down to about 1.5 m so a person can lock it out from the floor.
- **Arc flash ([§4](#4-arc-flash-labels)).** Commission a short-circuit, coordination and incident-energy study once
  the design is fixed, then put NFPA 70E labels on 16 items on the lab floor. Each Shuttle needs two (its disconnect and
  its drive cabinet, probably at the top), and a 36 ft array of 13 units would add 26 more. Small warning labels go on the 14
  dock contactor boxes.
- **Stored energy ([§5](#5-stored-energy-the-trays-upss-and-the-lithium-ion-batteries)).** Every powered tray has
  **two sources**: the dock, and its own lithium UPS. Pulling a tray or locking off its breaker leaves its outlets live.
  So each tray gets a TWO SOURCES label, and the lockout procedure turns the UPS off (and disconnects its battery
  for work on the UPS itself).
- **Lithium-ion.** The MiR packs charge on the three south-row chargers, outside every powder zone. Batteries inside
  their own equipment are exempt from the fire code's battery-storage section (IFC §320); spare and spent ones are not.
  Applying IFC §309's charging rules costs little:
  - keep 3 ft clear round each charger;
  - put an ABC extinguisher within 20 ft (today the nearest is about 9 m away);
  - keep the battery pail 3 ft from the chargers.
- **Li-ion fire guidance.** Water cools a lithium battery fire, but water is never used on the aluminium powder. So a
  battery fire means evacuating and calling the fire department, and the pre-plan has to say where the batteries are.
- **EPO ([§6](#6-emergency-power-off)).** No code was found that requires one here. We recommend two, at the exits,
  hard-wired to shunt trips on the three lab panels and, if they have them, the tray UPSs' remote-off inputs. Life
  safety stays on:
  exhaust, lights, O₂ monitors, the fire alarm and the network. The MiRs run on batteries, so their own stops stop
  them.
- **Cords and power strips ([§7](#7-extension-cords-and-power-strips)).**
  - Nothing runs on the robots' floor.
  - No extension cord substitutes for permanent wiring (IFC 603.6).
  - Power strips are UL 1363 only, plugged into a permanent receptacle, never chained, and never feeding heaters,
    pumps or chillers.
- **Qualified persons ([§8](#8-who-counts-as-a-qualified-person)).** Four tiers:
  - everyone, including remote users, is an unqualified person;
  - a few designated, NFPA 70E-trained staff do lockout and testing;
  - a licensed electrical contractor does new wiring, under permit;
  - each vendor services its own machines.
- **Cost ([§9](#9-the-list)).** About $8,000-27,000 on top of the electrical fit-out, most of it the arc-flash study
  and the EPO wiring. The optional special-purpose GFCI and battery cabinet would take it to about $35,000.

![The plan](out/electrical_plan.png)

## 1. What the repo already settles

Cited rather than redone:

| Topic | Where | What it settles |
|---|---|---|
| Loads, service, voltages | [`needs.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#2-electricity) | About 117 kVA connected for round 11 and 186 kVA with the EOS and the Meltio cell. Ask for about 230-350 A at 480 V, and an allocation of 800 A. A 480-400 V transformer (about 30 kVA, then about 110 kVA) and 208Y/120 V panels. A 30-60 kW generator for exhaust, alarms, network and parking the robots |
| Codes in force | [facility README](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md#codes-that-decide-the-building) | 2024 IBC and IFC with Utah amendments, 2023 NEC. IFC chapter 22 asks for NFPA 70 area classification, bonding and grounding where there is combustible dust |
| Electrical in the safety systems | [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#electrical-and-seismic) | "An arc-flash study and labels (NFPA 70E) once the switchboard is in, and ground-fault protection near water." Lockout/tagout under 29 CFR 1910.147 for every robot, Shuttle, EDM, atomizer and printer. One emergency-stop network. Safety functions stay local and hard-wired, and a remote user can't reset them |
| Lead times | [`utilities.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md#4-rough-costs-and-lead-times-for-what-wed-build) | Switchgear, transformers and generators take 30-65 weeks |
| The tray dock | [`notes/coupling.md`](../notes/coupling.md), [`notes/voltage.md`](../notes/voltage.md) | 208Y/120 V on L1, L2, N and PE from a 30 A two-pole breaker. Stäubli's rule puts the electrical frame above the fluid frame. PE mates first. The contactor closes only after the LMFB loop is made, and opens before the head pulls back, so power never makes or breaks under load. Each tray's distribution box needs its own branch breakers |
| The UPSs | [`notes/ups.md`](../notes/ups.md) | Twelve Vertiv lithium iron phosphate units: six PSI5-800, five GXT5LI-1500 and one GXT5LI-3000 (tray D), all with the RDU120 network card |
| Classified areas and charging | [`notes/floor_cleaning.md`](../notes/floor_cleaning.md) | The robots' floor must be kept unclassified (NEC 500.5), by containment and housekeeping, and the dust hazard analysis has to say so. Charging belongs in an area set aside for it (OSHA 1910.178(g)(1)). The chargers stay outside every powder zone |
| Spent batteries | [`notes/waste.md`](../notes/waste.md) | Universal waste (Utah R315-273). A closed, labelled container, terminals taped, a damaged pack bagged on its own. "The battery pail by the MiR chargers" |
| Fire assets | [`notes/safety.md`](../notes/safety.md) | Class D units at the powder stations and on every MiR250. Three ordinary ABC units on the racking. The G1902 showers at the two hoods. O₂ monitors on 24 V DC |

## 2. GFCI protection near water

**The rule.** NEC 2023 210.8(B) covers buildings other than homes. It requires GFCI protection for receptacles on
single-phase circuits of 150 V or less to ground (up to 50 A), and on three-phase circuits of 150 V or less to ground
(up to 100 A), in listed places. As read in secondary sources, not the NFPA text
([EC&M](https://www.ecmweb.com/national-electrical-code/qa/article/21150319/stumped-by-the-code-gfci-protection-for-branch-circuit-receptacles-in-locations-other-than-dwelling-units),
[Mike Holt](https://www.mikeholt.com/files/PDF/23UNEC1_210.8.pdf), snippet), those places include:
- bathrooms, kitchens, rooftops and outdoors;
- within 6 ft of a sink's bowl;
- indoor damp and wet locations ("damp" is new in 2023);
- locker rooms with showers;
- within 6 ft of a bathtub or shower stall.

What follows for this lab:
- **208Y/120 V receptacles are covered** (120 V to ground). That includes the docks' 208 V across L1-L2.
- **480Y/277 V and 400Y/230 V circuits are not** (277 V and 230 V to ground). Where one needs protection, it takes a
  special-purpose GFCI listed to UL 943C, for example Littelfuse's Shock-Block SB6100 for 480 V, about $4,100
  ([ichome](https://ichome.com/product-detail/littelfuse/sb6100-200-0), snippet).
- **An emergency shower is not a "shower stall", and an eyewash bowl is not obviously a "sink".** But a G1902 runs
  20 gpm for 15 minutes (`safety.md`), so the floor round it is a wet location while it runs. We treat the 6 ft round
  each shower as GFCI territory. Whether the inspector reads it the same way is question 2 in
  [§10](#10-questions-for-a-safety-professional-or-the-fire-marshal).

**Where, on #318's floor** (`electrical_plan.py`, distances from `out/electrical_plan.json`):

| Point | Water | Distance | Required or recommended |
|---|---|---|---|
| The chargers' junction box (x -900, south row) | the fume hood's shower | 1.45 m | required if the shower counts as a wet location or a shower stall (210.8(B)); recommended either way |
| The fume hood's junction box (x 900) | the same shower | 0.69 m | the same |
| The ICP-MS station's receptacles | its own shower | about 1 m (round 21 V2: the station against the east wall, `icpms.FLOOR`; the shower at its hood's north end) | the same; they go in with the station (`safety_other.ICPMS_ON_FLOOR`, `True` since round 21 V2) |
| A new box for the plant in the gap between the Shuttles: the ThermoFlex 900 chiller, the compressor (condensate) and the N₂ generator | the chiller | 0.44 m | recommended. Today the plant has no receptacle drawn |
| The wire EDM's junction box (x 6600) | its deionised water: the box hangs over the machine's front, where the work tank is (ours) | about 1-2 m (ours) | recommended. The EDM's own 200 V three-phase supply takes no GFCI: its drives' leakage would trip one, so it relies on bonding and its maker's protection |
| Tray F's distribution box: the LECO PX500A2 polisher (230 V across L1-L2) and the quench lift (120 V) | the polisher's water, the 7.5 L quench tank | on the tray | recommended: a 2-pole and a 1-pole GFCI branch breaker in the tray's box ([`voltage.md`](../notes/voltage.md) already asks for branch breakers there) |
| Restrooms, break-room sinks, drinking fountains, outdoor and roof receptacles (chillers, the gas pad) | | | required (210.8(B)); the electrician's normal work |

**Not on GFCI:**
- **The docks' own 30 A feeds.** A tray's UPS and its machines' switch-mode supplies leak current to ground, a
  milliamp or more each (ours), against a Class A GFCI's 4-6 mA trip, so these feeds would nuisance-trip.
- **The dock water.** #318 already designs out the risk: the water couplings sit below the power contacts, and the
  power is dead whenever the dock moves.
- **Tray A** carries small volumes of liquid (mL-scale electrolytes and a seawater bottle), all on its UPS's backed
  branch. A GFCI upstream of a UPS doesn't protect
  anyone while the UPS runs on battery, and whether one downstream still trips depends on how the UPS's output is
  bonded (a question for Vertiv, [§10](#10-questions-for-a-safety-professional-or-the-fire-marshal)).

**The shower and the chargers (found on the plan).**
- **Where the shower is.** `safety_other.py` put the fume hood's G1902 west of the hood, into the 880 mm gap by the
  chargers, to keep its water away from the DED's powder.
- **What the plan shows.** Its 32 in spray square comes within **33 mm of charger 1's plate**. The body of a MiR250
  charging there stands **85 mm** from it. The charger's 3 ft area also takes in the hood and the shower itself.
- **What we'd do.** A GFCI on the chargers' circuit (above), and either a floor-anchored splash shield about 1.8 m
  tall on the shower's west side, or a new spot for charger 1. Its neighbours leave little room: charger 0 is 1.2 m
  west, centre to centre, and each plate is 622 mm wide.
- **Moving the shower east instead** puts its water by the DED's powder, which is what `safety_other.py` avoided. The
  combining step with #452 decides which.

**Upkeep:** press each GFCI's TEST button monthly, as the makers ask, and log it.

## 3. Working space in front of panels, and the electrical bay

**The rules** (NEC 2023 110.26; OSHA 1910.303(g)(1) is the same for UOSH; IFC 2024 603.4 asks the same 30 x 36 x
78 in, with no storage, in front of electrical service equipment,
[UpCodes](https://up.codes/viewer/utah/ifc-2024/chapter/6/building-services-and-systems)):
- **Depth** (Table 110.26(A)(1), OSHA Table S-1):
  - 36 in at 0-150 V to ground, in every condition.
  - At 151-600 V: 36 in when nothing live or grounded is opposite (Condition 1); 42 in with grounded parts opposite,
    such as concrete or a steel frame (Condition 2); 48 in with exposed live parts on both sides (Condition 3).
- **Width and height:** the width of the equipment or 30 in, whichever is greater (110.26(A)(2)), and 6.5 ft high
  (110.26(A)(3)). The doors must open at least 90°.
- **Kept clear:** "Working space required by this standard may not be used for storage" (OSHA 1910.303(g)(1)(ii);
  NEC 110.26(B)).
  - A working space in a passageway is allowed, but it has to be guarded while a cover is off.
  - **A MiR250 docked, parked or charging in it is storage.** One driving through it is passage.
- **Dedicated space:** from the floor to 6 ft above the equipment (or to the structure), no pipes or ducts foreign
  to the electrical installation (110.26(E)(1)(a)). That rules out water, argon and air lines over the panels.
- **Doors:** 800 A or more of equipment with overcurrent devices means a personnel door within 25 ft of the working
  space opens outwards, with panic hardware (110.26(C)(3); [EC&M](https://www.ecmweb.com/national-electrical-code/code-basics/article/21259374/nec-requirements-for-working-clearances),
  snippet). The lab's own panels are a few hundred amps. A main switchboard sized for `needs.md`'s 800 A ask would
  trigger it.
- **Switch height:** the centre of a disconnect's handle at most 2.0 m (6 ft 7 in) above the floor (NEC 404.8(A)).
  Exception 2 lets a switch beside the equipment it feeds go higher, reached by portable means.

**Where #318 has nothing yet.**
- **The lab floor has no panels.** `setup_lab.utilities()` draws two cable trays, a drop to every station ending in a
  junction box with sockets, and each Shuttle's 208 V feed dropping to a disconnect on its back. The docks' 30 A
  breakers are not placed.
- **Racking stands against every wall.** Racks W, E and N stand with their backs to the walls (`warehouse.RACKS`), so
  no wall is free for a panel.
- **The panels need a home.** It has to be away from the powder stations and water, and off the robots' paths.

**The electrical bay (ours).** Take out **rack N's bays 5 and 6** (x -28 to 5458), behind the two Shuttles. The
frame at x -28 stays, with `safety_other.py`'s ABC unit on it. On the north wall, facing south, stand:

| Item | What | Plan (mm) | Volts to ground | Working space |
|---|---|---|---|---|
| T1 | 480-208Y/120 V ventilated dry-type transformer, 112.5 kVA, about 34 x 28 x 50 in (ours), on a pad, 6 in off the wall | x 250-1114 | 277 V (primary) | 42 in (Condition 2, ours) |
| LP-N | 208Y/120 V panelboard, two sections, about 60 poles: the 14 docks' 2-pole 30 A breakers, both Shuttles, the plant, the north row | x 1400-2416 | 120 V | 36 in |
| LP-S | 208Y/120 V panelboard: the EDM, the Instrons, the chargers, the hood, the DED | x 2700-3208 | 120 V | 36 in |
| T2 | 480-400Y/230 V, 112.5 kVA: about 30 kVA for the rePowder now, about 110 kVA with the EOS and the Meltio cell (`needs.md`) | x 3500-4364 | 277 V | 42 in |
| PP-4 | 400Y/230 V panelboard: the rePowder, later the EOS and the Meltio cell | x 4650-5158 | 230 V | 42 in |
| DS-1, DS-2 | #318's Shuttle disconnects, on each Shuttle's back at x 900 and 4530 | y 1562-1702 | 120 V (208 V three-phase) | 36 in |

**What the check finds** (`out/electrical_plan.json`): every working space is clear. It was tested against:
- every machine and the remaining racks;
- every docked MiR250 (with its Class D unit) and every MiR250 on a charger;
- every pivot spot;
- every Class D unit, ABC unit, shower and O₂ monitor post.

No MiR approach lane crosses one, and none of the gear stands in a powder zone. Overhead, the north cable tray
(4.3 m) and the argon line (4.15 m) pass behind the Shuttles at y 1812 and 2042. That is over the working spaces,
above their 6.5 ft, but not over any panel or transformer, so the dedicated space stays clear.

**Why there:**
- it is a stretch of wall with no station, dock or powder zone in front of it;
- it is beside the biggest loads, the Shuttles and their docks;
- its feeders reach every row through the trays already drawn;
- people reach it along the back corridor, and robots never go there.

The bay also keeps the electrical gear away from:
- the showers, on the south row and at the east end;
- the chiller, which stays in the gap between the Shuttles, outside the bay's working spaces, on its own GFCI box;
- the argon and water lines, which run nowhere over a panel.

**#318's Shuttle disconnects are too high.**
- **What #318 draws.** Each box hangs at 2,390-2,850 mm on the Shuttle's back (`setup_lab.utilities`, round 14:
  `z_end` 2650), so its handle is above 2.0 m.
- **Why that matters.** NEC 404.8(A)'s Exception 2 may allow it beside the equipment, but a lockout point that needs
  a ladder is one people skip.
- **The fix.** Bring the handle to about 1.5 m, on the same spot.

The box's 36 in working space (y 1702-2616) and T1's and T2's (from y 1939) overlap. That is allowed, since both
stay clear. The 1.3 m between the faces also clears the 48 in of Condition 3 at 480 V.

**Making it stick:**
1. **Floor marking:** hatched red and white tape with a KEEP CLEAR 36 IN or 42 IN stencil over each working space
   (coordinates in the TSV).
2. **The same rectangles as forbidden zones on the MiRs' map,** so the fleet never plans a path or parks there.
3. **A sign on the north wall:** ELECTRICAL EQUIPMENT, QUALIFIED PERSONS ONLY, KEEP CLEAR.
4. **The panels' directories filled in,** and each disconnect marked with what it feeds (IFC 603.4.2; OSHA 1910.303(f)).

**With 9.15 m Shuttles in a 36 ft building:**
- **The drive.** Kardex doesn't publish where a unit's drive and control cabinet sit. `kardex_height.md` keeps a
  260 mm drive bay at the top as *our inference*, about 8.9-9.15 m up on a 9.15 m unit (`vlm.Z_TOP_IN` 8,890 mm).
- **Reaching it.** Its working space is then a lift's platform, and the floor behind or beside each unit needs room
  for a scissor lift. A 13-unit array would have a disconnect at the floor and a drive cabinet at the top of each.
  Ask Kardex (question 8).

**In the smaller buildings:**
- **3,000 ft².** `small-high-bay.md` lines up the gas and powder cabinets, an eyewash, the panels and the chiller
  along one wall. On that wall:
  - keep the eyewash and the chiller out of the panels' working space;
  - run no water pipe in their dedicated space;
  - GFCI every receptacle within 6 ft of the eyewash.
- **6,000 and 10,000 ft².** The plant room or "plant and electrical" room takes T1, T2 and the 480 V distribution.
  Its door needs the 110.26(C)(3) panic hardware if the distribution is 800 A or more. The 208 V panels can still sit
  on the lab floor near the Shuttles, as above.

## 4. Arc-flash labels

**What the rules ask:**
- **NEC 2023 110.16(A).** Switchboards, switchgear, enclosed panelboards, industrial control panels, meter sockets
  and motor control centres that are likely to be examined, adjusted, serviced or maintained while energized are
  field-marked to warn qualified persons of the arc-flash hazard.
- **NEC 2023 110.16(B)** adds a permanent label, with the date it was applied, on service and feeder-supplied
  equipment rated **1,000 A or more** ([EC&M](https://www.ecmag.com/magazine/articles/article-detail/arc-flash-hazard-warning-and-labeling-what-the-2023-nec-has-to-say-on-these-requirements),
  snippet). In a multi-tenant building that is the landlord's switchboard, not ours.
- **NEC 110.24.** The available fault current is marked on the service equipment, also the landlord's.
- **NFPA 70E 130.5(H).** The label carries:
  - the nominal voltage and the arc-flash boundary;
  - **one** of these: the incident energy and its working distance, or the PPE category (not both), or the minimum
    arc rating, or site-specific PPE.
- **Keeping it current.** The data behind the labels is reviewed at intervals of no more than 5 years, and the
  analysis is updated whenever the system changes ([CBS](https://www.groupcbs.com/?p=1702), snippet).
- **Enforcement.** UOSH enforces 1910.331-.335; NFPA 70E is the consensus standard it measures against.

**The study.** A short-circuit, coordination and incident-energy study by an electrical engineer, once the design is
fixed. Labels come from it, so it goes in with the fit-out, before anyone works on the panels. e-Hazard's two
examples were just under $3,000 for a small housing development and about $70,000 for a large food plant
([e-Hazard](https://e-hazard.com/how-much-does-an-arc-flash-study-cost/)). This lab, with about 16 labelled items, is
nearer the small end: $3,000-10,000 (ours).

**What gets a label on the lab floor (16):**
- the 480 V distribution panel feeding the bay;
- T1, LP-N (2 sections), LP-S, T2 and PP-4;
- DS-1 and DS-2, and each Shuttle's drive and control cabinet: **the VLM drives**;
- the control cabinets of the rePowder, Aconity MIDI, wire EDM, 68FM-100 and DED.

Later:
- **The EOS and the Meltio cell** add two.
- **A 13-unit array** under 36 ft adds 26: a disconnect and a drive cabinet each.
- **The 14 dock contactor boxes** under the docks, in each Shuttle's side cavity, get a small 110.16(A) warning label.
  They are industrial control panels, and someone troubleshooting a contactor would open one live.

**The large UPSs:**
- **#318 has none.** The trays' units are 0.8-3 kVA plug-in UPSs, which take no arc-flash label (but see §5).
- **If the facility adds a central UPS** (`footprint.py`'s mechanical and electrical room lists one) **or the 30-60 kW
  generator** (`needs.md`), they get labels like any panel, and so does the generator's transfer switch.
- **A central UPS's lithium battery cabinet** is the one battery system here that could reach the fire code's
  energy-storage threshold (IFC §1207: 20 kWh of lithium-ion in the 2021 edition; not re-read for 2024).

## 5. Stored energy: the trays' UPSs and the lithium-ion batteries

### Every powered tray has two sources

The dock feeds the tray, and the tray's own UPS keeps its backed branch alive whenever the dock lets go
([`ups.md`](../notes/ups.md), [`coupling.md`](../notes/coupling.md)). The backed branch runs anything from cameras
alone (trays C, F, G and I) to 2.5 kVA of SEM and XRD (tray D). So:
- **A tray on Kardex's extraction table, or with its dock breaker locked off, still has live outlets.** That lasts
  minutes to hours: ups.md gives 19-360 min at the typical draw.
- **Lockout must deal with the UPS.** OSHA 1910.147(d)(5) requires stored energy to be "relieved, disconnected,
  restrained" once the isolating devices are locked, and 1910.333(b)(2) requires a qualified person to test that
  circuits are dead.

**Isolating a tray** (ours; a qualified person, [§8](#8-who-counts-as-a-qualified-person)):
1. The schedule parks the tray: nothing on its unbacked branch is working.
2. The tray goes to the extraction table. If the work is at the dock, the dock's breaker in LP-N is locked off as well.
3. Turn the UPS's output off from its display, then the UPS itself.
4. If the work is on the UPS or its wiring, disconnect its battery as Vertiv's manual describes.
5. Tag the UPS.
6. Test for absence of voltage at the tray's distribution box before touching anything.

**Labels on all 12 powered trays**, on the distribution box (back right corner) and on the tray's front, where
someone at the extraction table sees it: **TWO SOURCES: DOCK AND UPS. Outlets stay live when the tray is undocked.
UPS off and battery disconnected before work.** The backed outlets are marked UPS.

**The EPO and the UPSs.** An emergency power-off that trips the docks leaves every tray UPS running. Vertiv's GXT5
pages show a dry-contact terminal block and an Intellislot port, but we found no remote emergency power-off input for
these models; that's question 7. Without one, the network card can still shut each UPS down on command, but that is
not a hard-wired safety function.

### Lithium-ion batteries: where they charge, how they're stored

| Battery | Chemistry, energy | Where it charges | Where it's stored |
|---|---|---|---|
| Tray UPSs (12) | lithium iron phosphate (ups.md), a few hundred Wh each (ours; not on the product pages) | in place, on the dock, inside the Shuttles | in their units, about 10 years |
| MiR250 packs (2, and a third for floor cleaning) | Li-NMC, 47.7 V, 34.2 Ah, **1.63 kWh**, about 11 kg (`upkeep.MIR_KWH`, `waste.py`) | MiR Charge 48V, 48 V at up to 40 A, about 1.9 kW, three on the south row (`warehouse.CHARGERS`, `floor_cleaning.BAY`) | in the robots |
| Spent and damaged cells | mixed | none | the battery pail (waste.md), about 14 kg a year |

**What the fire code says** (Utah IFC 2024, [UpCodes](https://up.codes/viewer/utah/ifc-2024/chapter/3/general-requirements)):
- **§320, lithium battery storage.** Batteries installed in their equipment are exempt (320.1, exception 1), so the
  UPS and MiR batteries are out of it.
  - Spare and spent batteries are in. A permit is needed above **15 ft³** (320.2).
  - Up to 15 ft³ may be kept indoors in containers (320.4.1), which must be:
    - open-topped and noncombustible, or approved for battery collection;
    - no more than 7.5 ft³ each;
    - 3 ft from other groups (10 ft with combustibles between);
    - **5 ft from exits.**
- **§309, powered industrial trucks:**
  - chargers of an approved type, **combustible storage 3 ft from them**, no charging in areas open to the public
    (309.3);
  - ventilation (309.4);
  - **a 4-A:20-B:C extinguisher within 20 ft of the charger** (309.5).

  Whether a MiR250 counts as a powered industrial truck is the fire marshal's call (question 1). Applying §309
  anyway costs little.
- **OSHA 1910.178(g)(1):** charging in an area designated for it, as `floor_cleaning.md` already says.

**What the plan shows** (`out/electrical_plan.json`):
- **The chargers are outside every powder zone** (floor_cleaning.md) and off the main aisle.
- **Charger 1's 3 ft area takes in the fume hood and its shower** (§2), and charger 2's the 68SC-2. A machine isn't
  combustible storage, but the area is marked NO STORAGE all the same.
- **No ordinary extinguisher is within 20 ft.** The nearest of `safety_other.py`'s three B456 units is 8.8-9.1 m
  from the chargers' plates.
  - **The candidate.** A fourth B456 at x -2300, y -12150, south of the machining cell: 5.5-5.7 m from the chargers
    and 7.6 m from the nearest Class D unit in a straight line. It also covers the machining cell's IPA.
  - **Before it goes in.** It still has to pass `safety_other.abc_check`'s walking rules: 3 m from every Class D
    unit, and a Class D unit nearer by 3 m at every powder station. That is the combining step's job, with #452.
- **The battery pail.** waste.md puts it "by the MiR chargers". It moves to x -2300, y -7750:
  - **0.99 m from chargers 0 and 2,** past §309.3's 3 ft;
  - **in a pail listed for battery collection,** such as a CellSafe pail with CellBlockEX, $225
    ([Vesco](https://vescooil.com/products-services/environmental-services/battery-management-packaging-solutions),
    snippet);
  - **5 ft from any exit.**

**Fire guidance** (ours, from the sources given):
- **What a lithium-ion fire does.** It vents flammable gases and can re-ignite long after it seems out, so it needs
  cooling and watching afterwards ([USFA](https://www.usfa.fema.gov/a-z/lithium-ion-batteries/risks-and-response-strategies/)).
  Water-based agents did best in the FAA's tests
  ([TC-13/53](https://www.fire.tc.faa.gov/pdf/TC-13-53.pdf), snippet).
- **The Class D unit on each MiR250 is for metal powder** (safety.md), not for its own battery. Class D salt
  smothers, it doesn't cool.
- **Water is the agent for the battery and never for the powder.** The SDS and AA F-1 say no water on aluminium
  powder (`zoning-and-safety.md` §3). A MiR may be carrying jars, and the chargers stand 0.8 m from the aisle the
  units carry jars along and 2.6 m from the DED's powder zone. So for a MiR battery that smokes, swells, hisses or
  burns:
  1. stop the robot with its own E-stop if that can be done safely;
  2. clear the floor and pull the fire alarm;
  3. call 911 and tell the fire department there is aluminium powder nearby;
  4. let them decide on water.
- **For staff, small fires only.** An ABC unit is for small fires in what is burning around a battery, not for the
  pack.
- **The pre-plan with the fire department** that `zoning-and-safety.md` §3 already asks for should mark:
  - the chargers and the battery pail;
  - the twelve UPSs inside the Shuttles;
  - the powder zones, so the crews know where water can and can't go.
- **A damaged pack** (dropped, crushed, swollen, or hot without a reason) comes out of service. It goes on its own,
  in a bag or container, to the pail or to MiR's service, and is watched for a day before disposal.
- **Spare packs.** None are kept. If tool batteries or spares are ever kept, they go in a lithium-ion charging
  cabinet, such as Justrite's 231703 at $2,950-3,600
  ([Gempler's](https://gemplers.com/products/justrite-lithium-ion-battery-charging-cabinet), snippet). Or keep them
  in containers under §320.4.1.
- **A UPS fire inside a Shuttle can't be reached from the floor.** Kardex's in-unit detection and suppression is
  already an open question in safety.md. Lithium iron phosphate was ups.md's choice partly because heat wears it
  less.

## 6. Emergency power-off

**Not found to be required.**
- **NEC Article 645's** disconnecting means applies only to an information technology room built under that article.
- **Nothing else read** in the NEC, the IFC or OSHA asks for an EPO in a lab like this.
- **The Shuttles do need** a manual emergency shutdown, and automatic shutdown on sprinkler flow or fire detection
  (IFC §3209, facility README). That is a machine stop (Kardex's own, NFPA 79), not a power-off.

**Recommended anyway (ours):**
- **Two EPO stations, one at each exit** from the lab floor.
  - The plan draws stand-ins on posts at the aisle's ends, since the model has no walls or doors.
  - Each is yellow, turn-to-reset, 48 in up, under a hinged cover against bumps, with a sign. For example STI's
    SS2231PO-EN, $89.99 ([Webstaurant](https://www.webstaurantstore.com/safety-technology-international-stopper-station-yellow-emergency-power-off-turn-to-reset-push-button-switch-with-flush-mount-universal-stopper-cover-ss2231po-en/472SS2231POEN.html)).
- **Hard-wired** to shunt-trip mains on LP-N, LP-S and PP-4, which cut the docks, both Shuttles, every floor machine
  and the chargers.
  - Also to each tray UPS's remote-off input, if the model has one (question 7).
- **Left on:**
  - lighting and emergency lighting;
  - exhaust, make-up air and the fume hood;
  - the O₂ monitors and their alarms;
  - the fire alarm and the array's detection;
  - the network core and the stream cameras, so someone remote can see the room.

  These go on separate panels, the generator's where there is one, and not through the shunt trips.
- **The robots carry their own power.**
  - A MiR250 and its UR10e run on the MiR's battery, so the EPO doesn't stop them; their own E-stops and protective
    stops do.
  - The fleet manager can be told to stop all robots, but over the network that isn't a safety function. The
    facility rule is that safety functions stay local and hard-wired (`zoning-and-safety.md` §3).
- **Reset is local, by a person, once the cause is known.** No remote reset.
  - A tripped breaker is likewise not reclosed until someone has found why it tripped. OSHA 1910.334(b)(2) forbids
    repeated reclosing.

**Know which button does what.** There are four:
1. **E-stops** stop machine motion (each robot, cell and Shuttle).
2. **The EPO** cuts process power.
3. **The fire alarm** shuts the array down and starts its suppression.
4. **Lockout** is for maintenance, never for emergencies.

What each machine does when its power is cut mid-process (the rePowder mid-melt, a build in the MIDI, a Shuttle
mid-move, the glovebox's purge) decides whether it belongs on the EPO; that's question 4.

## 7. Extension cords and power strips

#318's own rule is "nothing on the floor": the arms ride MiR250s and every station has an overhead drop
(`services.py`'s cabling clip). The cord rule keeps it that way.

1. **No extension cord as permanent wiring.** IFC 603.6 and OSHA 1910.305(g)(1)(iv)(A) both forbid it. A machine
   that needs a receptacle gets one, in its junction box or the tray's distribution box.
2. **Nothing on the robots' floor.** No cord or power strip lies across the aisle, a dock, a lane or a pivot spot.
   The MiR250's scanners look about 0.2 m up, a cord is a trip hazard, and a robot runs over it.
3. **Extension cords for temporary jobs only,** for the length of the job. Each must be:
   - listed to UL 817, with a grounding conductor (IFC 603.6, 603.6.4);
   - rated at least for the appliance (603.6.2);
   - serving one appliance (603.6.1);
   - looked over before each use (OSHA 1910.334(a)(2));
   - on GFCI while work is under way (OSHA 1910.304(b)(3)(ii) for receptacles that aren't part of the permanent
     wiring).
4. **Power strips:**
   - UL 1363 relocatable power taps only, with their own breaker, plugged straight into a permanent receptacle
     (IFC 603.5.1-603.5.2);
   - never chained (603.5.2), and never through a wall, floor or door or under a mat (603.5.3);
   - only on light loads such as PCs, monitors, Pis and switches.

   **Never on a strip:** a heater, the furnace, the reflow oven, the Form Cure, a vacuum pump, a compressor, a chiller,
   a UPS, or anything over 12 A. Those get their own branch circuit, as `voltage.md` already asks.
5. **No power strips on the trays.** Everything plugs into the tray's distribution box or its UPS, so the tray stays
   within `voltage.md`'s leg limits, which were worked out machine by machine.
6. **The plug is the disconnect** for cord-and-plug machines, so it stays reachable.
7. **Damaged cords** come out of service. A walk-through each month checks for cords, strips and anything parked in a
   working space or a charging area.

## 8. Who counts as a qualified person

**Definitions:**
- **OSHA 1910.399:** a qualified person is "one who has received training in and has demonstrated skills and
  knowledge in the construction and operation of electric equipment and installations and the hazards involved".
- **NFPA 70E (2024) Article 100** says much the same.
- **Training.** OSHA 1910.332 asks for it for both qualified and unqualified persons. NFPA 70E Article 110 asks for
  retraining at least every 3 years, a yearly refresher in releasing someone from contact with live parts, and first
  aid and CPR kept current, checked every year.
- **Qualification is per task and per equipment,** and the employer designates it.

**Licensing in Utah:**
- **The maintenance exemption.** Utah exempts "owners and lessees of property and persons regularly employed for
  wages by owners or lessees of property or their agents for the purpose of maintaining the property", when doing
  work upon the property ([Utah Code 58-55-305(1)(j)](https://le.utah.gov/xcode/Title58/Chapter55/C58-55-S305_2025050720250507.html)).
  On its face, then, a lab's own employee may maintain its electrical equipment without a licence.
- **Installation is different.** New circuits, panels, receptacles, GFCI changes, hard-wired machine hook-ups and the
  EPO wiring are installation under the city's electrical permit, done by a licensed electrical contractor and
  inspected.
- **An exemption isn't qualification,** and a landlord's lease or BYU's own rules may be stricter.

| Tier | Who | May | May not |
|---|---|---|---|
| Unqualified (trained per 1910.332(b)(2)) | everyone on site, students, and **every remote user** | run equipment; plug and unplug cord-and-plug equipment by the plug; press an EPO or E-stop; report damage | open any panel or cover; reset a tripped breaker or an EPO; work on a tray's UPS. A remote user does no electrical work at all |
| Qualified, designated (NFPA 70E trained, plus training on this lab's equipment) | two or three lab staff | lock out machines, Shuttles and trays (§5); test for absence of voltage; reset a breaker once the cause is found; change a UPS battery; open a dock's contactor box once it is dead | energized work, except testing and troubleshooting under the employer's written procedure |
| Licensed electrical contractor | under permit | everything that is installation: panels, transformers, circuits, receptacles, GFCIs, EPO wiring, machine hook-ups | |
| Vendors' service | Kardex, MiR, Vertiv, AMAZEMET, Aconity, FANUC and the other makers | their own machines (the Shuttles' drives, the robots' batteries, the UPSs), under the lab's lockout rules | |

The tiers rest on four rules:
- **No energized work** beyond testing and troubleshooting. Anything more needs an energized electrical work permit
  (NFPA 70E 130.2).
- **Everyone who locks out uses their own lock,** and the written procedure is reviewed every year (OSHA
  1910.147(c)(6)).
- **Qualified persons' testers** have a proving unit, and are checked on a known live source before and after each test.
- **If BYU runs the lab,** its Risk Management and Safety program governs, as it did for CB 154
  (`zoning-and-safety.md` §2).

## 9. The list

Costs are equipment only unless stated. The panels, transformers and wiring themselves are part of the electrical
fit-out (`utilities.md` §4) and are not repeated here.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| Short-circuit, coordination and arc-flash study | required: NEC 110.16(A) warnings; NFPA 70E 130.5 risk assessment and 130.5(H) labels, the standard UOSH measures against | 1 | the lab's distribution, from the 480 V feeder down | $3,000-10,000 (ours, between [e-Hazard's](https://e-hazard.com/how-much-does-an-arc-flash-study-cost/) $3,000 and $70,000 examples) | reviewed at least every 5 years and after any change (70E) |
| Arc-flash labels, 4 x 6 in | required (same) | 16; 18 with the EOS and the Meltio cell; +26 with a 13-unit array | §4's list | $2.76-3.15 each in packs of 5 ([Zoro, Brady 121104](https://zoro.com/brady-label-vinyl-4inhx6inw-danger-pk5-121104/i/G9387287)) | replaced with each study update |
| Warning labels on the dock contactor boxes | required where serviced energized: NEC 110.16(A) | 14 | under each dock | about $3 each (same) | none |
| The electrical bay: rack N's bays 5-6 out, the panels and transformers there | recommended (ours) | 1 | x -28 to 5458, north wall | part of the fit-out | none |
| Working-space floor marking, KEEP CLEAR 36/42 IN | the clear space is required (NEC 110.26(B), OSHA 1910.303(g)(1)(ii), IFC 603.4); the marking is recommended | 7 | T1, LP-N, LP-S, T2, PP-4, DS-1, DS-2 (TSV) | $63-150 a kit ([Webstaurant](https://www.webstaurantstore.com/superior-mark-24-x-36-white-red-rubber-do-not-block-electrical-panel-safety-floor-sign-kit/466IN40929.html), [Staples stencil](https://staples.com/accuform-floor-stencil-electrical-panel-keep-36-in-clear-at-all-times-44-x40-plastic-pms309/product_1192354)) | the monthly walk-through; re-tape yearly |
| The same areas as forbidden zones in the MiR map | recommended (ours) | 7 | MiR fleet map | none | re-checked after map edits |
| Shuttle disconnect handles down to about 1.5 m | required at 2.0 m or less unless NEC 404.8(A) exception 2 is used; 1.5 m recommended for lockout | 2 (13 with an array) | each Shuttle's back | part of the fit-out | none |
| GFCI receptacles, 20 A, self-test | required within 6 ft of the showers if the inspector reads them as wet locations (NEC 210.8(B)); recommended at the chiller and the EDM | 5 boxes, about 10 receptacles | chargers', hood's and EDM's boxes, the plant box, the ICP-MS station | $22-42 each ([Leviton GFNT2](https://store.leviton.com/products/20-amp-125-volt-receptacle-20-amp-feed-through-self-test-smartlockpro-slim-gfci-gfnt2-pw)), plus the electrician | test monthly |
| GFCI branch breakers on tray F | recommended (wet process) | 2 | tray F's distribution box | $90-390 for a 30 A 2-pole ([Square D QO230GFI](https://www.supplyhouse.com/Square-D-QO230GFI-QO-Quik-Gard-2-Pole-Ground-Fault-Protection-Miniature-Circuit-Breaker-120-240V-30A-10kA)), smaller for 1-pole | test monthly |
| Special-purpose GFCI (UL 943C) on a 400 V wet load | recommended only if people handle the rePowder's chiller wet | 0-1 | PP-4's chiller circuit | about $4,100 ([Littelfuse SB6100-200-0](https://ichome.com/product-detail/littelfuse/sb6100-200-0), snippet) | test monthly |
| Splash shield, or a new spot for charger 1 | recommended (found on the plan) | 1 | between the hood's shower and charger 1 | about $200-500 (ours) | none |
| TWO SOURCES labels on the trays | recommended (OSHA 1910.147(d)(5): stored energy) | 12 trays, 2 each | distribution box and front | about $5 each (ours) | none |
| Lockout devices: breaker lockouts, plug lockouts, personal locks, tags | required (OSHA 1910.147) | 1 kit, plus lockouts for every panel | the electrical bay | $65-116 a kit ([Brady 153669/153670](https://www.bradyid.com/lockout-tagout/kits/electrical-lockout-tagout-kit-nylon-safety-lockout-padlocks-in-toolbox-pid-153670)) | procedure reviewed yearly (1910.147(c)(6)) |
| EPO stations, shunt-trip mains, UPS remote-off wiring | recommended (no code found requires it) | 2 stations, 3 shunt trips | the exits (stand-ins at the aisle's ends) | $89.99 a station ([STI SS2231PO-EN](https://www.webstaurantstore.com/safety-technology-international-stopper-station-yellow-emergency-power-off-turn-to-reset-push-button-switch-with-flush-mount-universal-stopper-cover-ss2231po-en/472SS2231POEN.html)); shunt trips and wiring about $2,000-6,000 (ours) | tested once a year, in a planned shutdown |
| Charging-area marking, 3 ft, NO STORAGE | IFC 309.3 if MiRs count as industrial trucks; recommended anyway | 3 | round each charger (TSV) | about $30 of tape (ours) | the monthly walk-through |
| ABC extinguisher within 20 ft of the chargers | IFC 309.5 (same condition) | 1 | candidate x -2300, y -12150, checked by the combining step | $92.99 (B456, as `safety_other.py`) | monthly check, yearly service (NFPA 10) |
| Battery pail, listed for battery collection | IFC 320.4.1 for spent batteries under 15 ft³; 3 ft from the chargers by IFC 309.3 | 1 | x -2300, y -7750 | $225 ([Vesco CellSafe](https://vescooil.com/products-services/environmental-services/battery-management-packaging-solutions), snippet) | emptied as universal waste (waste.md) |
| Lithium-ion charging cabinet | recommended only if spare or tool batteries are kept | 0-1 | away from the powder zones | $2,950-3,600 ([Justrite 231703](https://gemplers.com/products/justrite-lithium-ion-battery-charging-cabinet)) | none |
| NFPA 70E training for qualified persons | required (OSHA 1910.332; 70E Article 110) | 2-3 people | | $40-295 a seat online ([OSHAcampus](https://www.360training.com/osha-campus/NFPA-70E), [Brainfiller](https://brainfiller.com/classes/2024-nfpa-70e-changes-refresher-training-qualified-worker/)), plus on-the-job training | retrain at least every 3 years; contact release and first aid yearly |
| Electrical safety training for everyone else | required (OSHA 1910.332(b)(2)) | all staff and remote users | | in-house (ours) | yearly |
| The cord and power-strip rule, posted | IFC 603.5-603.6; OSHA 1910.305(g), 1910.334(a)(2) | 1 | posted at the entrances | none | the monthly walk-through |

**Total:** about **$8,000-27,000** on top of the electrical fit-out, most of it the study, the EPO wiring and the
electrician's time on the GFCIs. The optional special-purpose GFCI and battery cabinet would take it to about
$35,000.

## 10. Questions for a safety professional or the fire marshal

1. **Does a MiR250 count as a powered industrial truck** under IFC §309, so that its charging area needs §309's
   ventilation, clearance and extinguisher?
2. **Is the floor round an emergency shower an indoor wet location** under NEC 210.8(B), and is an eyewash bowl a
   sink? That decides whether its 6 ft is GFCI territory. Which do you prefer: a splash shield between the hood's
   shower and charger 1, or moving one of them?
3. **A lithium-ion fire next to aluminium powder.** What should the pre-plan say about water: for the MiR chargers,
   for a MiR carrying jars, and for the UPSs inside the Shuttles?
4. **Which loads should the EPO cut?** The rePowder mid-melt, a build in the MIDI, a Shuttle mid-move and the
   glovebox's purge each react differently to losing power. Should the EPO also close the argon supply?
5. **Is the electrical bay acceptable** where it is, in the same room as the powder stations, if the dust hazard
   analysis confirms it is unclassified? Or must the transformers and panels be in a separate room?
6. **Who does the arc-flash study and owns its labels**, us or the landlord, and does our feeder change the
   landlord's 110.16(B) and 110.24 labels?
7. **For Vertiv:** do the GXT5LI and PSI5 lithium units accept a hard-wired remote emergency power-off, and does a
   GFCI downstream of a GXT5's output still trip while it runs on battery?
8. **For Kardex:** where are the drive cabinet and main switch on a 9.15 m Shuttle, and can the drive be serviced
   from inside the unit, or only from a lift?

## How the plan and its checks were made

- **The floor** is #318's committed plan data: `out/tray_plan.json` (machines, docks with their poses and pivot
  spots, the aisle), `out/safety.json` and `out/safety_other.json` (the safety assets' solids), and
  `out/floor_cleaning.json` (the powder zones).
  - **Racks:** from `warehouse.RACKS`.
  - **Chargers and the MiR250s on them:** from `warehouse.CHARGERS`, `warehouse.charger_pose` and
    `floor_cleaning.BAY`.
  - **The shower's spray square:** 32 in round a head 24 in from its pipe, as in `safety_other.py`.
- **Each MiR250** is drawn 800 x 580 mm. For the working-space check it is grown by its Class D unit's 208 mm on
  both sides, which is conservative. The shower's distance is to the charging robot's body, since its unit rides on
  the far side. Pivot spots are circles of 499 mm.
- **The working spaces** are NEC 110.26's depth for the voltage to ground, at Condition 2 (42 in) for anything over
  150 V. Their width is the equipment's or 30 in, centred on the equipment. They were checked by rectangle overlap.
- **Not checked:**
  - walking distances (`safety_other.abc_check` needs #318's 3-D stack);
  - the arms' reach into the bay. The arms ride the MiRs, which never go behind the Shuttles.
  - nothing was rendered in 3-D.
- **Re-run it with:**

  ```
  python3 vertical-lab/safety/electrical_plan.py
  google-chrome --headless=new --hide-scrollbars --window-size=1710,2058 \
      --screenshot=vertical-lab/safety/out/electrical_plan.png file://$PWD/vertical-lab/safety/out/electrical_plan.svg
  ```
