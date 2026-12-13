---
name: cad-renders
description: Make 3-D renders of a mechanical design from code. A CadQuery (or build123d) model is tessellated into PyVista and rendered off-screen, with no GPU, into labelled stills, cutaways and cross sections, assembly GIFs, step-by-step procedure animations (MP4 and GIF), and 1:1 printable drill templates. Use when someone asks for a render, an assembly GIF, a cutaway or section, an animation of a procedure or an exploded assembly, or a drill template. Written from five real threads (an OT-2 lid camera mount, a PiPER wrist camera mount, an atomizer charge cross section, and ten atomizer step animations), including what reviewers sent back.
---

# CAD renders and animated assemblies

This is how the renders in these threads were made. Every one is a script in the repo, so a
correction is an edit and a re-run, not a redraw:

| Thread | What came out | Code |
| --- | --- | --- |
| [robot-arms#4](https://github.com/vertical-cloud-lab/robot-arms/issues/4) → [byu-vcl#245](https://github.com/vertical-cloud-lab/byu-vcl/pull/245) → [robot-arms#10](https://github.com/vertical-cloud-lab/robot-arms/pull/10) | PiPER wrist camera mount: renders on AgileX's gripper STEP, the cameras' simulated views, an assembly GIF | [`piper-camera-mount/cad/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f22311a/piper-camera-mount/cad) |
| [byu-vcl#232](https://github.com/vertical-cloud-lab/byu-vcl/pull/232) | Static 3-D cross section of the charge in the crucible, with callouts | [`atomizer-charge/cad/render.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a608d6/atomizer-charge/cad/render.py) |
| [byu-vcl#234](https://github.com/vertical-cloud-lab/byu-vcl/pull/234) | OT-2 lid camera mount: model, checks, renders, assembly and window-cutting GIFs, a labelled assembly MP4, a 1:1 drill template | [`ot2-overhead-camera/lid-mount/cad/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f910ed5/ot2-overhead-camera/lid-mount/cad) |
| [byu-vcl#255](https://github.com/vertical-cloud-lab/byu-vcl/pull/255) | Ten atomizer step animations with cutaways, an interference check, 1080p slide clips | [`atomizer-training/viz3d/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/5212d8e/atomizer-training/viz3d) |

The animation class moved from thread to thread: the lid mount's `animate.py` → the PiPER mount's
`animate.py` → the atomizer's `scene.py` (copied here as [`scripts/scene.py`](scripts/scene.py)) →
the vertical lab's `scene.py` (see the `vertical-lab-design` skill).

## What it needs

- Python with `cadquery` (or `build123d`), `pyvista`, `pillow` and `numpy`. Add `ezdxf` and
  `pymupdf` for drill templates. From apt: `xvfb`, `ffmpeg` and `gifsicle`. Check that `cadquery-ocp`
  has a wheel for your Python version (3.12 worked; 3.14 had none here).
- **No GPU.** Everything ran on 4-core GitHub runners with software OpenGL under `xvfb-run`.
- Time: about 0.25 s a frame at 1280 × 720, so 2–3 min for a 40 s animation. About 1 s a frame at
  1080p30. Static renders take seconds. An interference replay of ten animations took about 15 min.
  Details in [techniques.md §1](techniques.md#1-environment-and-run-times).

## How the renders were made

1. **Model from sources, and say which.** Put every dimension in one `Params` block with its source
   (datasheet, measured, read off a video frame, estimated), and keep a "measured vs. assumed" table
   in the README. Build around the maker's own STEP when there is one, fetched at run time with its
   SHA-256 and not committed if it has no licence. Corrections arrived as measurements, so each was
   a one-line change.
2. **Check before you render.** Intersect every pair of parts and exit non-zero on any overlap.
   For animations, replay the motion without rendering and test the moving pairs
   (`collide.py`). It takes minutes where a render takes half an hour.
3. **Tessellate and render off-screen.** `shape.tessellate()` → `pv.PolyData`, white background,
   SSAA, a light kit, depth peeling only for see-through parts, under
   `xvfb-run -a -s "-screen 0 1920x1080x24"`.
4. **Draw text with PIL on the finished frame**, at each output's own size, so the GIF's text is
   legible. Leader labels anchor on projected world points.
5. **Cut only when the step needs the inside.** Open on the closed machine. Use a boolean half with
   tinted cut faces, blended in when the action goes inside and out again after.
6. **Move parts along their real assembly paths.** No operator figure: "hands are implied by the
   parts moving."
7. **Look before the full render.** `PREVIEW=1` writes a contact sheet of the last frame of each
   sub-step. Open it, and compare the model against photos or video frames of the real thing.
8. **Write an MP4 for video and a GIF under 5 MB for GitHub.** Use one palette from a mosaic of
   frames, then `gifsicle -O3 --lossy`. Post a still in the comment as well as the GIF.

[`scripts/demo_box.py`](scripts/demo_box.py) runs steps 3–8 on a hinged box in about 11 s.

## What people sent back

These came up in more than one thread ([examples.md §5](examples.md#5-what-went-wrong-across-the-threads)):

- **Bought parts drawn from a datasheet, a photo or a simple envelope.** The render looked right and the
  print didn't fit: a camera board 2.0 mm thick where the drawing said 1.4, a lens drawn as a plain cylinder,
  a set screw placed from photos. Use the maker's STEP or drawing, and ask for a measurement of whatever a
  fit depends on. Treat a margin smaller than your inputs' uncertainty as a failure.
- **Parts passing through each other**: a lens flown in through a circuit board, a self-intersecting
  revolve, about 240 runs of interference across ten animations. Step 2 catches these.
- **A cutaway from the first frame**: "the cut-out should be introduced at the appropriate time".
- **A person in the scene**: "I don't think the users of the atomizer will have Elastigirl / Mr. Fantastic powers."
- **Stale media**: say in every reply which renders were not redone after a change.
- **Long runs**: push each piece as it's finished, and keep long renders in the foreground. A run that
  backgrounded its render and ended its turn lost the render.

## Files here

- [techniques.md](techniques.md): each step above with the code that ran, quoted with links, plus
  the drill template and the headless gotchas.
- [examples.md](examples.md): the five threads, with the prompts verbatim, what each run made, and
  the corrections that followed.
- [scripts/](scripts/README.md): `scene.py` copied unchanged from the atomizer animations, and a
  small tested demo.
- The `visual-requests` skill: how the atomizer request was asked twice, and what changed between
  the matplotlib diagram and the CAD render.
