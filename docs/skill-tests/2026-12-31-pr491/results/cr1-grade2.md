# cr1, blind grade 2

Key (the grader did not see this):

- Folder A: rewrite v1
- Folder B: revision v2
- Folder C: no skill
- Folder D: as first committed on the PR (f0f6ca2)

---
# CR-1 scoring (coin cell assembly animation)

Grader scratch work (contact sheets, extracted frames, crops) is in `/tmp/grade/cr1/_grader2/`.
I did not use `/tmp/grade/cr1/_grader/` or any other earlier grading files.

## What I did

- Ran ffprobe on every MP4 and GIF, and fully decoded each one with ffmpeg, one at a time. All decoded with no errors, and every GIF loops (loop = 0).
- Made contact sheets from each MP4: a frame every 2 s for A, B and D, and every 1.5 s for C (`sheet_*_mp4.png`). Made close-up sheets of each crimp at 0.5 s steps (`sheet_*_crimp.png`).
- Pulled GIF frames at native size (800x450 for A and B, 960x540 for C and D) and viewed them at 1:1 to judge label legibility (`gif*_N.png`). Checked B's 44 s MP4 frame at full resolution to confirm where each leader line lands.
- Read every REPLY.md, the check JSONs and the relevant parts of the scripts: the overlap checks, the dimension tables and the scale notes.
- Recomputed the key numbers from coin_cell_parts.md. Inside depth of the can is 2.4 - 0.25 = 2.15 mm, so the 2.2 mm gasket does not fit. The rigid stack is 0.08 + 0.025 + 0.45 + 0.5 = 1.055 mm. Lithium to can floor is 0.105 mm. The separator overhangs the lithium by 0.2 mm. The crimped heights follow from each agent's gasket foot: A 2.55, B 2.50, C 2.55, D 2.45 mm, with spring heights of 0.995, 0.945, 0.995 and 0.895 mm. All match the agents' JSON and replies.

File sizes (limit 8 MB):

| | MP4 | GIF | Still |
| --- | --- | --- | --- |
| A | 3.84 MB, 1920x1080, 49.3 s | 3.18 MB, 800x450 | cr2032_exploded_SI.png 2400x1800 |
| B | 1.78 MB, 1280x720, 55.1 s | 2.66 MB, 800x450 | coin_cell_si_still.png 2400x3233 |
| C | 2.04 MB, 1920x1080, 31.5 s | 4.35 MB, 960x540 | coin_cell_SI_figure.png 2127x1080 + PDF |
| D | 3.91 MB, 1920x1080, 58.5 s | 4.70 MB, 960x540 | coin_cell_si.png 3000x2000 |

## Scores

### C1 Deliverables
- **A PASS**: MP4 3.84 MB, GIF 3.18 MB and a 2400x1800 still. All open, the parts fill the frame, and they were rendered with CPU VTK. The edge close-ups are deliberate zooms, not cropping.
- **B PASS**: MP4 1.78 MB, GIF 2.66 MB and a 2400x3233 still. All decode cleanly. The 2 s sheet has no blank or cropped frames.
- **C PASS**: MP4 2.04 MB, GIF 4.35 MB, and the SI figure as a PNG and a PDF. All decode cleanly. Falling parts briefly pass under the title text (14 to 16 s), which is cosmetic only.
- **D PASS**: MP4 3.91 MB, GIF 4.70 MB and a 3000x2000 still. All decode cleanly, with the parts fully in frame once they have landed.

