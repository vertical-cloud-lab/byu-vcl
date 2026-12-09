## LPBF renders on ORC, 20261209T031955Z: 8 scenes

**Jobs** (Slurm accounting as last read, by `orc.sh pack` or `status`; times UTC):

| Job | Name | Partition | QOS | Node | State | Submitted | Queue wait | Run time |
|---|---|---|---|---|---|---|---|---|
| 16207489 | lpbf-render | m13l | gpu | m13l-2-2 | RUNNING | 2026-12-09 03:19:55 | 2 min 49 s | 01:04:40 |
| 16207719 | lpbf-keep | m8 | normal | m8-17-12 | COMPLETED | 2026-12-09 03:36:09 | 1 s | 00:40:55 |

**Scenes** (`chain.sh`'s `timing.tsv`, the frames' own times, and the videos; times UTC):

| Scene | Lane | Frames | Build | Render | To the first frame | A frame | Encode | Video |
|---|---|---|---|---|---|---|---|---|
| `video1_intro` | a | 120 | 4 min 50 s | 2 min 50 s | 2 min 26 s | 0.132 s | 4 s | 1.4 MB, 4.0 s |
| `video1_kit` | a | 308 | 3 min 20 s | 4 min 55 s | 2 min 29 s | 0.462 s | 9 s | 5.9 MB, 10.3 s |
| `video1_chamber` | a | 661 | 3 min 53 s | 7 min 36 s | 2 min 36 s | 0.434 s | 31 s | 7.6 MB, 22.0 s |
| `video1_parts` | a | 202 | 3 min 40 s | 4 min 13 s | 2 min 36 s | 0.398 s | 6 s | 1.5 MB, 6.7 s |
| `video1_module` | a | 611 | 3 min 26 s | 7 min 9 s | 2 min 32 s | 0.434 s | 14 s | 3.5 MB, 20.4 s |
| `video1_process` | a | 1,165 | 3 min 43 s | 5 min 19 s | 2 min 32 s | 0.134 s | 47 s | 17.5 MB, 38.8 s |
| `video1_tray` | a | 645 | 3 min 28 s | 3 min 46 s | 2 min 28 s | 0.113 s | 24 s | 11.0 MB, 21.5 s |
| `video4a_powder` | b | 13,308 | 9 min 12 s | 42 min 29 s | 2 min 38 s | 0.176 s | 11 min 29 s | 241.8 MB, 443.6 s |

From the first step's start (03:22:54) to the last step's end (04:27:23): 1 h 4 min, 17,020 frames in all. A frame took 0.197 s on average while rendering (two lanes shared the card for much of it). On 2026-12-01, PR 488's two lanes on a rented RTX PRO 6000 took about 1 h to 1 h 55 min for all eleven scenes, and on 2026-12-06 `video2_install` alone rendered on this kind of card at 0.123 s a frame.

**Videos** (left on ORC; size and sha256 as there):

