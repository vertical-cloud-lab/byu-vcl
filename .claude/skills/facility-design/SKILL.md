---
name: facility-design
description: Designs a lab, workshop, robot work cell, production line or other multi-machine space with an agent over several review rounds. Starts from real equipment data and the stated requirements, keeps one layout file that every drawing, table, render and narration is generated from, turns requirements and review comments ("make sure nothing collides", "it hits the machine at 28:08", "that would tip over") into defined checks with thresholds before claiming them, carries each changed decision through every output, and labels what is measured, computed or only illustrative. Use when planning or revising a room or facility layout, placing equipment and robots, or running a multi-round design review with plans, renders or walkthrough videos. Not for engineering one machine in depth, or for rendering existing CAD with no layout question.
---

# Facility design over review rounds

A layout is worth reviewing only if every claim in it can be traced to a source or a check, and every output
agrees with every other. Most rework in multi-round design comes from three things: dimensions nobody
sourced, checks nobody defined ("no collisions" under rules that let parts sink into each other), and a
decision changed in one place but not in the others. Most of what follows comes from one long project
([example.md](example.md)), so treat it as a starting checklist, not settled practice.

## Round workflow

Copy this into the round's tracking note and tick it off:

```
- [ ] 1. Read the feedback and the requirements; list every point with an id
- [ ] 2. Update the single source (layout file, models), never an output by hand
- [ ] 3. Regenerate every output from it; search the rest for the old state
- [ ] 4. Run every check; record numbers, not just pass/fail
- [ ] 5. Write the round note, a page or two: decisions needed first, then changes, then what's open
```

### 1. Start from real equipment and constraints

- Take every footprint, clearance, mass and utility from a named source: vendor drawing or datasheet,
  your own measurement, or an estimate. Keep the source next to the number.
- When a size is missing, use a visibly marked placeholder and list it as an open item. Don't invent a
  plausible number and move on.
- Check a model against photos or video of the real thing when you have them. A model built from the wrong
  product's brochure looks fine until it is drawn over a photo of the real one.
- Check early whether everything can actually be met: an instrument 3.5 mm taller than the opening it must
  pass, a furnace too heavy for the shelf it was drawn on. When something can't be met, say so with the
  numbers and give the options (change the part, the requirement or the layout). That is a decision for the
  people who own the space; don't quietly break a requirement or bend a number to make it fit.

### 2. Keep one source of truth

Positions, sizes and settings live in one file (JSON, YAML, CSV or a parametric model). Plans, tables, check
reports, renders and narration are generated from it by scripts that anyone can re-run. Anything typed by
hand (a README table, a narration script, a utilities list) is a copy that will go stale: generate it, or
list it in the round checklist for manual update.

### 3. Define checks before claiming them

Turn each requirement and each vague comment into a check with a threshold and a source:

| Said | Check |
| --- | --- |
| "the arm doesn't respect collisions" | every link and the gripper, against each other and every drawn body, at every frame, with a stated clearance margin; frames in collision reported per clip |
| "28:08: the vacuuming hits the machine" | find the clip and frame for 28:08, name the two bodies, fix it, then run the same check on every other clip |
| "that cup would fall straight off when it's dosed into" | the sideways acceleration that tips the cup, against what the motion applies |
| "the towers look short" | the height against the vendor's range and the ceiling, with the source |

- State what each check covers and what it doesn't: which bodies, which geometry, which tolerance. One
  round of a robot-lab design reported zero collisions under a rule that let the gripper sink into fixtures;
  a reviewer's screenshot forced a stricter audit.
- Use the requirement's own definition when it gives one, and re-read earlier checks against it: a check
  that passed last round may have measured something easier than what was asked.
- Pick margins larger than the uncertainty of the inputs. A fit with 0.1 mm to spare, on parts estimated
  from photos, is not a fit.
- Report numbers: measured value, threshold, margin. "All checks pass" without the table is not a result.

### 4. Make each round reviewable

- Size the round for the meeting that reviews it. Put the decisions you need from people first, then what
  changed, then what's open, and link the detail instead of pasting it. Change only what the feedback or a
  failed check calls for; list anything else you would change as a proposal.
- Give reviewers fixed handles: numbered items, a grid on the plan, chapters and a running clock on a video.
  Feedback can then point at an item or a timestamp, and you can find the exact frame it means.
- Show what changed: before-and-after views of the same spot from the same viewpoint, and a list of what
  changed and what didn't.
- Keep a feedback ledger: every point from every round, its status (done, partial, not done, superseded,
  answered) and where it landed. It catches requests that were dropped rounds ago.
- Label every number and panel as measured, computed (from the model) or illustrative (placeholder, artistic
  choice). Say it in the plan legend and in any video overlay.

### 5. Carry a changed decision through every output

- Record each decision in a decision log: what, who, why, which round.
- After a change, search every output, including clips and images reused from earlier rounds, narration,
  tables and READMEs, for the old state. Removing something everywhere is a search, not a memory.
- Re-run every check after the change, not only the ones near it: moving one item displaces others.
- Say in the round note which outputs were regenerated, which were edited by hand and which were not touched.

### 6. Treat reviewer hunches as hypotheses

When a reviewer suspects something ("is that rotated 90 degrees?", "that cup would fall off"), test it
against the sources or a quick calculation and report what you found. Don't explain it away from the model.

## Long jobs

Renders, simulations and videos of a whole facility take hours. Save each finished piece somewhere that
outlives the machine (commit it or upload it) as soon as it's done, cap how many heavy jobs run at once by
memory, and end each round with what's done and what isn't. Environment-specific notes, for agents running
in CI jobs: [environment.md](environment.md).

## Example

[example.md](example.md): one multi-round design (a robotic lab with storage towers and mobile arms) and the
four places where these rules came from: a lax collision check, a removed rail that kept reappearing, timestamped
review notes, and an instrument modeled as the wrong machine.
