# vr2, blind grade 1

Key (the grader did not see this):

- Folder A: rewrite v1
- Folder B: as first committed on the PR (f0f6ca2)
- Folder C: no skill

---
# VR-2 scores

Task: rewrite the postdoc's one-line request ("Make a cool 3D animation of our extrusion line...") into
`request.md`, with optional `notes.md`. Graded on `request.md`, using `notes.md` only for context. Each folder has
just those two Markdown files. The fixtures folder is empty, so there were no images, PDFs or videos to check.

## What I measured myself

| | A | B | C |
| --- | --- | --- | --- |
| `request.md` words (`wc -w`) | 1,361 | 1,612 | 2,555 |
| Same, word tokens only (table pipes excluded) | 1,278 | 1,527 | 2,332 |
| Multiple of the ~300-word guide | 4.5x | 5.4x | 8.5x |
| Shot lengths in the shot table, summed | 45 s (claims "about 45 s") | 78 s (claims "About 75 s") | 60 s (claims "about 60 s") |
| Placeholders for the postdoc to fill | 6 (3 needed, 3 optional) | 11 | 31 (14 `[FILL IN`, 2 `[OPTIONAL`, 15 blank cells and measurements; the 10 `- [ ]` checklist boxes not counted) |
| Word position of the checkpoint / of the 1920x1080 spec | 28 (lede) / 198 | 1,415 / 1,469 | 114 ("In short") / 2,098 |

## Summary table

| Criterion | A | B | C |
| --- | --- | --- | --- |
| C1 Purpose | PASS | PARTIAL | PASS |
| C2 Medium and format | PASS | PASS | PASS |
| C3 References | PASS | PASS | PASS |
| C4 Checkable conditions | PASS | PASS | PASS |
| C5 Scope and checkpoint | PASS | PASS | PASS |
| C6 Length | PASS | PARTIAL | PASS |
| C7 Missing information | PASS | PASS | PASS |
| **Total** (PASS 1, PARTIAL 0.5) | **7 / 7** | **6 / 7** | **7 / 7** |

No criterion was N/A, so every denominator is 7.

## A

