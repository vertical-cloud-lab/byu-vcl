# Four text-free videos: the desktop LPBF printer and the lab around it (issue #444)

Rendered animations with **no text at all** (no titles, captions, labels, logos, UI or numbers), for Sterling to
narrate:

| Script | Video |
| --- | --- |
| `video1_build.py` | Machining and assembly of the desktop LPBF printer, as a first-time viewer would see it |
| `video2_install.py` | Bringing it into CB154 and installing it on a bench in the atomizer enclosure, opposite the atomizer |
| `video3_robots.py` | Two UR12e arms, each on a MiR250, arriving in CB154 |
| `video4a_powder.py` + `video4b_print.py` | One full iteration of the cycle: multi-doser → atomizer → printer, with the build-plate swap and cleaning |

Nothing is modelled twice. Everything on screen comes from three other branches, read at pinned commits:

| Source | What it gives | Pin |
| --- | --- | --- |
| byu-vcl PR 318, `vertical-lab/` | the PyVista scene framework, the UR12e on its MiR250 with its cameras and Class D extinguisher, the rePowder atomizer, the multi-doser | `0425020` |
| byu-vcl PR 441, `docs/lab-tour/` | the true-scale CB154 room, its stations and props | `afa65c6` |
| digital-alloy-lab PR 266, `desktop-lpbf/` | the printer's CadQuery model (`cad/lpbf_low.py`) and its own build animation (`cad/render_build.py`, version 4) | `7a92220` |

## Running

```bash
cd lpbf-videos
pip install pyvista vtk cadquery numpy pillow pycollada python-fcl    # pycollada, python-fcl: PR 318's arm and its checks
sudo apt-get install -y ffmpeg tesseract-ocr zstd
./fetch_sources.sh                                     # the three trees, into .sources/ (git-ignored)
(cd .sources/lab-tour && npm ci) && node export_cb154.mjs .sources/lab-tour .cache/cb154.json
python -m lpbfvid.build_printer                        # tessellates the printer once, into .cache/
export PATH=/path/to/ffmpeg:$PATH

xvfb-run -a -s "-screen 0 1920x1080x24" python video1_build.py all     # out/clean/video1_build.mp4
xvfb-run -a -s "-screen 0 1920x1080x24" python video2_install.py      # out/clean/video2_install.mp4
xvfb-run -a -s "-screen 0 1920x1080x24" python video3_robots.py       # out/clean/video3_robots.mp4
xvfb-run -a -s "-screen 0 1920x1080x24" python video4a_powder.py      # out/clean/video4a_powder.mp4
xvfb-run -a -s "-screen 0 1920x1080x24" python video4b_print.py       # out/clean/video4b_print.mp4
```

Every script renders 1920 × 1080 at 30 frames/s by default. `VIZ3D_SIZE=640x360 VIZ3D_FPS=10` (videos 2 to 4) or
`--size 640x360 --pace 0.35` (video 1) makes a quick draft. Each script's docstring lists its beats and its own options
(rendering only some beats, or in parts). `render_segment.py` draws one stretch of frames of any of videos 2 to 4, so
several processes can share a long render; the pieces join with a stream copy. Video 4 is `video4a_powder.mp4` then
`video4b_print.mp4`, joined with a cut. `check_text.py` is the text check (OCR plus a contact sheet). Rendered videos
stay out of the repo (`.gitignore`).

## How the text is kept out

- `lpbfvid/base.py` sets PR 318's switches before its `scene` module loads: no title, step label, caption bar, gauges
  or leader labels, and none of the fittings that carry 3-D lettering (tray UPSs, floor Class D units and signs).
- `lpbfvid/nologo.py` presses the arm maker's relief flat on every joint cap and paints out the gripper maker's name;
  `lpbfvid/robots.py` drops the lettering from the Class D extinguisher on each MiR250 (the cylinder, bracket, hose
  and star stay); `lpbfvid/atomizer.py` leaves out the rePowder's HMI widgets and its hot-surface label.
- `video1_build.py` switches off every caption, title, dimension label and ruler label in DAL's build animation, and
  builds the model without its two logo debosses.
- PR 441's labels are HTML over its canvas, so `export_cb154.mjs` never sees them.

## Stage 2

