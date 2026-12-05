# Point-of-use safety equipment and PPE: how many, where, what they cost (#452, for #303 / PR #318)

Sterling, on #452 (2026-12-01): "I don't think the design has eyewash stations, safety showers, etc. in the right
places, and I'm not sure how many we'd need. Check for other missing safety equipment too, and lab coats, lab coat
racks, safety glasses and so on."

[`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md)
on PR #344 already names the hazards and the building-level systems. [`safety.md`](safety.md) already places the Class D
units, the three ABC units, two Guardian G1902s and the eight O2 monitors. Neither is redone here. This note re-checks
the emergency water on the **round-16 floor** (the machining cell and the powder point are on it now), says how many of
everything else and where it goes, and prices it.

The code is [`point_of_use.py`](../point_of_use.py) (the hazards, the placements, the checks, the props),
[`point_of_use_bom.py`](../point_of_use_bom.py) (the bill) and [`point_of_use_render.py`](../point_of_use_render.py)
(the figures). The numbers are in [`out/point_of_use.json`](../out/point_of_use.json). Prices were read on public pages
on 2026-12-01. Nothing was ordered and nobody was contacted.

**Round 17 (2026-12-01): the safety batch.** Seventeen more topics (PRs #470-#487) merged after this one, and the
lab now folds all of them into one layout ([`../point_of_use_batch.py`](../point_of_use_batch.py), drawn with this
file's props by `floor_parts`) and one bill ([`../safety/README.md`](../safety/README.md)). What changed for the items
here:
- **The chemical spill kit** behind the hood is the one acid and caustic kit for the hood and the cabinets (#482 and
  #486 drew more). It stands in the chemical corner behind the hood at (410, -9300), between #482's flammable and
  corrosives cabinets, which moved there out of #481's chargers' 3 ft.
- **The two sinks** are #473's S1 (the people's door) and the floor's powder-boundary sink, fitted out as #473 says:
  a 4 gal point-of-use heater each, touch-free soap and towels, a step can. The drench hoses stay.
- **The e-stops** at the aisle's ends carry #481's EPO stations on the same post.
- **The people's door** is also #475's visitors' door, at the west end of its railed viewing bay.
- **Fire blankets:** #478 puts one, with a hydrogel burn kit, on each hot station's B570 post, which supersedes "no fire
  blankets" below. This file's burn kit on the clean-side board stays.
- **Visitors' PPE** is #475's station (reusable coats, conductive shoe covers), in place of the disposable coats and
  the six over-the-glasses specs here.
- **A fourth ABC unit** (#481, for the MiR chargers, IFC 309.5) hangs on the hood's back. NFPA 10's walks here still
  need no other.

## Short answer

- **Distance alone wasn't the problem.** The fume hood's G1902 is within ANSI's 10 s walk (16.8 m) of every place people
  work on this floor. The farthest are the powder point at 12.4 m and packaging at 11.9 m. What was wrong:
  1. **It is the only unit on the floor.** The second G1902 is drawn only with the ICP-MS station
     (`safety_other.ICPMS_ON_FLOOR = False`), and `facility/needs.md` sends ICP-MS to campus instead.
  2. **Seven of the fourteen work points reach it only by crossing the MiR250s' 3 m aisle** and the docks on both
     sides of it: both Shuttle openings, the glovebox, the powder point, the sieving cell, the MIDI and packaging. A
     person who can't see shouldn't have to cross a live robot lane. ANSI asks for a path "free of obstructions that
     may inhibit its immediate use".
  3. **There is nowhere to wash at the powder exits.** The AlSi10Mg SDS asks for a hand and face wash after powder
     work, and No. 32's doffing order ends with one.
  4. **Tray A's 1 M HNO3 is 5.0 m from the hood's unit across the aisle.** That meets the 10 s rule. It is not
     "immediately adjacent", which is what a strong acid needs if it is ever opened at the opening.
- **How many, as placed:**
  - **Three plumbed G1902 combination units:** the fume hood's (kept), the east end's at the ICP-MS spot (now built in
    any case), and a new one at the west end against rack W. Each has a thermostatic mixing valve, a floor drain (our
    choice) and a flow alarm.
  - **Two hand-wash sinks** with Guardian two-head drench hoses (No. 18): one at the powder area's clean side, one at
    the people's door.
  - **One two-bottle eyewash station** between the Shuttles, as a first flush only.
  - **No self-contained units and no separate eye/face washes.** Every work point now has a G1902 within 10 s without
    crossing the aisle. The longest such walk is Shuttle 1's opening to the west end, 11.6 m. The farthest floor cell
    is 13.4 m from a unit (16.7 m before), and 83 % of the floor is within 5 s (47 % before).
- **One rule replaces an eyewash at the openings:** tray A's acid vial is only ever opened by the CubXL's capper or in
  the fume hood. There is no floor beside either opening for a unit (§1.4).
- **Everything else, as placed:**
  - **Extinguishers:** NFPA 10 re-run on the round-16 floor passes with what PR #318 has. Class D walks are 0.5-4.0 m,
    and 7.0 m from the machining cell's chip bins. Class B walks to an ABC unit are 7.4-10.3 m against 50 ft. The
    farthest floor cell is 19.0 m from an ABC unit, against 75 ft. **No new extinguisher.**
  - 4 covered dry-sand bins with non-sparking shovels.
  - 4 spill kits: chemical at the hood, metal powder in the north-west and at the EOS, oil at the machining cell.
  - 2 ANSI Class B first-aid cabinets and a burn kit.
  - 1 AED at the door. The farthest floor cell is an 18 s walk from it.
  - 5 e-stops on one network.
  - MiR's own rule applied: tape 1 m round each of the 13 docking positions, with no work stations inside it.
  - A pedestrian crossing, blue spot lights on the three MiR250s, and signs.
- **PPE and gowning, at 4 places plus 2 boards:**
  - **The people's door** (ours, in the south wall): lab coats, glasses, gloves, first aid, the AED.
  - **The north-west powder area:** a clean side at the west end (branded coats off, an ESD tester, the sink) and a
    dirty side behind the glovebox (ESD coat stand, glove bin, wrist-strap plate), with a tacky mat on the line between
    them. **The EOS, the MIDI and the DED** each get a coat stand and a mat.
  - **The fume hood:** a splash board. **The machining cell:** a cut-glove and hearing board.
  - Quantities follow `facility/needs.md`'s staffing (§3.3).
  - **The three Portwest AS10 coats the lab has are antistatic but not flame-resistant.** NFPA 660, which replaced
    NFPA 484, asks for FR garments where the hazard assessment finds a flash-fire risk. The bill budgets
    FR-and-antistatic coveralls for powder work.
- **The bill: about $125,000 in all.** About $57,000 of that is already in PR #318's safety bills (the Class D units,
  ABC units and O2 monitors), so about **$68,000 is new here**:
  - $24,000 emergency water;
  - $24,000 building work (estimates);
  - $9,700 PPE and gowning;
  - $6,400 spills, first aid and AED;
  - $2,700 robots and signs;
  - $1,500 sand bins.
  
  Ten alloys a day adds about $5,900, mostly gloves and coats.
- **For PR #344 (§6):** the water need is no longer "an eyewash and safety shower". It becomes:
  - three shower drops and two sinks;
  - a dedicated tempered-water heater (about 120 gal at 140 F for one shower's 15 minutes);
  - three floor drains;
  - water lines kept from running over powder.

![The lab from above with the new props and ANSI's radii](../out/point_of_use_top.png)

*`setup_lab.build` from straight above in parallel projection, with the trays' instruments left out and what hangs
overhead hidden (cable trays, lights, the roof steel, the argon line). Drawn on it at the same scale:*
- *each G1902's 55 ft circle (dashed) and 3 m circle (shaded);*
- *the walk round the machines to the nearest G1902, at 3 m, 5 s and 10 s;*
- *the north row's walks that no longer cross the aisle (dotted);*
- *every new item, numbered.*

*The 2-D version, without the 3-D build, is [`out/point_of_use_plan.png`](../out/point_of_use_plan.png).*

## 1. Eyewash, safety showers and drench hoses

### 1.1 The rules

| Rule | Value | Source |
| --- | --- | --- |
| Reach | No more than 10 s; "the average person covers a distance of approximately 55 feet in 10 seconds" (16.8 m) | ANSI/ISEA Z358.1-2014 (R2020) and its Appendix B5, as ISHN and ILPI reproduce them. 2014 (R2020) is still the current edition |
| Same level, clear path | "on the same level as the hazard and the path of travel shall be free of obstructions that may inhibit its immediate use" | same |
| Doors | "A door is considered to be an obstruction. Where the hazard is not corrosive, one intervening door can be present so long as it opens in the same direction of travel ... and the door is equipped with a closing mechanism that cannot be locked" | Appendix B5 (2004 wording, via ILPI). It is in the informative appendix |
| Strong acids and caustics | "immediately adjacent to the hazard" (pH ≤ 1 or ≥ 12) | Minnesota DLI, on Appendix B. Read here as a walk of 3 m or less, as `safety_other.py` does |
| Corrosives in general | "suitable facilities for quick drenching or flushing of the eyes and body shall be provided within the work area for immediate emergency use" | OSHA 29 CFR 1910.151(c) |
| Flow | Shower 20 gpm for 15 min; eyewash 0.4 gpm; eye/face wash 3 gpm. A combination unit must deliver both at once | Z358.1 (ISHN); Guardian's checklist (sections 5.1.6, 6.1.6, 6.4.5; 4.5.5, 7.4.4) |
| Temperature | "tepid": 60-100 F | Z358.1; Guardian's checklist (7.4.5; Appendix B6) |
| Upkeep | Plumbed units "activated weekly for a period long enough to verify operation and ensure that flushing fluid is available"; "inspected annually"; self-contained units serviced as the maker says | Z358.1 (ISHN) |
| Drains | "not required unless special hazards are noted" | Minnesota DLI |
| Drench hoses | They "support plumbed and self-contained emergency eyewash and shower stations, but cannot replace them". Guardian rates its two-head hoses to Z358.1 "as both an eyewash and a drench hose" (0.4 gpm), not as an eye/face wash | Guardian |

### 1.2 Where people meet each hazard, and the walk to water

The walk is `safety_other.walk_field`'s: a 100 mm grid round every machine grown 250 mm for a body, from where the
person works to where they would stand under the unit's head. "Crosses the aisle" means the walk is on both sides of
the MiR250s' aisle within its length. Walking round its ends doesn't count.

| Where people work | Hazard | Rule | Nearest G1902 | Nearest without crossing the aisle | PR #318's unit |
| --- | --- | --- | --- | --- | --- |
| fume hood | strong acid or caustic, opened | 3 m, no door | fume hood, 1.2 m | fume hood, 1.2 m | 1.2 m |
| ICP-MS hood | strong acid or caustic, opened | 3 m, no door | east end, 0.9 m | east end, 0.9 m | 0.9 m (with the station) |
| Shuttle 1's opening | corrosive, capped, mL | 10 s (16.8 m) | fume hood, 5.0 m (crosses) | west end, 11.6 m | 5.0 m, **crosses the aisle** |
| Shuttle 2's opening | irritant | 10 s (16.8 m) | fume hood, 6.1 m (crosses) | east end, 8.7 m | 6.1 m, **crosses the aisle** |
| glovebox | metal powder | 10 s (16.8 m) | west end, 3.9 m | west end, 3.9 m | 9.9 m, **crosses the aisle** |
| powder point | metal powder | 10 s (16.8 m) | west end, 7.2 m | west end, 7.2 m | 12.4 m, **crosses the aisle** |
| rePowder | hot work | 10 s (16.8 m) | fume hood, 5.4 m | fume hood, 5.4 m | 5.4 m |
| sieving cell | metal powder | 10 s (16.8 m) | fume hood, 5.8 m (crosses) | west end, 9.6 m | 5.8 m, **crosses the aisle** |
| Aconity MIDI | metal powder | 10 s (16.8 m) | east end, 5.4 m | east end, 5.4 m | 8.7 m, **crosses the aisle** |
| packaging | metal powder | 10 s (16.8 m) | east end, 3.6 m | east end, 3.6 m | 11.9 m, **crosses the aisle** |
| DED | metal powder | 10 s (16.8 m) | fume hood, 4.1 m | fume hood, 4.1 m | 4.1 m |
| EOS M 400-4 | metal powder | 10 s (16.8 m) | west end, 8.5 m | west end, 8.5 m | 11.1 m |
| machining cell | irritant | 10 s (16.8 m) | fume hood, 4.0 m | fume hood, 4.0 m | 4.0 m |
| wire EDM | irritant | 10 s (16.8 m) | east end, 4.7 m | east end, 4.7 m | 6.8 m |

- **Each hazard's class** is in `point_of_use.HAZARDS`, with what is handled there and its source:
  - **The fume hood:** Weck's (4 g KMnO4 and 1 g NaOH in 100 mL; its SDS ships it as UN3266, class 8, OX) and the
    waste station's acid and solvent cabinets under it (#368).
  - **Shuttle 1's opening:** tray A's capped 20 mL vial of 1 M HNO3 (about 6 %, a skin-corrosion 1B mixture) and a
    12 mL trough of 2 % HNO3; tray F's polishing slurry, furnace and quench; powder on trays B, D and E.
  - **Shuttle 2's opening:** tray G's Form 4 resin and the Form Wash's litres of IPA, tray H's flux and IPA, tray K's
    glovebox, and powder.
  - **The machining cell:** its two IPA baths and the blow-off. People go in for upkeep only.
- **KOH (No. 18) isn't used in the vertical lab.** If fuel-cell work with concentrated KOH ever comes here, it goes in
  the fume hood, next to its G1902, like Weck's NaOH. Concentrated acids are the ICP-MS hood's, and only if that station
  is built.

### 1.3 What to install

| Unit | Type | Plumbed or self-contained | Where | Why |
| --- | --- | --- | --- | --- |
| Fume hood (kept from PR #318) | Combination shower and eyewash, Guardian G1902 | Plumbed, a G6040 mixing valve, a floor drain | West of the hood, 1.2 m from it | Weck's and the waste station: a strong caustic, immediately adjacent. Also the machining cell (4.0 m), the DED (4.1 m) and the rePowder's front (5.4 m) |
| East end (PR #318's ICP-MS spot, now unconditional) | G1902 | Plumbed, G6040, drain | (11,015, −5,750), south-east, beyond the aisle's end | The east half without crossing the aisle: MIDI 5.4 m, packaging 3.6 m, Shuttle 2's opening 8.7 m, wire EDM 4.7 m. The ICP-MS hood (0.9 m) if it is built |
| **West end (new)** | G1902 | Plumbed, G6040, drain | (−11,683, −1,700), against rack W, north of the aisle, out of every lane | The north row's west half and the EOS without crossing the aisle: glovebox 3.9 m, powder point 7.2 m, sieving 9.6 m, Shuttle 1's opening 11.6 m, EOS 8.5 m. Its 36 in floor square is 2.9 m from the glovebox (sealed; powder goes through its antechamber) and 4.4 m from the powder point, with a drain under it |
| Sink, powder area's clean side (new) | Hand-wash sink, knee valve, Guardian G5022 two-head deck drench hose | Plumbed, a G6020 mixing valve for the hose | (−11,783, −3,000), the west strip, rack W | The SDS's hand and face wash after powder, No. 32's last step. The hose is a Z358.1 eyewash per Guardian and supplements the G1902 beside it |
| Sink, people's door (new) | Same | Plumbed | (4,300, −12,800), south wall | Hands washed on the way out; a hose for a hand splash |
| Eyewash bottles (new) | Two-bottle personal station | None (bottles by date) | Shuttle 1's east side at the gap's mouth, 1.1-1.5 m up | A first flush at either opening while walking to a G1902 (2.2 and 2.1 m away). Supplemental only |

**Combination or separate:** combination everywhere a shower is wanted. The G1902s supply both at once (20.4 gpm), as
ANSI asks. Separate eyewashes weren't needed once every point had a G1902 within 10 s.

**Why the west unit is a full shower, not an eye/face wash.** Nothing on the north row needs a shower by OSHA's rule:
nothing corrosive is opened there under the vial rule. It is recommended because:
- the SDS asks for "eyewash stations and safety showers close";
- a clothing fire or a cryogen spill at the north row shouldn't mean crossing the aisle;
- it gives the floor a second unit while the hood's is being serviced;
- the west end is nearest the mechanical room in #344's footprint, so its runs are the shortest.

**The cheaper alternative:** a Guardian G1760 pedestal eye/face wash at the same spot ($502) and no drain, with the
hood's shower 9.9 m away across the aisle.

### 1.4 What was looked at and dropped

- **A unit at the Shuttles' openings.** There is no floor for one.
  - The floor in front of each Shuttle is its MiR dock, approach lane and pivot circle, plus Kardex's extraction table.
  - The gap between the Shuttles has the B570 post in its mouth, 175 and 305 mm from the sides, so a person can't get
    past it. Its depth holds the N2 generator and its O2 monitor.
  - The Shuttles' outer corners carry the AprilTag target posts.
  - Hence the vial rule and the bottle station.
- **Self-contained units.** A Guardian G1540 (16 gal, $324) or a Honeywell Pure Flow 1000 (24-month cartridges, $675)
  would avoid plumbing. They are eyewash-only, need their fluid changed, and every spot that needs water already has a
  plumbed G1902 within 10 s. They are the fallback if a drain or a supply can't reach the west end.
- **A shower inside a powder zone.** Water on aluminium powder makes hydrogen (the SDS's H261), and the code wants
  water piping kept out of water-reactive storage above its limits (`facility/zoning-and-safety.md`). Every unit
  stands outside the powder zones, and its supply comes down from the roof steel at the unit.
- **A faucet-mounted eyewash on the sinks.** Guardian says its G1100 doesn't meet Z358.1 as an eyewash. The deck-mounted
  G1805 does ($325-349); the G5022 drench hose was chosen because No. 18 asks for one.

### 1.5 Upkeep

- **Weekly:** activate each G1902 and drench hose long enough to clear the line (Z358.1), and tick the tag. In
  `upkeep.py`'s terms that's about 5 min a unit, 25 min a week for five units, which the model's 31 h week has room for.
- **Yearly:** inspect each unit to the standard, and service each mixing valve as Guardian says.
- **Bottles:** replace them by their date.
- **Flow alarms:** the switch on each G1902 goes to the on-call alarms, so a person under a shower at night is noticed.

## 2. Other point-of-use equipment

### 2.1 Extinguishers: NFPA 10 on the round-16 floor

Re-run with PR #318's units (`point_of_use.extinguisher_check`):
- **Class D,** to the nearest fixed unit (75 ft is 22.9 m): glovebox 0.9 m, rePowder 2.2 m, sieving cell 4.0 m, Shuttle 1 2.0 m, Shuttle 2 1.9 m, Aconity MIDI 1.7 m, packaging 1.1 m, DED 1.3 m, EOS M 400-4 0.5 m, the machining cell's chip bins 7.0 m.
- **Class B,** to the nearest ABC unit, an 80-B within 50 ft (15.2 m): fume hood 9.8 m, machining cell 10.3 m, Shuttle 2's opening 7.4 m.
- **Class A:** the farthest floor cell is 19.0 m from an ABC unit, against 22.9 m.

That is 9 B570s (7 on posts, 2 on the MiR250s), two 680Rs and three B456s, all as `safety.md` places them. **Nothing
new is needed.** The machining cell (#367) arrived after the safety PR. Its IPA baths are 10.3 m from rack W's ABC
unit, and its Al and Cu chip bins are 7.0 m from the EOS's B570. One thing to ask Ansul or Amerex before buying more
agent: whether Met-L-X, Super D or Lith-X is listed for aluminium powder.

### 2.2 Dry sand, spills, first aid, the AED

- **Dry sand: 4 covered bins** (a 20 gal galvanized can with lid, two 50 lb bags of kiln-dried sand), each with a long
  aluminium-bronze shovel. They go behind the powder point, west of the EOS, behind the MIDI, and west of the machining
  cell for its chip bins. Source: `facility/zoning-and-safety.md` and the Aluminum Association's F-1.
- **Spill kits: 4.**
  - **Chemical (HazMat drum and Spill-X neutralizers):** behind the fume hood, off the walkway, for the waste station.
  - **Metal powder: 2,** beside the north-west ESD stand and west of the EOS. Each has an aluminium-bronze scoop and
    dustpan, a brush, a lidded steel can, and antistatic bags. The 118EXP vacuums at the powder point are the powder
    kits' real tool. A visible layer on the floor stays a person's job and EHS's (the lab's vacuum SOP).
  - **Oil and coolant:** west of the machining cell.
- **First aid:** OSHA 1910.151(b) asks for "adequate first aid supplies ... readily available". There are **2 ANSI/ISEA
  Z308.1-2021 Class B cabinets** (the class "for more complex or high-risk environments"), on the door's board and the
  powder area's clean-side board. The farthest walk to one is 18.9 m. There is also a burn kit at the clean side, for
  the crucible hour and the furnace.
- **AED: 1, on the door's board,** with a cabinet that alarms. The farthest floor cell is 21.1 m away, an 18 s walk.
  OSHA has no AED standard. OSHA 3185 says "response within 3-5 minutes". Utah Code 53-2d-803 asks the owner to report
  its location to the local dispatch centre within 14 days.

### 2.3 Emergency stops and the robot boundaries

- **Five floor e-stops on one network,** wired through a safety relay into every MiR250's, arm's, Shuttle's and
  machine's stop circuit. The exhaust and O2 monitoring keep running.
  - Locations: the door, the west end (rack W), the east end (rack E), behind the Shuttles (rack N), and the fume
    hood's east side by the south row's walkway.
  - The MiR250s, the UR teach pendants, the Shuttles' operator panels and the machining cell keep their own stops.
  - `facility/zoning-and-safety.md` asks for "one emergency-stop network across the floor". The stops are local and
    hard-wired, so a remote user can't override them.
- **Mark 1 m round each docking position, and keep work stations out of it.** MiR's user guide (10.7, citing EN 1525
  and ISO 3691-4) says:
  - "mark the floor area one meter around the docking marker and the robot when it is at the entry position";
  - "It is not allowed to have work stations in operating hazard zones".
  
  The model's dock tape is 70 mm round the MiR; the 1 m boxes take about 459 ft of yellow/black tape for the 13 docks.
  None of this note's items stands within a dock, a lane or a pivot circle (`place_check`).
- **A pedestrian crossing** across the aisle on the line of the gap between the fume hood and the DED, which is the way
  people walk in from the door. It is marked white, with AMR CROSSING floor signs at each end and a MiR speed and sound
  zone over it in the fleet's map.
- **A blue spot light** on each MiR250 (units 1-3), pointing ahead. It warns someone about to step round a machine's
  corner into a robot's path. Check the light's input range against the MiR's 48 V.
- **The Shuttles' openings** keep Kardex's own guarding (EN 15095; `facility/zoning-and-safety.md`). The machining cell
  keeps its fence and light curtain.

### 2.4 Signs

| Sign | Where | Why |
| --- | --- | --- |
| NFPA 704 placard, 15 in | The people's door, the powder area's clean side, the building's outside door | IFC 2024 5003.5 (Utah since 2026-07-01): "at entrances to locations where hazardous materials are stored, dispensed, used or handled in quantities requiring a permit". The W is for water-reactive powder. EHS or the fire marshal sets the numbers |
| EMERGENCY SHOWER / EYE WASH | Each G1902 (its own), each sink, the bottles | Z358.1 "a highly visible sign" |
| SAFETY GLASSES REQUIRED | The door, the west board, the machining board | OSHA 1910.133 |
| Antistatic coat and wrist strap; no water, no compressed air | Each ESD stand, each powder area's way in | The SDS |
| CAUTION: AGVs AT WORK | The door, the west end | MiR's hazard-zone marking |
| DANGER Class 4 laser, LASER IN USE (lit) | Kept by the LSO, put up during service | ANSI Z136.1: the printers are Class 1 enclosures. Service with the interlocks defeated makes a laser-controlled area with an LSO (LIA) |
| Evacuation map | The door, the west board | OSHA 1910.38's emergency action plan |
| Class D, ABC, O2 | As `safety.md` has them | Already in PR #318 |

### 2.5 What else a facility like this normally has

- **An SDS station:** a QR code to the SDS folder on each board.
- **Shower flow alarms,** in §1.5.
- **Tempered water,** in §6.
- **Cylinder restraints** for the argon manifold: every cylinder chained (IFC 5303.5.3, in `facility/zoning-and-safety.md`).
  The model draws the cylinders without chains.
- **No fire blankets.** Wrapping a person whose clothes carry burning aluminium powder can hold the fire against them,
  and nothing here requires one. Use Class D agent or the shower, never water on the powder itself.
- **Not modelled, and for the building:** exit signs, emergency lighting, fire alarm pull stations and the sprinklers
  (`facility/zoning-and-safety.md`).

## 3. PPE and gowning

### 3.1 Where coats and glasses go on and come off

The model has no walls. **The people's door is ours.** It sits in the south wall, south of the fume hood and the DED,
because #344's footprint puts the offices and support rooms south of the lab floor. People walk north through the
1,128 mm gap between the hood and the DED to the crossing.

- **At the door:**
  - a PPE board with a wall coat rack (10 coats) for the branded lab coats;
  - a safety-glasses dispenser and visitors' over-glasses specs;
  - a triple glove dispenser;
  - the first-aid cabinet and the AED;
  - the NFPA 704 placard, the evacuation map, an e-stop;
  - the sink, beside it.
- **The north-west powder area** (glovebox, powder point, rePowder, sieving cell). No. 32's dirty-side logic:
  - **Clean side, at the west end:** the clean-side board (hooks for the branded coats, which never go into a powder
    area; the wrist-strap and footwear tester with its foot plate; glasses; gloves; the second first-aid cabinet; the
    burn kit; the 704 placard), the sink with its drench hose, and the west G1902.
  - **The line:** a 36 × 45 in tacky mat across the corridor behind the glovebox, the powder area's way in and out. It
    is the route `waste_clip.py`'s person takes to the powder point ("in round the glovebox and along the corridor
    behind the machines").
  - **Dirty side, behind the glovebox against rack N:** the ESD coat stand (4 hooks), the lidded static-dissipative
    glove bin, the wrist-strap plate on a ground stud, and the powder spill kit and sand bin beside it.
  - **Going in:** branded coat off at the west board, test strap and shoes, cross the mat, then ESD coat and strap at
    the stand.
  - **Coming out,** in No. 32's order:
    1. close the containers;
    2. vacuum the coat with the powder point's 118EXP, never compressed air;
    3. coat off with the strap still on;
    4. gloves into the bin;
    5. strap off;
    6. across the mat;
    7. wash at the west sink;
    8. branded coat on.
- **The EOS, the MIDI and the DED** each have a coat stand inside their zone and a mat on the way out. These are
  behind the MIDI, behind the DED, and at the EOS's west end. A coat that has been in one powder area is vacuumed and
  hung there, not carried across the floor.
- **The fume hood:** a splash board on its east side with indirect-vent goggles, a face shield, a neoprene apron and
  long-cuff nitrile gloves, and a glove dispenser.
- **The machining cell:** a board west of its fence with cut-resistant gloves, glasses, earplugs and earmuffs.
- **Cryogens:** gloves, apron and face shield kept with the glovebox's N2 dewar, and a second set with the ICP-MS
  station's argon dewar if it is built.

### 3.2 What each person wears where

| Where | Always | When |
| --- | --- | --- |
| The whole floor | Safety glasses (Z87+), closed shoes, a branded lab coat | |
| A powder area | ESD coat (or FR-and-antistatic coverall), wrist strap to the stand's plate, nitrile gloves | The crucible hour: a face shield and Zetex gloves over them. A hot crucible after a fault: the aluminized set |
| The fume hood | Goggles (D3), long-cuff gloves, apron | Pouring Weck's or acid waste: a face shield too |
| Shuttle 1's opening | Goggles and nitrile gloves while swapping tray A's capped acid vials | |
| The machining cell | Cut-resistant gloves with chips and swarf | Hearing protection while the blow-off or the lathe runs, until a noise survey says otherwise |
| Laser service | Phillips KG5+ (OD 9+ at 950-1000 nm, OD 10+ at 1000-1550 nm: the 976 nm diodes and the 1064-1080 nm fibers) | With the interlocks defeated, under the LSO |
| Liquid nitrogen or argon | Cryo gloves, apron, face shield | Filling or pouring |

**The FR question.** The AlSi10Mg SDS asks for antistatic garments, and the lab's three Portwest AS10 coats meet EN
1149-5 (Portwest also lists EN 61340-5-1). EN 61340-5-1 itself "does not apply to ... flammable liquids, gases, and
powders": for dust, EN 1149-5 is the standard. The AS10s are 65 % polyester, and polyester melts. NFPA 660, whose
2025 edition absorbed NFPA 484, says at 8.3.2 of its second draft that procedures "shall address personal protective equipment (PPE), including
flame-resistant garments, in accordance with the workplace hazard assessment". NFPA 484-2015 (5.3.3.1, via an
unofficial preview) said: "Primary PPE for dust flash fires shall include flame-resistant garments".
- **So the bill budgets an FR-and-antistatic coverall for powder work:** Portwest UFR21, EN 1149-5 and ASTM F1506.
  Only Zoro claims NFPA 2112 for it.
- **That is pending the hazard assessment** (OSHA 1910.132(d)). The AS10s stay as visitors' and spares.
- **A coverall comes off slower than No. 32's front-stud coat.** An NFPA 2112 lab coat (Bulwark KLL6, $77.96) comes off
  like a jacket but isn't rated antistatic. EHS should pick between them.

### 3.3 Quantities for the staffing

`facility/needs.md` (PR #344) has the lab as rendered run by **one person on the weekday day shift** (31 h a week),
and **5-6 FTE** for PR #332's ten alloys a day. Ours:
- two trained people for the first case (cover, and two-person tasks), five of the six working powder in the second;
- up to six visitors at a time.

| Item | As rendered | Ten a day | Basis |
| --- | --- | --- | --- |
| Branded lab coats | 3 (1 bought) | 7 | one a person and a spare |
| FR-and-antistatic coveralls (or ESD coats) | 8 | 14 | two a powder worker (one in use, one being cleaned: No. 32's "three coats is zero spares"), one spare on each of 4 stands |
| Wrist straps | 6 | 9 | one a powder worker, one on each stand |
| Safety glasses | 3 boxes of 10 | 4 | two pairs a person, the dispensers' visitors' stock |
| Over-the-glasses specs | 6 | 6 | visitors |
| Splash goggles / face shields | 4 / 2 | the same | the hood, tray A, the crucible hour |
| Nitrile gloves, boxes of 100 a year | 50 | 300 | about 10 pairs a person-day |
| Tacky-mat cartons (60 sheets) a year | 12 | 17 | 4 mats, peeled once a working day at the busy ones |
| Cut / heat gloves | 6 / 2 pairs | the same | |
| Disposable visitor coats | 25 | 25 | |

## 4. In the model

`setup_lab.build` adds every unit and item after `safety_other`'s, as simple stand-ins. The G1902 is `safety_other`'s
part-by-part model. `VLAB_POINT_OF_USE=0` leaves them out.

Each spot is the nearest to its target that clears all of the following (`point_of_use.place_check`, the same search
as `safety_other.py`'s): every machine, docked MiR250, approach lane and pivot circle, target post, the aisle, the
Shuttles' fronts, every Class D unit and keep-clear area, every `safety_other` unit, the EOS's 2.77 m clear strip, the
south wall, and each other. **All 22 that stand on the floor clear**; the other 10 hang on a wall or lie flat (the mats, the crossing, the bottles, the hood's board and e-stop) or are `safety_other`'s own (the hood's and the east end's G1902s, checked there). They stand where no dock, lane or pivot circle reaches, so the arms'
clips shouldn't meet them. That isn't re-audited here: no chapter was re-rendered, as #452 asked. The next full
render's inline audit is the check. The MIDI's coat stand stands inside the MIDI's floor-cleaning zone, behind the machine where the robot
doesn't reach, and the EOS's and the DED's touch theirs by 60 and 15 mm. `floor_cleaning.py`'s reach wasn't
re-run.

![The props](../out/point_of_use_props.png)

```
python3 point_of_use.py                  # the checks and the bill -> out/point_of_use.json
python3 point_of_use.py plan             # out/point_of_use_plan.png
VLAB_ONLY_TRAYS= xvfb-run -a python3 point_of_use.py top    # out/point_of_use_top.png (a 55 s build)
xvfb-run -a python3 point_of_use.py sheet  # out/point_of_use_props.png
```

## 5. The bill

Counts are for the lab as rendered; "(n for ten a day)" where they change. Rows marked *in PR #318's bill* are carried
from `safety.md` so the total is whole. The building work is our estimate, and a contractor's quote decides it. Basis:
- *published:* read on the vendor's page;
- *list:* Webstaurant's "Retail Price"; it shows its own price only in the cart, about 10 % lower;
- *snippet:* seen only in a search result;
- *estimate:* ours.

| Item | Required or recommended (source) | Count | Where | Needs from the building | Each | Line | Vendor (basis) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **emergency water** | | | | | | | |
| Guardian G1902 combination drench shower and eyewash, stainless bowl, its sign | Required at the fume hood: OSHA 1910.151(c), ANSI/ISEA Z358.1-2014 (R2020) B5 (Weck's: NaOH, strong caustic, immediately adjacent). Recommended (ours) at the west and east ends: the north row without crossing the robot aisle, a second and third unit; the east one becomes required if the ICP-MS station is built (HNO3, HCl). 1 in PR #318's bill; 1 conditional there; 1 new. | 3 | fume hood (in PR #318); east end, at the ICP-MS station's spot (PR #318 drew it only with the station); west end against rack W (new) | 1-1/4 in tempered water at 30 psi, 20 gpm shower + 0.4 gpm eyewash at once; a floor drain (ours) | $968 | $2,903 | [Webstaurant (Global Industrial $1,025.81)](https://www.webstaurantstore.com/guardian-equipment-g1902-safety-station-with-eyewash-and-stainless-steel-bowl/436G1902.html) (list) |
| Thermostatic mixing valve for a shower + eyewash, Guardian G6040, in a cabinet | Required: ANSI/ISEA Z358.1-2014 (R2020) 'tepid flushing fluid' (60-100 F). Safety_other.py priced its predecessor at $994. | 3 | on each G1902's supply | hot water at 140 F and cold | $1,073 | $3,219 | [Webstaurant](https://www.webstaurantstore.com/search/guardian-g6040.html) (list) |
| Floor drain under each shower, a 36 in green square kept clear | Recommended (ours): ANSI doesn't require one (Minnesota DLI: 'not required unless special hazards are noted'); here the special hazard is metal powder that makes hydrogen with water (H261), so 1,100 L in 15 min needs somewhere to go. | 3 | under each G1902 | a trench in the slab to the sanitary line, a trap primer | $3,000 | $9,000 | a plumbing contractor (estimate) |
| Shower flow alarm: 1-1/4 in flow switch, strobe, 100 dB horn, contacts for remote monitoring, Guardian AP275-705 | Recommended (ours): the lab runs lights-out with one person, so a person under a shower may have nobody near; the switch's contacts go to the on-call alarms (facility/zoning-and-safety.md, 'alarms go to people on call'). | 3 | on each G1902 | 120 VAC, a signal pair to the alarm panel | $1,941 | $5,822 | [Webstaurant](https://www.webstaurantstore.com/search/guardian-ap275.html) (list) |
| Hands-free stainless hand-wash sink, knee valve, wall mounted | Recommended: the AlSi10Mg SDS 7.1 'Wash hands and face thoroughly after working with material'; No. 32's doffing order ends with a hand wash on the clean side. | 2 | the powder area's clean side (west end, rack W) and the people's door | hot, cold, a drain | $376 | $752 | [Global Industrial](https://www.globalindustrial.com/p/stainless-steel-hands-free-wall-mount-sink-14-x-10-x-5-deep) (snippet) |
| Guardian G5022 deck-mounted drench hose, two heads, on each sink | Recommended (No. 18: Guardian, which doesn't drip). Guardian rates its two-head units to ANSI/ISEA Z358.1-2014 (R2020) 'as both an eyewash and a drench hose' (0.4 gpm, not an eye/face wash); a drench hose supplements a plumbed unit and can't replace it. | 2 | on each sink | tempered water (the valve below) | $450 | $900 | [Global Industrial](https://www.globalindustrial.com/p/eye-wash-drench-hose-unit-deck-mounted-g5022) (published) |
| Thermostatic mixing valve for an eyewash, Guardian G6020 | Required for the drench hoses to count as eyewashes: ANSI/ISEA Z358.1-2014 (R2020) 'tepid'. | 2 | under each sink | hot and cold | $583 | $1,166 | [Webstaurant](https://www.webstaurantstore.com/search/guardian-g6020.html) (list) |
| Two-bottle personal eyewash station (saline) | Recommended, supplemental only (ANSI/ISEA Z358.1-2014 (R2020): personal wash units support, don't replace, a plumbed unit): a first flush at either Shuttle opening on the way to a G1902. | 1 | Shuttle 1's east side at the mouth of the gap between the Shuttles, 1.1-1.5 m up | none; bottles replaced by their date | $100 | $100 | Uline, Grainger and others (not checked) (estimate) |
| EMERGENCY SHOWER / EYE WASH sign, aluminium, 10 x 14 in (for the sinks and the bottles; each G1902 comes with its own) | Required: ANSI/ISEA Z358.1-2014 (R2020) 'a highly visible sign'. | 3 | over each sink, over the bottles | none | $31.61 | $95 | [Airgas](https://www.airgas.com/product/Safety-Products/Area-Protection/Safety-Signs/p/A81MFSD550VA) (snippet) |
| Eyewash inspection tags, pack of 25 | Required in effect: ANSI/ISEA Z358.1-2014 (R2020) weekly activation, annual inspection (the tag is the record). | 1 | one per unit | none | $44.00 | $44 | [Uline](https://www.uline.com/BL_1411/Eyewash-Station-Inspection-Tags) (published) |
| **building work** | | | | | | | |
| Tempered water: a dedicated electric storage heater, about 120 gal at 140 F with 18 kW of recovery, for one shower's 15 min at a time | Required in effect: one G1902's shower needs 300 gal of 85 F water in 15 min, about 117 gal of it 140 F (ours); a building's domestic heater won't do. A tankless unit would need about 100 kW for 20 gpm in a Utah winter (Eemax's 41 kW shower unit gives about 14 F of rise at 20 gpm). | 1 | the mechanical room, nearest the west end | a 480 V three-phase circuit of about 25 A; cold water in | $9,000 | $9,000 | a plumbing contractor (estimate) |
| Plumbing runs: hot and cold (or tempered) water to each fixture, drains for the sinks | Required for the fixtures above. | 5 | three G1902s, two sinks (the hood's G1902 is already in PR #318's plan, unpriced there) | from the mechanical room, down from the roof steel as safety_other draws it; never over powder | $2,500 | $12,500 | a plumbing contractor (estimate) |
| The e-stop network: a safety relay, cable to each station, wiring into the MiR250s' and machines' stop circuits | Recommended: facility/zoning-and-safety.md 'one emergency-stop network across the floor'; ANSI/A3 R15.06 and R15.08 risk assessments; a local, hard-wired stop a remote user can't override. | 1 | a panel by the door; cable in the trays | 24 VDC, safety-rated inputs | $2,750 | $2,750 | an electrical contractor (estimate) |
| **fire** | | | | | | | |
| Class D: 9 Amerex B570s (7 on posts, 2 on the MiR250s), 2 Amerex 680Rs, 2 Super D pails, posts, signs, the 811 brackets *(in PR #318's bill)* | Required: NFPA 10 6.5 and OSHA 1910.157(d), Class D within 75 ft of travel; every powder station 0.5-4.0 m on the round-16 floor, the machining cell's chip bins 7.0 m (re-run here). Carried, not redone. | 1 | notes/safety.md | none | $34,500 | $34,500 | notes/safety.md's bill (published) |
| Ordinary extinguishers: 3 Amerex B456 (10 lb ABC) on the racking, clamps, signs *(in PR #318's bill)* | Required: NFPA 10 Tables 6.2.1.1 and 6.3.1.1; re-run on the round-16 floor: farthest floor cell 19.0 m (75 ft is 22.9 m); the Class B hazards 7.4-10.3 m (the machining cell's IPA baths 10.3 m, Shuttle 2's Form Wash 7.4 m, the hood 9.8 m; 50 ft is 15.2 m). Carried; no new unit needed. | 1 | notes/safety.md | none | $444 | $444 | notes/safety.md's bill (published) |
| Covered dry-sand bin (20 gal galvanized can with lid, two 50 lb bags of kiln-dried sand) and a long-handled non-sparking shovel (aluminium bronze) | Recommended: facility/zoning-and-safety.md ('covered bins of dry sand (finer than 20 mesh) with long non-sparking shovels'), the Aluminum Association's F-1 p. 7. Behrens 1211 can $37.99; Quikrete commercial sand $9.99 a bag; Ampco S-81FG $311.99. | 4 | behind the powder point; west of the EOS; behind the MIDI; west of the machining cell (its Al and Cu chips) | none | $370 | $1,480 | [Zoro (can, shovel), Tractor Supply (sand)](https://zoro.com/ampco-safety-tools-standard-step-round-point-shovel-aluminum-blade-45-14-in-l-yellow-fiberglass-handle-s-81fg/i/G2709567) (snippet) |
| Oxygen monitors: 8 PureAire 99028 with strobes, posts, signs *(in PR #318's bill)* | Recommended (IFC 5307.2 accepts an O2 alarm where approved; facility/zoning-and-safety.md). Carried, not redone. | 1 | notes/safety.md | 24 VDC | $21,760 | $21,760 | notes/safety.md's bill (published) |
| **spills and first aid** | | | | | | | |
| Chemical spill kit, 20 gal drum, HazMat (absorbs 11 gal): New Pig KIT311 | Recommended: a chemical hygiene plan's spill response (OSHA 1910.1450); facility/zoning-and-safety.md 'spill kits'. | 1 | behind the fume hood, off the walkway (the waste station) | none | $420 | $420 | [Zoro](https://zoro.com/pig-pig-spill-kit-chemhazmat-white-kit311/i/G7875393) (snippet) |
| Acid, caustic and solvent neutralizers: Ansul Spill-X 78774 | Recommended: Weck's (NaOH, KMnO4), the acid aqueous waste, IPA. | 1 | with the chemical kit | none | $812 | $812 | [Spill911](https://spill911.com/products/ansul-78774) (published) |
| Metal-powder spill kit: a non-sparking scoop (Ampco S-43) and dustpan (Ampco D-50), a natural-bristle brush, a lidded steel can; antistatic bags (1,000, shared) | Recommended: the AlSi10Mg SDS 6.3 (no compressed air; an explosion-proof vacuum, which the powder point already has), non-sparking tools (AA F-1). Bags: Uline S-6597, $189 per 1,000, one carton for both; brush ours. | 2 | beside the north-west ESD stand; west of the EOS | none | $430 | $860 | [Zoro (scoop, pan, can)](https://zoro.com/ampco-safety-tools-handsugar-scoop-3-x-8-nonsparking-s-43/i/G3183722) (snippet) |
| Antistatic poly bags, 12 x 12 in, 4 mil, 1,000 | Recommended (with the powder kits). | 1 | the powder kits | none | $189 | $189 | [Uline](https://www.uline.com/Product/Detail/S-6597/Anti-Static-Poly-Bags/12-x-12-4-Mil-Anti-Static-Poly-Bags) (published) |
| Universal (oil and coolant) spill kit, 20 gal drum: Uline S-18303 | Recommended: the lathe's way oil and coolant. | 1 | west of the machining cell | none | $230 | $230 | [Uline](https://www.uline.com/Product/Detail/S-18303/Universal-Spill-Kits/Universal-Drum-Spill-Kit-20-Gallon) (published) |
| First aid cabinet, ANSI/ISEA Z308.1-2021 Class B, 50 people: First Aid Only 91376 | Required: OSHA 1910.151(b) 'adequate first aid supplies shall be readily available'; Class B is for 'more complex or high-risk environments'. | 2 | on the door's board and the powder area's clean-side board; farthest walk to one 18.9 m | none | $366 | $732 | [Global Industrial](https://www.globalindustrial.com/p/fao-smartcompliance-large-metal-first-aid-cabinet-w-medications-ansi-b) (published) |
| Burn kit: Uline H-4172 | Recommended: the crucible hour, the furnace and quench. | 1 | the powder area's clean-side board | none | $56.00 | $56 | [Uline](https://www.uline.com/Product/Detail/H-4172/First-Aid/Uline-Burn-Kit-Single-Use) (published) |
| AED, fully automatic: ZOLL AED Plus | Recommended: OSHA has no AED standard; OSHA 3185 'response within 3-5 minutes'; Utah Code 53-2d-803 asks the owner to report its location to the local dispatch centre within 14 days. | 1 | on the door's board; the farthest floor cell an 18 s walk away (21.1 m) | none (batteries, pads by date) | $2,584 | $2,584 | [Quill](https://www.quill.com/zoll-aed-plus-fully-automatic-defibrillator-8000-004007-01/cbs/55477662.html) (published) |
| AED wall cabinet with door alarm and strobe | Recommended. | 1 | the door's board | batteries | $476 | $476 | [Northern Safety](https://www.northernsafety.com/Product/285753/ZOLL-AED-PlusStandard-Metal-Wall-Cabinet-with-Red-Strobe-Light) (published) |
| AED 3-way projecting sign | Recommended. | 1 | over the cabinet | none | $28.00 | $28 | [Uline](https://www.uline.com/Product/Detail/S-21990/Warehouse-Signs/Projecting-Sign-AED-3-Way) (published) |
| **robots and signs** | | | | | | | |
| Emergency-stop station: yellow box, 40 mm red mushroom, turn to release, 2 NC (Schneider XALK178FH7), on a post or a wall | Recommended: one e-stop network across the floor (facility/zoning-and-safety.md); the MiR250s, the arms, the Shuttles and the machines each keep their own. | 5 | the door; the west end (rack W); the east end (rack E); behind the Shuttles (rack N); the fume hood's east side | the network's cable | $108 | $541 | [Standard Electric Supply](https://www.standardelectricsupply.com/2272000-Schneider-Electric-XALK178FH7) (published) |
| Yellow/black floor tape, 3 in x 100 ft (Mighty Line): 1 m round each docking position | Recommended: the MiR250 user guide 10.7: 'mark the floor area one meter around the docking marker and the robot when it is at the entry position'; 'it is not allowed to have work stations in operating hazard zones' (EN 1525, ISO 3691-4). | 5 | 13 docks: a 2.8 x 2.58 m box each, 459 ft in all | none | $153 | $765 | [Uline](https://www.uline.com/Product/Detail/S-21259Y~B/Mighty-Line-Deluxe-Safety-Tape/Mighty-Line-Deluxe-Safety-Tape-3-x-100-Yellow-Black) (published) |
| White floor tape, 3 in x 100 ft, for the pedestrian crossing | Recommended (ours). And a MiR speed and sound zone over it in the fleet's map. | 1 | across the aisle on the walkway's line (x 2.67 m) | none | $153 | $153 | Uline (yellow/black price; white not checked) (estimate) |
| AMR CROSSING floor sign | Recommended. | 2 | each end of the crossing | none | $18.50 | $37 | [Creative Safety Supply](https://www.creativesafetysupply.com/amr-crossing-yellow-with-icon-diamond-floor-sign/) (published) |
| Blue pedestrian-warning spot light for each MiR250 (units 1, 2 and 3) | Recommended (ours): warns someone stepping into a robot's path round a machine's corner. | 3 | on each MiR250's top module, pointing ahead | the MiR's 48 V (check the light's input range: its listing says both 10-80 and 10-48 V) | $83.95 | $252 | [Global Industrial](https://www.globalindustrial.com/p/best-value-led-forkli-pedestrian-safety-warning-light) (published) |
| CAUTION: AGVs AT WORK sign (ANSI) | Recommended. | 2 | the door; the west end | none | $18.99 | $38 | [Creative Safety Supply](https://www.creativesafetysupply.com/autonomous-guided-vehicle-signs/) (published) |
| NFPA 704 placard, 15 in rigid | Required where the fire code official asks: IFC 2024 5003.5 (Utah since 2026-07-01), at entrances where hazardous materials are stored, used or handled in quantities requiring a permit; the W for water-reactive powder (facility/zoning-and-safety.md). The ratings come from the fire marshal or EHS, not from us. | 3 | the people's door; the powder area's clean-side board; the building's outside door | none | $91.69 | $275 | [Pollard Water](https://www.pollardwater.com/product/accuformnmc-15-in-plastic-nfpa-safety-placard-azfd515xt/_/R-7624487) (snippet) |
| SAFETY GLASSES REQUIRED sign, aluminium | Required in effect: OSHA 1910.133 once the hazard assessment calls for eye protection; the sign tells visitors. | 3 | the door; the west board; the machining cell's board | none | $32.00 | $96 | [Uline](https://www.uline.com/Product/Detail/S-9962A/Workplace-Signs/Safety-Glasses-Required-Sign-Aluminum) (published) |
| ESD / powder area sign: ANTISTATIC COAT AND WRIST STRAP, NO WATER, NO COMPRESSED AIR | Recommended: the AlSi10Mg SDS (antistatic garments; no water; no compressed air). $7-154 by size and material. | 4 | on each ESD stand | none | $30.00 | $120 | [ComplianceSigns (custom wording)](https://www.compliancesigns.com/pd/attention-esd-protected-area-observe-precautions-sign-nhe-18187) (estimate) |
| DO NOT USE WATER ON FIRES IN THIS AREA sign, aluminium | Recommended: the SDS ('not with water'); facility/zoning-and-safety.md. | 4 | each powder area's way in | none | $19.67 | $79 | [MySafetySign](https://www.mysafetysign.com/safety-signs/do-not-use-water-on-fires-sign/saf-sku-s-1659) (snippet) |
| Laser service kit: 2 DANGER Class 4 laser signs and a lighted LASER IN USE sign | Recommended: ANSI Z136.1 (via LIA): the printers are Class 1 enclosures, but service with the interlocks defeated makes a Class 4 laser-controlled area with an LSO. | 1 | kept by the LSO; put up at the EOS, MIDI, DED or Meltio cell during service | 120 VAC for the lighted sign | $239 | $239 | [SafetySign.com, Phillips Safety](https://phillips-safety.com/shop/laser/laser-safety-signs/laser-in-use-led-laser-warning-sign/) (published) |
| Evacuation map, printed and framed | Recommended: OSHA 1910.38's emergency action plan. | 2 | the door; the west board | none | $30.00 | $60 | local print shop (estimate) |
| **PPE and gowning** | | | | | | | |
| Wall coat rack for 10 coats with a shelf (Uline H-2515S), on the board | Recommended: where lab coats go on and come off at each way in. | 2 | the door's board (lab coats); the west board (the branded coats, which never go into a powder area: No. 32) | none | $190 | $380 | [Uline](https://www.uline.com/Product/Detail/H-2515S/Clothing-Racks-and-Accessories/Wall-Mounted-Coat-Rack-24) (published) |
| PPE board: two strut posts on base plates, a 1.3 x 1.15 m panel | Recommended (ours). | 3 | the door; the west end; the machining cell | none | $150 | $450 | ours (estimate) |
| Fume hood splash board: goggles, face shield, apron, long-cuff gloves | Recommended. | 1 | the fume hood's east side | none | $80.00 | $80 | ours (estimate) |
| Safety glasses dispenser, acrylic, 14 pairs (Uline H-4157) | Recommended. | 3 | the door; the west board; the machining board | none | $88.00 | $264 | [Uline](https://www.uline.com/Product/Detail/H-4157/Safety-Glasses/Safety-Glasses-Dispenser-14-x-6-1-2-x-8) (published) |
| Triple glove-box dispenser, acrylic (Uline H-1648) | Recommended. | 4 | the door; the west board; the machining board; the fume hood | none | $51.00 | $204 | [Uline](https://www.uline.com/Product/Detail/H-1648/Latex-Gloves/Glove-Dispenser-Triple-Acrylic) (published) |
| Safety glasses, Z87+ (Uvex Genesis S3200), box of 10 | Required: OSHA 1910.133 (eye protection to ANSI Z87.1 where the hazard assessment finds an eye hazard: every part of this floor). | 3 (4 for ten a day) | the dispensers: two pairs a person (P), visitors' stock | none | $136 | $407 | [PK Safety](https://pksafety.com/products/uvex-genesis-lightweight-comfort-safety-glasses-s320-10-box) (snippet) |
| Over-the-glasses visitor specs (Uvex Ultra-spec 2001 OTG) | Required for visitors who wear glasses (OSHA 1910.133(a)(3)). | 6 | the door's dispenser | none | $9.49 | $57 | [Fullsource](https://www.fullsource.com/uvex-ultra-spec-safety-glasses) (snippet) |
| Indirect-vent splash goggles, Z87.1 D3 (Uvex Stealth S3960HS) | Required for pouring or swapping corrosives: OSHA 1910.133; Z87.1-2020 'D3' splash, its selection guide 'goggles with indirect ventilation'. | 4 | two at the fume hood; two with tray A's acid vials (Shuttle 1) | none | $23.00 | $92 | [Uline](https://www.uline.com/Product/Detail/S-18416/Safety-Glasses/Uvex-Stealth-Safety-Goggles) (published) |
| Face shield with headgear, Z87.1+ (Uvex Bionic S8510) | Required over goggles for splashes and hot work (OSHA 1910.133). | 2 | the fume hood; the powder area's clean-side board (the crucible hour) | none | $35.59 | $71 | [Zoro](https://zoro.com/honeywell-uvex-bionic-face-shield-matte-black-frame-clear-lens-s8510/i/G111418043) (snippet) |
| Chemical apron, neoprene | Recommended (Weck's, the acid waste). | 1 | the fume hood's splash board | none | $35.00 | $35 | not checked (estimate) |
| Long-cuff chemical gloves, 13 in nitrile (Ansell Sol-Vex 37-175), 12 pairs | Required: OSHA 1910.138 (chemical burns). | 1 | the fume hood | none | $33.00 | $33 | [Global Industrial](https://www.globalindustrial.com/p/117275-9-sol-vex-unsupported-nitrile-line-37-175-9) (published) |
| Nitrile exam gloves, 4 mil, box of 100 (a year's use: about 10 pairs a person-day) | Required: OSHA 1910.138. | 50 (300 for ten a day) | the four glove dispensers | none | $17.00 | $850 | [Uline](https://www.uline.com/BL_1019/Uline-Exam-Grade-Nitrile-Gloves) (published) |
| Cut-resistant gloves, ANSI/ISEA 105 A4 (Ansell HyFlex 11-738), pair | Required: OSHA 1910.138 (cuts): chips and swarf, the EDM's wire, the sieves' mesh. | 6 | the machining board | none | $13.39 | $80 | [Zoro](https://www.zoro.com/ansell-cut-resistant-coated-gloves-a4-cut-level-nitrilepolyurethane-10-1-pr-11-738/i/G5579003/) (snippet) |
| Heat-resistant gloves, 14 in ZetexPlus (Chicago Protective 234-ZP), pair | Required: OSHA 1910.138 (thermal burns): the crucible hour, the furnace and quench. | 2 | the powder area's clean-side board | none | $79.99 | $160 | [Zoro](https://zoro.com/chicago-protective-apparel-heat-resistant-gloves-zetexplus-tan-pr-234-zp/i/G6429814) (snippet) |
| Cryogen set: Tempshield mid-arm cryo gloves, cryo apron, cryo face shield | Required for filling or pouring liquid nitrogen or argon: OSHA 1910.132, 1910.138. | 1 | with the glovebox's N2 dewar (a second with the ICP-MS station's argon dewar) | none | $632 | $632 | [Thermo Fisher, CP Lab Safety](https://www.thermofisher.com/order/catalog/product/189440) (published) |
| Aluminized set for molten metal: 30 in jacket (Tillman 8230), gloves (Tillman 993), hood with gold window (NSA H58NLHG) | Recommended for abnormal events only: no one pours metal here (the rePowder melts in its argon chamber, the arms change the crucible); a person reaching a hot crucible after a fault wears it. | 1 | by the rePowder, on the clean-side board | none | $858 | $858 | [Zoro, Cyberweld, PK Safety](https://www.zoro.com/tillman-2x-30in-ack-jkt-82302x/i/G3231831/) (snippet) |
| Antistatic and flame-resistant coverall for powder work (Portwest UFR21: EN 1149-5, ASTM F1506, ATPV 8.5) | Recommended pending the hazard assessment: NFPA 660 (which replaced NFPA 484) 8.3.2, 'flame-resistant garments, in accordance with the workplace hazard assessment'; the AlSi10Mg SDS asks for antistatic garments. The three Portwest AS10 coats the lab has (EN 1149-5, $47.39) are antistatic, 65 % polyester, not FR. Its NFPA 2112 claim is Zoro's, not Portwest's; Bulwark KLL6 is an NFPA 2112 lab coat ($77.96) not rated antistatic. | 8 (14 for ten a day) | two a powder worker, one spare on each ESD stand | none | $107 | $856 | [Zoro](https://www.zoro.com/portwest-fr-antistatic-coverall-l-99-cotton-1-carbon-fiber-7-oz-fabric-weight-navy-large-ufr21/i/G401932372) (snippet) |
| ESD wrist strap with 6 ft coil cord, 1 MOhm (Desco 09100) | Recommended: No. 32 (the strap stays on while the coat comes off; the AlSi10Mg SDS's static control). | 6 (9 for ten a day) | one a powder worker, one on each ESD stand's ground plate | a ground stud at each stand | $25.11 | $151 | [TestEquity](https://www.testequity.com/product/211ST9100-09100) (snippet) |
| Wrist strap and footwear tester with foot plate (Desco 19282) | Recommended: test before going in. | 1 | the powder area's clean-side board | 9 V battery | $510 | $510 | [TestEquity](https://www.testequity.com/category/Static-Control/Static-Monitors-And-Testers/Wrist-Strap-And-Footware-Testers/548ST282-19282) (snippet) |
| Tacky mats, 36 x 45 in, 60-sheet carton (Uline H-1239), a year's use | Recommended: Bartosz (9/17 call), No. 32: 'anybody leaving the room with powder on their shoes leaves it on the mat'. | 12 (17 for ten a day) | on each powder area's way out: behind the glovebox, the EOS, the MIDI, the DED | none | $89.00 | $1,068 | [Uline](https://www.uline.com/BL_1762/Clean-Mats) (published) |
| ESD coat stand: 4 hooks on a frame, its ground plate | Recommended: No. 32 (hang the coat on the dirty side of the line). | 4 | behind the glovebox (rack N); the EOS's west end; behind the MIDI; behind the DED | a ground stud | $200 | $800 | ours (estimate) |
| Lidded static-dissipative glove bin | Recommended: No. 32 ('dirty gloves don't cross the line'). | 4 | on each ESD stand | none | $80.00 | $320 | [Uline H-5847 (no lid), Multicomp Pro 20 L (lid)](https://www.uline.com/BL_1537/ESD-Safe-Trash-Can) (estimate) |
| Branded lab coat (Genius Lab Gear Louis, embroidered) | Recommended: the general coat outside the powder areas (No. 32). One is already bought (No. 32). | 3 (7 for ten a day) | the door's rack | none | $87.95 | $264 | [Genius Lab Gear](https://geniuslabgear.com/collections/lab-coats) (published) |
| Disposable visitor lab coats, polypropylene, box of 25 (Uline S-10483) | Recommended. | 1 | the door's rack | none | $39.00 | $39 | [Uline](https://uline.com/Product/Detail/S-10483L/Disposable-Clothing/Uline-Economy-Lab-Coat-with-1-Pocket-Snap-Front-Large) (snippet) |
| Laser safety eyewear, OD 9+ at 950-1000 nm and OD 10+ at 1000-1550 nm (Phillips Safety KG5+ 9014) | Required for service with the beam reachable: ANSI Z136.1 (eyewear labelled with OD and wavelength); the LSO's. The vendors' field engineers bring their own. | 2 | kept by the LSO | none | $290 | $580 | [Phillips Safety](https://phillips-safety.com/shop/laser/laser-safety-glasses/kg5-glass-filters/kg5-laser-safety-glasses-9014-2/) (published) |
| Earplug dispenser (Howard Leight LS-500) and a 500-pair refill; 2 earmuffs (Peltor Optime 105) | Recommended until a noise survey: OSHA 1910.95(c) at 85 dBA (8 h TWA); no published figure for a Haas ST-10; open blow guns 'in excess of 100 dBA' (EXAIR). Ours: an engineered blow-off nozzle (and 1910.242(b)'s 30 psi). | 1 | the machining board | none | $462 | $462 | [Uline](https://www.uline.com/Product/Detail/H-5103/Earplug-Dispensers/Leight-Source-LS-500-Earplug-Dispenser) (published) |

**Total: about $125,180**, of which $56,704 is already in PR #318's safety bills (the Class D units, the ABC units, the O2 monitors) and **$68,476 is new here**. By group: emergency water $24,002; building work $24,250; fire $58,184 (all but the sand bins' $1,480 carried); spills and first aid $6,387; robots and signs $2,655; PPE and gowning $9,703. For ten alloys a day, where the PPE that scales with people grows, about $131,080. The building work, about a fifth of it, is our estimate.

## 6. For PR #344: what changes in the building's requirements

`facility/needs.md`'s table says, for **Water and drains**: "an eyewash and safety shower; under 100 L a week of
process water (polisher, quench, EDM top-up); no process drain". Its §4 says: "The real water need is a plumbed eyewash
and safety shower, tested weekly in #318's upkeep model, plus restrooms." Suggested replacement, for that PR to take
in:

> **Water and drains:** three plumbed emergency shower and eyewash units (Guardian G1902: one at the fume hood, one at
> each end of the floor) and two hand-wash sinks with drench hoses (the powder exits and the door), all on **tempered
> water** (ANSI Z358.1: 60-100 F). One shower runs 20 gpm for 15 minutes, 300 gal at 85 F, about 117 gal of it 140 F
> water, so the units need a **dedicated heater of about 120 gal at 140 F** with 18 kW of recovery and a 480 V circuit
> of about 25 A, three-phase. A tankless unit for 20 gpm would need about 100 kW in a Utah winter. Add **a floor drain under each
> shower** (three), trenched to the sanitary line: ANSI doesn't require them, but 1,100 L landing near metal powder
> needs somewhere to go. Add **drains at the two sinks**. Weekly activation adds a few hundred litres a week. Bring
> **no water line over a powder station or the Shuttles' powder trays**: drops come down from the roof steel at each
> unit. Still under 100 L a week of process water, and still no process drain.

The other rows it touches:
- **Electrical:** add the tempered-water heater (about 18 kW), the shower flow alarms, and the e-stop network's safety
  relay.
- **Building work in §9's site checklist:** the slab must take trenches for three floor drains, and "a slab we may cut"
  is already one of #344's filters.

## Open

- **For BYU EHS:**
  - whether a strong-acid hazard at the openings is really avoided by the vial rule;
  - whether the west G1902 or the cheaper G1760 eye/face wash is wanted there;
  - FR-and-antistatic coveralls or AS10 coats, after the hazard assessment;
  - the NFPA 704 numbers;
  - whether floor drains are wanted, and where they go;
  - a noise survey of the machining cell.
- **For BYU Facilities (or a landlord's plumber):** tempered water at 20 gpm, five fixture drops, three floor drains.
- **For MiR:** the 1 m hazard-zone marking where two docks share floor (the Shuttles' openings, the rePowder and the
  sieving cell), and speed and sound zones at the crossing.
- **For Ansul or Amerex:** whether their Class D agents are listed for aluminium powder.
- **Not drawn:** a door or a wall anywhere. The people's door is ours, and so are the powder areas' lines. A real
  building's rooms would move both, and the walks would need re-running.

## Sources

- ANSI/ISEA Z358.1-2014 (R2020), via ISHN: https://www.ishn.com/articles/105549-ansiisea-z3581--2014-emergency-eyewash-and-shower-equipment;
  Appendix B5 (2004) via ILPI: https://www.ilpi.com/dchas/2007/20070411a.html, https://www.ilpi.com/dchas/2005/20051201a.html;
  Minnesota DLI: https://www.dli.mn.gov/sites/default/files/pdf/emergency_eyewashes_showers.pdf; Guardian's ANSI
  checklists: https://www.gesafety.com/ansi/ansi_stations.shtml, https://www.gesafety.com/ansi/ansi_drench.shtml
- OSHA 29 CFR 1910.151: https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.151; 1910.132, .133, .138,
  .95, .242 at https://www.ecfr.gov/current/title-29/; OSHA 3185 (AEDs): https://www.osha.gov/sites/default/files/publications/osha3185.pdf
- NFPA 10 (2022) travel distances, NFPA's fact sheet: https://ehs.ucf.edu/wp-content/uploads/sites/3/2025/08/SB041-Fire-Extinguisher-Fact-Sheet-II.pdf
- NFPA 660 (2025) Second Draft Report: https://docinfofiles.nfpa.org/files/AboutTheCodes/660/660_F2024_CMD_FUN_SD_SRReport.pdf
- IFC 2024 5003.5 as Utah adopts it: https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions
- Utah Code 53-2d-803 (AEDs): https://le.utah.gov/xcode/Title53/Chapter2D/C53-2d-S803_2023050320240701.html
- ANSI/ISEA Z308.1-2021: https://safetyequipment.org/wp-content/uploads/2022/12/Just-the-Facts-flyer.pdf;
  https://www.unmc.edu/ehs/_documents/occ_health/first_aid_kit_guideline.pdf
- MiR250 user guide 1.2, 10.7: https://jk.solemedia.de/fileadmin/daten/Bilder/Intralogistik/MiR_Transportsystem/MiR100_MiR200/mir250_user_guide_12_en.pdf
- EN 1149-5 and EN IEC 61340-5-1 scopes: https://www.evs.ee/en/evs-en-1149-5-2018, https://www.evs.ee/en/evs-en-iec-61340-5-1-2024
- ANSI Z87.1-2020 (public copy): https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ansi.isea.z87.1.2020.pdf; ANSI/ISEA 105
  cut levels: https://www.ishn.com/articles/104132-new-glove-testing-standards
- Laser eyewear OD and labelling: https://www.osha.gov/otm/section-3-health-hazards/chapter-6; LIA on LSOs:
  https://www.lia.org/resources/laser-safety-information/laser-safety-officer/do-i-need-an-lso
- Noise: UK HSE https://www.hse.gov.uk/engineering/noise.htm; EXAIR https://blog.exair.com/tag/excessive-noise/
- The lab's own: the AlSi10Mg SDS in this repo; No. 18 (Guardian drench hose, KOH); No. 32 (ESD coats, the doffing
  order, Bartosz's tacky mats); `facility/needs.md` and `facility/zoning-and-safety.md` on PR #344 (`13e3002`);
  `notes/safety.md`, `notes/waste.md`, `notes/floor_cleaning.md`, `notes/lab_r16.md`.
- Every vendor link is in the bill (§5).
