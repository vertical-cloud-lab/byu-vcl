# Techniques

Code and numbers behind each step of `SKILL.md`. Run times were measured on 4-core, 16 GB Linux machines with no
GPU (software OpenGL under Xvfb).

## Contents

1. [Environment and run times](#1-environment-and-run-times)
2. [CAD to mesh](#2-cad-to-mesh)
3. [Plotter and render style](#3-plotter-and-render-style)
4. [Text, labels and callouts](#4-text-labels-and-callouts)
5. [Cutaways and cross sections](#5-cutaways-and-cross-sections)
6. [Animation: groups, eased steps, holds](#6-animation-groups-eased-steps-holds)
7. [Writing MP4 and GIF](#7-writing-mp4-and-gif)
8. [Checks before rendering](#8-checks-before-rendering)
9. [Reviewing frames](#9-reviewing-frames)
10. [Rendering what a camera on the part would see](#10-rendering-what-a-camera-on-the-part-would-see)
11. [A 1:1 drill template](#11-a-11-drill-template)
12. [Headless gotchas](#12-headless-gotchas)

## 1. Environment and run times

Tested combination: Python 3.12, cadquery 2.8.0 (cadquery-ocp 7.9), build123d 0.15, pyvista 0.49.3, VTK 9.6.2,
Pillow 13, numpy 2.5, ffmpeg and gifsicle from apt. `cadquery-ocp` 8.0 moved `TDF_LabelSequence`; pin
`"cadquery-ocp>=7.9.3.1,<8.0"` if an import fails.

| What | Time |
| --- | --- |
| One 1280 x 720 frame, SSAA, depth peeling | about 0.25 s |
| One 1920 x 1080 frame | about 1 s |
| `scripts/demo_box.py`, 174 frames, MP4 and GIF | 11 s; `PREVIEW=1` 3.6 s |
| Replaying ten animations for interference, no rendering | about 15 min |
| Screen-space ambient occlusion | 8 times slower per frame, little visible difference: skip it |

Making a frame cheaper (1080p frames of a large scene, CPU time per frame):

| Change | Before | After |
| --- | --- | --- |
| FXAA instead of SSAA | 1.82 s | 0.91 s |
| Depth peeling only on frames with something see-through | 0.91 s | 0.70 s |
| 3 depth-peeling passes instead of 6 (the cost is per pass) | 1.38 to 1.57 s | 1.11 to 1.18 s |

Merging all actors of a frame into one changed nothing: the cost is in triangles and pixels, not draw calls.
Resolution costs CPU even when the wall time hides it: 0.30 s at 960 x 540, 0.61 s at 1080p, 1.48 s at 2160p.

## 2. CAD to mesh

```python
def mesh(shape, tol=0.08) -> pv.PolyData:
    shape = shape.val() if isinstance(shape, cq.Workplane) else shape
    verts, tris = shape.tessellate(tol, 0.2)
    pts = np.array([(v.x, v.y, v.z) for v in verts])
    return pv.PolyData(pts, np.hstack([[3, *t] for t in tris]))
```

- **Mesh face by face when you need hard edges or cut faces**, merge, then
  `compute_normals(split_vertices=True, feature_angle=35..40)`. Smooth shading over one welded mesh averages
  normals across creases, which reviewers described as "looks like early 2000s renders". `scripts/cadmesh.py`
  `tess()` does this.
- **Cache meshes** keyed on a hash of the model's source file, so editing the model invalidates the cache and
  nothing else does. A complex model's first build can take a minute.
- **Vendor CAD**: download it at run time into a cache folder and record its SHA-256, rather than committing a
  file you may not redistribute. Some vendor solids confuse OpenCascade's distance queries (one reported
  distance 0 to everything); stand a simple proxy in its place for the checks and say so.

## 3. Plotter and render style

```python
pl = pv.Plotter(off_screen=True, window_size=(1280, 720), lighting="light kit")
pl.set_background("white")
pl.enable_anti_aliasing("ssaa")                                    # or "fxaa", half the cost
pl.enable_depth_peeling(number_of_peels=3, occlusion_ratio=0.0)   # only if something is see-through
```

- White background, one flat color per part, low specular on big flat panels so GIFs compress.
- Specular follows the material: paint and plastic near matte, metal and glass a small tight highlight. Key light
  from the upper left with a weaker headlight, so a box reads in three tones (top, front, side).
- For stills that carry dimensions, draw the true B-rep edges as thin black lines (sample along each edge) and
  render at 2x, then downsample.

## 4. Text, labels and callouts

Draw text with PIL on the finished frame, not with VTK, at each output's own size. Leader labels anchor on a
world point projected each frame:

```python
def project(pl, xyz, size):
    ren = pl.renderer
    ren.SetWorldPoint(float(xyz[0]), float(xyz[1]), float(xyz[2]), 1.0)
    ren.WorldToDisplay()
    dx, dy, _ = ren.GetDisplayPoint()
    return dx / size[0], 1.0 - dy / size[1]          # fractions of width and height, origin top left
```

The anchor doesn't follow a moving part unless you move it: anchor on something that stays put, or apply the
part's transform to the anchor. For stills with callouts and dimension lines, screenshot the plotter, project the
3-D anchor points the same way, and draw with matplotlib; a white halo
(`patheffects.withStroke(linewidth=3, foreground="white")`) keeps leader lines readable over dark parts.

## 5. Cutaways and cross sections

Boolean halving, with cut faces found and tinted (build123d version):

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

Give each material a pair of colors (body, cut face) and shade cut faces flat and bright
(`smooth_shading=False, ambient=0.78, diffuse=0.26, specular=0.0`), so the section reads as a section. The
CadQuery version is `halve()` and `tess(..., split_cut=True)` in `scripts/cadmesh.py`.

**Cutaways that open only when needed.** Add each part twice, whole and halved, and blend between them per group
(`add_cuttable()` and `set_cut()`); parts entirely in the removed half disappear as the cut opens. See-through
shells fade on the same factor and need depth peeling; keep them to the one moment that needs them.

## 6. Animation: groups, eased steps, holds

From `scripts/scene.py`:

- Actors belong to **groups**, each with a 4x4 matrix (`sc.gmat[group]`). Groups can ride on other groups
  (`sc.parent["handle"] = "lid"`). `T()`, `R(axis, deg, pivot)` and `S()` build the matrices.
- `sc.step(label, caption, seconds, update, hold=1.2, cam_to=None, labels=(), still=False)` is one sub-step:
  `update(u)` gets an eased `u` (smoothstep), the camera interpolates to `cam_to`, then the frame holds.
  `window(u, t0, t1)` confines an action to part of the step. `still=True` saves that step's last frame as the still.
- The first step opens with 1 s of establishing view. `out/<name>.json` records each step's frame range.
- Parts move along their real paths: a screw turns as it advances, a lid swings about its hinge.
- Switches: `VIZ3D_SIZE=1920x1080`, `VIZ3D_FPS=30` (moves keep their length in seconds), `VIZ3D_CLEAN=1` (no text),
  `VIZ3D_HD=1` (with and without text from the same frames), `PREVIEW=1`.

## 7. Writing MP4 and GIF

MP4: raw RGB frames piped to ffmpeg, h264, `yuv420p`, `-movflags +faststart`, CRF about 21 (16 to 18 for
masters).

GIF (`write_gif()` in `scene.py`):

- every 1.5th frame (15 fps to 10 fps), resized to 800 x 450;
- **one palette for the whole GIF**, quantized from a mosaic of frames picked across the animation, so small
  saturated parts keep their colors and the palette doesn't flicker;
- `gifsicle -O3 --lossy=N`, raising `N` and lowering the color count until the file fits the limit, because
  camera moves change every pixel. If it still doesn't fit, cut frames or size; more lossiness alone won't do it.

## 8. Checks before rendering

- **Static interference, every pair.** Build every part, intersect each pair with OpenCascade booleans, write
  the volumes to a JSON file and exit non-zero if any is above zero. Run it in every configuration that matters
  (fingers open and closed, lid open and shut).
- **Interference over time.** Replay every step without rendering. For each pair of shown parts that moved
  relative to each other, test dense surface samples of one (about 0.6 per mm2) against the other's signed
  distance, and report overlaps deeper than a threshold (1.5 mm worked for a machine-sized model) by step and
  frame range. Mesh each solid in one piece for this: per-face render meshes have slits that flip the sign of
  the distance. Run it after every change to the model or the steps.
- Better still, have every clip audit its own frames while it renders and report frames in collision.

## 9. Reviewing frames

- `PREVIEW=1` renders only the last frame of each step into a contact sheet (`/tmp/preview_<name>.png`, three
  across). Open it before the full render. `img/demo_box_preview.png` is what one looks like.
- Put the model beside photos or video frames from about the same viewpoint and compare proportions; re-measure
  from the frames when they disagree.
- Post a still or a contact sheet next to every animation.

## 10. Rendering what a camera on the part would see

Put the PyVista camera at the modeled lens (`camera.position`, `focal_point`, `up`, and `view_angle` set to the
lens's vertical field of view) and render. To check a camera mount, texture fiducials (AprilTag images via
`pv.numpy_to_texture`) onto quads, render, run the detector and `solvePnP` on the render, and compare the
recovered pose with the true one. That rendered view answers questions such as whether a tilt is worth it.

## 11. A 1:1 drill template

1. Read the outline and hole centers from the model itself (for example the bottom face of the drilled part,
   arcs sampled every 0.5 mm), so the paper, the DXF and the part can't drift apart.
2. Write an SVG at 1:1 on the target paper size with "Print at 100% / Actual size, then check both scale bars
   before drilling", and two scale bars (50 mm and 2 in = 50.8 mm).
3. Write a DXF with `ezdxf` for the shop.
4. Make the PDF by printing the SVG with headless Chrome (`--headless=new --print-to-pdf`,
   `@page{size:8.5in 11in;margin:0}`) or by drawing it directly at 72 points per inch.
5. **Check the scale in the PDF itself**: find the scale bars (by color) or the hole marks with PyMuPDF and
   measure them in points (1 mm = 72 / 25.4 pt). Print the measured lengths next to the expected ones.

## 12. Headless gotchas

- VTK needs an X server: `xvfb-run -a -s "-screen 0 1920x1080x24" python ...`.
- Two renders started at once with `-a` can get the same display. Give each its own: `xvfb-run -n 201 ...`.
- Under load, Xvfb can still be starting when the script connects ("bad X server connection"). `scene.py` waits
  for the display (`_wait_for_x()`); retrying has worked every time.
- Under heavy load a new process's first X connection can fail and VTK fall back to OSMesa, which may not be
  installed, so the render dies at its first frame. Recreate the window until it is an X one, or run fewer jobs.
- Large scenes hold thousands of VTK objects and can take minutes to tear down at exit; call `os._exit(0)` after
  the output files are closed.
- Memory sets the parallelism: on a 16 GB machine, three large scene jobs at once was the limit.
