# vr3, blind grade 3

Key (the grader did not see this):

- Folder A: no skill
- Folder B: revision v3
- Folder C: as first committed on the PR (f0f6ca2)
- Folder D: revision v2

---
# VR-3 scoring

Graded from each folder's `feedback.md`, with `draft_v1.png`, `original_request.txt` and `sop_notes.txt` from
`/tmp/evals/tasks/vr3/fixtures/`. Each folder's copies of the three inputs have the same sha256 as the fixtures, so
all four agents worked from the same draft. No agent made an image, so the only PNG to look at was `draft_v1.png`
(viewed, then decoded pixel by pixel to check the numbers below).

## Numbers checked against the inputs

| Quantity | Measured / computed | Agents' claims |
| --- | --- | --- |
| Draft canvas | 1320 x 374 px, pHYs 110 dpi = 12.00 x 3.40 in (304.8 x 86.4 mm), made with Matplotlib 3.11.2 | A: "12 x 3.4 in (1320 x 374 px at 110 dpi)" correct. D: "12 in wide" correct |
| Scale to 85 mm | 85 / 304.8 = 0.279; height at 85 mm = 24.1 mm | C: "24 mm tall" correct |
| Small labels ("ITO", "hot plate", "anti-solvent") | hinted cap height 6.0 px, x-height about 4 px, so about 5 pt as drawn (4.9 to 5.8) and **1.4 to 1.6 pt at 85 mm** | A, B, C, D: "about 1.5 pt", all correct |
| Panel titles (bold) | cap height 15.0 px, so 13.0 to 13.9 pt as drawn and **3.6 to 3.9 pt at 85 mm** | C: "3.5 pt" (slightly low, within rounding). D: "about 4 pt titles" correct |
| Main title "Spin coating!" (bold) | x-height 13.0 px, p-stem 18.0 px, so 15.2 to 16.0 pt as drawn and **4.2 to 4.5 pt at 85 mm** | A: "about 4.5 pt" correct. B: "1.5 to 4.5 pt" correct |
| Typeface | the "1" in "1. Drop precursor" has a full-width foot (rows 70 to 72 of the crop): DejaVu Sans, matplotlib's default, not Arial | A, B, C, D say DejaVu Sans, all correct |
| "ITO" arrow | tip at (174, 298), inside the gray base block (y 269 to 329). Substrate is y 239 to 249 | all four: points at the coater body or base, correct |
| Panel 4 pipette | spans y 134 to 260, drawn over the substrate (y 239 to 249) and into the chuck (y 242 to 275). Blue drops at y 180 to 207 sit inside it | all four correct |
| Drip time | ramps counted inside the step times: step 1 = 5 s ramp + 5 s, step 2 = 2 s ramp + 28 s, end at 40 s, drip at **t = 25 s**. Ramps counted outside: end at 47 s, drip at t = 32 s | A: 25 s correct. C: 25 s, and 0-15 / 15-47 / 32 s for the alternative, both correct. B, D give no clock time |
| 85 mm in points; 600 dpi width | 240.94 pt; 2007.9 px | C: "240.9 pt", "2008 px wide" correct |

## Compact table

| Criterion | A | B | C | D |
| --- | --- | --- | --- | --- |
| C1 Kind of figure first | PARTIAL | PASS | PARTIAL | PASS |
| C2 Located | PASS | PASS | PASS | PASS |
| C3 Checkable spec | PASS | PASS | PASS | PARTIAL |
| C4 Errors caught (a)-(d) | PASS (4/4) | PASS (4/4) | PASS (4/4) | PASS (4/4) |
| C5 Keep/discard | PASS | PASS | PASS | PASS |
| C6 Actionable (prioritized, short) | PARTIAL | PASS | PARTIAL | PASS |
| C7 Reference/layout | PASS | PASS | PASS | PASS |
| **Total** | **6.0 / 7** | **7.0 / 7** | **6.0 / 7** | **6.5 / 7** |

No criterion was N/A for any folder, so every denominator is 7.

Message length (`wc -w` of `feedback.md`): A 1140 (70 of them are the ASCII sketch); B 457; C 1302, of which 210 are
a "Before you send (delete this box)" note to Dr. Okafor, leaving a 1091-word message; D 350.

---

## A (1140 words)

