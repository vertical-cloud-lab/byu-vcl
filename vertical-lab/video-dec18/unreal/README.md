# The Dec 18 video in Unreal Engine (the ORC half)

Issue #577. This is the Unreal Engine 5.8.4 render of the same shots as the hosted fallback cut, made on BYU's ORC
supercomputer, then composited under `panels.py`'s overlays with `narration.wav` into `final_dec18.mp4` (draft release
`vlab-video-dec18`). **All results shown are simulated.**

The scene is not rebuilt by hand. `record_dec18.py` records the hosted animatic's own scene and program
(`animatic.py` + `shots_program.py`, PR #318's lab with this folder's arm tracks and cameras) frame by frame. From
there it reuses PR #488's LPBF Unreal pipeline (branch `claude/issue-444-20261201-0539`, `lpbf-videos/unreal/` at
`f26817e`), vendored here in `lpbf/`. The geometry, the arm motion, the carrier, the trays and the cameras are therefore
exactly the fallback's. Only the light, the materials and the renderer differ.

## Files

| File | What it is |
|---|---|
| `record_dec18.py` | Records the scene server's lab for every frame (0-4,049) in PR #488's record format (`index.json` + `data.npz`): every actor's mesh, matrix, visibility, opacity and color, the camera, and beside them the light the Scene does not hold (S4's day factor, S2c's glow light). Surface hints (metal, glass, glow) from actor names |
| `make_look.py` → `look_dec18.json` | PR #488's `look.json` plus this video's light keys: S4's day and night (sun, sky light and backdrop), S2c's melt glow as a keyed spot light, and the exposure. The values and the reasons for them are in its docstring |
| `lpbf/cook.py`, `lpbf/check.py` | PR #488's cook (record → bundle: `meshes.glb`, `scene.json`, `anim.bin`) and its check (the bundle against the record: geometry, camera, visibility) |
| `lpbf/ue/build_scene.py` | PR #488's build script, run inside the headless editor. Patched here for this video: `stage_lightkeys` (the keyed lights), `extra_queues` (one render queue per storyboard part from one build, `LPBF_QUEUES`), and the relight drops the light bindings an earlier pass left |
| `lpbf/ue/project/` | The Unreal project's text files (`Lpbf.uproject`, `Config/`); the build writes `Content/` |
| `lpbf/box/*.sh` | PR #488's job scripts: `engine.sh` (checks the engine), `build.sh`, `render.sh` (Movie Render Queue, PNG), `encode.sh` (x264, CRF 16), `status.sh` |
| `render_dec18.sbatch` | The Slurm job for ORC: `MODE=build`, `MODE=render` or `MODE=relight`. Writes `timing.tsv` and a `PROVENANCE_<job>.json` per job |
| `../compose_final.py` | The final cut: each part's frames under `panels.py`'s overlay, `narration.wav`, `-t 135` → `final_dec18.mp4` + `final_dec18.srt`. A part that is missing falls back to the hosted fallback's frames |
| `stills/` | Stills from the builds (`test_*`: the first look; `v2_*`: the second) |
| `provenance/` | Each ORC job's `PROVENANCE.json` (scrubbed of user and host names) and the campaign's `MANIFEST.csv` |

## Rebuilding and re-rendering

What the ORC run had: the kept Unreal 5.8.4 build in the group directory (`<group>/unreal/5.8.4/UnrealEngine`), the
group's Unreal user folder (its compiled shader cache) as a tar, `ffmpeg/7.0.1` as a module, and a GPU that
passes Unreal's Vulkan SM6 profile. On the runner: the hosted README's Python set-up plus `pygltflib zstandard`.

