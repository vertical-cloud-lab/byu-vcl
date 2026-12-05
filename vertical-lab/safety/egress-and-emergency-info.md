# Egress, emergency lighting and emergency information for the vertical lab (#467)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

*If we were to build the lab in the [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303) visualizations*
([PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318)), how do people get out, how do they see their way,
what is posted at the doors, and what do the robots and the remote operators do when the fire alarm sounds? Asked on
[#467](https://github.com/vertical-cloud-lab/byu-vcl/issues/467).

- **Scope.** Exits and travel distance, emergency lighting and exit signs, pull stations, robots and the VLMs on an
  alarm, evacuation maps, door cards, the assembly point, an emergency phone, and what remote operators do. This is
  one of a set of issues to be combined later. The neighbours are:
  - extinguishers, eyewash, showers, PPE and gowning: [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452);
  - working at height: [#456](https://github.com/vertical-cloud-lab/byu-vcl/issues/456);
  - fire blankets and hot work: [#463](https://github.com/vertical-cloud-lab/byu-vcl/issues/463);
  - hydrogen detection: [#464](https://github.com/vertical-cloud-lab/byu-vcl/issues/464);
  - electrical safety, including panel clearance: [#466](https://github.com/vertical-cloud-lab/byu-vcl/issues/466);
  - visitors and a viewing route: [#468](https://github.com/vertical-cloud-lab/byu-vcl/issues/468).

  Lone-worker monitoring was left out on purpose.
- **Placements** are in [`placements/egress-and-emergency-info.tsv`](placements/egress-and-emergency-info.tsv), not in
  `props.py`. The combining step adds the props.
- **The building**, from PR #344's folder:
  - about 36 ft clear (the Newmark feedback on #343), with the Shuttles at the model's 9.15 m, about 30 ft
    ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m. The 10.5 m units of the
    [height table](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/sites.md#height-is-a-variable-not-a-cut-off)
    are PR #344's 13-unit array at its own height. *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles
    under a 36 ft (10.97 m) clear roof:* "34 ft" became "30 ft" here and in two places below; nothing else moved;
  - 3,000, 6,000 or 10,000 ft², the three buildings in
    [`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)
    (74 × 41, 100 × 60 and 125 × 80 ft).
- **How this was made.** Read on 2026-12-01 from public pages. **Nobody was contacted and nothing was ordered.**
  - Labels as in PR #344: *published* (read on the source), *snippet* (seen only in a search result), *ours* (our
    estimate or proposal).
  - Code sections are the 2024 IBC and IFC, which Utah enforces from 2026-07-01
    ([facility README](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/README.md#codes-that-decide-the-building)).
    Where a section was read only in another state's adoption, it says so.
  - This is planning research, not legal or engineering advice. The fire marshal, the building official and a
    fire-protection engineer settle every point for a real building.

## Short answer

- **Nothing places an exit yet.**
  - **#318's scene has no building:** no walls, doors or exits. Pallet racking on three sides implies a room, and
    "where the stations stand there are no walls" ([`notes/safety.md`](../notes/safety.md)).
  - **PR #344 sizes doors for freight only:** a 9 × 10 ft dock door and a 12 ft grade-level door. Roll-up doors don't
    count as exits.
  - **So this page proposes two exits,** one at each end of the main aisle ([§2](#2-exits-and-travel-distance)), and
    sets the rules the floor plan must keep.
- **Travel distance isn't what binds in buildings this small.**
  - **The limits:** 250 ft for F-1, 300 ft for B, sprinklered.
  - **Our distances:** the farthest point is about 75 ft in a straight line from the nearer of two end exits, even
    in the 10,000 ft² building.
  - **What does bind:**
    - two side-hinged personnel exits in the 6,000 and 10,000 ft² buildings (about 60 and 100 occupants by the code's
      arithmetic);
    - an H powder room's 25 ft common path, which a 1,008 ft² room can't meet with one door;
    - keeping robots and trays out of the exit routes.
- **Emergency lighting and exit signs** are required wherever two exits are:
  - 90 minutes, an average of 1 fc at the floor (IBC §1008.3, §1013);
  - under a 36 ft roof, battery drivers go in about a third of the high-bay fixtures, since wall units don't reach;
  - the fire alarm should switch every light on, because the lab runs dark 16 hours a day.
- **Pull stations are probably not required.**
  - **No manual system** for a one-story F-1 or B under 500 occupants (IFC §907.2.2, §907.2.4).
  - **2024 IFC §907.2.5** covers H-5 only, not an H-2 or H-3 powder room.
  - **The exception:** a hazardous-materials storage room over the limits needs an emergency alarm at its doors
    (IFC §5004.9).
  - **We'd put one inside every exit anyway:** a single pull is how the one person on shift puts the whole lab into
    its safe state on the way out.
- **Robots and the VLMs on alarm.**
  - **No parking in exit routes:** robots never park, wait or charge there (OSHA 1910.37(a)(3)).
  - **The trigger:** a fire-alarm relay starts MiR Fleet's evacuation zones. Every robot in an exit route drives to
    its charger or a dock band, then stops.
  - **Each Shuttle** puts its tray away and closes its shutter.
  - **Nothing restarts** without a person on site.
- **At the doors:**
  - an evacuation map at every door;
  - a door card at every entrance (hazards, NFPA 704 with W, what each alarm sounds like, contacts by role);
  - an assembly point at least 100 ft out;
  - a key box and a pre-plan for the fire department.
- **Phone and remote operators.**
  - **Phone:** a wired phone at the main entrance that dials 911 directly and works in a power cut.
  - **A remote operator who sees an alarm** touches nothing, looks at the cameras, and calls the lab's local dispatch
    centre: 911 from another city reaches their own. Then they call the on-call person.
  - **#318 has neither piece yet:** nobody on call and no camera that sees a door. Both need fixing
    ([§8](#8-when-an-alarm-trips-what-remote-operators-do)).
- **Cost (*ours*, from the [table](#10-the-table)):**
  - about **$6,000-9,000** in devices, signs, cameras and a UPS at 3,000 ft², **$9,000-17,000** at 10,000 ft²;
  - plus the fire-alarm work, which vendor guides put at **$1-7/ft²** ($3,000-70,000 across the three buildings);
  - recurring: about **$50-150 a month** for monitoring and a phone line, and an hour or two a month of testing;
  - plus an **on-call rota**, the real recurring cost.

## 1. What's already settled, and what isn't

| Settled | Where |
|---|---|
| 2024 IBC and IFC with Utah amendments, 2023 NEC, from 2026-07-01. The occupancy is F-1/S-1 with control areas, or a Group H powder room above the quantity limits | [facility README](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/README.md#codes-that-decide-the-building); [`zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what) |
| A new warehouse shell comes with sprinklers, a fire alarm and exits. Small buildings may have no sprinklers: the IBC wants them in an F-1 fire area only over 12,000 ft² | [`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#3-safety-systems-wed-build-in); [`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md#what-changes-when-the-building-is-small) |
| **Running it remotely:** safety functions stay local and hard-wired. A remote user can't override a stop or restart after an alarm. Alarms go to people on call and the dashboard. Cameras let someone look before anyone walks in. Every alarm drives a safe state: stop atomizing, close the gas valves, park the robots, keep the exhaust running. Someone is reachable round the clock, and there is a key box for the fire department | [`zoning-and-safety.md`, "Running it remotely"](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely) |
| A fire alarm monitored round the clock, reporting to the dashboard too. The array gets its own gas suppression with a pre-discharge alarm and aspirating smoke detection. Automated storage shuts down on fire detection or sprinkler flow, and has a manual emergency stop (IFC §3209) | [`zoning-and-safety.md`, "Fire"](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#fire-the-building-and-the-array) |
| NFPA 704 signs at the powder room, with W (IFC §5003.5). A pre-plan with the fire department, since outside firefighters "cannot be expected to be trained" for metal-dust fires (AA F-1) | [`zoning-and-safety.md`, "Metal powder"](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion) |
| One emergency-stop network across the floor, a risk assessment for every cell, speed and separation rules for the mobile robots | [`zoning-and-safety.md`, "Robots"](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#robots-and-machines) |
| A generator of about 30-60 kW for the H room's exhaust, the alarms, the network and parking the robots | [`needs.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#2-electricity) |
| **Aisle rules:** a 3.0 m main aisle (MiR's figure for two MiR250s passing), a 1,450 mm corridor for one, 864 mm clear in front of a Shuttle | [`needs.md` §6](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#6-floor-area); [`notes/warehouse.md`](../notes/warehouse.md) |
| **People:** one person on the weekday day shift, 08:00-16:00. Otherwise "the room dims... The lab keeps running". Unit 3 cleans the floor at 01:00 with nobody in | [`notes/upkeep.md`](../notes/upkeep.md); [`notes/timelapse.md`](../notes/timelapse.md); [`notes/floor_cleaning.md`](../notes/floor_cleaning.md) |
| **Signals that already exist:** the O2 monitors' 90 dB horn and strobe, with "IF THE ALARM SOUNDS LEAVE THE AREA" | [`notes/safety.md`](../notes/safety.md) |

**Not settled anywhere in #318 or #344** (checked across the vertical-lab README and every note):
- exits, doors, exit routes and their widths;
- emergency lighting and exit signs; #318's 20 high-bay lights at 10.2 m are ordinary lighting;
- a fire alarm interface, and what any robot, VLM, atomizer or laser does on an alarm;
- evacuation maps, door cards, an assembly point and an emergency phone.

Two things in #318 work against this topic:
- **"A fault that needs a hand waits for the next shift, since nobody is on call"** ([`notes/upkeep.md`](../notes/upkeep.md)).
  That's fine for repairs, not for a fire alarm.
- **The cameras watch trays and bays only.** They are placed to avoid people and faces
  ([`notes/services.md`](../notes/services.md), [`notes/security_cameras.md`](../notes/security_cameras.md)), so
  nothing sees a door or the floor.

## 2. Exits and travel distance

### The scene's coordinates, and where we'd put the exits

#318's scene works in millimetres:
- **Axes:** z up from the floor. The origin is the centre of Shuttle 1's footprint. +x runs east along the main
  aisle, and +y is north ([`vlm.py`](../vlm.py), [`warehouse.py`](../warehouse.py)).
- **The implied walls** are the backs of the racking: x = -12,900 (rack W), x = +12,900 (rack E) and y = 3,867
  (rack N). The south is open; the floor analyses stop at y = -12,800.
- **The main aisle** is x -10,200 to 10,200, y -5,400 to -2,400.

**We'd put the two exits at the aisle's ends** (*ours*):
- **The doors:** a 36 in personnel door in each end wall, centred at (-12,900, -4,300) and (12,900, -4,300), inside
  the aisle's width.
  - Each takes out one bay of the side racking, the second from the south (clear between uprights at y -6,381 to
    -3,714).
  - The aisle runs on 2.7 m to each door.
- **Why there:**
  - The aisle is the floor's only straight, unobstructed 3 m path, and it already runs nearly wall to wall.
  - The doors are visible from the whole aisle.
  - They are 25.8 m (85 ft) apart, well over the code's minimum separation.
  - Each lands beside one of the ABC extinguishers #318 already hangs on those rack uprights
    ([`safety_other.py`](../safety_other.py)): the west one 0.1 m north of its door, the east one 1.7 m south.
- **The west door** is also the main entrance, near the glovebox's ports, where people work.
- **Both doors and their fittings** are in the placements file. The same pattern fits each of `small_footprint.py`'s
  buildings: the doors on its plans are the freight doors, and the personnel exits go at the aisle's ends.

### How many exits, and how far apart

The code counts occupants by area, not by who's on shift: 100 ft² each for industrial areas, 150 ft² for business
(IBC Table 1004.5). One exit is allowed on a first story with at most 49 occupants and at most 75 ft of travel (100 ft
sprinklered) (IBC Table 1006.3.4(2)). Two exits must be at least half the floor's diagonal apart, or a third if
sprinklered (IBC §1007.1.1).

| Building (*ours*, from `small-high-bay.md`) | Occupants (industrial / business) | Exits | Minimum separation (unsprinklered / sprinklered) | Farthest point from the nearer of two end exits |
|---|---|---|---|---|
| 3,000 ft², 74 × 41 ft | 31 / 21 | one is allowed if every point is within 75-100 ft of it; **two, recommended** | 42 / 28 ft | about 42 ft |
| 6,000 ft², 100 × 60 ft | 60 / 40 | **two** | 58 / 39 ft | about 58 ft |
| 10,000 ft², 125 × 80 ft | 100 / 67 | **two** (a third, by the control room, is worth having) | 74 / 49 ft | about 74 ft |

The last column is a straight line. Walking round machines might double it, and that is still inside every limit.

**Exit access travel distance** (IBC Table 1017.2, as Washington's
[WAC 51-54A-1017](https://lawfilesext.leg.wa.gov/Law/WACArchive/2024/htm/WAC%20%2051%20-%2054A%20CHAPTER/WAC%20%2051%20-%2054A-1017.htm)
prints it):

| Occupancy | Unsprinklered | Sprinklered |
|---|---|---|
| F-1, S-1 | 200 ft | 250 ft |
| B | 200 ft | 300 ft |
| H-2 | not permitted | 100 ft |
| H-3 | not permitted | 150 ft |

**What does bind:**
- **Exits are doors people open.** Egress doors must be side-hinged swinging, pivoted or balanced (IBC §1010.1.2,
  [UpCodes](https://up.codes/viewer/utah/ibc-2024/chapter/10/means-of-egress)), so the dock door and the 12 ft
  grade-level door don't count.
  - Each exit is a 36 in personnel door, which gives the code's 32 in clear width.
  - It opens from inside without a key or special knowledge, even with badge readers fitted (#468).
- **Routes don't pass through the powder room,** a storage room or receiving. The IBC doesn't let egress pass
  through a Group H room or a storage room (§1016.2).
- **Aisle widths:** 36 in where fewer than 50 people use an aisle, 44 in otherwise (IBC §1018, by way of the corridor
  widths). OSHA's floor is 28 in (1910.36(g)(2)). The scene has three tight spots:
  - **The corridor behind the north row is 1.04-1.10 m (41-43 in).** That's where the plant (N₂ generator,
    compressor, chiller) at y 1,760 and the Shuttles' 208 V disconnects at y 1,702 stand out from the 1.24 m gap
    between the Shuttles and rack N. Fine at 36 in, short of 44 in.
  - **East of the packaging station,** the 739 mm (29 in) to rack E is too narrow to be an exit route, and so is the
    820 mm (32 in) gap between the MIDI and the packaging station. People behind the north row go west, past the
    glovebox, to the open west floor.
  - **The Meltio cell stands 54 mm from rack E.** People in the south-east go round its west side.
- **Common path, where a space has one way out:**
  - 75 ft for F, unsprinklered (100 ft sprinklered); 100 ft for B with up to 30 occupants;
    25 ft and at most 3 occupants for an H-1, H-2 or H-3 room (IBC Table 1006.2.1).
  - The north corridor is about 19 m (62 ft) from its east end to the open west end: inside 75 ft.

### The powder room, if it's an H room

If the powder room goes over the quantity limits and becomes H-2 or H-3 ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)):
- **The 25 ft common path decides its doors.**
  - **The 6,000 ft² building's 440 ft² room** can keep every point within 25 ft of one door if it is long and
    shallow, about 30 × 15 ft with the door in the middle of the long wall: 21 ft to the far corners.
  - **The 10,000 ft² building's 1,008 ft² room can't.** No rectangle that size gets its far corners within 25 ft of a
    single door in its wall: the best is about 32 ft. So it needs **two exit access doors**, or a smaller room.
  - **These are straight lines,** and a walk round benches is longer.
- **Its doors swing out** (IBC §1010.1.2.1 requires it for Group H). Any latch must be panic hardware (§1010.2.9).
- **An emergency alarm outside each door** (IFC §5004.9; [§5](#5-fire-alarm-pull-stations-and-notification)).
- **Its doors open onto a route that leads straight to an exit,** not into an exit's keep-clear zone.

## 3. Keeping exit routes clear of robots and trays

**The rule:** "Exit routes must be free and unobstructed. No materials or equipment may be placed, either
permanently or temporarily, within the exit route" (OSHA
[1910.37(a)(3)](https://www.law.cornell.edu/cfr/text/29/1910.37), which Utah's UOSH adopts by reference). The line of
sight to exit signs must stay clear ((b)(4)).

**#318's aisle is both the robots' lane and the walkway** ([`colour_coding.py`](../colour_coding.py)), so it is also
the main exit route. Sharing is unavoidable in a two-row plan. These rules make it work (*ours*):

1. **Robots pass through exit routes but never stop in them.**
   - No dock, charger, waypoint, queue or parking spot in the aisle (y -5,400 to -2,400), its extensions to the
     doors, or a door's keep-clear zone.
   - The docks and chargers already sit in 0.84 m taped bands beside the aisle, so "a docked unit blocks nothing"
     ([`notes/warehouse.md`](../notes/warehouse.md)).
   - **Two spots break this today:** the atomizer's waiting position B_HOME (-5,275, -2,450) "in the aisle", and work
     spots on the rePowder's floor plates that reach into it ([`alloy_atomize.py`](../alloy_atomize.py),
     [`atom_base.py`](../atom_base.py)). Short work there is traffic. Waiting there is not.
2. **A keep-clear zone inside each exit:** about 1.5 × 1.5 m, from the rack upright beside the door's hinge side to
   450 mm past its latch side, hatched on the floor. It goes into the MiR map as a forbidden zone, so no route crosses it. MiR's manuals say such zones
   are **not safety-rated**
   ([MiR](https://mirsupport.netlify.app/manuals/mir1200_pallet_jack/manual/safety/general_safety_precautions)), so
   the floor marking and the route design carry the rule, and the robots' own scanners protect people.
3. **The 3.0 m aisle is the real safeguard.** A MiR250 is 580 mm wide, 780 mm with its Class D extinguisher
   ([`props.py`](../props.py), [`notes/safety.md`](../notes/safety.md)). One stopped in the aisle, by fault, E-stop
   or lost localization (36 a year in [`notes/upkeep.md`](../notes/upkeep.md)'s model), still leaves 2.2 m: twice
   the 44 in an exit route needs. **Don't let a later layout narrow the aisle below about 2 m** (*ours*: 44 in, plus
   a stopped robot).
4. **Trays and lift tables stay out of the aisle.**
   - The floor in front of each Shuttle's opening is kept clear for Kardex's extraction table (at least 864 mm). The
     scene keeps y -2,762 to -1,562 clear, which reaches 362 mm into the aisle. The table comes out only for service.
   - The scissor lift table that loads trays ([`needs.md` §8](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#8-floor-weight-doors-and-logistics))
     is out only while a person is there, and goes back to its spot after.

### On a fire alarm: the robots

- **The trigger.** A relay on the fire-alarm panel gives MiR Fleet a dry contact. Fleet then runs its **evacuation
  zones**: "By adding evacuation zones and positions to a map you can clear an area of robots from the MiR Fleet
  interface. Evacuation zones may be used in connection with for example, fire alarms" (*published*:
  [MiR Fleet PC, Getting started, v1.2, 2020, §4.11](https://download.astor.com.pl/dokumentacja/Mobile%20Industrial%20Robots/Oprogramowanie/MiR%20Fleet/Podr%C4%99czniki/mir-fleet-pc-getting-started-12-en.pdf)).
  - MiR's how-to on wiring a fire alarm in is on its distributor site, which isn't public.
  - A MiR dealer sells a module with a 12/24 V input that "instantly triggers MiR Fleet evacuations upon receiving a
    fire alarm signal" (*published*,
    [MiRGo listing](https://mobile-industrial-robots.com/products/mir-go/ai-automation-ai-smart-fire-alarm-module);
    MiR disclaims dealers' products).
  - **Ask MiR or the integrator** whether today's Fleet still has evacuation zones and a fire-alarm input.
- **The zones** (*ours*): the main aisle, its extensions to both doors, the door keep-clear zones, and the
  machining-cell lane where it crosses the walk from the south-west to the aisle.
- **What the robots do** (*ours*):
  - Each robot in a zone drives at reduced speed to its **evacuation position**, then stops and stays.
    - The positions are its own charger: the rest poses at (-1,500, -5,818), (-300, -5,818) and (-3,100, -5,818).
    - Or the nearest free dock in a dock band, if that is closer.
  - The arm goes to its stowed pose, and anything the robot carries stays on it.
  - Robots outside the zones stop where they are.
  - No position is in an exit route, and none is near a door: robots never drive towards the exits, where people
    and firefighters will be.
- **A robot that can't move** (E-stopped, faulted, flat battery) stays put. The aisle's width is why that's
  acceptable.
  - The door card says how to stop one: the red button on its top, at (310, -230) on the robot, 0.8 m up.
  - MiR's manual says how to push one by hand, which goes in the training.
- **The Fleet server and the wireless network go on a UPS,** or a power cut during an alarm leaves the robots
  without the command.
- **No restart from afar.** Fleet's evacuation is ended by a person on site, after the fire department releases the
  building ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely)).
- **The arms in fixed cells** (the machining cell, the Meltio cell) stop.

### On a fire alarm: the VLM openings

What #318 draws:
- **The opening:** each Shuttle has one, 2,500 mm wide and 996 mm tall over an 833 mm table (z 833-1,829), facing
  the aisle ([README](../README.md)).
- **The shutter:** Kardex's powered safety shutter is at the **back** of the bay, between the tray and the shaft. It
  "opens to let it through and closes behind it" whenever the extractor moves.
- **Nothing closes the front of the bay,** so a presented tray sits open to the room.
- **Kardex** says every Shuttle's shutter "closes during tray movement and opens only when a tray is safely
  positioned for access" (*published*, [Kardex](https://www.kardex.com/en-us/blog/vertical-lift-module-safety)). It
  publishes nothing on a fire-alarm input.

**On an alarm** (*ours*):
1. **Finish or stop the current move safely.**
2. **Put a presented tray away and close the shutter,** if the opening is clear of people. Never move a tray towards
   someone leaning in under the header, which people do at head height.
   - That means the light curtain #318's upkeep model assumes. Kardex hasn't confirmed one; see
     [`notes/security_cameras.md`](../notes/security_cameras.md).
3. **Hold:** no new moves until a person resets it on site.

Why put the tray away:
- **The column's gas suppression needs it.** It floods the units on a fire
  ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen)),
  and needs a closed shaft to hold its concentration.
- **A tray of powder jars, or tray F's 650 °C furnace, shouldn't sit open to a burning room.**
- **The floor in front of the opening is then clear.**

IFC §3209 already asks for automatic shutdown of automated storage on fire detection or sprinkler flow, so this is
the same input, with "store and close" added. If the alarm comes from the column's own aspirating detector, whether
to move a tray at all is Kardex's and Fike's call. Ask them both, along with what the shutter and the extractor do
when power fails.

### The cause-and-effect list

| Input | What happens |
|---|---|
| **Fire alarm** (any pull station, smoke or heat detector, sprinkler waterflow) | <ul><li>Horns and strobes everywhere.</li><li>Every light on.</li><li>MiR Fleet evacuation.</li><li>The Shuttles store and close.</li><li>Atomizing stops and the gas valves close, while the exhaust keeps running ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely)).</li><li>Electrically locked doors release.</li><li>The supervising station is signalled.</li><li>The dashboard and the on-call phone are told.</li></ul> |
| **O2 monitor** (19.5 %, 18 %) | <ul><li>Its own horn and strobe ([`notes/safety.md`](../notes/safety.md)).</li><li>People leave that area.</li><li>The exhaust goes up.</li><li>The dashboard and the on-call phone are told.</li><li>Not a building evacuation, and not a robot evacuation.</li></ul> |
| **The array's pre-discharge alarm** | People leave the array area at once. It is part of the suppression system's own design. |
| **Power failure** | <ul><li>The battery emergency lights come on.</li><li>The network, the Fleet server, the exit cameras and the phone stay up on the UPS.</li><li>The trays' own UPSs shut their PCs down ([`notes/ups.md`](../notes/ups.md)).</li></ul> |

- **The relays are hard-wired** from the fire-alarm panel to each machine's own controller, not routed through the
  cloud.
- **NFPA 72's chapter on emergency control functions** (Chapter 21) governs them, including keeping each relay
  within about 3 ft of what it controls. A fire-alarm designer lays them out.
- **The dashboard and pager feed** is a second path, never the only one.

## 4. Emergency lighting and exit signs

### What the code asks

- **Under normal power,** the way out is lit to at least 1 fc (11 lux) at the floor whenever the space is occupied
  (IBC §1008.2).
- **Under emergency power** (IBC §1008.3, as Utah's 2024 code reads on
  [UpCodes](https://up.codes/viewer/utah/ibc-2024/chapter/10/means-of-egress)):
  - **Where:** wherever two or more exits are required, in the aisles, corridors and exterior landings, and in the
    electrical, generator and fire-pump rooms;
  - **for 90 minutes,** at an initial average of 1 fc and a minimum of 0.1 fc at the floor, with a maximum-to-minimum
    ratio of 40:1;
  - **by the end,** it may fall to 0.6 fc average and 0.06 fc minimum.
- **Exit signs** (IBC §1013):
  - **Where:** at every exit and exit access door wherever two exits are required, with directional signs wherever
    the exit isn't in plain view;
  - **how far:** no point more than 100 ft, or the sign's listed viewing distance, from a visible sign;
  - **power:** lit at all times, with 90 minutes of battery or emergency power; signs are UL 924 listed.
- **OSHA** ([1910.37(b)](https://www.law.cornell.edu/cfr/text/29/1910.37)) asks for:
  - exit routes lit well enough to see;
  - "EXIT" in letters at least 6 in high;
  - a clear line of sight to every sign;
  - "Not an Exit" on any door that could be mistaken for one.
- **Testing:** a 30-second test every month and a 90-minute test every year, with written records (NFPA 101 §7.9.3, as
  state fire marshals summarise it, e.g. [Kansas](https://firemarshal.ks.gov/DocumentCenter/View/1517/Emergency-Lighting)).
  Self-testing units run the monthly test themselves.

### What it means here

- **Dark by default.** The lab is unoccupied 16 hours a weekday and all weekend
  ([`notes/timelapse.md`](../notes/timelapse.md)).
  - **Emergency lighting covers a power failure, not lights that are switched off.** So the normal lighting goes on
    occupancy sensors that light the way out as soon as anyone comes in.
  - **A fire-alarm relay switches every light on,** so a person who comes in at night, or a firefighter, finds a lit
    floor (*ours*).
- **A 36 ft roof.** #318 hangs 20 LED high-bay lights at 10.2 m ([`notes/services.md`](../notes/services.md),
  [`setup_lab.py`](../setup_lab.py)).
  - **Wall units won't do.** A "bug-eye" unit at door height lights the floor near the wall, not 60-80 ft away.
  - **Put battery emergency drivers in about a third of the high bays** (8 of #318's 20: the ones over the aisle,
    the north corridor and the south floor).
  - **Add a combined exit sign and emergency light inside each exit,** and a battery wall pack outside it for the
    landing and the path to the assembly point.
  - **The electrical engineer's photometric calculation** sets the final count.
- **Racking and 30 ft Shuttles block sight lines.**
  - The two end exits are in plain view from the aisle.
  - The corridor behind the north row and the floor south of the south row aren't, so each gets directional signs.
  - Hang them at about 2.4 m, over a MiR (1.8 m tall at most) and well below the racking's top.
- **Cameras need light too.** The proposed exit cameras have infrared, as the turrets in
  [`notes/security_cameras.md`](../notes/security_cameras.md) do, and sit on the UPS. So a remote operator can still
  see the floor in a power cut, at the 0.06-1 fc the emergency lights give.
- **Batteries, not the generator.**
  - **Generator-fed egress lighting** would have to be an NEC Article 700 emergency system, with its own transfer
    switch and separated wiring. For a building this small that costs more than battery units (*ours*).
  - **The generator in [`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#2-electricity)**
    stays for the H room's exhaust, the alarms and the network.

## 5. Fire alarm: pull stations and notification

### What the code asks

- **No manual fire alarm system for this lab's likely occupancy.**
  - **Group B** needs one at 500 or more occupants, among other triggers (IFC §907.2.2).
  - **Group F** needs one at two or more stories with 500 or more (IFC §907.2.4).
  - **In a sprinklered building,** waterflow sounds the alarm instead (*published*,
    [UpCodes](https://up.codes/viewer/utah/ifc-2024/chapter/9/fire-protection-and-life-safety-systems)).
- **Group H:** the 2024 IFC §907.2.5 requires a manual system only in H-5 and in the manufacture of organic coatings,
  so an H-2 or H-3 powder room isn't caught by it (*published*, same page).
- **But a hazardous-materials storage room over the limits needs an emergency alarm** (IFC §5004.9; IBC §414.7.1).
  - It requires an approved manual emergency alarm system, with initiating devices outside each interior exit door of
    the storage room, that sounds a local alarm.
  - This was read only in versions derived from the IFC: New York City's code, Massachusetts' amendment, and the older
    IBC's §414.7.1, quoted on
    [Mike Holt's forum](https://forums.mikeholt.com/threads/emergency-alarm-separate-from-fire-alarm.66875/).
  - Confirm the 2024 wording.
- **Where pull stations are fitted** (IFC §907.4.2, read in Massachusetts' and California's adoptions,
  [780 CMR 907.4](https://regulations.justia.com/states/massachusetts/780-cmr/chapter-9/section-907/subsection-907-4)):
  - one within 5 ft of the entrance to each exit;
  - more so that no point is over 200 ft from one;
  - the handle 42-48 in above the floor.
- **Monitoring:** a required system is monitored by a supervising station (IFC §907.6.6). The facility pages already
  ask for monitoring round the clock.
- **Distinct signals.** OSHA wants the evacuation alarm distinctive and recognised by everyone
  ([1910.38(d)](https://www.law.cornell.edu/cfr/text/29/1910.38), 1910.165). This lab will have at least three:
  - the fire alarm;
  - the O2 monitors' own horn and strobe;
  - the array's pre-discharge alarm.

  The door card and the training say what each one means.

### What we'd do (*ours*)

- **A pull station inside every exit, on the latch side.** The facility's shell alarm may have none, and the code
  probably doesn't ask. But one pull on the way out is how the person on shift sets the whole cause-and-effect list
  going.
- **An emergency alarm device outside the powder room's door(s)** if it's an H room.
- **Horns and strobes in every room,** the powder and plant rooms included, where the atomizer, compressor and chiller
  may drown a horn.
- **The fire alarm's state on the dashboard** as a second path ([§3](#the-cause-and-effect-list)).

## 6. Evacuation maps, door cards, the assembly point and the key box

### Evacuation maps

**OSHA's emergency action plan** ([1910.38](https://www.law.cornell.edu/cfr/text/29/1910.38), adopted by UOSH) lists
what the plan has to cover:
- how to report an emergency;
- evacuation routes and exit assignments;
- who stays behind to run critical operations: here nobody, since the cause-and-effect list does it;
- how everyone is accounted for;
- who to contact for more, "by name or job title".

It's written and kept at the workplace, but may be oral with 10 or fewer employees.

**A map at every door is how the routes get across** (*ours*). Mount it at about 1.5 m, 11 × 17 in, in a frame
beside each exit (inside) and each interior room door. Following ISO 23601's conventions for escape plans, each map
shows:
- **"You are here",** drawn the way the reader faces, with north marked;
- **the routes:** the primary route to the nearest exit (solid) and the second to the other (dashed);
- **what to reach for:**
  - exits;
  - pull stations and the phone;
  - Class D and ABC extinguishers in their different marks, eyewashes and showers, from #452;
  - O2 monitors;
  - the gas shut-off and the main electrical disconnect;
- **what to avoid on an alarm:** the array or Shuttles (gas suppression), the powder room, the gas pad;
- **the robots' evacuation positions,** so nobody is surprised to find robots parked there;
- **the assembly points** and the way to them outside;
- a legend in NFPA 170's symbols, and the date.

**Draw them from the scene** (*ours*; an idea, not a requirement). `safety_render.py` already draws the floor plan
from the placed props. One script could draw a map for each door from `props.py`'s coordinates and the placement
files, oriented the way each door faces, and redraw them whenever the floor changes. That's the same thing
[`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)
suggests for the hazardous-materials inventory.

### Door cards

**At every entrance from outside**, and at the powder room's and plant room's doors (*ours*), as university labs do
(e.g. [UW-Madison EHS](https://ehs.wisc.edu/ehs-signage/), [Duke OESO](https://www.safety.duke.edu/node/237)). Each
card carries:

- **The address and the door's name** on the map.
- **The hazards inside,** one line each:
  - **combustible metal powder:** a flammable solid that makes hydrogen with water. **No water: Class D only.**
  - **argon and nitrogen:** they displace oxygen. If an O2 alarm sounds, leave.
  - **a 180 L liquid argon dewar** at the ICP-MS ([`notes/safety.md`](../notes/safety.md)), if it's on the floor.
  - **lasers:** Class 4 inside Class 1 enclosures.
  - **heat:** furnaces to 650 °C and molten metal at the atomizer.
  - **chemicals:** HNO₃ and HCl at the ICP-MS hood, and IPA.
  - **robots that move without warning.** On a fire alarm they park and stop. The red button on top stops one.
  - **30 ft storage units with gas fire suppression.** Leave the area at their pre-discharge alarm.
- **An NFPA 704 diamond.**
  - **Required:** the IFC asks for NFPA 704 signs at entrances to places that store or use hazardous materials in
    quantities needing a permit (§5003.5, already in
    [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)).
  - **The powder:** the repo's AlSi10Mg SDS prints a diamond of 2, 1 and 1 with W (p. 2), and its HMIS line reads
    health 1, flammability 2, physical hazard 1.
  - **Argon and nitrogen** take NFPA 704's SA mark, for simple asphyxiants. IPA and the acids add their own ratings.
  - **The fire marshal approves the composite.**
- **What each alarm sounds like** ([§5](#5-fire-alarm-pull-stations-and-notification)).
- **PPE to enter,** from #452's gowning rules.
- **Contacts, by role, never by name:**
  - emergency, 911;
  - the 10-digit number of the dispatch centre that serves the address, for anyone calling from elsewhere;
  - the on-call phone, round the clock;
  - the lab manager, in working hours;
  - the operator's safety office (BYU Risk Management and Safety, if BYU runs it);
  - the landlord's emergency line;
  - the alarm monitoring company;
  - Poison Control, 1-800-222-1222.
- **Where things are:** the SDSs, the hazardous-materials inventory statement (IFC §5001.5.2), the key box, the gas
  shut-off and the main disconnect.
- **The revision date,** and the role that keeps the card up to date.

This repo is public. Only a template with placeholders belongs here. The filled card lives on the door and in the key
box.

### The assembly point

- **Where:** outside, at least 100 ft (30 m) from the building (*ours*), in the open, and:
  - not in the fire lane, and not by the fire department connection or the key box, where trucks and firefighters
    will be;
  - away from the argon pad and the dust collector. The pad keeps 10 ft from exits anyway (IFC Table 5504.3.1.1,
    [facility README](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/README.md#codes-that-decide-the-building)).
- **A second point** on the other side of the building, for when the first is downwind or blocked. In a multi-tenant
  building, use the landlord's if it has one.
- **Accounting for everyone** ([1910.38(c)(4)](https://www.law.cornell.edu/cfr/text/29/1910.38)).
  - **The person on shift** checks against the door's badge log and the visitor sign-in (#468).
  - **The on-call person** can read the same log remotely and tell the fire department who is still inside.

### The key box and the pre-plan

[`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely)
already asks for a key box and a pre-plan with the fire department. The fire code official may require the key box
(IFC §506.1). It sits outside the main entrance, where the department says. In it go:
- the keys;
- a filled door card and the evacuation map;
- the hazardous-materials inventory statement;
- a one-page note: **no water on metal powder**, where the robots park, and what the Shuttles' suppression does.

Walk the department through once before opening, and once a year after.

## 7. The emergency phone

**Why:**
- one person works alone on the floor most days;
- visitors come (#468);
- mobile coverage inside a concrete tilt-up is unknown until someone checks it on a tour;
- a fixed line sends the dispatcher the address on its own.

**What the rules say.** A multi-line phone system must dial 911 without a prefix, notify a central point when someone
does, and send a dispatchable location: the address and suite (Kari's Law and RAY BAUM'S Act,
[47 CFR 9.16](https://www.law.cornell.edu/cfr/text/47/9.16)). A VoIP line needs its registered address kept right.

**What we'd do** (*ours*):
- **A wall phone inside the main entrance,** and one in the control room in the 6,000 and 10,000 ft² buildings.
- **Labelled** with the address, "dial 911", the dispatch centre's 10-digit number and the on-call number.
- **On the UPS with the network,** so it works in a power cut.
- **Not a lift-to-call hotline.** A red phone that dials 911 when lifted ([Viking](https://nassaunationalcable.com/products/red-hot-line-wall-phone-vik-k-1900w-2))
  is an option, but a plain phone is cheaper and makes no accidental calls.

Lone-worker check-ins were left out of this issue.

## 8. When an alarm trips: what remote operators do

"Remote operators" means:
- the cloud-lab users running experiments;
- anyone watching the streams;
- the on-call person.

**Two gaps in #318 first** (*ours*):
- **An on-call rota for alarms, not repairs.** #318's upkeep model has nobody on call, and lets faults wait for the
  morning. Alarms can't wait. The facility pages already ask for "someone reachable round the clock".
- **Cameras on the exits and the floor.**
  - **Four,** the same IR turret [`notes/security_cameras.md`](../notes/security_cameras.md) proposes for the trays:
    one looking down the aisle from each end, one in the north corridor and one over the south floor.
  - **Private,** never streamed publicly, on the UPS, and masked if campus policy needs it (an open question in that
    note).
  - **Today's cameras won't do:** they see trays, not people.

**The runbook,** on the dashboard and in training:

1. **Hands off.** Don't stop, restart or "save" a run, and don't try to reset anything remotely. The safety functions
   are local and hard-wired, and they're already acting.
2. **Look.**
   - **The cameras:** the exit cameras, then the tray cameras near the alarm. Note the time and what you see: smoke,
     flame, people, where.
   - **The dashboard's safe-state list:** are the robots at their positions, the shutters closed, atomizing stopped,
     the gas valves shut, the exhaust on?
3. **Call,** if anyone may be inside, or if you see smoke or fire.
   - **First, the dispatch centre that serves the lab's address,** at its 10-digit emergency number from the door
     card. Dialling 911 from another city reaches your own centre, not the lab's.
   - **Tell them:**
     - the address;
     - "metal powder: no water";
     - what you see;
     - who's inside, from the badge log.
   - **Then the on-call phone.** Call it even if the monitoring company has already sent the fire department.
4. **Keep watching and recording.**
   - Hand camera access to the on-call person or the incident commander if they want it.
   - Switch any public stream to private for the duration. #318's streams go to YouTube, and people being treated
     shouldn't be broadcast.
5. **Afterwards.** Nothing restarts until the fire department releases the building and a person resets each system on
   site: the alarm panel, Fleet's evacuation, the Shuttles. Write up what happened.

**The on-call person:**
- confirms the alarm on the cameras and the dashboard;
- calls dispatch if nobody has;
- goes in;
- meets the fire department at the assembly point with the door card, the inventory and the key box;
- tells them where the robots are parked and that there's to be no water on powder;
- does the local reset after the building is released.

## 9. The placements

[`placements/egress-and-emergency-info.tsv`](placements/egress-and-emergency-info.tsv) lists each physical item.
- **Columns:** item, count, area or scene coordinates, mounting, and the utilities it needs.
- **Scene coordinates** are #318's millimetres, as x, y, z, with the way the item faces where that matters.
- **Positions in the scene are ours.** The scene has no walls, so everything at a door assumes the two exits in
  [§2](#the-scenes-coordinates-and-where-wed-put-the-exits).
- **Items in rooms the scene doesn't have** (the powder room, plant room, control room) are given by area.
- **The combining step** adds the props, checks the door bays against #318's ABC extinguishers on rack W's and
  rack E's uprights (and #452's, if it moves them), and moves the doors to each building's own walls in
  `small_footprint.py`.

## 10. The table

Counts are for the 3,000 / 6,000 / 10,000 ft² buildings. Prices are listings seen in search results on 2026-12-01
(*snippet*), not quotes, and exclude installation unless they say so. The links go to the listings.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| Personnel exit doors, 36 in, side-hinged, free egress | **Required:** two exits above 49 occupants (IBC Table 1006.3.4(2)); side-hinged (§1010.1.2); separation (§1007.1.1) | 2 / 2 / 2-3 | the aisle's two ends (§2) | usually in the shell; a new door through a tilt-up panel needs a structural engineer (not priced) | keep clear; check the closers and hardware yearly |
| Combined exit sign and emergency light | **Required** where two exits are required (IBC §1013.1, §1008.3; 90 min) | 2 / 2 / 3 | over each exit, inside | $108-256 each: Lithonia LHQM LED ([Home Depot](https://www.homedepot.com/p/Lithonia-Lighting-Contractor-Select-LHQM-120-Volt-277-Volt-Integrated-LED-White-Exit-Emergency-Combo-High-Output-with-9-6-Volt-Battery-LHQM-LED-R-HO-M6/205527663)) | 30 s monthly and 90 min yearly tests, logged (NFPA 101 §7.9.3), or self-testing units; batteries every 5-7 years (*ours*) |
| Directional exit signs | **Required** where an exit isn't in plain view (IBC §1013.1, the 100 ft rule; OSHA 1910.37(b)(4)) | 2 / 4 / 6 | north corridor, south floor, room doors | $108-256 each (same family) | as above |
| Emergency LED drivers in the high bays | **Required** where two exits are required (IBC §1008.3: 1 fc average for 90 min) | 4 / 8 / 13 (about a third of the fixtures, *ours*) | over the aisle, north corridor, south floor | $212-375 each: Bodine BSL20 ([Zoro](https://www.zoro.com/bodine-led-emergency-driver-galvanized-stl-20-w-bsl20b2uek55c1i1/i/G510988710/), [1000Bulbs](https://1000bulbs.com/fil/products/218938)) | as above |
| Battery wall packs outside each exit | **Required** at exterior landings where two exits are required (IBC §1008.3) | 2 / 2 / 3 | over each exit, outside | about $93: 15 W LED with 90 min battery ([Home Depot](https://www.homedepot.com/p/BEYOND-LED-TECHNOLOGY-Lead-15-Watt-LED-Bronze-Mini-Wall-Pack-Light-156205/327229397)) | as above |
| Lighting control: alarm turns all lights on; occupancy sensors | **Recommended**, *ours* (IBC §1008.2 wants egress light whenever occupied) | 1 relay; sensors per zone | lighting panel | in the lighting controls | test at each fire drill |
| Pull stations | **Recommended**: not required here by IFC §907.2.2, §907.2.4 or §907.2.5; if fitted, within 5 ft of each exit, 200 ft apart at most, 42-48 in up (§907.4.2) | 2 / 2 / 3 | inside each exit, latch side | $35-48: Fire-Lite BG-12 ([FireAlarm.com](https://firealarm.com/series/bg-12-series-non-coded-manual-pull-stations/?add-to-cart=30553)); about $95-146 addressable | yearly alarm test (NFPA 72) |
| Emergency alarm at the powder room door | **Required** if the room stores hazardous materials over the limits (IFC §5004.9) | 0 / 1 / 2 | outside each powder-room door | as above | as above |
| Fire-alarm work: panel, horns and strobes, wiring, programming | **Required** where a system is required; otherwise recommended for the above | 1 | whole building | $1-7/ft² for a standard system ([Safe and Sound, 2026](https://getsafeandsound.com/blog/commercial-fire-alarm-system-installation-cost/)): about $3,000-21,000 / $6,000-42,000 / $10,000-70,000; extending a shell's panel is the low end | yearly inspection $200-1,000 (vendor guides) |
| Supervising-station monitoring | **Required** for a required system (IFC §907.6.6); asked for in `zoning-and-safety.md` | 1 | | $25-110/month; from $29.95 ([AlarmRelay](https://alarmrelay.com/monitoring/commercial/)) | monthly fee |
| Fire-alarm relay modules (robots, Shuttles, gas and atomizer, lighting, dashboard) | **Recommended** (*ours*); IFC §3209 asks for automated storage to shut down; NFPA 72 Ch. 21 | 6 / 6 / 7 | within about 3 ft of each controlled cabinet | $52-97 each: Fire-Lite CRF-300 ([FireAlarm.com](https://firealarm.com/product/fire-lite-crf-300/)); Honeywell lists it as discontinued, so the contractor picks the equivalent | tested with the alarm |
| MiR Fleet evacuation zones and fire-alarm input | **Recommended** (*ours*; OSHA 1910.37(a)(3) keeps routes clear) | 1 Fleet; zones per route | Fleet server | the Fleet feature, plus about 1-2 days of integrator time (*ours*); the dealer module isn't priced ([MiRGo](https://mobile-industrial-robots.com/products/mir-go/ai-automation-ai-smart-fire-alarm-module)) | re-check the zones after every layout change; run at each drill |
| Fire-alarm input to each Shuttle: store and close | **Required** in part (IFC §3209 shutdown); "store and close" is recommended (*ours*) | 2 / 2 / 15 (2 + the 13-unit array) | each Shuttle's controller | ask Kardex | tested yearly with Kardex's service |
| Floor keep-clear zones at exits; aisle extended to the doors | **Recommended** (*ours*; OSHA 1910.37(a)(3)) | 1 / 2 / 2 rolls | inside each exit | about $94 per 4 in × 100 ft roll: Brady ([Zoro](https://zoro.com/brady-floor-marking-tape-roll-4in-w-100-ft-l-104371/i/G4297605)) | re-tape as worn, about yearly (*ours*) |
| Evacuation maps | **Recommended** (OSHA 1910.38 plan; ISO 23601 layout) | 2 / 6 / 8 | every exit and interior room door | $82-110 per 11 × 17 in holder: Accuform ([Zoro](https://www.zoro.com/zoro-select-evacuation-map-holder-11-in-x-17-in-dta241/i/G7947484/)); drawn in-house from the scene, or about $50 a map freelance (*snippet*) | redraw when the floor changes; review yearly |
| Door cards | **Recommended** (practice at university labs); the 704 part is required (below) | 2 / 4 / 5 | every entrance; powder and plant rooms | about $7 a holder: 5 × 13 in card holders, 10 for $65.99 ([HD Supply](https://hdsupplysolutions.com/p/law-and-rate-card-holder-plastic-5-x-13-in-package-of-10-p757122)) | update when contacts or hazards change; check quarterly (*ours*) |
| NFPA 704 placards | **Required** (IFC §5003.5) | 2 / 4 / 5 | the same doors, plus where the fire marshal says | $89 for a 15 in aluminium placard, fixed numerals: Accuform ([Zoro](https://www.zoro.com/accuform-nfpa-safety-placard-15-in-diamond-15-in-zfd515pa/i/G711744504/)); custom from about $163 ([SafetySign](https://www.safetysign.com/products/1453/custom-nfpa-sign)) | update with the inventory |
| Assembly point signs on posts | **Recommended** (OSHA 1910.38(c)(4), accounting for everyone) | 2 | outside, 100 ft or more out | $28-32 for 12 × 18 in aluminium ([Uline](https://www.uline.com/Product/Detail/S-23490A/Workplace-Signs/Evacuation-Assembly-Point-Sign-Aluminum)); a post about $30-60 (*ours*) | check at each drill |
| Key box | **Fire marshal may require** (IFC §506.1); asked for in `zoning-and-safety.md` | 1 | outside the main entrance | about $308-354: Knox 3200 (an undated order form, [CRFR](https://crfr.com/_files/ugd/663325_244ccf264be64eba9afe03f562ed2bba.pdf)); ordered through the fire department | update the keys and the pre-plan when they change |
| Emergency phone with E911 | **Recommended**; any multi-line system must dial 911 directly and send the location ([47 CFR 9.16](https://www.law.cornell.edu/cfr/text/47/9.16)) | 1 / 2 / 2 | inside the main entrance; control room | about $40 for a plain corded red wall phone, to about $198 for a Viking K-1900W-2 hotline phone ([product](https://nassaunationalcable.com/products/red-hot-line-wall-phone-vik-k-1900w-2)) | a line at about $20-40/month (*ours*); test call quarterly |
| Exit and floor cameras, private, infrared, PoE | **Recommended** (*ours*; `zoning-and-safety.md`: cameras let someone look before anyone walks in) | 4 / 4 / 6 | both aisle ends, north corridor, south floor | $389 Hanwha QNE-8011R, or $60 Reolink RLC-520A off federal money ([`notes/security_cameras.md`](../notes/security_cameras.md)) | part of the camera system's upkeep |
| UPS for the network, Fleet server, exit cameras and phone | **Recommended** (*ours*) | 1 | network rack | about $2,700: Vertiv GXT5LI-1500 at CDW (*snippet*, via [`notes/ups.md`](../notes/ups.md)) | battery check yearly |
| On-call rota for alarms | **Recommended**; `zoning-and-safety.md` asks for someone reachable round the clock | 1 rota | | staff time | a weekly rota; a test page monthly (*ours*) |
| Emergency action plan, training and drills | **Required**: OSHA 1910.38 (a plan, reviewed with each employee); whether IFC §405 drills apply is for the fire marshal | yearly | | staff time | 1-2 h a person a year (*ours*) |
| Fire department walk-through and pre-plan | **Recommended** (AA F-1, via `zoning-and-safety.md`) | 1, then yearly | | staff time | 2 h a year (*ours*) |

**Adding it up** (*ours*):
- **Devices, signs, cameras and the UPS:** about $5,700-9,200 at 3,000 ft² and $9,400-16,800 at 10,000 ft², from the
  counts and prices above.
- **The fire-alarm work:** $3,000-70,000, depending on the building and what its shell already has.
- **Not priced:** Kardex's input, the MiR integration and an electrician's labour.
- **Recurring:** monitoring and a phone line come to about $50-150 a month. Testing the emergency lights takes about
  an hour a month unless the units test themselves, and the inspection $200-1,000 a year. The on-call rota is the
  real recurring cost.

## 11. Questions for a safety professional or the fire marshal

1. **Occupancy.** Is the lab floor F-1, B or S-1? Which occupant load factor applies? Does a 3,000 ft² version need
   a second exit?
2. **The powder room.**
   - If it's H-2 or H-3, does a 1,008 ft² room need two exit access doors?
   - Does IFC §5004.9's emergency alarm apply to its storage, and does a pull station meet it?
   - The MiRs carry IPA (NFPA 704 flammability 3) to the hood. Does the alarm rule for moving materials rated 3 or 4
     through corridors (IBC §414.7.2) apply to an open-floor aisle?
3. **Shared aisles.** Is a 3.0 m aisle shared by mobile robots acceptable as an exit route if robots never stop in it
   and leave it on alarm? Does the fire marshal want the robots in the fire-alarm sequence at all, or simply stopped?
4. **The Shuttles.**
   - Should an alarm return a presented tray and close the shutter, or freeze everything?
   - Does the answer change when the alarm comes from the column's own detection or gas suppression?
   - What should the shutter do when power fails?
5. **Lighting.**
   - Battery units, or generator-fed lighting under NEC 700?
   - Do Utah's amendments require the alarm to switch lighting on where occupancy sensors control it?
6. **Pull stations.** Not required here, as far as read: will the fire marshal accept, or want, pull stations that
   also trigger the robots' and Shuttles' safe states?
7. **Evacuation plans.** Does IFC §403-405 require a written fire safety and evacuation plan, or drills, for this
   occupancy, or for an H room?
8. **The key box, the pre-plan and the assembly point.** What should go in the key box and the pre-plan? Where does
   the department want the assembly point, the key box and the 704 placards? Will it pre-plan for a metal-powder
   fire with no water?
9. **Remote callers.** Which dispatch centre serves the address, and what 10-digit number should someone calling
   from another city use?
10. **Campus policy.** Can cameras that see people at the exits be used, privately, for emergencies? Who may view them?
