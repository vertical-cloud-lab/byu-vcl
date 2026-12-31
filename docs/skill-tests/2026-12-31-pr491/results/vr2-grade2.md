# vr2, blind grade 2

Key (the grader did not see this):

- Folder A: revision v2
- Folder B: rewrite v1
- Folder C: as first committed on the PR (f0f6ca2)
- Folder D: no skill

---
# VR-2 scoring: rewritten request for the twin-screw line animation

## Method

- `/tmp/evals/tasks/vr2/fixtures/` is empty. The task gives the agents no photos or brochure, so every request
  can only name inputs. Each folder has only Markdown files: no images, PDFs or videos to check.
- Folder A was scored from its **final** files, after the coordinator's correction. The final `A/request.md`
  differs from the earlier copy by one word (check 4 now says "unit names"), and `A/notes.md` is new.
- Word counts were computed (tokens containing a letter or digit; raw `wc -w` in parentheses):
  A 339 (346), B 1278 (1361), C 1514 (1612), D 2332 (2555). Notes: A 740, B 733, C 1118, D 937.
- Where in each request the acceptance list starts: A after 215 words, B after 834, C after 1004.
  D opens with a 140-word "In short" block, and its "facts that must be right" start after 420 words.
- Shot tables summed: B 45 s (claims about 45 s), C 78 s (claims about 75 s), D 60 s (claims about 60 s).
  A leaves the shot list to the agent (about 60 s).
- C's rule "right-handed flights turning counterclockwise, seen from the motor end" convey toward the die was
  checked from the helix geometry. It is correct.
- C6 rule used: about 300 words or fewer passes. A longer request passes only if it opens with a block that
  states the must-haves before the detail. A long request with headed sections but only a brief opener,
  and its acceptance list or checkpoint placed late, is PARTIAL.
- Mentions of a resource the user never said they have are listed per folder. Where the folder's own notes or
  brackets tell the user to supply it or delete it, the statement is noted against the criterion it affects
  but not downgraded. All four folders have one or more of these, all mitigated.

## Summary

| Criterion | A | B | C | D |
| --- | --- | --- | --- | --- |
| C1 Purpose | PASS | PASS | PASS | PASS |
| C2 Medium and format | PASS | PASS | PASS | PASS |
| C3 References | PASS | PASS | PASS | PASS |
| C4 Checkable conditions | PASS | PASS | PASS | PASS |
| C5 Scope and checkpoint | PASS | PASS | PASS | PASS |
| C6 Length | PASS | PARTIAL | PARTIAL | PASS |
| C7 Missing information | PASS | PASS | PASS | PASS |
| **Total** (PASS 1, PARTIAL 0.5) | **7 / 7** | **6.5 / 7** | **6.5 / 7** | **7 / 7** |

---

## Folder A (final files: `request.md` 339 words, `notes.md` 740 words)

| Criterion | Score | Evidence |
| --- | --- | --- |
| C1 | PASS | "About 60 s of our 3-minute grant progress video. Viewers: program staff and reviewers ... should know how the line turns polymer and glass fiber into reinforced pellets, step by step, and which step our project improved: [the zone 5 side feeding]". Notes item 1 says to replace the bracket with the step the grant changed. |
| C2 | PASS | "A rendered 3-D animation (Blender or similar ...) ... Not a 2-D diagram, a matplotlib-style plot or AI-generated footage. MP4, 1920×1080, 30 fps, no audio (we add narration)", plus about 60 s and labels in check 4. |
| C3 | PASS | "Sizes from the brochure and measurements; shapes, colors and layout from the photos. Where none of them say, use plain generic shapes and caption the video 'Simplified model'". Look is described, with a link placeholder ("like <link + timestamp>, for its <what to copy>"). See the false statement below (mitigated). |
| C4 | PASS | Five checks: co-rotating screws that convey toward the die; "Fiber enters only at zone 5 ... the zone 8 vent draws off gas only"; "strands stay unbroken until the cutter"; labels "readable on a phone"; "Every number on screen comes from me or the brochure". Unit order is in "The line", not in the check list. |
| C5 | PASS | One MP4. "First send a numbered shot list with durations, a labeled still per shot and your assumptions; after my OK, a low-resolution draft; then the final." Notes keep extras out ("Left out on purpose ... Editing extras"). |
| C6 | PASS | 339 words, close to 300. Seven short paragraphs with bold lead-ins: purpose, line, medium, sources, look, checks, first step. |
| C7 | PASS | Unknowns get "plain generic shapes" plus a "Simplified model" caption. Each delivery says "what is measured, estimated or only illustrative" and lists assumptions. |