| Video | Path on ORC | Stream | Length | Bytes | sha256 |
|---|---|---|---|---|---|
| `video1_intro.mp4` | `~/vcl_hpc/lpbf_work/lpbf/out/video1_intro.mp4` | h264 1920x1080 at 30/1 fps | 4.0 s | 1382808 | `1cf0fa8189c47a3767ef62037caec173da902fd601f6c06b09de950ef2a3d5bf` |
| `video1_kit.mp4` | `~/vcl_hpc/lpbf_work/lpbf/out/video1_kit.mp4` | h264 1920x1080 at 30/1 fps | 10.3 s | 5940874 | `183b6331fbcc7633c6ae40f4e394041a89422202e0fd6868154a527a2fddacad` |
| `video1_chamber.mp4` | `~/vcl_hpc/lpbf_work/lpbf/out/video1_chamber.mp4` | h264 1920x1080 at 30/1 fps | 22.0 s | 7557063 | `e8da90130275d9fadd98794c0cf9ab3b51c88c5838b7a63fbed7801fb92b06a2` |
| `video1_parts.mp4` | `~/vcl_hpc/lpbf_work/lpbf/out/video1_parts.mp4` | h264 1920x1080 at 30/1 fps | 6.7 s | 1520328 | `aa49bd4f3238bd1335fc988c3314fdeab6fa61915031134abddd454d8da5c2d8` |
| `video1_module.mp4` | `~/vcl_hpc/lpbf_work/lpbf/out/video1_module.mp4` | h264 1920x1080 at 30/1 fps | 20.4 s | 3470330 | `89bc4be119478049d19688f31d651dbd154e25df6dd7cbcf3caa2e36c2831719` |
| `video1_process.mp4` | `~/vcl_hpc/lpbf_work/lpbf/out/video1_process.mp4` | h264 1920x1080 at 30/1 fps | 38.8 s | 17517214 | `454d2149a5694f6e8d73f9abd4f529b9dd60e6991d5a9b52fe1f3a9132d56e6a` |
| `video1_tray.mp4` | `~/vcl_hpc/lpbf_work/lpbf/out/video1_tray.mp4` | h264 1920x1080 at 30/1 fps | 21.5 s | 11049223 | `53d8f3fb2b2cd41a8a864af7cddc3bd3ee1a8b9b74b6b1303ad8ae3e1f71fca2` |
| `video4a_powder.mp4` | `~/vcl_hpc/lpbf_work/lpbf/out/video4a_powder.mp4` | h264 1920x1080 at 30/1 fps | 443.6 s | 241786579 | `1f9b6f0bd0cdb51750991bf938fbe99bbaece6a29e2259677fba532a51e4f6ea` |

**The engine's lasting copy** (`MANIFEST.txt` beside it):

```
Unreal Engine for Linux, 5.8.4, changelist 58902052, ++UE5+Release-5.8: kept for byu-vcl's LPBF renders (hpc/byu_rc/README.md, section 3).
engine.zip     sha256 cdff1e0c02010eb4fcf9c38d293cfd0f1afda09272256c146d73db52f570f607, 39819212076 bytes: Epic's Linux_Unreal_Engine_5.8.4.zip, downloaded 2026-12-06
UnrealEngine/  300025 files and links, 76969550711 bytes; listing sha256 62ed87edfefba70d8e4bb88df713fb73abdc3b8109609f33b49bf343f1fda847
               (find UnrealEngine ! -type d -printf '%P\t%s\t%y\n' | LC_ALL=C sort | sha256sum)
               299959 files from the zip, all present: yes; 66 more written by the editor (Python's __pycache__)
copied         2026-12-09T04:17Z by Slurm job 16207719, from ~/vcl_hpc/lpbf_work/ue
use            the render takes UnrealEngine/ in place when ~/vcl_hpc/lpbf_work/ue has no engine;
               orc.sh setup lpbf unpacks engine.zip from here if UnrealEngine/ is gone
```

**Contact sheets** (6 evenly spaced frames each):

`video1_intro`, frames 0, 24, 48, 71, 95, 119:

![video1_intro](video1_intro/contact.jpg)

`video1_kit`, frames 0, 61, 123, 184, 246, 307:

![video1_kit](video1_kit/contact.jpg)

`video1_chamber`, frames 0, 132, 264, 396, 528, 660:

![video1_chamber](video1_chamber/contact.jpg)

`video1_parts`, frames 0, 40, 80, 121, 161, 201:

![video1_parts](video1_parts/contact.jpg)

`video1_module`, frames 0, 122, 244, 366, 488, 610:

![video1_module](video1_module/contact.jpg)

`video1_process`, frames 0, 233, 466, 698, 931, 1164:

![video1_process](video1_process/contact.jpg)

`video1_tray`, frames 0, 129, 258, 386, 515, 644:

![video1_tray](video1_tray/contact.jpg)

`video4a_powder`, frames 0, 2661, 5323, 7984, 10646, 13307:

![video4a_powder](video4a_powder/contact.jpg)

