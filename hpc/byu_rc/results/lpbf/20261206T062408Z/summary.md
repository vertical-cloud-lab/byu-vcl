## LPBF render on ORC, 20261206T062408Z: `video2_install`

**Jobs** (Slurm accounting as last read, by `orc.sh pack` or `status`; times UTC):

| Job | Name | Partition | QOS | Node | State | Submitted | Queue wait | Run time |
|---|---|---|---|---|---|---|---|---|
| 16105689 | lpbf-unpack | m8 | normal | m8-18-1 | COMPLETED | 2026-12-06 04:39:39 | 0 s | 01:06:41 |
| 16105690 | lpbf-render | m13l | gpu | m13l-1-2 | COMPLETED | 2026-12-06 04:39:39 | 0 s, after 1 h 6 min held for a dependency | 00:32:15 |

**Steps** (`chain.sh`'s `timing.tsv`; the 2026-12-01 RTX PRO 6000 beside it):

| Step | Scene | Start (UTC) | Took | Exit | 12-01, RTX PRO 6000 |
|---|---|---|---|---|---|
| build | video2_install | 05:46:34 | 12 min 11 s | 0 | 75 to 140 s a build (video 2, then 745 objects: 126 s), after about 6 min for the first editor start (the engine's shaders) |
| render | video2_install | 05:58:45 | 11 min 15 s: 3 min 48 s to the first frame, then 3551 frames in 7 min 15 s, 0.123 s a frame | 0 | about 50 s to start, then 0.14 to 0.2 s a frame alone: video 2's 3,551 frames in about 9 to 13 min |
| encode | video2_install | 06:10:00 | 2 s | 1 | 3 to 4 min for video 2's 3,551 frames, beside another render |
| encode | video2_install | 06:12:02 | 2 min 39 s | 0 | 3 to 4 min for video 2's 3,551 frames, beside another render |

**Video** (left on ORC): `~/vcl_hpc/lpbf_work/lpbf/out/video2_install.mp4`, h264 1920x1080 at 30/1 fps, 3551 frames, 118.4 s, 50.6 MB.

**Frames:** 6 evenly spaced, `frame_00000.png`, `frame_00710.png`, `frame_01420.png`, `frame_02130.png`, `frame_02840.png`, `frame_03550.png`.

**Build result:** ok = True, stage = done, engine = 5.8.4-58902052+++UE5+Release-5.8, name = video2_install, relight = False, material_keys = True, meshes = 919, materials = 223, seconds = 187.6

