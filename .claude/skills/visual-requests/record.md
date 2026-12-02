# The record behind the checklist

Sources: the comments (linked), each run's `TRIGGER_TEXT` and result block in the Actions log, and the
commits. The logs hold no transcript, so what a run did is known only from its comments, commits and files.
Times are UTC unless marked MDT.

Three threads have moved to other repos since, which changed their comment IDs: byu-vcl #124 is now
[digital-alloy-lab#142](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/142), #222 is now
[digital-alloy-lab#152](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/152), and #239 is now
[robot-arms#4](https://github.com/vertical-cloud-lab/robot-arms/issues/4). The prompts below are as posted.

## Contents

1. [The first prompt and its run](#1-the-first-prompt-and-its-run)
2. [The second prompt and its run](#2-the-second-prompt-and-its-run)
3. [Short follow-ups that worked](#3-short-follow-ups-that-worked)
4. [Requests that cost rework](#4-requests-that-cost-rework)

## 1. The first prompt and its run

Posted by sgbaird on byu-vcl #124 at 2026-10-03T03:35:30Z (Oct 2, 21:35 MDT). Now
[digital-alloy-lab#142, comment 6353376613](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/142#issuecomment-6353376613).
In full:

```text
@claude+fable this is pretty heavily tied to https://github.com/vertical-cloud-lab/byu-vcl/issues/222 (which contains a lot of info related to the training we did), but since this issue specifically calls out training, I want you to make a (non-closing) PR titled "Atomizer installation and training videos, SOP, and compilations", and you can get started by downloading the many and various videos that got uploaded to byu-vcl youtube channel, transcribing it with the largest whisper model you can handle, pulling out keyframes (screenshots/snapshots) from it along with items from the transcript, all of which can help serve as our own documentation related to the before, during, and after of atomizer runs. I.e., synthesize all of that info. In tandem with that, similar to what you've done with GIFs and visualizations in #234 and #245, I want you to divy up core steps and create similar visualizations for core or key steps involved with the atomization process. For at least one, test out having a sort of human-style operator doing motions vs. just showing things moving on their own (if it's not entirely cringey and is visually meaningful/helpful, I'd lean towards the human-style operator videos, but probably where the operator is semi-transparent so that it's easier to see what's happening). Likewise, I'd also like you to maintain a rigorous log of timestamps for all the relevant places in the various videos, where it's a youtube timestamped link that someone could open and navigate to immediately (make it so it doesn't autoplay though). This is a very large task, you might hit your 3 hr limit, so if you get close to it, save your work so I can send a follow-up ping for you.

After you've gone through above, I want you to create a set of narrated tutorial videos (use actual human narration where it's available, otherwise you can add your own generated narrated version with "Steffen" voice at 1x, uploaded to youtube as unlisted for me to review), put in an unlisted youtube playlist on BYU VCL youtube channel, leveraging content from above (including taking snippets of videos from our videos, content you've generated, content from other issues/PRs in this repo or other vcl repos). Send me the youtube playlist link here.
```

- 368 words. About 92 are about the visuals. It points at whole PRs, and never says "3D", "CAD",
  "render", "cutaway" or "section".
- The visuals are one of about seven deliverables: download, transcribe, keyframes, a synthesised SOP,
  step visuals, a timestamp log, narrated tutorials in a playlist.

**Run** [37093714612](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/37093714612):

| | |
| --- | --- |
| Model | `@claude+fable` → Fable 5.1 (`claude-fable-5-1`), effort max, Opus as fallback |
| Claude Code | v2.1.288 |
| Time, turns, cost | 2 h 23 m, 154 turns, $81.49 |
| Start | a new branch from `main` at `8c4b598`. None of the referenced render code was in the working tree; the PRs' branches were fetched |
| Context | the issue thread: body, 18 comments, 22 installation photos (none of them a render) |
| Visuals | committed 42 min in ([`0e3e90d`](https://github.com/vertical-cloud-lab/byu-vcl/commit/0e3e90d)). None of the 15 later commits touches them |
| End | its last comment update failed with `401 Bad credentials` at 2 h 23 m, consistent with the one-hour token having expired |

**What it made** ([result comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/142#issuecomment-6353376702)):
eight schematic step GIFs and an operator variant of the loading step, from
[`atomizer_steps.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3803f3b/atomizer-training/viz/atomizer_steps.py):
a 2-D matplotlib side section interpolated between keyframes, 640 × 480 at 10 fps.
[`03_furnace_load_operator.gif`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3803f3b/atomizer-training/viz/out/03_furnace_load_operator.gif)
is 90 frames, 1.27 MB. The comment describes them as "in the GIF-per-step style of" #245 and #232 (the
prompt said #234 and #245). The [README](https://github.com/vertical-cloud-lab/byu-vcl/blob/3803f3b/atomizer-training/viz/README.md)'s own verdict:

> **Cringe check:** a stick figure with an articulated arm reads as a diagram, not as a person, so it avoids the uncanny feel of a rendered human. It is deliberately not a photo overlay. The arm is a two-link inverse-kinematics reach, so the motion is smooth rather than teleporting.

Why the arm stretched, from `operator()`:

```python
sx, sy = x + 1.5, 42.0          # shoulder
L1 = L2 = 11.0                  # upper arm and forearm: 22 units of reach
dx, dy = hx - sx, hy - sy
d = max(1e-6, min(math.hypot(dx, dy), L1 + L2 - 0.5))   # the elbow is solved for a clamped distance...
...
ax.plot([sx, ex, hx], [sy, ey, hy], ...)                 # ...but the forearm is drawn to the unclamped hand
```

The loading step's hand targets are 40–60 units from the shoulder, 1.8–2.7 times the arm's reach, on a
figure 39 units tall.

## 2. The second prompt and its run

The first comment on [byu-vcl#255](https://github.com/vertical-cloud-lab/byu-vcl/pull/255#issuecomment-5966425543),
by sgbaird at 2026-10-03T06:38:11Z (00:38 MDT), 39 minutes after the first run ended. In full:

```text
@claude you got lazy, you were meant to at least start with whisper. Oh man, that animation previewed in the issue is hilariously bad. I don't think the users of the atomizer will have Elastigirl / Mr. Fantastic powers.

I was picturing a nice, CAD-based render in 3D. What you showed looks terrible in comparison to the assembly GIF in https://github.com/vertical-cloud-lab/byu-vcl/issues/239#issuecomment-5851017470, the static 3D cross section render in https://github.com/vertical-cloud-lab/byu-vcl/pull/232#issuecomment-5844257111, and the assembly GIFs in https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5965199346

I started looking at the videos. Kind of strange that the first section is the video from Gage that predates a lot of the renovations and install

Such weird choice of order and transitions.. 

Also noting we'll probably want to do some video stabilization for video excerpts, like the shaky https://youtu.be/p6jlgTJEOw4?si=mGsNT1jz29FwtWut&t=153

Tutorial 1 is a bit better. Still kind of lacking cohesion. Would probably benefit from a draw.io at the beginning outlining major steps. Similarly, would be good to have that for the first video, too.

Also, maybe swap back to "Andrew" voice. Steffan is more muted, and I'm not sure that works as well here.
```

- 181 words. About 62 are about the visuals.
- It does not say how many steps, which views, or whether to keep the operator.
- "You got lazy ... whisper" was only partly fair: the first run reported Whisper on 16 of 26 videos, and
  the description the second run saw said the queue was still running.

The three renders it set as the bar:

| Its words | Link (where it is now) | What it is |
| --- | --- | --- |
| "the assembly GIF" | [robot-arms#4, comment 6089392991](https://github.com/vertical-cloud-lab/robot-arms/issues/4#issuecomment-6089392991) | the PiPER camera mount's [`assembly_steps.gif`](https://github.com/vertical-cloud-lab/byu-vcl/blob/5d5e33a/piper-camera-mount/renders/assembly_steps.gif): CadQuery and PyVista, 760 × 570, 51.6 s, 4.4 MB |
| "the static 3D cross section render" | [byu-vcl#232, comment 5844257111](https://github.com/vertical-cloud-lab/byu-vcl/pull/232#issuecomment-5844257111) | [`crucible_cutaway.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/323adba/atomizer-charge/cad/renders/crucible_cutaway.png): build123d and PyVista, 1500 × 1080 |
| "the assembly GIFs" | [byu-vcl#234, comment 5965199346](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5965199346) | the OT-2 lid mount's [`assembly_steps.gif`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0d1fbfa/ot2-overhead-camera/lid-mount/renders/assembly_steps.gif) and [`window_cutting.gif`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0d1fbfa/ot2-overhead-camera/lid-mount/renders/window_cutting.gif), 960 × 720 |

The #234 comment was posted during the first run, but earlier versions of the same two 3-D GIFs were
already on #234's branch when that run started. So "#234" in the first prompt already pointed at CAD GIFs.

**Run** [37103715964](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/37103715964):

| | |
| --- | --- |
| Model | `@claude` → Opus 5.5 (`claude-opus-5-5`), effort max, no fallback |
| Claude Code | v2.1.288 |
| Time, turns, cost | 1 h 30 m, 236 turns, $63.79 |
| Start | the PR branch at `3803f3b`, holding the first run's `viz/`. The same reference branches were fetched |
| Context | the PR description (the first run's summary), the changed-file list and the comment. No images |
| Visuals | the CadQuery model 44 min in ([`982b0a0`](https://github.com/vertical-cloud-lab/byu-vcl/commit/982b0a0)), all ten animations rendered by 77 min ([`838e892`](https://github.com/vertical-cloud-lab/byu-vcl/commit/838e892)) |

**What it made** ([result comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/255#issuecomment-5966428160)):

> **CAD-based 3D render.** The stick figure and the matplotlib schematics are gone. [`viz3d/`] is a CadQuery model of the machine, rendered with PyVista like vertical-cloud-lab/robot-arms#4 and vertical-cloud-lab/byu-vcl#234.

Its `scene.py` says it follows the PiPER mount's `animate.py`, and its `model.py` copies the crucible from
#232's `charge_cad.py`. Both were on fetched branches, not in the working tree. The README explains the
missing operator: "hands are implied by the parts moving. Draft 1 tried a semi-transparent stick-figure
operator on the loading step; in review it read as a cartoon (an arm stretching across the machine
misstates what an operator can reach), so it was dropped." Its caveat: "**The 3D model isn't measured.**"

The next comment ([5969452927](https://github.com/vertical-cloud-lab/byu-vcl/pull/255#issuecomment-5969452927))
began the corrections that the `cad-renders` skill's examples follow.

**What the record can't show:** why the first run chose 2-D; whether either run opened the linked images;
how much of the difference is the model (Fable 5.1 to Opus 5.5) and how much the prompt, since the
branch, the context, the scope and the feedback all changed at the same time.

## 3. Short follow-ups that worked

Each of these produced what was asked for in one run.

| Prompt (verbatim) | Thread | What came back |
| --- | --- | --- |
| "@claude can you make that in a mp4 that i can pause as see exactly which parts go where" | [#234](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-6066616475) | a 1080p30 MP4 with chapters, labels on every part, new parts highlighted, a held frame with each part beside its place. The reply: "the mp4 video you made is great. in the future please give a mp4 in a similar style" ([comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-6067568339)) |
| "@claude show a semi-slow GIF of the assembly steps, and use a Pi with the mcmaster credentials to get STEP files or whatever for the recommended button screws to bring into the render as well." (first sentence) | [#234](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5843059796) | the first assembly GIF, with the vendor's screw models. Later versions of it are one of the three references above |
| "Show me visually what you mean here, close-up, and what would happen when trying to overtighten the load to close the gap vs. without (if CalculiX can show that deformation occurring)" | [#245](https://github.com/vertical-cloud-lab/byu-vcl/pull/245#issuecomment-5972556763) | a close-up and an overtightening GIF; the new model corrected the agent's own earlier figure ("at about 130 N", not 200 N) |
| "Show what you mean, visually (e.g., with a GIF)." | [robot-arms#10](https://github.com/vertical-cloud-lab/robot-arms/pull/10#issuecomment-6132195223) | `wrist_zoom.gif` and a side-by-side comparison |
| "@claude that's nice that you have the cut-out, but the cut-out should be introduced at the appropriate time. For example, opening the lid initially without the cut out, but after that can put the cutout. Similarly, for the later steps" (first sentences) | [#255](https://github.com/vertical-cloud-lab/byu-vcl/pull/255#issuecomment-5969452927) | cutaways that open only when a step goes inside |
| "@claude looks much better, but there are some strange interference movements (for example, the crucible passing through the side arm that hovers above the z-axis of the furnace). Again, just some things that are passing through other things like ghosts, which gets me wondering if the steps are in the right order, too" | [#255](https://github.com/vertical-cloud-lab/byu-vcl/pull/255#issuecomment-5972268534) | an interference replay of every animation, and fixes until it found none |
| "@claude re-render" | [#255](https://github.com/vertical-cloud-lab/byu-vcl/pull/255#issuecomment-6344381556) | every animation re-rendered. Two words were enough because the scripts and the reason were already on the branch |
| "@claude the amount of sheen is a bit distracting. Looks like early 2000's renders." (first sentences) | [#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6615639964) | normals split at hard edges, specular toned down, a key light |
| "@claude Noting that the robot arm didn't respect collisions with itself, at all. Passed through the MiR250 and collided with the vial holder." | [#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6623032979) | a collision checker, a path planner and an audit used in every later round |
| "You could see if you could register the model to frames at different angles to help with refinement." (one sentence of a longer prompt) | [#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6622322875) | `register.py`, which fits each model to video frames. Over later rounds the fits showed that two instruments had been modelled as the wrong machine |

What they share: each says what to show or what is wrong, in terms that can be checked against the
picture, and the files or context needed were already on the branch.

## 4. Requests that cost rework

- **A visual bundled with six other deliverables** (section 1).
- **Two workflows' tags in one comment.** A long, careful correction on #255
  ([6032439000](https://github.com/vertical-cloud-lab/byu-vcl/pull/255#issuecomment-6032439000)) asked, in its
  last step, for a list that a later `@claude-youtube` run could use. The mention started that workflow
  instead of `@claude`, and the comment had to be posted again.
- **A change of direction said once.** On #318, removing a rail from the design took three prompts, and
  collisions came up in six (`vertical-lab-design` skill).
- **Targets the runner can't meet.** "1080p at 30 fps" and "re-render everything" on #318 were never fully met;
  the agent said so each time.
- **Questions that slowly moved the goal.** On #234, a run of placement and coverage questions turned the lid
  camera's goal from one well plate to the whole deck, until "This is meant to be looking exactly over a single well
  plate at a high resolution. Not sure where that context got lost"
  ([comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-6284269896)) set it back (`cad-renders` skill, [examples](../cad-renders/examples.md)).
