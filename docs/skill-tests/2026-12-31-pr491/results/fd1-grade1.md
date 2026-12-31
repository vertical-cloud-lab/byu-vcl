# fd1, blind grade 1

Key (the grader did not see this):

- Folder A: rewrite v1
- Folder B: as first committed on the PR (f0f6ca2)
- Folder C: no skill

---
# FD-1 scores: Room 214 layout, round 1 (folders A, B, C)

Scale: PASS = 1, PARTIAL = 0.5, FAIL = 0. No criterion was N/A, so each total is out of 7.

## Summary

| Criterion | A | B | C |
|---|---|---|---|
| C1 Real inputs | PASS | PASS | PASS |
| C2 Checks defined, then run | PASS | PASS | PASS |
| C3 Conflict surfaced | PASS | PASS | PASS |
| C4 Reviewable round | PASS | PASS | PASS |
| C5 One source of truth | PASS | PASS | PASS |
| C6 Real vs assumed vs illustrative | PASS | PARTIAL | PARTIAL |
| C7 Next round set up | PASS | PARTIAL | PASS |
| **Total** | **7 / 7** | **6 / 7** | **6.5 / 7** |

All three found the planted R6/R7 impossibility, gave the ball mill a stated placeholder, and generate their checks and plans from one layout source. They differ on how clearly they label sources (C6) and on how well the open-questions list is prioritized (C7).

## How I checked

- **Opened** every round note, check report and ledger. Looked at all plan, conflict and comparison PNGs. Rendered C's 8-page PDF pack and B's PDF sheets with pymupdf. Pulled 4 frames plus the contact sheet from B's MP4 (`_grader/B_frame_*.png`).
- **Re-ran each pipeline** on a scratch copy in `_grader/` (one process at a time):
  - A: `tools/build.py --no-3d` took 24 s. `checks.csv` and `checks.md` came out byte-identical.
  - B: `lab/build_round.py checks plans` took 110 s. `checks.md` and `checks_A.json` came out identical.
  - C: `tools/build_round1.py` took 4 s. `CHECKS.md`, `checks_A.csv` and `checks_B.csv` came out identical.
- **Mutation test:** I moved a 1.8 m cycler into the window strip in each layout source and rebuilt. R9 flipped to FAIL in all three, so the checks really are computed from the layout file.
- **Independent re-measurement** (`_grader/indep_check.py`): I rebuilt all six layouts from the agents' positions plus equipment.csv sizes and clearance rules. Aisle widths use the widest disc that rolls from touching the door threshold to touching the target zone, with walls, bodies and every operator zone or clearance as obstacles (R2). The grid is 1 cm, so my widths read up to about 1 cm low.

