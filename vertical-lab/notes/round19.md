# Round 19: the safety batch's last pieces (#303, PR #318, 2026-12-01)

Sterling on #318 (2026-12-01): "round 19: finish the safety batch's last pieces." Five items, from round 18's summary,
PR #489's comment (the small high-bay layouts) and PR #331's per-tray pass:

1. The clips that build their own floor: `lab_props` in `atom_base.build`, the turnaround's eight clips drawn again
   with its MiR parks checked against the props; the same for floor cleaning, ICP-MS, the machining cell and the
   scale-up wherever the lab's floor is in frame, each passing its own frame audits; chapter 5's GIF redrawn.
2. PR #489's placement clashes in `safety/placements/`: the 3,000 ft² SDS station in the gas bank's run; exit W's
   leaf over the grade-level door; `visitors.tsv`'s gallery glass across the aisle's west end. Egress and clearance
   checks re-run.
3. Hydrogen heads: one count per layout, in `safety/handoffs.md` for #344 and #489.
4. From PR #331: the GXT5s' N bundles, Eaton's 9PX3000RTN-L against tray D, 28 stream cameras not 26, and Kardex
   question 7 (a second side-wall window in each exhausted slot) agreeing with `safety/README.md` and
   `notes/coupling.md`, with the CombiTac's 75 mm stroke.
5. The long-form rebuilt, on YouTube unlisted, saying what it supersedes; `handoffs.md`'s PR #390 table refreshed.

## 1. The clips that build their own floor

Round 18 drew the lab's floor props into chapters 2 and 3 with [`../lab_props.py`](../lab_props.py) and left the other
own-floor clips for this round. What each one shows of the lab's floor decides what it takes:

| Clip | Its floor | What it takes now |
| --- | --- | --- |
| The turnaround's eight clips (`atom_base.build`) and the base cameras' atomizer half | a 9 x 7 m patch of the lab's floor round the rePowder | the props round the machine (`atom_base.LAB_PROPS_BOX`, x -6,800 to -2,300, y -2,400 to 1,250): #379's fire point (the B570 on its post, the 680R, the Super D pail), the batch's kit board on the post, the rePowder's gas panel and O2 post, lockout station B, the earplug case and #369's powder point. Not the glovebox's, the sieving cell's or Shuttle 1's posts and plates: the scene draws none of those machines, so they would stand by nothing |
| The vacuum clip (`atom_vacuum`) | the same | the same less the powder point: the clip has #353's own vacuum station in front of the machine, which stands in for it (three vacuums in a shot otherwise; `notes/waste_clip.md` says where each is) |
| Floor cleaning, the person's spill (`floor_clean_people`, on `floor_clean_still.build`) | the lab's floor from the glovebox's end to Shuttle 1, with the rePowder, the sieving cell and Shuttle 1 | the props from the 680R to the gap between the Shuttles (`floor_clean_still.LAB_PROPS_BOX`), in place of round 16's copy of the fire point; the hose from the Al vacuum and the person's clearance check now keep out of each prop's plan box (`lab_props.rects`) |
| Floor cleaning, #369's night pass (`floor_pass.py`, a plan view) | the whole floor plan, `floor_cleaning.Floor` | every floor prop as an obstacle in the floor model (below) |
| The machining cell (`machining_cell.py`) | its own 4.4 x 5.5 m patch, the lab's floor where the cell stands | the batch's AirGradient on the cell's fence by its dock (#486); not the battery pail at the patch's north edge, which stands behind a charger the clip doesn't draw |
| ICP-MS (`icpms.py`) | a studio floor in the station's own frame: the station has no spot on the lab's floor yet (`safety_other.ICPMS_ON_FLOOR`, `notes/lab_r15.md`) | nothing: no lab prop is in its frame. It keeps round 16's frames |
| The scale-up (`scaleup.py`) | a plain floor with the EOS, the Meltio cell and the DED side by side (`r8_scale.FLOOR_PLACEMENT` says where the lab would put them, 19 m apart) | nothing, for the same reason |

