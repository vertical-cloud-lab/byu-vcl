# Four text-free videos: the desktop LPBF printer and the lab around it (issue #444)

Rendered animations with **no text at all** (no titles, captions, labels, logos, UI or numbers), for Sterling to
narrate:

| Script | Video |
| --- | --- |
| `video1_build.py` | Machining and assembly of the desktop LPBF printer, as a first-time viewer would see it |
| `video2_install.py` | Bringing it into CB154 and installing it on the island, across from the atomizer |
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

## Where the printer stands (corrected 2026-11-30)

The four videos uploaded on 2026-11-30 show the printer on the black-top island, the first run's guess. Sterling
corrected that the same day: **the printer goes inside the atomizer enclosure, opposite the atomizer.**
`lpbfvid/stage.py` now has both layouts, chosen by `LPBF_LAYOUT`:

- `enclosure`: the printer on the plain bench video 1 ends on (2.7 × 0.94 m, top 857 mm up), against the
  enclosure's page-bottom wall, the one facing the atomizer, with its front to the atomizer across the aisle.
  PR 441 draws the prep table on that wall, so **the prep table, the powder doser and AirGradient monitor on it, and
  the small bin beside it move 0.87 m straight out through the wall** to stand against its outside face. Nothing
  else moves. The bench stops 68 mm short of the strip doorway in that wall, so the printer's centre is 0.58 m to
  the left of the atomizer's.
- `island` (still the default): as uploaded.

![The enclosure layout: across the enclosure, and from above the atomizer](previews/enclosure_layout.jpg)

**Videos 2, 3 and 4 are not moved to the new layout yet.** Only the shared set is. Each script still names the
island in its routes, docks and cameras, so running one with `LPBF_LAYOUT=enclosure` today gives the right room and
the wrong action. What each needs:

| Script | What still assumes the island |
| --- | --- |
| `video2_install.py` | the whole install: the lift table's route to the island's edge, where each module is set down (`ISL`, `EDGE_Y`, `DOCK_Y`), the services run, most cameras. The modules now have to come through a strip doorway to the bench. |
| `video3_robots.py` | unit 2's route to `stage.PRINTER_DOCK` (the dock itself follows the layout) and the cameras on it. The dock is now inside the enclosure, and as PR 441 draws the doorways a MiR250 does not fit through until the chair and bin just inside are moved, as video 4 already does for arm 1. |
| `video4a_powder.py` | `ISLAND_STOP`, the `C_ISLAND` camera, arm 2 waiting at the dock, and the multi-doser's place: use `Set.station_xy("doser")`, since the prep table moved. |
| `video4b_print.py` | `EDGE`, `DOCK2`, the fill dock on the island's edge, the cameras. |
| `lpbfvid/powdercan.py` | `HANDOFF`: the container is set down on the island's top between the two halves. |

When all three are reworked and rendered, make `enclosure` the default in `stage.py`.

**One thing to settle first: can a mobile arm get into the enclosure at all?** With the printer inside, both arms
have to. `v3_plan.py` measures the unit at 0.79 m across with its extinguisher. As PR 441 draws the enclosure, a
frame post stands 0.16 m inside each strip doorway (`enclosure:side:0/panelEdge/3` at x 3180..3220 mm, and
`side:1/panelEdge/2` at y -2113..-2073 mm), which leaves 0.77 m clear in the page-bottom doorway and 0.75 m in the
page-right one. `v3_plan.clearance` gives 0 mm for a unit crossing either wall line, at any position and heading.
Video 3 keeps its unit outside for that reason. Video 4a, as uploaded, drives arm 1 in at x = 3340 mm, where its
outline overlaps that post. So either the real doorways have no post in the opening and PR 441's model should lose
it, or the arms cannot drive in and the printer has to be served some other way. Sterling knows the room.

## Assumptions

Nothing documents where the printer goes in CB154, how the arms get around, or how powder reaches the printer.
What each video assumes is listed in its own docstring or `NOTES`/`ASSUMPTIONS`, and in `lpbfvid/stage.py` for the
shared set (printer on the island, parking spot of the two arms).