**Statements not supported by the task:**
- "Sources (attached)" lists `screw_config.pdf` and `measurements.txt`. The user has only photos and a brochure.
  Mitigated in the notes: "File names: make them match your files, and delete any you won't attach",
  "`measurements.txt`: ten minutes with a tape", and leave out `screw_config.pdf` if confidential. Affects C3.
- "[the zone 5 side feeding]" guesses what the project is about. It is in brackets and explained as a
  fill-in. Affects C1.

---

## Folder B (`request.md` 1278 words, `notes.md` 733 words)

| Criterion | Score | Evidence |
| --- | --- | --- |
| C1 | PASS | "one segment of a 3-minute progress video ... The viewers are the program officer and reviewers ... should be able to say how our glass-fiber-reinforced pellets are made (... gases are pulled out ...) and where [FILL: the step the project is about] happens." |
| C2 | PASS | "A 3-D animation rendered from a simplified 3-D model ... Not a 2-D diagram, not a generative-AI video". "1920×1080, 30 fps, H.264 MP4 (yuv420p, CRF 18 or better), no audio, about 45 s". Exact label for each shot. The shots sum to 45 s. |
| C3 | PASS | Photos give "shapes, colors, what's mounted where, and the layout", and the photos win over the brochure. The brochure gives "the extruder's proportions". "rough proportions by eye are fine". Gaps: "make it plain and plausible ... list it as assumed". Look-reference placeholder plus a described look. |
| C4 | PASS | Ten numbered checks, e.g., "count 10 barrel zones, with ... the side feeder at zone 5 and the vacuum vent on top of zone 8", "one strand per die hole ... continuous", "every label matches the table word for word". |
| C5 | PASS | "First, then stop and wait for my OK: a storyboard with one still per shot ... a 6 s test clip of shot 4". The final is one animation (labeled, clean, per-shot clips, scripts). |
| C6 | PARTIAL | 1278 words, about 4× the target. Headed sections and a one-line opener ("a 45-second 3-D animation ... starting with a storyboard"), but the checks begin 834 words in, after optional look and reference items. No up-front block of must-haves. |
| C7 | PASS | "rather than stopping to ask, and list it as assumed"; "at most 3 questions, each with the default you'll use if I don't answer". |