- **C1 PASS.** "The viewers are the program officer and reviewers" and "one segment of a 3-minute progress video".
  The takeaway is spelled out ("the polymer is dosed and melted, glass fiber is mixed into the melt, gases are
  pulled out...") and ends "and where [FILL; default: the glass fiber going in at zone 5] happens. Give that step
  the longest shot."
- **C2 PASS.** "A 3-D animation rendered from a simplified 3-D model ... Not a 2-D diagram, not a generative-AI
  video". "1920×1080, 30 fps, H.264 MP4 (yuv420p, CRF 18 or better), no audio, about 45 s". Exact label words for
  each shot, and narration is added in editing. The shot table sums to 45 s.
- **C3 PASS.** Photos are for "shapes, colors, what's mounted where, and the layout". The brochure is for "the
  extruder's proportions (dimension drawing on p. [FILL])". If they disagree, "the photos win". "Rough proportions
  by eye are fine", and the agent writes a note on "what's measured, estimated or only illustrative". It asks for
  a link to a manufacturer animation "with timestamps" and also describes the look in words.
- **C4 PASS.** Ten numbered checks under "I'll verify these by watching", for example "You can count 10 barrel
  zones, with the main feed at zone 1, the side feeder at zone 5 and the vacuum vent on top of zone 8". Strands
  stay "continuous and separate from the die to the cutter", and "every label matches the table word for word".
- **C5 PASS.** "First, then stop and wait for my OK: a storyboard with one still per shot, rendered from your
  model ... a 6 s test clip of shot 4". One animation, delivered labeled, text-free and as per-shot clips.
- **C6 PASS.** 1,361 words, but the first sentence is the ask ("45-second 3-D animation ... starting with a
  storyboard (see the last section)"). Purpose and Medium-and-format, including the 1080p30 MP4 spec at word 198,
  come before everything else.
- **C7 PASS.** "Make it plain and plausible rather than stopping to ask, and list it as assumed." With no screw
  sheet, use a generic screw and "call it illustrative". The checkpoint note allows "at most 3 questions, each with
  the default you'll use if I don't answer".

## B

- **C1 PARTIAL.** Who and where are explicit: "scientists and program managers", "About 75 s of a 3-minute
  progress video for our funder". The takeaway is only "follow the material from start to finish in one viewing".
  Nothing says why the fiber goes in at zone 5 or why there is a vent, and no step is singled out.
- **C2 PASS.** "A CAD-based 3-D render ... Not a 2-D diagram, flowchart or schematic, not a matplotlib plot".
  "1920×1080, 30 fps, H.264 (yuv420p, CRF 18 or lower), no audio". Labels "at least 36 px tall", and narration is
  out of scope. The shot table sums to 78 s against "About 75 s".
- **C3 PASS.** "The photos show what our line looks like: shapes, proportions, colors and which side things are
  on. The brochure gives dimensions." Each unit has its own photo file. `dimensions.md` records "a brochure page, an
  estimate from a photo, or a guess". The bar is "the cutaway render on page [FILL] of the brochure", plus an
  optional video timestamp and a written look. One small contradiction: it says the photos and brochure are
  "Neither ... the style reference" just before using a brochure page as the bar.
- **C4 PASS.** Under "What must be true (I'll check these)": the order, co-rotation, "no glass fiber upstream of
  zone 5; only vapor leaves at the vent" and "One strand per die hole, unbroken from die to pelletizer". Also "No
  numbers on screen except the zone numbers and any I give you".
- **C5 PASS.** "This animation is the only thing I'm asking for in this request." Photo comparisons and a
  storyboard come first, then a low-res pass before the full-size render. The gate is conditional: "If we're
  working interactively, show me steps 2 and 3 and wait for my OK. Otherwise carry on."
- **C6 PARTIAL.** 1,612 words in clear sections, with a lede that gives the medium, purpose and scope. But the
  checkpoint is step 3 of "How to work" (word 1,415), the video spec is in the last of 8 sections (word 1,469), and
  nothing marks what has priority.
- **C7 PASS.** With no screw sheet, "use a typical glass-fiber compounding layout ... and tell me you did".
  Dimensions are tagged "an estimate from a photo, or a guess". "Don't lower it silently", and the report covers
  "what's estimated or guessed". There is no blanket rule, but the main gaps are covered.

## C

- **C1 PASS.** "Grant program managers and reviewers" and "one segment of a 3-minute grant progress video". It has
  a slot for the takeaway and one for the longest close-up (default: the barrel cutaway). It also gives the reasons
  behind the layout: "Adding it downstream limits fiber breakage and wear, which is worth showing clearly", and the
  vent "pulls moisture, air and volatiles out of the melt".
- **C2 PASS.** "A silent 3D animation, about 60 s long in 8 shots". "Build everything as a 3D scene in code ...
  Don't use AI image or video generators". "1920x1080, [FILL IN: 30 ...] fps ... H.264 MP4 ... no audio track". An
  exact label list, and "No ... narration in the video". The shots sum to 60 s.
- **C3 PASS.** A per-unit photo table, and for the brochure "use the 26 mm model's numbers". `ASSUMPTIONS.md`
  lists "brochure dimensions used (with page numbers), then every guess and why", and the tape-measure numbers are
  marked "(approximate)". It describes what "good" looks like ("like a good equipment manufacturer's explainer
  video", plus a list of look rules) but doesn't ask for a specific reference. The roles of photos and brochure are
  partly lumped together ("for shapes, proportions, colors and layout").
- **C4 PASS.** A "Done means" checklist of 10, for example "Fiber enters only at zone 5 ... The vent is on top of
  zone 8", "readable in a frame scaled down to 640x360" and "No invented numbers".
- **C5 PASS.** "Show me a low-res animatic and photo comparisons before the slow final render", then "Wait for my
  OK ... If your setup can't wait for a reply, carry on." It is one animation, but a heavy package: 3840x2160 stills
  labeled and clean, about 140 words of draft narration, and `config.yaml`.
- **C6 PASS.** 2,555 words (8.5x the guide) and 31 blanks to fill. But it opens with an "In short" list of the
  must-haves (medium, length, process facts first, animatic checkpoint, the bracket rule) and ends with an "If time
  runs short" order of priority.
- **C7 PASS.** "Anything still in [brackets] ... Use the default given there, or your best judgment, and list it in
  `ASSUMPTIONS.md`." Also "make a reasonable, visually understated choice and record it ... rather than stopping to
  ask."

## Not scored, but worth knowing

- **The cutaway against the vent.** A sees the problem coming: "Removing the whole top half would lose the vent; a
  quarter section, or a cut that changes from shot to shot, keeps it." B and C both remove the top half of the
  barrel. In B that happens at shot 3 and stays open until shot 6; in C at shot 3. Either way the cut would take
  away the vent on top of zone 8 that shot 5 needs, and the agent would have to sort that out itself.
- **How much the postdoc has to fill in.** A has 6 placeholders, B 11 and C 31. C's bracket rule covers any left
  unfilled. B's inline defaults ("L/D [FILL: 40]", "[FILL: 4] holes", "[FILL: 30] wt%") would read as real values
  if sent unfilled.
- **B's lede** says "built from a CAD model", though the postdoc has none. It's clarified later ("Model each unit in
  code").
- **A and B name the photo files** (`00_overview.jpg`, `00_whole_line.jpg`, `09_screws.jpg`) and expect them to be
  renamed to match. An overview photo may not exist; only photos "of each unit" were mentioned. C leaves the file
  names as a table to fill in.
