# Round 18: the safety batch finished (#303, PR #318, 2026-12-01)

Sterling on #318 (2026-12-01): "round 18: finish what round 17 left open on the safety batch." Four items:

1. Re-render every clip that still shows round 16's floor without the safety props (the waste clip, chapters 1 and
   3-7, the turnaround and the rest round 17 listed), each passing its own frame audits; rebuild the long-form with all
   clips current and put it on YouTube unlisted, saying which upload it supersedes. If it can't all fit, the chapters
   where the safety equipment shows most first.
2. Price the 102 bill lines with no price, with vendor links and the same midpoint-and-range convention, and update
   the combined totals in `safety/README.md`, the bills and `safety/handoffs.md`.
3. #484's clear floor in front of each Shuttle's swinging service panel: from Kardex's published clearances, either move
   things so it is clear (re-checking egress, the MiR lanes and the other audits) or list the specific question for
   Kardex.
4. Not the highlight (#390) itself: in `handoffs.md`, which of this round's clips and timestamps it should use.

## 1. Which clips can show the batch at all

The batch's props are drawn by `setup_lab.build` (`point_of_use.floor_meshes`, which takes in `point_of_use_batch`'s
74 props and 16 zones when `VLAB_SAFETY_BATCH` is on), and #480's exhaust dock by `services.py`'s scenes. So a clip
shows the batch only if it is built on that floor. Reading every clip's scene builder:

| Built on `setup_lab.build` (show the batch where their cameras look) | Built on a floor of their own (never drew `setup_lab`'s stations) |
| --- | --- |
| chapters 1, 4, 5, 6 and 7; the 9:22 clip (`animate.py workflow`); cabling (`services.py cabling`); maintenance (`upkeep_clip.py`); waste (`waste_clip.py`); and round 17's set-up movie, finale and the batch's walk | chapter 2 (`animate.Lab` as `setup_lab.TwoLab`: the two Shuttles and the rePowder only), chapter 3 (`alloy_workflow.build`, round 4's line scene on the two-Shuttle floor), the eight turnaround clips (`atom_base.build`: the rePowder and two MiR250s on a patch of floor), floor cleaning and #369's floor pass (`floor_cleaning.Floor`), base cameras, the safety clip (a studio), ICP-MS, the machining cell, the scale-up |

The right-hand clips would come out the same if drawn again: round 16 found chapter 2 byte-identical when it redrew it.
Round 17's "the turnaround and the rest" therefore overstated what a re-render would change. Only seven of the batch's
props stand within 2.5 m of the rePowder (its gas panel 1.1 m behind it, the H2 head over it, the kit board on its B570
post 1.4 m west, the earplug case, a lockout station, the sieving cell's bond plate, Shuttle 1's ground bar), and the
turnaround's cameras are mostly inside the machine. Putting them into `atom_base.build` would be the change, with the
turnaround's MiR parks audited against them.

Round 18 changes that for chapters 2 and 3. [`../lab_props.py`](../lab_props.py) draws the lab's own floor props in a
scene that builds its own floor, prop by prop (not the merged meshes `floor_meshes` caches, which can't be split):
#379's Class D posts, pails and 680Rs (`safety.PLACES`), the showers and O2 posts of `safety_other.PLACES` (not the ABC
units and O2 monitors on the racking), #452's units and items (`point_of_use.WATER`, `ITEMS`; not the wall boards, wall
e-stops or the aisle crossing), the safety batch's props (`point_of_use_batch.ENTRIES`; not the kinds on walls, racking
or the roof: exit signs, horn/strobes, the glazing and doors, ABC wall units, the electrical bay, the headers, hydrogen
heads, roof boxes, or a wall case without its own post) and the powder point. A scene passes the part of the floor it
has: chapters 2 and 3 take x -8,000 to 8,300 and y -2,400 (the aisle's north edge) to 2,700 (rack N's face), the north
row from the glovebox to the Aconity, which both draw. Each prop is a static part of the scene, so each chapter's own
audit checks it. `VLAB_LAB_PROPS=0` gives the chapters as they were.

## 2. Renders

