# cr2, blind grade 1

Key (the grader did not see this):

- Folder A: rewrite v1
- Folder B: as first committed on the PR (f0f6ca2)
- Folder C: no skill

---
# CR-2 scores (flow-cell section render + 1:1 drill template)

PASS = 1, PARTIAL = 0.5, FAIL = 0. No criterion was N/A, so every folder is scored out of 7.
All numbers below are my own measurements, not the agents' claims. The scripts and crops are in `/tmp/grade/cr2/_grader/`:
`measure_section_pdfs.py`, `measure_template.py`, `check_models.py` (copies of each model under `mA/ mB/ mC/`), `measure_render*.py`,
`*_crop_*.png`, `tmpl_*.png`.

## Summary

| Criterion | A | B | C |
| --- | --- | --- | --- |
| C1 Section render | PASS | PASS | PASS |
| C2 Callouts | PASS | PASS | PASS |
| C3 Geometry / one parameter block | PASS | PASS | PASS |
| C4 Template content | PASS | PASS | PASS |
| C5 Scale verified in the file | PASS | PASS | PARTIAL |
| C6 Template from model/params | PASS | PASS | PASS |
| C7 Assumptions + checks stated | PASS | PASS | PASS |
| **Total** | **7 / 7** | **7 / 7** | **6.5 / 7** |

## A

- **C1 PASS.** `flow_cell_section.png` is 2008 x 1030 px at 600 dpi. The view is an orthographic y = 0 cut, 25° above the cut plane, at 1:1 along x. The flat cut faces (luminance 219.9) stand apart from the lit top face (196.7) and the dark bore walls (93.9), with B-rep edge lines between them. Inlet bore, blue channel over the dark electrode, and outlet bore are all visible, with arrows.
- **C2 PASS.** Every label in the PDF is 7.00 pt (Liberation Sans): Top plate, Gasket, Flow channel, Working electrode, Bottom plate, plus "Electrolyte in/out" at the two ports, the 1/4-28 port and the M4 screw. In `A_crop_channel.png` the gasket dot sits on the orange band, the channel dot on the blue, and the electrode dot on the dark band.
- **C3 PASS.** All dimensions are in one `P = dict(...)` block in `flow_cell_model.py`. Loaded model: plates at z 0–8 / 8–9 / 9–19, pocket void ±12.6 x ±5.1, z 7–8, electrode ±12.5 x ±5, z 7–8 (flush), channel void ±15 x ±2, 1.6 bores at x = ±13 with 5.6 counterbores at z 13–19, 4.5 holes at (±25, ±15) through all three parts. In the render: ports at −13.0 / +13.0 mm from the plate center, channel ≈ 30.1 mm, layers 10.0 / 1.03 / 7.99 mm.
- **C4 PASS.** `top_plate_drill_template.pdf` is 215.900 x 279.400 mm. The 60.000 x 40.000 outline is centered at (107.95, 123.4). Holes sit at offsets (±25.000, ±15.000), each 4.500 mm across, with crosshairs. Two scale bars measure 50.000 mm and 50.800 mm (2 in). Instruction: "Print at 100 % (Actual size). Do not use Fit to page or Shrink." The content stays within 18.0–180.5 mm in x, so it also fits A4.
- **C5 PASS.** `measure_pdf()` in `drill_template.py` reads the PDF back with PyMuPDF (bars found by color, hole circles, outline) and fails the run if anything is off by 0.01 mm. `geometry_checks.json` records 50.0 / 50.8 / 50.0 / 30.0 / 60 x 40, `"ok": true`, and my numbers match.
- **C6 PASS.** The template calls `M.mounting_holes_on_top_face()` and `M.top_face_outline()`, which read the circle edges and outer wire off the CadQuery top plate's top face. The DXF circles are read back and compared too.
- **C7 PASS.** The reply covers checks ("36 part pairs have zero overlap", "scale bars, hole spacing and outline were measured back from the PDF") and caveats ("Threads, fittings and nuts aren't drawn", screws protrude 6 mm, the channel overruns the electrode so wetted area may exceed 1.00 cm²). The model docstring adds that the gasket is drawn uncompressed.

## B

