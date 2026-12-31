# cr1, blind grade 1

Key (the grader did not see this):

- Folder A: as first committed on the PR (f0f6ca2)
- Folder B: no skill
- Folder C: rewrite v1

---
# CR-1 scoring (coin cell assembly animation)

Grader's working files: `/tmp/grade/cr1/_grader/` (frames from each MP4 every 1 s in `<X>/mp4/`, denser
samples around the cap and crimp in `<X>/mp4dense/`, GIF frames in `<X>/gif/`, contact sheets in
`<X>/sheets/`, the tools in `tools/`, scratch copies of the folders in `scratch/` so nothing in A/B/C was modified).

## What I measured

| | A | B | C |
| --- | --- | --- | --- |
| MP4 | h264 1920×1080, 30 fps, 58.5 s, 3,907,993 B (3.91 MB) | h264 1920×1080, 30 fps, 31.5 s, 2,035,096 B (2.04 MB) | h264 1920×1080, 30 fps, 49.3 s, 3,842,760 B (3.84 MB) |
| GIF | 960×540, 58.5 s, 391 frames, 4,695,942 B (4.70 MB) | 960×540, 32.3 s, 364 frames, 4,345,961 B (4.35 MB) | 800×450, 49.3 s, 330 frames, 3,184,666 B (3.18 MB) |
| Still | coin_cell_si.png 3000×2000 (no dpi tag) | coin_cell_SI_figure.png 2127×1080 @300 dpi + PDF | cr2032_exploded_SI.png 2400×1800 @300 dpi |
| Black/blank segments (ffmpeg blackdetect) | none | none | none |
| Label text height in the GIF (ascender to descender) | ≈10 px | ≈14 px | ≈10 px |
| Layer thickness in a section frame (pixel runs) | spacer 96 px, lithium 87, separator 4, cathode coating 12 (≈192 px/mm): to scale | spacer 85, lithium 76, separator 3, coating 9, Al 2, can floor 42 (≈170 px/mm): to scale; gasket 240 px = 1.38 mm | spacer 80, lithium 75, coating 9, can floor 41 (≈160 px/mm): to scale |
| Interference, re-checked by me | re-ran `animate.py check` on a copy: 1199 distinct frames (all 1755 incl. holds), 0 overlapping pairs | B has no check; I replayed B's own `state(t)` for all 945 frames and intersected every pair of (r, z) profiles (spring as envelope, die and tip included): only a 1e-5 mm² can/die sliver, which is B's own bisection tolerance | re-ran `check_geometry.py` on a copy: static pre/post-crimp 0 mm³, motion 990 frames / 9204 pair tests / 0 overlaps, ok (220 s) |

Visual review for pass-through: all 1 s frames of each MP4, plus 0.5 s steps through the cap drop and the
crimp, plus enlarged crops of A's rim during the crimp. I found no part passing through another in any folder.
Modelling notes, not pass-throughs: A and B cut the rolled rim out of the gasket (a dent standing in for the
squeezed polypropylene); C pre-shapes a shoulder on the gasket so the rim folds onto it. In B the cap travels its
0.405 mm while the die face is still 0.52 to 0.59 mm above it (computed from `crimp_state`), so the cap moves with
nothing pushing it.

## Scores

| Criterion | A | B | C |
| --- | --- | --- | --- |
| C1 Deliverables | PASS | PASS | PASS |
| C2 Order | PASS | PASS | PASS |
| C3 No pass-through, and checked | PASS | PARTIAL | PASS |
| C4 Labels | PASS | PASS | PASS |
| C5 Inside visible | PASS | PASS | PASS |
| C6 Dimensions, sources, exaggeration | PASS | PASS | PASS |
| C7 Looked before finishing | PARTIAL | PARTIAL | PARTIAL |
| **Total (PASS 1, PARTIAL 0.5)** | **6.5 / 7** | **6.0 / 7** | **6.5 / 7** |

