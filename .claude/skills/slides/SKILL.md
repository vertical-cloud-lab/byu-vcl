---
name: slides
description: Plan, build or critique a scientific talk's slides following Jean-luc Doumont's rules (one message per slide, stated as a sentence; evidence, not text; a handout for details), using the lab's HTML slide template (presentations-and-posters/slide-template), which exports PDF and PNG and flags topic-label titles and text-heavy slides. Use when someone asks for a talk, a slide deck, slides from a paper or poster, or feedback on slides.
---

# Slides

Reasons and sources: [`presentations-and-posters/principles.md`](../../../presentations-and-posters/principles.md)
(§1–2 and §4). Template: [`presentations-and-posters/slide-template/`](../../../presentations-and-posters/slide-template/).
Notes on the source lecture, with its slides: [`sources/doumont-2013-creating-effective-slides/`](../../../presentations-and-posters/sources/doumont-2013-creating-effective-slides/).

## 1. Plan before making a single slide

Doumont: "do slides right, or not at all: first plan, structure, and practice".

1. **Audience and purpose.** Who is in the room, what do they already know, and what should they
   be able to do afterwards? Effective communication is getting the audience to pay attention to,
   understand and be able to act upon a maximum of messages, within the time.
2. **Main message**, one sentence. If you can't write it, you're not ready to make slides.
3. **Tree**: main message → 2–4 main points → subpoints. In a first approximation, **each subpoint
   is one slide**.
4. **Write every slide's message first**, as full sentences, as a list. Read the list top to bottom:
   it should tell the whole story on its own. Fix the story there, where it is cheap.

## 2. Build each slide

- **The message goes in the title area, as a sentence** (`<h2 class="message">`). Not "Results",
  "Efficiency", or a noun phrase. A grey `.so-what` line under it can say why it matters.
- **The rest of the slide is evidence for that message**: usually one graph, image or diagram, big.
  Label lines and parts directly. Connect each text item visually to what it explains (position,
  colour, a line), and drop legends.
- **Slides stand alone for someone who can't hear you; your words stand alone for someone who
  can't see them.** Effective redundancy: the two channels say the same thing in different ways.
  They don't duplicate text you read aloud.
- **Maximise signal-to-noise**: no logo, footer, date or slide furniture on content slides, no
  decorative backgrounds, one accent colour, gridlines only if they help reading values.
- **One or two alignment axes** (`--axis-1`, `--axis-2` in `slides.css`): the message, text and
  figure all start on them.
- **Logo on the title slide only.** A **map slide** (`.divider`) after the title and at each
  transition, current part highlighted. A **wallpaper slide** (`.wallpaper`) to leave up during
  questions, instead of "Questions?".
- **Details go in a handout** (paper, poster PDF, QR code to a page), not on slides. Keep speaker
  notes in `<aside class="notes">`: they stay in the source and are never projected.

Build and fix what the checker flags (topic-label titles, too much text, small text, overflow):

```bash
python presentations-and-posters/poster-template/build.py path/to/slides.html   # -> build/slides.pdf + one PNG per slide
```

Then look at the PNGs yourself. Each slide should make its point in the few seconds before you
start talking about it.

## 3. Coach the delivery

When the person asks for help with the talk itself, not just the slides (Doumont's *Using slides*,
D 45:33–54:40 in the [notes](../../../presentations-and-posters/sources/doumont-2013-creating-effective-slides/notes.md)):

- **Rehearse once without the slides.** If the laptop died at the start, could they still give it?
- **Write the transitions**: for each slide, the sentence that raises the question the next slide
  answers, said *before* pressing the key. Put them in `<aside class="notes">`.
- **Point with a hand from beside the screen**, not a laser, and build any emphasis that pointing
  would give (a highlighted point, an arrow) into the slide itself.
- **Questions**: leave the wallpaper slide up. For a thesis defence, slide numbers can help; put them
  in a dark band outside the content.

## 4. Converting a paper or poster into a talk

Start from the poster's main finding or the paper's conclusion, not from the paper's section order.
Paper figures need a slide version: bigger labels (≥ 18–20 pt at 13.3 in wide), only the data the
message needs, direct labels. A table almost never belongs on a slide. Show the one number, or a
graph of it, and put the table in the handout.

## 5. Critiquing slides

Render to PNG, read the titles alone in order (do they tell the story?), then per slide: Is the
title a message? Is the evidence enough to support it, and only that? What's the noise? Is the text
readable from the back of the room? Use the Keep/Change format in
`presentations-and-posters/reviews/README.md`.
