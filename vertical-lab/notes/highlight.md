# Highlights of the vertical lab

## The 2026-12-06 highlight and overview: round 21's kept clip files, narrated

Asked for on PR #318 (2026-12-06, round 21, part 4): "recut the 3:46 highlight and the one-minute overview from round
21's long-form ... Cut both from the kept files, never from a YouTube copy. Prefer each shot's own round 21 clip file in
the dataset ... over the joined long-form, so nothing is encoded twice." Both are to be audited, uploaded public without
notifying subscribers, and kept under `r21/v8/`.

- **The cuts:**
  - The highlight:
    [`out/highlight/2026-12-06/vertical_lab_highlight_2026-12-06.mp4`](../out/highlight/2026-12-06/vertical_lab_highlight_2026-12-06.mp4),
    3:44 (223.7 s), 18 shots between a title card and an end card, 18 chapters, 19 narration lines.
  - The overview:
    [`out/highlight/2026-12-06-overview/vertical_lab_overview_2026-12-06.mp4`](../out/highlight/2026-12-06-overview/vertical_lab_overview_2026-12-06.mp4),
    1:21 (80.8 s), eleven shots and an end card, six chapters, eight lines.
  - Both are 1280 × 720 at 30 fps, with subtitles beside them.
- **On YouTube,** both **public**, subscribers not notified:
  - the highlight, [ka0Jadq1s9I](https://www.youtube.com/watch?v=ka0Jadq1s9I);
  - the overview, [hhlSLno8VHI](https://www.youtube.com/watch?v=hhlSLno8VHI).
- **What they supersede:** every earlier edition. The highlights are
  [q08kX-WFmWQ](https://www.youtube.com/watch?v=q08kX-WFmWQ), [b3kamYpyCpo](https://www.youtube.com/watch?v=b3kamYpyCpo)
  (still public), [lnpVq8JvnJM](https://www.youtube.com/watch?v=lnpVq8JvnJM) and
  [Br2IlDjcysY](https://www.youtube.com/watch?v=Br2IlDjcysY). The overviews are
  [RR4JHfYZnk0](https://www.youtube.com/watch?v=RR4JHfYZnk0), [Wv_pjhXhscs](https://www.youtube.com/watch?v=Wv_pjhXhscs)
  and [-TYKu-9WcVo](https://www.youtube.com/watch?v=-TYKu-9WcVo). None of their privacy was changed: the upload token
  can't change it.
- **Kept** in `byu-vcl/vertical-lab-renders` under `r21/v8/` ([`out/r21v8.json`](../out/r21v8.json)).
- **The records:** [`highlight.json`](../out/highlight/2026-12-06/highlight.json) and
  [`overview.json`](../out/highlight/2026-12-06-overview/overview.json). For each shot they give the kept file, its
  sha256, its frames and its time in x6InOLb7cOE, along with the chapters, the narration and the upload.
- **The checks:** `check/` in each folder holds the cut's audit, the narration heard back and a contact sheet. The
  shot times are checked against the long-form in [`out/r21_highlight_check.json`](../out/r21_highlight_check.json).
- **The script:** [`highlight_r21.py`](../highlight_r21.py), with its checks in
  [`highlight_r21_check.py`](../highlight_r21_check.py) and the shot map in
  [`r21_highlight_map.py`](../r21_highlight_map.py). The README's "Round 21, part 4" section has the shot-by-shot
  table and the audits.

### What changed from the 2026-12-01 highlight and the 2026-12-02 overview

| | 2026-12-01 / 2026-12-02 | 2026-12-06 |
|---|---|---|
| Where the shots come from | round 18's and round 19's long-forms, as YouTube served them | each shot's own round 21 clip file in the dataset, the file x6InOLb7cOE plays, by frame number |
| Encodes | the long-form's, YouTube's and the cut's, on top of the clip's own | the cut's only, on top of the clip's own: the parts are lossless and the join is encoded once |
| Sound | silent | narrated: one line a shot (the overview, one a pair of stations), the long-form's voice, -16 LUFS |
| The twin | three shots from its round 5 preview (Ty6njW-GF74) | gone (that preview is on YouTube only); PR #406's floor space and PR #410's verdict in their place |
| The charge | 11 s | 16.8 s: round 21's v12 doser docks more slowly |
| Privacy | unlisted | public, subscribers not notified |
| The overview's closing shot | the render of 30 November (`overview_speed.py`, round 16's scene) | the same render, not redrawn on round 21's scene |

## The 2026-12-02 overview: round 19's long-form, with a safety shot

Asked for on PR #390 (2026-12-02): "recut the 1:14 overview (Wv_pjhXhscs) the way you recut the highlight. Take its
station shots from PR #318's newest long-form, round 19's IGm5YZ55c0I, so the safety batch's props are on the floor,
and add a short safety shot if it fits without breaking YouTube's 10 s chapter rule. Times: `safety/handoffs.md` §
PR #390 on #318's branch at `0b3a493` gives round 19's times. Verify every shot frame against frame, as `framecheck`
did. Prep is known to be 2.4 s early in the recipe: use the timeline offset you found. The highlight: don't make a new
highlight edition. Its round-18 cut stays unless a shot in it is wrong. Upload unlisted, say which edition it
supersedes ..."

- The cut: [`out/highlight/2026-12-02-overview/vertical_lab_overview_2026-12-02.mp4`](../out/highlight/2026-12-02-overview/vertical_lab_overview_2026-12-02.mp4),
  1:21 (80.7 s), 1280 × 720 at 30 fps, silent: eleven shots and an end card, six YouTube chapters. On YouTube,
  **unlisted**, subscribers not notified: [RR4JHfYZnk0](https://www.youtube.com/watch?v=RR4JHfYZnk0) (uploaded
  2026-12-02 23:29 UTC, processed in HD; its watch page shows the six chapters). **It supersedes the 2026-11-30
  overview, [Wv_pjhXhscs](https://www.youtube.com/watch?v=Wv_pjhXhscs)**, which is still unlisted, as is that edition's
  first upload, [-TYKu-9WcVo](https://www.youtube.com/watch?v=-TYKu-9WcVo): the run's upload token can't change a
  video's privacy. The record (each shot's times in rounds 19, 18 and 16, the chapters, the MP4's sha256, the upload)
  is [`overview.json`](../out/highlight/2026-12-02-overview/overview.json), and the description as uploaded is
  [`youtube_description.txt`](../out/highlight/2026-12-02-overview/youtube_description.txt).
- The stills: [`stills/`](../out/highlight/2026-12-02-overview/stills/), one 1280 × 720 PNG per shot, each the cut's
  own frame with its band, side by side in [`overview_sheet.png`](../out/highlight/2026-12-02-overview/overview_sheet.png).
- The checks: [`check/framecheck.json`](../out/highlight/2026-12-02-overview/check/framecheck.json) with its
  [sheet](../out/highlight/2026-12-02-overview/check/framecheck_sheet.png) (each shot against round 16's), and
  [`check/samecheck.json`](../out/highlight/2026-12-02-overview/check/samecheck.json) (against round 18's).
- The script: [`highlight_overview.py`](../highlight_overview.py) (`fetch`, `framecheck`, `samecheck`, `sheets`,
  `walk`, `bandscan`, `build`, `upload`). The 2026-11-30 edition's is
  [the same file at c942b60](https://github.com/vertical-cloud-lab/byu-vcl/blob/c942b60/vertical-lab/highlight_overview.py).

### What changed from the 2026-11-30 overview

| | 2026-11-30 | 2026-12-02 |
|---|---|---|
| Source of the cut shots | round 16's long-form, [YWbplBXPC84](https://www.youtube.com/watch?v=YWbplBXPC84) | round 19's, [IGm5YZ55c0I](https://www.youtube.com/watch?v=IGm5YZ55c0I) (1:32:55, unlisted), at the timeline offset |
| What they show | round 16's renders | the batch's props on the floor: round 17's set-up movie (the opening), round 18's alloy route (the stations) |
| Safety | not in it | **new shot 2**, the walk round's floor from above (below) |
| The closing shot | the render of 30 Nov (`overview_speed.py`) | the same render, unchanged |
| YouTube chapters | nine, one a shot, five of them under 10 s | six, each 11 s or more: the stations in pairs, the opening with the safety shot |
| Print | 6.0 s | 7.0 s, into the recoater's sweep, so "Sieve and print" is an 11 s chapter |
| End card and description | link round 16's long-form | link round 19's, and say which cut this replaces |
| Length | 1:14 (73.7 s) | 1:21 (80.7 s) |

### The shots, checked frame against frame

The recipe in `safety/handoffs.md` at `0b3a493` gives round 19's times for the highlight's shots, not the overview's,
which are shorter windows of the same chapters. So each overview shot is moved from round 16 by the **timeline
offset**: the difference between its part's start in round 16's `out/longform.json` (this branch) and round 19's (at
`0b3a493`). Nothing before the alloy route moved. Its chapters 1 and 2 are 107.4 s later (3,222 frames: mostly the
safety batch's walk round and plans, added before them in rounds 17 and 18). Everything after the atomizer's turnaround is 19 frames later again,
108.0333 s (3,241 frames): round 19 drew the turnaround's BN clip at 15 fps, and it came out 0.63 s longer than at round
15's 20. Those are the offsets the recipe's own shots take too, except prep, which the recipe matched by its caption
and puts 2.4 s early (3999.64 for the highlight's prep; the timeline offset gives 4002.03). The overview's prep takes
the timeline offset.

| # | In the cut | Round 19 | Round 16 (was) | Offset | Still diff; motion lag (frames), r | Against round 18: PSNR, sharpness |
|---|---|---|---|---|---|---|
| 1 | 0:00 | [2:35.6-2:46.4](https://youtu.be/IGm5YZ55c0I?t=155) | 155.6-166.4 | 0 | 13.65; 0, 0.961 | 34.7 dB, 0.94 |
| 2 | 0:10 | [9:44.5-9:51.0](https://youtu.be/IGm5YZ55c0I?t=584), **new** | - | - | - | 37.3 dB, 0.95 |
| 3 | 0:16 | [21:13](https://youtu.be/IGm5YZ55c0I?t=1273) | 1165.8-1173.0 | +107.4 | 5.00; 0, 1.000 | 38.8 dB, 0.96 |
| 4 | 0:23 | [30:27](https://youtu.be/IGm5YZ55c0I?t=1827) | 1720.15-1725.65 | +107.4 | 6.44; 0, 0.997 | 39.0 dB, 0.97 |
| 5 | 0:28 | [49:29](https://youtu.be/IGm5YZ55c0I?t=2969) | 2861.0-2866.0 | +108.03 | 1.52; 0, 1.000 | 40.4 dB, 0.95 |
| 6 | 0:32 | [52:36](https://youtu.be/IGm5YZ55c0I?t=3156) | 3048.5-3054.5 | +108.03 | 3.85; 0, 0.981 | 42.2 dB, 0.94 |
| 7 | 0:39 | [54:12](https://youtu.be/IGm5YZ55c0I?t=3252) | 3144.0-3151.0 | +108.03 | 1.35; 0, 1.000 | 40.3 dB, 0.97 |
| 8 | 0:46 | [1:01:53](https://youtu.be/IGm5YZ55c0I?t=3713) | 3605.5-3612.5 | +108.03 | 2.60; 0, 0.999 | 40.1 dB, 0.96 |
| 9 | 0:52 | [1:06:42](https://youtu.be/IGm5YZ55c0I?t=4002) | 3894.0-3901.0 | +108.03 | 3.40; 0, 1.000 | 39.7 dB, 0.97 |
| 10 | 0:58 | [1:09:04](https://youtu.be/IGm5YZ55c0I?t=4144) | 4036.0-4043.0 | +108.03 | 2.31; 0, 1.000 | 39.3 dB, 0.96 |
| 11 | 1:05 | the 30 Nov render, 0-11.2 s | | | | |

- **`framecheck`** (`highlight.py`'s, run on these shots): all nine cut shots line up with round 16's at a motion lag
  of 0 frames. The still differences are what round 17 and 18 drew: the batch's props (the opening's floor; a Class D
  post beside charge, atomize and prep), and print's recoater in a slightly different place in round 18's render
  (r 0.981).
- **The first pass used 108.03 s, and the late shots came out one frame early.** The motion lag was +1 frame and each of
  round 16's stills matched best one frame later. 108.03 s is a tenth of a frame short of 3,241 frames, and a window
  starts on the first frame at or after its start, so the windows began a frame early. The six late shots now carry
  four decimals (2969.0333 and so on), and every lag is 0.
- **Round 19 has round 18's frames for every one of these shots.** Round 19 drew again only the turnaround, floor
  cleaning, the machining cell and the finale; everything here it cut back out of round 18's video (`notes/round19.md`
  § 5). `samecheck` lines each shot up with round 18's (lag 0 for all ten) and compares eight full frames per shot:
  34.7-42.2 dB, with round 19's 3-6 % less sharp by the mean Laplacian, from its one more encode. Round 18's video
  would give the same pictures a little sharper; the cut takes round 19's, as asked, and links round 19's long-form.
- **`bandscan`:** every band covers the long-form's own (rules at 596, 620, 644 or 668, each at least 2 px below its
  `band_top`).

### The safety shot

The walk round the batch (round 17's render, cut back out of round 18's video) is 9:43.23-10:50.83 in round 19's
long-form. It opens on the whole floor from above, and the camera holds there from the cut at 583.2 until 591.47, when
it starts its flight to exit W and the top label changes to "Exit W, the main entrance (#477)" (measured frame by frame:
the camera holds still in between). Shot 2 is 584.5-591.0 (6.5 s) of that hold, its still at 588.0: the gas bank, the Class D
posts and kit boards, the chemical cabinets, the exits' hatched floor and the visitor bay's stanchions. It ends before
the flight, so the shot has no PR number on screen, and the band names it plainly: **Safety** · exits, gas cylinders,
extinguishers and chemical cabinets, placed around the floor. The layout still (10:50.83) is a plan full of figures,
so it was left out, as in the highlight.

It comes straight after the opening fly-through, two views of the whole lab in a row, and shares its chapter.

### YouTube's chapters

YouTube's documented rule is that every chapter must be at least 10 s. The stations are 5-7 s each, so a chapter is a
pair of shots, and `build` refuses a cut with a chapter under 10 s between its whole-second stamps:

| Chapter | Shots | Length |
|---|---|---|
| 0:00 The vertical cloud lab and its safety layout | the opening, safety | 16 s |
| 0:16 Charge and atomize | 3, 4 | 12 s |
| 0:28 Sieve and print | 5, 6 | 11 s |
| 0:39 Powder checks, machining and tensile | 7, 8 | 13 s |
| 0:52 Sample prep and characterization | 9, 10 | 13 s |
| 1:05 The whole lab at speed | 11 and the end card | 15 s |

The uploaded video's watch page has all six (its `chapterRenderer` entries, read through the CubXL Pi on 2026-12-02).

**A correction to the 30 November reply.** It said YouTube wouldn't make chapters of the 2026-11-30 overview's
timestamps, since most were 5-7 s apart. Its watch page, read the same way on 2026-12-02, has all nine as chapters, five
of them under 10 s. So YouTube doesn't drop every chapter when one is short, at least not now. This edition meets the
documented minimum anyway. The highlight's 2026-12-01 notes make the same assumption (below); its chapters are all 11 s
or more, so nothing there changes.

### The highlight

Not recut, as asked. Round 19's notes (`notes/round19.md` at `0b3a493`) list no error in a frame the 2026-12-01
highlight uses. Round 19 drew three of its shots again with the lab's props (the plate swap, floor cleaning and the
finale) and moved everything after the turnaround 0.63 s later; round 18's frames of those shots aren't wrong, just
without the props. One slip it fixed in code is in both cuts: the machining cell's AirGradient hung 100 mm above its
fence's top rail in every scene that drew it, the walk round included (the highlight's shot 12 and this overview's
shot 2). From above, at the walk round's distance, it doesn't show.

### Not done

- **The closing shot is still the 30 November render, without the batch's props.** It was drawn from this branch's
  scene, which is round 16's (`setup_lab.build`). The props arrived in round 17 through `point_of_use.floor_meshes` on
  #318's branch. Drawing them in means merging that branch into this one, rendering again and re-running the collision
  audit with the props as obstacles.
- **Wv_pjhXhscs and -TYKu-9WcVo are still unlisted.** Making them private takes `@claude-youtube` or YouTube Studio.
- **The stills carry at least two YouTube encodes** (round 18's, then round 19's; the opening, round 17's render, three),
  not fresh renders.

### Rebuilding it

```bash
cd vertical-lab
ssh -D 127.0.0.1:1080 -N -f "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME"   # or any lab Pi this run can reach
pip install "yt-dlp[default]"                                         # node is the JS runtime here
python3 highlight_overview.py fetch --was --same   # round 19's windows, round 16's and round 18's; the walk round
python3 highlight_overview.py framecheck           # check/framecheck.json and its sheet
python3 highlight_overview.py samecheck            # check/samecheck.json
python3 highlight_overview.py walk                 # the walk round at 2 fps, to choose the safety shot
python3 highlight_overview.py bandscan             # each band_top should cover the long-form's band
python3 highlight_overview.py build                # out/highlight/2026-12-02-overview/; refuses a chapter under 10 s
python3 highlight_overview.py upload               # unlisted; refuses a file already uploaded
```

The closing shot is read from `out/highlight/2026-11-30-overview/speed_render.mp4`.

## The 2026-11-30 overview: what the lab is, in 74 seconds

Superseded by the 2026-12-02 overview (above), the same cut from round 19's long-form with a safety shot. Its script is
[`highlight_overview.py` at c942b60](https://github.com/vertical-cloud-lab/byu-vcl/blob/c942b60/vertical-lab/highlight_overview.py).

Asked for on PR #390 (2026-11-30): "Cut a short, overview-only version of the vertical lab highlight: 60 to 90 seconds
that shows what the lab is, not the latest progress. Keep: an establishing shot of the whole lab ..., a quick pass
through the stations along the alloy route ..., and the whole lab at speed to close. Leave out: the digital-twin
figures, the real-lab (DAL) footage, the "what's new" shots ... and any numbers. Short captions naming each station are
fine; keep them sparse. Draw from round 16's long-form (`YWbplBXPC84`) and the existing `highlight.py` route rather than
re-rendering. Upload it to YouTube unlisted ..."

- The cut: [`out/highlight/2026-11-30-overview/vertical_lab_overview_2026-11-30.mp4`](../out/highlight/2026-11-30-overview/vertical_lab_overview_2026-11-30.mp4),
  1:14 (73.7 s), 1280 × 720 at 30 fps, silent: ten shots and an end card, with no title card. On YouTube,
  **unlisted**, subscribers not notified: [Wv_pjhXhscs](https://www.youtube.com/watch?v=Wv_pjhXhscs) (uploaded 2026-11-30), with
  the closing shot re-rendered (below). The first upload, [-TYKu-9WcVo](https://www.youtube.com/watch?v=-TYKu-9WcVo),
  has the cropped time-lapse; it is still unlisted, since this run's upload token can't change a video's privacy
  (`youtube/README.md`: that takes `@claude-youtube` or YouTube Studio). Its record (each
  shot's source seconds, the MP4's sha256, both uploads) is [`overview.json`](../out/highlight/2026-11-30-overview/overview.json),
  and the description as uploaded is [`youtube_description.txt`](../out/highlight/2026-11-30-overview/youtube_description.txt).
- The stills: [`stills/`](../out/highlight/2026-11-30-overview/stills/), one 1280 × 720 PNG per shot, each the cut's
  own frame with its band, side by side in [`overview_sheet.png`](../out/highlight/2026-11-30-overview/overview_sheet.png).
- The script: [`highlight_overview.py`](../highlight_overview.py). It points `highlight.py`'s `fetch`, `sheets` and
  `bandscan` at its own shot table, and uses that file's windows, encoder and band style, so both cuts are made the
  same way.

| # | In the cut | Round 16 | Caption |
|---|---|---|---|
| 1 | 0:00 | [2:35-2:46](https://youtu.be/YWbplBXPC84?t=155) | **The vertical cloud lab**: a 3-D design study at BYU, instruments on trays in vertical lift modules, worked by arms on mobile bases |
| 2 | 0:10 | [19:25](https://youtu.be/YWbplBXPC84?t=1165) | **Charge** · powder doser, balance and vacuum press |
| 3 | 0:17 | [28:40](https://youtu.be/YWbplBXPC84?t=1720) | **Atomize** · ultrasonic atomizer |
| 4 | 0:22 | [47:41](https://youtu.be/YWbplBXPC84?t=2861) | **Sieve and print** · sieve shaker |
| 5 | 0:26 | [50:48](https://youtu.be/YWbplBXPC84?t=3048) | **Sieve and print** · laser powder-bed printer |
| 6 | 0:32 | [52:24](https://youtu.be/YWbplBXPC84?t=3144) | **Powder checks** · X-ray diffraction |
| 7 | 0:38 | [1:00:05](https://youtu.be/YWbplBXPC84?t=3605) | **Machining and tensile** · tensile tester and its heated chamber |
| 8 | 0:45 | [1:04:54](https://youtu.be/YWbplBXPC84?t=3894) | **Sample prep** · grinder-polisher |
| 9 | 0:52 | [1:07:16](https://youtu.be/YWbplBXPC84?t=4036) | **Characterization** · tabletop electron microscope |
| 10 | 0:58 | rendered (`overview_speed.py`), 11.2 s | **The whole lab at speed** · the arms at work between the stations and the lift modules |

### The closing shot, re-rendered

Sterling on PR #390 (2026-11-30): "the closing 'whole lab at speed' shot has a bad view angle. The crop of round
16's time-lapse is a close, enlarged corner: the lift modules are cut off at the top right and the viewer can't take
in the lab as a whole ... Re-render that shot from the scene code rather than cropping the long-form: a wide,
elevated three-quarter view like the opening fly-through, with both lift modules fully in frame and the stations
around them. A slow orbit or push-in is fine. The arms on their mobile bases should visibly move between stations
and the lift modules during it, sped up. No counters, panels or figures in frame; the caption bar stays as it is.
Render natively at 1280 × 720 (no upscaled crop), check its frames for collisions, and keep it about the same length
(~10 s)."

- **The render:** [`overview_speed.py`](../overview_speed.py) ->
  [`speed_render.mp4`](../out/highlight/2026-11-30-overview/speed_render.mp4), 11.2 s (the shot it replaces was
  11.2 s, so every chapter stamp stays), 1280 × 720 drawn at 30 fps, no text on it. `highlight_overview.py` lays the
  band on it as on the other shots. Its record, with the camera, the timeline and the audit's totals, is
  [`speed_render.json`](../out/highlight/2026-11-30-overview/speed_render.json).
- **The lab** is the set-up movie's (`setup_lab.build`): both Shuttles, every floor machine, the cable trays and drops,
  the three units. The Shuttles are clad, as in the set-up movie's closing orbit, which is the overview's opening
  shot. Only trays B and L, the two the shot presents, are loaded (`VLAB_ONLY_TRAYS=BL`); the cladding hides the rest.
- **The camera** orbits from the south-east, near where the opening's fly-through ends, round to nearly due south:
  azimuth -60° to -86°, 36° to 34° up, 33.2 m to 32.2 m from a point between the Shuttles and the aisle. Both
  Shuttles are whole in every frame. It was chosen from stills of six candidate views. A push-in to 29 m cut the
  Shuttles' tops off at the end, and the first render left them only 13-20 px under the frame's top, so the final
  orbit is a little wider.
- **What moves,** at four times the speeds the other clips draw (the MiR250 at 1.5 m/s, 60°/s turning on the spot;
  each arm move 0.55 s):
  - Unit 1 starts at Shuttle 1 with tray B presented, its gripper over the tray's vial rack. It moves along the rack
    and parks, and tray B goes back. The unit then drives out down the gap between the Shuttles to the aisle's north
    lane and east to the Aconity MIDI, and backs into its dock. There it does a camera check on the dock's target
    post and a reach to the machine, then drives round to the DED's dock on the south row.
  - Unit 2 starts at the wire EDM, hidden behind it from this side, and backs out east. It crosses to the aisle's
    south lane, drives west and turns up the gap between the Shuttles. It drives forwards into Shuttle 2's dock as
    tray L comes to the opening, makes three reaches into tray L and parks. Tray L goes back, and the unit backs out
    and heads for the fume hood.
  - Unit 3, the floor cleaner, stays on its charger.
  - Every dock, approach and pivot spot is the one `setup_lab.py fit` checks (`out/tray_plan.json`). The two units
    pass each other on lanes 1.2 m apart. Each arm move is planned against the scene as it stands when the move
    starts (`robot.joint_to`).
- **The collision check** ran on every one of the 336 frames, in the same pass as the render (`collide.Auditor`,
  round 11's strict rules). It checks the arms against everything visible, and every moving group (MiR250s, trays,
  shutters) against everything else. The result is in [`out/collisions/overview_speed.json`](../out/collisions/overview_speed.json): **no frame
  with an arm in collision, and no new contact among the moving groups** (253 of the 336 frames had something
  moving).
  - The first render's audit found 14 frames. Unit 1's gripper went up to 25 mm into tray B's chain carousel: the
    reach went 230 mm into the tray, where the 731 mm carousel stands. It now reaches over the vial rack, 60 mm in
    from the tray's front edge, where the chapters pick from.
  - In that first render, each unit's mast camera also caught Shuttle 1's touch panel for one frame (25 mm, then
    6 mm). The camera is 1.69 m up at the MiR's rear right corner, and the panel is on the opening's right post at
    header height. It happened while the unit turned to face south at the pivot spot between the Shuttles. The units
    now turn to face north there and back out south, so the mast swings away from the Shuttles. `setup_lab.py fit`
    checks the pivot with the MiR's footprint only, so it doesn't see the mast.

**How the shots were chosen.**
- **The opening** is the closing fly-through of round 16's set-up chapter: both Shuttles, the stations around them,
  and the units parked on their chargers. The arms are seen at work in the station shots and moving in the time-lapse.
- **The stations** are the 2026-11-28 edition's alloy-route moments, cut to 5-7 s each from 2 fps contact sheets and
  ffmpeg's scene detection.
  - Each shot ends before a data panel comes up: the XRD pattern, the stress-strain curve, the SEM image.
  - Atomize ends 0.2 s before round 16 cuts to the real run.
  - Sieve and print gets a shot of each.

**What it leaves out:**
- **What the cut adds has no numbers.** The captions name the station and the kind of instrument: no model names, no
  figures. The twin, the real-lab footage and the "what's new" shots are all left out.
- **The closing shot is a render, with nothing drawn on it** (above). The first upload cropped round 16's time-lapse
  to its 3-D view instead, the 820 × 461 px left of its counters scaled 1.56×: a close corner with the Shuttles cut
  off. Its caption, "a modelled year, month by month", went with it: the render is about 45 s of the lab's time at
  four times speed, not a year.
- **The station shots keep round 16's picture as it was.** That includes the small status panel at the top left, and
  on atomize the landing-point schematic, which have a few readings (a balance, a chamber pressure). Taking them out
  would need a re-render.

**Rebuilding it:**

```bash
cd vertical-lab
ssh -D 127.0.0.1:1080 -N -f "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME"   # or any lab Pi this run can reach
python3 highlight_overview.py fetch            # into $HIGHLIGHT_CACHE (default /tmp/vertical_lab_highlight)
xvfb-run -a python3 overview_speed.py          # the closing shot: speed_render.mp4, out/collisions/overview_speed.json
python3 highlight_overview.py sheets           # 2 fps contact sheets of each window
python3 highlight_overview.py bandscan         # each band_top should cover the long-form's band
python3 highlight_overview.py build            # out/highlight/2026-11-30-overview/
python3 highlight_overview.py upload           # unlisted; refuses a file already uploaded
```

## The longer highlights

Three editions, newest first. The current one, 2026-12-01, recuts the 2026-11-28 edition from round 18's long-form
and adds the safety batch. The 2026-11-28 edition's script is
[`highlight.py` at b30f836](https://github.com/vertical-cloud-lab/byu-vcl/blob/b30f836/vertical-lab/highlight.py),
and the first edition's (round 15's alloy route in eight shots) is
[`highlight.py` at d349073](https://github.com/vertical-cloud-lab/byu-vcl/blob/d349073/vertical-lab/highlight.py).
Each edition's outputs stay where they were: [`out/highlight/2026-11-28/`](../out/highlight/2026-11-28/) and
[`out/highlight/`](../out/highlight/).

## The 2026-12-01 edition: round 18's long-form, with the safety batch

Asked for on PR #390 (2026-12-01): "recut the highlight from round 18's long-form of PR #318, which now shows the
vertical lab's safety batch on the floor ... The recipe: `safety/handoffs.md`, "PR #390 (the highlight)" at `f6153c0`
on PR #318's branch ... Add the safety walk-round (9:43-10:50) or the layout still, and keep the cut about as long as
it is now. Before cutting: check every still frame against frame, as that doc says, and re-run `bandscan` where a
caption moved. Fetch through the CubXL Pi, as earlier rounds did. Upload the new cut unlisted, as before, and say which
earlier cut it supersedes ... Leave PR #318's branch alone."

- The cut: [`out/highlight/2026-12-01/vertical_lab_highlight_2026-12-01.mp4`](../out/highlight/2026-12-01/vertical_lab_highlight_2026-12-01.mp4),
  3:46 (226.0 s), 1280 × 720 at 30 fps, silent, 19 shots, a YouTube chapter for each. On YouTube, **unlisted**,
  subscribers not notified: [q08kX-WFmWQ](https://www.youtube.com/watch?v=q08kX-WFmWQ) (uploaded 2026-12-01 18:08
  UTC). **It supersedes the 2026-11-28 edition, [b3kamYpyCpo](https://www.youtube.com/watch?v=b3kamYpyCpo), which is
  still public**: the run's upload token can't change a video's privacy (`youtube/README.md`; that takes
  `@claude-youtube` or YouTube Studio). Its record (each shot's round 18 times, the same shot's round 16 times and the
  recipe's, the MP4's sha256, the upload) is [`highlight.json`](../out/highlight/2026-12-01/highlight.json), and the
  description as uploaded is [`youtube_description.txt`](../out/highlight/2026-12-01/youtube_description.txt).
- The stills: [`out/highlight/2026-12-01/stills/`](../out/highlight/2026-12-01/stills/), one 1280 × 720 PNG per shot,
  each the cut's own frame with its band, side by side in [`highlight_sheet.png`](../out/highlight/2026-12-01/highlight_sheet.png).
- The check: [`check/framecheck.json`](../out/highlight/2026-12-01/check/framecheck.json) and
  [`check/framecheck_sheet.png`](../out/highlight/2026-12-01/check/framecheck_sheet.png) (below).
- The script: [`highlight.py`](../highlight.py) (`fetch`, `framecheck`, `sheets`, `bandscan`, `build`, `upload`).

### What changed from the 2026-11-28 edition

| | 2026-11-28 | 2026-12-01 |
|---|---|---|
| Source of the lab model's shots | round 16's long-form, [YWbplBXPC84](https://www.youtube.com/watch?v=YWbplBXPC84) (1:31:05) | round 18's, [ivSOQAFFWHM](https://www.youtube.com/watch?v=ivSOQAFFWHM) (1:32:52, unlisted), at the recipe's times, except prep (below) |
| What the alloy route shows | round 16's renders (prep: round 15's) | round 18's renders of all seven, with the safety batch's props on the floor: Class D posts and their kits, the "combustible metal powder in use" sign at the atomizer, a Class D post and its kit box by the polisher |
| The safety batch (PRs #470-#487, rounds 17-18) | not yet drawn | **new shot 12**, from the walk round the batch (below) |
| The real atomizer, the twin | shot 8; shots 15-17 | unchanged (shot 8; shots 16-18), the same frames: their stills differ from the last edition's by under 0.4 of 255 |
| Length | 3:37, 18 shots | 3:46, 19 shots |
| On YouTube | public, subscribers notified | unlisted, not notified |

Eight of the 14 carried shots are round 18's own renders (charge, atomize, sieve, powder, tensile, prep, characterize,
waste). The recipe says seven; its own table lists eight. Five are round 16's frames in both videos (plate, coupling,
safety, floor, scaleup), and the finale is round 17's render of the time-lapse.

### The recipe, checked frame against frame

The recipe ([`safety/handoffs.md` § PR #390](https://github.com/vertical-cloud-lab/byu-vcl/blob/f6153c0/vertical-lab/safety/handoffs.md#pr-390-the-highlight),
from [`out/r18_highlight_map.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f6153c0/vertical-lab/out/r18_highlight_map.json),
both at `f6153c0`) carried each shot from round 16 to round 18 by its sub-step. `highlight.py framecheck` tests each
shot against the same shot in round 16 (`was` in `SHOTS`), fetched for the purpose. It measures three things:

- **The two stills' difference**, above the caption band.
- **Where round 16's still lands in round 18:** the best-matching frame within 3 s of ours, at 30 fps.
- **The lag that lines up the two windows' motion:** the frame-to-frame change at 30 fps over each ~20 s window. This
  holds where a still sits in a static stretch, where the best single frame can be a second or two off without
  meaning anything.

| Shot | Round 16 still | Round 18 still | Offset | Still diff (of 255) | Motion lag, r |
|---|---|---|---|---|---|
| charge | 1167.27 | 1274.67 | +107.4 | 4.87 | 0, 1.000 |
| atomize | 1723.96 | 1831.36 | +107.4 | 6.30 | 0, 0.998 |
| sieve | 2872.07 | 2979.47 | +107.4 | 1.65 | 0, 1.000 |
| powder | 3160.07 | 3267.47 | +107.4 | 1.06 | 0, 1.000 |
| tensile | 3618.97 | 3726.37 | +107.4 | 1.76 | 0, 0.999 |
| **prep** | 3895.86 | **4003.26** (recipe 4000.86) | **+107.4** (recipe +105.0) | 3.27 (7.39 at the recipe's) | 0, 1.000 (recipe: +2.4 s) |
| characterize | 4050.06 | 4157.46 | +107.4 | 1.98 | 0, 0.999 |
| plate | 2265.40 | 2372.80 | +107.4 | 1.05 | 0, 1.000 |
| coupling | 262.00 | 262.00 | 0 | 1.50 | 0, 1.000 |
| safety | 545.00 | 545.80 | +0.8 | 0.64 | 0, 1.000 |
| floor | 5094.00 | 5201.40 | +107.4 | 1.44 | -1 frame, 0.998 |
| waste | 5320.00 | 5427.40 | +107.4 | 3.83 | 0, 1.000 |
| scaleup | 4744.00 | 4851.40 | +107.4 | 0.86 | 0, 0.999 |
| lab | 5442.43 | 5549.83 | +107.4 | 13.43 | 0, 0.795 |

- **13 of the 14 are where the recipe puts them.** The differences that remain are the new props (charge, atomize,
  waste) and round 17's re-render of the time-lapse (lab: its counters and the scene are drawn again, at the same
  pace). Floor's one-frame lag doesn't move its still: the still differs by 1.44 at the recipe's time and 1.49 a frame
  earlier.
- **Prep is 2.4 s off.** Round 18's prep render keeps round 16's timeline, 107.4 s later, like every other alloy shot:
  its dissolve to the pistons' close-up is at 4009.3 against round 16's 3901.9, and the next at 4013.8 against 3906.4.
  The recipe matched prep by its caption instead ("The 320-grit disc from the bottom shelf..."), because round 16's
  prep frames were round 15's render, whose sub-steps no file records. It expected that to land "about a second from
  the old pose"; it lands 2.4 s early, so its still (4000.86) has the arm mid-move. The cut uses 4001.4-4013.6, still
  4003.26: round 16's in, out and still moved by 107.4 s, ending 0.1 s before the dissolve as before.
- **Every shot's edges were checked for cuts in round 18:** none has a hard cut within 0.5 s inside its in or out
  point. Atomize ends 0.27 s before the cut to the real run, prep 0.23 s before its dissolve, and floor starts 0.63 s
  after a cut, as in the last edition.

The recipe's prep times in `handoffs.md` and `r18_highlight_map.json` on PR #318's branch are left as they are, since
this run was asked to leave that branch alone.

### `bandscan`

Re-run on every round 18 shot. No caption band reaches higher than its `band_top`. The highest rule in each shot is at
the same height as in round 16 (596 for atomize, 620 for charge, tensile, scaleup and the finale, 644 for the rest),
so every `band_top` stays. The walk-round's own band has its rule at 644 in all 404 frames scanned. `bandscan` also
reported rows from 520 to 643 at 617 s: that is a blue cabinet filling the frame mid-move, not a band (its rows aren't
uniform across the width).

### The safety batch's shot

The walk round the batch is round 17's render (`point_of_use_batch.py`'s `STOPS`), 9:43.23-10:50.83 in round 18's
long-form: a hold on the whole floor from above, then seven stops, each a camera move and a 3-4 s hold. They are Exit
W, the gas bank, the kits on a station's post, the electrical bay, behind the fume hood, the visitors' door, and the
floor from above. Shot 12 is 587.7-599.7 (12.0 s):

- **3.8 s of the whole floor from above.** The batch's props are on it: the gas bank, Class D posts and kit boards, the
  chemical corner's cabinets, the exits' hatched floor, the visitor bay's stanchions.
- **The 4.9 s flight down to Exit W, the main entrance (#477), then its hold.** By the long-form's caption, that stop
  shows the exit sign and its emergency light, a pull station, a horn and strobe, the evacuation map and a 911 phone.

It starts 4.5 s into the floor hold, so not on the long-form's hard cut at 583.23. It ends 0.2 s before the camera
moves on to the gas bank (599.9). Its still is the whole floor (589.0). It sits after #379's Class D shot, in a section
of its own, "New in rounds 17-18".

The layout still (10:50.83) and the Shuttles' side-panel floor (#484, 11:18.83) were left out. They are plans with many
figures, and the cut has room for one safety shot.

### Length

The walk-round adds 11.5 s (12.0 s, less a 0.5 s dissolve). Waste starts 1 s later (after the person reaches the
vacuum) and the finale 2 s later (into the time-lapse), so the cut grows by 8.5 s, from 3:37 to 3:46. Trimming more
was tried and undone. Taking coupling, safety and scaleup to 10 s each brought the cut to 3:43, but it left 9 s
between two chapter stamps. YouTube makes chapters only if every one is at least 10 s, so it would have dropped them
all. Every shot is 11 s or more, as in the last edition. The alloy route's shots keep the recipe's times (prep's
corrected), and none was trimmed into its action.

### The shots

| # | In the cut | Round 18 (or source) | Caption |
|---|---|---|---|
| 1 | 0:00 | [21:14](https://youtu.be/ivSOQAFFWHM?t=1274) | powder-doser's chain carousel v5 · A&D HR-202i balance · Specac Atlas Autotouch 15T vacuum press |
| 2 | 0:15 | [30:20](https://youtu.be/ivSOQAFFWHM?t=1820) | AMAZEMET rePowder ultrasonic atomizer, cut open for the pour |
| 3 | 0:27 | [49:28](https://youtu.be/ivSOQAFFWHM?t=2968) | Retsch AS 200 sieve shaker, in a downdraft enclosure |
| 4 | 0:39 | [54:14](https://youtu.be/ivSOQAFFWHM?t=3254) | Rigaku MiniFlex benchtop powder XRD, its housing drawn see-through |
| 5 | 0:52 | [1:01:55](https://youtu.be/ivSOQAFFWHM?t=3714) | Instron 68FM-100 · 3119-608 environmental chamber · AVE 2 video extensometer |
| 6 | 1:04 | [1:06:41](https://youtu.be/ivSOQAFFWHM?t=4001) | LECO PX500 grinder-polisher and its magazine of pre-loaded discs |
| 7 | 1:15 | [1:09:06](https://youtu.be/ivSOQAFFWHM?t=4146) | Hitachi TM4000PlusII tabletop SEM · Oxford Instruments AZtecOne EDS |
| 8 | 1:27 | [2brsz-90seg, 5:29 and 8:17](https://youtu.be/2brsz-90seg?t=497), real | AMAZEMET rePowder, 27 Oct 2026: 630 bronze molten, then atomizing; with 28 Oct's run, 1,015 g sieved under 250 µm from 1,938 g charged (DAL PR 286) |
| 9 | 1:37 | [39:32](https://youtu.be/ivSOQAFFWHM?t=2371) | The arm swaps rePowder's ultrasonic plate: the old one off its M8 stud, a W-coated plate on (#353) |
| 10 | 1:48 | [4:14](https://youtu.be/ivSOQAFFWHM?t=254) | Stäubli CombiTac dock: power, Ethernet, air, N2 and chilled water mate in a set order; each powered tray has a UPS |
| 11 | 1:59 | [9:01](https://youtu.be/ivSOQAFFWHM?t=540) | Amerex B570 Class D extinguishers, 30 lb of Super D: on every MiR250 in an 811 bracket, and at each powder station |
| 12 | 2:09 | [9:48](https://youtu.be/ivSOQAFFWHM?t=587) | **New:** eighteen safety topics in one floor layout: exits, the gas bank, Class D posts and kits, the chemical corner, the visitor bay |
| 13 | 2:21 | [1:26:37](https://youtu.be/ivSOQAFFWHM?t=5196) | Unit 3 squeegees the floor on a Nilfisk CFM 118EXP explosion-proof vacuum's hose, then its camera checks the colour |
| 14 | 2:31 | [1:30:18](https://youtu.be/ivSOQAFFWHM?t=5418) | A person changes the 118EXP's liner: sealed in place, lifted out to the Al-family pail |
| 15 | 2:42 | [1:20:43](https://youtu.be/ivSOQAFFWHM?t=4843) | EOS M 400-4: four lasers on one 400 x 400 mm build, two Sentinel-1 antenna brackets after RUAG's case study |
| 16 | 2:52 | [twin 9:16](https://youtu.be/Ty6njW-GF74?t=556) | From day 161 the run's own bookings move the 3-D lab (seed 1 of 16) |
| 17 | 3:03 | [twin 14:18](https://youtu.be/Ty6njW-GF74?t=858) | Copper 1.5-2.1x sooner in the automated lab with the funnel, 2x or more with BOFN or pKGFN; aluminium's first target a tie |
| 18 | 3:14 | [twin 18:20](https://youtu.be/Ty6njW-GF74?t=1100) | The same 45 tray positions: 3,029 sq ft in the vertical lab against 6,192 laid out flat for robots |
| 19 | 3:24 | [1:32:25](https://youtu.be/ivSOQAFFWHM?t=5545) | The whole lab at speed, month by month, ending on the long-form's own "first year" card |

### What it says, and what it doesn't

As in the 2026-11-28 edition (below): only shot 8 is real, the twin's figures are round 5's like-for-like ones with
the ties shown as ties, and the description gives DAL's status and PR #410's answer. Three things are updated:

- **DAL** (read 2026-12-01): no atomizer run since 13 Nov. The collection cup (DAL #269) is still open, and a lab-built
  cup is designed in DAL PR 302, with nothing ordered or cut yet.
- **Twin round 6:** its tier-1 rows landed on PR #427 on 29 Nov, but no results are written up. The end card and the
  description say so instead of "running".
- **The safety batch** is described as a design, not an installation.

### How it was made

- **Fetched through the CubXL Pi** over an SSH SOCKS tunnel, capped at 1.2 MB/s, with nothing installed or written on
  the Pi. It took about 100 MB of 720p and 1080p segments:
  - round 18's windows;
  - round 16's for the check;
  - the walk-round's whole 115 s, to choose from;
  - the twin's three.
- **Round 18 had been on YouTube for 12 minutes** when this run started, and YouTube was still processing it at 17:38
  UTC. Its first upload of the same round, NZ3JGQmEdEU, was used to choose the walk-round's excerpt meanwhile. That
  clip is the same in both: five frames compared differ by 0.0. Every frame in the cut is from ivSOQAFFWHM, fetched
  once it was ready (17:43).
- Cut, banded and joined as the 2026-11-28 edition was (below).

### Rebuilding it

```bash
cd vertical-lab
ssh -D 127.0.0.1:1080 -N -f "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME"   # or any lab Pi this run can reach
pip install "yt-dlp[default]"                                         # node is the JS runtime here
python3 highlight.py fetch --was --rate 1200K  # into $HIGHLIGHT_CACHE (default /tmp/vertical_lab_highlight); --was: round 16's too
python3 highlight.py framecheck                # check/framecheck.json and its sheet
python3 highlight.py sheets                    # 1 fps contact sheets of each window
python3 highlight.py bandscan                  # each band_top should cover the long-form's band
python3 highlight.py build                     # out/highlight/2026-12-01/
python3 highlight.py upload --privacy unlisted # refuses a file already uploaded, or a description over 5,000 bytes
```

## The 2026-11-28 edition: the alloy route, the real atomizer, what's new, the twin

Superseded by the 2026-12-01 edition (above), which is the same cut from round 18 plus the safety batch. Its script is
[`highlight.py` at b30f836](https://github.com/vertical-cloud-lab/byu-vcl/blob/b30f836/vertical-lab/highlight.py).
Asked for on PR #390 (2026-11-28, https://github.com/vertical-cloud-lab/byu-vcl/pull/390): "can we get this updated
with the most recent vertical lab progress across all of this repo (see all issue and PR comments via gh API) and DAL
(if applicable)? Re-uploaded to YouTube. Public with notify subscribers."

- The cut: [`out/highlight/2026-11-28/vertical_lab_highlight_2026-11-28.mp4`](../out/highlight/2026-11-28/vertical_lab_highlight_2026-11-28.mp4),
  3:37, 1280 × 720 at 30 fps, silent, 18 shots, a YouTube chapter for each. On YouTube, **public, subscribers
  notified**: [b3kamYpyCpo](https://www.youtube.com/watch?v=b3kamYpyCpo) (uploaded 2026-11-28 08:40 UTC, processed in
  HD). Its record (every part's times and source, the MP4's sha256, the upload) is
  [`highlight.json`](../out/highlight/2026-11-28/highlight.json), and the description as uploaded is
  [`youtube_description.txt`](../out/highlight/2026-11-28/youtube_description.txt). The first edition's unlisted
  upload (lnpVq8JvnJM) is untouched: the run's YouTube token can upload but not edit or delete.
- The stills: [`out/highlight/2026-11-28/stills/`](../out/highlight/2026-11-28/stills/), one 1280 × 720 PNG per shot,
  each the cut's own frame with its band; [`highlight_sheet.png`](../out/highlight/2026-11-28/highlight_sheet.png)
  puts them side by side.
- The script: [`highlight.py` at b30f836](https://github.com/vertical-cloud-lab/byu-vcl/blob/b30f836/vertical-lab/highlight.py)
  (`fetch`, `sheets`, `bandscan`, `build`, `upload`); the file on the branch now builds the 2026-12-01 edition.

### What "the most recent progress" was, and where it came from

All 271 issue and PR comments in this repo since 2026-11-18 were pulled through the API (every person's comment, each thread's
latest report and every video link in them), and DAL's since the same day.
What had happened since the first edition's round 15:

| Progress | Where | In the cut |
|---|---|---|
| Round 16's long-form, 1:31:05, 69 chapters: the alloy route's chapters 1, 2, 4, 5 and 7 re-rendered, and a person changing a vacuum liner (#371's check) | PR #318, [YWbplBXPC84](https://www.youtube.com/watch?v=YWbplBXPC84) (unlisted) | shots 1-7, 13, 18 |
| The PRs merged into #318 on 2026-11-20 and 11-23 and drawn in rounds 15-16: atomizer automation (#353), tray services and UPSs, Class D extinguishers (#379), floor cleaning (#369), the scale-up machines | PRs #353, #369, #379, #318 | shots 9-12, 14 |
| The atomizer's real runs: 10 logged from 2 Oct to 13 Nov, 5 aluminium and 5 630 bronze; Oct 27 and 28 sieved together, 1,015 g under 250 µm from 1,938 g charged | [DAL PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/286) | shot 8 |
| The digital twin, round 5 (488 runs, finished) and its two-year cut, with the floor-space comparison of PR #406 | PRs #405, #428, [Ty6njW-GF74](https://www.youtube.com/watch?v=Ty6njW-GF74) (unlisted preview) | shots 15-17 |
| Twin round 6 | PR #427, running on Actions | the end card only |
| Is the vertical lab worth it? | PR #410 (open) | the description only |

Left out: everything outside the vertical lab (the CubXL stir module, the deck keys, the toy drive, open science),
and twin rounds 3-4, which round 5 supersedes.

### The shots

| # | In the cut | Source | Caption |
|---|---|---|---|
| 1 | 0:00 | [round 16, 19:27](https://youtu.be/YWbplBXPC84?t=1167) | powder-doser's chain carousel v5 · A&D HR-202i balance · Specac Atlas Autotouch 15T vacuum press |
| 2 | 0:15 | [28:33](https://youtu.be/YWbplBXPC84?t=1713) | AMAZEMET rePowder ultrasonic atomizer, cut open for the pour |
| 3 | 0:27 | [47:41](https://youtu.be/YWbplBXPC84?t=2861) | Retsch AS 200 sieve shaker, in a downdraft enclosure |
| 4 | 0:39 | [52:27](https://youtu.be/YWbplBXPC84?t=3147) | Rigaku MiniFlex benchtop powder XRD, its housing drawn see-through |
| 5 | 0:52 | [1:00:08](https://youtu.be/YWbplBXPC84?t=3607) | Instron 68FM-100 · 3119-608 environmental chamber · AVE 2 video extensometer |
| 6 | 1:04 | [1:04:54](https://youtu.be/YWbplBXPC84?t=3894) | LECO PX500 grinder-polisher and its magazine of pre-loaded discs |
| 7 | 1:15 | [1:07:19](https://youtu.be/YWbplBXPC84?t=4039) | Hitachi TM4000PlusII tabletop SEM · Oxford Instruments AZtecOne EDS |
| 8 | 1:27 | [2brsz-90seg, 5:29 and 8:17](https://youtu.be/2brsz-90seg?t=497), real | The lab's own rePowder, 27 Oct 2026: 630 bronze molten, then atomizing; the sieved powder (DAL PR 286) |
| 9 | 1:37 | [37:44](https://youtu.be/YWbplBXPC84?t=2264) | The arm swaps the ultrasonic plate: the old one off its M8 stud, a W-coated plate on (#353) |
| 10 | 1:48 | [4:14](https://youtu.be/YWbplBXPC84?t=254) | Stäubli CombiTac dock: power, Ethernet, air, N2 and chilled water mate in a set order; each powered tray has a UPS |
| 11 | 1:59 | [9:00](https://youtu.be/YWbplBXPC84?t=539) | Amerex B570 Class D extinguishers, 30 lb of Super D: on every MiR250 in an 811 bracket, and at each powder station |
| 12 | 2:09 | [1:24:49](https://youtu.be/YWbplBXPC84?t=5089) | Unit 3 squeegees the floor on a Nilfisk CFM 118EXP explosion-proof vacuum's hose, then its camera checks the colour |
| 13 | 2:20 | [1:28:30](https://youtu.be/YWbplBXPC84?t=5310) | A person changes the 118EXP's liner: sealed in place, lifted out to the Al-family pail (round 16) |
| 14 | 2:31 | [1:18:56](https://youtu.be/YWbplBXPC84?t=4736) | EOS M 400-4: four lasers on one 400 x 400 mm build, two Sentinel-1 antenna brackets after RUAG's case study |
| 15 | 2:42 | [twin, 9:16](https://youtu.be/Ty6njW-GF74?t=556) | From day 161 the run's own bookings move the 3-D lab (seed 1 of 16) |
| 16 | 2:53 | [twin, 14:18](https://youtu.be/Ty6njW-GF74?t=858) | Copper 1.5-2.1x sooner in the automated lab with the funnel, 2x or more with BOFN or pKGFN; aluminium's first target a tie |
| 17 | 3:03 | [twin, 18:20](https://youtu.be/Ty6njW-GF74?t=1100) | The same 45 tray positions: 3,029 sq ft in the vertical lab against 6,192 laid out flat for robots |
| 18 | 3:14 | [1:30:36](https://youtu.be/YWbplBXPC84?t=5436) | The whole lab at speed, ending on the long-form's own "first year" card |

Shots 1-7 are the first edition's moments, found in round 16 through the two videos' `out/longform.json` (every clip
kept its length, so a moment's offset in its clip carries over), then trimmed to 11-13.5 s each so the update stays
near three and a half minutes. In and out points were checked against 1 fps contact sheets and ffmpeg's scene
detection: no shot starts or ends inside a cut or a dissolve.

### What it says, and what it doesn't

- **The real atomizer is real; nothing else is.** Shot 8 uses the excerpts of run k7m2q9 that round 16's chapter 2
  already cuts in (`out/footage/`, from [2brsz-90seg](https://youtu.be/2brsz-90seg)), and DAL's photo of its sieved
  powder. The figure is DAL's weighed one: the Oct 27 and 28 runs were sieved together, <63 µm 187.973 g and 64-250 µm
  827.063 g from 1,938.307 g charged ([DAL PR 286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/286),
  `atomizer-runs/2026-10-27-nab-k7m2q9/provenance.md`). The video's own YouTube title says Cu70/Ni30; DAL's run table,
  the jars and the long-form say 630 bronze (C63000), and the cut follows DAL.
- **Not claimed:** that the lab's own powder has been printed, that the route has run end to end, that the atomizer is
  running now (no runs since the Nov 13 collection cup failure, DAL #269), or that the twin is calibrated on the lab's
  record. The description says the twin's atomizer rates are design targets against a record of 10 runs in 43 days.
- **The twin's numbers are round 5's own**, as its two-year cut shows them: like for like, 16 runs an arm, with the
  ties shown as ties. DAL PR 293's audit of the round-2 video (stocked against unstocked, different optimizers) is why
  the cut quotes like-for-like figures only.
- **The floor-space shot is a design layout,** and PR #410's answer to "is the vertical lab worth it?" (at the twin's
  load the robots are 1-2 % busy, so transport doesn't bind; floor is the gain) is in the description, so the 51 %
  isn't read as the whole case.
- **Two sources are unlisted on the channel:** round 16's long-form and the twin's two-year preview. The description
  links both, which makes them reachable from a public video.

### How the shots were made

- **Cut from YouTube,** as the first edition was, since no render outlives its runner: round 16's 720p HLS stream
  (itag 232) and the twin's 1080p one (itag 270), scaled to 720p once when its window is cut. Fetched through the CubXL
  Pi's network over an SSH SOCKS tunnel, capped at 1.2 MB/s, nothing installed or written on the Pi: 46 MB of segments
  in all. The 1080p stream's segments answer with a redirect, so `fetch` follows them (`curl -L`).
- **The twin's frames are fitted, not covered:** scaled whole to 1142 × 642 above the band, on their own background,
  since their panels run to the frame's edges. Round 16's shots keep the long-form's picture and cover only its caption
  band, as before (`bandscan` measured its height in each).
- **The real lab's shot is composed:** the upright excerpts (406 × 720) at the left, the photo at the right, each under
  a red badge, the band below.
- **Cards:** a title card naming the four parts and an end card with the two full videos, the code and DAL, both in the
  long-form's card style. No sound, as before.

### Rebuilding it

```bash
cd vertical-lab
ssh -D 127.0.0.1:1080 -N -f "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME"   # or any lab Pi this run can reach
pip install "yt-dlp[default]"                                         # node is the JS runtime here
python3 highlight.py fetch --rate 1200K        # into $HIGHLIGHT_CACHE (default /tmp/vertical_lab_highlight)
python3 highlight.py sheets                    # 1 fps contact sheets of each window, to move in and out points
python3 highlight.py bandscan                  # round 16's shots: each band_top should cover the long-form's band
python3 highlight.py build                     # out/highlight/2026-11-28/
python3 highlight.py upload --privacy public --notify     # refuses a file already uploaded
```

With `highlight.py` as it was at b30f836 (the file now builds the 2026-12-01 edition). A shot's times are its
`t0`/`t1` in `SHOTS`, in seconds of its source; `still` picks its still.

## The first edition: round 15's alloy route (2026-11-25)

Asked for on PR #318 (2026-11-25, https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7175729752):
"Cut a 2 to 3 minute highlight of round 15's long-form: one shot from each chapter of the alloy route (charge, atomize,
sieve and print, powder checks, machining and tensile, sample prep, characterization), then the whole lab at speed,
with short captions naming each instrument. Upload it unlisted, and commit 8 full-resolution stills, one per chapter,
as PNGs on the branch."

- The cut: [`out/highlight/vertical_lab_highlight_r15.mp4`](../out/highlight/vertical_lab_highlight_r15.mp4), 2:42,
  1280 × 720 at 30 fps, silent. On YouTube, unlisted: [lnpVq8JvnJM](https://www.youtube.com/watch?v=lnpVq8JvnJM),
  with a chapter per shot; the record is in [`out/highlight/highlight.json`](../out/highlight/highlight.json) and the
  description in [`youtube_description.txt`](../out/highlight/youtube_description.txt).
- The stills: [`out/highlight/stills/`](../out/highlight/stills/), 1280 × 720 PNGs, one per chapter plus the whole lab;
  [`highlight_sheet.png`](../out/highlight/highlight_sheet.png) puts them side by side.
- The script: [`highlight.py`](../highlight.py) (`fetch`, `build`, `upload`, and `bandscan` to check the captions).

### Where it comes from

Round 15's chapter renders went with its runner (`out/r15/` is git-ignored, and only chapter 2's 720p render was
committed), so the shots are cut from the long-form as YouTube serves it:
[79FL6mTFSsI](https://www.youtube.com/watch?v=79FL6mTFSsI), 1:28:55, public. Its source file is 1280 × 720, so that is
the full resolution here too.

- **The stream:** YouTube's 720p HLS stream (itag 232, H.264 at 30 fps). It has the highest bitrate YouTube offers for
  this video: 0.88 Mbit/s on average over the segments fetched (YouTube lists up to 2.5), against 0.64 and 0.43 Mbit/s
  for the 720p DASH streams (H.264 and AV1). The stills still carry YouTube's compression.
- **Fetched through a lab Pi:** YouTube refuses player requests from GitHub's runners, so the fetch went through the
  CubXL Pi's network over an SSH SOCKS tunnel, capped at 1.2 MB/s for its Wi-Fi. Nothing was installed or written on
  the Pi. In all, a 240p copy of the whole video (58 MB) was fetched to choose the shots, and then only the 5.3 s
  segments of the 720p stream that cover them (77 segments, 45 MB).
- **Frame-exact cuts:** the segments carry the long-form's own timestamps. Seeking inside a transport stream drops the
  frames up to the next keyframe, which on the first try cost some windows up to 5 s. So each window is decoded from its
  first segment and trimmed on those timestamps. Each shot's in and out points were then set from 1 fps contact sheets
  and ffmpeg's scene-cut detection, so that no shot starts or ends inside a dissolve or a cut to real footage.

### The shots

| # | In the cut | Long-form | Caption: the instruments named | What happens |
|---|---|---|---|---|
| 1 | 0:04 | [18:59-19:19](https://youtu.be/79FL6mTFSsI?t=1139) | powder-doser's chain carousel v5 · A&D HR-202i balance · Specac Atlas Autotouch 15T vacuum press | The arm takes a 5N Al cup from the rack to the doser's shuttle; module 6 docks, tilts and doses Si onto the balance, cut open. |
| 2 | 0:24 | [28:02-28:19](https://youtu.be/79FL6mTFSsI?t=1682) | AMAZEMET rePowder ultrasonic atomizer, cut open for the pour | Both arms take the knobs of the plate's landing stage; the melt pours onto the vibrating plate and atomizes. |
| 3 | 0:40 | [47:11-47:29](https://youtu.be/79FL6mTFSsI?t=2831) | Retsch AS 200 sieve shaker, in a downdraft enclosure | The arm clamps the lid; the stack sieves, drawn see-through; each fraction is tinted under a legend, then grey again. |
| 4 | 0:58 | [51:54-52:14](https://youtu.be/79FL6mTFSsI?t=3114) | Rigaku MiniFlex benchtop powder XRD, its housing drawn see-through | The arm loads the zero-background holder; the door shuts; the scan; the pattern, badged computed, not measured. |
| 5 | 1:18 | [59:35-59:55](https://youtu.be/79FL6mTFSsI?t=3575) | Instron 68FM-100 · 3119-608 environmental chamber · AVE 2 video extensometer | A bar into the lower grip; the chamber cut away; the pull, its curve labelled illustrative; broken. |
| 6 | 1:38 | [1:04:23-1:04:39](https://youtu.be/79FL6mTFSsI?t=3863) | LECO PX500 grinder-polisher and its magazine of pre-loaded discs | The arm takes the 320-grit disc from the magazine onto the magnetic platen; the pistons press the mounts down. |
| 7 | 1:53 | [1:06:46-1:07:04](https://youtu.be/79FL6mTFSsI?t=4006) | Hitachi TM4000PlusII tabletop SEM · Oxford Instruments AZtecOne EDS | The conductive mount goes into the SEM's grounded holder cup; pump-down; a BSE image, badged illustrative. |
| 8 | 2:10 | [1:28:17-1:28:43](https://youtu.be/79FL6mTFSsI?t=5297) | Two 30 ft Kardex Shuttle XP 500s with 19 trays, the floor machines and two UR12e arms on MiR250s | Week by week, then month by month, to the first year's totals, then the long-form's own "first year" card. |

The arm in shots 1 and 3-7 is a UR12e on a MiR250, named at the right of each caption. Shot 5 is the chapter Sterling
called "machining and tensile": the wire EDM's cut comes earlier in the same chapter (about 56:35 in the long-form).
Shot 3 shows the sieving; the Aconity MIDI is loaded and prints at 50:00-50:43.

### What the cut changes, and what it keeps

- **The picture is the long-form's**, with its title bar, status panel and step counter, at the speed it was played
  there. Shot 8 is the long-form's own time-lapse, so the speed it states on screen still holds.
- **The captions:** each shot covers the long-form's caption band with a band in the same style. It gives the chapter,
  the instruments in the shot and, at the right, the arm. The long-form's sentence would be cut off mid-step. That band
  is two to four lines tall, so `bandscan` measures the highest it reaches in each shot (6 frames a second), and the new
  band covers that height for the whole shot: 78 px in four shots, 102 px in three, 126 px in shot 2. It comes off for
  the "first year" card, which has no band.
- **No sound.** The narration's lines don't start and stop with the shots, so it is left out.
- **Joins:** 0.5 s dissolves. A title card and an end card in the long-form's card style (`longform.card_image`); the
  end card points to the full video and to PR #318.
- **The stills** are the cut's own frames with their caption band, taken from the near-lossless window rather than
  from the final MP4, so they are compressed once (by YouTube), not twice.

### Rebuilding it

With `highlight.py` as it was at d349073 (the file now builds the 2026-11-28 edition):

```bash
cd vertical-lab
ssh -D 127.0.0.1:1080 -N -f "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME"   # or any lab Pi this run can reach
pip install "yt-dlp[default]"                                         # node is the JS runtime here
python3 highlight.py fetch                     # into $HIGHLIGHT_CACHE (default /tmp/vertical_lab_highlight)
python3 highlight.py bandscan                  # each shot's band_top should cover the long-form's band
python3 highlight.py build                     # out/highlight/
python3 highlight.py upload                    # unlisted; refuses a file already uploaded
```

A shot's times are its `t0`/`t1` in `SHOTS`, in long-form seconds; `still` picks its still.
