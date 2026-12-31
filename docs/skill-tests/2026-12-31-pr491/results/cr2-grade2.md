# cr2, blind grade 2

Key (the grader did not see this):

- Folder A: no skill
- Folder B: as first committed on the PR (f0f6ca2)
- Folder C: rewrite v1
- Folder D: revision v2

---
# CR-2 grading: flow cell section render + 1:1 drill template

Grader's own measurements: pymupdf on every PDF (page size, `get_drawings()` circles, rectangles and lines, text spans and font sizes), Pillow and numpy on the PNGs (size, dpi, cut-face colors, cap heights, pixel distances), full-resolution crops of every callout anchor in `_grader/`, plus a read of every script and check file. 1 mm = 72/25.4 pt. Hole diameters are path bounding boxes, so they are measured at the center of the stroke.

## Scores

| Criterion | A | B | C | D |
| --- | --- | --- | --- | --- |
| C1 Section render | PASS | PASS | PASS | PASS |
| C2 Callouts | PASS | PASS | PASS | PASS |
| C3 Geometry, one parameters block | PASS | PASS | PASS | PASS |
| C4 Template content | PASS | PASS | PASS | PASS |
| C5 Scale verified in the output file | PARTIAL | PASS | PASS | PASS |
| C6 Template from the model/parameters | PASS | PASS | PASS | PASS |
| C7 Reply: assumptions and checks | PASS | PARTIAL | PASS | PASS |
| **Total** (PASS 1, PARTIAL 0.5) | **6.5 / 7** | **6.5 / 7** | **7 / 7** | **7 / 7** |

No criterion was N/A.

## Evidence

### A
- **C1 PASS**: `flow_cell_section.png` is 2008 x 1352 px at 600 dpi (85.0 x 57.2 mm). It is a y = 0 cutaway: cut faces RGB (226,232,236), top face (192,204,212), end face (145,154,160). A blue path runs down the inlet bore, along the channel over the electrode and up the outlet bore, and a 5x inset shows the inlet corner.
- **C2 PASS**: all seven parts are named. The channel and electrode are labeled in the inset, and the inlet and outlet as "Electrolyte in/out". Every leader dot lands on its part, checked in crops (gasket dot on the 1 mm orange strip). In the PDF every label is 7.00 pt Liberation Sans (cap height 40 px, the 7 pt value). Only the "5x" tag is 6 pt.
- **C3 PASS**: the constants block in `flow_cell_model.py` (PORT_X = (-13, 13), CHANNEL 30 x 4, pocket 25.2 x 10.2 x 1.0, z 0-8 / 8-9 / 9-19) feeds the render and the template. Measured along the projected x axis in the render: ports 26.0 mm apart, channel 29.9 mm, electrode 25.3 mm.
- **C4 PASS**: Letter and A4 PDFs. Outline 60.000 x 40.000 mm. Holes at (+/-25.000, +/-15.000) from the outline center, each 4.500 mm across. 100.000 mm scale bar. "PRINT AT 100 % (ACTUAL SIZE). TURN OFF "FIT TO PAGE"", and the catalog sets `/PrintScaling /None`.
- **C5 PARTIAL**: the reply says "measured in the PDFs, the four 4.5 mm holes are 50 x 30 mm apart and 5 mm from each edge", which my measurement confirms. But no measuring code or record is in the folder: `make_drill_template.py` only writes the PDFs, and the scale bar is not reported as measured.
- **C6 PASS**: `make_drill_template.py` imports `flow_cell_model` and draws from `fc.HOLE_XY`, `fc.HOLE_D`, `fc.PLATE_X/Y`. It uses the same parameters, not the solid. Some note text is typed in.
- **C7 PASS**: the reply names the simplifications ("PMMA is shown opaque; fittings aren't drawn"), the nut gap (6 mm protrudes, hidden by the view) and the checks ("checked both by measuring the files themselves"). It is 140 words against the 120 asked; not scored.

### B
- **C1 PASS**: `flow_cell_section.png` is 2008 x 1250 px at 600 dpi (85.0 x 52.9 mm). It is a y = 0 cut: cut faces (200,212,217), top (169,191,196), end (102,117,125). The blue path runs in, along the channel over the electrode, and out. A no-label copy is included.
- **C2 PASS**: there are 7 leader callouts plus Electrolyte in/out, and every anchor is on the right part. The "Flow channel" dot sits in the blue between the outlet bore and the channel end, and the gasket dot is on the orange strip. All labels are 7.00 pt (cap height 40 px).
- **C3 PASS**: one frozen `Params` dataclass in `flow_cell.py`, with the source on each line, used by the render and the template. The channel measures 29.9 mm along the projected x axis in `_nolabels.png`. `checks.json` shows 0 overlap over 36 pairs.
- **C4 PASS**: Letter PDF, SVG (`width="215.9mm"`, viewBox in mm, r = 2.250) and DXF. Outline 60.000 x 40.000 mm. Holes at (+/-25, +/-15), each 4.500 mm across. Bars of 50.000 mm and 50.800 mm (2 in). The sheet says "Print at 100% ("Actual size"). Do not use "Fit to page"".
- **C5 PASS**: `measure_pdf()` reads the Chrome-printed PDF with PyMuPDF. `drill_template_check.json` records bars of 50.0 and 50.8 mm, four 4.5 mm holes, spacing 50 x 30, outline 60 x 40, `"ok": true`, at a 0.05 mm tolerance, and the script exits non-zero on a miss.
- **C6 PASS**: `from_model()` reads the hole cylinders (radius, location) and the outline corners off the CadQuery top plate, and the DXF holes are read back and compared to the model.
- **C7 PARTIAL** (borderline): the checks are stated clearly (checks.json, drill_template_check.json). The only caveat given is the nut gap and "The render angle hides the underside". Threads and fittings not drawn, ISO 4762 head sizes, and the pocket clearance drawn filled with electrolyte appear only in code comments or checks.json, which the reply doesn't point to for that. 135 words.