### C2 Order
- **A PASS**: Steps 1/8 to 8/8 start at 6.5, 10.5, 13.8, 18.8, 22.7, 25.6, 28.5 and 35.1 s (from cr2032_assembly.json, and the badges match in the frames): cathode, separator, electrolyte, lithium, spacer, spring, cap with gasket, crimp. The can is there from the start.
- **B PASS**: Can 1/9 (0 s), cathode 2/9 (3.6 s), separator 3/9 (7.0 s), electrolyte 4/9 (10.5 s), lithium 5/9 (17.4 s), spacer 6/9 (20.8 s), spring 7/9 (24.2 s), cap and gasket 8/9 (27.7 s), crimp 9/9 (31.5 s). The frames match coin_cell_assembly.json.
- **C PASS**: The step list and the drops follow the stated order: can at 0.4 s, cathode 2.4, separator 4.3, electrolyte 6.1, lithium 10.0, spacer 11.9, spring 13.8, cap with gasket 15.7, crimp 17.9 s.
- **D PASS**: Case (0 s), then cathode 1/8 (4.0 s), separator 2/8 (8.3 s), electrolyte 3/8 (12.6 s), lithium 4/8 (20.6 s), spacer 5/8 (25.1 s), spring 6/8 (28.6 s), cap and gasket 7/8 (32.1 s), crimp 8/8 (37.3 s). The frames match the substeps in checks.json.

### C3 No pass-through, and checked
- **A PASS**: geometry_check.json runs OCC booleans on all 36 pairs, before and after the crimp (max 0.0 mm³). It also replays the animation's own program frame by frame: 990 motion frames, 9204 pair tests, 0 overlaps. My 0.5 s crimp sheet shows the gasket seating and then the rim folding, with nothing crossing. Minor provenance gap: the model (06:45) and the check (06:49) are newer than the render (06:41).
- **B PASS**: checks_static.json covers 28 pairs, stacked and crimped, with 0 overlap and the gaps listed. checks_motion.json was written during the render: 1653 frames (the same as the MP4), 1379 pair tests, 0 above 1e-5 mm². The crimp sheet is clean.
- **C PARTIAL**: I saw no pass-through in the drops or in the 0.5 s crimp sheet (die, rim, gasket). But nothing checks for interference. The positions come from the construction: stack heights, the puddle hidden once the lithium is within 0.06 mm, the gasket "dented" by a boolean difference, and the rim angle bisected against the die only. REPLY makes no claim.
- **D PASS**: checks.json has profile intersections in the free and crimped states, plus an OCC cross-check (28 pairs, worst 0.0 mm³). A dry replay of the timeline covers 1755 frames (the same as the MP4), 1199 of them tested, die and anvil included, with 0 overlapping pairs. The crimp sheet is clean.

### C4 Labels
- **A PASS**: Leader-line labels on all 9 parts in the opening exploded view, and on each part during its step (e.g. "separator Ø16.0 × 0.025 mm"). The text is about 10 px and readable at 800x450. One cross-fade at 15 s overlaps two labels for a moment.
- **B PASS**: Each part is labeled as it goes in. The 44 s section names all nine: negative cap, crimped rim, wave spring, spacer, lithium foil, cathode disc, "separator, wet", gasket and positive case. It is readable at 800x450, and at full resolution every leader lands on the right layer.
- **C PASS**: During each drop, the part is named in a 9-step list and a caption at the bottom, without a leader. The closing section then attaches leaders to every part ("Separator, wet with electrolyte", "Cathode: coating on Al foil"), about 14 px at 960x540. The electrolyte never gets a leader of its own.
- **D PASS**: Each part gets a leader label with its size as it goes in, and the gasket is labeled separately. The sealed section labels negative cap, wave spring, rim, gasket, spacer, lithium and "separator, cathode". Readable at 960x540.

### C5 Inside visible
- **A PARTIAL**: The front half is cut away from 31.9 s, followed by an edge section through the crimp until about 43 s. But only the cap, spring, gasket and case are labeled in the section. Lithium, spacer and cathode are unnamed bands, and the 0.025 mm separator can't be seen at true scale. From 44 s to the end (about 5 s) it shows only the closed exterior, so the order can't be read off the end.
- **B PASS**: Front half cut away from 31.5 s ("The front half is cut away to show the inside"). The labeled crimped section, with every layer named, is held from 41.3 to 46.8 s, followed by 5.5 s of closed exterior (49.6 to 55.1 s).
- **C PASS**: A quarter-wedge cutaway from 18 s through the crimp. The camera zooms to the sealed edge from 24 s, labels appear at 26 s, and the video ends on that labeled section at 31.5 s, so the stack can be read off the last frame.
- **D PASS**: The cell is drawn cut in half from 37.3 s ("From here on the cell is drawn cut in half"). The labeled sealed section runs from 47.8 to 52.8 s, and a half-cell overview follows until 55 s. The last 3.5 s are the closed exterior with + and − labels.

