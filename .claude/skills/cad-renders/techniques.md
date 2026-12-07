# Techniques, as they appear in the scripts that ran

Each section quotes or points to code that produced a committed render. Commit links are the PR
heads at the time of writing: charge [`2a608d6`](https://github.com/vertical-cloud-lab/byu-vcl/tree/2a608d6/atomizer-charge/cad)
(#232), OT-2 lid mount [`f910ed5`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f910ed5/ot2-overhead-camera/lid-mount/cad)
(#234), PiPER wrist mount [`f22311a`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f22311a/piper-camera-mount/cad)
(#245, continued in robot-arms#10), atomizer steps [`5212d8e`](https://github.com/vertical-cloud-lab/byu-vcl/tree/5212d8e/atomizer-training/viz3d)
(#255) and vertical lab [`0b3a493`](https://github.com/vertical-cloud-lab/byu-vcl/tree/0b3a493/vertical-lab) (#318).

## Contents

1. [Environment and run times](#1-environment-and-run-times)
2. [CAD to mesh](#2-cad-to-mesh)
3. [The plotter and the render style](#3-the-plotter-and-the-render-style)
4. [Text, labels and callouts](#4-text-labels-and-callouts)
5. [Cutaways and cross sections](#5-cutaways-and-cross-sections)
6. [Animation: groups, eased steps, holds](#6-animation-groups-eased-steps-holds)
7. [Writing MP4 and GIF](#7-writing-mp4-and-gif)
8. [Checks before rendering](#8-checks-before-rendering)
9. [Reviewing frames](#9-reviewing-frames)
10. [A 1:1 drill template](#10-a-11-drill-template)
11. [Headless gotchas](#11-headless-gotchas)

## 1. Environment and run times

Everything ran on GitHub-hosted Ubuntu runners (4 cores, 16 GB, no GPU) with software OpenGL
(Mesa) under Xvfb. No script needed a GPU.

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
pip install cadquery pyvista pillow numpy            # build123d instead of cadquery for #232's path
sudo apt-get install -y xvfb ffmpeg gifsicle          # libgl1-mesa-dri too, if the image lacks it
xvfb-run -a -s "-screen 0 1920x1080x24" python render.py
```

Versions written down in the record:

| Where | Versions |
| --- | --- |
| #232 [`atomizer-charge/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a608d6/atomizer-charge/README.md) | "tested: build123d 0.13.0, pyvista 0.49.0, VTK 9.7.0" |
| #318 branch, `modules/miniature-powder-doser/miniature-doser/module_views.py` | `pip install "cadquery-ocp>=7.9.3.1,<8.0" pyvista==0.49.0 pillow` ("8.0 moved TDF_LabelSequence") |
| #234, #245 `cad/requirements.txt` | `cadquery>=2.4`, `numpy`, `pyvista`; plus `ezdxf` and `pymupdf` for the drill template |

The other threads never recorded versions. The Actions logs from those runs keep only a summary
(model, duration, turns, cost) and no tool output, so the versions can't be recovered.

**Re-run for this skill (2026-12-02):** `scripts/scene.py` with `scripts/demo_box.py` on Python
3.12, cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, VTK 9.6.2, Pillow 13.0.0, numpy 2.5.5,
ffmpeg and gifsicle from apt. The full render (174 frames, MP4 and GIF) took 11 s. `PREVIEW=1`
took 3.6 s. The runner's default Python was 3.14; the test used a 3.12 venv. Check that
`cadquery-ocp` has a wheel for your Python before you start.

Run times from the record:

| What | Time | Source |
| --- | --- | --- |
| One frame at 1280 × 720, SSAA + depth peeling, software OpenGL | about 0.25 s, so 2–3 min per animation | [atomizer viz3d README](https://github.com/vertical-cloud-lab/byu-vcl/blob/5212d8e/atomizer-training/viz3d/README.md#running) |
| All ten atomizer animations at 1920 × 1080, 30 fps, four at once | about 1 s a frame each, 52 min in all | same |
| First CadQuery build of the atomizer (then cached) | about 15 s (the model's docstring says about a minute) | same, and `model.py` |
| Interference replay of all ten animations | about 15 min on four cores | same |
| Screen-space ambient occlusion | 8× slower per frame on the runner, "for little visible difference", so dropped | [`vertical-lab/scene.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/scene.py) |
| Whole-lab scenes | at most three scene jobs at once on a 4-core, 16 GB runner | [`vertical-lab/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/README.md#running-it) (`runner_guard.py`) |

**Making a frame cheaper**, measured on the vertical lab's 1080p frames (CPU per frame, round 13 of
[`vertical-lab/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/README.md#round-13-collisions-artifacts-everything-at-1080p-drawn-at-10-15-fps-2026-11-20)):

| Change | Before | After |
| --- | --- | --- |
| FXAA instead of SSAA | 1.82 s | 0.91 s |
| Depth peeling only on frames with something see-through | 0.91 s | 0.70 s |
| 3 depth-peeling passes, not 6 ("VTK's cost is per pass, however little is see-through") | 1.38–1.57 s | 1.11–1.18 s |

Merging all 1,266 actors of a frame into one "changed nothing, so the cost is in triangles and
pixels, not draw calls". Resolution costs CPU even when one render's wall time hides it: 0.30 s at
960 × 540, 0.61 s at 1080p, 1.48 s at 2160p.

**Commit or upload what you render.** Round 12's 1080p renders sat in a git-ignored folder, "so
they went with that runner: every clip had to be rendered again". Later rounds cut clips back out
of their own YouTube uploads rather than render them again.

## 2. CAD to mesh

CadQuery builds B-rep solids. PyVista needs triangles. Every thread used the same few lines,
first in the lid mount and then copied forward
([`piper-camera-mount/cad/render.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f22311a/piper-camera-mount/cad/render.py)):

```python
def mesh(shape, tol=0.08) -> pv.PolyData:
    shape = shape.val() if isinstance(shape, cq.Workplane) else shape
    verts, tris = shape.tessellate(tol, 0.2)
    pts = np.array([(v.x, v.y, v.z) for v in verts])
    return pv.PolyData(pts, np.hstack([[3, *t] for t in tris]))
```

- **Tessellate face by face when you need hard edges or cut faces.** The atomizer's `tess()`
  ([`model.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/c530765/atomizer-training/viz3d/model.py#L840))
  meshes each face, merges, then `compute_normals(split_vertices=True, feature_angle=40)`. Smooth
  shading over a welded mesh averages normals across creases. The #318 review put it as "the
  amount of sheen is a bit distracting, looks like early 2000s renders". The fix split normals at
  35° (`FEATURE_ANGLE` in `vertical-lab/scene.py`).
- **Cache the meshes**, keyed on a hash of the model's source: `meshes_<sha1>.pkl` in `.cache/`
  (`_source_hash()` in `model.py`). Editing `model.py` invalidates the cache, and nothing else does.
- **Vendor CAD is fetched at run time, not committed**, when the maker publishes it without a
  licence. Opentrons' OT-2 STEP (#234) and AgileX's gripper STEP (#245) are downloaded into
  `cad/.cache/` with their SHA-256 recorded (`reference.py`).
- **One `Params` block holds every dimension**, each with its source (datasheet, measured,
  estimated), so a measurement is one edit and every render follows it. The atomizer README has a
  "Measured vs. assumed" table per part. That table is what let people correct it.

## 3. The plotter and the render style

```python
pl = pv.Plotter(off_screen=True, window_size=(1280, 720), lighting="light kit")
pl.set_background("white")
pl.enable_anti_aliasing("ssaa")
pl.enable_depth_peeling(number_of_peels=6, occlusion_ratio=0.0)   # only if something is see-through
```

- White background, flat colours per part, low specular on big flat panels ("so GIFs compress",
  `FLATTISH` in `scene.py`).
- The vertical lab's later style, after review on #318 (`vertical-lab/scene.py`): specular on a
  curve of each material's 0–1 shininess (paint and plastic near matte, metal and glass a small
  tight highlight), and a light kit with the key light from upper left and a weaker headlight, "so a
  box reads in three tones (top, front, side) instead of one flat grey".
- The charge renders (#232) draw the true CAD edges as black lines (`edge_lines()`, sampled along
  each B-rep edge) and render at 2× then downsample (`SS = 2`).

## 4. Text, labels and callouts

**Draw text with PIL on the finished frame, not with VTK.** `scene.py`'s `overlay()` draws the
title, step label, wrapped caption, gauge readouts and leader-line labels at each output's own
size, so the 800 × 450 GIF gets text drawn at GIF size rather than shrunk from 1280 × 720.

Leader labels anchor on a **world point** projected each frame:

```python
def project(self, xyz):
    ren = self.pl.renderer
    ren.SetWorldPoint(float(xyz[0]), float(xyz[1]), float(xyz[2]), 1.0)
    ren.WorldToDisplay()
    dx, dy, _ = ren.GetDisplayPoint()
    return dx / self.size[0], 1.0 - dy / self.size[1]
```

The anchor doesn't follow a moving part. Anchor on something that stays put, or update it.
(`demo_box.py` got this wrong on its first run: the lid's label ended up on the box's rim.)

For stills with dimension lines (#232), `render.py` screenshots the plotter, projects 3-D anchor
points the same way, and draws callouts and dimensions with matplotlib (`finish()`), with a white
halo (`patheffects.withStroke`) so leader lines read over dark graphite.

## 5. Cutaways and cross sections

**Boolean halving with tinted cut faces** (#232, build123d;
[`atomizer-charge/cad/render.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a608d6/atomizer-charge/cad/render.py)):

```python
def halve(shape):
    """Keep y >= 0; the camera looks from -Y, so the cut faces point at it."""
    return shape - Box(400, 200, 600, align=(Align.CENTER, Align.MAX, Align.CENTER))

def is_cut_face(face, y0=0.0) -> bool:
    if face.geom_type != GeomType.PLANE:
        return False
    bb = face.bounding_box()
    return abs(bb.min.Y - y0) < 1e-6 and abs(bb.max.Y - y0) < 1e-6
```

Each material has a `(body, cut face)` colour pair, and the cut faces get flat, high-ambient
shading (`CUT = dict(smooth_shading=False, ambient=0.78, diffuse=0.26, specular=0.0)`), so the
section reads as a section. The CadQuery version is `halve()` and `tess(..., split_cut=True)` in
the atomizer's `model.py`, copied into `scripts/demo_box.py`.

**Cutaways that open only when the step needs the inside** (#255). The atomizer README says
"Every animation opens on the closed machine, as the operator sees it." The cut opens when the
action moves inside and closes for outside actions. `load_machine(..., defer=True)` adds each part
twice, whole (`"w:<part>"`, role `"whole"`) and halved (role `"half"`, cut faces as `"<part>#cut"`
in a lighter tint). `set_cut(sc, f, groups)` then blends 0 → 1 per group. Parts entirely in the
removed half are marked `gone`. See `Scene.apply()` and `load_machine()` in `scripts/scene.py`.

**See-through shells** (`ghost`) fade from opaque to a set opacity on the same factor. They need
depth peeling. The atomizer kept them to one moment ("the catch bowl in through the open door (the
only see-through moment)").

## 6. Animation: groups, eased steps, holds

From `scripts/scene.py` (the PiPER and lid-mount `animate.py` files have smaller versions of the
same class):

- Actors belong to **groups**, and each group has a 4×4 matrix (`sc.gmat[group]`). Groups can ride
  on other groups (`sc.parent["stack"] = "door"`), so the ultrasonic stack swings with the door.
  `T()`, `R(axis, deg, pivot)` and `S()` build the matrices.
- `sc.step(label, caption, seconds, update, hold=1.2, cam_to=None, labels=(), still=False)` is
  one sub-step: `update(u)` is called with an eased `u` (smoothstep), the camera interpolates to
  `cam_to`, then the frame holds. `window(u, t0, t1)` re-maps `u` so an action happens in part of
  the step. `live=True` keeps particles and vibration going through the hold.
- The first sub-step opens with 1 s of establishing view.
- `out/<name>.json` records each sub-step's frame range, so narration can be timed sentence by
  sentence. The atomizer narrations and slide clips (`../ppt/`) used it.
- **Parts move along their real assembly paths.** The atomizer README: "The holder screws into
  the crucible and the graphite nut onto the holder, several slow turns each. There is no operator
  figure: hands are implied by the parts moving." No operator figure was the answer to the first
  attempt's stick figure (see the `visual-requests` skill).
- Environment switches: `VIZ3D_SIZE=1920x1080`, `VIZ3D_FPS=30` (moves keep their length in
  seconds), `VIZ3D_CLEAN=1` (no text, for videos that add captions), `VIZ3D_HD=1` (with and
  without text from the same frames), `PREVIEW=1` (below).

## 7. Writing MP4 and GIF

MP4: raw RGB frames piped to ffmpeg, h264 yuv420p, `+faststart`, CRF 21 (16 clean, 18 HD)
(`encoder()` in `scene.py`).

GIF (`write_gif()` in `scene.py`):

- every 1.5th MP4 frame (15 → 10 fps), resized to 800 × 450;
- **one palette for the whole GIF**, quantised from a mosaic of frames picked across the
  animation, so small saturated parts keep their colours and the palette doesn't flicker;
- `gifsicle -O3 --lossy=N`, stepping `N` up and the colour count down until the file is under
  4.9 MB, because "camera moves change every pixel".

The PiPER version (`animate.py`, 760 × 570, 10 fps, 112 colours, `--lossy=35`) states the reason:
"about 35 % smaller, which keeps it under 5 MB".

The target wasn't always met. As committed, the PiPER `assembly_steps.gif` is 4.4 MB and the
atomizer's `06_pour.gif` 3.5 MB, but the lid mount's `assembly_steps.gif` is 5.3 MB and the
atomizer's `03_furnace_load.gif` 5.8 MB. `write_gif()` keeps its last try even when that is still
over the limit. Long animations need fewer frames or a smaller size, not only more lossiness.

## 8. Checks before rendering

- **Static interference, every pair, before any render.** `lid_mount.py` and `piper_mount.py`
  build every part, intersect each pair (OCC booleans), write `exports/checks.json` and exit
  non-zero if any volume is above zero. The PiPER README reports "0 mm³ for all 49 pairs", with the
  fingers closed and fully open. A trap it found: AgileX's flange solid made OCC report distance 0
  to everything, so the checks stand a plain cylinder in its place (`reference.flange_proxy`).
- **Interference over time, before rendering an animation.** The atomizer's
  [`collide.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/5212d8e/atomizer-training/viz3d/collide.py)
  replays every step without rendering. For each pair of shown parts that have moved relative to
  each other, it tests dense surface samples (0.6 per mm²) of one part against the other's signed
  distance, and reports overlaps deeper than 1.5 mm by sub-step and frame range. It meshes each solid in one piece,
  because the per-face render meshes have slits that flip the sign of the distance. Draft 3 had
  "about 240 runs of interference", and draft 4 had none above 1.5 mm. The README's advice: "Run
  `collide.py` after any change to `model.py` or `steps.py`, before rendering: it takes minutes
  where a render takes half an hour."
- The vertical lab carried this further: every clip audits its own frames as it renders
  (`VIZ3D_AUDIT`, `ARM_AUDIT=1`), and each round's README reports "arm frames in collision" and
  "moving-part frames" per clip, down to 0.

## 9. Reviewing frames

- `PREVIEW=1` renders only the last frame of each sub-step and pastes them into a contact sheet
  (`/tmp/preview_<name>.png`, three across). The agent opens the PNG and looks before spending a
  full render. [`img/demo_box_preview.png`](img/demo_box_preview.png) is what one looks like.
- The atomizer's `render.py` writes `out/compare.png`: the model beside the 720p video frames from
  about the same viewpoints. Proportions were then re-measured from those frames ("draft 3").
- The lid mount's `assembly_video.py` writes `assembly_steps_sheet.png`, a contact sheet of where
  each step ends, next to its MP4.
- Post a still, not only the GIF. People reviewed from what was in the comment.
- **Render what a camera on the part will see.** The PiPER mount's
  [`fiducials.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f22311a/piper-camera-mount/cad/fiducials.py)
  puts the PyVista camera at the modelled lens position (`camera.position`, `focal_point`, `up`,
  `view_angle` = the lens's vertical field of view). It textures AprilTag images onto quads
  (`pv.numpy_to_texture`), renders, then runs OpenCV's detector and `solvePnP` (IPPE_SQUARE) on the
  render and compares the recovered pose with the true one. The lid mount did the same for its
  view of the OT-2 deck (`ot2_context.py`). That rendered view answered the design question (was
  the 17° turn worth it?).

## 10. A 1:1 drill template

[`ot2-overhead-camera/lid-mount/cad/template.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f910ed5/ot2-overhead-camera/lid-mount/cad/template.py)
(#234):

1. The outline is read off the bottom face of the printed drill-template part
   (`BRepTools_WireExplorer`, arcs sampled every 0.5 mm), "so the paper, the DXF and the printed
   part cannot drift apart".
2. SVG at 1:1 on US Letter with the instruction "Print at 100% / "Actual size", then check both
   scale bars below before drilling", a 50 mm and a 2 in (50.8 mm) bar.
3. DXF with `ezdxf`.
4. PDF by printing the SVG with headless Chrome (`--headless=new --print-to-pdf`,
   `@page{size:8.5in 11in;margin:0}`).
5. **The scale is checked in the PDF itself.** PyMuPDF finds the scale bars by their colour and
   measures them: `scale bars in the PDF (mm): [...] expected [50.0, 50.8]`.

## 11. Headless gotchas

- VTK needs an X server: `xvfb-run -a -s "-screen 0 1920x1080x24" python ...`. Drop the wrapper
  on a machine with a display.
- Two renders started at once with `-a` can get the same display. Give each its own:
  `xvfb-run -n 201 ...`, `-n 202 ...` (atomizer README), or `--server-num=N` (vertical lab).
- Under load, Xvfb can still be starting when the script connects ("bad X server connection").
  `scene.py` waits for the display (`_wait_for_x()`). The vertical-lab README: "Retrying the same
  command has worked every time."
- A subtler version of the same fault: with three renders and audits running (load 7–12), "a new
  process's first X connection failed about half the time; VTK then fell back to OSMesa, which isn't
  installed, and the render died at its first frame, after the scene build". The vertical lab's
  `scene.py` recreates the window until it is an X one.
- Whole-lab scenes hold thousands of VTK objects. Tearing them down at exit took minutes, so the
  vertical lab's `scene.py` ends with `os._exit` after the files are closed (`_quick_exit`).
- Memory sets the parallelism. On a 16 GB runner the vertical lab ran at most three scene jobs at
  once through `runner_guard.py slot --mem ...`.