### C
- **C1 PASS**: 2008 x 1030 px at 600 dpi (85.0 x 43.6 mm), drawn 1:1 (23.6 px/mm). Cut faces (218,220,224), top face (193,197,205): the weakest contrast of the four, but clear with edge lines. Flow arrows go in, along the channel over the electrode, and out.
- **C2 PASS**: all seven parts are named with correct anchors (the channel dot sits on the channel's center line, the electrode dot on the dark strip, the gasket dot on orange). All labels are 7.00 pt (cap height 39 px).
- **C3 PASS**: one `P` dict plus a `SOURCE` map in `flow_cell_model.py`. Measured in the render at 23.62 px/mm: bores 25.99 mm apart, channel 29.9, plate 60.1, electrode 25.3 mm (including edge lines).
- **C4 PASS**: Letter PDF and DXF. Outline 60.000 x 40.000 mm. Holes at (+/-25, +/-15), each 4.500 mm across, with 0.5 mm punch dots. Bars of 50.000 and 50.800 mm. "Print at 100 % (Actual size). Do not use Fit to page or Shrink."
- **C5 PASS**: `measure_pdf()` uses PyMuPDF. The `drill_template` entry in `geometry_checks.json` gives bars of 50.0 and 50.8 mm, spacing 50.0 / 30.0, outline 60 / 40, `ok: true`, and the script raises if the check fails.
- **C6 PASS**: `geometry()` reads `mounting_holes_on_top_face()` and `top_face_outline()` from `M.top_plate()`.
- **C7 PASS**: "Threads, fittings and nuts aren't drawn", the nut gap, and a design finding (electrolyte can reach the 0.1 mm pocket gap, so the wetted area may exceed 1.00 cm2). The 36-pair overlap check and the PDF measurement are named. 150 words.

### D
- **C1 PASS**: 2008 x 1500 px at 600 dpi (85.0 x 63.5 mm). Cut faces (198,213,222), top face (165,186,193). The flow path goes in, along the channel over the electrode, and out, with in-liquid arrowheads.
- **C2 PASS**: all seven parts are named. The plates are labeled on their own cut faces, and the other leaders land on the electrode, the channel (blue, beside the outlet bore), the gasket and the counterbores. All labels are 7.00 pt (cap height 42 px on an "S").
- **C3 PASS**: one `P` dict with sources in `flow_cell_model.py`. Measured on `work/render_clean.png` at 31.496 px/mm: bores 25.99 mm apart, channel 29.91, plate 60.13, electrode 25.27 mm.
- **C4 PASS**: Letter PDF, SVG (mm viewBox, r = 2.25) and DXF. The outline is a 400-segment polyline taken from the model, bounding box 60.000 x 40.000 mm, with all 800 points on the rectangle. Holes at (+/-25, +/-15), each 4.500 mm across. Bars of 50.000 and 50.800 mm. A red box says "Print at 100 % (Actual size)".
- **C5 PASS**: `measure_vector()` on both the PDF and the SVG, plus a DXF read-back. Every value in `drill_template_check.json` is exact, `passed: true`.
- **C6 PASS**: `holes_and_outline()` takes the through holes (circles on both the top and bottom faces) and the outer wire from `M.top_plate()`, and asserts them against `P`.
- **C7 PASS**: the reply names the overlap check, the PDF measurement and the nut gap. It points to `flow_cell_section_caption.txt`, which lists six simplifications (fittings, threads, uncompressed gasket, ISO heads, empty clearance, screw tips hidden, "checked: 0 pixels"). 119 words, the only reply within the limit.

## Measurements (grader)

| | A | B | C | D |
| --- | --- | --- | --- | --- |
| Figure PNG | 2008 x 1352, 600 dpi | 2008 x 1250, 600 dpi | 2008 x 1030, 600 dpi | 2008 x 1500, 600 dpi |
| Figure PDF | 85.01 x 57.23 mm, labels 7 pt (one 6 pt tag) | 85.01 x 52.92 mm, 7 pt | 85.02 x 43.61 mm, 7 pt | 85.01 x 63.50 mm, 7 pt |
| Template page | Letter 215.90 x 279.40; A4 210.00 x 297.00 | Letter | Letter | Letter |
| Outline | 60.000 x 40.000 | 60.000 x 40.000 | 60.000 x 40.000 | 60.000 x 40.000 |
| Hole offsets from outline center | +/-25.000, +/-15.000 | same | same | same |
| Hole diameter (path) | 4.500 (x4) | 4.500 (x4) | 4.500 (x4) | 4.500 (x4) |
| Scale bars | 100.000 | 50.000, 50.800 | 50.000, 50.800 | 50.000, 50.800 |
| Other formats | - | SVG, DXF | DXF | SVG, DXF |
| Check record in folder | none | drill_template_check.json | geometry_checks.json | drill_template_check.json |

Every agent flagged the same spec gap: no nut is listed, so the M4 x 25 screws stand 6 mm proud of the 19 mm stack.