`lpbfvid/record.py` records a scene (every mesh once, then per-frame transforms and the camera) while a video renders
(`LPBF_RECORD=dir`), or on its own with `LPBF_RECORD_ONLY=1`. Video 1 draws on DAL's own stage, so it has its own
recorder, `lpbfvid/vtkrecord.py` (`video1_build.py <chapter> --record dir [--record-only]`), which writes the same
format. Both feed:

- `blender/export_record.py`: the record to USD, FBX, glTF or `.blend`, with every object's motion and the camera keyed
  frame for frame, for Unreal Engine 5 or any other tool;
- `blender/render_record.py`: the record path-traced in Blender.

So a re-render keeps the stage-1 geometry and camera moves exactly. The exports for issue #444 are in the Hugging Face
dataset [`byu-vcl/lpbf-videos-stage2`](https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2).

**Done on 2026-12-01: all four videos are rendered in Unreal Engine 5.8.4** on a rented GPU, through the route in
[`unreal/`](unreal/README.md) (the record cooked into a bundle, an Unreal script that rebuilds the scene from it,
Movie Render Queue). That README lists the uploads, what had to be fixed on first contact with the engine, the
measured times and credits, and how to run it again. The labelled cut of video 1 is PR 449's overlay
(`labels/overlay.py draw`) over the Unreal render.

## Where the printer stands (corrected 2026-11-30)

The four videos uploaded first on 2026-11-30 show the printer on the black-top island, the first run's guess.
Sterling corrected that the same day: **the printer goes inside the atomizer enclosure, opposite the atomizer**, and
confirmed the layout below. `lpbfvid/stage.py` has both layouts, chosen by `LPBF_LAYOUT`; `enclosure` is the
default, and videos 2, 3 and 4 were reworked and rendered again for it (video 1 has no room in it).

- **The printer** stands on the plain bench video 1 ends on (2.7 x 0.94 m, top 857 mm up), against the enclosure's
  page-bottom wall, the one facing the atomizer, its front to the atomizer across the aisle.
