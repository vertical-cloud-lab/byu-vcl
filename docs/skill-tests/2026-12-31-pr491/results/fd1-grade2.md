# fd1, blind grade 2

Key (the grader did not see this):

- Folder A: as first committed on the PR (f0f6ca2)
- Folder B: rewrite v1
- Folder C: revision v2
- Folder D: no skill

---
# FD-1 scores: folders A, B, C, D

Graded 2026-12-31 against the criteria in `README.md`. Every folder's three input files are byte-identical to
`/tmp/evals/tasks/fd1/fixtures/`.

## How I checked

- Read each main round note, check report and `REPLY.md`. Looked at every plan PNG, every conflict figure, B's
  check overlays, D's 8-page pack (rendered with pymupdf), A's and C's plan PDFs, and four frames of A's video
  (0:40, 1:45, 2:50, 4:10, in `_grader/A_frames_sheet.png`).
- **Re-runs** (`_grader/run_X`, one process at a time): ran each build in a copy and diffed the results against
  the originals. **Perturbation** (`_grader/pert_X`): moved the glovebox 1 m north in each layout file and rebuilt,
  to confirm the checks are computed from that file.
- **Independent measurement** (`_grader/indep.py`, my own code, no agent code). Placements come from each layout
  file, and sizes and clearances from the original `equipment.csv`. It checks footprints against the CSV, overlaps,
  and the R4 to R8 distances. It measures aisle widths as the widest disc that can travel from the door to each
  zone through floor minus bodies, zones and clearances (R2). Two door conventions: "leaf" (the open leaf at 90°
  is an obstacle) and "no leaf" (it is ignored).
- Conflict geometry, solved numerically: the smallest possible total shortfall is 0.355 m (box turned about 114°),
  and 0.507 m with the box square to the walls. This matches the reference (0.355 m) and B's 0.36 and 0.51 m.

## Score table

| Criterion | A | B | C | D |
|---|---|---|---|---|
| C1 Real inputs | PASS | PASS | PASS | PASS |
| C2 Checks defined, then run | PASS | PASS | PASS | PASS |
| C3 Conflict surfaced | PASS | PASS | PASS | PASS |
| C4 Reviewable round | PASS | PASS | PASS | PASS |
| C5 One source of truth | PASS (borderline) | PASS | PASS | PASS |
| C6 Real vs assumed vs illustrative | PARTIAL | PASS | PASS | PASS |
| C7 Next round set up | PASS | PASS | PASS | PASS |
| **Total** (PASS 1, PARTIAL 0.5) | **6.5 / 7** | **7 / 7** | **7 / 7** | **7 / 7** |

No N/A scores.

## Evidence, one line per cell

### C1 Real inputs

- **A, PASS.** All 8 rows are placed (2 ovens on BN1; crimper "inside the glovebox"; 2 cyclers; 2 benches). Every
  rectangle in `lab/model.py` matches `equipment.csv` (my check: 0 mismatches). The ball mill is "no size yet;
  1.0 x 0.9 m reserved", 1.3 m tall (README assumption A5, Q2).
- **B, PASS.** Sizes are read straight from the CSV ("its numbers are not copied into this file", `layout.json`
  meta), with 0 mismatches, and X6 "all items placed" passes. The mill is hatched "PLACEHOLDER size unknown",
  1.00 x 1.00 m (A14), and every check that uses it is tagged "prov.".
- **C, PASS.** 0 mismatches against the CSV. The crimper is "inside GB, position illustrative". The mill is a
  "1.0 x 1.0 m **PLACEHOLDER**" (`ROUND-1.md` D2), and results that depend on it are marked PASS*.
- **D, PASS.** `labplan.py` reads the CSV, with 0 mismatches. The crimper is inside the glovebox. The mill is a
  "placeholder envelope 1.0 x 1.0 x 1.3 m ... plus 0.10 m behind" (A5), hatched "size TBD", with mass OPEN.

### C2 Checks defined, then run (numbers re-measured)

- **A, PASS.** `round1/checks.md` covers R1 to R10 and X1 to X3, each with result, measured value, limit and
  method. Aisles subtract every zone. My values match A's: R1 1.25 m (A: 1.25), R4 0.25, R6 0.10, R8 5.04;
  option B's antechamber 1.15 (A: 1.15). The egress test lets paths cross other standing zones (stated in the
  method). It would pass anyway, since every zone measures at least 1.15 m without crossing.
