---
name: visual-requests
description: How to ask an agent for a render, animation or other visual so that the first draft is the kind you meant. Written from one real pair of prompts for the same atomizer step, sent three hours apart. The first got a 2-D matplotlib diagram with a stick figure whose arm stretched across the machine. The second got a CadQuery model rendered in 3-D. Use it when writing or reviewing a request for a visual, or when one came back in the wrong medium. It also lists the short follow-up prompts that worked in the same threads.
---

# Asking for a visual

The same step of an atomizer run (loading the furnace) was asked for twice, three hours apart.
Both prompts are quoted here; the full texts, run records and sources are in [record.md](record.md).

![The furnace-loading step from the first request (left: matplotlib, operator figure) and the second (right: CadQuery and PyVista, cut away)](img/furnace_load_before_after.png)

## The first prompt: a diagram

Posted 2026-10-02, 21:35 MDT, on the atomizer installation issue, now
[digital-alloy-lab#142](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/142#issuecomment-6353376613).
The visual part, verbatim, from a 368-word prompt that asked for about seven things:

> In tandem with that, similar to what you've done with GIFs and visualizations in #234 and #245, I want you to divy up core steps and create similar visualizations for core or key steps involved with the atomization process. For at least one, test out having a sort of human-style operator doing motions vs. just showing things moving on their own (if it's not entirely cringey and is visually meaningful/helpful, I'd lean towards the human-style operator videos, but probably where the operator is semi-transparent so that it's easier to see what's happening).

The run committed eight step GIFs and an operator variant 42 minutes in, drawn with matplotlib
("matplotlib, no CAD"), and never came back to them
([`atomizer_steps.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3803f3b/atomizer-training/viz/atomizer_steps.py)).
Its README judged that the stick figure "reads as a diagram rather than cringe". In the code, the elbow
is solved for an arm 22 units long, but the forearm is drawn to the hand target, 40–60 units from the shoulder.

## The second prompt: a CAD render

The first comment on [byu-vcl#255](https://github.com/vertical-cloud-lab/byu-vcl/pull/255#issuecomment-5966425543),
2026-10-03, 00:38 MDT. The visual part, verbatim:

> Oh man, that animation previewed in the issue is hilariously bad. I don't think the users of the atomizer will have Elastigirl / Mr. Fantastic powers.
>
> I was picturing a nice, CAD-based render in 3D. What you showed looks terrible in comparison to the assembly GIF in https://github.com/vertical-cloud-lab/byu-vcl/issues/239#issuecomment-5851017470, the static 3D cross section render in https://github.com/vertical-cloud-lab/byu-vcl/pull/232#issuecomment-5844257111, and the assembly GIFs in https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5965199346

(The first link's thread has since moved to [robot-arms#4](https://github.com/vertical-cloud-lab/robot-arms/issues/4#issuecomment-6089392991).)
The next run had a CadQuery model of the machine 44 minutes in, and ten step animations with cutaways
by 77 minutes ([`viz3d/` at `9cddf3c`](https://github.com/vertical-cloud-lab/byu-vcl/tree/9cddf3c/atomizer-training/viz3d)).
How those were built is the `cad-renders` skill.

## What the second prompt did that the first didn't

1. **It named the medium**: "a nice, CAD-based render in 3D". The first asked for visualizations
   "similar to" earlier ones, and a matplotlib GIF meets that literally. The first run's README
   even called its output "in the spirit of" the 3-D clips it was meant to match.
2. **It linked the bar as three specific comments and said what each showed**: "the assembly GIF",
   "the static 3D cross section render", "the assembly GIFs". The first named two whole PRs, and the
   run went on to cite a different one (#232 for #234).
3. **It said what was wrong in terms anyone can check**: no one's arm reaches across the machine.
   The next run dropped the figure: "hands are implied by the parts moving".
4. **It set a comparison**: "looks terrible in comparison to". The reply had to beat named images.

What it left open came back as the next correction: when to show the cutaway ("the cut-out should be
introduced at the appropriate time").

## Don't credit the wording alone

Much else changed between the two runs, and the record can't separate their effects:

| | First run | Second run |
| --- | --- | --- |
| Model | Fable 5.1 (`@claude+fable`), effort max | Opus 5.5 (`@claude`), effort max |
| Branch | new, from `main`: the reference code was only on other branches | the PR branch, holding the first run's diagram to replace |
| Context | the issue thread, with 22 installation photos | the PR description, the changed-file list and the comment |
| Scope | about seven deliverables, including transcribing about 11 h of video | four fixes |
| Feedback | none | a failed draft, and what was wrong with it |

No transcript survives, so it isn't known why the first run chose 2-D, or whether either run opened the
linked images. Both used the same Claude Code version.

## Checklist

From these two prompts and the follow-ups that worked in the same threads ([record.md §3](record.md#3-short-follow-ups-that-worked)):

- **Name the medium**, and the method if you have one in mind: "CAD-based render in 3D", "an mp4 that i
  can pause", "register the model to frames".
- **Link the bar** as comments or images, not whole PRs, with a few words on what each one shows.
- **Say what it's for**: "see exactly which parts go where" got labels on every part, chapters and held frames.
- **Say what's wrong, or what must be true, in checkable terms**: reach, order, what passes through
  what, when something appears.
- **Give the visual room.** Asked for as one of seven deliverables, it was done in the first 42 minutes
  and never revisited.
- **Repeat a change of direction** in each request it affects. On the vertical lab, removing a rail took
  three prompts (`vertical-lab-design` skill).
- If your setup routes requests by tag, **keep other tags out of the text**: a correction on #255 that
  mentioned another workflow's tag went to that workflow instead.

## Files here

- [record.md](record.md): both prompts in full, both runs (model, time, cost, branch, context, commits),
  what the record can't show, and the short follow-ups that worked, with links.
- [img/furnace_load_before_after.png](img/furnace_load_before_after.png): the same step from each run.
