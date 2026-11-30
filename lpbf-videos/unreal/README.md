# The four videos in Unreal Engine 5

Re-renders the stage-1 videos (issue #444) in Unreal Engine 5 on Higgsfield's GPU Harness, with real materials,
bounced light and reflections. The machines, their motion and every camera move are the stage-1 ones: nothing is
modelled or animated again here. Each stage-1 script is recorded, the record is cooked into meshes and per-frame
keys, and an Unreal script rebuilds the scene from those.

**Status (2026-11-30): written and checked on the runner; not yet run in Unreal.** There is no Unreal on a GitHub
runner, so everything up to the bundle is tested here and everything inside Unreal is checked against Epic's
Python API pages (5.6, the newest published) and dry-run against a stand-in module. The first real run is on the
rented GPU. This file is updated with what that run shows.

## The route

| Step | Where | What |
| --- | --- | --- |
| Record | runner | `LPBF_RECORD=rec LPBF_RECORD_ONLY=1 xvfb-run -a python video2_install.py` (videos 2, 3, 4a, 4b: [`lpbfvid/record.py`](../lpbfvid/record.py)); `xvfb-run -a python unreal/record_video1.py CHAPTER rec` for each of video 1's seven chapters ([`record_vtk.py`](record_vtk.py)) |
| Cook | runner | `python unreal/cook.py rec/NAME bundles/NAME` ([`cook.py`](cook.py)) |
| Check | runner | `python unreal/check.py rec/NAME bundles/NAME` ([`check.py`](check.py)): must print `all checks passed` |
| Pack | runner | `python unreal/pack_bundle.py bundles packed --upload` ([`pack_bundle.py`](pack_bundle.py)) |
| Set up | GPU computer | [`box/setup.sh`](box/setup.sh), then Unreal Engine ([`box/engine.sh`](box/engine.sh)), then [`box/fetch.sh`](box/fetch.sh) |
| Build | GPU computer | [`box/build.sh`](box/build.sh) runs [`ue/build_scene.py`](ue/build_scene.py) inside the editor, headless |
| Render | GPU computer | [`box/render.sh`](box/render.sh): Movie Render Queue, PNG frames |
| Encode | GPU computer | [`box/encode.sh`](box/encode.sh); video 1's chapters are joined by [`box/join_video1.sh`](box/join_video1.sh) |

Video 1 is seven records (`video1_intro`, `_kit`, `_chamber`, `_parts`, `_module`, `_process`, `_tray`) because
`video1_build.py` renders it as seven chapter clips and cross-fades them; the Unreal chapters are joined the same
way. Video 4 is two (`video4a_powder`, `video4b_print`), as in stage 1.

## What is kept exactly, and how that is checked

- **Geometry.** Every recorded actor's mesh goes into `meshes.glb` vertex for vertex. Normals are split where
  faces meet at more than 35 degrees, PR 318's own shading rule.
- **Motion.** Every actor's world matrix on every frame becomes an Unreal transform key. Keys are stepped, not
  interpolated, so frame *f* of the render is the record's frame *f*.
- **Camera.** Position, viewing direction, up vector and vertical view angle per frame, on a 16:9 sensor. A jump of
  the camera starts a new shot in the Level Sequence, so the renderer does not smear the old view into the new one.
- **What is shown.** Visibility and opacity per frame. A part the record draws partly transparent is a see-through
  object on those frames and an opaque one on the frames it is drawn solid, so a part that fades in is lit and
  shadowed properly once it is there.

`check.py` replays the Unreal side on the runner with the same plain-Python maths the build script uses
([`ue/uemath.py`](ue/uemath.py)) and compares it with the record. On the scenes as the stage-1 scripts stood at
`96b8920`: positions within 0.0014 mm, camera to rounding error, shown-or-hidden right on every sampled frame.

The glTF importer's axis and unit conventions are not assumed. A calibration box of 100 x 200 x 300 mm rides in
every bundle; the build script measures it after import and corrects every key if the importer turned, mirrored or
rescaled it. `check.py` proves that correction for five such importers.

## What changes from stage 1, and nothing else

- **Light.** A pale backdrop in the record's background colour that also lights the scene from all round, and one
  soft sun. Lumen for bounced light and reflections.
- **Surfaces.** Roughness and metalness from the hints recorded with each part (the printer's material keys,
  PR 441's own values for the room); see-through parts are real translucent surfaces.
- **Left out:** the dark outline lines `render_build.py` draws along feature edges in video 1. They are a drawing
  device of the stage-1 look. Unreal shades the same edges with light.
- **Drawn differently:** a recorded point cloud (powder, spray) is one small tetrahedron per point.
- **Meshes that change every frame.** PR 318's multi-doser is recorded as merged meshes whose vertices move.
  `cook.py` cuts them into rigid pieces with transform keys (see its docstring); `check.py` checks every piece
  against the mesh version shown on each frame.

No text exists anywhere in the Unreal scene: no burn-in setting in the render job, on-screen messages are switched
off, and actor labels are editor-only names.

## The look

[`look.json`](look.json) holds everything about the look: which surfaces are metal or lit, the sun, the backdrop,
exposure, and the render's sample counts. `cook.py` copies it into the bundle. To try a look without importing the
meshes again: `box/build.sh NAME --relight --look FILE --stills F1,F2 --tag _stills`.

## Files

| File | What |
| --- | --- |
| [`cook.py`](cook.py) | record → bundle (`meshes.glb`, `scene.json`, `anim.bin`) |
| [`check.py`](check.py) | bundle against record, without Unreal |
| [`record_vtk.py`](record_vtk.py), [`record_video1.py`](record_video1.py) | a recorder for any PyVista plotter, and video 1's chapters through it |
| [`pack_bundle.py`](pack_bundle.py) | bundles → `.tar.zst`, optionally uploaded for the GPU computer to fetch |
| [`look.json`](look.json) | the look |
| [`ue/uemath.py`](ue/uemath.py) | the maths shared by the cook, the check and the build script |
| [`ue/build_scene.py`](ue/build_scene.py) | inside Unreal: level, materials, Level Sequence, light, render job |
| [`ue/project/`](ue/project) | the Unreal project's `.uproject` and renderer settings |
| [`box/`](box) | what runs on the GPU computer: `setup`, `engine`, `fetch`, `build`, `render`, `encode`, `status`, `join_video1` |