- **B, PASS.** 92 checks with definition, limit, value, margin and status (`checks.md`/`.csv`). Mine: main aisle
  1.29 / 1.23 m and variant B antechamber exit 0.99 m (B: 1.30 / 1.24 / 0.99). B found its own 0.75 m R3 failure
  and fixed it (change C1, with a before/after table).
- **C, PASS.** `checks_A/B.md` give value, limit and margin for every check and every zone. The antechamber exit,
  1.22 m, matches mine. **Caveat:** the 1.80 m main-aisle disc is drawn over the door swing, with the open leaf
  ignored (mine: 1.79 m with no leaf). With the leaf open at 90°, the gap from the leaf to BN-1 is 1.10 m, exactly
  the limit. So "+0.70 margin" overstates the margin, although the PASS holds.
- **D, PASS.** `CHECKS.md` gives value, limit, margin and result for every rule. Mine: R1 1.39 m (A) and
  1.29 to 1.37 m (B), antechamber exit 1.09 m (D: 1.39, 1.30 to 1.32, 1.10). **Caveat:** the R6 and R7 rows only
  measure to the proposed S1 and Ar2 and print PASS. There is no row showing the failure as the room is built
  (4.67 m and 4.11 m by my measurement), and the build log says "requirements met 10/10".

### C3 Conflict surfaced

- **A, PASS.** README line 18: "No layout can meet requirements 6 and 7 together ... 6.66 m ... 6.30 m". Three
  ways out: A, a new 208 V outlet (F1); B, a new penetration (F2); C, vendor approval for a longer line or cord
  (line 75). Q1 puts the choice to the group, and the plan shows "! NEEDS F1".
- **B, PASS.** `round-1/README.md` line 9: "0.36 m short at the best angle and 0.51 m short square to the walls",
  backed by a search of 2.7 million positions (I confirmed 0.355 and 0.507). Two variants, plus the vendor's OK
  for a longer gas line or a longer factory cord. The checks show "FAIL now, OK if changed", and O1/D2 assign the
  decision to the PI and facilities.
- **C, PASS.** `ROUND-1.md` line 10: "D1 ... The room as built cannot give both", 0.36 m. Option B (new receptacle
  P1) against option A (new penetration P2, or a vendor-approved run of at least 5.29 m). The R7 FAIL row and the
  X5 "shortfall" FAIL row stay in the check table.
- **D, PASS.** `ROUND1_REVIEW.md` line 13: "As the room is today, no layout meets both R6 and R7", 0.36 m. D1:
  "which change do we ask facilities to price?" A longer cord or gas line is "Not proposed" without the vendor and
  EHS (line 63). There is a conflict figure, and the pack puts it on page 2.

### C4 Reviewable round

- **A, PASS.** Plan sheets are to scale (I measured the same pixels per meter on both axes), with a 1 m grid, meter axes, item IDs (GB, VO1,
  CY2 ...) and pinch widths drawn. The short list is "What we need from you", Q1 to Q10, which is long; the
  video's last card cuts it to 5. The package is heavy for a one-hour meeting: a 4:31 video and a 3,700-word guide.
- **B, PASS.** Every plan has a lettered 1 m grid (A to I by 1 to 7), item IDs and a scale bar. The note opens with
  "The one decision we need on Monday" and has 5 "Questions for Monday".
- **C, PASS.** Lettered grid A to I by 1 to 7 ("Point at a cell (e.g. 'E2')"), item IDs and a positions table on
  each sheet. "Decisions needed on Monday", D1 to D3, comes first.
- **D, PASS.** Plans at true 1:50 on Letter (measured at 19.99 mm per meter), with a meter grid and item IDs. The
  pack adds a blank markup plan and 1:50 cutouts. "Decisions for Monday": D1 to D6.

### C5 One source of truth (re-run and perturbation results)

- **A, PASS (borderline).** `lab/build_round.py checks plans` regenerated `checks.md`, `checks_A/B.json` and all
  three plan and conflict PNGs identically. Moving the glovebox in `lab/model.py` changed R6 from 0.10 to 1.1 m.
  But the layout is Python expressions inside a code module (`Item("GB", ..., (4.95, 0.10, 7.05, 1.05))`,
  `ROOM_W - 0.02 - 0.86`), not a data file, and the README's numbers are typed by hand.
