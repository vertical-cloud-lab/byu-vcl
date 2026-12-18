# v2 of the Dec 18 video in Unreal Engine (the ORC half)

Issue #577. This is the Unreal Engine 5.8.4 render of v2's lab and close-up shots (L1–L6, Y1–Y3, C1–C2 in
[`../shots_v2.json`](../shots_v2.json)), made on BYU's ORC supercomputer. It is composited under the hosted session's
own overlays and 2D shots ([`../graphics_v2.py`](../graphics_v2.py)), with [`../narration_v2.wav`](../narration_v2.wav),
into `final_v2.mp4` on the draft release `vlab-video-dec18-v2`. **All lab and twin results shown are simulated.**

The scene is not rebuilt by hand. [`record_v2.py`](record_v2.py) records the hosted session's own program
(`../program_v2.py`, run in v1's scene server) frame by frame. From there it goes through v1's Unreal route
([`../../video-dec18/unreal/`](../../video-dec18/unreal/README.md)), which is PR #488's LPBF pipeline. So the geometry,
the arm motion, the close-up sets and the cameras are exactly the fallback cut's. Only the light, the materials, the
lens and the renderer differ.

## Files

| File | What it is |
|---|---|
| `record_v2.py` | Records `ProgramV2` from frame 2265 (75.5 s, L1) to 5115 (170.5 s, the end) in PR #488's record format, through v1's `Recorder`. The atomizer's spray (1,400 seeded particles in three ages), its drips and the EDM sparks become particle actors that each follow their own path. The program draws them as one glyph mesh re-made every frame, which would have cooked into about 600 meshes. Also writes the light the Scene does not hold (the years' day and night factor, the laser spot's and the wire's paths) |
| `make_look_v2.py` → `look_v2.json` | v1's look (PR #488's, a third of a stop darker) plus: depth of field focused on each shot's subject, with an f-number per beat; post-process motion blur; the years' day and night from the program's own light factor, with a cool moon light at night; key and rim lights in each close-up set's dome; a flickering melt glow at the sonotrode; a light riding the laser spot while it scans; and a blue-white light riding the EDM wire that follows the spark count, rising quickly and falling more slowly (polish 3) |
| `render_v2.sbatch` | The Slurm job. `MODE=all` builds the level, renders the stills, then renders and encodes every shot in the same job, spread over the job's GPUs. `MODE=build` and `MODE=render` do one half each. With `CLAIMS=<dir>`, jobs that each have a work folder of their own share out the shots: every GPU walks the whole list and renders a shot only if it is the first to claim it. A requeued standby job resumes from its finished build and shots. Writes `timing.tsv` and a `PROVENANCE_<job>.json` per job |
| `grade_v2.py`, `daynight_v2.json` | The years' day and night grade (polish 2): grades the Unreal lab frames of Y2 and Y3 under the overlays, in linear light, from the program's own night and dusk factors (`daynight_v2.json`, exported from the record). Night: up to 45 % darker and bluer. Dusk: 15 % darker and warmer. Run it on the composite's work folder after the lab frames are extracted, then composite as usual |
| `precompose_v2.py` | Composites the shots that have arrived while the rest still render, never a fallback frame, so the final run of `compose_final_v2.py` only has to encode |
| `compose_final_v2.py` | The final cut. Every frame is `graphics_v2.compose(t, lab frame)`, so the overlays, fades and timings are the fallback's. Lab frames come from the Unreal shots, and any missing ones from the hosted fallback cut. Writes `final_v2.mp4`, `final_v2.srt`, a 9-frame contact sheet, eight stills and `compose_report.json` |
| `provenance/` | Each render job's `PROVENANCE_<job>.json` and `timing_<job>.tsv` (node names replaced by partitions), and a `final_v2*_PROVENANCE.json` per cut: its sha256 and every part's, checked against the job that made it |
| `stills/`, `contact_sheet_unreal_v2.jpg` | The latest cut's eight stills and 9-frame contact sheet; before-and-after frames for polish 2 (`daynight_first_cut_vs_polish2.jpg`) and polish 3 (`edm_wire_light_p2_vs_p3.jpg`); `stills/unreal_test/` has the first build's stills straight out of the engine |
| `../../video-dec18/unreal/lpbf/` | v1's vendored copy of PR #488's pipeline: cook, check, build and the box scripts. Patched for v2 so that `ue/build_scene.py` keys depth of field (`look.dof`) and adds directional lights and point lights, either fixed or riding on an object (`light_keys.dirs`, `light_keys.points`), and `box/common.sh` passes `UE_EXTRA_FLAGS` (the GPU per render). A look without these keys builds as before |

