---
name: visual-requests
description: Turns a vague request for a figure, diagram, render, animation or video into a spec with a purpose, a medium, a reference and conditions someone can check, and turns a reaction to a draft ("not what I had in mind", "wrong kind of figure") into feedback the maker can act on. Works from either side, a person writing or reviewing the request or an agent deciding what to ask and what to assume before drawing anything. Use when a visual is requested with little detail, when someone wants help phrasing such a request, or when a draft came back as the wrong kind of visual. Not for producing the visual itself (charts, CAD renders, slides have their own skills).
---

# Visual requests

A visual goes wrong in one of four ways: it serves the wrong purpose, it comes in the wrong medium, nobody
showed what good looks like, or nobody can tell when it's done. A wrong medium costs a full redo; a wrong detail
costs an edit. So settle the four parts below before anything is drawn, and check drafts against them.

## The four parts

| Part | What it answers | Weak | Usable |
| --- | --- | --- | --- |
| **Purpose** | Who looks at it, where, and what they should be able to do or know afterwards | "visualizations for the key steps" | "one clip per step, for operators who have never run the machine, so they know what goes where and in what order" |
| **Medium and format** | The kind of visual and its limits: size, length, resolution, file size, where it's posted | "similar to what you made before" | "a CAD-based 3-D render, an MP4 I can pause, labels on every part" |
| **Reference** | The source of truth for the content, and an example of the look, with what to take from each | "like the ones in those two earlier threads" | "geometry from the maker's drawing; motion like the assembly GIF at [link] (parts move along their real paths); section like [link] (cut faces tinted)" |
| **Checks** | Conditions someone can verify by looking at the result | "not cringey", "clear" | "nobody's arm reaches across the machine; nothing passes through anything; the cutaway opens only when the action goes inside" |

"Similar to X" and "a visual of Y" leave the medium open, and a maker will often meet them with the cheapest
medium that fits the words. Name the medium.

**Keep it short enough to act on in one pass.** Must-haves first; attach source material (SOP text, data,
photos) instead of pasting it, and state each fact once. A first request rarely needs more than a screen
(about 150 to 300 words). A correction, when the files are already shared, is often one to three sentences.
Every extra paragraph is one more thing to miss. In the threads this skill was drawn from, the short
follow-ups all worked, and the one long request with seven deliverables lost its visual.

## When you are the agent receiving a request

1. **Fill in the four parts from what you were given.** The source documents usually answer more than the
   request does. Mark each part as given, inferred or missing.
2. **Ask only what would change the medium or force a redo if guessed wrong.** That is usually the audience or
   where it will be shown. Ask at most three questions, each with your default ("I'll assume X unless you say
   otherwise"), so a one-word reply unblocks you.
3. **Assume everything else and write the assumptions down**, next to the spec, so a reviewer can overrule
   one in a line.
4. **Send the spec with the cheapest preview that tests your riskiest guess**: a storyboard, a contact sheet of
   key frames, or one still. Not the finished video. Make it reviewable: number the panels, frames or steps
   so feedback can point at them.
5. **Before sending a draft, check it against the checks yourself** and say which pass, which fail and which
   you couldn't check. Say what in it is measured, what is estimated and what is only illustrative.
6. **If the visual is one item in a long list of deliverables**, give it its own checkpoint. Bundled with six
   other tasks, a visual tends to be done first and never revisited (seen once, in the example below).

Spec template, short enough to paste into a reply:

```markdown
**Purpose:** <audience>, <where they'll see it>, so that they can <do or know what>.
**Medium:** <kind of visual>, <format, size, length, file limits>.
**Content source:** <SOP, drawing, data, photos>. Where these don't say, I'll <assume and mark it>.
**Look:** like <specific image or figure>, taking <what about it>.
**Checks:** 1. ... 2. ... 3. ... (things you can verify by looking)
**Assumed (overrule any):** ...
**Questions (defaults in brackets):** ...
**Next:** <cheapest preview> by <when>, then the full version after your OK.
```

## When you are the person asking

Write the same four parts, in about a screen. Also:

- **Link the specific image you mean**, not a whole folder, thread or paper, and say what to copy from it
  (the angle, the cutaway, the labeling, the pacing).
- **Say what must be physically true** when the visual shows a procedure: what a person can reach, the order
  of steps, what may never pass through what, when an inside view should appear.
- **One visual per request**, or at least its own checkpoint, as in step 6 above.
- **Say what the maker should do with gaps**: "where there's no drawing, take proportions from the video
  frames and say on screen that the model isn't measured" stops both stalling and invention.

## Feedback on a draft

1. **First decide: wrong kind of visual, or right kind with wrong details?** Say which, first. If the medium
   is wrong, restate the purpose and the medium you want, keep only the content errors that would carry over
   to a new draft (wrong order, wrong numbers, impossible motion) as checks, and skip cosmetic fixes; that
   draft will be replaced, not edited.
2. **Point at a location** for every problem: the panel, frame, timestamp or label.
3. **Say what is wrong and what should be true instead**, in checkable terms: "the crucible passes through
   the side arm above the furnace; it should go around it, so check the step order", not "looks off". Use the
   source's numbers.
4. **Say what to keep**, so the next draft doesn't lose it.
5. **Show the target** when words aren't enough: a sketch, an example figure, a photo.
6. **Put must-fix items first and stop at about seven.** The verdict, the numbered fixes, the target and
   what to keep fit on a screen. Put each number a check depends on into that check, once, and attach the
   full source rather than pasting it.
7. **Mark a change of mind as a decision** ("drop the operator figure"), and repeat it in later requests
   that touch the same visual. A preference said once tends to come back in reused material.

Short follow-ups that worked when the context was already there: "Show what you mean, visually (e.g. with
a GIF)."; "the cutaway should appear only when the action goes inside"; "parts pass through each other like
ghosts: check the order of the steps too"; "make it an MP4 I can pause to see which part goes where".

## Example

[example.md](example.md): one before-and-after pair, a 2-D diagram with a stick-figure operator and then a
3-D CAD render of the same machine step, with what the second request did differently and why the wording
can't take all the credit.