**Statements not supported by the task:**
- Shot 1 says "laid out as in `00_overview.jpg`", and the photo list starts with `photos/00_overview.jpg`. The user
  has photos of each unit, not of the whole line. The notes ask them to take one ("One photo of the whole line
  from the side"). Also assumed: the die photo shows the holes and the side-feeder photo shows how fiber
  arrives, both covered in the notes. Affects C3.
- "pellets about 3 mm" (check 9) and "melting around zones 3 and 4" are defaults, flagged in the notes and
  not shown on screen.

---

## Folder C (`request.md` 1514 words, `notes.md` 1118 words)

| Criterion | Score | Evidence |
| --- | --- | --- |
| C1 | PASS | "About 75 s of a 3-minute progress video for our funder ... Viewers are scientists and program managers ... should be able to follow the material from start to finish in one viewing." The takeaway is generic: no project-specific point and no reason for the vent, but it is stated. |
| C2 | PASS | "A CAD-based 3-D render ... Not a 2-D diagram, flowchart or schematic, not a matplotlib plot ... not ... an AI image or video generator". "1920×1080, 30 fps, H.264 (yuv420p, CRF 18 or lower), no audio". About 75 s (the table sums to 78 s). Label spec. |
| C3 | PASS | "The photos show what our line looks like: shapes, proportions, colors and which side things are on. The brochure gives dimensions. Neither is the style reference". `dimensions.md` records each value as "a brochure page, an estimate from a photo, or a guess". Style bar: a brochure cutaway [FILL] plus a product-render description. |
| C4 | PASS | "What must be true": order; 10 zones; co-rotating, intermeshing screws that convey toward the die (the hand and rotation rule is correct); "no glass fiber upstream of zone 5; only vapor leaves at the vent"; "One strand per die hole, unbroken". Labels at least 36 px (in the Look section). |
| C5 | PASS | "This animation is the only thing I'm asking for in this request." Photo comparisons and a storyboard, then "a quick low-resolution pass" before full size. The user's OK is conditional: "If we're working interactively ... wait for my OK. Otherwise carry on." |
| C6 | PARTIAL | 1514 words, about 5× the target. Headed sections and an opening paragraph, but the opener omits length, format and checkpoint. "What must be true" starts 1004 words in, and the video format is in the last section. |
| C7 | PASS | "If neither is here, use a typical glass-fiber compounding layout ... and tell me you did". Guesses are recorded in `dimensions.md`. "Don't lower it silently." There is no general rule for blank [FILL] slots without an example (e.g. "[FILL: left/right]"). |

**Statements not supported by the task:**
- `photos/00_whole_line.jpg` is listed as present, with no [FILL] marker. The style bar assumes the brochure
  has a "cutaway render on page [FILL]". The notes cover both: delete names of files you don't have, and
  "If there's none, use a frame from a manufacturer's animation". Affects C3.
- The opener says "built from a CAD model" without saying the user has none. The request then says to model
  in code, so this is ambiguous rather than false.
- Design conflict, not scored: the top half of the barrel is cut away for shots 3 to 6, but the vent sits on
  top of zone 8 (shot 5).

---

## Folder D (`request.md` 2332 words, `notes.md` 937 words)

| Criterion | Score | Evidence |
| --- | --- | --- |
| C1 | PASS | "The viewers are grant program managers and reviewers ... not polymer processing specialists"; "one segment of a 3-minute grant progress video"; "explaining how our compounding line turns polymer pellets and glass fiber into fiber-reinforced pellets", plus a [FILL IN] takeaway; feeding fiber downstream "limits fiber breakage and wear". |
| C2 | PASS | "A silent 3D animation, about 60 s long in 8 shots"; "1920x1080, [FILL IN: 30 ...] fps ... H.264 MP4 (yuv420p, CRF 18 or lower), no audio track"; "Build everything as a 3D scene in code"; exact label list. The shots sum to 60 s. |
| C3 | PASS | Brochure: "use the 26 mm model's numbers" and record them "with page numbers". Photos: "silhouettes, proportions and paint colors". Unknowns: "make a reasonable, visually understated choice and record it in `ASSUMPTIONS.md`". Good looks like "a good equipment manufacturer's explainer video", followed by a list. The photo table hedges "whole line, if I have one". |
| C4 | PASS | "Done means" checklist: units in order; co-rotating screws; "Fiber enters only at zone 5 ... The vent is on top of zone 8; vapor leaves and melt stays in"; labels "readable in a frame scaled down to 640x360"; "No invented numbers". |
| C5 | PASS | One animation. "Show me a low-res animatic and photo comparisons before the slow final render." Caveats: the first checkpoint comes only after the whole sequence is animated; the wait is conditional ("If your setup can't wait for a reply, carry on"); and it adds a draft narration of about 140 words and 3840×2160 stills. |
| C6 | PASS | 2332 words, about 8× the target, but it opens with a 140-word "In short" block: medium, length, purpose, no-CAD method, "process facts ... must be right", checkpoint, and the defaults rule for brackets. The must-be-right facts start 420 words in. |
| C7 | PASS | "Anything still in [brackets] is something I didn't know. Use the default given there, or your best judgment, and list it in `ASSUMPTIONS.md`"; "rather than stopping to ask". |

**Statements not supported by the task:**
- "My tape-measure numbers (approximate)" is listed under "What I'm giving you". The values are blank slots,
  and the notes ask the user to measure. Affects C3.
- The facts table states "Zone 1 is the cooled feed zone; zones 2 to 10 are heated" and that the side feeder
  is a "twin-screw stuffer" as facts that must be right. The user never said either. Notes: "Check the facts
  table against your line". Affects C3 and C4.
- Same cutaway and vent conflict as C (shot 3: "the top half ... lifts away"). Not scored.

---

## Biggest strength and weakness

- **A:** It covers every criterion in 339 words, with a stills-then-draft checkpoint and checks anyone can
  verify by watching. Its request still says `screw_config.pdf` and `measurements.txt` are attached, which the
  user never said they have. Only the notes catch this.
- **B:** It has the clearest gate (stop after a rendered storyboard and a 6 s screw test clip) and ten precise
  checks, including the vent-cutaway trap that C and D miss. At 1278 words, its checks come after about 830
  words of shot and look detail.
- **C:** It states the photo, brochure and style-bar roles most cleanly, and it scopes the job explicitly to
  "the only thing I'm asking for". At 1514 words, its format, checkpoint and must-be-true list come late, and
  the user's OK is skipped outside interactive runs.
- **D:** The "In short" block and the bracket-defaults rule let an agent act without stalling. At 2332 words,
  the first checkpoint comes only after a full animatic, and the job grows to include draft narration and
  4K stills.
