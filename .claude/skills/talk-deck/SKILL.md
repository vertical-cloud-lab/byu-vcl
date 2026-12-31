---
name: talk-deck
description: Plans, drafts, restyles or reviews a talk or other slide deck. Writes one storyboard (each slide's claim, evidence, on-screen words, clicks and spoken text), learns the speaker's style from decks they made by hand, reviews the talk by listening to it, and builds matching HTML, narrated-video and PowerPoint versions from that one file. Works with plain PowerPoint too. Use when asked to plan or draft a talk, turn project records into slides, make a deck look like the speaker's own work, or review a talk's story and pacing. Not for a quick edit to one slide, a single chart, or a poster or handout.
---

# Talk deck

Decide what each slide claims and what the speaker says before laying anything out. Keep both in one
storyboard and generate every version of the deck from it, so the slides, notes and timing never drift apart.

## Principles

- **One message per slide, stated in the title as a full sentence.** A label such as "Results" makes the
  audience work out the point while the speaker is already on the next one.
- **The voice carries the story; the screen carries the evidence.** Words the speaker will say go in the
  notes, not on the slide. Many good slides have no words beyond the title.
- **Let the picture fill the slide, and redraw it at slide size.** Shrinking a paper figure shrinks its labels;
  keep every label, axis and caption at 24 pt or more, and show only the panels the claim needs.
- **Trace every number to its source,** and recount it if the source covers only part of what the slide
  claims. If no source gives a number or fact the slide needs, leave a marked gap for the speaker ("N = ?"),
  not an estimate: on a slide, an estimate reads as a result. Mark what is real: if a deck mixes measured,
  designed and simulated work, tag each picture.
- **State a caveat once, plainly.** Repeated hedging drains a talk; dropping a needed caveat misleads. Keep a
  failure if it teaches something: what went wrong, what changed, what happens now.
- **Builds only where order matters.** Start videos on a click, so the speaker sets the pace.
- **Budget time by spoken words, not slide count.** People speak about 130–150 words a minute in a talk.
  Reading slides silently hides pacing, repetition and gaps; hearing the talk exposes them.
- **End on the message** and one link, not on "Questions?".
- **The speaker's own style wins** over every default above, title form and ending included, except on
  legibility and accuracy. Where you would do it differently, keep their habit and suggest the change. Learn
  the style from decks they made by hand, measured, not guessed: generated decks show the tool's habits.

## Workflow

1. **Agree on the talk:** audience, time slot, and the one thing people should remember. Ask if any is missing.
2. **Learn the speaker's style.** Measure a few decks the speaker made by hand
   (`python scripts/style_stats.py old1.pptx old2.pptx`), look at them, and write the style down as rules with
   counts: fonts and sizes, title form and length, words per slide, colors and positions, how slides build and
   how videos start. Keep habits that work, and list the ones that hurt the audience (text under 24 pt, a slide
   of bullets) with what you'll do instead.
3. **Collect evidence for each point.** Prefer the real photo, clip or plot, redrawn from data where you can.
   Note each item's source.
4. **Write the storyboard:** for each slide, the claim, the media, the few words on screen, the clicks and
   what the speaker says. Start from [example/storyboard.json](example/storyboard.json).
5. **Listen to it before polishing.** Build the narrated preview (or read the notes aloud against a timer),
   then fix pacing, repetition and gaps in the storyboard and rebuild. Don't edit the outputs.
6. **Build the final versions,** then look at every slide at full size, as the room will see it.

```bash
export DECK_DIR=example                  # the folder holding storyboard.json
python scripts/media.py                  # trim clips, copy images -> media/
python scripts/build_html.py             # index.html, a click-through deck
python scripts/narrated.py render        # stills per click; warns about text that overflows or is < 24 pt
python scripts/narrated.py tts           # Kokoro voice (run it in its own environment, see setup.md)
python scripts/narrated.py compose       # out/narrated-preview.mp4 and out/timing.json
python scripts/build_pptx.py             # out/deck-draft.pptx; --template your.pptx|.potx for your master
python scripts/com_finish.py             # Windows with PowerPoint only: click order, PNG of each slide
```

Needs `python-pptx`, `lxml`, `pillow`, Playwright (Chromium) and ffmpeg; `kokoro` and `soundfile` for the
voice. Setup, fonts and checking slides without PowerPoint: [setup.md](setup.md).

## With plain PowerPoint

Write the storyboard as a table (slide, claim title, evidence, on-screen words, clicks, what you say), build
each slide from a *Title Only* layout with the spoken text in the notes, and listen before polishing: record
the talk (*Slide Show → Record*) or have the notes read aloud (*Read Aloud* in Word or Edge), and time it. The
principles above apply unchanged.

## Storyboard fields

| Field | Meaning |
| --- | --- |
| `talk` | `title`, `authors`, `meeting`; optional `font` and `title_font` (default Aptos; with `--template`, the template's own) |
| `layout` | `title`, `full-media`, `two-media`, `numbers`, `statement`, `title-only`, or `full-bleed` (media fill the slide; the title goes to the notes) |
| `title`, `onscreen` | the claim, and any other words on the slide (`numbers` takes `"42 runs · 3 failures"`) |
| `media` | list of `{path, kind: image or clip, fit: contain or cover, in, out, audio, credit, alt}`; `alt` describes a picture for screen readers |
| `builds`, `notes` | clicks (`{"click": 1, "what": "play the clip"}`); "Click after 'phrase'" in `notes` times one in the preview |
| `say` | the spoken text; `[pause 2 s]` leaves silence |
| `seconds`, `tag`, `cite`, `backup` | planned length (compared in the preview), status tag, citation, or `true` to move the slide after the talk |
