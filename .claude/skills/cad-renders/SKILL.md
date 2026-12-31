---
name: cad-renders
description: Renders a mechanical design from code. A CadQuery or build123d model is tessellated into PyVista and rendered off-screen, with no GPU, into labeled stills, cutaways and cross sections, exploded and assembly animations (MP4 and GIF), step-by-step procedure animations, and 1:1 printable drill templates. Use when asked for a render, an assembly or exploded-view GIF or video, a cutaway or section figure, an animation of how something is assembled or operated, or a drilling template from a CAD model. Not for charts, photorealistic path tracing, or deciding what kind of visual a request needs.
---

# CAD renders from code

Make every visual a script over one parametric model, so a correction is an edit and a re-run, not a redraw.
Check the geometry before spending render time, look at a cheap preview before the full render, and say
what in the picture is measured and what is estimated.

## Setup

```bash
pip install cadquery pyvista pillow numpy          # or build123d instead of cadquery; ezdxf and pymupdf for templates
sudo apt-get install -y xvfb ffmpeg gifsicle        # plus libgl1-mesa-dri if the image lacks it
xvfb-run -a -s "-screen 0 1920x1080x24" python render.py
```

- Check that `cadquery-ocp` has a wheel for your Python before you start (3.12 worked; 3.14 had none when tested).
- No GPU is needed: software OpenGL under Xvfb renders a 1280 x 720 frame in about 0.25 s on 4 CPU cores, so a
  40 s animation takes 2 to 3 minutes. 1080p takes about 1 s a frame. Drop `xvfb-run` on a machine with a display.

## Workflow

Copy this checklist and tick it off:

```
- [ ] 1. Model from sources, every dimension in one parameter block with its source
- [ ] 2. Check the geometry: static interference, then the motion, before any render
- [ ] 3. Preview: a contact sheet of key frames; look at it and compare it with photos or drawings
- [ ] 4. Full render: MP4, GIF under the host's size limit, and a still; look at frames from each file
- [ ] 5. Report what was checked, what is estimated, and what was not re-rendered
```

1. **Model from sources.** Put every dimension in one parameter block, each with its source: drawing,
   datasheet, measured, read off a photo, or estimated. Build bought parts from the maker's STEP or drawing,
   fetched at run time with its SHA-256 when it has no license to redistribute. Ask for a measurement of
   anything a fit depends on, and treat a margin smaller than your inputs' uncertainty as a failure.
2. **Check before you render.** Intersect every pair of parts in the assembled state and stop on any overlap.
   For an animation, replay the motion without rendering and test every pair that moves relative to another.
   That takes minutes; a full render takes far longer, and a part flying through another is the most common
   thing reviewers send back.
3. **Render off-screen** (`techniques.md` has the full code):
   ```python
   verts, tris = shape.tessellate(0.1, 0.2)            # per face, so normals split at hard edges
   mesh = pv.PolyData(np.array([(v.x, v.y, v.z) for v in verts]), np.hstack([[3, *t] for t in tris]))
   pl = pv.Plotter(off_screen=True, window_size=(1280, 720), lighting="light kit")
   pl.set_background("white"); pl.enable_anti_aliasing("ssaa")
   pl.add_mesh(mesh, color=(0.3, 0.45, 0.75), smooth_shading=True, specular=0.2)
   ```
4. **Draw text with PIL on the finished frame**, at each output's own size, so a GIF's labels are drawn at
   GIF size instead of shrunk. Anchor leader labels on projected 3-D points, and move the anchor with its part.
5. **Show the inside only when the step needs it.** Open on the closed object as a person would see it. Cut
   it (a boolean half, cut faces tinted lighter) when the action goes inside, and close it again after.
6. **Move parts along their real assembly paths, in order.** Don't draw people: hands are implied by the
   parts moving. A human figure reads as a cartoon and misstates what an operator can reach.
7. **Say on the frame or in the caption what isn't true to life**: proportions estimated rather than measured,
   anything drawn out of scale so it can be seen, simplified or placeholder parts.
8. **Preview, then render, and look at both.** Render the last frame of each step into a contact sheet, open
   the image and compare it with photos or drawings before the full render. Afterwards, pull a few frames from
   the finished MP4 and GIF themselves (`ffmpeg -ss <t> -i out.mp4 -frames:v 1 f.png`) and look at them: a
   check can pass on a model the video doesn't show. Write an MP4 for video and a GIF under the size limit of
   where it will be posted: one palette from a mosaic of frames, then `gifsicle -O3 --lossy`. Post a still
   next to the GIF; people review what they can see without pressing play.
9. **Report** what was checked and how (the computed checks and the frames you looked at), what is
   estimated, and which existing renders were not redone after a geometry change. Re-run the checks and the
   render after the last model edit, so the report describes the files you deliver.

## Scripts

[`scripts/`](scripts/README.md) has a scene framework and a demo, tested from an empty folder with nothing
else installed but the packages above:

- `scene.py`: groups of parts with parent transforms, eased steps with holds and camera moves, PIL captions and
  leader labels, cutaways that open and close, MP4 and GIF writers, a `PREVIEW=1` contact sheet, and a JSON
  of each step's frame range for timing narration.
- `cadmesh.py`: `tess()` (CadQuery to PyVista with split normals), `halve()` and `add_cuttable()`.
- `demo_box.py`: a hinged box, a part lowered in, and a cutaway that opens only while the part is inside.

```bash
cd scripts
PREVIEW=1 xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py   # contact sheet in /tmp
xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py             # out/demo_box.gif, out/mp4/demo_box.mp4
```

## More

- [techniques.md](techniques.md): the code for each step, cross sections with callouts, the GIF writer,
  interference checks over time, rendering what a camera on the part would see, a 1:1 drill template whose
  scale is checked in the PDF itself, headless gotchas and run times.
- [example.md](example.md): one worked example, ten step animations of a machine, from the request to the
  corrections reviewers sent back.