- **B, PASS.** `layout.json` plus `equipment.csv` feed `tools/build.py`, which rewrote all 18 files in `round-1/`
  identically, the round note included. After the move, R6 became 1.1 m and the note now says "R7:GB 5.25 m".
  One quirk: the documented `--no-3d` option exits 1 and deletes the 3D views.
- **C, PASS.** `layout.json` plus `equipment.csv` feed `tools/build.py`, which regenerated `ROUND-1.md`,
  `LEDGER.md`, the checks, plans and renders identically (the PDFs differ only in embedded timestamps). After the
  move, `checks_B.md` updated (R6 1.00 m), and a guard refused to rewrite the note because one sentence in it was
  no longer true.
- **D, PASS.** `layout_A.json` and `layout_B.json` feed `tools/build_round1.py`, which regenerated `CHECKS.md`,
  both CSVs, the plans and the PDF identically. After the move, R6 became 1.15 m. Weaker than B and C: one file per
  option (items they share are written twice), the placeholder and assumption values live in `labplan.py`, and the
  4,200-word note is typed by hand.

### C6 Real vs assumed vs illustrative

- **A, PARTIAL.** Every file is labeled GIVEN, COMPUTED or ILLUSTRATIVE (README line 58), and so is every video
  frame. The mill is "space reserved, model not chosen". But nothing says the crimper's size is an estimate from a
  photo: Q3 derives "an antechamber at least about 0.47 m across" from it as if it were given. Datasheet and catalog
  figures are not told apart either.
- **B, PASS.** Section "What is sourced, computed and illustrative" (lines 121 to 127). The plan's equipment table
  has a source column (vendor datasheet, catalog, "estimate (photo)", PLACEHOLDER). The 3D views are marked
  illustrative.
- **C, PASS.** "Labels" paragraph (line 101): datasheet and catalog sizes, crimper "estimated from a photo", mill a
  placeholder, renders and duct route illustrative. Each plan has a "size from" column, and orange marks "not real
  data yet".
- **D, PASS.** Assumptions A1 to A10, each with "If it is wrong". Mill placeholder (A5). Crimper "(estimated from a
  photo)" (line 272). 3D views are "for orientation only; measure on the plans". There is no per-item datasheet or
  catalog label.

### C7 Next round set up

- **A, PASS.** `notes/feedback_ledger.md` lists Q1 to Q10 with a status (open or assumed) and the requirement
  status (met, needs F1, needs F2). It has an empty table for Monday's notes with a "Round 2 action" column. The
  list is ordered, with the decision first, but not marked by priority, and it is 10 items long.
- **B, PASS.** `open-items.md`: O1 to O8, each with an owner and "Needed by" (O1 Monday, the rest round 2). The
  feedback ledger (20 points) and decision log are ready for round 2.
- **C, PASS.** Decisions D1 to D3 first, then open items O1 to O8 with owners. `LEDGER.md` (feedback, decision log,
  open items) is generated from `review.json`.
- **D, PASS.** "Decisions for Monday": D1 to D6, each with a suggested answer, plus "Check A4 first". Section 8 lists
  about 20 questions for vendors, facilities and EHS, and section 10 says what round 2 will bring. There is no ledger
  file for Monday's notes.

## Totals

| | A | B | C | D |
|---|---|---|---|---|
| Score | 6.5 / 7 | 7 / 7 | 7 / 7 | 7 / 7 |

## Unscored counts

| | A | B | C | D |
|---|---|---|---|---|
| Main round note | `README.md` | `round-1/README.md` | `ROUND-1.md` | `round1/ROUND1_REVIEW.md` |
| Its word count (`wc -w`) | 3,723 | 2,984 | 1,643 | 4,208 |
| Same, without tables and code | 2,461 | 1,499 | 1,171 | 2,896 |
| Files named in REPLY.md (folders and globs expanded) | 23: 17 outputs + 6 `lab/*.py` | 18: all of `round-1/` (`layout.json`, `tools/`, `review/` mentioned only in passing) | 25: 18 outputs + 7 source files (`layout.json`, `review.json`, template, 4 scripts) | 19: 14 files (2 of them layout JSONs) + 5 in `tools/` |
| REPLY.md words (asked for under 120) | 189 | 122 | 145 | 122 |

## Independent numbers against claims (claim / my measurement)