1. **Record** (runner, about 4 min once the scene server is up; see the hosted README's step 4 for the server):

   ```bash
   cd vertical-lab/video-dec18
   python3 animatic.py send '{"cmd":"exec","code":"import sys, importlib; sys.path.insert(0, \"unreal\"); import record_dec18 as R; importlib.reload(R); R.run(A, \"/tmp/vid/rec\")"}'
   ```

   It writes `/tmp/vid/rec/dec18/` (3,380 actors, 9.1 M triangles, a 67 MB `data.npz`).
2. **Look:** `python3 unreal/make_look.py /tmp/vid/rec/dec18/index.json unreal/look_dec18.json`.
3. **Cook and check:**

   ```bash
   python3 unreal/lpbf/cook.py /tmp/vid/rec/dec18 /tmp/vid/bundles/dec18 --look unreal/look_dec18.json
   python3 unreal/lpbf/check.py /tmp/vid/rec/dec18 /tmp/vid/bundles/dec18   # "all checks passed"
   tar -C /tmp/vid/bundles -cf - dec18 | zstd -19 -T0 > /tmp/vid/dec18_bundle.tar.zst
   ```

   The bundle: 2,969 objects, 1,551 meshes, 4.9 M triangles, 622 materials, 4,050 camera keys, 12 camera cuts
   (168 MB of glTF, 44.5 MB packed).
4. **Copy to ORC.** One work folder per run (here `~/nobackup/archive/vcl_runs/577-<run id>`, see the notes below), with
   `work/lpbf/byu-vcl/lpbf-videos/unreal/` = this folder's `lpbf/` plus `look_dec18.json`,
   `work/lpbf/bundles/dec18/` = the unpacked bundle, `epic_config.tar` = the Unreal user folder,
   `render_dec18.sbatch`, and `commit` (the commit the files came from, for the provenance).
5. **Build** (one job, about 10 min: 3 min of editor start, 4.4 min of build, the stills):

   ```bash
   sbatch --partition=m13h --qos=gpu --gpus=h200:1 --mem=64G --cpus-per-task=16 --time=0:45:00 \
     --output=$W/logs/%x_%j.out --export=ALL,W=$W,MODE=build,STILLS=150:720:1068:1800:3000:3750 render_dec18.sbatch
   ```

   Frames in `STILLS` are separated by colons, because `sbatch --export` splits on commas. The job builds the level
   and the Level Sequence, one render queue per storyboard part (`_s1` … `_s5`) and a stills queue, renders and encodes
   the stills (`work/lpbf/out/stills/`), and keeps the Unreal user folder with the shaders it compiled as
   `epic_config_built.tar` for the render jobs.
6. **Render** the parts as parallel jobs, each in its own copy of the built project:

   ```bash
   for T in "_s1 _s2" "_s3 _s5" "_s4"; do
     sbatch --partition=m13h --qos=gpu --gpus=h200:1 --mem=64G --cpus-per-task=16 --time=1:00:00 \
       --output=$W/logs/%x_%j.out --export=ALL,W=$W,MODE=render,TAGS="$T" render_dec18.sbatch
   done
   ```

   Each part is encoded to `work/lpbf/out/dec18<tag>.mp4` (x264 slow, CRF 16).
7. **Relight** (a look change without re-importing the meshes): edit `make_look.py`, write `look_dec18.json` again,
   copy it to the work folder, then run a `MODE=relight` job with `PFX=_v2s` (say) and `STILLS=…`. It keeps the level
   and its keys, puts in the new light and material values, makes the queues `_v2s1` … `_v2s5` beside the first
   ones, and renders the stills as `_stills_v2s`. Render those queues as in step 6 with `TAGS="_v2s1 _v2s2"` etc.
   A change to the record (the animatic's program) needs steps 1-6 again.
8. **Composite** (runner, about 5 min): put the five parts in one folder as `dec18_s1.mp4` … `dec18_s5.mp4`, draw the
   panels (hosted README, step 3), then

   ```bash
   python3 compose_final.py --parts /tmp/vid/parts --panels /tmp/vwork/panels \
     --fallback /tmp/vid/fallback/fallback_dec18.mp4 --out /tmp/vid/final/final_dec18.mp4
   ```

   It prints which source each frame range came from. `final_dec18.srt` is `narration.srt`.
9. **Release:** `gh release create vlab-video-dec18 --draft --target <commit> final_dec18.mp4 final_dec18.srt`
   (or `gh release upload vlab-video-dec18 … --clobber`).

## Notes from the first run (2026-12-17)

- **GPUs.** The plan was ORC's L40S nodes (hardware ray tracing). All 16 were busy under a 12 h array, with a
  start estimate of about 04:00 UTC. The P100s cannot run Unreal 5.8: its Vulkan SM6 profile needs mesh shaders,
  mutable descriptors and compute-shader derivatives, which they lack ("Vulkan device could not be created at the
  project's supported feature levels"). The H200 nodes (`m13h`) pass the profile and start at once under the `gpu`
  QOS. They have no RT cores, so Lumen uses software ray tracing with distance fields.
- **The work folder.** The ORC home was at its file quota (2,000,230 of 2,000,000 files), so the usual session folder
  under `~/vcl_hpc/runs/` could not be made, and neither could a git worktree in `~/byu-vcl`. The files were copied
  from the runner into a folder in the archive space instead, and Unreal's user folder lives on the node's own
  disk for each job (unpacked from `epic_config.tar` at the start, which also brings the compiled shaders: the
  editor starts in about 3 min without compiling).
- **Light keys.** The animatic dims its light a little on every simulated day. At S4's pace that is 4 cycles a
  second, which a lit render shows as a strobe, so `make_look.py` cycles day and night at most once every 3 s
  (an illustration of passing time, not one cycle per day), then settles to the animatic's dusk wash.
- **Stand-ins and gaps.** The hosted README's list applies. In addition: the LPBF printer's laser spot is not shown
  (the printer's door is closed in every shot that sees it), and S4's activity follows the hosted program's hops,
  which are illustrative, not paced by `twin_track.json`'s busy-%.
- **The project files** (`Content/`, 208 MB after the build) are not in the repo. The bundle the build reads is on the
  release as `dec18_bundle.tar.zst`. From it, steps 4-6 rebuild the project exactly.
