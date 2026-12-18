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
| `make_look_v2.py` → `look_v2.json` | v1's look (PR #488's, a third of a stop darker) plus: depth of field focused on each shot's subject, with an f-number per beat; post-process motion blur; the years' day and night from the program's own light factor, with a cool moon light at night; key and rim lights in each close-up set's dome; a flickering melt glow at the sonotrode; a light riding the laser spot while it scans; and a blue-white light riding the EDM wire that follows the spark count |
| `render_v2.sbatch` | The Slurm job. `MODE=all` builds the level, renders the stills, then renders and encodes every shot in the same job, spread over the job's GPUs. `MODE=build` and `MODE=render` do one half each. Writes `timing.tsv` and a `PROVENANCE_<job>.json` per job |
| `compose_final_v2.py` | The final cut. Every frame is `graphics_v2.compose(t, lab frame)`, so the overlays, fades and timings are the fallback's. Lab frames come from the Unreal shots, and any missing ones from the hosted fallback cut. Writes `final_v2.mp4`, `final_v2.srt`, a 9-frame contact sheet and stills |
| `../../video-dec18/unreal/lpbf/` | v1's vendored copy of PR #488's pipeline: cook, check, build and the box scripts. Patched for v2 so that `ue/build_scene.py` keys depth of field (`look.dof`) and adds directional lights and point lights, either fixed or riding on an object (`light_keys.dirs`, `light_keys.points`), and `box/common.sh` passes `UE_EXTRA_FLAGS` (the GPU per render). A look without these keys builds as before |

## Rebuilding and re-rendering

Set up the runner as in the hosted README (`../README.md`), plus `pygltflib zstandard`. v1's README covers the
engine, the work folder and the GPUs.

1. **Record** (runner, about 4 min once v1's scene server is up; see `../../video-dec18/README.md` step 4):

   ```bash
   cd vertical-lab/video-dec18
   python3 animatic.py send '{"cmd":"exec","code":"import sys, importlib; sys.path.insert(0, \"<abs>/vertical-lab/video-dec18-v2/unreal\"); import record_v2 as R; importlib.reload(R); print(R.run(A, \"/tmp/v2u/rec\"))"}' 5400
   ```

   This writes `/tmp/v2u/rec/v2/`: 2,850 frames, 3,805 actors, 9.7 M triangles, a 71 MB `data.npz`.
2. **Look:** `python3 ../video-dec18-v2/unreal/make_look_v2.py /tmp/v2u/rec/v2 ../video-dec18-v2/unreal/look_v2.json`.
3. **Cook and check** (from `vertical-lab/video-dec18/unreal`):

   ```bash
   python3 lpbf/cook.py /tmp/v2u/rec/v2 /tmp/v2u/bundles/v2 --look ../../video-dec18-v2/unreal/look_v2.json
   python3 lpbf/check.py /tmp/v2u/rec/v2 /tmp/v2u/bundles/v2      # "all checks passed"
   tar -C /tmp/v2u/bundles -cf - v2 | zstd -10 -T0 > /tmp/v2u/v2_bundle.tar.zst
   ```

   The bundle has 6,235 objects, 1,868 meshes, 5.3 M triangles, 1,182 materials and 50,776 transform keys. Its
   camera cuts fall at the shots' starts (record frames 0, 192, 330, 540, 690, 990, 1089, 1350 and 2400).
4. **Copy to ORC.** Use a work folder of its own under `~/nobackup/archive/vcl_runs/`. In it,
   `work/lpbf/byu-vcl/lpbf-videos/unreal/` is v1's `lpbf/` plus `look_v2.json`, `work/lpbf/bundles/v2/` is the
   unpacked bundle, and `work/lpbf/project/` is a copy of a built project's `Lpbf.uproject`, `Config/`,
   `DerivedDataCache/` and `Intermediate/` (v1's, without its `Content/Lpbf/dec18`). Add `epic_config.tar` (the Unreal
   user folder with compiled shaders, v1's `epic_config_built.tar`), `render_v2.sbatch` and `commit`.
5. **Build and render** in one job:

   ```bash
   sbatch --partition=m13h --qos=gpu --gpus=h200:1 --time=2:00:00 --output=$W/logs/%x_%j.out \
     --export=ALL,W=$W,MODE=all,STILLS=96:435:795:1035:1155:1605:2235:2535 render_v2.sbatch
   ```

   The stills are record frames (global frame − 2265). Each shot is encoded to `work/lpbf/out/v2_<shot>.mp4`
   (x264, CRF 16) and the stills to `work/lpbf/out/stills/`.
6. **Composite** (runner): copy the eleven `v2_*.mp4` into one folder, then

   ```bash
   python3 compose_final_v2.py --parts /tmp/v2u/parts --fallback fallback_v2_r15.mp4 --out /tmp/v2u/final_v2.mp4
   ```

7. **Release:** `gh release create vlab-video-dec18-v2 --draft --target <commit> final_v2.mp4 final_v2.srt`. Add later
   passes as new assets (`final_v2_r2.mp4` and so on), never replacing the first.

## Notes from the run (2026-12-18)

- **GPUs.** At 03:30 UTC the lab's ORC account held 20 nodes under the `gpu` QOS, its per-user limit, all with other
  threads' jobs. A GPU job therefore pends with `QOSMaxNodePerUserLimit` until one of those nodes frees up.
  `--qos=normal` is rewritten to `gpu`. `--qos=standby` (rewritten to `gstandby`) is not under that limit, but it waits
  for an idle GPU, and a `gpu` job can preempt it.
