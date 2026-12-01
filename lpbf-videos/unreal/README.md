# The four videos in Unreal Engine 5

Re-renders the stage-1 videos (issue #444) in Unreal Engine 5 on Higgsfield's GPU Harness, with real materials,
bounced light and reflections. The machines, their motion and every camera move are the stage-1 ones: nothing is
modelled or animated again here. Each stage-1 script is recorded, the record is cooked into meshes and per-frame
keys, and an Unreal script rebuilds the scene from those.

**Status (2026-11-30, evening): every bundle is current; nothing has rendered in Unreal yet.** Videos 2, 3 and 4
were reworked for the enclosure layout (the printer inside the atomizer enclosure, Sterling's correction), rendered
again, recorded, cooked, checked against their records and uploaded to the dataset's `unreal/` folder, replacing the
island-layout ones (kept under `unreal/island-layout/`). Video 1's seven bundles did not change. The Unreal half of
this folder (`ue/build_scene.py`, `box/build.sh`, `box/render.sh`) has still only been checked against Epic's
Python API pages and a published 5.6 API stub, and dry-run against a stand-in module, because Epic's sign-in has
shown a human check on every route tried: see [What happened on the GPU Harness](#what-happened-on-the-gpu-harness-2026-11-30)
and [What the next run does](#what-the-next-run-does).

## The route

| Step | Where | What |
| --- | --- | --- |
| Record | runner | `LPBF_RECORD=rec LPBF_RECORD_ONLY=1 xvfb-run -a python video2_install.py` (videos 2, 3, 4a, 4b: [`lpbfvid/record.py`](../lpbfvid/record.py)); `xvfb-run -a python unreal/record_video1.py CHAPTER rec` for each of video 1's seven chapters ([`record_vtk.py`](record_vtk.py)) |
| Cook | runner | `python unreal/cook.py rec/NAME bundles/NAME` ([`cook.py`](cook.py)) |
| Check | runner | `python unreal/check.py rec/NAME bundles/NAME` ([`check.py`](check.py)): must print `all checks passed` |
| Pack | runner | `python unreal/pack_bundle.py bundles packed --upload` ([`pack_bundle.py`](pack_bundle.py)): to `unreal/` in the public dataset [`byu-vcl/lpbf-videos-stage2`](https://huggingface.co/datasets/byu-vcl/lpbf-videos-stage2) |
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
- **Left out:** line-only items, which is what the dark outline lines `render_build.py` can draw along feature
  edges in video 1 are. They are a drawing device of the stage-1 look; Unreal shades the same edges with light.
  (The recordings of 2026-11-30 contained none: `skipped_lines` is 0 in every `index.json`.)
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

## What happened on the GPU Harness (2026-11-30)

Driven through Supercomputer's `/gpu` in the signed-in browser on the CubXL Pi ([`runner/hfx.sh`](runner/hfx.sh)).
Times are UTC.

| When | What | Credits |
| --- | --- | --- |
| 16:10 | L40S with 16 cores and 64 GiB (94.76 an hour): died while provisioning, and again on the agent's own retry at 16:26 | 0 |
| 16:33 | L40S with 8 cores and 32 GiB (78.92 an hour): died while provisioning | 0 |
| 16:40 | L40S with the default 4 cores and 16 GiB (71 an hour): died while provisioning | 0 |
| 16:57 | RTX PRO 6000 with 16 cores and 64 GiB (121.76 an hour): up in about 90 s, ran 7 min 12 s | 14.68 |

What that showed:

- **`/gpu` and the agent.** Typing `/gpu` in the chat box offers the *Higgsfield GPU* skill. The agent quotes a
  price and waits; every start needs a click on **Run** in an *Approve GPU launch* card. The card shows the GPU's
  own rate (1.183 a minute for an L40S, 1.633 for an RTX PRO 6000); extra cores and memory are billed on top. The
  chat itself was free on *Auto*.
- **Capacity.** Four L40S starts in a row failed over 45 minutes, at every size. A start that fails costs nothing,
  but each one takes 5 to 15 minutes to fail. The agent will not retry without being told to.
- **The computer.** Debian 13 by its package versions, `/workspace` with 382 GB free, NVIDIA driver 620.70.06, the card visible to
  Vulkan. [`box/setup.sh`](box/setup.sh) ran clean there (packages, the `ue4` user, this folder at a pinned commit,
  the project), and [`box/fetch.sh`](box/fetch.sh) fetched and unpacked a bundle in one second.
- **Nothing is kept.** The agent says only `/outputs` comes back and that `/workspace` is gone after a stop. So
  every rental pays for the engine download and the first shader build again. [`box/encode.sh`](box/encode.sh)
  copies results to `/outputs/lpbf`.
- **The browser desktop.** Asked for it, the agent put Xvfb, openbox, VNC and noVNC on the computer behind a login,
  reachable through a tunnel, with Chrome open on Epic's Linux download page. The link and password appear in the
  Supercomputer chat, so anyone signed in to the lab's Higgsfield account can open it; nothing needs posting.
  [`runner/desktop.py`](runner/desktop.py) drives it from the runner.
- **Epic's sign-in.** On the rented computer (a datacenter address) the sign-in page opened with Cloudflare's
  "Verify you are human" and did not clear on its own in 80 seconds. Loaded from the Pi (BYU's address), the same
  page went straight to the e-mail and password form with no check. Nothing was typed in either place.

Evening, after Sterling chose to sign in on the Pi (option B) with the rented computer's desktop as the fallback
(option A):

| When | What | Credits |
| --- | --- | --- |
| 18:27 | The Pi's browser, in its own profile (`HF_PROFILE`): Epic's plain e-mail form; once the e-mail was submitted, an hCaptcha puzzle ("One more step: please complete a security check") that did not clear in 60 s. Nothing more typed; the profile deleted | 0 |
| 18:34 | RTX PRO 6000, 16 vCPU, 64 GiB (112.32 an hour). `/workspace` still held the 16:57 rental's files, owned by its `ue4` user, so `setup.sh` failed on git's ownership check, and again on the short hash (GitHub serves only full hashes to a fetch); both fixed in `setup.sh`. Desktop and a results server up on `trycloudflare.com` tunnels | |
| 18:41 | On that desktop, Epic's sign-in showed no Cloudflare check this time, and the same hCaptcha after the e-mail. Sterling asked in the thread to solve it | |
| 19:11 | Nobody had opened the desktop; the computer stopped to save credits | 68.46 |

So the human check comes after the e-mail on both routes, and a person has to solve it. A second rental of the same
kind of computer finds `/workspace` as the first left it, so an engine unpacked there should survive a stop.

## What the next run does

1. **Have a person ready for Epic's hCaptcha** before renting, since the computer bills while it waits. Rent through
   `/gpu` (an RTX PRO 6000 with 16 vCPU and 64 GiB worked twice; four L40S starts failed in the afternoon), then
   [`box/AGENT.md`](box/AGENT.md) steps 1 and 2 with a **full** commit hash. Read the desktop's link and logins
   from the chat into files with `hfx js`, never into the terminal, and open the desktop with
   [`runner/desktop.py`](runner/desktop.py) from the runner. Type the e-mail, let the person solve the puzzle on the
   same desktop (they open its link from the Supercomputer chat), then type the password and `desktop.py totp`.
2. **Download the Linux zip** in that desktop's Chrome (it lands in `/workspace/downloads`), then `box/engine.sh`.
3. **Fetch the bundles**: all eleven are in the dataset's `unreal/` folder and current.
4. **First build on the smallest scene,** `video1_module` (65 objects), with `--stills 100,300 --tag _stills`. It
   proves the import, the calibration, the keys and the render job in a few minutes. Read
   `bundles/video1_module/build_result_stills.json`: `fallbacks` lists every Unreal call that did not work as
   written.
5. **Stills of `video1_tray`** (the finished machine on its bench) to settle the look ([`look.json`](look.json):
   exposure and sun are reasoned, not seen), then all seven chapters of video 1 and `box/join_video1.sh` as the
   paid test, then the estimate.
6. **Then** videos 2, 3 and 4 (video 4's two halves joined end to end), the text check (`../check_text.py`), the
   uploads, and video 1's label overlay (`../labels/overlay.py draw`, see `../labels/README.md`).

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
| [`box/`](box) | what runs on the GPU computer: `setup`, `engine`, `fetch`, `build`, `render`, `encode`, `status`, `join_video1`; [`AGENT.md`](box/AGENT.md) is what Higgsfield's agent is told |
| [`runner/hfx.sh`](runner/hfx.sh) | on the runner: shorthand for the Higgsfield browser on the Pi |
| [`runner/desktop.py`](runner/desktop.py) | on the runner: drives the rented computer's browser desktop, with redacted screenshots |
| [`runner/wait_for_approval.py`](runner/wait_for_approval.py) | on the runner: waits for sgbaird's reply to a credit estimate |
| [`replay.py`](replay.py) | draws frames from a bundle with PyVista, to look at what goes to Unreal |
