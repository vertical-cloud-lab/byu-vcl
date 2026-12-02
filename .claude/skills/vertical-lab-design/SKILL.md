---
name: vertical-lab-design
description: Design a facility with an agent, one short prompt at a time, by having it model the facility in 3-D, render each round into a narrated video, and take review notes keyed to timestamps. Written from five weeks of work on a robotic "vertical lab" (vertical lift modules, mobile manipulators, about 50 instrument models), 74 sessions in five threads, from a slide-style GIF to layout renders, a 93-minute narrated walkthrough, a digital twin and a schedule model. Covers how the renders were made, checked and reviewed, which prompts moved the design, where the person changed direction, and what broke on a 4-core runner. Use when iterating a lab or factory layout with an agent, or running a multi-round render review.
---

# Designing a vertical lab one prompt at a time

| Thread | When | Sessions | What it became |
| --- | --- | --- | --- |
| [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303) (issue) | Oct 27 – Nov 3 | 4 | Rounds 1–3: a Kardex VLM with trays, an arm running a real workflow, then more instruments |
| [#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318) (PR) | Nov 3 – Dec 1 | 51, plus one hand-off plan | Rounds 4–19: the whole lab, one long narrated video per round, from 35 min to 1:32:55 |
| [#329](https://github.com/vertical-cloud-lab/byu-vcl/pull/329) (PR) | Nov 6 – 18 | 13 | A GIF of the lab for the organisation's page, then a path-traced version |
| [#353](https://github.com/vertical-cloud-lab/byu-vcl/pull/353) (PR) | Nov 19 – 20 | 1, plus the #318 run that opened it | Automating the atomizer's turnaround with the robots |
| [#393](https://github.com/vertical-cloud-lab/byu-vcl/pull/393) (PR) | Nov 26 | 4 | A digital twin of the lab: simulated instruments, a campaign replayed in 3-D from its event log, a scheduling check |

That is 74 sessions, Opus 5.5 at effort max apart from three quick `@claude:medium` questions and one Fable run. Counting every vertical-lab thread
(31, #303 to #394) up to the last #393 prompt gives 93, which is probably where the talk's figure comes from.
On #318 alone the SDK reported $3,412 over the 43 runs that logged a cost.

It began with 36 words ([#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303)), pointing at a
2025 slide-style schematic on the organisation's page:

> @claude animated visualization similar to the one on the org page, done in a similar style to the many cases across this repo, DAL, and powder-doser. GIF and MP4. Assembly and disassembly. Real equipment models (model these individually, get real ones where possible)

## What it needs

- The `cad-renders` skill's stack: CadQuery 2.8.0, PyVista 0.49.3 and VTK 9.6.2 under `xvfb-run`, with
  ffmpeg and gifsicle. Add MuJoCo 4.0.1, `python-fcl`, CoACD, trimesh, manifold3d and psutil for the
  checks, Kokoro TTS and faster-whisper for narration. Python 3.12.
- **No GPU**: 4 cores and 16 GB. A whole-lab scene peaked at 6.7–7.7 GB, and a whole-lab 1080p frame took
  0.8 s after the speed-ups. Most rounds from 8 on ran 4.6–5.6 h of a 6 h job limit.
- Somewhere to keep renders that outlives the machine: commit them, or upload them.

## How a round went

1. **The person watched the last round's video and posted notes keyed to timestamps**, often with a
   screenshot: "28:08 that vacuuming seems pretty clearly to have interference with the machine."
2. **The agent kept a checklist in its tracking comment**, changed the models and scenes, and pushed each
   piece as it was finished.
3. **Every frame of every clip was checked**: the arm against itself and everything drawn (FCL), each
   instrument's own moving parts (MuJoCo), models against footage of the real machines.
4. **The clips went into one long video with chapters** and narration, uploaded unlisted. Each data
   panel carried a badge (REAL, COMPUTED or ILLUSTRATIVE), and the reply said what was done and what wasn't.

Details, with the scripts at their commits: [rendering-and-review.md](rendering-and-review.md).

## Prompts that moved the design

Short, concrete and checkable against the picture. All verbatim; the full list is in [timeline.md](timeline.md).

- "it should be the charge cups (high-purity Al and Cu ones) and adding the plugs inside the charge cups should be part of the visualization" ([#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6615464100))
- "the amount of sheen is a bit distracting. Looks like early 2000's renders." ([#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6615639964))
- "You could see if you could register the model to frames at different angles to help with refinement." ([#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6622322875)). It found the polisher was a different machine from the one modelled.
- "the robot arm didn't respect collisions with itself, at all. Passed through the MiR250 and collided with the vial holder." ([#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6623032979))
- "looks like that charge cup would fall straight off when being dosed into" ([#329](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6756130859)). The reply: "**You were right.**"
- "pick up round 8, at most 3 renders at once" ([#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6662117390)), words the agent itself had suggested after a 59-second "why did it fail again?"

## Where the person changed direction

The design changed most when the person changed their mind, and those changes needed repeating:

- **Rail → mobile manipulator.** "Just stick with the mobile manipulator setup." It took three prompts;
  a reused clip still showed the rail 13 days after a reply said "the rail is gone everywhere".
- **Options removed**: "Let's remove the retractable line option for now. It overcomplicates things",
  "I'm now not entirely sure what to use the OpenFlexures for", "I don't want to deal with HF".
- **Style**: candy-coloured powder and "technicolor jars" to grey; "A cringy human" to a skinned mesh;
  the VLMs from short to "closer to 30'" tall.

## What didn't work

- **A thirty-point list with "Take your full three hours."** The agent started eight render sub-agents and
  the runner was shut down, twice. A cap on parallel renders fixed it (`runner_guard.py`).
- **Targets the CPU couldn't meet.** "1080p at 30 fps" became 30 fps encoding over motion drawn at 6–15 fps.
- **"Fix collisions" with no definition.** Round 10 reported none under rules that let a gripper sink into
  fixtures; a screenshot forced a stricter audit.
- **Renders kept in git-ignored folders.** They went with the runner and had to be rendered again.
- **A note without `@claude`** started nothing, and two prompts at once on one issue made branches that clashed.

## Files here

- [timeline.md](timeline.md): the prompts in order, thread by thread, with what each round produced and cost.
- [rendering-and-review.md](rendering-and-review.md): the models, the scenes, the arm's moves and their
  checks, fitting models to footage, the long-form video, the runner, and how people reviewed.
- The `cad-renders` skill for the render pipeline, and `visual-requests` for how to phrase a request.