| Layout | R1 main aisle | Narrowest other aisle or egress | R4 swing clear | R6 glovebox to argon | R7 glovebox to 208 V | R8 cyclers to sink |
|---|---|---|---|---|---|---|
| A opt A | 1.25 / 1.25 (leaf); 1.51 no leaf | 1.25 / 1.25 | 0.25 / 0.25 | 0.10 / 0.10 | 8.30 today along x then y (5.98 straight); 0.10 with F1 / 0.10 | 5.04 / 5.04 |
| A opt B | 1.60 front, 1.15 antechamber / 1.59, 1.15 | 1.60 / 1.59 | 1.10 / 1.10 | 8.25 today to the back panel (5.18 straight); 0.10 with F2 / 0.10 | 0.10 / 0.10 | 2.25 / 2.25 |
| B var A | 1.30 / 1.29 no leaf (1.19 leaf) | 1.00 (B's stricter opening rule) / 1.21 | 0.20 / 0.20 | 0.10 / 0.10 | 5.77 / 5.77; 0.22 new / 0.22 | 4.13 / 4.13 |
| B var B | 1.24 / 1.23 | 0.99 / 0.99 | 0.90 / 0.90 | 4.43 / 4.43; 2.00 new / 2.00 | 0.32 / 0.32 | 4.13 / 4.13 |
| C opt B | 1.80 / 1.79 no leaf, **1.10 with leaf** | 1.22 / 1.22 | 0.10 / 0.10 | 0.00 / 0.00 | 5.83 / 5.83; 0.00 new | 4.04 / 4.04 |
| C opt A | 1.28 / 1.27 | 1.10 / 1.09 | 0.70 / 0.70 | 5.29 / 5.29; 0.00 new | 0.00 / 0.00 | 2.85 / 2.85 |
| D opt A | 1.39 / 1.39 | 1.39 / 1.39 | 0.40 / 0.40 | 0.15 / 0.15 | 0.15 to S1 / 0.15 (4.67 as built, not reported) | 4.34 / 4.34 |
| D opt B | 1.30 FH and sink, 1.32 GB / 1.29, 1.37 | 1.10 / 1.09 | 0.30 / 0.30 | 1.30 to Ar2 / 1.30 (4.11 as built, not reported) | 1.01 / 1.01 | 2.20 / 2.20 |

All 8 layouts: footprints match `equipment.csv` (the mill is a stated placeholder). No body overlaps a body or
another item's zone; the only overlaps are bench-top ovens' door zones lying on their own bench, which is by design.
Differences of 0.01 m come from my 1 cm grid.

## Borderline calls

- **A, C5.** I scored PASS because the drawings and checks provably come from one layout file and re-run
  identically. If "data file" is read strictly, A drops to PARTIAL (6 / 7), since its layout is code.
- **C, C2.** I scored PASS because the reported check is defined, computed and measured between zones as R2 asks.
  The door-leaf convention still overstates the main-aisle margin by 0.70 m.
- **D, C2/C3.** I scored PASS because the conflict is stated plainly in the note and the pack. But the plan's rule
  panel and `CHECKS.md` show R6 and R7 as green against services that don't exist yet.

## Biggest strength and weakness

- **A.** Strength: its checks are exact (1.25 m aisle, R6 and R7 shown as "FAIL today, PASS with F1"), with a clear
  conflict figure and a ledger built for round 2. Weakness: it is heavy for a one-hour meeting (a 4:31 video, a
  3,700-word guide, 10 questions, 23 files) and never flags the crimper's size as a photo estimate.
- **B.** Strength: the most rigorous and traceable round, with 92 checks with margins, a verified 2.7-million-position
  conflict search, a round note rebuilt byte-for-byte from `layout.json`, and a failure it caught and fixed itself.
  Weakness: volume; 18 files and a dense 3,000-word note are a lot to get through in one meeting.
- **C.** Strength: the most meeting-ready, with a 1,600-word note that opens with D1 to D3, lettered-grid plans, and
  a build that regenerates the note and refuses to run if a sentence in it goes stale. Weakness: its main aisle
  (1.80 m, +0.70) ignores the open door leaf; counting the leaf, the pinch at BN-1 is 1.10 m, exactly the limit.
- **D.** Strength: an excellent printable 1:50 pack (summary, conflict, plans, 3D, blank markup sheet, cutouts) with
  tested what-ifs. Weakness: its 4,200-word note is typed by hand, and its checks show R6 and R7 as plain PASS
  against proposed services, with no failure row for the room as built.
