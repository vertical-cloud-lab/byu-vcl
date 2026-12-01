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

## Assumptions

Sterling placed the printer (2026-11-30, above). Nothing documents how the arms get around or how powder reaches the printer.
What each video assumes is listed in its own docstring or `NOTES`/`ASSUMPTIONS`, and in `lpbfvid/stage.py` for the
shared set (where the printer and the moved items stand, the parking spot of the two arms), and
`lpbfvid/powdercan.py` for the hand-off between video 4's halves (the powder container on the printer's bench).