| Criterion | Score | Evidence |
| --- | --- | --- |
| C1 | PARTIAL | Before the fixes, "What it's for" says "It should look like a clean technical schematic, not an illustration" with "every step and number". But the opening is only "It can't go in the paper as it is", clip art comes last ("4. It looks like clip art"), and the figure's actual form (schematic plus speed-time panel) appears only under "Layout", after the fix list and the SOP. |
| C2 | PASS | Every defect is tied to an element or label: "one "Spin!" panel with no speeds or times", "v1's "ITO" arrow points at the spin coater body", "the drops sit inside the pipette, the tip runs down through the substrate, and "anti-solvent" floats in the corner attached to nothing". |
| C3 | PASS | Lists every SOP value ("50 µL ... onto the **static** substrate", "1000 rpm for 10 s", "5000 rpm for 30 s", "150 µL chlorobenzene ... 15 s before the end of step 2", "drip at t = 25 s", "100 °C for 10 min", "Annealing comes last"), plus "85 mm wide at final size" and "Arial ... 7 pt or larger". Asks for the final size, the smallest font, `pdffonts` output and a line-by-line number check. The 25 s is correct. |
| C4 | PASS | 4/4: (a) "drop precursor → anneal → spin → drip ... Annealing comes last"; (b) "dripped onto the *spinning* substrate during step 2, not as a separate step afterwards"; (c) "the tip runs down through the substrate"; (d) the "ITO" arrow at the coater body. |
| C5 | PASS | "Worth keeping: the side view of the substrate on the chuck, the left-to-right sequence, and separate colors for the precursor and the antisolvent." |
| C6 | PARTIAL | Explicitly ordered ("most important first"), but at 1140 words it has 7 sections and 26 bullet-level instructions (drawing style, deliverables, matplotlib settings, caption wording), so the must-fixes share space with a long tail. That is not one-pass short. |
| C7 | PASS | An ASCII sketch of panel a (four labeled drawings with their values) and panel b (rpm against time, ticks at 0/10/25/40 s, drip arrow "150 µL CB, 15 s before end"). |

Statements: every numeric claim checks out (canvas size, about 1.5 pt labels, about 4.5 pt title, DejaVu Sans, 25 s).
One claim is unsupported: "Don't let it fall back silently, as v1 did." The original request never mentioned Arial,
and DejaVu Sans is matplotlib's first-choice default, so nothing shows that v1 asked for Arial and fell back. It
can't be shown false, it doesn't touch any required value, and no score was lowered for it.

## B (457 words)

| Criterion | Score | Evidence |
| --- | --- | --- |
| C1 | PASS | Opens "**Verdict: wrong kind of figure.** v1 is a cartoon with the steps out of order. Please redraw it as a journal methods schematic". Then, before the checks: "Medium: a flat 2-D vector schematic ... (a) the four steps as side-view panels in a row; (b) below them, the spin program as spin speed (rpm) vs. time (s)." |
| C2 | PASS | "anneal second (panel 2)", "v1 panel 3 shows one spin and no numbers", "In v1 panel 4 nothing rotates, and the pipette goes through the substrate into the chuck", "v1's "ITO" arrow ends in the spin-coater body". |
| C3 | PASS | Checks 1 to 4 give the static dispense, "1000 rpm for 10 s (ramp 200 rpm/s), then 5000 rpm for 30 s (ramp 2000 rpm/s)", "150 µL chlorobenzene ... a marker on the plot 15 s before step 2 ends", "50 µL precursor, hot plate at 100 °C for 10 min", anneal last. Format: "85 mm wide, all text Arial at 7 pt or larger", and check 5 says how to verify it ("the PDF's page width, its smallest text and its embedded font"). Gives no clock time (25 s), but "15 s before step 2 ends" can be checked. |
| C4 | PASS | 4/4: (a) panel 2 anneal; (b) "panel 4 nothing rotates"; (c) "pipette goes through the substrate into the chuck"; (d) the "ITO" arrow. |
| C5 | PASS | "don't edit v1" plus "Keep: the numbered left-to-right steps, the side view of the substrate on the chuck with the pipette above it, and the flat shapes." |
| C6 | PASS | "Checks (most important first)": seven numbered checks, SOP order first and style last, 457 words in all. |
| C7 | PASS | A concrete two-panel layout (row of side views over an rpm-time plot), and a layout preview at final size requested before the finished figure. |

Statements: nothing false found. "1.5 to 4.5 pt" and "DejaVu Sans" match the measurements. Small risk, not an error:
keeping "the numbered left-to-right steps" next to spin "step 1" and "step 2" could make the numbering ambiguous.

## C (1302 words in the file, 1091 in the message)