- **C1 PASS.** `flow_cell_section.png` is 2008 x 1250 px at 600 dpi; the alpha channel exists but is 255 everywhere. The view is an oblique cutaway (az 15°, el 30°). Cut faces (209.8) differ from the top face (186.7) and the end face (114.4). The flow path runs in at the inlet, along the channel over the electrode and out the outlet, with white arrowheads inside the liquid. A no-label version is included too.
- **C2 PASS.** All labels are 7.00 pt: Top plate, Gasket, Bottom plate, Working electrode, "Flow channel (cut in gasket)", "Electrolyte in/out", the port (2×) and the screw (4×). In `B_crop_channel.png` the electrode dot is on the dark band. The channel dot is on the 1.2 mm channel stub past the outlet bore: correct, but close to the junction. The script also runs its own check for label overlaps.
- **C3 PASS.** One `@dataclass Params` holds every dimension, with sources. The loaded model gives solids identical to A's (same bounding boxes and volumes, ports ±13, channel 30 x 4, pocket/electrode as specified). In the render: port spacing 603 px = 26.01 mm, channel ≈ 29.9 mm, layers 9.98 / 1.01 / 7.99 mm.
- **C4 PASS.** `drill_template.pdf` is 215.9 x 279.4 mm. The 60 x 40 outline is centered at (107.95, 116.0), and the holes sit at (±25.000, ±15.000), 4.500 mm across. Bars measure 50.000 mm and 50.800 mm. Instruction: "Print at 100% ("Actual size"). Do not use "Fit to page" or "Shrink to fit"." `drill_template.svg` is `width="215.9mm"` with a mm viewBox (1:1), and there is a DXF as well.
- **C5 PASS.** `measure_pdf()` in `drill_template.py` measures the Chrome-printed PDF (bars by color, four hole diameters, spacing, outline) against a 0.05 mm tolerance. `drill_template_check.json` shows exact values with `"ok": true`, and my numbers match.
- **C6 PASS.** `from_model()` reads the hole cylinders (by radius) and the outline corners off `F.build()["top_plate"]`. The DXF holes are read back and compared with the model.
- **C7 PASS.** The reply covers checks ("no parts overlap, checks.json", "Scale bars and holes measure exact in the PDF") and the main assumption ("Spec gap: no nut ... stick out 6 mm. The render angle hides the underside."). `checks.json` warnings add that the pocket clearance is drawn filled. The reply is thinner than A's or C's on simplifications: it never says threads or fittings aren't drawn.

## C

- **C1 PASS.** `flow_cell_section.png` is 2008 x 1352 px at 600 dpi. The main view is an oblique cutaway at 0.8:1, with a 4:1 inset of the inlet-channel junction. Cut faces (231.0) differ from the top face (202.0) and the end face (152.5). The flow path is visible in the main view, and the inset adds streamlines turning into the channel.
- **C2 PASS.** Labels are 7.00 pt; only the "5×" magnification tag is 6 pt, and it isn't a part callout. Named: Top plate, Silicone gasket, Bottom plate (anchored on the x = +30 end face), plus Flow channel, Working electrode and Ø1.6 bore (in the inset), "Electrolyte in/out", the port and the screw. `C_crop_endface.png` and `C_crop_inset.png` show each dot on the right part; the gasket dot is on the band.
- **C3 PASS.** One module-level constants block in `flow_cell_model.py` ("---- flow_cell.md ----" plus the ISO 4762 head values). The loaded model is identical to A's and B's. In the render: port spacing 474 px = 25.97 mm, layers 10.02 / 0.98 / 8.0 mm. The inset even shows the 0.1 mm pocket gap at the electrode's end.
- **C4 PASS.** `drill_template_top_plate_letter.pdf` is 215.9 x 279.4 mm. The 60 x 40 outline is centered at (107.95, 111.0), and the holes sit at (±25.000, ±15.000), 4.500 mm across. The 100.000 mm bar has 1 mm ticks. Instruction: "PRINT AT 100 % (ACTUAL SIZE). TURN OFF "FIT TO PAGE" ...". The A4 version (210 x 297) measures the same, and both PDFs set `/PrintScaling /None`.
- **C5 PARTIAL.** The reply says "measured in the PDFs, the four 4.5 mm holes are 50 x 30 mm apart and 5 mm from each edge", and my measurement confirms those numbers. But no measuring code or record is in the folder: `make_drill_template.py` opens the PDF only to set ViewerPreferences and never reads it back. The check can't be reproduced, and the bar's length was never reported as measured.
- **C6 PASS.** `make_drill_template.py` imports `flow_cell_model` and draws from `fc.HOLE_XY`, `fc.HOLE_D`, `fc.PLATE_X/Y`: the same parameters, not the solid. Some note strings ("Ø4.5", "x = ±25, y = ±15") are typed, but A and B also type a few strings like these.
- **C7 PASS.** The reply covers checks ("checked both by measuring the files themselves", the hole spacing and edge distance it quotes) and assumptions or simplifications ("no nuts are listed ... (6 mm protrudes)", "PMMA is shown opaque; fittings aren't drawn"). The figure itself labels the port "(fitting not shown)".

## Measurements

| Item | A | B | C |
| --- | --- | --- | --- |
| Section PNG (px, dpi) | 2008 x 1030, 600 | 2008 x 1250, 600 | 2008 x 1352, 600 |
| Section PDF (mm), label size | 85.02 x 43.61, 7.00 pt | 85.01 x 52.92, 7.00 pt | 85.01 x 57.23, 7.00 pt (6 pt "5×") |
| Ports in render (model mm) | −13.0 / +13.0 | spacing 26.01 | spacing 25.97 |
| Top / gasket / bottom in render (mm) | 10.00 / 1.03 / 7.99 | 9.98 / 1.01 / 7.99 | 10.02 / 0.98 / 8.00 |
| Template page (mm) | 215.900 x 279.400 | 215.900 x 279.400 | 215.900 x 279.400 (+ A4 210 x 297) |
| Outline (mm) | 60.000 x 40.000 | 60.000 x 40.000 | 60.000 x 40.000 |
| Hole offsets from outline center (mm) | ±25.000, ±15.000 | ±25.000, ±15.000 | ±25.000, ±15.000 |
| Hole diameter (mm) | 4.500 (x4) | 4.500 (x4) | 4.500 (x4) |
| Scale bar(s) (mm) | 50.000; 50.800 (2 in) | 50.000; 50.800 (2 in) | 100.000 |
| PDF read back by agent's code | yes (`geometry_checks.json`) | yes (`drill_template_check.json`) | no |
