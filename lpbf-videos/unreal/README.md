# The four videos in Unreal Engine 5

Re-renders the stage-1 videos (issue #444) in Unreal Engine 5 on Higgsfield's GPU Harness, with real materials,
bounced light and reflections. The machines, their motion and every camera move are the stage-1 ones: nothing is
modelled or animated again here. Each stage-1 script is recorded, the record is cooked into meshes and per-frame
keys, and an Unreal script rebuilds the scene from those.

**Status (2026-12-01): all eleven scenes build and render in Unreal Engine 5.8.4** on a rented RTX PRO 6000. The
engine got onto the computer without anyone signing in to Epic there: Sterling signed in on his own computer and
passed the download's link along. [What happened on 2026-12-01](#what-happened-on-2026-12-01) has the measured
times and everything that had to be fixed on first contact with a real engine; [How to run it again](#how-to-run-it-again)
is the short version.

| | Unreal render (unlisted) | Stage 1 |
| --- | --- | --- |
| 1, machining and assembly | [wp_GlFkqbk0](https://www.youtube.com/watch?v=wp_GlFkqbk0); labelled: [BnfyI0YvbG4](https://www.youtube.com/watch?v=BnfyI0YvbG4) | [QySOu-Z70ek](https://www.youtube.com/watch?v=QySOu-Z70ek); [UOckkXVEs0Q](https://www.youtube.com/watch?v=UOckkXVEs0Q) |
| 2, installation in the enclosure | [L1aFSqDeqPw](https://www.youtube.com/watch?v=L1aFSqDeqPw) | [l5EZh3lH9eE](https://www.youtube.com/watch?v=l5EZh3lH9eE) |
| 3, the arms arrive | [khfDIKXM-Ro](https://www.youtube.com/watch?v=khfDIKXM-Ro) | [5DeY5Aw2YLs](https://www.youtube.com/watch?v=5DeY5Aw2YLs) |
| 4, one full cycle | [1sH-XdKgwCQ](https://www.youtube.com/watch?v=1sH-XdKgwCQ) | [tAYo-XzkM8I](https://www.youtube.com/watch?v=tAYo-XzkM8I) |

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
| All of the above from Build on | GPU computer | [`box/chain.sh`](box/chain.sh) NAME [NAME ...]: build, render and encode scene after scene, detached, two lanes side by side |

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

- **Fades and colour changes.** The record's opacity and colour keys become material parameter keys
  (`box/chain.sh --matkeys`, or `LPBF_MATERIAL_KEYS=1`). Without them a part that fades in stands half see-through
  for the frames of its fade.

`check.py` replays the Unreal side on the runner with the same plain-Python maths the build script uses
([`ue/uemath.py`](ue/uemath.py)) and compares it with the record. On the scenes as the stage-1 scripts stood at
`96b8920`: positions within 0.0014 mm, camera to rounding error, shown-or-hidden right on every sampled frame.

The glTF importer's axis and unit conventions are not assumed. A calibration box of 100 x 200 x 300 mm rides in
every bundle; the build script measures it after import and corrects every key if the importer turned, mirrored or
rescaled it. `check.py` proves that correction for five such importers.

## What changes from stage 1, and nothing else

- **Light.** A pale backdrop in the record's background colour that also lights the scene from all round, and one
  soft sun. Lumen for bounced light and reflections. For the shots inside the printer's chamber (video 2's
  commissioning, video 4's build, plate swap and cleaning) a soft fill light travels with the camera, as the
  stage-1 renderer's headlight did: see [The look](#the-look).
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

**The fill light.** An enclosed chamber gets almost no light in Unreal, so with the chamber drawn see-through its
layers came out as a dark veil: in the first renders 27 s of video 2 and about 100 s of video 4 had a mean
brightness of 35 to 75 out of 255, against 100 to 150 elsewhere. `look.json`'s `fill` adds a shadowless
directional light fixed to the camera, with its strength keyed frame by frame. [`fill_keys.py`](fill_keys.py)
makes the keys from the first render's own brightness: full where a frame came out dark, none where it was bright
enough. They are cut to whole shots where a shot is dark from end to end (video 2's commissioning shot), so the
re-render splices into the first at camera cuts, and they ramp over a second inside video 4's long shot, where the
fill is zero at both ends. Outside its keys the light is at zero and the frames render as they did without it
(checked: the largest brightness difference outside the re-rendered ranges is 0.02 of 255).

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

## What happened on 2026-12-01

One rental, 05:47 UTC onwards: RTX PRO 6000, 8 cores (16 vCPU), 64 GiB, 112.32 credits an hour. `/workspace` still
held the files of the day before.

**Epic's sign-in does not work on the rented computer, even with a person solving its checks.** Sterling was at
his desk, on the computer's browser desktop beside the run (the VNC server takes two viewers at once):

| When | What |
| --- | --- |
| 05:54 | Epic's page showed Cloudflare's "Verify you are human" before any form. Sterling clicked it at 05:58; the e-mail form appeared and the run typed the e-mail |
| 05:58, 06:01 | hCaptcha's picture puzzle after the e-mail. A puzzle closes by itself after about 2 minutes: two ran out before Sterling saw them |
| 06:05 to 06:08 | Sterling solved the puzzle three times, the last on a freshly loaded page. Each time Epic answered "Incorrect response. Please refresh the page." |

So Epic judges the browser on that computer (a datacenter address), not the answers. No password or code was ever
typed there.

**What worked: the download's link.** Sterling signed in at <https://www.unrealengine.com/en-US/linux> in his own
browser, started the Linux download, copied its link from the browser's download list, cancelled the download, and
pasted the link into the Supercomputer chat (not into a public thread). It is a pre-signed link to Epic's file
store, good for under an hour and needing no account. The agent fetched it with `aria2c -x 8 -s 8`: 37.1 GiB in
7 min 45 s. Unpacking took 16 minutes (72 GB, about 300,000 files, one thread). The engine stays in `/workspace`.

**First contact with a real engine**, in the order it happened:

| What | Fix |
| --- | --- |
| The unpack failed: `engine.sh` made the engine's folder as root and unpacked into it as `ue4` | `engine.sh` gives the folder to `ue4` |
| The first stills were near white: with a bright surround on every side, every surface takes the backdrop's brightness | [`look.json`](look.json): exposure 0, surround a third as strong against the sun, backdrop brighter by itself so it still reads as the stage-1 background |
| `add_scalar_parameter_key` wants more arguments in 5.8.4, and the first one is a `MaterialParameterInfo`, not a name | `build_scene.py` picks the call from the engine's version |
| **The editor died with a memory fault** inside Python's garbage collector, a tenth of a second after fade keys started going in | The cause was the *failed* call tried first (a name where 5.8.4 wants the struct: "failed to convert parameter parameter_info"). Its failed conversion corrupts memory. `build_scene.py` never tries a form that can fail that way; with the right form alone, 475 keys went in cleanly |
| The build after a crash failed at once: "an asset already exists at this location". The dead build's level file was still on disk and the new editor's own delete, half a second after start, did not see it | `build.sh` removes the earlier build's folder before the editor starts |
| The shots inside the chamber came out dark (found on review, after the first full render) | The camera's fill light, above. A second rental re-rendered the two scenes with it: video 2's shot of 816 frames and video 4b's long shot of 4,932 |
| **Every picture shows the record's frame before.** A camera cut at frame N of the record shows from picture N+1 on (seen in the brightness steps of videos 2 and 4b at every cut); picture 0 is shown twice and the last frame never. The likely cause is the render queue's shutter timing: with the default (centred on the frame) the one sample of a frame is taken just before its time, and with stepped keys that is still the frame before. Not fixed: the videos are one frame late throughout, which cannot be seen, and video 1's labels lead the picture by that one frame. To try next time: `shutter_timing` at frame open in a `MoviePipelineCameraSetting` | `build_scene.py` holds the fill light's hard edges instead of ramping them, so the delay does not leave one unlit picture at a cut |
| The second rental compiled every shader again (6 minutes): the cache went to the `ue4` user's home folder, which is not kept, and not to `/workspace/ue/ddc` | Not fixed. To do: make `~/.config/Epic` a link into `/workspace` in `setup.sh` |
| Encoding on the rented computer is slow while a render runs beside it (video 2: 3 to 4 minutes for 3,551 frames; a stale encode had to be stopped by hand to let the next chain start) | Not fixed. A faster x264 preset, or encoding after the renders, would save a few minutes of rental |
| The CubXL Pi restarted itself (06:55 UTC) with the Higgsfield browser open on the long chat for 75 minutes: 1 GB of RAM and a 1-minute hardware watchdog | [`runner/send.sh`](runner/send.sh) opens the browser for one message and closes it again; renders are followed over the results server ([`runner/results.sh`](runner/results.sh), [`runner/follow.py`](runner/follow.py)) |

**Measured** (1080p, 8 samples a frame, Lumen with hardware ray tracing):

| | |
| --- | --- |
| First editor start (compiles the engine's shaders once) | about 6 min |
| A build after that | 75 to 140 s (video 2's 745 objects: 126 s). 30 s of each start is the editor waiting for a local Zen cache server that never comes up; worth switching off |
| Renderer start-up, per scene | about 50 s |
| Rendering, one scene alone | 0.14 to 0.2 s a frame |
| Rendering, two scenes side by side | 0.2 to 0.3 s a frame each (0.31 to 0.33 for video 4's two big halves together): a render uses a quarter to a half of the GPU and a few cores, hence `chain.sh --lane` |
| Rendering, video 4b's long shot alone (1,175 objects) | 0.13 s a frame |
| All eleven scenes, first render | 05:47 to 08:30 UTC with the engine download, the unpack and the fixes in it; the renders themselves 07:14 to 08:29 |
| Calibration box | came in exactly as expected (`identity: true`): the glTF importer's axes and units are the ones assumed |

**Rentals and credits.** 05:47 to 08:30 UTC: 2 h 43 min, 305.08 credits (the engine, every fix above, all eleven
scenes). 08:44 to 09:29 UTC: 45 min, 83.57 credits (the fill light's re-renders). With the evening of 2026-11-30
(68.46) the Unreal pass cost 457.11 credits. `/workspace` was there again on the second rental, with the engine,
the built projects and every frame of the first render; the approval card for it came up with a different GPU
selected than the one asked for, and had to be stepped to the RTX PRO 6000 by hand.

The auto-pause does not stop a computer whose desktop is up: by the agent's account it looks for a free GPU and
nothing but system processes, twice in a row, and the desktop's browser counts as a process. Stop it by asking.

## How to run it again

1. **Rent** through `/gpu` in a Supercomputer chat ([`runner/send.sh`](runner/send.sh) types into the chat named by
   `LPBF_CHAT`): an RTX PRO 6000 with 16 vCPU and 64 GiB. Then [`box/AGENT.md`](box/AGENT.md) step 1 with a **full**
   commit hash, and the results server of step 2. The browser desktop is not needed.
2. **The engine.** If `/workspace/ue/UnrealEngine` is still there, `bash box/engine.sh` says so and nothing more is
   needed. If not, a person signs in to Epic on their own computer and pastes the Linux download's link into the
   chat, as above. Do not try Epic's sign-in on the rented computer.
3. **Read the logins** for the results server into files with [`runner/chat_creds.py`](runner/chat_creds.py), ask
   the agent once for `ln -sfn /workspace/lpbf/logs /outputs/lpbf/logs` (and the same for `frames`), and from then
   on read everything with [`runner/results.sh`](runner/results.sh).
4. **Fetch the bundles** (`box/fetch.sh`, all eleven are in the dataset's `unreal/` folder), then one message:
   `bash box/chain.sh --matkeys --look .../look.json --join1 video1_module video1_intro ... video1_tray`, and a
   second lane for the rest: `bash box/chain.sh --lane b --matkeys --look .../look.json video2_install ...`.
   [`runner/follow.py`](runner/follow.py) follows both. `look.json` carries the fill light's keys for
   `video2_install` and `video4b_print`, so a fresh render has that light from the start; after a change to a
   scene's cameras, make its keys again with [`fill_keys.py`](fill_keys.py) from a first render.
5. **Download** the videos from the results server, run `../check_text.py` on each, draw video 1's labels
   (`../labels/overlay.py draw`), upload, and **ask the agent to stop the computer**.

## Files

| File | What |
| --- | --- |
| [`cook.py`](cook.py) | record → bundle (`meshes.glb`, `scene.json`, `anim.bin`) |
| [`check.py`](check.py) | bundle against record, without Unreal |
| [`record_vtk.py`](record_vtk.py), [`record_video1.py`](record_video1.py) | a recorder for any PyVista plotter, and video 1's chapters through it |
| [`pack_bundle.py`](pack_bundle.py) | bundles → `.tar.zst`, optionally uploaded for the GPU computer to fetch |
| [`look.json`](look.json) | the look |
| [`fill_keys.py`](fill_keys.py) | the camera fill light's weight over time, from a first render's brightness |
| [`ue/uemath.py`](ue/uemath.py) | the maths shared by the cook, the check and the build script |
| [`ue/build_scene.py`](ue/build_scene.py) | inside Unreal: level, materials, Level Sequence, light, render job |
| [`ue/project/`](ue/project) | the Unreal project's `.uproject` and renderer settings |
| [`box/`](box) | what runs on the GPU computer: `setup`, `engine`, `fetch`, `build`, `render`, `encode`, `status`, `join_video1`, and `chain` (all of build, render and encode for a list of scenes, in lanes); [`AGENT.md`](box/AGENT.md) is what Higgsfield's agent is told |
| [`runner/hfx.sh`](runner/hfx.sh) | on the runner: shorthand for the Higgsfield browser on the Pi |
| [`runner/send.sh`](runner/send.sh), [`runner/agent_wait.py`](runner/agent_wait.py) | on the runner: one message to Higgsfield's agent and its reply, with the Pi's browser open only for that |
| [`runner/chat_creds.py`](runner/chat_creds.py) | on the runner: the rented computer's links and logins from the chat into private files |
| [`runner/results.sh`](runner/results.sh), [`runner/follow.py`](runner/follow.py) | on the runner: read the rented computer's results, logs and frames over HTTP; follow the chains |
| [`runner/desktop.py`](runner/desktop.py) | on the runner: drives the rented computer's browser desktop, with redacted screenshots |
| [`runner/wait_for_approval.py`](runner/wait_for_approval.py) | on the runner: waits for sgbaird's reply to a credit estimate |
| [`replay.py`](replay.py) | draws frames from a bundle with PyVista, to look at what goes to Unreal |
