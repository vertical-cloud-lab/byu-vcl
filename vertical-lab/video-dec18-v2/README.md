# The Dec 18 video, v2 (issue 577)

A 2:50 video for an outside audience: why printable alloys are hard to find (W), how the lab finds them (H), the lab doing it (L), years of it (Y), and the close (C). The shot list, the narration and the on-screen text are in [`storyboard_v2.md`](storyboard_v2.md). [`shots_v2.json`](shots_v2.json) holds the same content and is the contract with the ORC session, which renders the 3D shots in Unreal and makes the final cut. This folder also makes a fallback cut on its own from PyVista frames: `fallback_v2.mp4`, on the draft release `vlab-video-dec18-v2-fallback`.

**All lab and twin results are simulated.** Each frame carries a tag: "Simulated" on lab and twin frames, "Real" on real photos and footage, "Render" on renders of reference parts.

## Files

| File | What it is |
|---|---|
| `storyboard_v2.py` | Writes `shots_v2.json` and `storyboard_v2.md`: 16 shots with times, pictures, cameras, on-screen text, narration and sources |
| `narrate_v2.py` | `narration_v2.wav` and `.srt`. Kokoro `af_heart` at speed 0.96, -16 LUFS, -1.5 dBTP. Every line is checked with `cringe-filter score -c any` (must score below 0, with no `lint` findings), then placed at its anchor; every line ends at least 0.5 s before its shot does. Where a line splits into two subtitle cues, the split sits in the line's pause; `--srt` redoes only the subtitles, from the WAV |
| `twin_v2.py` | `twin_v2.json`: the twin's numbers the video uses beyond v1's `twin_track.json` (the policy comparison, cost per alloy, evaluations per node) |
| `gfx_v2.py` | Drawing helpers: a supersampled RGBA canvas, the palette, the tags |
| `network_v2.py` | The hero graphic (H2): the eight-stage spine opening into the priced network, a model per node, then partial evaluation; also the small inset the lab shots use |
| `graphics_v2.py` | Every 2D picture: the W and H shots, the SEM frame, and the overlays on lab frames (tag, inset, part labels, day counter, counts, charts, number cards, end card) |
| `program_v2.py` | The lab and close-up shots, driven by v1's scene server (`../video-dec18/animatic.py serve`), and the camera path for each shot |
| `check_cams_v2.py` | Camera clearance for every frame, and the visible fraction of each highlighted station; results in `checks_v2.json` |
| `compose_v2.py` | Frames plus narration into `fallback_v2.mp4` and `contact_sheet_v2.jpg` |
| `assets/` | The opening's photos and renders, with sources and hashes in `credits.json` |
| `stills/` | Review stills: `gfx_*` (2D shots), `network_*` (H2), `lab_*` (3D shots) |

## Rebuild

```bash
cd vertical-lab/video-dec18-v2
python3 storyboard_v2.py && python3 narrate_v2.py && python3 storyboard_v2.py   # shots, narration, timings
python3 narrate_v2.py --srt                                                     # only the subtitles, from the WAV
git fetch origin claude/twin-round6 && python3 twin_v2.py                       # twin_v2.json (read with git show)

# lab frames: start v1's scene server, load the v2 program into it, render each lab shot's frames
cd ../video-dec18 && python3 animatic.py serve &                                # about 2 min to build the scene
python3 animatic.py send '{"cmd": "exec", "code": "import sys, importlib; sys.path.insert(0, \"<abs path>/video-dec18-v2\"); import program_v2 as P2; A.program = P2.ProgramV2(A, getattr(A.program, \"alpha0\", None))"}'
python3 animatic.py send '{"cmd": "render", "t0": 75.5, "t1": 115.3, "fps": 30, "out": "/tmp/v2/lab"}' 3600   # L1-L6b
python3 animatic.py send '{"cmd": "render", "t0": 120.5, "t1": 170.5, "fps": 30, "out": "/tmp/v2/lab"}' 3600  # Y and C
# camera checks, through the same server: C.run(A, ".../checks_v2.json", fps=10) with check_cams_v2 imported as C

cd ../video-dec18-v2 && python3 compose_v2.py --jobs 4                         # /tmp/v2/fallback_v2.mp4 + contact sheet
```