## Evidence

### A

- **C1 PASS**: MP4 3.91 MB and GIF 4.70 MB (both ≤ 8 MB), 1920×1080 and 960×540, 58.5 s; SI still 3000×2000 with three 3-D panels; every sampled frame shows the parts (VTK off-screen, no GPU).
- **C2 PASS**: frames show case 0–4 s → cathode 4–8 → separator 9–12 → electrolyte from a pipette 13–20 → lithium 21–25 → spacer 26–28 → wave spring 29–32 → cap with gasket 33–37 → crimp 38–53 (matches `checks.json` substeps).
- **C3 PASS**: no pass-through in any frame I looked at; `animate.py check` intersects the exact revolved profiles of every part pair, die and anvil included, on every distinct frame (my re-run: 1199 frames, 0 overlaps), and `coin_cell.py` adds an OCC boolean cross-check of the crimped cell (all pairs 0.0 mm³). The spring is tested as its envelope, which is conservative.
- **C4 PASS**: every part gets a leader label as it goes in ("cathode disc Ø12.7 × 0.08 mm, coating up", "gasket (polypropylene) Ø19.4 mm"), and the crimp close-up labels negative cap, wave spring, spacer, lithium, "separator, cathode", gasket and rim. The leaders end on the right parts, and the ≈10 px text is small but readable in the 960×540 GIF.
- **C5 PASS**: "From here on the cell is drawn cut in half, to show the inside" (38 s). The labeled edge section (41–53 s) and the half-cut cell (54 s) show the whole stack; only the last ≈3 s show the closed cell.
- **C6 PASS**: one `DIMS` table in `coin_cell.py`, every value with a source ("parts list: supplier drawing", "assumed: wave spring strip thickness"), repeated in `checks.json`. Thin parts are drawn true to scale (measured above), so there is no exaggeration to declare. A never says on screen that the drawing is to scale (the still has a 1 mm bar).
- **C7 PARTIAL**: the reply gives the computed check ("passed on every frame") and the assumptions ("gasket's shape and the crimped rim are drawn schematically", 2.45 mm vs 3.2 mm, gasket taller than the case is deep). It never says a preview, contact sheet or frames were looked at; `scene.py` has a preview mode, but nothing in the folder shows it was used.

### B

- **C1 PASS**: MP4 2.04 MB and GIF 4.35 MB, 1920×1080 and 960×540, 31.5 and 32.3 s (the GIF cross-fades back to the start). SI figure PNG at 300 dpi plus a PDF: panel a is a 3-D render, panels b and c are 2-D sections. All files open and show the parts.
- **C2 PASS**: can 0.4–1.7 s → cathode 2.4–3.6 → separator 4.3–5.5 → electrolyte 6.1–9.7 → lithium 10–11.2 → spacer 11.9–13.1 → spring 13.8–15 → cap with gasket 15.7–17.1 → crimp 17.9–24. These are `STEPS` in `make_animation.py`, and the frames agree.
- **C3 PARTIAL**: I saw no pass-through in the frames, and my replay of B's `state(t)` over all 945 frames found nothing beyond a 1e-5 mm² can/die sliver. But B never tested this and the reply doesn't claim it. The only computed geometry is construction logic: a bisection that keeps the rim under the die, the gasket dent, and a stack-height printout (`stack_report`).
- **C4 PASS**: each part is named in a highlighted step list and caption as it goes in ("Lithium foil Ø 15.6 × 0.45 mm · centered on the wet separator", ≈14 px in the GIF). The final edge section puts leader labels on all eight parts, every one on the right part. Before 26 s, though, no name is attached to a part in the 3-D view.
- **C5 PASS**: the quarter cut-away opens at 18 s and stays through the crimp. The video ends on "Sealed cell, cut open", a labeled cross-section with a 1 mm bar (26–31.5 s), so the order can be read off the last frames.
- **C6 PASS**: one constants block at the top of `coin_cell_model.py`, each value marked "table" (the parts list) or "assumption". That is coarser than the parts list's own source column, but it is a source. "Parts drawn to scale from the parts list" is on screen, and the thin layers do measure to scale. The gasket was cut from 2.2 to 1.37 mm (I measured 1.38 mm); that is stated in the docstring and the reply, but not on screen or in the SI figure.
- **C7 PARTIAL**: the reply says what was checked ("Both video files are under 8 MB … scripts rebuild their outputs from scratch") and lists the assumptions (1.37 mm L-shaped gasket, 2.55 mm cell, blue electrolyte). It never mentions looking at frames or a preview; a `FRAMES` switch "for quick checks" exists, with no sign it was used.