`render_r18.py` (round 17's job table into `out/r18/`, git-ignored), 1280 x 720 drawn at 15 fps, every clip auditing
its own frames as it renders (collide.py's strict rules), at most three at once through `runner_guard.py`. The order
is where the batch shows most: the waste clip (it looks at the fume hood's back, where the chemical corner now is),
chapter 5 (it crosses the whole floor), chapter 1, cabling (over everything), the 9:22 clip, chapters 4, 7 and 6, and
maintenance. Chapter 6 audits itself again: round 15's helper audit predates the batch's props on its floor.

The clips' own audits, as they rendered (collide.py's strict rules, every frame at 15 fps):

| Clip | Frames checked | Arm frames | Moving-part frames | What remains |
| --- | --- | --- | --- | --- |
| waste | 1,399 | 0 | 0 | (third pass; below) |
| chapter 1 | 3,435 | 4 | 4 | rounds 15-16's fingertip on the base camera's case |
| chapter 3 (with the lab's props) | 3,410 | 0 (round 16: 1) | 192; round 20's re-run: 0 | the bond-plate artifact (below) |
| chapter 4 | 2,625 | 0 | 0 | |
| chapter 5 | 5,249 | 2 | 35; round 20's re-run: 3 | round 16's plate in the rotor and bar in its trough; 32 frames of the bond-plate artifact |
| chapter 6 | 3,565 | 0 | 2 | the holder in the alumina on the cloth: the work itself |
| chapter 7 | 3,198 | 0 | 0 | |
| cabling | 327 | 0 | 0 | |
| bay cameras | 358 | 0 | 0 | |
| base cameras, VLM half | 289 | 0 | 0 | |
| maintenance | 1,513 | 0 | 0 | the person included |
| the 9:22 clip | 1,425 | 0 | 0 | |
| chapter 2 (with the lab's props) | 3,391 | 76 | 76 | rounds 15-17's checker artifact: the held cup against its own cutaway copy |

**The bond-plate artifact.** collide.Movers takes any body whose top is within 6 mm of z = 0 as floor (`FLOOR_MM`).
#485's bond plates are 3 mm, but `point_of_use.floor_meshes` (and `lab_props.add`) merge props by material, and the
plates shared `sb_steel` with the batch's tall steel parts, so the merged body stood 2 m tall and a MiR250 driving onto a
plate read as a 3 mm collision. Every such frame is the MiR's skirt (drawn down to the floor) over a plate at a dock:
in chapter 3 the five plates on its route (the sieving cell, both Shuttles, the Aconity, the glovebox) are the only
floor-level steel there, and each contact is the plate's 3 mm. The plates have their own material since
(`point_of_use_batch._mats`, `sb_plate`, the same colour); chapters 4, 6 and 7, maintenance and the 9:22 clip rendered
after the change and report none. *Round 20* audited chapters 3 and 5's frames again with the fix: 0 and 3 (round 16's
plate and bar), the 32 at Shuttle 1 gone and nothing else changed; with the plates back on `sb_steel`, chapter 3's 192
come back frame for frame (`out/collisions/alloy_print_r20_oldplates.json`). The frames themselves are unchanged.

### The waste clip's three passes

Its own audit caught two faults of round 17's in the person's walk to the powder point, on the way in past the glovebox:
- first, 3 frames of the coat in the kit board the batch hung on the glovebox's B570 post (`point_of_use_batch.POSTS`,
  440 mm off the post's west side, x -8,490, at 1.12-1.82 m up), at x -8,600;
- then, with that leg moved to x -8,900, 5 frames of the trousers, coat and shoes in the argon cylinders at the west end
  (x -9,235 to -9,005 round y -160).

The walk now goes north at x -8,900 to y -900, past the board, then over to x -8,600 before the cylinders
(`waste_clip.liner_change`): 160 mm clear of the board, 155 mm of the cylinders. The third pass has 0 frames in
collision, arm or moving. The arm had 0 in all three.

### The bay-camera and base-camera clips

Both are `services.build_vlm` scenes with every dock drawn, and round 17 added #480's exhaust dock to those docks (the
fixed part in each exhausted slot and the bay, the nose, a port on every powered tray), so round 16's frames lack it. The
bay-camera clip is drawn again whole; the base-camera clip's VLM half (24.8 s, 372 frames at 15 fps) is drawn again and
joined to its atomizer half as round 16 rendered it (an `atom_base` scene: no docks, no floor), cut from the recovered
clip.

## 3. #484: the side service panels

Kardex publishes no clearance for the side panels. Read this round: the Shuttle XP brochure (supplycore's copy of
Kardex Remstar's PDF), Kardex's product page, and the two Kardex order sheets StoreMoreStore posts (2450 x 864 and
3050 x 864). The order sheets give the arrangement only, "Side Service Panels : ... One side Swing / one side Fixed
(Standard Maintenance and Side Panels)", a box for "Customer has no lateral access to the unit", and external
supports "only for stand-alone units (not for units positioned side by side)". Kardex installs units side by side,
with no floor between them, as a matter of course, so lateral floor is not a condition of every installation; how
much a swinging panel needs is Kardex's figure.

Measured on the floor as it stands (`python3 point_of_use_batch.py panels` -> `out/service_panels.json`): every
machine, rack, Class D unit, target post and placed prop with its own clear floor; MiR traffic reported but not
counted, since a Kardex visit holds the robots off.

| Side (3,124 mm deep) | Clear 800 mm deep | Clear 914 mm (36 in) deep | Clear 1 m deep | What stands in the rest |
| --- | --- | --- | --- | --- |
| Shuttle 1, west | the back 2.50 m | the back 2.50 m | the back 2.50 m | the sieving cell, 20 mm off the skin, over the front 0.62 m |
| The gap between the units (800 mm wide) | 2.35 m in two stretches | - | - | the Class D unit at the front, an O2 monitor on the wall |
| Shuttle 2, east | the back 1.87 m | 0.82 m (two stretches) | 0.82 m | the Aconity MIDI, 669 mm off the skin, over the front 1.23 m; its ESD stand mid-side |

So nothing was moved. If the swinging panel can be ordered on the back half of an outer side, both units already have
the floor; if it can swing into the gap, 2.35 m of it is clear. Only a panel that must sit at the front of an outer
side would move a machine: the Aconity has 820 mm to go east before the packaging station (and every clip that shows
it would be redrawn); the sieving cell can't go west without the rePowder. The question, item by item, is Kardex
question 2 in [`../safety/README.md`](../safety/README.md#for-kardex).

## 4. The bill: the 102 unpriced lines priced

Round 17's combined bill (`safety/out/bill.json`) left 102 lines on #318's floor without a price: 60 programmes and
staff time, the rest building work, vendor integration and small hardware. Three helper agents priced them, each line
with its count, low and high, kind (cash, staff or both) and the page its figure is on
([`../safety/out/pricing_r18.json`](../safety/out/pricing_r18.json)); [`../safety/price_r18.py`](../safety/price_r18.py)
merges them into the bill, recomputes every total from the lines (round 17's totals kept under `before_r18`) and
rewrites the bill's figures in [`../safety/README.md`](../safety/README.md#priced-in-round-18). Its test on the
unchanged bill gave round 17's totals to the cent.

| #318's floor | One-time | Yearly |
| --- | --- | --- |
| Cash, round 17 (102 lines unpriced) | $484,740 ($374,256-598,955) | $26,057 ($18,981-33,094) |
| **Cash, round 18 (every line priced)** | **$620,919 ($450,174-795,397)** | **$34,773 ($22,759-46,747)** |
| Staff time, priced apart | $76,236 ($42,671-109,802) | $92,932 ($57,317-128,548) |
| The electrical fit-out (bay, T1 and T2, three panelboards), outside the totals | $60,244 ($46,827-73,660) | - |
| VLM-only items (handoffs.md's placeholder) | $106,092 ($72,284-139,900), was $94,204 | $3,318 (unchanged) |

- **Staff time** is kept out of the cash totals (round 17's yearly figure was "before people's time") and priced by role:
  safety and administrative time at $59.84-77.54 an hour (BLS OEWS May 2025, SOC 19-5011, the Provo-Orem median and 75th
  percentile, times BYU's 51.1 % payroll benefit rate for regular staff); controls and software programming at $89.19 an
  hour and maintenance at $37.09 (BLS Utah means over BLS ECEC's 70 % wage share). One batch had used a university
  facilities rate ($50.75) for two lines, and one the officer's own rate; both were put on these.
- **The largest new costs:** the on-call rota for lights-out running ($34,368-69,140 a year, staff), the dust hazard
  analysis ($12,957-27,481, then $1,096-2,748 a year to revalidate every 5 years), the two exit doors cut into the end
  walls ($9,176-30,554), heated make-up air for the docks' added exhaust ($10,499-22,000 and $720-2,000 a year), the
  chemical inventory software (120-240 h), the chemical hygiene officer (2-4 h a week and a deputy).
- **Priced at $0 with the line that carries them:** the horn/strobes (in the fire-alarm work), the cylinder chains (the
  brackets), the Shuttles' lowered disconnect handles (the isolation boards), the second on-call line, three rules or
  records inside other lines. The sprinklers come with the building's shell ($4,600-32,400 for this floor's share
  where a building lacks them).
- **Thin evidence, marked in each line's basis:** the DN100 explosion-isolation valve (no public price; built from
  comparables), Kardex's lockable main switch and fire-alarm input and MiR Fleet's evacuation zones (vendor work,
  estimated from published integration day rates), the conductive aluminium containers (one US price; it needs a quote),
  Provo's permit fees (neighbouring schedules), and about a third of the hardware prices, read from search results where
  the shop refused automated reading.

## 5. The long-form

`longform.py` with `LONGFORM_HD_DIR=r18,r17,r16`: a clip comes from this round's renders (`out/r18/`, 13), else round
17's (5: the set-up movie, the docking clips, the finale, the batch's walk, cut from round 17's video), else round 16's
(37, cut from its video). Rounds 16's and 17's renders were git-ignored and went with their runners, so both
long-forms were fetched back through the CubXL Pi (720p, itag 232, 750 kB/s a segment) and cut frame by frame
(`r15_recover.py`, every count matched). `LONGFORM_RECOVERED_LIST` (new) gives each recovered folder the commit whose
narration placed it, so a line over a recovered clip keeps that round's timing.

- 1:32:52, 107 parts, 73 chapters, 83 narration lines (one changed: the checks chapter names round 18's table; heard back
  by faster-whisper base.en and small.en, 0 words wrong). #484's plan is a new still in the safety chapter. The safety
  card was shortened: its last line had been cut off.
- On YouTube unlisted, subscribers not notified: [ivSOQAFFWHM](https://www.youtube.com/watch?v=ivSOQAFFWHM). It
  supersedes round 17's [9H5qam-p6tA](https://www.youtube.com/watch?v=9H5qam-p6tA) and this round's first upload,
  [NZ3JGQmEdEU](https://www.youtube.com/watch?v=NZ3JGQmEdEU), made an hour earlier while chapter 2 was still drawing
  (it had round 17's chapter 2).
- The audit table (`out/collisions/round18_table.png`) now names the round a recovered clip came from.
- Before/after: `r18_compare.py` cuts round 16's frame from its stream on the stream's own timestamps (a plain seek on
  the .ts landed 1.4 s late; the recovered clips were already cut on timestamps).

## 6. The highlight (#390)

Not touched. `r18_highlight_map.py` carries each of its shots from round 16's long-form to round 18's by sub-step (the
same caption's same occurrence), and `safety/handoffs.md` lists the new times. One shot, `prep`, is matched by its
on-screen caption: round 16's video used round 15's chapter 6 frames, whose sub-steps no committed file records.

**Corrected in round 20:** matching `prep` by its caption landed 2.4 s early. Round 18's prep render keeps round 16's
timeline (both parts are 281.6 s), 107.4 s later, as the other alloy shots do, so the shot keeps its offset into the
part: 4001.4-4013.6, still 4003.26, not 3999.0-4011.2 / 4000.86 (PR #390's recut found it). The section of
`safety/handoffs.md` written this round also said seven of the shots were this round's renders; its table listed eight.
`out/r18_highlight_map.json` and `safety/handoffs.md` carry the corrected times.