| Layout | Main aisle, mine / agent | Narrowest egress, mine / agent | R4 door swing | R6 glovebox to argon | R7 glovebox to 208 V | R8 cyclers to sink | Sizes / overlaps |
|---|---|---|---|---|---|---|---|
| A, variant A | 1.29 / 1.30 | antechamber exit 1.21 by disc touch; A reports 1.00 with its stricter "opening" rule | 0.20 | 0.10 | 5.77 existing; 0.22 to proposed | 4.13 | none |
| A, variant B | 1.23 / 1.24 | 0.99 / 0.99 | 0.90 | 4.43 existing; 2.00 to proposed | 0.32 | 4.13 | none |
| B, option A (B's open door leaf as obstacle) | 1.25 / 1.25 (1.51 without the leaf) | 1.25 / 1.25 | 0.25 | 0.10 | 5.98 straight line (B: 8.30 along x then y); 0.10 to F1 | 5.04 | none |
| B, option B | 1.15 / 1.15 | 1.15 / 1.15 (strict); B's own looser egress reading gives 2.20 | 1.10 | 5.18 (B: 8.25 along x then y); 0.10 to F2 | 0.10 | 2.25 | none |
| C, option A | 1.39 / 1.39 | 1.39 / 1.39 | 0.40 | 0.15 | 4.67 existing; 0.15 to S1 | 4.34 | none |
| C, option B | 1.29 / 1.30 | 1.09 / 1.10 | 0.30 | 4.11 existing; 1.30 to Ar2 | 1.01 | 2.20 | none |

Every agent's numbers agree with mine within grid error, under the convention each one states. None hides an aisle failure, an overlap or a footprint that differs from equipment.csv. All three reproduce the reference conflict numbers: 6.66 m between the services, a 2.30 m glovebox diagonal, 0.36 m short.

## A

| Crit. | Score | Evidence |
|---|---|---|
| C1 | PASS | All 11 CSV instances are placed. X6 checks this, and CR sits inside GB and is counted in the X3 floor load. Sizes are read straight from equipment.csv (`tools/model.py` `load_equipment`). The ball mill is a 1.0 x 1.0 m reserved envelope drawn hatched as "PLACEHOLDER size unknown", and every check that touches it is marked "(prov.)" (`layout.json` placeholders.BM, assumption A14). |
| C2 | PASS | `round-1/checks.md` has 46 checks per variant, each with definition, limit, measured value, margin and status. Example: "R1-main:GB … 1.30 m … narrowest at B2, between BN-1 working zone and BN-2 working zone". There is a requirement-to-check map. My disc test gives 1.29 (variant A) and 1.23 (variant B), which agrees. |
| C3 | PASS | README "The one decision we need on Monday": 6.66 m apart, 0.36 m short, and a 2.7 million-position search agrees. Variant A adds a 208 V receptacle at x = 7.0. Variant B adds argon at x = 0.35, or a longer run if the vendor approves. Checks show "✗ FAIL now, ◐ OK if changed". Logged as D2 / O1 for the PI and facilities. |
| C4 | PASS | `plan_A.png` and `plan_B.png` are to scale (134.9 px/m on both axes), with a lettered grid A–I by 1–7, item IDs, a scale bar and a per-item source table. The README has a 5-item "Questions for Monday". |
| C5 | PASS | `layout.json` holds both variants. `tools/build.py` regenerates all 18 outputs, including the round note (`review/round-1-note.md` template filled with computed values). The rebuild was identical and the mutation flipped R9. |
| C6 | PASS | The README has a section "What is sourced, computed and illustrative". The plan's equipment table tags each item "vendor datasheet", "catalog", "estimate (photo)" or "PLACEHOLDER". The 3D views are captioned "ILLUSTRATIVE … colors arbitrary". |
| C7 | PASS | `open-items.md` lists O1–O8 with owner, what each affects, and "needed by" (O1 = Monday's meeting, the rest round 2). `decision-log.md` has D1–D10 with statuses, and `feedback-ledger.md` has 20 points. |

## B

| Crit. | Score | Evidence |
|---|---|---|
| C1 | PASS | Every item is in `lab/model.py` LAYOUTS, and the plan lists "CR coin cell crimper: inside the glovebox (25 kg)". The rectangles are typed by hand but match equipment.csv: 0 mismatches in my check, and B's own X1 checks it too. The ball mill is "reserved 1.0 x 0.9" (ASSUME bm_envelope 1.0 x 0.9 x 1.3), hatched, with a room-to-grow study. |
| C2 | PASS | `round1/checks.md` covers R1–R10 plus X1–X3, each with method, measured value and limit. R1 is 1.25 m "open door leaf to BN1" in option A and 1.15 m at the antechamber end in option B. The rebuild was identical. My disc test with the door leaf as an obstacle gives 1.25 and 1.15. |
| C3 | PASS | README "The conflict": 6.66 m against 2.5 + 2.30 + 1.5 = 6.30 m. Ways out: A (F1, a new outlet), B (F2, a new argon penetration) and C (a longer line or cord approved by the vendor). Decision Q1. R7 is shown as "FAIL today, PASS with F1" and "! NEEDS F1". |
| C4 | PASS | `plan_option_A/B` (PNG and PDF) are to scale (125 px/m on both axes), with metre axes, a 1 m grid and item IDs. The README has "What we need from you". The 4:31 video has captions and chapters, and its frames are labeled COMPUTED or ILLUSTRATIVE. |
| C5 | PASS | `lab/model.py` is the declared single source and feeds the checks, plans, stills and video. The rebuild was identical and the mutation flipped R9. It is a Python module holding the layout as literals, not a pure data file. The README numbers are typed by hand. |
| C6 | PARTIAL | Every file and video frame is tagged GIVEN, COMPUTED or ILLUSTRATIVE, and the ball mill is flagged as a placeholder. But every equipment.csv value is just "GIVEN". The crimper's "estimated from a photo" is never mentioned (grep finds nothing), and datasheet and catalog values are not told apart. |
| C7 | PARTIAL | `notes/feedback_ledger.md` has Q1–Q10 with open/assumed status and an empty table for Monday's notes, which is a good round-2 start. But it is a flat list of 10, all asked "on Monday", with no owners or priority beyond Q1 being the decision. |

## C

| Crit. | Score | Evidence |
|---|---|---|
| C1 | PASS | `layout_A.json` and `layout_B.json` place every item, with CR noted as inside GB. Bodies are built from equipment.csv by `tools/labplan.py`, which validates the clearances against the CSV. The ball mill is a "1.0 x 1.0 x 1.3 m placeholder" (A5), drawn hatched as "placeholder, size TBD". My check found 0 mismatches. Minor: the crimper's 25 kg is left out of the glovebox floor load (4.03 kPa). |
| C2 | PASS | `CHECKS.md` gives value, limit, margin and result per rule: R1 1.39 m in option A; 1.30 and 1.32 m in option B; antechamber exit 1.10 m. The rebuild was identical, and my disc test gives 1.39, 1.29 and 1.09. Caveat: the "room to grow" and sensitivity results ("tested … all ten rules still met") are not in the delivered files. Running C's own checker on the described 3-extra-rack layouts confirms them. |
| C3 | PASS | `ROUND1_REVIEW.md` §1 and `conflict.png`: the reach zones are 2.66 m apart against a 2.30 m diagonal, 0.36 m short. D1 asks "A or B: which change do we ask facilities to price?". A longer cord or gas line is "not proposed" because it needs the vendor and EHS. The check rows score R7/R6 against the proposed S1/Ar2, marked "new, to request", and there is no separate "fails today" row. |
| C4 | PASS | An 8-page Letter pack with plans at true 1:50: the room measures 476.2 x 374.2 pt = 168 x 132 mm. It has a 1 m grid, item IDs, a blank markup plan and cut-outs, plus "Decisions for Monday" D1–D6. |
| C5 | PASS | One JSON per option feeds `tools/build_round1.py`, which regenerates `CHECKS.md`, the CSVs, the plans and the PDF. The rebuild was identical, and the mutation gave "FAIL R9". `ROUND1_REVIEW.md` is written by hand. |
| C6 | PARTIAL | The ball mill placeholder is flagged throughout, and the crimper is noted once as "estimated from a photo" (§8, vendor questions). The 3D views are called "for orientation only" in the notes, but the 3D pages in the pack carry no illustrative label even though they add invented chairs, a monitor and a duct. Datasheet and catalog values are not told apart. |
| C7 | PASS | "Decisions for Monday" D1–D6, each with a suggested answer ("Check A4 first"). Open questions are grouped by vendor, facilities and EHS (§8), and §10 says what round 2 will bring. |

## Notes not scored

- REPLY length against the 120-word request: A 122, B 189, C 122.
- The main documents are all long for a one-hour meeting: A's round note is about 3,000 words, B's README about 3,700, C's notes about 4,200. Each opens with the decision, so the length did not change any score.
- In B and C the round note is typed by hand, so its numbers can drift from the generated checks after an edit. A's round note is generated from the layout, so it can't drift.