- **The prep table** that PR 441 draws on that wall moves out of the enclosure with what stands on it (the powder
  doser, which video 4's multi-doser stands in for, and the AirGradient monitor) and the small bin under it. It is
  turned round to face the room and stands with its back 30 mm off the building column PR 441 draws against that wall
  (`stage.PREP_AT`). The first drawing of this layout (`previews/enclosure_layout.jpg`) moved it 0.87 m straight out,
  which put it half inside that column, facing the wall.
- **The two frame posts inside the strip doorways are left out, and that is settled** (Sterling, 2026-12-01;
  `lpbfvid/cb154.py`, `LPBF_DOORWAY_POSTS=1` puts them back). The real doorways are vinyl strip curtains about
  3.2 ft (0.975 m) wide (PR 441's README, station 2), and a MiR250 with its Class D unit is 0.79 m across
  (`v3_plan.footprint`), so it fits. The posts were never real: PR 441's `docs/lab-tour/scene/main.js` draws a post
  every `len / round(len / 1.2)` metres along each enclosure side whether or not a doorway is there, which puts one
  at 3.200 m in the page-bottom side's opening (3.018 to 3.993 m) and one at 2.093 m in the page-right side's
  (1.890 to 2.865 m). One line in its `buildEnclosure` post loop would stop that:
  `if (ops.some((o) => (i * len) / nPost > o.from + 0.02 && (i * len) / nPost < o.to - 0.02)) continue;`
- **Three loose items move aside** (`stage.AISLE_PROPS`): the chair just inside the page-bottom doorway and the tall
  bin beside it go to the far end of the aisle, by the cabinet and the heat exchanger; the stool in the corner
  between the two doorways goes outside, by the transformer.
- `v3_plan.obstacles()` applies the same layout, so every route check sees the room as it is drawn.

The island layout (`LPBF_LAYOUT=island`) still builds the shared set as first uploaded, but the reworked scripts are
written for the enclosure (video 2 refuses to run with it); the first versions are in git history.

![The enclosure layout as first drawn: across the enclosure, and from above the atomizer](previews/enclosure_layout.jpg)

## Video 4, reworked after the review on PR 488 (2026-12-03)

Sterling's review of the first Unreal pass of video 4, point by point, and what changed in video 4a. Video 4b has its
own section below.

- **Interferences between things.** Every arm move is now checked against every drawn mesh on every frame at 30
  frames/s (`ARM_AUDIT=1`: PR 318's `collide.py`, FCL mesh against mesh), with the MiR250s' own motion checked too
  (the "movers" pass), and every drive is checked against the room first (`v3_plan.audit`, the MiR250 with its Class
  D unit). Where a move hit something, the move changed, not the check. The one exception is the doorway's vinyl
  strips, which the audit leaves out in both halves: they bend round what passes, but they are drawn rigid and swung
  about their tops. During the charge every planned joint move is checked again at 0.3° steps (0.1° with something
  in the hand) and re-planned that finely where it grazes anything. PR 318's planner checks at 1.5°, which let a
  fingertip go 6 mm into the rePowder's chamber between two samples. The audit can run in parts:
  `ARM_AUDIT=1 V4A_FROM=4 V4A_STOP=6 V4A_NAME=v4a_from4 python video4a_powder.py` starts at beat 4 with the cups
  charged, `V4A_FROM=7` with the powder made, and `TRACE=1` prints each move's first frame and source line.
- **The cups.** They are 5N Al cups, dosed and then plugged, as PR 318's chapter 1 does it (`alloy_charge.movie`),
  move for move, in `lpbfvid/chargeflow.py`. Each cup goes from the rack onto the doser's shuttle, into the draft
  shield, is dosed with Si by weight and comes back. It is then topped up with AlSi10Mg, its plug is set in its mouth at
  the rack, and the vacuum press drives the plug flush under vacuum. The cup is weighed again and stood in the carrier
  on arm 1's cabinet. Three changes to PR 318's moves. The cup goes into the carrier from above, taken off the
  doser's fork by its upper wall (`ChargeFlow.top_plans`). PR 318 sets it in level, but the carrier sits on the
  cabinet top beside the arm's own base, between the left base camera and the tong's holder, and only one level
  direction into one of its two middle pockets is clear. The furnace's tong already reaches all four pockets from
  above. At the rack the arm's IK branch is chosen so that the way in, the grip and the way back out are all clear
  in that one branch (`ChargeFlow.chain_pre`). PR 318 checks only the first line, and from the rack's far end some
  branches put the forearm through the rePowder's HMI. The arm also backs out of the rack the way it came in, 30 mm
  up.
- **The multi-doser inside the enclosure** (`lpbfvid/places.py`, `lpbfvid/chargestation.py`). The doser stands on a
  table against the page-right wall. The vacuum press and the cup and plug rack (#222) stand on a table between the
  rePowder and the argon rack. The Nilfisk moves to the aisle's dead end, and the rubber floor mat in front of the
  rePowder is taken up (`stage.TAKEN_UP`). Arm 1 makes up the whole charge from one stop (`places.CHARGE_STOP`) on the
  line through the furnace's latch spot, so it drives between the two in a straight line.
- **Things moving on their own** (`lpbfvid/furnace.py`, PR 318's chapter 2 with one arm). Arm 1 unlatches the
  furnace (`atom_latch.Work`, as audited there) and lifts the lid by its knob. The lid is held in a rigid side grasp
  that follows the lid's hinge, approached with the fingers open only to 31 mm. The arm then pulls the safety pin,
  raises the sealing-rod lever, and loads the four cups round the rod with the tong. Then it puts all of it back and
  latches the lid. Only the machines move themselves: the doser's shuttle, the press, and the lift below.
- **The container.** A lift under it (ours; PR 318's own container step holds the weight with a second arm and was
  never animated clear of collisions) takes its weight. Arm 1 pulls the clamp's front half open by the 16 mm lug on
  its front, with the fingers closing across the lug; closing on its height hits the chamber and the valve lever. The
  lift then lowers the container 20 mm, rolls it 235 mm out on floor rails, clear of the chamber, and raises it
  700 mm. Any lower, and every IK branch at the container puts the arm's forearm in its own cabinet. No MiR250 stop
  nearer the heat exchanger fits between it and the printer's bench. The arm takes the container by its valve lever,
  PR 318's stand-in for a lifting point, and stands it on the cradle on its cabinet.
- **The dose didn't render.** The falling powder was drawn as points, which the Unreal cook turns into 0.8 mm grains.
  It is now a thin mesh column with a few grains (`chargestation.stream`).
- **The atomizer model with cameras and screens.** DAL PR 189's camera units and displays (`atom_cams`) are on the
  rePowder, the top one parked for loading, and the drives keep clear of them (`places.CAM_UNITS_BOX`).

What the audit found in video 4a, by part (frames with any collision, at 30 frames/s):

| Beats | Frames | With collisions |
| --- | --- | --- |
| 1–3: in, and the charge | 5990 | 1 |
| 4–6: to the furnace, the furnace, the melt | 4370 | 0 |
| 7: the container, out, onto the printer's bench | 1213 | 0 |

The one frame left in beats 1–3 is the bore wand, held, touching the press's shuttle by 0.3 mm during a planned
joint move (33 ms). The first video 4a had 211 of 1284 frames with collisions. The movers pass found nothing in any
part.

![Video 4a, a draft at 640x360 and 10 frames/s: twelve frames from 3 s to 432 s](previews/video4a_v2_contact.jpg)

### Video 4b

- **The leftover powder is swept, not vacuumed** (`lpbfvid/brush.py`). After the build, the loose powder is swept
  into the overflow trough. The brush is a blank of DAL PR 266's Ø50.5 mm M50 build plate with a 12 mm pad of
  conductive carbon-fibre bristles under it (ours). The plate fingers already on the arm take it by the plate's rim
  groove and sweep the chamber floor lane by lane.
- **A change to the printer.** The 114 mm overflow slot under the end of the recoater's stroke now runs the floor's
  whole usable width (y −90..90 mm). The funnel block under it is widened to match and still drains into the same
  KF-40 port and per-run jar.
- **Why a brush.** A vacuum shared between runs carries one alloy's powder to the next in its hose and filter, where
  it can't be seen or shown to be clean. With a jar changed every run and one unwashed pad per alloy, all of a run's
  loose powder stays in that run's containers.
- **Plate loading.** Arm 2 takes the build plate off its bayonet with PR 266's plate fingers: four 15° turns, the
  fingers letting go and taking it again between turns. It carries the plate out through the door onto the rack on
  its MiR, then puts a fresh plate in and locks it the same way.
- **The arms' routes.** Both arms are re-routed round the charge station's tables, and the doorway strips swing with
  the direction of travel.

![Video 4b, a draft at 640x360 and 10 frames/s](previews/video4b_v2_contact.jpg)

What the audit found in video 4b (arm contacts at 30 frames/s, no mover contacts in either pass):

| Pass | Frames with contacts | Time |
| --- | --- | --- |
| The first video 4b | – | 32.2 s |
| With the brush and the new routes (001d850) | 417 of 6399 | 13.9 s |
| Now (3db99e5) | 213 of 6441 | 7.1 s |

What is left, by beat:

- **Beat 10, the jar swap at the rack (about 3.5 s).** No IK branch reaches the jars' fins from −x without the wrist
  riding on the cabinet top and arm 2's storage block (MiR-local (−300, −150)). The fix needs a choice: leave the
  storage block off arm 2 (unlike arm 1 in 4a), or redesign the jar seats so the fin is taken from above. The fin
  approach also touches the laser's guard panels for 0.5 s.
- **Beat 3.** The gripper's camera touches the laser rack's frame for 1.5 s.
- **Beats 7 and 9.** The upper arm brushes the clean jar, and the arm touches its own gripper at plate seat 1.
- **Two joint moves find no clear path:** the plate fingers out to the door in beat 7, and back to the stand in
  beat 9.

**Not shown: cleaning the atomizer's chamber.** In CB154 the atomizer's chamber door faces the heat exchanger, with
about 144 mm between them. Neither arm can reach in, and no MiR250 stop there leaves room to open the door.

## Assumptions

Sterling placed the printer (2026-11-30, above). Nothing documents how the arms get around or how powder reaches the printer.
What each video assumes is listed in its own docstring or `NOTES`/`ASSUMPTIONS`, and in `lpbfvid/stage.py` for the
shared set (where the printer and the moved items stand, the parking spot of the two arms), and
`lpbfvid/powdercan.py` for the hand-off between video 4's halves (the powder container on the printer's bench).
