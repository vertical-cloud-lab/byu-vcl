# Without the engine

The principles in [SKILL.md](SKILL.md) don't need this toolchain. Two routes that need only common tools.

## In PowerPoint (or Keynote, Google Slides)

One slide carries the session; a second slide is the end card.

1. **Slide size 16:9, text 24 pt or more.** Plan for about a third of the thread; quote it verbatim and mark
   cuts with "…".
2. **Context line** at the top: where it happened and the date (for example `project · issue 12 · 5 Jan`).
3. **The prompt** in its own text box. To type it in: *Animations → Appear*, then *Effect Options → Animate
   text: By letter*, with about 0.03 s between letters. A long prompt can appear whole instead.
4. **The agent's steps**, one paragraph each, appearing in the order they really happened (*Appear*, *By
   paragraph*). For a tick, put a ✓ text box beside each step and make it appear when that step finished.
5. **The evidence**, cropped to the part that matters (*Picture Format → Crop*), with your own large label or
   arrow; it appears with the step it supports. If the thread has no picture for a claim, leave a labeled gap
   ("no plot was posted") or ask the person for the real output. Don't make a look-alike.
6. **A clock** in a corner: one text box per beat with the real time ("22:49", "23:14, 25 min later"), each
   appearing as the one before disappears. Write the compression out when it is large ("1.5 h in 20 s").
7. **Order the clicks** in the *Animation Pane* so one thing changes at a time. For a self-running clip, set
   each effect to *After Previous* with delays, then *File → Export → Create a Video* (1080p).
8. **End card:** the point in one sentence and where the thread lives.

Show the slide full screen and read it from across the room before you call it done.

## From an existing screen recording

A recording of the session in a browser or on a phone already has the real visuals. Cut it to the beats:

```bash
# one beat: keep 22:49:07-22:49:20 of a recording that starts at 22:41:30, at real speed
ffmpeg -ss 457 -t 13 -i session.mp4 -c:v libx264 -crf 18 -an beat1.mp4
# a wait sped up 30x, with the speed on screen (a font file is needed for the label)
ffmpeg -ss 470 -t 900 -i session.mp4 -vf "setpts=PTS/30,drawtext=fontfile=DejaVuSans-Bold.ttf:text='×30':x=w-tw-40:y=40:fontsize=64:fontcolor=white:box=1:boxcolor=black@0.5" -an wait.mp4
# crop to the part that has the text and scale it up, so it reaches 48 px at 1080p
ffmpeg -i beat1.mp4 -vf "crop=640:360:300:200,scale=1920:1080:flags=lanczos" beat1_zoom.mp4
```

A 1080p desktop recording at 100 % zoom has about 16 px text, so it needs roughly a third of the screen
width, scaled up three times, before a room can read it. Burn in the real clock or a time label per beat,
and join the beats with `ffmpeg -f concat`. If you have several recordings of the same session (screen,
camera, instrument stream), put each on one wall clock first, by a clock visible in each.