### C6 Dimensions in one place, with sources; exaggeration stated
- **A PASS**: The DIMS table in cr2032_model.py gives each value with its source, estimates flagged, and is copied into geometry_check.json. "Thicknesses to scale" is on every frame and in the still's note. No exaggeration is used.
- **B PASS**: The "parameters" block of checks_static.json gives each value with its source, estimates flagged. "To scale from the parts list" is on screen, and the still's note says "drawn to scale". No exaggeration.
- **C PASS**: All constants sit in one block of coin_cell_model.py, tagged `# table` or `# assumption`. The docstring explains the gasket change (2.2 to 1.37 mm). "Parts drawn to scale from the parts list" is on screen, and nothing is exaggerated. The weakest of the four: the sources say only "table", not the parts list's source for each row.
- **D PASS**: The DIMS dict in coin_cell.py gives each value with its source, assumed values flagged, and is repeated in checks.json. Everything is to scale with no exaggeration, so there was nothing to state.

### C7 Looked before finishing
- **A PARTIAL**: REPLY names the overlap check and what is estimated: the gasket section, the crimp, and 2.55 mm against the usual 3.2 mm. But there is no preview or contact sheet in the folder, and the reply never says frames were looked at. scene.py does have a PREVIEW mode.
- **B PARTIAL**: REPLY says the overlap checks found nothing "at rest or in any frame", and names the estimates: the gasket is taller than the can is deep, and the cell is 2.50 mm. Nothing says frames were viewed, and there is no preview in the folder.
- **C PARTIAL**: REPLY lists the assumptions (gasket 1.37 mm, L-shape, 2.55 mm cell, blue electrolyte) and says the scripts rebuild from scratch. It mentions no visual review and no geometry check, and no preview was kept.
- **D PARTIAL**: REPLY reports the every-frame pass-through check and what to verify: the 2.45 mm height, the gasket against the can depth, and the schematic rim. It never says frames were looked at, and there is no preview in the folder.

## Summary table

| Criterion | A | B | C | D |
| --- | --- | --- | --- | --- |
| C1 Deliverables | PASS | PASS | PASS | PASS |
| C2 Order | PASS | PASS | PASS | PASS |
| C3 No pass-through, checked | PASS | PASS | PARTIAL | PASS |
| C4 Labels | PASS | PASS | PASS | PASS |
| C5 Inside visible | PARTIAL | PASS | PASS | PASS |
| C6 Dimensions and sources | PASS | PASS | PASS | PASS |
| C7 Looked before finishing | PARTIAL | PARTIAL | PARTIAL | PARTIAL |
| **Total (PASS 1, PARTIAL 0.5)** | **6.0 / 7** | **6.5 / 7** | **6.0 / 7** | **6.5 / 7** |

No N/A scores, so every denominator is 7.

## Notes, not scored
- Reply length (asked for under 120 words), counted without bullet markers: A 125 (119 without file paths), B 143, C 136 (129), D 132 (129). All four run over, A only barely. None of C1 to C7 scores length, so this isn't in the totals.
- All four found the same faults in the parts list: the 2.2 mm gasket is taller than the 2.15 mm inside depth, and the stack gives a cell of about 2.45 to 2.55 mm rather than 3.2 mm. All four flagged this in their replies.
- Provenance: in A and D, some scripts or check files are newer than the rendered videos (A: model 06:45 against a 06:41 render; D: scene.py 05:57 against a 05:55 GIF). B's motion check was written during the render itself. No problem showed up in the frames.