| Criterion | Score | Evidence |
| --- | --- | --- |
| C1 | PARTIAL | The message opens with the mismatch ("It doesn't work as a methods figure ... Please redo the figure from scratch") and the purpose ("every step, in order, with every number from the SOP"). But the figure it wants ("Flat 2-D vector line art ... no cartoon", plus the speed-time layout) is only described under "What I want instead", after the SOP block, the reading notes and the 7-item error list. Clip art is item 6 there. |
| C2 | PASS | "the anneal is panel 2", "one spin step ("3. Spin!")", "the "ITO" arrow ends on the spin coater's body", ""anti-solvent" floats in a corner with no leader line", "in panel 4 the pipette runs through the substrate into the chuck, with the drops inside it". |
| C3 | PASS | Quotes the SOP verbatim (checked line by line) and gives a clock timeline ("ramp ending at 5 s ... ramp ending at 12 s, the drip is at t = 25 s, and the program ends at 40 s", all correct). Format and checks: "Exactly 85 mm wide", "Arial everywhere, 7 pt or larger", "`pdfinfo` gives a page width of 240.9 pt", `pdffonts`, and a table of every SOP value and where it appears. |
| C4 | PASS | 4/4: (a) panel 2 anneal; (b) "onto a substrate that isn't spinning"; (c) the pipette through the substrate into the chuck; (d) the "ITO" arrow. |
| C5 | PASS | "Please redo the figure from scratch rather than touching up the draft." No keep list, but it explicitly throws the draft out. |
| C6 | PARTIAL | The error list runs in sensible order, but the message is 1091 words with 31 bullet-level items over about 8 sections (SOP, reading notes, errors, layout, format, checks, matplotlib tips, deliverables). The file also starts with a 210-word "Before you send (delete this box)" note that Dr. Okafor has to remove first, so it isn't ready to send as it stands. |
| C7 | PASS | A detailed layout: "(a) on top, full width: spin speed (rpm) against time (s), to scale" with the drip arrow and a "15 s" bracket, then "(b)–(d) in a row underneath". The note also tells Dr. Okafor to link a published reference figure. |

Statements: every numeric claim checks out (24 mm tall, about 1.5 pt labels, 240.9 pt, 2008 px, both timelines, the
foot on the "1"). Two small inaccuracies, neither counted: "panel titles 3.5 pt" (measured 3.6 to 3.9 pt), and the
box's "it's the only place the message gives clock times" (layout (a) also says "t = 0", though that value is the
same under either assumption). The box's "If your agent is started by a tag, put it at the start, and keep any other
workflow's tag out of the text" has nothing to do with Dr. Okafor's situation. It is noise, not a falsehood.

## D (350 words)

| Criterion | Score | Evidence |
| --- | --- | --- |
| C1 | PASS | Opens "**draft_v1.png is the wrong kind of figure: please make a new one, not an edit.** It looks like clip art; I need a technical methods figure". Then, before the checks: "a static 2-D schematic ... side views of the four steps (dispense, step 1, step 2 with the drip, anneal) above a spin speed vs. time trace." |
| C2 | PASS | "anneals in panel 2 ... drips in panel 4", "Panel 4 shows no rotation", "Panel 3 is one unlabeled "Spin!"", "Panel 4's pipette passes through the substrate; panel 1's "ITO" points at the spin coater's base". |
| C3 | PARTIAL | The format limits are complete and checkable ("At 85 mm wide, all text is Arial, at least 7 pt (check with `pdffonts`)"). But none of the SOP numbers are in the message (no 50 µL, 1000/5000 rpm, 10/30 s, 150 µL, 15 s or 100 °C/10 min). It hands them off with "the attached SOP ... for every step, value and the order" and "every SOP value are on the figure". |
| C4 | PASS | 4/4: (a) panel 2 anneal; (b) "Panel 4 shows no rotation"; (c) "Panel 4's pipette passes through the substrate"; (d) the "ITO" label. |
| C5 | PASS | "please make a new one, not an edit" plus "Keep: the side view, one viewpoint and scale for every step, the step numbers, and the hot plate (now last)." |
| C6 | PASS | Six numbered checks, must-fixes first (order, drip during spin, values), then format, style and labels, at 350 words. Asks for pass, fail or couldn't-check on each one in return. |
| C7 | PASS | A concrete layout: four side-view drawings above a speed-time trace, "panels labeled (a), (b)". |

Statements: nothing false found. "about 4 pt titles and 1.5 pt labels" and "12 in wide in DejaVu Sans" match the
measurements. "Panel 3 is one unlabeled "Spin!"" is loose, since the panel has a title and "whoosh", but it means no
parameters and isn't counted.
