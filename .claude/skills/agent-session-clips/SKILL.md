---
name: agent-session-clips
description: Turns the record of an AI-agent session (an issue, pull request, chat log or notebook) into a short animated clip for a talk or web page, with the prompt typed in, the agent's steps ticking off, the evidence (photo, plot, video or log) beside the step it supports, and the real clock. Use when asked to animate or visualize an agent session, make a slide clip of a prompt and its result, or show how someone worked with an agent, including with PowerPoint alone. Not for syncing and editing camera footage, livestreams or several screen recordings into one video, or for a written case study.
---

# Agent-session clips

A viewer has a few seconds per beat and can't scroll back. They need to see what was asked, what the agent
did, and why the result can be believed. Build the clip around those three things and cut the rest.

## Principles

- **Evidence convinces; conversation doesn't.** A thread is mostly text, and text on a screen is the weakest
  proof. Put the photo, plot, video or log next to the step it supports, large enough to read. A screenshot's
  own labels are usually far too small, so crop or zoom to the part that matters and add your own large label
  saying what to look at, styled so it can't pass for part of the original. When someone doubts a result,
  show the result they doubt, even if it was posted earlier. If the record has no evidence for a claim, say
  so; don't draw a stand-in.
- **Quote exactly and show the cuts.** Copy prompts and replies verbatim and mark every cut with "…". A tidied
  prompt or an invented step makes the whole clip untrustworthy once someone checks it against the thread.
- **Show real time, compressed openly.** Keep a real clock on screen and label the speed or the time skipped
  ("×30", "skipping 2 h"), so a two-minute wait and a two-hour one don't look alike. Time is where clips
  mislead most easily.
- **Size text for the back of the room.** In a full-screen 1080p clip on a 13.33 in slide, 2 px ≈ 1 pt, so
  nothing under 48 px (24 pt). That holds about a third of a typical thread: choose the lines that carry
  the story.
- **One thing at a time.** Show the prompt large first, then in its place in the thread. When two items
  compete (a reply and a plot), show them in turn.
- **The speaker makes the claim.** No headline while the clip plays: it competes with the voice. Write the
  point as one sentence first; it becomes the end card. If you can't write it, the clip isn't ready.
- **Never leave the screen idle.** If nothing changes for a few seconds, show the work or cut the stretch.
- **Respect people.** Use roles ("the maintainer", "a student") unless the person agreed to be named, and
  don't guess anyone's gender from a name or handle. Check that a private thread may be shown, and cut file
  paths, e-mail addresses and anything else private.
- **Render by stepping time.** Draw each frame as a pure function of t and save frames one by one. Recording a
  live animation drops frames and never renders the same twice; stepping is exact and repeatable.
- **Check mechanically, then by eye.** At speed nobody notices a line sliced by a panel edge until it is on
  the projector. Run the clipped-text check, look at stills at full size, and only then render.

## Workflow

1. **Write the point** in one sentence.
2. **Pull the record:** the prompt verbatim, each step with its time (edit history of a live checklist, commit
   and comment times, log timestamps), the reply, and the evidence files, each with its source. On GitHub, see
   [setup.md](setup.md#reading-the-record-on-github).
3. **Storyboard the beats.** Each beat needs a quote or an artifact you can point to; drop any beat with
   neither. In the clips this was built for, 20–30 s held 3–5 beats plus a 3 s end card.
4. **Write the scene.** Copy [scripts/scenes/demo.js](scripts/scenes/demo.js), which uses the common blocks:
   `E.stage`, `E.human`, `E.agent`, `E.camera`, `E.image`, `E.timeline`, `E.endcard`. For more evidence use
   `E.videoTile`, `E.logtail`, `E.callout` and `E.task`; options are in the comments of
   [scripts/engine/engine.js](scripts/engine/engine.js). Download images and cut video frames locally first.
5. **Check, then render.** Fix what you find and repeat before the full render:
   ```bash
   cd scripts
   python render.py demo --stills 3,8,14   # PNGs in out/: look at each at full size
   python render.py demo --check           # exits 1 if any visible line of text is cut
   python render.py demo                   # out/demo.mp4 (1920x1080, 30 fps) and a poster
   ```
   `--bg "#FFFFFF"` matches a white slide. Needs Python with Playwright (Chromium) and ffmpeg; fonts differ
   between machines, so run the check where you render ([setup.md](setup.md)).
6. **Watch it once at the size the audience will see,** and compare every quote and time with the source.

## Without this toolchain

The principles carry over to PowerPoint (typed prompt, ticking steps and evidence as click builds, a clock
per beat, an end-card slide, then *Export → Create a Video*) and to cutting an existing screen recording (keep
the beats, speed up waits with a visible label, crop until text reaches 48 px). Step-by-step:
[without-the-engine.md](without-the-engine.md).

## Narration (optional)

Write `scripts/narration/lines.json` as `{"demo": [{"at": 1.0, "text": "..."}]}`, then run `python cues.py`,
`python narration/synth.py --asr` and `python narration/mix.py` from `scripts/`. The voice says why it
matters while the screen shows what happened; it never reads the screen aloud. `synth.py` fails if a line
runs into the next one or the end card, and `--asr` transcribes each line back, which catches mispronounced
names. Re-run `cues.py` after timing changes and `mix.py` after every render.

## Files

- [example.md](example.md): one worked storyboard, from a public thread.
- [without-the-engine.md](without-the-engine.md): PowerPoint and existing-recording routes.
- [setup.md](setup.md): installing, fonts, the voice, render times, reading GitHub threads.