The scene server takes absolute paths, because its working directory is `vertical-lab`. A render defaults to 15 fps, so pass `"fps": 30`, and it skips frames that already exist unless it is sent `"overwrite": true`. L6c (115.3-120.5 s, the SEM image) has no lab frames. L frames take about 0.3 s each and wide frames about 1 s.

## Where the numbers come from

**The twin.** Round 6c on `claude/twin-round6` (PR 427) at `a9e1c1a`: tier 1b, five-year runs read to day 1095, stock rule `generous`, 16 seeds per arm, twin tree `619127a`. `../video-dec18/twin_track.json` (v1's file) and `twin_v2.json` both read these rows, so no two rounds are mixed. The arms slices are at commit `a3037bf`. GP-BO, which uses BoTorch's default GP, comes from the `saas` slices at commit `95bc361`. The run shown in the lab is replay seed 11, which `twin/like6.py`'s `median_seed` rule picks as the most typical seed overall.

| On screen | Value | Field |
|---|---|---|
| Evaluations per node (Y2) | Scheil 135 million runs (labeled "in-house HPC": the twin's background stream on the lab's 256 cores, 122,880 a day at 0.05 core-h each, not $10 booked calls), gas atomization 12 runs | `twin_v2.json` `node_counts`, seed 11, automated lab |
| Best aluminum alloy found (Y2, 135–141.5 s) | the median of 16 runs, over the middle 8 of 16 (25th–75th percentile); the medians cross the hardest target on days 242 and 253 | `twin_track.json` `band.*.best_so_far.aluminum` |
| Best copper alloy found (Y2, 141.5–147.5 s) | the same; the automated median crosses the hardest target on day 367 (C1's 349 is the median of the runs' own days), the conventional one never does | `twin_track.json` `band.*.best_so_far.copper` |
| Days to the first aluminum target, conventional lab (Y3) | network BO (pKGFN) median 204 days [IQR 170–341]; standard GP 264 [129–458]; heuristic 82 | `twin_v2.json` `policy_compare` |
| Alloys tested in 3 years (C1) | 1,579 against 197 (medians of 16) | `twin_track.json` `band.*.at_day_1096` |
| Cost per alloy, build-out included (C1) | $7,490 against $7,680 (medians of 16) | `twin_v2.json` `cost_per_alloy` |
| Days to the hardest copper target (C1) | 349 days, 16 of 16 runs, against 5 of 16 runs reaching it | `twin_track.json` `band.*.targets_by_day_1095.copper_T3` |

In the Y3 chart, the heuristic beats both BO arms. The chart shows it as a dashed line. The narration compares only the two BO arms ("two months before a standard one": 204 against 264 days).

**Network prices.** The prices are per run and are planning estimates. Where the twin models a step, the price is the twin's step cost; where it doesn't, the price is the talks' estimate. DAL's `partial_kgfn` carries no domain costs; its dollar table belongs to the nine-node BOFN demo, so none of these prices come from it.

| Node | On screen | Source |
|---|---|---|
| Scheil | $10 | twin, per call |
| AM module | $25 | twin |
| Ultrasonic atomization | $240 | twin, in-house lot (aluminum) |
| Gas atomization | $8k | twin, outside, $8,000 |
| Powder QC | $25 | twin, per lot |
| LPBF, here | $150 | twin, per build |
| LPBF, offsite | $1.3k | twin, about $1,273 paid |
| DED | $1.2k | twin, about $1,204 a session (outside) |
| Binder jet | $4k | talk estimate (not in the twin) |
| Single tracks | $410 | twin, pre-placed tracks |
| Thin walls | $440 | twin, small DED walls |
| 5 mm cubes | $200 | talk estimate (in the twin, they come inside a build) |
| ISO 52902 artifact | $500 | talk estimate (not in the twin) |
| E8 bars | $1.8k | twin, a 3-bar plate, about $1,760 |
| Density | $0 | twin: no fee |
| Microscopy | $100 | twin, sectioning, about $97.50 |
| Hardness | $0 | twin: no fee |
| Tensile | $300 | twin, about $301 |

**The opening.** NASA's printed RS-25 pogo Z-baffle is the "127 welds → 4" part; the NASA images are credited on screen and in `assets/credits.json`. The import reliance comes from USGS Mineral Commodity Summaries 2026, covering elements 80 % or more imported into the US in 2025. The composition count assumes 15 additions to aluminum, at most 5 wt % in all, in 0.1 wt % steps, which gives about 10^14 compositions. With 20+ print settings it is about 10^38. The ultrasonic and gas atomization figures (100–1,000 g against at least 50 kg per run; $300–1,500 against $8,000–25,000) are the talks' figures. The network prices ultrasonic atomization at the twin's $240 for an in-house aluminum lot, below the talks' $300–1,500 a run; the two come from different sources and were left as they are.

## What is real, simulated, or a stand-in

* **Real:** the NASA photos (W1); the lab's own ultrasonic atomizer pouring (H1, `nab_pour1.mp4`, run k7m2q9); the SEM image of the lab's Al 4047 powder (L6, `sem_c3k0n5_1.png`).
* **Render:** the reference-part renders (W1), from `vertical-cloud-lab/aerospace-am-reference-parts` at `561a5fa` (MIT).
* **Simulated:** every lab frame and every twin number.
* **Stand-ins in the 3D shots:**
  * The doser's spout and powder stream.
  * The close-up sets: the atomizer in cutaway, its spray and drips a seeded particle system slowed to a tenth of g; one build plate holding every print type, growing in 0.25 mm layers; the wire EDM cut; the tensile frame.
  * The sub-size E8 bar: a simplified dogbone, which necks and breaks at a scripted time. Its gauge and fillets are 104 slices of 0.5 mm, each scaled by a transform, so the bar is never re-meshed.
  * The ISO 52902 artifact, simplified.

## Checks

From `checks_v2.json`, 10 frames per second of every lab shot.

**Clearance.** A frame fails if the camera is inside a closed mesh or within 60 mm of a surface. Every shot passes.

| Shot | Nearest surface |
|---|---|
| L1 | 622 mm |
| L2 | 686 mm |
| L4 | 835 mm |
| L5 | 155 mm (the laser beam) |
| L6 | 149 mm (a grip; every frame at 30 fps after its retiming) |
| L3, Y1–Y3, C1, C2 | nothing within 300 mm |

C1 rises from high over the Shuttles and stays above 11 m. An earlier path passed 8.6 mm from the argon line.

**Visible fraction** of the highlighted station, from flat mask renders:

| Shot | Station | Median | Minimum | Share of the frame |
|---|---|---|---|---|
| L1 | the doser and the carrier | 0.81 | 0.63 | 16–20 % |
| L2 | the press | 0.96 | 0.91 | 40–42 % |
| L4 | the sieve stack | 0.96 | 0.96 | 2.5–7.6 % |

The close-up sets (L3, L5, L6) show only their subject, so they have no visible-fraction check.

**Arm collisions.** The repo's own collision audit (`collide.Auditor`, round 11 rules) ran on every frame of the shots with arms: L1, L2 and L4. Its results are in `checks_v2.json` under `arm_audit`.
* It found the press's shuttle passing through its guard in L2. The guard stayed down while the shuttle moved. The press now follows its own sequence from `alloy_charge.py`: guard up while the shuttle moves, down for the press. L2 now has no collisions.
* What remains is either intended or an artifact of the audit itself:
  * The stand-in powder stream entering its cups, and the sieve's powder fractions falling through each other. Both are intended.
  * v1's held carrier on tray B, 0.3 mm deep at 77.7 s. This is flagged only because the audit starts with the carrier already held, so it never sees the grasp from tray B.

**Narration.** Every line scores below 0 on `cringe-filter score -c any` with no `lint` findings (scores in `shots_v2.json`). No line reads on-screen text aloud.

**Narration against picture.** Each line's key words were timed from the pauses in `narration_v2.wav` (10 ms windows below 2 % of the peak), and the picture at those words was checked. Seven places showed the thing a sentence names one to two seconds before or after the words, and each was retimed so the picture lands with them:
* **L6.** The bar now breaks on "break" (114.1 s), where before it broke at 116.25 s. The real SEM image comes in on "a microscope" (115.3 s), where before it came in at 117.0 s.
* **Y2.** The chart is the best aluminum alloy found while the narration says both labs reach the aluminum targets at about the same time (135–141.5 s); the copper chart had been drawing there. Copper follows from "For copper".
* **H2.** The pan reaches the builds' and tests' prices while the narration says they "can cost a hundred times more" (55.9–58.7 s). Before, the prices arrived at about 60–61 s.
* **C1.** Each card is up while the narration names it: alloys tested during "tested about eight times as many alloys", cost per alloy during "each one cost about the same". The days to the hardest copper target, which the narration doesn't name, come first. Before, the cards ran about 2 s ahead.
* **W2.** The push into scandium starts on the word.
* **H1.** "~40 kHz" shows during "a vibrating plate", the batch sizes during "Gas atomization needs a large melt", and the prices during "for every composition". Before, each came one sentence early.
* **L5.** The part labels start during "and each shape feeds its own measurement" (102.0 s), 1.28 s each. Before, they started at 103.5 s, after the sentence ended, and ran in silence.

**Every frame of the cut.** Each lab frame is checked against its render outside the overlays. A fade added in r2 once blanked every lab frame composed after it; r3 and r4 carry that bug, and the release notes mark them. The whole cut is also scanned for near-uniform frames and for frame-to-frame jumps. Every jump is at a planned cut or fade. From 135.0 s to the end card, the charts and cards share one right-hand panel (`right_panel` in `graphics_v2.py`), so the panel never thins to the bright lab between them. No corner tag shows on an empty or dark frame: H2's comes in with its first box (46.8 s) and Y1's with its picture (120.5-121.1 s). Y1 and Y2 share one day counter, since the picture and the day run on through 128.5 s; before, it blinked off for 0.6 s there. W2 now dips to dark as W3 comes up (21.7-22.0 s; it had cut straight from the table to black), and W3's dots crossfade into the haze (29.15-29.55 s). Before, the dots stopped at about 30,000 while the haze came in at 5 %, so one frame at 29.57 s dropped to near-black. From a first-viewer review of r14 (r15): the gradient band behind the opening title and the SEM caption is drawn in one pass (as 24 strips overlapping by a pixel it striped the photo every 14 px); the Meltio cell's panels sit 8 mm above its frame (`program_v2.py`; they z-fought from the high wide, so a black rim flickered on the nearest box over 127-155 s); the right-hand panel comes up at 134.0 s, before the camera's reframe shows the empty space beyond the room; H1's footage plays at 0.49x so it never loops (it jumped back at 43.9 s); "~40 kHz" sits under the horn, clear of the divider; "LPBF, offsite" (was "LPBF, outside", which ran into its price); and the video no longer carries a subtitle track: an MP4's only subtitle track is always enabled, and players that show it cover the numbers. `narration_v2.srt` ships beside the video instead.

**Time-lapse.** Y2's clock runs one simulated day per second for days 100–103, so each night reads as a night, then speeds up exponentially to day 1095 at 155.5 s. Day and night is at full strength while a day lasts at least a second, fades out once a day lasts half a second or less, and from about 135 s becomes a steady dusk wash, so the lighting never flickers faster than 2 Hz. (v1's rule ran day and night down to 3 frames a day, which would have flickered at about 4 Hz here.) The day counter stops when the count panel appears, and the panel's callouts say "in 3 years", because they are three-year totals.

## Not done

* The sample archive filling during the time-lapse (Y2). In this lab, the archive is the storage stations (`J0_storage`, `S0_storage`: aluminum and copper racks, bins, drawers) on trays inside the Shuttles. The high wide can't see inside the towers, so showing it would take a cutaway or a second camera.
* Left as they are from the first-viewer review of r14:
  * The best-alloy charts (Y2) have no y-axis label. The value is the twin's 0–1 utility of the best new alloy; the hardest targets are 0.75 (aluminum) and 0.71 (copper).
  * Ultrasonic atomization is $300–1,500 a run in H1 (the talks' figure) but $240 in the network (the twin's in-house aluminum lot).
  * The real SEM image (L6) is the lab's Al 4047 powder, while the narration speaks of "the structure behind each result".
  * The opening title crosses the engineer's face in NASA's photo. The network keeps its process names (CALPHAD, Scheil, LPBF, DED, E8) with no glossary.
  * In L2 the press's ram travel is small at that distance, so most of the motion reads as the puck appearing.
  * There is no music, so the narration's two pauses (about 17.8–22.5 s and 103.5–108.8 s) are silent.
