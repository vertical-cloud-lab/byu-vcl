# The vertical-lab videos on YouTube

Written by `python3 youtube_upload.py table` from [`youtube.json`](youtube.json). Privacy and length in the first two tables are as the channel reported them on 2026-12-09T03:27Z; the upload token can't change a video's privacy, so an older video stays up, as it was uploaded, until a `@claude-youtube` run removes it.

## The long-form

**The newest long-form is round 21's, [x6InOLb7cOE](https://www.youtube.com/watch?v=x6InOLb7cOE), and it is public.** Every upload is listed, newest first; "replaced by" is the upload that came next, and [x6InOLb7cOE](https://www.youtube.com/watch?v=x6InOLb7cOE) supersedes every one before it.

| Round | Video | Status | Length | Uploaded (UTC) | Replaced by |
|---|---|---|---|---|---|
| round 21 | [x6InOLb7cOE](https://www.youtube.com/watch?v=x6InOLb7cOE) | **public**, current, **the newest public one** | 1:37:41 | 2026-12-06 14:19 |  |
| round 19 | [IGm5YZ55c0I](https://www.youtube.com/watch?v=IGm5YZ55c0I) | unlisted | 1:32:56 | 2026-12-01 19:38 | [x6InOLb7cOE](https://www.youtube.com/watch?v=x6InOLb7cOE) |
| round 18 | [ivSOQAFFWHM](https://www.youtube.com/watch?v=ivSOQAFFWHM) | unlisted | 1:32:53 | 2026-12-01 17:26 | [IGm5YZ55c0I](https://www.youtube.com/watch?v=IGm5YZ55c0I) |
| round 18 (first upload) | [NZ3JGQmEdEU](https://www.youtube.com/watch?v=NZ3JGQmEdEU) | unlisted | 1:32:53 | 2026-12-01 16:24 | [ivSOQAFFWHM](https://www.youtube.com/watch?v=ivSOQAFFWHM) |
| round 17 | [9H5qam-p6tA](https://www.youtube.com/watch?v=9H5qam-p6tA) | unlisted | 1:32:42 | 2026-12-01 11:45 | [NZ3JGQmEdEU](https://www.youtube.com/watch?v=NZ3JGQmEdEU) |
| round 17 (first upload) | [cZq1quLN-gE](https://www.youtube.com/watch?v=cZq1quLN-gE) | unlisted | 1:32:42 | 2026-12-01 10:54 | [9H5qam-p6tA](https://www.youtube.com/watch?v=9H5qam-p6tA) |
| round 16 | [YWbplBXPC84](https://www.youtube.com/watch?v=YWbplBXPC84) | unlisted | 1:31:06 | 2026-11-26 11:24 | [cZq1quLN-gE](https://www.youtube.com/watch?v=cZq1quLN-gE) |
| round 15 | [79FL6mTFSsI](https://www.youtube.com/watch?v=79FL6mTFSsI) | unlisted | 1:28:56 | 2026-11-24 01:38 | [YWbplBXPC84](https://www.youtube.com/watch?v=YWbplBXPC84) |
| round 13 | [ySiuvP9C190](https://www.youtube.com/watch?v=ySiuvP9C190) | unlisted | 1:17:18 | 2026-11-20 18:13 | [79FL6mTFSsI](https://www.youtube.com/watch?v=79FL6mTFSsI) |
| round 12 | [G6_1FtXHmKI](https://www.youtube.com/watch?v=G6_1FtXHmKI) | unlisted | 1:19:16 | 2026-11-20 09:05 | [ySiuvP9C190](https://www.youtube.com/watch?v=ySiuvP9C190) |
| round 11 | [Dvtc3h4ZSkw](https://www.youtube.com/watch?v=Dvtc3h4ZSkw) | unlisted | 1:01:01 | 2026-11-14 04:25 | [G6_1FtXHmKI](https://www.youtube.com/watch?v=G6_1FtXHmKI) |
| round 10 | [aW5YoxPi0pM](https://www.youtube.com/watch?v=aW5YoxPi0pM) | unlisted | 1:00:04 | 2026-11-08 00:20 | [Dvtc3h4ZSkw](https://www.youtube.com/watch?v=Dvtc3h4ZSkw) |
| round 9 | [Y1cB7xoOZ_4](https://www.youtube.com/watch?v=Y1cB7xoOZ_4) | unlisted | 57:26 | 2026-11-06 07:53 | [aW5YoxPi0pM](https://www.youtube.com/watch?v=aW5YoxPi0pM) |
| round 8 | [gBCTmjrows8](https://www.youtube.com/watch?v=gBCTmjrows8) | unlisted | 53:27 | 2026-11-05 21:01 | [Y1cB7xoOZ_4](https://www.youtube.com/watch?v=Y1cB7xoOZ_4) |
| round 7 | [myUrMHN7VBA](https://www.youtube.com/watch?v=myUrMHN7VBA) | unlisted | 41:32 | 2026-11-04 20:48 | [gBCTmjrows8](https://www.youtube.com/watch?v=gBCTmjrows8) |
| the first long-form (rounds 1-6) | [c-xBEmRLq5k](https://www.youtube.com/watch?v=c-xBEmRLq5k) | unlisted | 35:03 | 2026-11-04 09:16 | [myUrMHN7VBA](https://www.youtube.com/watch?v=myUrMHN7VBA) |

## Highlights and overviews

Cut from the long-forms as YouTube served them by `highlight.py` and `highlight_overview.py` (PR #390) until round 21, part 4, which recut both from the kept clip files with `highlight_r21.py`. **The current highlight is [ka0Jadq1s9I](https://www.youtube.com/watch?v=ka0Jadq1s9I) (public). The current overview is [hhlSLno8VHI](https://www.youtube.com/watch?v=hhlSLno8VHI) (public).**

| Kind | File | Video | Status | Length | Uploaded (UTC) | Cut from | Replaced by |
|---|---|---|---|---|---|---|---|
| overview | [`vertical_lab_overview_2026-12-06.mp4`](highlight/2026-12-06-overview/vertical_lab_overview_2026-12-06.mp4) | [hhlSLno8VHI](https://www.youtube.com/watch?v=hhlSLno8VHI) | **public**, current, **the newest public one** | 1:21 | 2026-12-06 15:20 | round 21's kept clip files, the ones x6InOLb7cOE plays (not a video copy) |  |
| highlight | [`vertical_lab_highlight_2026-12-06.mp4`](highlight/2026-12-06/vertical_lab_highlight_2026-12-06.mp4) | [ka0Jadq1s9I](https://www.youtube.com/watch?v=ka0Jadq1s9I) | **public**, current, **the newest public one** | 3:44 | 2026-12-06 15:20 | round 21's kept clip files, the ones x6InOLb7cOE plays (not a video copy) |  |
| overview | [`vertical_lab_overview_2026-12-02.mp4`](highlight/2026-12-02-overview/vertical_lab_overview_2026-12-02.mp4) | [RR4JHfYZnk0](https://www.youtube.com/watch?v=RR4JHfYZnk0) | unlisted | 1:21 | 2026-12-02 23:29 | round 19's long-form (IGm5YZ55c0I) | [hhlSLno8VHI](https://www.youtube.com/watch?v=hhlSLno8VHI) |
| highlight | [`vertical_lab_highlight_2026-12-01.mp4`](highlight/2026-12-01/vertical_lab_highlight_2026-12-01.mp4) | [q08kX-WFmWQ](https://www.youtube.com/watch?v=q08kX-WFmWQ) | unlisted | 3:46 | 2026-12-01 18:08 | round 18's long-form (ivSOQAFFWHM) and the twin's round-5 preview (Ty6njW-GF74) | [ka0Jadq1s9I](https://www.youtube.com/watch?v=ka0Jadq1s9I) |
| overview | [`vertical_lab_overview_2026-11-30.mp4`](highlight/2026-11-30-overview/vertical_lab_overview_2026-11-30.mp4) | [Wv_pjhXhscs](https://www.youtube.com/watch?v=Wv_pjhXhscs) | unlisted | 1:14 | 2026-11-30 15:28 | round 16's long-form (YWbplBXPC84) | [RR4JHfYZnk0](https://www.youtube.com/watch?v=RR4JHfYZnk0) |
| overview | an earlier cut of `vertical_lab_overview_2026-11-30.mp4`, not in the repo | [-TYKu-9WcVo](https://www.youtube.com/watch?v=-TYKu-9WcVo) | unlisted | 1:14 | 2026-11-30 14:14 | round 16's long-form (YWbplBXPC84) | [Wv_pjhXhscs](https://www.youtube.com/watch?v=Wv_pjhXhscs) |
| highlight | [`vertical_lab_highlight_2026-11-28.mp4`](highlight/2026-11-28/vertical_lab_highlight_2026-11-28.mp4) | [b3kamYpyCpo](https://www.youtube.com/watch?v=b3kamYpyCpo) | unlisted | 3:38 | 2026-11-28 08:40 | round 16's long-form (YWbplBXPC84) and the twin's round-5 preview (Ty6njW-GF74) | [q08kX-WFmWQ](https://www.youtube.com/watch?v=q08kX-WFmWQ) |
| highlight | [`vertical_lab_highlight_r15.mp4`](highlight/vertical_lab_highlight_r15.mp4) | [lnpVq8JvnJM](https://www.youtube.com/watch?v=lnpVq8JvnJM) | unlisted | 2:42 | 2026-11-25 23:35 | round 15's long-form (79FL6mTFSsI) | [b3kamYpyCpo](https://www.youtube.com/watch?v=b3kamYpyCpo) |
| highlight | an earlier cut of `vertical_lab_highlight_r15.mp4`, not in the repo | [Br2IlDjcysY](https://www.youtube.com/watch?v=Br2IlDjcysY) | unlisted | 2:49 | 2026-11-25 22:22 | round 15's long-form (79FL6mTFSsI) | [lnpVq8JvnJM](https://www.youtube.com/watch?v=lnpVq8JvnJM) |

## Round 21's renders

These files are not in the repo (`out/r21/` and `out/r21v4/` are git-ignored). Each is kept in the lab's private Hugging Face dataset `byu-vcl/vertical-lab-renders`, at its `hf` path in `youtube.json`, with its sha256. Each run has its own manifest and fetcher: V2's clips' JSON (`out/clean/<path>.json`, written by `r21v2_publish.py`), V3's `out/r21v3.json` (`python3 r21_keep.py fetch`) and V4's `out/r21v4.json` (`python3 keep_r21.py get v4 <file>`). Each upload is listed once. "Replaces" is the earlier upload of the same clip that it supersedes, and "replaced by" is the later upload that supersedes it.

| File | Run | Video | Status | Length | Uploaded (UTC) | Replaces | Replaced by |
|---|---|---|---|---|---|---|---|
| `r21/instruments/packaging.mp4` | V3 | [ztBlju2mJpU](https://www.youtube.com/watch?v=ztBlju2mJpU) | unlisted | 0:29 | 2026-12-05 22:25 | [mgmnR3Lg8Ss](https://www.youtube.com/watch?v=mgmnR3Lg8Ss) |  |
| `r21/instruments/ot2_corrosion_prep.mp4` | V2 | [-Yu1D7RzNJc](https://www.youtube.com/watch?v=-Yu1D7RzNJc) | unlisted | 0:26 | 2026-12-05 22:26 |  |  |
| `r21/vlm_coupling.mp4` | V3 | [wu6JNEw7YWo](https://www.youtube.com/watch?v=wu6JNEw7YWo) | unlisted | 1:16 | 2026-12-05 22:27 |  |  |
| `r21/instruments/powder_store_feed.mp4` | V3 | [zH-lJ6co4hY](https://www.youtube.com/watch?v=zH-lJ6co4hY) | unlisted | 0:22 | 2026-12-05 22:27 |  |  |
| `r21/instruments/powder_store_lots.mp4` | V3 | [n40uxQRM8ug](https://www.youtube.com/watch?v=n40uxQRM8ug) | unlisted | 0:22 | 2026-12-05 22:27 |  |  |
| `r21/instruments/storage.mp4` | V3 | [7r4au7dfxzM](https://www.youtube.com/watch?v=7r4au7dfxzM) | unlisted | 0:31 | 2026-12-05 22:27 |  |  |
| `r21/instruments/glovebox_tray.mp4` | V3 | [ff7-2FWJKPg](https://www.youtube.com/watch?v=ff7-2FWJKPg) | unlisted | 0:31 | 2026-12-05 22:27 |  |  |
| `r21/instruments/ded.mp4` | V3 | [4tIAfPqzqpo](https://www.youtube.com/watch?v=4tIAfPqzqpo) | unlisted | 0:24 | 2026-12-05 22:27 | [QUKYkG9aHN4](https://www.youtube.com/watch?v=QUKYkG9aHN4) |  |
| `r21/instruments/fumehood.mp4` | V3 | [WLfUaB4aTIw](https://www.youtube.com/watch?v=WLfUaB4aTIw) | unlisted | 0:17 | 2026-12-05 22:27 |  |  |
| `r21/instruments/fumehood_tray.mp4` | V3 | [_KOJ-tOk5Pg](https://www.youtube.com/watch?v=_KOJ-tOk5Pg) | unlisted | 0:14 | 2026-12-05 22:27 |  |  |
| `r21/instruments/hip.mp4` | V3 | [B6kebX7Tqco](https://www.youtube.com/watch?v=B6kebX7Tqco) | unlisted | 0:18 | 2026-12-05 22:28 | [KAL58L6OMJU](https://www.youtube.com/watch?v=KAL58L6OMJU) |  |
| `r21/instruments/tensile_h.mp4` | V3 | [cwucTL63a9w](https://www.youtube.com/watch?v=cwucTL63a9w) | unlisted | 0:17 | 2026-12-05 22:28 |  |  |
| `r21/instruments/glovebox.mp4` | V3 | [PuKmThS93PA](https://www.youtube.com/watch?v=PuKmThS93PA) | unlisted | 0:10 | 2026-12-05 22:28 | [zAk4NXNJ45U](https://www.youtube.com/watch?v=zAk4NXNJ45U) |  |
| `r21/instruments/stream_cam.mp4` | V3 | [EDnve1xio7k](https://www.youtube.com/watch?v=EDnve1xio7k) | unlisted | 0:20 | 2026-12-05 22:35 | [Kt4l8KxMPhI](https://www.youtube.com/watch?v=Kt4l8KxMPhI) |  |
| `r21/fabrication/metalone.mp4` | V3 | [QMJ6oSsDEvw](https://www.youtube.com/watch?v=QMJ6oSsDEvw) | unlisted | 0:22 | 2026-12-05 22:35 | [Axw_rl1BmaM](https://www.youtube.com/watch?v=Axw_rl1BmaM) |  |
| `r21/fabrication/snowpod.mp4` | V3 | [R_86jsbzF6c](https://www.youtube.com/watch?v=R_86jsbzF6c) | unlisted | 0:22 | 2026-12-05 22:35 | [aj-lJrPx8AU](https://www.youtube.com/watch?v=aj-lJrPx8AU) |  |
| `r21/fabrication/mprint.mp4` | V3 | [TAwueO3Ax_g](https://www.youtube.com/watch?v=TAwueO3Ax_g) | unlisted | 0:31 | 2026-12-05 22:35 | [A8v0xCkkITQ](https://www.youtube.com/watch?v=A8v0xCkkITQ) |  |
| `r21/fabrication/meltio_m450.mp4` | V3 | [ZWShBacdtPE](https://www.youtube.com/watch?v=ZWShBacdtPE) | unlisted | 0:19 | 2026-12-05 22:35 | [0Vyq16t4N4I](https://www.youtube.com/watch?v=0Vyq16t4N4I) |  |
| `r21/fabrication/form4.mp4` | V3 | [4Nu3FFJAnVo](https://www.youtube.com/watch?v=4Nu3FFJAnVo) | unlisted | 0:12 | 2026-12-05 22:35 | [CUbPUI80hUw](https://www.youtube.com/watch?v=CUbPUI80hUw) |  |
| `r21/fabrication/form_wash.mp4` | V3 | [we3e6bkm1aA](https://www.youtube.com/watch?v=we3e6bkm1aA) | unlisted | 0:12 | 2026-12-05 22:35 | [YxCa5PSPo70](https://www.youtube.com/watch?v=YxCa5PSPo70) |  |
| `r21/fabrication/form_cure.mp4` | V3 | [v8owLhi6-Rc](https://www.youtube.com/watch?v=v8owLhi6-Rc) | unlisted | 0:10 | 2026-12-05 22:35 | [2onKGbvpitg](https://www.youtube.com/watch?v=2onKGbvpitg) |  |
| `r21/fabrication/stencil.mp4` | V3 | [fyQ8RiVdx-0](https://www.youtube.com/watch?v=fyQ8RiVdx-0) | unlisted | 0:12 | 2026-12-05 22:35 | [f3IpbzgKxV8](https://www.youtube.com/watch?v=f3IpbzgKxV8) |  |
| `r21/fabrication/lumenpnp.mp4` | V3 | [A-N5RR04kdc](https://www.youtube.com/watch?v=A-N5RR04kdc) | unlisted | 0:41 | 2026-12-05 22:35 | [C18_6trh74o](https://www.youtube.com/watch?v=C18_6trh74o) |  |
| `r21/fabrication_tour.mp4` | V3 | [QKVGWFc8L3o](https://www.youtube.com/watch?v=QKVGWFc8L3o) | unlisted | 3:01 | 2026-12-05 22:35 | [8ecMvddUhmw](https://www.youtube.com/watch?v=8ecMvddUhmw) |  |
| `r21/safety.mp4` | V3 | [TOi_Ggtxcrg](https://www.youtube.com/watch?v=TOi_Ggtxcrg) | unlisted | 0:55 | 2026-12-05 22:35 |  |  |
| `r21/dag/route_dag_ch1.mp4` | V3 | [7OnsMz56Aks](https://www.youtube.com/watch?v=7OnsMz56Aks) | unlisted | 0:14 | 2026-12-05 22:35 |  |  |
| `r21/dag/route_dag_ch2.mp4` | V3 | [ZHc9z9qSHNA](https://www.youtube.com/watch?v=ZHc9z9qSHNA) | unlisted | 0:07 | 2026-12-05 22:35 |  |  |
| `r21/dag/route_dag_ch3.mp4` | V3 | [C51cM7YlIKk](https://www.youtube.com/watch?v=C51cM7YlIKk) | unlisted | 0:07 | 2026-12-05 22:35 |  |  |
| `r21/dag/route_dag_ch4.mp4` | V3 | [ycckbU619ao](https://www.youtube.com/watch?v=ycckbU619ao) | unlisted | 0:07 | 2026-12-05 22:35 |  |  |
| `r21/dag/route_dag_ch5.mp4` | V3 | [-0L2Y6fngso](https://www.youtube.com/watch?v=-0L2Y6fngso) | unlisted | 0:07 | 2026-12-05 22:35 |  |  |
| `r21/dag/route_dag_ch6.mp4` | V3 | [vgfS3ISE7m8](https://www.youtube.com/watch?v=vgfS3ISE7m8) | unlisted | 0:07 | 2026-12-05 22:35 |  |  |
| `r21/dag/route_dag_ch7.mp4` | V3 | [Ez2N03Dodio](https://www.youtube.com/watch?v=Ez2N03Dodio) | unlisted | 0:07 | 2026-12-05 22:35 |  |  |
| `r21/instruments/cubxl_corrosion.mp4` | V2 | [E7Ap22k2g0A](https://www.youtube.com/watch?v=E7Ap22k2g0A) | unlisted | 1:42 | 2026-12-05 22:37 | [5EjJjsct7BI](https://www.youtube.com/watch?v=5EjJjsct7BI) |  |
| `r21/safety_batch_r21_props.mp4` | V3 | [R89AvyzpXHw](https://www.youtube.com/watch?v=R89AvyzpXHw) | unlisted | 0:39 | 2026-12-05 22:50 |  |  |
| `r21/icpms.mp4` | V2 | [plQ4Otim7XE](https://www.youtube.com/watch?v=plQ4Otim7XE) | unlisted |  | 2026-12-05 23:24 |  | [Es23IkHoa7Q](https://www.youtube.com/watch?v=Es23IkHoa7Q) |
| `r21/icpms.mp4` | V2 | [Es23IkHoa7Q](https://www.youtube.com/watch?v=Es23IkHoa7Q) | unlisted |  | 2026-12-05 23:39 | [plQ4Otim7XE](https://www.youtube.com/watch?v=plQ4Otim7XE) | [60EEvdaVir4](https://www.youtube.com/watch?v=60EEvdaVir4) |
| `r21/scaleup.mp4` | V2 | [HE3rKBqXDlU](https://www.youtube.com/watch?v=HE3rKBqXDlU) | unlisted | 2:00 | 2026-12-06 00:01 |  | [UHO9Vx1rgeg](https://www.youtube.com/watch?v=UHO9Vx1rgeg) |
| `r21v4/machining_route.mp4` | V4 | [VskChD1ObQU](https://www.youtube.com/watch?v=VskChD1ObQU) | unlisted | 1:04 | 2026-12-06 00:44 |  | [nEEeoOs6UJ8](https://www.youtube.com/watch?v=nEEeoOs6UJ8) |
| `r21/icpms.mp4` | V2 | [60EEvdaVir4](https://www.youtube.com/watch?v=60EEvdaVir4) | unlisted | 1:56 | 2026-12-06 01:41 | [Es23IkHoa7Q](https://www.youtube.com/watch?v=Es23IkHoa7Q) | [dwLQOLSrB6E](https://www.youtube.com/watch?v=dwLQOLSrB6E) |
| `r21v4/v4_checks.mp4` | V4 | [GeMdjoeXbp8](https://www.youtube.com/watch?v=GeMdjoeXbp8) | unlisted | 2:16 | 2026-12-06 02:34 |  |  |
| `r21/safety_batch.mp4` | M1 | [UQpwsU-9_V8](https://www.youtube.com/watch?v=UQpwsU-9_V8) | unlisted | 1:52 | 2026-12-06 08:37 |  | [K8-an125CDk](https://www.youtube.com/watch?v=K8-an125CDk) |
| `r21/vlm_services.mp4` | M2 | [Dy4gnbROkX8](https://www.youtube.com/watch?v=Dy4gnbROkX8) | unlisted | 0:38 | 2026-12-06 08:39 | [nn0HSinPe3E](https://www.youtube.com/watch?v=nn0HSinPe3E) |  |
| `r21/vlm_hookups.mp4` | M2 | [Mjn2PcUXLKo](https://www.youtube.com/watch?v=Mjn2PcUXLKo) | unlisted | 0:40 | 2026-12-06 08:40 |  |  |
| `r21/setup_lab.mp4` | M2 | [I4DqJPvAMGA](https://www.youtube.com/watch?v=I4DqJPvAMGA) | unlisted | 2:18 | 2026-12-06 09:10 | [t7svXAHr5Lo](https://www.youtube.com/watch?v=t7svXAHr5Lo) |  |
| `r21/vlm_workflow.mp4` | M2 | [uIw0oG9Yg4w](https://www.youtube.com/watch?v=uIw0oG9Yg4w) | unlisted | 1:48 | 2026-12-06 09:17 | [255o9IVEOEs](https://www.youtube.com/watch?v=255o9IVEOEs) |  |
| `r21/alloy_workflow.mp4` | M1 | [dE0QzV0Ajc8](https://www.youtube.com/watch?v=dE0QzV0Ajc8) | unlisted | 7:01 | 2026-12-06 09:17 | [vl7qz8VY3ig](https://www.youtube.com/watch?v=vl7qz8VY3ig) |  |
| `r21/alloy_charge.mp4` | M1 | [X0AB901iPkg](https://www.youtube.com/watch?v=X0AB901iPkg) | unlisted | 5:21 | 2026-12-06 09:28 | [fqSIWLsmMHk](https://www.youtube.com/watch?v=fqSIWLsmMHk) |  |
| `r21/upkeep_clip.mp4` | M2 | [FPCo0ZeeoQM](https://www.youtube.com/watch?v=FPCo0ZeeoQM) | unlisted | 2:06 | 2026-12-06 09:33 |  |  |
| `r21/base_cameras_vlm.mp4` | M2 | [20CTNPXntMc](https://www.youtube.com/watch?v=20CTNPXntMc) | unlisted | 0:25 | 2026-12-06 09:40 |  |  |
| `r21/vlm_cabling.mp4` | M2 | [ry2y-uPqE-w](https://www.youtube.com/watch?v=ry2y-uPqE-w) | unlisted | 0:35 | 2026-12-06 09:41 | [_wtloR5FxIo](https://www.youtube.com/watch?v=_wtloR5FxIo) |  |
| `r21/bay_camera.mp4` | M2 | [SlC4PjDTct0](https://www.youtube.com/watch?v=SlC4PjDTct0) | unlisted | 0:33 | 2026-12-06 09:45 | [QOtSLMDGElA](https://www.youtube.com/watch?v=QOtSLMDGElA) |  |
| `r21/alloy_prep.mp4` | M1 | [4HGfKHme_JM](https://www.youtube.com/watch?v=4HGfKHme_JM) | unlisted | 4:42 | 2026-12-06 09:50 |  |  |
| `r21/atom_cameras.mp4` | M2 | [fdwR2OgieRs](https://www.youtube.com/watch?v=fdwR2OgieRs) | unlisted | 1:45 | 2026-12-06 09:55 |  |  |
| `r21/alloy_characterize.mp4` | M1 | [PB2y5Ll9xZI](https://www.youtube.com/watch?v=PB2y5Ll9xZI) | unlisted | 4:07 | 2026-12-06 10:01 | [dmuv60qyJic](https://www.youtube.com/watch?v=dmuv60qyJic) |  |
| `r21/atom_vacuum.mp4` | M2 | [AIwBv4Kyq-c](https://www.youtube.com/watch?v=AIwBv4Kyq-c) | unlisted | 2:29 | 2026-12-06 10:05 |  |  |
| `r21/alloy_print.mp4` | M1 | [r5jcW4IxdwA](https://www.youtube.com/watch?v=r5jcW4IxdwA) | unlisted | 4:28 | 2026-12-06 10:12 | [LXwrkyH__Ng](https://www.youtube.com/watch?v=LXwrkyH__Ng) |  |
| `r21/atom_plate.mp4` | M2 | [bg8u_TNUbo4](https://www.youtube.com/watch?v=bg8u_TNUbo4) | unlisted | 2:32 | 2026-12-06 10:13 |  |  |
| `r21/atom_crucible_out.mp4` | M2 | [Cp-8TarX0oQ](https://www.youtube.com/watch?v=Cp-8TarX0oQ) | unlisted | 1:53 | 2026-12-06 10:20 |  |  |
| `r21/timelapse.mp4` | M2 | [z7xUmHLugHA](https://www.youtube.com/watch?v=z7xUmHLugHA) | unlisted | 1:28 | 2026-12-06 10:25 |  |  |
| `r21/alloy_powder.mp4` | M1 | [rta-NX0PJ1o](https://www.youtube.com/watch?v=rta-NX0PJ1o) | unlisted | 3:35 | 2026-12-06 10:26 |  |  |
| `r21/atom_crucible_in.mp4` | M2 | [DmaV5l0zZMA](https://www.youtube.com/watch?v=DmaV5l0zZMA) | unlisted | 2:28 | 2026-12-06 10:28 |  |  |
| `r21/atom_bn.mp4` | M2 | [QyUM4MB69tw](https://www.youtube.com/watch?v=QyUM4MB69tw) | unlisted | 2:35 | 2026-12-06 10:32 |  |  |
| `r21/machining_cell.mp4` | M2 | [sgwlCdliO3U](https://www.youtube.com/watch?v=sgwlCdliO3U) | unlisted | 2:36 | 2026-12-06 10:35 |  |  |
| `r21/waste_clip.mp4` | M1 | [5l5NTGN4vRI](https://www.youtube.com/watch?v=5l5NTGN4vRI) | unlisted | 1:57 | 2026-12-06 10:35 |  |  |
| `r21/atom_latch.mp4` | M2 | [QmXzucWW1hg](https://www.youtube.com/watch?v=QmXzucWW1hg) | unlisted | 1:33 | 2026-12-06 10:37 |  |  |
| `r21/alloy_atomize.mp4` | M1 | [G-KyeawVPgg](https://www.youtube.com/watch?v=G-KyeawVPgg) | unlisted | 5:05 | 2026-12-06 10:38 | [1yb9NnB0yMo](https://www.youtube.com/watch?v=1yb9NnB0yMo) |  |
| `r21/atom_container.mp4` | M2 | [qpX7egB_iPw](https://www.youtube.com/watch?v=qpX7egB_iPw) | unlisted | 1:02 | 2026-12-06 10:38 |  | [RFvjUSDNbbk](https://www.youtube.com/watch?v=RFvjUSDNbbk) |
| `r21/base_cameras_atomizer.mp4` | M2 | [vwKEQFPcqsk](https://www.youtube.com/watch?v=vwKEQFPcqsk) | unlisted | 0:21 | 2026-12-06 10:38 |  |  |
| `r21/base_cameras.mp4` | M2 | [HxonxsuIvO0](https://www.youtube.com/watch?v=HxonxsuIvO0) | unlisted | 0:46 | 2026-12-06 10:38 |  |  |
| `r21/floor_clean_people.mp4` | M1 | [UKCK9EgMVKg](https://www.youtube.com/watch?v=UKCK9EgMVKg) | unlisted | 0:33 | 2026-12-06 10:41 |  |  |
| `r21/machining_route.mp4` | M1 | [nEEeoOs6UJ8](https://www.youtube.com/watch?v=nEEeoOs6UJ8) | unlisted | 1:04 | 2026-12-06 10:44 | [VskChD1ObQU](https://www.youtube.com/watch?v=VskChD1ObQU) | [54MON9RMxmA](https://www.youtube.com/watch?v=54MON9RMxmA) |
| `r21/scaleup.mp4` | M2 | [UHO9Vx1rgeg](https://www.youtube.com/watch?v=UHO9Vx1rgeg) | unlisted | 2:00 | 2026-12-06 10:46 | [HE3rKBqXDlU](https://www.youtube.com/watch?v=HE3rKBqXDlU) |  |
| `r21/icpms.mp4` | M2 | [dwLQOLSrB6E](https://www.youtube.com/watch?v=dwLQOLSrB6E) | unlisted | 1:56 | 2026-12-06 10:51 | [60EEvdaVir4](https://www.youtube.com/watch?v=60EEvdaVir4) |  |
| `r21/safety_batch.mp4` | V5 | [K8-an125CDk](https://www.youtube.com/watch?v=K8-an125CDk) | unlisted | 1:53 | 2026-12-06 13:49 | [UQpwsU-9_V8](https://www.youtube.com/watch?v=UQpwsU-9_V8) |  |
| `r21/machining_route.mp4` | V9 | [54MON9RMxmA](https://www.youtube.com/watch?v=54MON9RMxmA) | unlisted | 1:04 | 2026-12-09 05:00 | [nEEeoOs6UJ8](https://www.youtube.com/watch?v=nEEeoOs6UJ8) |  |

## Vertical-lab videos that no file on this branch stands behind

| Video | Status | Length | Uploaded (UTC) | Where it was made |
|---|---|---|---|---|
| [-dwLhk5w7_0](https://www.youtube.com/watch?v=-dwLhk5w7_0) Fixed Shelves, Moving Robots: A Vertical Lab Concept | **public** | 3:24 | 2026-12-05 03:39 | issue 505, branch claude/issue-505-20261205-0205 (fixed-shelf-lab/); no pull request |
| [d2KUxwjWkuE](https://www.youtube.com/watch?v=d2KUxwjWkuE) From grams to production: scaling up a new alloy, with equipment costs new and used | **public** | 8:32 | 2026-12-03 05:34 | made on digital-alloy-lab PR 321 |
| [jTdoFmL5oy8](https://www.youtube.com/watch?v=jTdoFmL5oy8) The vertical lab, scaled to a $200M facility (3-D render, draft for Higgsfield) | unlisted | 2:00 | 2026-11-24 07:22 | the large-facility draft render; not on this branch |
| [rYAapCN5nIE](https://www.youtube.com/watch?v=rYAapCN5nIE) Vertical cloud lab: trays D-F and the alloy line along a backup rail (3-D animation) | unlisted | 1:10 | 2026-11-04 07:34 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the line scene with tray D's OpenFlexure array. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |
| [CuI7t6pSOS8](https://www.youtube.com/watch?v=CuI7t6pSOS8) Vertical cloud lab: Bambu Lab A1 mini printing a part (3-D animation) | unlisted | 0:17 | 2026-11-04 07:26 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the A1 mini in cutaway. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |
| [9X6Q8AGsfoY](https://www.youtube.com/watch?v=9X6Q8AGsfoY) Vertical cloud lab: the CubXL's pipette over its vial rack, the vials in half section | unlisted | 0:26 | 2026-11-04 07:26 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the CubXL's liquid handling in cutaway. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |
| [r-ymcfZ-EAQ](https://www.youtube.com/watch?v=r-ymcfZ-EAQ) Vertical cloud lab: Bambu Lab H2D printing a part, the enclosure see-through (3-D animation) | unlisted | 0:19 | 2026-11-04 07:26 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the H2D in cutaway. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |
| [iwYZM4PX32Y](https://www.youtube.com/watch?v=iwYZM4PX32Y) Vertical cloud lab: Opentrons OT-2, the gantry and pipette over the deck, the panels see-through | unlisted | 0:25 | 2026-11-04 07:47 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the OT-2 in cutaway, first upload. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |
| [3BqVNi7t5DQ](https://www.youtube.com/watch?v=3BqVNi7t5DQ) Vertical cloud lab: the multi-doser (chain carousel v2) dosing a powder, the vial in half section | unlisted | 0:23 | 2026-11-04 07:52 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the multi-doser (chain carousel v2) in cutaway. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |
| [ki0yLSfdTIk](https://www.youtube.com/watch?v=ki0yLSfdTIk) Vertical cloud lab: OT-2, H2D, A1 mini, CubXL and multi-doser at work, the insides showing | unlisted | 1:48 | 2026-11-04 07:53 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the five cutaways joined, first upload. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |
| [1n3WRGPHOr8](https://www.youtube.com/watch?v=1n3WRGPHOr8) Vertical cloud lab: Opentrons OT-2, the gantry and pipette over the deck, the panels see-through | unlisted | 0:25 | 2026-11-04 08:01 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the OT-2 in cutaway. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |
| [7eXydqM6OAk](https://www.youtube.com/watch?v=7eXydqM6OAk) Vertical cloud lab: OT-2, H2D, A1 mini, CubXL and multi-doser at work, the insides showing | unlisted | 1:48 | 2026-11-04 08:01 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the five cutaways joined. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |
| [pLrpXrrSmAs](https://www.youtube.com/watch?v=pLrpXrrSmAs) Vertical cloud lab, set up from scratch: VLM, floor machines, arms, every tray loaded | unlisted | 2:23 | 2026-11-04 08:14 | PR 320's branch (claude/issue-303-r5-cutaways at 23e6c90), never merged: the set-up movie with trays G-I in one Shuttle. Round 7's two Shuttles and tray A's corrosion station replaced its scenes |

## Every MP4 under `out/mp4/` and its video

Each was uploaded unlisted. "Video" is the upload made from the file as it is now (the same sha256); "not uploaded" means the file was rendered again after its last upload, which is then under "Earlier uploads", or was never uploaded on its own. Clips were uploaded one by one on 5 days, the last on 2026-12-24; a clip drawn again since its upload is on YouTube only inside the long-form.

| File | Length | Video | Earlier uploads |
|---|---|---|---|
| [`alloy_atomize.mp4`](mp4/alloy_atomize.mp4) | 5:04 | not uploaded | [znw55hE_dGs](https://www.youtube.com/watch?v=znw55hE_dGs), [MF72IHuFzm4](https://www.youtube.com/watch?v=MF72IHuFzm4), [1yb9NnB0yMo](https://www.youtube.com/watch?v=1yb9NnB0yMo) |
| [`alloy_characterize.mp4`](mp4/alloy_characterize.mp4) | 4:16 | not uploaded | [dmuv60qyJic](https://www.youtube.com/watch?v=dmuv60qyJic) |
| [`alloy_charge.mp4`](mp4/alloy_charge.mp4) | 5:10 | not uploaded | [1Hnt4v2J_mI](https://www.youtube.com/watch?v=1Hnt4v2J_mI), [fqSIWLsmMHk](https://www.youtube.com/watch?v=fqSIWLsmMHk) |
| [`alloy_charge_vacuum.mp4`](mp4/alloy_charge_vacuum.mp4) | 3:38 | [UjGb47I3fy0](https://www.youtube.com/watch?v=UjGb47I3fy0) |  |
| [`alloy_powder.mp4`](mp4/alloy_powder.mp4) | 3:38 | not uploaded |  |
| [`alloy_prep.mp4`](mp4/alloy_prep.mp4) | 5:02 | not uploaded |  |
| [`alloy_print.mp4`](mp4/alloy_print.mp4) | 4:31 | not uploaded | [rm_XR5-2F5g](https://www.youtube.com/watch?v=rm_XR5-2F5g), [LXwrkyH__Ng](https://www.youtube.com/watch?v=LXwrkyH__Ng) |
| [`alloy_route.mp4`](mp4/alloy_route.mp4) | 17:18 | not uploaded | [9qnGCtPwCTM](https://www.youtube.com/watch?v=9qnGCtPwCTM), [GE33p9N0x7c](https://www.youtube.com/watch?v=GE33p9N0x7c), [BqvjTnnDs9U](https://www.youtube.com/watch?v=BqvjTnnDs9U) |
| [`alloy_workflow.mp4`](mp4/alloy_workflow.mp4) | 6:52 | not uploaded | [YVdpGTLvxhI](https://www.youtube.com/watch?v=YVdpGTLvxhI), [T16hQ4M-IkU](https://www.youtube.com/watch?v=T16hQ4M-IkU), [vl7qz8VY3ig](https://www.youtube.com/watch?v=vl7qz8VY3ig) |
| [`atom_bn.mp4`](mp4/atom_bn.mp4) | 2:34 | not uploaded |  |
| [`atom_cameras.mp4`](mp4/atom_cameras.mp4) | 1:45 | not uploaded |  |
| [`atom_container.mp4`](mp4/atom_container.mp4) | 1:40 | [RFvjUSDNbbk](https://www.youtube.com/watch?v=RFvjUSDNbbk) |  |
| [`atom_crucible_in.mp4`](mp4/atom_crucible_in.mp4) | 2:27 | not uploaded |  |
| [`atom_crucible_out.mp4`](mp4/atom_crucible_out.mp4) | 1:53 | not uploaded |  |
| [`atom_latch.mp4`](mp4/atom_latch.mp4) | 1:33 | not uploaded |  |
| [`atom_plate.mp4`](mp4/atom_plate.mp4) | 2:31 | not uploaded |  |
| [`atom_reel.mp4`](mp4/atom_reel.mp4) | 16:31 | [60cEq9odW8s](https://www.youtube.com/watch?v=60cEq9odW8s) |  |
| [`atom_vacuum.mp4`](mp4/atom_vacuum.mp4) | 2:29 | not uploaded |  |
| [`base_cameras.mp4`](mp4/base_cameras.mp4) | 0:45 | not uploaded |  |
| [`bay_camera.mp4`](mp4/bay_camera.mp4) | 0:33 | not uploaded | [QOtSLMDGElA](https://www.youtube.com/watch?v=QOtSLMDGElA) |
| [`dag/route_dag_ch1.mp4`](mp4/dag/route_dag_ch1.mp4) | 0:13 | not uploaded |  |
| [`dag/route_dag_ch2.mp4`](mp4/dag/route_dag_ch2.mp4) | 0:06 | not uploaded |  |
| [`dag/route_dag_ch3.mp4`](mp4/dag/route_dag_ch3.mp4) | 0:06 | not uploaded |  |
| [`dag/route_dag_ch4.mp4`](mp4/dag/route_dag_ch4.mp4) | 0:06 | not uploaded |  |
| [`dag/route_dag_ch5.mp4`](mp4/dag/route_dag_ch5.mp4) | 0:06 | not uploaded |  |
| [`dag/route_dag_ch6.mp4`](mp4/dag/route_dag_ch6.mp4) | 0:06 | not uploaded |  |
| [`dag/route_dag_ch7.mp4`](mp4/dag/route_dag_ch7.mp4) | 0:06 | not uploaded |  |
| [`ext/doser_drop_v10.mp4`](mp4/ext/doser_drop_v10.mp4) | 0:08 | not uploaded |  |
| [`ext/doser_overview_v10.mp4`](mp4/ext/doser_overview_v10.mp4) | 0:17 | not uploaded |  |
| [`fabrication/form4.mp4`](mp4/fabrication/form4.mp4) | 0:12 | [CUbPUI80hUw](https://www.youtube.com/watch?v=CUbPUI80hUw) | [OhYFK00uplo](https://www.youtube.com/watch?v=OhYFK00uplo) |
| [`fabrication/form_cure.mp4`](mp4/fabrication/form_cure.mp4) | 0:09 | [2onKGbvpitg](https://www.youtube.com/watch?v=2onKGbvpitg) |  |
| [`fabrication/form_wash.mp4`](mp4/fabrication/form_wash.mp4) | 0:12 | [YxCa5PSPo70](https://www.youtube.com/watch?v=YxCa5PSPo70) |  |
| [`fabrication/lumenpnp.mp4`](mp4/fabrication/lumenpnp.mp4) | 0:42 | [C18_6trh74o](https://www.youtube.com/watch?v=C18_6trh74o) | [Pf_Uc7hMPjY](https://www.youtube.com/watch?v=Pf_Uc7hMPjY) |
| [`fabrication/meltio_m450.mp4`](mp4/fabrication/meltio_m450.mp4) | 0:19 | [0Vyq16t4N4I](https://www.youtube.com/watch?v=0Vyq16t4N4I) | [xcBxyj5-52U](https://www.youtube.com/watch?v=xcBxyj5-52U) |
| [`fabrication/metalone.mp4`](mp4/fabrication/metalone.mp4) | 0:22 | [Axw_rl1BmaM](https://www.youtube.com/watch?v=Axw_rl1BmaM) |  |
| [`fabrication/mprint.mp4`](mp4/fabrication/mprint.mp4) | 0:31 | [A8v0xCkkITQ](https://www.youtube.com/watch?v=A8v0xCkkITQ) |  |
| [`fabrication/snowpod.mp4`](mp4/fabrication/snowpod.mp4) | 0:22 | [aj-lJrPx8AU](https://www.youtube.com/watch?v=aj-lJrPx8AU) |  |
| [`fabrication/stencil.mp4`](mp4/fabrication/stencil.mp4) | 0:12 | [f3IpbzgKxV8](https://www.youtube.com/watch?v=f3IpbzgKxV8) |  |
| [`fabrication_tour.mp4`](mp4/fabrication_tour.mp4) | 3:04 | [8ecMvddUhmw](https://www.youtube.com/watch?v=8ecMvddUhmw) | [HYN9dYyRkrQ](https://www.youtube.com/watch?v=HYN9dYyRkrQ), [45-L9BnfBMw](https://www.youtube.com/watch?v=45-L9BnfBMw) |
| [`floor_clean_people.mp4`](mp4/floor_clean_people.mp4) | 0:33 | not uploaded |  |
| [`floor_cleaning_clip.mp4`](mp4/floor_cleaning_clip.mp4) | 0:19 | not uploaded |  |
| [`floor_day.mp4`](mp4/floor_day.mp4) | 0:59 | not uploaded |  |
| [`floor_pass.mp4`](mp4/floor_pass.mp4) | 1:30 | not uploaded |  |
| [`icpms.mp4`](mp4/icpms.mp4) | 1:39 | not uploaded |  |
| [`instruments/cnc.mp4`](mp4/instruments/cnc.mp4) | 0:18 | not uploaded |  |
| [`instruments/cubxl_corrosion.mp4`](mp4/instruments/cubxl_corrosion.mp4) | 1:41 | not uploaded | [nUf68Kl3kdk](https://www.youtube.com/watch?v=nUf68Kl3kdk), [5EjJjsct7BI](https://www.youtube.com/watch?v=5EjJjsct7BI) |
| [`instruments/ded.mp4`](mp4/instruments/ded.mp4) | 0:24 | [QUKYkG9aHN4](https://www.youtube.com/watch?v=QUKYkG9aHN4) |  |
| [`instruments/fumehood.mp4`](mp4/instruments/fumehood.mp4) | 0:17 | not uploaded |  |
| [`instruments/fumehood_tray.mp4`](mp4/instruments/fumehood_tray.mp4) | 0:14 | not uploaded |  |
| [`instruments/furnace.mp4`](mp4/instruments/furnace.mp4) | 0:09 | not uploaded | [V06Uw69U_bU](https://www.youtube.com/watch?v=V06Uw69U_bU) |
| [`instruments/glovebox.mp4`](mp4/instruments/glovebox.mp4) | 0:09 | [zAk4NXNJ45U](https://www.youtube.com/watch?v=zAk4NXNJ45U) |  |
| [`instruments/glovebox_tray.mp4`](mp4/instruments/glovebox_tray.mp4) | 0:31 | not uploaded |  |
| [`instruments/hardness.mp4`](mp4/instruments/hardness.mp4) | 0:28 | not uploaded |  |
| [`instruments/hip.mp4`](mp4/instruments/hip.mp4) | 0:17 | [KAL58L6OMJU](https://www.youtube.com/watch?v=KAL58L6OMJU) |  |
| [`instruments/instron_floor.mp4`](mp4/instruments/instron_floor.mp4) | 0:16 | not uploaded | [OX8_b1Hpqs0](https://www.youtube.com/watch?v=OX8_b1Hpqs0) |
| [`instruments/instron_small.mp4`](mp4/instruments/instron_small.mp4) | 0:06 | [Xzmos2I1T3A](https://www.youtube.com/watch?v=Xzmos2I1T3A) |  |
| [`instruments/mastersizer.mp4`](mp4/instruments/mastersizer.mp4) | 0:24 | not uploaded | [kIPYx_EcmO0](https://www.youtube.com/watch?v=kIPYx_EcmO0), [5TEHXEY8K4A](https://www.youtube.com/watch?v=5TEHXEY8K4A) |
| [`instruments/mount_press.mp4`](mp4/instruments/mount_press.mp4) | 0:29 | not uploaded |  |
| [`instruments/nanoindenter.mp4`](mp4/instruments/nanoindenter.mp4) | 0:19 | not uploaded | [fvlgIThKRlk](https://www.youtube.com/watch?v=fvlgIThKRlk) |
| [`instruments/openflexure_array.mp4`](mp4/instruments/openflexure_array.mp4) | 0:21 | [Pt-6KB7EFCE](https://www.youtube.com/watch?v=Pt-6KB7EFCE) |  |
| [`instruments/openflexure_delta.mp4`](mp4/instruments/openflexure_delta.mp4) | 0:09 | [m1Jw59_Kc5Y](https://www.youtube.com/watch?v=m1Jw59_Kc5Y) |  |
| [`instruments/openflexure_v7.mp4`](mp4/instruments/openflexure_v7.mp4) | 0:09 | [csGh3PBIAiU](https://www.youtube.com/watch?v=csGh3PBIAiU) |  |
| [`instruments/ot2_corrosion_prep.mp4`](mp4/instruments/ot2_corrosion_prep.mp4) | 0:59 | not uploaded |  |
| [`instruments/packaging.mp4`](mp4/instruments/packaging.mp4) | 0:28 | not uploaded | [0QerPu43hAI](https://www.youtube.com/watch?v=0QerPu43hAI), [mgmnR3Lg8Ss](https://www.youtube.com/watch?v=mgmnR3Lg8Ss) |
| [`instruments/pip.mp4`](mp4/instruments/pip.mp4) | 0:26 | not uploaded | [Mm4QjFgcFQY](https://www.youtube.com/watch?v=Mm4QjFgcFQY), [R0ONgKv-ee0](https://www.youtube.com/watch?v=R0ONgKv-ee0) |
| [`instruments/polisher.mp4`](mp4/instruments/polisher.mp4) | 0:31 | not uploaded | [IRkeCtzN1Yk](https://www.youtube.com/watch?v=IRkeCtzN1Yk), [-yMm6gaQ9k4](https://www.youtube.com/watch?v=-yMm6gaQ9k4) |
| [`instruments/powder_store_feed.mp4`](mp4/instruments/powder_store_feed.mp4) | 0:21 | not uploaded |  |
| [`instruments/powder_store_lots.mp4`](mp4/instruments/powder_store_lots.mp4) | 0:21 | not uploaded |  |
| [`instruments/quench_tank.mp4`](mp4/instruments/quench_tank.mp4) | 0:05 | not uploaded |  |
| [`instruments/rail.mp4`](mp4/instruments/rail.mp4) | 0:06 | [AJXGE7Fa0bw](https://www.youtube.com/watch?v=AJXGE7Fa0bw) |  |
| [`instruments/sem.mp4`](mp4/instruments/sem.mp4) | 0:13 | not uploaded | [fKlpBZ5XICk](https://www.youtube.com/watch?v=fKlpBZ5XICk) |
| [`instruments/sieve.mp4`](mp4/instruments/sieve.mp4) | 0:22 | [AfnccM12zWs](https://www.youtube.com/watch?v=AfnccM12zWs) |  |
| [`instruments/storage.mp4`](mp4/instruments/storage.mp4) | 0:30 | not uploaded |  |
| [`instruments/stream_cam.mp4`](mp4/instruments/stream_cam.mp4) | 0:20 | [Kt4l8KxMPhI](https://www.youtube.com/watch?v=Kt4l8KxMPhI) |  |
| [`instruments/tensile_h.mp4`](mp4/instruments/tensile_h.mp4) | 0:17 | not uploaded |  |
| [`instruments/tray_dock.mp4`](mp4/instruments/tray_dock.mp4) | 0:16 | not uploaded | [_rC8RNW7xss](https://www.youtube.com/watch?v=_rC8RNW7xss) |
| [`instruments/vhx.mp4`](mp4/instruments/vhx.mp4) | 0:35 | not uploaded | [cEf4RCDRvUM](https://www.youtube.com/watch?v=cEf4RCDRvUM), [sVQOIrLOodg](https://www.youtube.com/watch?v=sVQOIrLOodg) |
| [`instruments/wire_edm.mp4`](mp4/instruments/wire_edm.mp4) | 0:12 | [FVLE1hZL6DU](https://www.youtube.com/watch?v=FVLE1hZL6DU) |  |
| [`instruments/xrd.mp4`](mp4/instruments/xrd.mp4) | 0:23 | not uploaded | [4vReE-cGh0w](https://www.youtube.com/watch?v=4vReE-cGh0w) |
| [`instruments/xrf.mp4`](mp4/instruments/xrf.mp4) | 0:24 | not uploaded | [Wp9kqcCOQXA](https://www.youtube.com/watch?v=Wp9kqcCOQXA) |
| [`instruments_round4_tour.mp4`](mp4/instruments_round4_tour.mp4) | 3:49 | [A_d197-I1Rk](https://www.youtube.com/watch?v=A_d197-I1Rk) | [IEbhMjcAUOQ](https://www.youtube.com/watch?v=IEbhMjcAUOQ), [WG_DAtSHg50](https://www.youtube.com/watch?v=WG_DAtSHg50) |
| [`instruments_tour.mp4`](mp4/instruments_tour.mp4) | 6:25 | [TP-hVVOWCQQ](https://www.youtube.com/watch?v=TP-hVVOWCQQ) | [ISyVIHtmvZc](https://www.youtube.com/watch?v=ISyVIHtmvZc), [J7EJQsmyAtk](https://www.youtube.com/watch?v=J7EJQsmyAtk) |
| [`machining_cell.mp4`](mp4/machining_cell.mp4) | 2:35 | not uploaded |  |
| [`safety.mp4`](mp4/safety.mp4) | 0:55 | not uploaded |  |
| [`scaleup.mp4`](mp4/scaleup.mp4) | 1:55 | not uploaded |  |
| [`setup_lab.mp4`](mp4/setup_lab.mp4) | 2:01 | not uploaded | [bITROBu1NNE](https://www.youtube.com/watch?v=bITROBu1NNE), [oMvGIGQOKA4](https://www.youtube.com/watch?v=oMvGIGQOKA4), [Bxx_CqfX8UY](https://www.youtube.com/watch?v=Bxx_CqfX8UY), [t7svXAHr5Lo](https://www.youtube.com/watch?v=t7svXAHr5Lo) |
| [`timelapse.mp4`](mp4/timelapse.mp4) | 1:27 | not uploaded |  |
| [`upkeep_clip.mp4`](mp4/upkeep_clip.mp4) | 2:07 | not uploaded |  |
| [`vacuum_press.mp4`](mp4/vacuum_press.mp4) | 0:50 | not uploaded | [UGTGpEfyUeQ](https://www.youtube.com/watch?v=UGTGpEfyUeQ) |
| [`vertical_lab_full.mp4`](mp4/vertical_lab_full.mp4) | 3:03 | [FHjg3R7of4g](https://www.youtube.com/watch?v=FHjg3R7of4g) | [ro-pUo0ie_M](https://www.youtube.com/watch?v=ro-pUo0ie_M), [9A9XuBT0BYk](https://www.youtube.com/watch?v=9A9XuBT0BYk), [xI1d0kkX8VA](https://www.youtube.com/watch?v=xI1d0kkX8VA) |
| [`vlm_assembly.mp4`](mp4/vlm_assembly.mp4) | 0:27 | [ql5TQjkd0Jw](https://www.youtube.com/watch?v=ql5TQjkd0Jw) |  |
| [`vlm_cabling.mp4`](mp4/vlm_cabling.mp4) | 0:35 | not uploaded | [FQB8eedNoX0](https://www.youtube.com/watch?v=FQB8eedNoX0), [_wtloR5FxIo](https://www.youtube.com/watch?v=_wtloR5FxIo) |
| [`vlm_coupling.mp4`](mp4/vlm_coupling.mp4) | 1:16 | not uploaded |  |
| [`vlm_disassembly.mp4`](mp4/vlm_disassembly.mp4) | 1:01 | [sa1yPwE16CA](https://www.youtube.com/watch?v=sa1yPwE16CA) |  |
| [`vlm_fab_trays.mp4`](mp4/vlm_fab_trays.mp4) | 0:33 | [v4NcgzxEFAQ](https://www.youtube.com/watch?v=v4NcgzxEFAQ) | [5q5Pv2Mhbn8](https://www.youtube.com/watch?v=5q5Pv2Mhbn8), [7ISk_ULnVbQ](https://www.youtube.com/watch?v=7ISk_ULnVbQ) |
| [`vlm_hookups.mp4`](mp4/vlm_hookups.mp4) | 0:39 | not uploaded |  |
| [`vlm_line.mp4`](mp4/vlm_line.mp4) | 1:09 | [UfN4ZaDxjAg](https://www.youtube.com/watch?v=UfN4ZaDxjAg) | [oWM3fCZiwRs](https://www.youtube.com/watch?v=oWM3fCZiwRs), [4M2j2etqiB0](https://www.youtube.com/watch?v=4M2j2etqiB0) |
| [`vlm_loading.mp4`](mp4/vlm_loading.mp4) | 1:09 | [JBUyn9Tn4qk](https://www.youtube.com/watch?v=JBUyn9Tn4qk) |  |
| [`vlm_services.mp4`](mp4/vlm_services.mp4) | 0:36 | not uploaded | [f04ALHKoGl4](https://www.youtube.com/watch?v=f04ALHKoGl4), [nn0HSinPe3E](https://www.youtube.com/watch?v=nn0HSinPe3E) |
| [`vlm_services_all.mp4`](mp4/vlm_services_all.mp4) | 2:16 | [IbxYy68N3Zw](https://www.youtube.com/watch?v=IbxYy68N3Zw) | [ed2M0u5Rjw0](https://www.youtube.com/watch?v=ed2M0u5Rjw0), [TryzW_phOcw](https://www.youtube.com/watch?v=TryzW_phOcw), [FSieFq3N3Ew](https://www.youtube.com/watch?v=FSieFq3N3Ew) |
| [`vlm_tall_opening.mp4`](mp4/vlm_tall_opening.mp4) | 0:34 | [E5ctpqEooG0](https://www.youtube.com/watch?v=E5ctpqEooG0) | [NDFdZDjTXlo](https://www.youtube.com/watch?v=NDFdZDjTXlo) |
| [`vlm_workflow.mp4`](mp4/vlm_workflow.mp4) | 1:48 | not uploaded | [255o9IVEOEs](https://www.youtube.com/watch?v=255o9IVEOEs) |
| [`warehouse.mp4`](mp4/warehouse.mp4) | 1:28 | [3IrSB9-meN8](https://www.youtube.com/watch?v=3IrSB9-meN8) | [KbrkulS07EM](https://www.youtube.com/watch?v=KbrkulS07EM) |
