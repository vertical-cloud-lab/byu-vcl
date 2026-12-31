---
name: agent-session-clips
description: Turns a real AI-agent session (an issue, pull request or chat thread) into a short animated clip for a talk or web page, with the prompt typed live, the agent's checklist ticking, the evidence on screen and a real clock. Use when asked to animate or visualize an agent thread, make a slide clip of a prompt and its result, or show how someone worked with an agent. Not for screen recordings or for a written case study.
---

# Agent-session clips

A viewer has seconds to see what was asked, what the agent did, and why the result can be believed.
Build the clip around those three things and cut the rest of the thread.

## Workflow

1. **Say the point in one sentence.** It becomes the end card. If you can't write it, the clip isn't ready.
2. **Pull the record.** Get the prompt verbatim, the order the checklist really ticked in, the reply, the
   start and finish times, and the evidence the thread points to (photos, video, logs, plots). On GitHub, a
   comment's edit history (GraphQL `userContentEdits`) holds the earlier versions of a live checklist.
3. **Storyboard before layout.** List the beats. Each one needs a quote or an artifact you can link to.
   Drop any beat that has neither.
4. **Write the scene.** Copy [scripts/scenes/demo.js](scripts/scenes/demo.js). It shows the common blocks:
   `E.stage`, `E.human`, `E.agent`, `E.camera`, `E.timeline`, `E.endcard`. For evidence inside the
   picture, use `E.videoTile`, `E.logtail`, `E.callout` and `E.task`. Options are documented in
   [scripts/engine/engine.js](scripts/engine/engine.js).
5. **Check stills, then the text, then render.** Fix what you find and repeat before the full render.
   ```bash
   cd scripts
   python render.py demo --stills 3,8,14   # look at these at full size
   python render.py demo --check           # fails if any visible line of text is cut
   python render.py demo                   # out/demo.mp4, 1920x1080, 30 fps
   ```
6. **Watch it once at the size the audience will see,** and compare every quote and time with the source.

Needs Python with Playwright (Chromium) and ffmpeg.

## Principles

- **Show the evidence, not only the conversation.** A thread is mostly text. The photo, video or plot
  beside the step it belongs to is what convinces people.
- **One thing at a time.** If two items compete for attention, show them in turn.
- **Size text for the back of the room.** On a full-screen 1080p clip, 2 px is about 1 pt on a slide, so
  keep text at 48 px or more. That fits about a third of a thread: choose the lines that matter.
- **Compress time openly.** Show the real clock and a speed label, so a two-minute wait and a two-hour one
  don't look the same.
- **Quote exactly.** Mark every cut with "…". Never tidy a prompt or invent a step.
- **Leave the talking to the speaker.** No claim headline while the clip plays. The end card states the point.
- **Never leave the screen idle.** If nothing changes for a few seconds, show the work or cut the stretch.
- **Name people only with their agreement.** Use roles otherwise. Check that a private thread may be shown
  before you build from it.
- **Fix recurring faults in the engine,** not scene by scene. Every scene then gets the fix.

## Why it steps through time

Each component is a pure function of `t`. The renderer sets `t`, takes a screenshot and moves on, so no
frame drops and a re-render is identical. Keep it that way: no CSS animations, timers or unseeded randomness.

## Narration (optional)

Write `narration/lines.json` as `{"demo": [{"at": 1.0, "text": "..."}]}`, then run `cues.py`,
`narration/synth.py --asr` and `narration/mix.py`. The voice says why it matters while the screen shows
what happened. It never reads the screen aloud. `--asr` transcribes each line back, which catches
mispronounced names. Re-run `mix.py` after every render.
