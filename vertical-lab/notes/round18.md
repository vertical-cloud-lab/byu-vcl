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

## 2. Renders

`render_r18.py` (round 17's job table into `out/r18/`, git-ignored), 1280 x 720 drawn at 15 fps, every clip auditing
its own frames as it renders (collide.py's strict rules), at most three at once through `runner_guard.py`. The order
is where the batch shows most: the waste clip (it looks at the fume hood's back, where the chemical corner now is),
chapter 5 (it crosses the whole floor), chapter 1, cabling (over everything), the 9:22 clip, chapters 4, 7 and 6, and
maintenance. Chapter 6 audits itself again: round 15's helper audit predates the batch's props on its floor.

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