## Rebuilding and re-rendering

Set up the runner as in the hosted README (`../README.md`), plus `pygltflib zstandard`. v1's README covers the
engine, the work folder and the GPUs.

1. **Record** (runner, about 4 min once v1's scene server is up; see `../../video-dec18/README.md` step 4):

   ```bash
   cd vertical-lab/video-dec18
   python3 animatic.py send '{"cmd":"exec","code":"import sys, importlib; sys.path.insert(0, \"<abs>/vertical-lab/video-dec18-v2/unreal\"); import record_v2 as R; importlib.reload(R); print(R.run(A, \"/tmp/v2u/rec\"))"}' 5400
   ```

   This writes `/tmp/v2u/rec/v2/`: 2,850 frames, 3,829 actors (with the laser's 24-point track), about 7.5 minutes.
2. **Look:** `python3 ../video-dec18-v2/unreal/make_look_v2.py /tmp/v2u/rec/v2 ../video-dec18-v2/unreal/look_v2.json`.
3. **Cook and check** (from `vertical-lab/video-dec18/unreal`):

   ```bash
   python3 lpbf/cook.py /tmp/v2u/rec/v2 /tmp/v2u/bundles/v2 --look ../../video-dec18-v2/unreal/look_v2.json
   python3 lpbf/check.py /tmp/v2u/rec/v2 /tmp/v2u/bundles/v2      # "all checks passed"
   tar -C /tmp/v2u/bundles -cf - v2 | zstd -10 -T0 > /tmp/v2u/v2_bundle.tar.zst
   ```

   The bundle has 6,259 objects, 1,892 meshes, 5.3 M triangles, 1,206 materials and 54,492 transform keys. Its
   camera cuts fall at the shots' starts (record frames 0, 192, 330, 540, 690, 990, 1089, 1350 and 2400).
4. **Copy to ORC.** Use a work folder of its own under `~/nobackup/archive/vcl_runs/`. In it,
   `work/lpbf/byu-vcl/lpbf-videos/unreal/` is v1's `lpbf/` plus `look_v2.json`, `work/lpbf/bundles/v2/` is the
   unpacked bundle, and `work/lpbf/project/` is a copy of a built project's `Lpbf.uproject`, `Config/`,
   `DerivedDataCache/` and `Intermediate/` (v1's, without its `Content/Lpbf/dec18`). Add `epic_config.tar` (the Unreal
   user folder with compiled shaders, v1's `epic_config_built.tar`), `render_v2.sbatch` and `commit`.
5. **Build and render.** One job per work folder. The first cut used two `standby` jobs that shared out the shots:

   ```bash
   ST=96:435:795:1035:1155:1605:2235:2535
   cd $W/a && CLAIMS=$W/claims sbatch --partition=cs2 --qos=standby --requeue --gpus=2 --cpus-per-task=8 --mem=160G \
     --time=3:00:00 --output=$W/a/logs/vlab577v2_%j.out --export=ALL,W=$W/a,MODE=all,STILLS=$ST,CLAIMS=$W/claims render_v2.sbatch
   cd $W/b && ALL_TAGS="_C2 _C1 _Y3 _Y1 _Y2 _L6b _L6a _L4 _L2 _L1 _L3 _L5" CLAIMS=$W/claims sbatch --partition=cs3 --qos=standby \
     --requeue --gpus=2 --cpus-per-task=24 --mem=200G --time=3:00:00 --output=$W/b/logs/vlab577v2_%j.out \
     --export=ALL,W=$W/b,MODE=all,STILLS=$ST,CLAIMS=$W/claims render_v2.sbatch
   ```

   With a free node under the `gpu` QOS, one job does it all: `--partition=m13h --qos=gpu --gpus=h200:2`, no `CLAIMS`.
   `TAGS="_Y2 _L3"` renders only those shots. The stills are record frames (global frame − 2265). Each shot is encoded
   to `work/lpbf/out/v2_<shot>.mp4` (x264, CRF 16) and the stills to `work/lpbf/out/stills/`.
6. **Composite** (runner). Copy the twelve `v2_*.mp4` into one folder; `precompose_v2.py` can composite each shot as it
   arrives. Then:

   ```bash
   python3 compose_final_v2.py --parts /tmp/v2u/parts --fallback fallback_v2_r15.mp4 --out /tmp/v2u/final_v2.mp4
   ```

   Its first line says how many lab frames came from the fallback (none in the first cut).
7. **Grade (polish 2 on):** after the lab frames are extracted (a first `precompose_v2.py` run), `python3 grade_v2.py
   <work folder>`, then composite again. It grades each frame once (`graded.json`).
8. **Release:** `gh release create vlab-video-dec18-v2 --draft --target <commit> final_v2.mp4 final_v2.srt`. Add later
   passes as new assets (`final_v2_p1.mp4` and so on), never replacing the first. On 18 December 2026 the release
   holds `final_v2.mp4` (the first cut, 06:04 UTC), `final_v2_p1.mp4` (polish 1), `final_v2_p2.mp4` (polish 2) and
   `final_v2_p3.mp4` (polish 3, 07:36 UTC, the one to use), with `final_v2.srt` for all four. Polish 3 re-rendered only
   L6a: link the other parts and composited frames from the previous cut's folders, and delete (do not overwrite) the
   links for the frames that change, or the earlier cut's files change with them.

## Notes from the run (2026-12-18)

- **GPUs.** At 03:30 UTC the lab's ORC account held 20 nodes under the `gpu` QOS, its per-user limit, all with other
  threads' jobs. A GPU job therefore pends with `QOSMaxNodePerUserLimit` until one of those nodes frees up.
  `--qos=normal` is rewritten to `gpu`. `--qos=standby` (rewritten to `gstandby`) is not under that limit, but it waits
  for an idle GPU, and a `gpu` job can preempt it.
- **Where the GPUs came from.** The `standby` QOS may run on other groups' GPU partitions while their GPUs sit idle
  (`cs`, `cs2`, `cs3`, `dw`, `msg`, ...; `scontrol show partition` lists `AllowQos`). At 05:20 UTC there were five idle
  H100s on `cs2`, two B200s on `cs3` and eight A100s on `cs`. The first cut was rendered there in 27 minutes, on
  2 × H100 and 2 × B200. Each job built the level in 12–14 minutes, then took 3–5 minutes per shot (0.6–1 s a frame).
- **Not every GPU runs Unreal 5.8.** The project targets Vulkan SM6, whose profile needs mesh shaders
  (`VK_EXT_mesh_shader`), so a V100 fails at startup with "Vulkan device could not be created at the project's
  supported feature levels". H100, H200, B200 and L40S pass. Adding `SF_VULKAN_SM5` back to the project's
  `TargetedRHIs` might run on a V100, but every shader would compile again for SM5, and Nanite and virtual shadow
  maps would be off.
- **One camera cut per queue.** In the first cut, L6 was one render queue spanning two camera cuts (the EDM and the
  tensile set). Movie Render Queue rendered the second of them one frame early, with the cut at frame 3353 instead of
  3354, and the whole tensile beat a frame ahead of the overlays. Every cut that starts a queue landed on its frame,
  checked by matching the Unreal frames against the fallback's (best offset 0 for L1, L2, L5, L6a and C1). So L6 is now
  two parts, `_L6a` and `_L6b`.
- **Nights need depth.** The lab's white floor sits near clipping. With the sun at 25 % at night, the first cut's nights
  were only 11 % darker in mean brightness, so polish 1 takes the sun to 8 % and the sky light and backdrop to about 15 %.
- **...and a grade.** Even so, the lab is lit mostly by its pale backdrop, through the sky light and Lumen. Lumen's
  indirect light lags a fast change: rendered in sequence, a night frame came out about 10 levels brighter than the
  same frame rendered as a still. So polish 1's nights were still only about 20 % darker, and its warm dusk light did
  little but offset the dimming. Polish 2 grades the frames instead (`grade_v2.py`), which is what the brief asked for:
  a day/night grade.
- **A light close to a surface.** The EDM wire's light sits 6 mm off the wire, a few centimeters from the plate, so
  even 0.08 cd blew out the plate around the wire and lit the chamber wall. Keyed straight from the spark count, it
  also flashed for one frame when the first sparks struck (109.53 s), went dark for three frames, and came back.
  Polish 3 halves it, cuts its reach from 45 to 30 cm, and runs the count through a quick rise and a slower fall
  (`EDM_WIRE` in `make_look_v2.py`). The largest jump in L6a's mean brightness from one frame to the next fell from
  26.7 levels to 7.4.
- **Extract each part to its own length.** lpbf's `encode.sh` (concat demuxer with a 1/30 s duration per frame, then the
  fps filter) pads some lengths with a copy of the last frame: 99 and 105 frames came out as 100 and 106. Extracted
  with no frame limit, that copy lands on the first frame of the next part, and it did, after the cached composites
  were made, so no cut was affected. `compose_final_v2.py` now extracts exactly a part's own length.