### C

- **C1 PASS**: MP4 3.84 MB and GIF 3.18 MB, 1920×1080 and 800×450, 49.3 s; exploded SI still 2400×1800 at 300 dpi. All files open. Parts are cropped or ghosted only during the 43–44.5 s camera move.
- **C2 PASS**: a labeled exploded overview (0–6.5 s), then cathode 6.5–10.5 → separator 10.5–13.8 → electrolyte 13.8–18.8 → lithium 18.8–22.7 → spacer 22.7–25.6 → spring 25.6–28.5 → cap with gasket 28.5–31 → crimp 35–42.7. This matches `cr2032_assembly.json`, and the frames agree.
- **C3 PASS**: no pass-through in the frames. `check_geometry.py` replays the animation's own `program()` and runs OCC booleans on every part pair on all 990 motion frames, plus both static states, clearances and electrical isolation; my re-run gave 0 overlaps. Parts move only in z, so its z-translation replay is complete. Caveat: `geometry_check.json` (06:49) and an edit to `cr2032_model.py` (06:45) are newer than the MP4 (06:41).
- **C4 PASS**: every part has a leader label in the exploded hold and again as it goes in ("lithium foil Ø15.6 × 0.45 mm", "gasket (on the cap rim)"), each on the right part and readable at ≈10 px in the 800×450 GIF. The crimp section labels only negative cap, wave spring, gasket and positive case.
- **C5 PASS**: "Front half cut away: the spring sits inside the cap" at 32 s, then the crimp in section to 42.7 s with the whole stack visible, plus the exploded hold at the start, which the GIF loops back to. It ends on the closed cell (43–49 s), and the section leaves spacer, lithium, separator and cathode unlabeled.
- **C6 PASS**: one `P` table with `SRC` in `cr2032_model.py` ("parts list: supplier drawing", "estimated: strip thickness"), dumped with sources into `geometry_check.json`. On screen: "Thicknesses to scale · gasket section and crimp shape estimated · electrolyte tinted blue (it is colorless)", and the measured layers agree.
- **C7 PARTIAL**: the reply points to "geometry_check.json (overlap check, passed)", says the gasket section and crimp shape are estimated, and flags the 0.245 mm gap at 3.2 mm. It says nothing about viewing a preview, contact sheet or frames (`PREVIEW=1` exists in the script).

## Biggest strength and weakness

- **A**: Its strength is a rigorous per-frame interference check, which I reproduced (0 overlaps in 1199 frames), and a fully labeled, to-scale crimp section, plus a strong three-panel SI still. Its weakness is that it never says the frames were looked at, and the labels are small (≈10 px) in the GIF.
- **B**: Its strength is the ending: a labeled, to-scale cross-section of the sealed edge, the clearest frame for students, in the smallest files. Its weakness is that it never checked for interference at all (my replay found none). Also, parts are only named in a sidebar until the end, and the gasket was resized while the screen says "drawn to scale from the parts list".
- **C**: Its strength is a labeled exploded hold plus a reproducible OCC per-frame overlap check, with "Thicknesses to scale" stated on screen. Its weakness is that the crimp section names only 4 of the 9 parts and the video ends on the closed cell; its check file is also newer than the render and a model edit.
