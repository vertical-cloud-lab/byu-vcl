# How the vertical-lab renders were made and reviewed

From the files on [#318's branch at `0b3a493`](https://github.com/vertical-cloud-lab/byu-vcl/tree/0b3a493/vertical-lab):
the [README](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/README.md) (one section per round,
newest first, each opening with the request it answers), the
[feedback ledger](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/notes/feedback_ledger.md), and
the scripts. By 2026-12-01 the folder held 161 Python scripts and 89 GIFs, 129 MP4s and 254 PNGs, from 1,148 commits.

## Contents

1. [The models](#1-the-models)
2. [The scenes](#2-the-scenes)
3. [The arm's moves, and checking them](#3-the-arms-moves-and-checking-them)
4. [Fitting the models to footage](#4-fitting-the-models-to-footage)
5. [One long-form video per round](#5-one-long-form-video-per-round)
6. [Living inside a 4-core runner](#6-living-inside-a-4-core-runner)
7. [How people reviewed](#7-how-people-reviewed)
8. [What the renders found](#8-what-the-renders-found)

## 1. The models

The README's table [The models, one by one](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/README.md#the-models-one-by-one)
lists, for each model in the scene, where it comes from. There were three kinds:

- **Vendor CAD and descriptions, fetched at run time and hash-checked, never committed.**
  Opentrons' OT-2 STEP, Universal Robots' ROS 2 description at a pinned commit (meshes and the
  calibrated kinematics: "FK matches UR's DH table to 3e-7 mm"), PickNik's Robotiq 2F-85
  description, and later Opulo's LumenPnP FreeCAD assembly ("read and cited, not committed").
- **The lab's own designs, copied verbatim at a pinned commit** so each model has one source: the
  multi-doser's `params/parts/layout/kinematics.py` from powder-doser, `lab_models/` from another
  PR, and `repowder/model.py` (the atomizer model from the `cad-renders` skill's #255).
- **Built from published figures** when the maker publishes no CAD. The Kardex Shuttle XP 500
  was rebuilt from Kardex's renders, fact sheet and a dealer's order sheet. Each number has its
  source in a table ([The Kardex Shuttle XP 500](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/README.md#the-kardex-shuttle-xp-500)).

The multi-doser moves through its own `layout.placements(State(...))`, so "the chain, the
carriages, the station's linkage, the tilt and the auger turn are its real kinematics".

## 2. The scenes

[`scene.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/scene.py) is the atomizer's
`scene.py` with the atomizer loaders taken out (`cad-renders` skill, `scripts/scene.py`). Groups ride on groups, so
equipment rides on its tray and the tray on the lift. Frames render at 1280 × 720 to an MP4 and a GIF, with PIL text.
`PREVIEW=1` gives a contact sheet of the last frame of each sub-step.

Style changes made in review on #318:

| What was said | What changed |
| --- | --- |
| "the amount of sheen is a bit distracting, looks like early 2000s renders" | normals split at 35°, specular on a curve of each material's shininess, key light from upper left with a weaker headlight. SSAO was tried and dropped: "eight times slower per frame on the runner's software renderer, for little visible difference" |
| "Vibrant service-line flow over the top" | muted |
| "Candy-coloured powder", "Technicolor jars" | grey powder, then a legend, then grey |
| "What are the yellow boxes?" | "power and network drops; now grey and labelled" |
| "A cringy human" | `people.py`: MakeHuman's CC0 base mesh, skinned in numpy, dressed |

(Quotes from the [feedback ledger](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/notes/feedback_ledger.md) and the `scene.py` docstring.)

## 3. The arm's moves, and checking them

Straight-line moves solve the UR's inverse kinematics every frame. At first, joint moves
interpolated straight from one pose to the next and nothing checked them. Then came the review
comment: "the robot arm didn't respect collisions with itself, at all. Passed through the MiR250
and collided with the vial holder." ([README](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/README.md#the-arms-collisions-checked-and-planned-round))

What changed ([`collide.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/collide.py),
[`notes/arm_collisions.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/notes/arm_collisions.md)):

- FCL checks on the meshes as drawn: the arm against itself and everything visible.
- The nearest IK solution that is clear, not just the nearest.
- RRT-Connect round obstacles, then shortcutting, with a cap on how high a detour may lift the arm.
- `ARM_AUDIT=1` runs a clip without rendering, checks every frame and writes `out/collisions/<clip>.json`.
- In later rounds every clip audits itself while it renders. Each round's README has a table of
  "arm frames in collision" and "moving-part frames" per clip, which reached 0 for every clip in round 19.

The first audit, by clip: 130 of 1,140 frames → 0, 216 of 1,138 → 0, 543 of 2,372 → 97. What was
left needed new poses or new hardware (an ejector pin), not more planning. MuJoCo ran every model's
tour for interference too (`interference.py`).

## 4. Fitting the models to footage

[The models against real footage](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/README.md#the-models-against-real-footage):

1. `frames.py` finds moments that show a machine whole, from storyboard thumbnails, then fetches
   single 720p frames. YouTube refused player extraction from the runner ("Sign in to confirm
   you're not a bot"), so fetching ran on a machine with a residential connection.
2. Points and edges are picked on each frame: corners, screen corners, circle edges.
3. `register.py` fits each frame's camera, and the model's unpublished proportions, using the
   published size as the scale.
4. It draws the model's outline over each frame, "so a wrong shape shows up as a gap". A held-out
   frame checks the result.
5. `register.py sheet` lays out footage, the model at an older commit, and the model now, one row
   per machine.

Ten instruments were refitted this way. Two turned out to be different machines from the ones
modelled. "It is the lab's LECO PX500, not the Buehler EcoMet 30 that was modelled", and the XRD
was the 6th-generation MiniFlex "not the MiniFlex 600 its title said".

## 5. One long-form video per round

Each clip renders on its own, from its own script, with its own GIF, MP4 and JSON.
[`longform.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/longform.py) puts them in order
with chapter cards, narrates from `narration.json` (Kokoro TTS), and uploads to YouTube (public for round 12, unlisted
for most rounds) with the chapter timestamps in the description. By round 19 it was 1:32:55 with 73 chapters, at 1280 × 720 and 30 fps.

- The narration is checked by ear and by machine. Changed lines are transcribed back with
  faster-whisper (base.en and small.en). After "Potentiostat is mispronounced in the narration ...
  'MiR' should be pronounced 'meer'", every line is spoken from phonemes (`longform.SAY` / `IPA`).
- "One video, no separate clip uploads", after YouTube's daily upload limit.
- Footage that wasn't the lab's came out when it was spotted: "that's not my video. That's from
  AMAZEMET", and "that's aluminum slag/scrap ... a better jar photo".

## 6. Living inside a 4-core runner

- **Overload kills the runner.** "Two round-8 sessions on PR #318 lost their runner to 'The runner has received a
  shutdown signal' with eight agents rendering, auditing and encoding at the same moment." Asked why a run failed
  again: "The runner was shut down for overload, not by the token." The fix is
  [`runner_guard.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/runner_guard.py):
  heavy jobs wait for one of three slots and for free memory, and a watchdog stops the biggest job if memory runs out.
  The request was "at most three renders at once; pick up the other PRs; check for new comments every 30 min".
- **Renders left in git-ignored folders die with the runner.** Round 12's 1080p renders did, "so every clip had to be
  rendered again". Later rounds recovered unchanged clips by cutting them back out of the previous round's YouTube
  upload, matching every frame count (`r15_recover.py`).
- **A frame two to three times cheaper**: FXAA instead of SSAA, depth peeling only on frames with something see-through
  and at 3 passes (`cad-renders` skill, techniques §1).
- **Parallel sessions.** From round 8, a round's list was split across helper agents ("streams"), each on its own
  files, rendering through the guard's slots. Some got their own stacked PRs (#320, #321, #327, #328, #331, #332, #353).

## 7. How people reviewed

- **By watching the round's video and replying with timestamps.** Examples from the ledger: "9:09
  self-inconsistency"; "8:37 vial lying flat"; "28:08: the vacuuming hits the machine"; "32:20:
  can't see the tensile test"; "2:14: cameras by the jars and a UPS at the back waste vertical
  space"; "20:05, 'that's not my video. That's from AMAZEMET'".
- **The feedback ledger.** On Nov 7 the request was: "You probably still have a lot to do if you carefully comb
  through all my feedback here and do some careful thinking, considering that this is meant to help us simulate as
  realistically as possible in order to make things more seamless in an actual implementation." The answer was
  `notes/feedback_ledger.md`: every point from #303 and #318, its status (✅, 🟡, ❌, ↪ superseded, 💬 answered) and
  where it landed. The ledger also catches asks that were never answered. One of the first points on #303 (Oct 27,
  "Could we design and build our own VLM to ASHRAE") was still unanswered when the comb-through began 11 days later.
- **Before and after, side by side.** `r18_compare.py` and `r19_compare.py` put the same moment of a clip from the
  last round's video and this round's render next to each other. `register.py sheet` does the same against footage.
- **Audit tables in every round's README**: per clip, the length, frame rate, frames checked, arm frames in collision
  and moving-part frames.

## 8. What the renders found

The renders checked the design as well as illustrating it. Some of what they turned up, from
[Things the model shows](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/README.md#things-the-model-shows)
and the ledger:

- "The multi-doser is 3.5 mm too tall for the opening" (731 mm against Kardex's 727.5 mm product
  height plus 20 mm clearance).
- The vial is captured between its cup and the funnel, so an arm can't lift it straight out. "A
  robot-served station needs the funnel to clear the mouth, or a cup open at the front."
- "Could a HIP fit on the VLM? No: 1300 mm tall and 1100 kg."
- A bar can't be taken off the wire EDM's catch shelf by any pose as modelled. "An ejector pin to
  lift the bar is the fix."
- "Crucible automation is very hard": written up, and "the crucible stays a person's job".