`lab_props.add` now takes a frame (`M`), for a scene drawn in its own (the machining cell's, origin at its arm's
pedestal), and `lab_props.rects(keep)` gives each prop's plan box, leaving out what lies on the floor (a B570's 1 mm
KEEP CLEAR marking runs 935 mm out in front of its post; a bond plate is 3 mm), as `collide.Movers` treats it.

**The machining cell's AirGradient** hung at 1.50-1.63 m, 100 mm over the fence's 1.4 m top rail with nothing under
it, in every scene that drew it (`point_of_use_batch`, "AirGradient, machining cell"). It now hangs on the fence at
1.20-1.33 m, its PM intake inside the 1.2-1.5 m the placement asks for.

**Floor cleaning's model.** The night pass is a plan of `floor_cleaning.Floor`'s occupancy, which had the machines, the
docks' target posts and the powder point, not the Class D units or the batch's props. They are obstacles now (the
same `lab_props.rects`; `VLAB_LAB_PROPS=0` gives the old floor):

| | Without the props (this round's code) | With them |
| --- | --- | --- |
| Free floor in the model | 283.0 m² | 268.8 m² |
| Powder zones | 85.0 m² | 82.1 m² |
| Share of the zones a robot without an arm reaches (disc / pad / plain MiR) | 99.2 / 96.1 / 94.8 % | 97.2 / 93.1 / 92.4 % |
| The same with an arm (unit 3) or the stations' wands | 100 / 91.1 % | 100 / 91.7 % |
| The night pass (`floor_pass.py`) | 52 spots, 40 studs, 86.0 min, 155 m driven (round 16) | **51 spots, 40 studs, 85.3 min, 182 m driven** |

The props cost the arm-less robots most at the MIDI (99 to 88 % of its zone for the disc), the glovebox (100 to 81 %),
the DED (99 to 91 %) and the EOS (94 to 89 %), where Class D posts, kit boards and ESD stands stand inside the zones;
unit 3's arm still reaches all of them, which is the case `notes/floor_cleaning.md` makes for option C. The narration
line over the night pass now says fifty-one spots and forty minutes. Also re-run on it: `floor_day.py` (a weekday of
unit 3's passes; the nightly sweep is 40 min in the model, was 43), and `floor_clean_still.py`'s two stills and short
squeegee clip, which aren't in the long-form (0 of 132 frames in collision).

### Renders

`render_r19.py` (round 18's job table into `out/r19/`, git-ignored), 1280 x 720 drawn at 15 fps, every clip auditing
its own frames as it rendered (collide.py's strict rules), the crucible and container clips included: round 15's
helper audits, which let them skip it, predate the props. At most three at once through `runner_guard.py`.

| Clip | What | Length | Drawn at | Frames checked | Arm frames in collision | Moving-part frames |
| --- | --- | --- | --- | --- | --- | --- |
| `atom_bn` | cleaning the crucible, recoating it with BN | 154.9 s | 15 fps | 2250 | 0 | 0 |
| `atom_plate` | swapping the atomizing plate | 151.9 s | 15 fps | 2146 | 0 | 0 |
| `atom_vacuum` | vacuuming the chamber | 149.3 s | 15 fps | 1836 | 0 | 0 |
| `atom_crucible_in` | the rebuild | 147.6 s | 15 fps | 2004 | 0 | 0 |
| `atom_crucible_out` | the crucible out | 113.1 s | 15 fps | 1520 | 0 | 0 |
| `atom_cameras` | the melt-chamber and melt-stream cameras | 105.4 s | 15 fps | 1181 | 0 | 0 |
| `atom_latch` | the furnace latch | 93.3 s | 15 fps | 1123 | 0 | 0 |
| `atom_container` | the powder container off, a clean one on | 62.3 s | 15 fps | 722 | 0 | 0 |
| `floor_clean_people` | floor cleaning: a visible spill, the person's part | 33.3 s | 15 fps | 390 | 0 | 0 |
| `base_cameras_atomizer` | base cameras, the atomizer half | 21.2 s | 15 fps | 240 | 0 | 0 |
| `machining_cell` | the charge-cup cell | 155.6 s | 15 fps | 2169 | 0 | 0 |
| `timelapse` | the whole lab at speed: its video counter for 28 stream cameras (round 17's counted 26) | 87.5 s | 15 fps | - | - | - |

The finale is drawn as rounds 16 and 17 drew it, without the audit (the whole lab at speed, the units driving between
jobs in a time-lapse). #369's night pass is a 2-D plan (`floor_pass.py`), redrawn on the new floor model. In all, 0
frames with anything in collision in this round's 11 audited renders (15,581 frames).

### The MiR parks against the props

Each clip's audit checks every frame for contact, with the MiR250s and the arms as movers and the props static, and
found none. [`../atom_parks_check.py`](../atom_parks_check.py) gives the clearance that leaves, in plan: every place a
clip parks a unit or drives it to (`atom_base.PARK` and the clips' own spots, read from their source), its 800 x 580
mm footprint against each prop's plan box, at any height and for the parts that start below the unit's cabinet top
(0.78 m; the arm is the audits'). [`../out/collisions/atom_parks_props.json`](../out/collisions/atom_parks_props.json):

| Park | Nearest prop, any height | Gap | Nearest below the cabinet's top (0.78 m) | Gap |
| --- | --- | --- | --- | --- |
| `atom_base.PARK['left'] (no clip parks here now)` | repowder b570 | 10 mm | the powder point (not in the vacuum clip) | 118 mm |
| `atom_crucible.MIR2_AT` | repowder b570 | 110 mm | repowder b570 | 110 mm |
| `atom_container.A_LEFT` | repowder b570 | 201 mm | repowder b570 | 305 mm |
| `atom_base.PARK['front_left'] (every clip's start)` | repowder b570 | 412 mm | repowder b570 | 470 mm |
| `atom_latch.B_AT` | repowder b570 | 412 mm | repowder b570 | 489 mm |
| `atom_plate (MiR250 2, in)` | repowder b570 | 503 mm | repowder b570 | 541 mm |
| `atom_cameras (MiR250 1's swing spot)` | repowder b570 | 859 mm | the powder point (not in the vacuum clip) | 915 mm |
| `atom_vacuum.MIR_PARK` | repowder b570 | 940 mm | repowder b570 | 973 mm |
| `atom_container.A_FRONT` | repowder b570 | 963 mm | repowder b570 | 1065 mm |
| `atom_base.PARK['front'] (every clip's start)` | repowder b570 | 974 mm | the powder point (not in the vacuum clip) | 1063 mm |
| `atom_plate (MiR250 2)` | repowder b570 | 1031 mm | repowder b570 | 1050 mm |
| `atom_container.B_FRONT` | gas panel, rePowder | 1231 mm | gas panel, rePowder | 1246 mm |
| `atom_latch.A_AT` | the powder point (not in the vacuum clip) | 1233 mm | the powder point (not in the vacuum clip) | 1233 mm |
| `atom_base.PARK['right'] (vacuum, plate)` | gas panel, rePowder | 1269 mm | gas panel, rePowder | 1277 mm |
| `atom_cameras (MiR250 1, after)` | repowder b570 | 1374 mm | repowder b570 | 1476 mm |
| `atom_cameras (MiR250 2, parked)` | gas panel, rePowder | 1681 mm | gas panel, rePowder | 1702 mm |
| `atom_bn.BENCH_SPOT` | earplugs, rePowder | 1960 mm | earplugs, rePowder | 2000 mm |
| `atom_bn.HOOD_SPOT` | earplugs, rePowder | 2459 mm | earplugs, rePowder | 2496 mm |
| `atom_vacuum.MIR_START` | repowder b570 | 2600 mm | repowder b570 | 2691 mm |

**One park was tight, and moved:** the crucible clips' MiR250 2 (`atom_crucible.MIR2_AT`) stood 10 mm from the
rePowder's B570, its hose and applicator, below the cabinet's top: the audits saw no contact, but 10 mm is less than a
MiR250 docks to without markers. It parks 100 mm further forward (y -340 to -440 in the model's frame; 110 mm now) and
both crucible clips were drawn again, each still at 0 frames. `PARK['left']`, 10 mm from the B570's flag sign at
1.85-2.07 m (118 mm at body height), is used by no clip now.

**Round 20:** `PARK['left']` is deleted from `atom_base.py`, with its copy in `atom_ground.ATOMIZER_SPOTS` (it stood on
the model's vacuum pump, so the floor plates always left it out: the plates drawn are byte-identical). Re-run, the check
lists 18 parks, the nearest `atom_crucible.MIR2_AT`, 110 mm from the B570 at any height.

### The machining cell's route

Round 16 left the cell's MiR250 route (from the aisle down the row's west end, then along the corridor behind the row
to its dock; `machining.FLOOR`) neither animated nor audited, and the safety batch put props on that floor since.
[`../mcell_route_check.py`](../mcell_route_check.py) sweeps it in plan (the unit's half-width along each leg, a turn on
the spot at each end and at the corner) against every floor prop below the unit's cabinet top, the machines and the
target posts ([`../out/collisions/mcell_route_props.json`](../out/collisions/mcell_route_props.json)): it clears every
prop, the nearest the EOS's landing plate at 590 mm and the battery pail at 744 mm; the nearest machine is the
68FM-100 at 500 mm. Only its own target post comes close, 8 mm, if the unit turns on the spot at the dock rather than
backing in.

## 2. PR #489's clashes on the 3,000 ft² west wall

PR #489 put #318's floor into `facility/small_footprint.py`'s 3,000 ft² building (74 x 41 ft, Shuttle 1's centre at
x 35.0, y 29.8 ft, a 14 ft grade-level door in the west wall from y 16.0 to 30.0 ft) and found the SDS station inside
the gas bank's run and exit W's leaf over the grade-level door. [`../safety/small_layout_check.py`](../safety/small_layout_check.py)
checks that wall (no item in a door's opening or the bank's run, none overlapping another at its height) and walks
every floor cell to the nearer exit ([`../safety/out/small_3k_check.json`](../safety/out/small_3k_check.json)). It
found a third clash: the gas bank's first position (centre y -160 mm, a 9 in cylinder round it) stood 336 mm into the
grade-level door's opening, whose north jamb is at y 61 mm (30.0 ft).

| | Before | After |
| --- | --- | --- |
| Exit W (36 in, outswing) | leaf 14.2-17.2 ft, 363 mm over the grade-level door | leaf 12.0-15.0 ft, 1 ft of wall to the grade-level door's south jamb; its pull station, phone, horn/strobe and map 668 mm south with it |
| SDS station | x 1.0, y 33.0 ft, inside the gas bank's run | x 1.0, y 6.6 ft, on the same wall past exit W's map |
| Gas bank (8 positions, 280 mm pitch) | 29.3-35.7 ft, its first cylinder in the door's opening | 30.9-37.3 ft (scene y 330-2,290), the first 154 mm clear of the jamb |
| Wall clashes | 3 | 0 |
| Farthest walk to an exit (W or E at the aisle's ends), round round 11's machines, the powder point, the bank and the batch's props | 15.4 m (51 ft) | 15.5 m (51 ft); no aisle cell cut off |

#318's own scene keeps its bank (no grade-level door in its west wall, which is rack W's), so the placements now carry
a 3,000 ft² row beside the scene's. `point_of_use_batch.py`'s checks on #318's floor were re-run and are unchanged:
every prop placed, every hung item clear, the farthest walk to a door 16.5 m, no cell cut off.

**The gallery's glass** was already settled in rack W's bay 0 (y -9,124 to -6,457), beside exit W's bay, by the
combining step (`../safety/README.md`, `point_of_use_batch.RACK_OPEN`); `visitors.tsv` and `visitors.md` §3 still said
"across the aisle's west end, y -6,900 to -900". Both now say bay 0, one rack bay (about 2.67 x 2.14 m of glass), and
that the view from there is up the aisle's west end at a slant. The bill keeps the first proposal's 175 ft² price
($8,000-14,000), an upper bound for one bay (61 ft²).

## 3. Hydrogen heads: 5 / 7 / 9

`hydrogen-detection.md` §4 had the glovebox and gas manifold's roof head in brackets, so PR #344-H2 and PR #489 carried
4-5 / 6-7 / 8-9 heads for the 3,000 / 6,000 / 10,000 ft² layouts, while #318's registry draws that head and its bill
prices it (6 on #318's floor: the four clusters, the EOS's and the glovebox's). Settled at **5 / 7 / 9**, the
glovebox's head firm: what would make it unnecessary (a nitrogen-balance forming gas the glovebox accepts, its
purifier's regeneration vent ducted to the exhaust) is still a question for Inert, and a head is $2,500-4,500
installed. If Inert confirms both, every count drops by one. #318's bill is unchanged.

`../safety/handoffs.md` opens with a round-19 block: #344's `needs.md`, `utilities.md` and `zoning-and-safety.md`
("4-9 by building size" becomes 5, 7 or 9), #489's `small-high-bay.md` (the heads' row, the 3,000 ft² gas bank, and a
bullet for the west wall), and #331's `infrastructure.md` and `.csv` (the heads' rows). Each Replace text and anchor
was applied in order, by script, to its branch's file (#344 at `99076e5`, #489 at `ab33d3b`, #331 at `72444b8`) and
matched once. The blocks further down the file carry the same changes, for a thread applying them fresh.

## 4. PR #331's per-tray points

- **The GXT5s as ordered:** GXT5LI-1500LVRT2UXLN and GXT5LI-3000LVRT2UXLN, the N bundles with the RDU120 card built
  in, which `notes/ups.md` meant by "the N bundles" but didn't name. Changed in `ups.py`, `upkeep.py`, the notes and
  the README; `out/ups.json` re-run (the sizing is unchanged; the UPS boxes' places on the trays moved 18-28 mm since
  the file was last written). The sources keep the product pages that were read.
- **Eaton's 9PX3000RTN-L:** 2,400 W by CDW's listing, 2,700 W on Eaton's page (a search snippet). Tray D's backed branch
  is 2,541 W at its machines' ratings: 106 % of 2,400 W, so the Eaton alternative for tray D is open until Eaton
  confirms (`notes/ups.md`; PR #331's Eaton draft asks).
- **28 stream cameras, not 26:** two in each bay since round 14 (`services.BAY_UNITS`), and `timelapse.cameras()` and
  `security_cams`' comparison line counted one. The year's stream video is 110 TB (was 102); the rolling buffer 9.1 TB
  (8.4); nothing else in the upkeep or finale models moves. Today's units cost $9,682 (was $8,991).
- **Kardex's dock windows** are worded the same in `../safety/README.md` (question 4), `notes/coupling.md` and the
  exhaust doc as PR #331's question 7: the CombiTac dock's window (about 290 x 165 mm, 140 mm deep behind the tray's
  side, for a 75 mm stroke) in every powered slot and both bays, and at the 8 exhausted slots and both bays a second,
  Ø64 mm with two rod holes, for #480's duct nose. `services.py`'s comment and round 7's README line said 60 mm.

## 5. The long-form

`longform.py` with `LONGFORM_HD_DIR=r19,r18` and `LONGFORM_RECOVERED_LIST=r18:f6153c0b`
(`LONGFORM_AUDIT_TAG=round19`, `ROUND_BASE=f6153c0b`): a clip comes from this round's renders (`out/r19/`, 13 parts,
23.2 min: the turnaround's eight, floor cleaning's spill clip and night pass, the machining cell, the base cameras
joined from round 18's VLM half and this round's atomizer half, the finale), else from round 18's video (`out/r18/`,
42 parts, 61.3 min). Round 18's renders were git-ignored and went with its runner, so its long-form was fetched back
through the CubXL Pi (720p, itag 232, 1,045 segments, 503 MB, `r15_recover.py fetch`) and cut frame by frame by round
18's `out/longform.json` (48 clips, every frame count matched; `out/r18_recovered.json`). It was still processing on
YouTube when this round started (uploaded 17:26 UTC), so the fetch waited for it. The clips this round drew again
weren't cut, except four turnaround clips and floor cleaning's two, for the before-and-after stills.

- **1:32:55, 107 parts, 73 chapters, 83 narration lines** (15.2 min spoken). Two lines changed: the night pass says
  fifty-one spots and forty minutes, and the finale a hundred and ten terabytes. Heard back by faster-whisper base.en
  and small.en (`out/narration/check_new.json`): no word wrong but "a hundred" heard as "one hundred". The checks
  chapter shows round 19's audit table (`out/collisions/round19_table.png`), where every clip this round drew is at 0.
- **On YouTube, unlisted, subscribers not notified:** [IGm5YZ55c0I](https://www.youtube.com/watch?v=IGm5YZ55c0I). It
  supersedes round 18's [ivSOQAFFWHM](https://www.youtube.com/watch?v=ivSOQAFFWHM) (and round 18's first upload,
  [NZ3JGQmEdEU](https://www.youtube.com/watch?v=NZ3JGQmEdEU), and round 17's
  [9H5qam-p6tA](https://www.youtube.com/watch?v=9H5qam-p6tA), already superseded). The upload token can't unlist or
  delete them; a `@claude-youtube` run can.
- **Checked on YouTube once processed** (HD, 20:05 UTC): three segments of its 720p stream fetched through the CubXL
  Pi show this round's frames: the latch clip with the fire point and the powder point, the floor-cleaning clip with
  the props, and the finale's year with 110 TB of video from 28 cameras. googlevideo now answers the segments with a
  redirect, so `r15_recover.py` follows redirects (`curl -L`) for the next round's recovery.
- **Before and after** (`r19_compare.py`: round 18's video against this round's render, the same moment): the latch
  clip ([`../out/r19_compare_atom_latch.png`](../out/r19_compare_atom_latch.png): the fire point and the powder point by
  the furnace), floor cleaning ([`../out/r19_compare_floor_clean_people.png`](../out/r19_compare_floor_clean_people.png))
  and the night pass ([`../out/r19_compare_floor_pass.png`](../out/r19_compare_floor_pass.png): the props in the floor
  model, and the route round them).
- **GIFs and stills:** the turnaround's eight from this round's renders, and chapter 5's from round 18's (it was round
  15's), `r16_gifs.py` (`GIFS_DIR=r19`, `GIFS_DIR=r18`).

## 6. The highlight (#390)

Not touched: PR #390 is being recut from round 18's video in its own thread. `safety/handoffs.md`'s PR #390 section
now gives each shot's time in round 19's long-form ([`../r19_highlight_map.py`](../r19_highlight_map.py),
[`../out/r19_highlight_map.json`](../out/r19_highlight_map.json)), carried on from round 18's: by the same offset
into the same frames where round 19 cut the clip back out of round 18's video, and by sub-step where it drew the clip
again (`plate`, `floor`, `lab`). The shots after the turnaround move 0.6 s later: the BN clip, drawn at 20 fps in
round 15, is 0.6 s longer at 15. A recut from round 18's video stays right except for those three shots, whose frames
now show the lab's props.

**Corrected in round 20:** `prep` carried on round 18's caption match, 2.4 s early (`notes/round18.md` §6). In this
video it is 4002.04-4014.24, still 4003.9 (it was given as 3999.64-4011.84 / 4001.5); the other shots are unchanged.
