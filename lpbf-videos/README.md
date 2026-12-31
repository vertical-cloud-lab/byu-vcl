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
| byu-vcl PR 318, `vertical-lab/` | the PyVista scene framework, the UR12e on its MiR250 with its cameras and Class D extinguisher, the multi-doser | `3b1c730` |
| byu-vcl PR 318, `vertical-lab/repowder/model.py` and `dims.json` | the rePowder atomizer, from measurements at the machine, laid over the tree above (`RP_SHA` in `fetch_sources.sh`; see [PR 318's measured rePowder](#pr-318s-measured-repowder-2026-12-31)) | `e80a925` |
| byu-vcl PR 441, `docs/lab-tour/` | the true-scale CB154 room, its stations and props | `afa65c6` (kept: see [PR 441's new room](#pr-441s-new-room-not-taken-yet)) |
| digital-alloy-lab PR 266, `desktop-lpbf/` | the printer's CadQuery model (`cad/lpbf_low.py`) and its own build animation (`cad/render_build.py`, version 4) | `61c286c` |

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

## Unreal renders on BYU's supercomputer (2026-12-09)

The 2026-12-05 bundles, rendered headless in Unreal Engine 5.8.4 on one NVIDIA L40S of BYU's Office of Research
Computing (issue #519, PR #553), from this branch at `ad7a2a1` with the printer from DAL PR 266 at `61c286c`, and
uploaded unlisted. They supersede the 2026-12-01 Unreal uploads, apart from video 1's labeled cut, which has not been
made from this render. All twelve files (the five videos and video 1's seven chapters) are kept with their sha256 in
the dataset's [`renders/orc-2026-12-09/`](https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/tree/main/renders/orc-2026-12-09).
[`unreal/README.md`](unreal/README.md#rendered-on-byus-supercomputer-2026-12-09) has the files, the checks and how the
uploads were made. The printer has changed since (DAL PR 266: brush powder recovery, the overflow bin,
closed-loop-ready monitoring, tensile-bar modules), so a re-render will follow.

| Video | Length | Unreal, 2026-12-09 (unlisted) | Supersedes (Unreal, 2026-12-01) | Stage-1 preview (2026-12-05) |
| --- | --- | --- | --- | --- |
| 1, machining and assembly | 121.4 s | [WoKNLrSTmJY](https://www.youtube.com/watch?v=WoKNLrSTmJY) | [wp_GlFkqbk0](https://www.youtube.com/watch?v=wp_GlFkqbk0) (the labeled cut, [BnfyI0YvbG4](https://www.youtube.com/watch?v=BnfyI0YvbG4), is not superseded) | [fDnfb-WJl4A](https://www.youtube.com/watch?v=fDnfb-WJl4A) |
| 2, the printer installed in CB154 | 118.4 s | [NqLht3o8TIQ](https://www.youtube.com/watch?v=NqLht3o8TIQ) (rendered 2026-12-06) | [L1aFSqDeqPw](https://www.youtube.com/watch?v=L1aFSqDeqPw) | [pWMJBOHxw8w](https://www.youtube.com/watch?v=pWMJBOHxw8w) |
| 3, the two arms arrive | 98.0 s | [RlTw97RoaZA](https://www.youtube.com/watch?v=RlTw97RoaZA) | [khfDIKXM-Ro](https://www.youtube.com/watch?v=khfDIKXM-Ro) | [I0uVFJBE2yI](https://www.youtube.com/watch?v=I0uVFJBE2yI) |
| 4a, the powder made | 443.6 s | [fQC7X5z7hN0](https://www.youtube.com/watch?v=fQC7X5z7hN0) | [1sH-XdKgwCQ](https://www.youtube.com/watch?v=1sH-XdKgwCQ) (video 4, 4a and 4b joined), with 4b | [EFTFO29aHCs](https://www.youtube.com/watch?v=EFTFO29aHCs) |
| 4b, the print and the turnaround | 214.7 s | [crRA2z5okK0](https://www.youtube.com/watch?v=crRA2z5okK0) | [1sH-XdKgwCQ](https://www.youtube.com/watch?v=1sH-XdKgwCQ), with 4a | not yet (below) |

## Stage-1 previews at 1080p30 (2026-12-05)

Rendered from this branch at 1920×1080 and 30 frames/s, checked with `check_text.py` and uploaded unlisted. OCR found no
text, apart from one false hit in 4a: "GNX" at 5 s, which is arm 2's wrist (its black joint bands), checked by eye. The collision counts come from the audits in [Collision audits of all four
videos](#collision-audits-of-all-four-videos-2026-12-05). Contact sheets show twelve evenly spaced frames.

| Video | Length | Collisions (audit) | Preview |
| --- | --- | --- | --- |
| 1, machining and assembly | 121.3 s | 153 of 3712 frames, all in DAL PR 266's own build animation (below) | [fDnfb-WJl4A](https://www.youtube.com/watch?v=fDnfb-WJl4A) |
| 2, the printer installed in CB154 | 118.4 s | 0 of 3099 | [pWMJBOHxw8w](https://www.youtube.com/watch?v=pWMJBOHxw8w) |
| 3, the two arms arrive | 98.0 s | 0 of 2941 | [I0uVFJBE2yI](https://www.youtube.com/watch?v=I0uVFJBE2yI) |
| 4a, the powder made | 443.6 s | 0 of 12,285 | [EFTFO29aHCs](https://www.youtube.com/watch?v=EFTFO29aHCs) |
| 4b, the print and the turnaround | 214.7 s | 149 of 6441, each listed in [Video 4b](#video-4b) | not yet: its render was stopped at about frame 6,000 (below) |

![Video 1](previews/video1_build_contact.jpg)
![Video 2](previews/video2_install_contact.jpg)
![Video 3](previews/video3_robots_contact.jpg)
![Video 4a](previews/video4a_powder_contact.jpg)

**Video 4b's 1080p render is not done.** It ran 21:57–22:54, drawing only (its audit and its stage-2 record were made
at 20:41–20:47 from the same code, and its bundle is uploaded), and was stopped at about frame 6,000 of 6,441 by the
agent session's 2-hour limit on a background command, before ffmpeg closed the file. To resume, from `lpbf-videos/`
(about 50 minutes on 4 cores; beat 5, the print, runs at about 1.2 frames a second):

```bash
VIZ3D_SIZE=1920x1080 VIZ3D_FPS=30 xvfb-run -a -s "-screen 0 1920x1080x24" python video4b_print.py
python check_text.py out/clean/video4b_print.mp4 --every 2.0
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/clean/video4b_print.mp4)
ffmpeg -y -i out/clean/video4b_print.mp4 -vf "fps=12/$D,scale=480:270,tile=4x3" -frames:v 1 -q:v 3 previews/video4b_print_contact.jpg
cd .. && python3 youtube/yt_service.py upload lpbf-videos/out/clean/video4b_print.mp4 --title "LPBF video 4b, stage 1 preview" --privacy unlisted
```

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
measured times and credits, and how to run it again. The labeled cut of video 1 is PR 449's overlay
(`labels/overlay.py draw`) over the Unreal render. The 2026-12-09 renders on BYU's supercomputer
([above](#unreal-renders-on-byus-supercomputer-2026-12-09)) supersede these uploads, apart from that labeled cut.

### The next GPU render: commands and time (2026-12-05 bundles)

The 2026-12-05 previews above are stage 1. All eleven scenes have been recorded again from this branch, then cooked, checked
(`check.py`: all checks passed) and packed to the dataset's `unreal/` folder, so the GPU step only builds, renders and
encodes. They replace the 2026-12-01 bundles of the same names. BYU's supercomputer rendered these bundles on
2026-12-06 and 2026-12-09 ([above](#unreal-renders-on-byus-supercomputer-2026-12-09)). What to send a rented computer, one step at a time
([`unreal/box/AGENT.md`](unreal/box/AGENT.md); `W` is `/workspace`, `B` is `W/lpbf/byu-vcl/lpbf-videos/unreal/box`):

```bash
# 1. set up, at this branch's last commit: REF is its full hash
curl -fsSL https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/REF/lpbf-videos/unreal/box/setup.sh | bash -s -- REF
# 2. the engine (prints its version if /workspace still has it; otherwise AGENT.md step 2)
bash B/engine.sh
# 3. the bundles
bash B/fetch.sh \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video1_intro.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video1_kit.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video1_chamber.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video1_parts.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video1_module.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video1_process.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video1_tray.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video2_install.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video3_robots.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video4a_powder.tar.zst \
  https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2/resolve/main/unreal/video4b_print.tar.zst
# 4. two lanes side by side, about equal in time (lane a has nine builds, lane b two): video 1's seven chapters, joined, then 4b and video 3 queued
#    behind them in the same lane; 4a and video 2 in lane b
LOOK=/workspace/lpbf/byu-vcl/lpbf-videos/unreal/look.json
bash B/chain.sh --matkeys --look $LOOK --join1 video1_intro video1_kit video1_chamber video1_parts video1_module video1_process video1_tray
bash B/chain.sh --matkeys --look $LOOK video4b_print video3_robots
bash B/chain.sh --lane b --matkeys --look $LOOK video4a_powder video2_install
```

**Expected GPU time** (an RTX PRO 6000, from the 2026-12-01 measurements in [`unreal/README.md`](unreal/README.md)):

| Lane | Scenes | Frames | Rendering at 0.2–0.33 s a frame side by side | Builds and renderer starts |
| --- | --- | --- | --- | --- |
| a | video 1 (seven chapters, joined), 4b, video 3 | 13,094 | 44–72 min | 9 × (75–140 s + 50 s): 19–29 min |
| b | 4a, video 2 | 16,859 | 56–93 min | 2 × (75–140 s + 50 s): 4–6 min |

So **about 1 h to 1 h 40 min** for both lanes, which finish within a few minutes of each other, plus about 6 minutes for the first editor start on a cold shader cache.
Add about 25 minutes if `/workspace` no longer holds the engine (8 minutes for the download, 16 for the unpack). On
2026-12-01 the eleven scenes (19,544 frames then, 29,953 now) rendered in 75 minutes, which scales to about 1 h 55 min, the top of that range.

Then download the videos from the results server, run `../check_text.py` on each, draw video 1's labels
(`../labels/overlay.py draw`), upload, and ask the agent to stop the computer.

**The fill light's keys need a second look.** `look.json` keys the chamber's fill light frame by frame for
`video2_install` and `video4b_print`, from their 2026-12-01 renders. Both have since changed length and cameras, so
the keys no longer line up with their dark shots. After the first render, run `python unreal/fill_keys.py` on those
two videos, replace their keys in `look.json`, and render the dark shots again with `chain.sh --range A:B`.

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
- **Three loose items move aside** (`stage.AISLE_PROPS`): the chair just inside the page-bottom doorway goes to the
  far end of the aisle, by the cabinet; the tall bin beside it and the stool in the corner between the two doorways
  go outside, by the transformer.
- **The heat exchanger moves off the rePowder's door side** (2026-12-05, `stage.HX_AT`; Sterling on PR 488: "move
  what has to move in the enclosure so it does, following PR 318's turnaround layout"). PR 441 draws it on the floor
  144 mm from the chamber's left wall, where the chamber door opens, so no arm could reach the door. PR 318's
  turnaround works from that side (the plate swap with MiR250 2 at model (-600, -720), the vacuuming, the brushing
  from `atom_container.A_LEFT`). It moves 594 mm along the desk's front into the tall bin's place against the powder
  cabinet (world x 539..1139, y -1430..-825: 5 mm from the cabinet, 3 mm from the desk, 5 mm from the Nilfisk), and
  its chilled-water lines to the rePowder get about 0.6 m longer. PR 318's own model puts its heat exchanger behind
  the machine's right side, where our press table stands; PR 441's walk of 30 November puts it at the back wall
  (next section). Videos 2 to 4 all draw it in its new place.
- `v3_plan.obstacles()` applies the same layout, so every route check sees the room as it is drawn.

The island layout (`LPBF_LAYOUT=island`) still builds the shared set as first uploaded, but the reworked scripts are
written for the enclosure (video 2 refuses to run with it); the first versions are in git history.

![The enclosure layout as first drawn: across the enclosure, and from above the atomizer](previews/enclosure_layout.jpg)

## PR 441's new room (not taken yet)

PR 441 at `7088cce` (2026-12-05) is not a redrawn enclosure but a different room: CB154 rebuilt from the walk of
30 November, 310 objects, with the enclosure 5.2 m long instead of 4.27 m. What matters here: the rePowder stands
1.15 m further right, the heat exchanger is against the back wall, both doorways have moved, and the doser's prep
table and a second table stand where the printer's bench goes in the layout above. `export_cb154.mjs` breaks against
it, and about 170 positions in videos 2 to 4 (`lpbfvid/places.py`, `stage.py`, `v3_plan.py`, the routes and stops in
each script) are measured in the old room. So these videos stay at `afa65c6` until Sterling decides where the
printer's bench goes in the new room. To move: set `TOUR_SHA` in `fetch_sources.sh`, mend `export_cb154.mjs` against
the new scene, re-place the bench, the charge station's two tables and the stops in `places.py`, then run each
script's route check (`V2_CHECK=1 python video2_install.py`, `python video3_robots.py audit`,
`python video4b_print.py audit`) and arm audit (`ARM_AUDIT=1`).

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
- **The container** (reworked 2026-12-05, below). A lift under it (invented: nothing in the repos, AMAZEMET's
  documents or DAL's SOPs has one; PR 318's own container step holds the weight with a second arm and was never
  animated clear of collisions, and DAL's SOP has a person hold it) takes its weight. Arm 1 pulls the clamp's front
  half open by the 16 mm lug on its front, with the fingers closing across the lug; closing on its height hits the
  chamber and the valve lever. The lift then lowers the container 20 mm, rolls it 235 mm out on floor rails, clear of
  the chamber, and raises it 768 mm (3 mm and 801 mm since PR 318's measured model:
  [below](#pr-318s-measured-repowder-2026-12-31)). Any lower, and every IK branch at the container puts the arm's
  forearm in its own cabinet. No MiR250 stop nearer the container fits between the rePowder and the printer's bench.
  The arm takes the container by its valve lever, PR 318's stand-in for a lifting point, and stands it on the cradle
  on its cabinet.
- **The dose didn't render.** The falling powder was drawn as points, which the Unreal cook turns into 0.8 mm grains.
  It is now a thin mesh column with a few grains (`chargestation.stream`).
- **The atomizer model with cameras and screens.** DAL PR 189's camera units and displays (`atom_cams`) are on the
  rePowder, the top one parked for loading, and the drives keep clear of them (`places.CAM_UNITS_BOX`).
- **The loading shot (from about 250 s; reworked 2026-12-05).** The camera over the furnace's front right looked
  across arm 1's own path, since the arm comes in from that side (`atom_latch.A_AT`). From the tong's take to the
  fourth cup, its upper arm crossed the crucible. The camera (`C_LOAD`) now looks in from the front, a little left
  (model frame (−150, −820, 2000) mm), so the crucible and the four cups stay in view and the arm stays on the right
  of the frame.

What the audit found in video 4a, by part (frames with any collision, at 30 frames/s; `ARM_AUDIT=1` with
`V4A_FROM`/`V4A_STOP`, 2026-12-05):

| Beats | Frames | With collisions |
| --- | --- | --- |
| 1–3: in, and the charge (the clean container riding along in its cradle) | 5990 | 0 |
| 4–6: to the furnace, the furnace, the melt | 4370 | 0 |
| 7: the valve shut, the container off, a clean one on, out to the printer's bench | 1925 | 0 |

The 1080p render ran the same audit over the whole video alongside: 0 of 12,285 frames, arms and movers. The audit checks every frame in which something can move; a still hold repeats the frame before it, so the video has 13,308 frames. The bore wand's 0.3 mm graze of
the press's shuttle in beats 1–3 is no longer found. Two things came back on 2026-12-05 and were fixed:

- **Beat 7's new moves.** These were 48 frames at first. The shut lever hangs 68 mm lower, so the lift now raises
  768 mm instead of 700. The second cradle now stands on the arm's mounting plate. The clean container is turned in
  its cradle and taken from the other side, clear of the full container's lever. At the hand-off, the arm backs off along
  the tool's own axis.
- **Beats 4–6: 25 frames.** The arm came back to the safety pin and to the lid's knob on a different joint branch
  than it took them by, with its forearm in the top camera unit's arm. It now reuses the branch the pin was taken out
  by, and the joints open_lid left the knob with (`lpbfvid/furnace.py`).

The first video 4a had 211 of 1284 frames with collisions. The movers pass found nothing in any part.

The 1080p render's contact sheet is in [Stage-1 previews](#stage-1-previews-at-1080p30-2026-12-05).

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
| 3db99e5 (2026-12-03) | 213 of 6441 | 7.1 s |
| Now (2026-12-05) | 149 of 6441 | 5.0 s |

What changed on 2026-12-05:

- **The reservoir's way back in.** With PR 318's lever convention, the full container's lever is taken shut, with the
  fingers closing level. That left arm 2 on another joint branch for the rest of beat 3, and its forearm went into
  the bench's top as it took the reservoir back in (1.9 s). The reservoir now goes back by the joints it came out
  with.
- **The build plate's rim wiper** (DAL PR 266's part 028, a split PTFE ring in the piston) wipes the plate by design.
  It is now left out of the audit, like the O-ring.
- **The chamber door's handle.** Opened fully, the 2F-85's fingertip swung 12–25 mm into the door's panel. The
  fingers now open only to 19 mm on the bar. Holding the grasp square for less of the swing (from 55° instead of
  75°) was tried and put the wrist into the bench.

What is left, frame by frame (frames of video 4b at 30 frames/s, in [`audits/video4b_print.json`](audits/video4b_print.json)):

- **Beat 10, the jar swap at the rack: 101 frames** (5602–5704, 3.4 s). Arm 2 sets the used jar down on rack seat 1
  and takes the clean one from seat 0. The forearm goes through the plate fingers' parked caps, and wrists 2 and 3
  ride on the cabinet's top. Moving across to the clean jar, the upper arm meets it. On the way out, the gripper
  sweeps through the used jar (up to 50 mm). The seats are on arm 2's own cabinet, 240–320 mm from the arm's base,
  and no IK branch reaches a fin there from −x without folding the wrist onto the cabinet. The fix needs a choice:
  move the jar seats out to the cabinet's far end (with the storage block off arm 2), or redesign the seats so the
  jars are taken from above.
- **The jars' fin at the printer: 16 frames.** Taking the used jar out: 5483, 5516–5517. Putting the clean one in:
  5731, 5754–5755, 5779–5782, 5786–5791. The left finger goes 3–12 mm into the laser guard's panels, its sliding
  door and an optics bridge post, and once the clean jar goes 1.5 mm into the guard frame. The fin sits close under
  the guard. DAL PR 266's printer side (with the widened trough) will settle where the jar and its fin go.
- **The upper arm brushes the clean jar on rack seat 0: 16 frames** (3399–3405 in beat 7, 5029–5037 in beat 9). Both
  are joint moves the planner found no clear path for in 10,000 iterations: the plate fingers out to the door, and
  back over the stand.
- **The upper arm touches its own gripper: 12 frames** (3779–3790), as the finished plate goes down into rack seat 1.
- **The chamber door's handle: 4 frames** (3185–3186, 5324–5325). The left fingertip is 3–6 mm into the door's panel
  as the fingers leave the open door's bar and come back to it.

### The container and the turnaround (2026-12-05)

- **The valve is shut before the container comes off.** Arm 1 takes the red lever at its end from the front, the
  fingers across the bar, and pulls it down a quarter turn about the valve's stem, before the lift takes the weight
  and before the clamp opens (PR 318's `atom_container` step 6, from DAL's SOP: "close the container's valve ('pull
  down and move')", T2 53:39). Which way is shut is PR 318's assumption; video 4b now follows it too (it had the
  lever the other way round), so the full container reaches the printer with its lever down and arm 2 opens it by
  turning the lever back up.
- **A clean container goes back on.** It rides in a second cradle on arm 1's cabinet (`powdercan.CRADLE2`), empty,
  its valve shut, as PR 318's MiR250 2 brings one in its cradle B. Once the full container is in the first cradle,
  the arm sets the clean one on the lift where the full one stood, the lift takes it back in and up into the open
  clamp, the arm pushes the clamp's front half shut by its lug and opens the new container's valve, lever back up
  (DAL's SOP, Powder Collection 10: "reattach the cup with its valve open"). Video 4b starts with it on, clamped.
- **digital-alloy-lab PR 331's cup is not drawn.** Its recommended cup (B') has no valve by design and sits on a 3 in
  tri-clamp, so it can't stand in for a container that is shut by its valve, clamped by this flange and carried by
  its lever. Its model of the stock AMAZEMET cup is the one drawn here, from PR 318.
- **The heat exchanger is off the rePowder's door side** (see [Where the printer stands](#where-the-printer-stands-corrected-2026-11-30)),
  so a MiR250 can now stand at the chamber door, where PR 318's turnaround works.

PR 318's turnaround (`atom_reel.ORDER`, `atom_timeline`) runs:

1. the cameras parked;
2. the latch;
3. the container: brush the powder down into it, shut its valve, take it off, put a clean one on;
4. the chamber vacuumed (`atom_vacuum`);
5. the atomizing plate swapped (`atom_plate`: the door, the upper sonotrode off, the plate to its slot, a new plate at
   50 N·m, a wet test);
6. the crucible out;
7. the crucible recoated with boron nitride at a hood (`atom_bn`, which dries overnight, so a spare crucible keeps it
   off the critical path);
8. the crucible back in.

Of those, video 4a now shows the latch, the valve, the container off and the clean one on. Three of the five steps in
the review are not chamber cleaning in PR 318:

- the BN coat is the crucible's, done at a hood with the crucible out;
- `atom_sleeve` is a study of how far up the arm the powder reaches (a sleeve for the arm);
- `atom_reel` joins PR 318's clips with title cards.

**Not shown yet (2026-12-05), and how to resume each.** PR 318 does all three from the chamber door, with MiR250 2's
arm (`atom_plate`: "MiR 2's UR10e + 2F-85 does every step at the door; MiR 1 waits at the right"). Since the heat
exchanger moved, a MiR250 fits there: world (1680, −1520), heading 0, clear of the room by `v3_plan`. In video 4a, arm
2 waits on its charger outside, so the natural port brings it in through the page-right doorway, as video 4b does, to
that stop while arm 1 works the container at the front.

1. **The brushing** (`atom_container` steps 2–5, with `atom_brush`'s tool, its rest and its head magazine). This goes
   between beat 6 (the melt) and the valve being shut in beat 7: the door is opened, the cone, the view port and the
   catch bowl are brushed down into the container, and the head is stripped into the waste can. The rest goes on arm
   2's cabinet.
2. **The vacuuming** (`atom_vacuum`, with the Nilfisk that `places.VACUUM_C1` already moved to the aisle's dead end).
   This goes after the clean container is on.
3. **The atomizing plate's swap** (`atom_plate` with `atom_plate_tools`): the plate's slot, the new plate and the
   torque tool go on arm 2's cabinet, as PR 318 has them.

The brushing goes into beat 7, before the valve is shut; the vacuuming and the plate's swap are new beats after
beat 7's clean container, in that order. To resume, from `lpbf-videos/`:

```bash
# audit beat 7 and what follows on its own, without drawing (a few minutes): aim for 0 frames, arms and movers
ARM_AUDIT=1 V4A_FROM=7 V4A_NAME=v4a_from7 xvfb-run -a python video4a_powder.py
# then 4a again at 1080p30, with its audit and its stage-2 record alongside (about 90 minutes on 4 cores)
VIZ3D_SIZE=1920x1080 VIZ3D_FPS=30 VIZ3D_AUDIT=1 LPBF_RECORD=out/record xvfb-run -a -s "-screen 0 1920x1080x24" python video4a_powder.py
python check_text.py out/clean/video4a_powder.mp4 --every 2.0
# and its bundle again, replacing the dataset's copy
python unreal/cook.py out/record/video4a_powder bundles/video4a_powder
python unreal/check.py out/record/video4a_powder bundles/video4a_powder     # must end "all checks passed"
python unreal/pack_bundle.py bundles packed video4a_powder --upload
```

With arm 2 back on its charger at the end (`powdercan.A2_WAIT`), video 4b doesn't change.

## Collision audits of all four videos (2026-12-05)

Every frame of every video at 30 frames/s, with PR 318's `collide.py` (FCL mesh against mesh, round 11's rules: a
contact counts once it is deeper than 1.5 mm). Two passes: the arms and what they hold (`collide.Auditor`), and
everything else that moves (`collide.Movers`). `VIZ3D_AUDIT=1` runs both alongside a render; `ARM_AUDIT=1` runs them
without drawing. The reports are in [`audits/`](audits/).

| Video | Frames | Arms | Movers | What changed to get there |
| --- | --- | --- | --- | --- |
| 1 | 3712 | no arms | 153, all in DAL PR 266's own build animation (below) | the new check itself, `lpbfvid/audit_record.py` |
| 2 | 3099 | 0 | 0 | below |
| 3 | 2941 | 0 | 0 | below |
| 4a | 12,285 | 0 | 0 | the valve and the clean container, the pin and the lid's knob reached by their own branches; see [Video 4](#video-4-reworked-after-the-review-on-pr-488-2026-12-03) |
| 4b | 6441 | 149 | 0 | the reservoir's way back, the rim wiper, the door's handle; what is left is listed in [Video 4b](#video-4b) |

On PR 318's measured rePowder these counts change for video 4a: see [below](#pr-318s-measured-repowder-2026-12-31).

**Video 1** draws on DAL PR 266's own stage, which PR 318's audit can't see, so its stage-2 record is replayed frame by
frame into `collide.Movers` (`python -m lpbfvid.audit_record out/record/v1_<chapter>`). The machining's own contacts
are sorted out first, by the labels the record now carries: the cutter in the stock it removes, the cutter's side past
the removed volume into the finished part (DAL sizes the cutter from the removed volume's smallest extent, so its
zigzag reaches the walls), the finished part against the stock still on it, the torch at the joint it welds, and the
fixtures against what they hold. What is left is DAL's assembly animation moving a part along a straight path into
its place through parts already there, or two parts drawn overlapping where they seat. None of it is ours to change:
video 1 drives DAL's `render_build.py` unchanged apart from the pace, the text and the tray.

| Chapter | Frames | Contacts |
| --- | --- | --- |
| intro, kit, chamber | 0 of 1089 | none (the chamber's 402 frames of machining contacts are cuts) |
| parts | 1 of 202 | frame 179: the process module's base plate appears through the honing and boring extras still on the stage, for one frame between two operations |
| module | 26 of 611 | 178–181: the bore seal 12 mm into the piston head as it goes on; 260–281: the build plate's bayonet spigot 6 mm into the heater block's socket (drawn overlapping when seated, the same 6 mm video 4b leaves out as a seated part) |
| process | 68 of 1165 | 285–291: the wall liners through the chamber body as they drop in; 347–377: the recoater's ball screw 50 mm through the chamber body and the liners as it slides in, and its carriage and blade holder through the guide rail; 767–784: the reservoirs' dovetail rails 3 mm into the load cell; 1050–1071: the f-theta lens 50 mm through the window flange, retaining ring and lid as it comes down |
| tray | 58 of 645 | 40: the rack frame through the process fibre; 168–242: the gas module's parts arriving, the hoses through the scroll pump, blower and filter (the hoses are drawn whole, from their ends' final places, as they move in), and the isolation valve, the Pirani tee, the argon and O2 lines through the laser guard panels and the optics bridge posts |

**Video 2: 0 frames.** The doorway's strips are soft (left out of both passes, as in 4b) and swing at most 40° the way
the lift table goes; at 64° they reached the multi-doser's table, now inside. The chamber's gas and the laser's light
are fluids. The lift table's stiffening frame is inboard of its scissor arms. The set-down rocks on the feet's edge
instead of sinking 3 mm into the bench. The O2 line comes in from the back left (straight down went through the gas
hoses), and the process fibre is fed out from the laser source along its length: no straight move brings it in clear
of the guard and the rack's side panel.

**Video 3: 0 frames.** The strips as in video 2; the chargers' floor plate and sprung contacts are soft (they sit under
the MiR250's skirt, which PR 318 draws down to the floor); three joint moves are planned round the MiR250's camera mast.

## PR 318's measured rePowder (2026-12-31)

The rePowder is now PR 318's model refined with Audrey's readings at the machine
([PR 318's summary](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-8238872463)). `fetch_sources.sh`
lays `vertical-lab/repowder/model.py` and `dims.json` from `e80a925` over the PR 318 tree at `3b1c730`, so the arm,
the MiR250, the multi-doser and the audit stay as they were. `RP_SHA` there is the one line to change for a newer
model, and the mesh cache is keyed on the model's own hash. `dims.json` marks every dimension measured, video, vendor
or assumed. Its origin is Mark A, the floor under the cone's axis, which is x 288 in the model's own frame.

**What changed on screen** (`lpbfvid/atomizer.py`):

- **New measured parts.**
  - The cone (spigot, flange, side port, funnel and frame plate), with its KF face at z 246.
  - Two toggle latches on the cone, the water couplings with their two Ø18 hoses down to the floor, and the tower's
    cable.
  - The base frame. Its rails are 92 to 134 mm high and now start 4 mm behind the axis; they used to start 150 mm in
    front of it.
  - The blue cabinet. Its front is 17 mm further forward (y 148) and its underside is 41 mm lower.
- **The cup is lower.** The cup is still the videos' model (the clamp, the container with its own valve and lever, and
  the splash plate), but it sits 50 mm lower, on the measured joint. The container's base is at z 10, 10 mm above the
  floor.
- **The videos' airlock valve is hidden.** That is the valve between the cone and the clamp (PR 318's `VIDEO_ONLY`).
  The measured cone has none, and PR 318's export leaves it out.
- **One correction to PR 318's numbers** (`atomizer.DIM_FIXES`, also in the cache key). The hose loop's far leg spans
  166 to 184 mm from the axis, so its centre is 175 mm. `dims.json` has 166.
- **`FOOT_C` is kept**, so the cone's axis stays where videos 2 to 4 have it. Centring on the measured feet instead
  would move the machine 96.5 mm right and 77 mm forward, and every arm path at the machine would move with it.
- **What hangs on the cup moved down with it.**
  - The arm now takes the container's lever on the container's own frame (`atomizer.HANDLE_ON_CAN`). `HANDLE` is
    (356, −94, 225), 50 mm lower.
  - `powdercan` puts its container on that same base.
  - The lift under the container is now one function, `powdercan.add_lift`, shared by videos 4a and 4b. It is
    narrower than before: a carriage of ±58 mm, rails at 40 to 56 mm and a platform of radius 60. That keeps it left
    of the keep-out.

**Audrey's keep-out.** Audrey asked that nothing go right of the couplings, from 66 mm out and down to the floor
(DAL `atomizer-collection-cup/robot/readings.md`, branch `claude/issue-646-20261223-1913`).

- `atomizer.KEEP_OUT` reads that as a box in Mark A's frame:
  - x 65.97 (the couplings' edge) to 342 (the cabinet's right side);
  - y −120 (the chamber's front) to 148 (the cabinet's front);
  - z 0 to 331 (the couplings' top).
- `lpbfvid/keepout.py` checks that box on every frame of videos 3, 4a and 4b under `ARM_AUDIT=1`. It tests every
  vertex of both units (the MiR250, its cabinet, the arm, the gripper and what it carries), and of the lift. It writes
  `<video>_keepout.json`.
- It also counts a stricter reading, which carries the box forward to the walkway line (y −400) and so takes in the
  floor in front of the chamber.

**Grasps.** PR 318's audit lets the gripper touch the part it is taking, but it never checks that it does. A grasp
planned on a part that has since moved closes on air and still passes. `lpbfvid/graspcheck.py` closes that gap. At
every grasp an arm records, it measures the shortest distance to the part the grasp names from whatever takes it: the
gripper, the meshes drawn on its fingers (video 4b's plate fingers), what the arm holds, and a tool let go of in the
same frame (PR 318's tong hands its hold to the cup it shuts on). More than 2 mm counts as a miss, and the results go
to `<video>_grasps.json`.

**Video 4a's container beat had to be re-planned.**

- On the new model, the old moves collided in 154 of the 1925 frames from beat 7 on. Wrist 1 and the forearm hit the
  floor and the lift's rails while the arm worked the lever, because the lever's end is now 50 mm lower.
- The fingers also went 25 mm into the keep-out. The arm took the lever 70 mm out from its stem, so the fingers
  reached Mark A x 90.
- Three changes fix it:
  - The arm now takes the lever 36 mm from its stem (`LEVER_R`).
  - Its joint move ends 150 mm in front of the lever, and it goes straight in from there (`LEVER_VIA`). Ending 180 or
    260 mm in front folds the arm into its own cabinet.
  - The lift lowers the container 3 mm off the joint (DAL's figure). The old 20 mm would now put it into the floor.

| Video (`ARM_AUDIT=1`, every frame at 30 frames/s, PR 318 at `e80a925`) | Frames | Arms | Movers | Keep-out | Strict keep-out (to y −400) | Grasps more than 2 mm off |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 3099 | no arms | 0 | not checked (no arms) | not checked | – (no arms) |
| 3 | 2941 | 0 | 0 | 0 | 0 | none (no grasps) |
| 4a | 12,299 | 0 (three paths fixed, below) | 95, in 5 runs: the lid's back (72) and the container in the lift (23), below | 0 | 562 | 0 of 89 (largest gap 0.4 mm) |
| 4b | 6441 | 149, the same 45 runs as before ([Video 4b](#video-4b)) | 0 | 0 | 0 | 2 of 15: both overflow jars, taken 18 mm off their fins (beat 10, not from this change) |

**What the audits found on the new model.** Videos 2, 3 and 4b come out exactly as before. Video 4a had arm contacts
in three places, and all three are fixed:

- **Beat 7, the container's lever:** 154 frames (above).
- **Beat 3, the charge:** frames 3043 to 3047 before the fix. The fingers opened during the joint move to a plug at
  the rack, but the move was planned and checked with them as they were, so the right finger went 0.3 mm into the
  cabinet and into its right side door. They now open first (`chargeflow.ChargeFlow.layer2`).
- **Beat 5, the furnace:** frames 7302 to 7354 before the fix. PR 318's latch work opens the fingers fully to let the
  latch's loop fall, and the left finger went 0.3 mm into the cabinet's front and stayed there while the arm backed
  out. The fingers now open only as far as they did coming onto the loop (`furnace.Furnace.unclamp`, `LET_GO`).

Both grazes came from the measured cabinet front, at y 148, which is 17 mm further forward than in the videos' model.
Two contacts are left, and neither is an arm path:

- **The lid's back goes 12 mm into the cabinet's front as the lid shuts** (movers, 72 frames). This is PR 318's own
  item 1: the lid comes from the videos and the cabinet front from the readings, and they overlap by 12 mm.
- **The container runs into the lift and the clamp** (movers, 23 frames). As it is lowered 3 mm and rolled out, the
  container, its powder and the splash plate go up to 6 mm into the lift's carriage and column and into the clamp's
  front half. The lift does not fit (see "Still needs a person" below).

**Before and after.** These are made with `rp_stills.py`. The left side is PR 318 at `3b1c730` and the right side is
`e80a925`. The orange box is the keep-out. Arm 1 stands at video 4a's container stop with its fingers on the lever.

![rePowder before and after: front right, cup](previews/rp_e80a925_compare_1.jpg)
![rePowder before and after: right, rails](previews/rp_e80a925_compare_2.jpg)

The next sheet uses three of the videos' own shots (`rp_stills.py --video-views`), drawn the way the videos draw
them:

![rePowder before and after in the videos' shots](previews/rp_e80a925_compare_3.jpg)

**Finished videos that show the old rePowder.** Everything rendered before this change does: videos 2, 3, 4a and 4b
(video 1 has no rePowder). That covers ORC's Unreal renders of 2026-12-09, the 2026-12-05 stage-1 previews, and the
2026-12-05 bundles in the dataset's `unreal/` folder. How much the change shows:

- **4a: clearly.** Beat 7 works the cup in close-up (C_CONT and C_CONT_LO, above).
  - The cup hangs 50 mm higher, on the videos' outlet, with the airlock valve.
  - The couplings, the hoses and the frame plate are missing.
  - The base frame is black and starts in front of the axis.
  - The arm takes the lever further out.
  - Beats 5 and 6, the furnace, change little: PR 318 left the furnace, its lid and its latch as they were (the
    crucible's datum is still z 1219.2), though the cabinet behind them is 17 mm further forward.
- **4b: barely.** The rePowder only shows at room scale, across the aisle from the printer, and the container handed
  over is the same.
- **2 and 3: barely.** The rePowder is only a backdrop at room scale. Video 2's last shot comes closest, and even there
  the cup is out of frame and the change is a few pixels at the bottom edge.

**Still needs a person.**

- **The lift does not fit.** On the measured joint, PR 318's container hangs only 10 mm above the floor. The lift needs
  about 25 mm under it (a 10 mm carriage and a 12 mm platform), so the container runs into it (above). A 3 mm drop
  also leaves the splash plate in the clamp's front half as the lift rolls out; the old 20 mm cleared the clamp but
  would now put the container into the floor. The lift is our own invention, so how the container should come off is
  a design question. Three options:
  - a support from the side (PR 318's fork);
  - a shallower carriage in a recess in the floor;
  - DAL's catalog cup, which leaves 23 mm under its cap for a 15.1 mm plate that slides out to the left.
- **The keep-out's depth.** This change reads Audrey's zone as the space under the chamber (y −120 to 148). Under the
  stricter reading, out to the walkway line (y −400), video 4a is inside it for 562 of its 12,299 frames. Arm 1's
  MiR250 crosses it four times as it drives in and between the stops. The gripper and wrist reach into it while they
  work the container's lever and the clamp's lug from the front right, in front of the chamber.
  Taking the container from the left or the front only would mean a new container stop, and no stop nearer the heat
  exchanger fits ([above](#video-4-reworked-after-the-review-on-pr-488-2026-12-03)).
- **The cabinet's front at the furnace's height.** The lid's 12 mm overlap is the videos' lid against the measured
  cabinet front (y 148). PR 318 asks for that reading. Once it is in `dims.json`, moving `RP_SHA` and running the
  audits again shows whether the overlap goes away.
- **`FOOT_C`.** Either keep the axis where the videos have it (this change does), or centre on the measured feet and
  re-plan every arm path at the machine.
- **Re-rendering.** Decide whether to re-render 4a, and 2, 3 and 4b to match. Each would need recording again, then
  cooking and packing (see [Stage 2](#stage-2)). Nothing has been re-rendered or uploaded.

## Assumptions

Sterling placed the printer (2026-11-30, above). Nothing documents how the arms get around or how powder reaches the printer.
What each video assumes is listed in its own docstring or `NOTES`/`ASSUMPTIONS`, and in `lpbfvid/stage.py` for the
shared set (where the printer and the moved items stand, the parking spot of the two arms), and
`lpbfvid/powdercan.py` for the hand-off between video 4's halves (the powder container on the printer's bench).
