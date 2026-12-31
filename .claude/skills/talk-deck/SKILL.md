---
name: talk-deck
description: Builds a conference talk or other slide deck from one storyboard file, reviews it as a narrated video, and writes matching HTML and PowerPoint versions. Learns the speaker's own style from their earlier decks first. Use when asked to plan, draft, restyle or review a talk, turn project records into slides, or make a presentation look like the speaker's own work. Not for a quick edit to one slide of an existing deck.
---

# Talk deck

Decide what each slide claims and what the speaker says before laying anything out. Keep both in one file,
and generate every version of the deck from it.

## Workflow

1. **Agree on the talk.** Audience, time slot, and the one thing people should remember. Ask if any is missing.
2. **Learn the speaker's style.** Read a few decks the speaker made by hand: title style and length, words
   per slide, fonts and sizes, how videos start, how slides build. Write the result down as rules with
   counts. Leave out generated decks, and don't copy habits that hurt the audience.
3. **Collect evidence for each point.** Prefer the real photo, clip or plot. Note its source.
4. **Write the storyboard:** for each slide, a title that makes a claim, the media, the few words on screen,
   the clicks, and what the speaker says. Start from [example/storyboard.json](example/storyboard.json).
5. **Review it as a narrated video** before polishing. Hearing the talk shows pacing, repetition and gaps
   that a slide sorter hides. Fix the storyboard and rebuild; don't edit the outputs.
6. **Build the final versions,** then open every slide at full size.

```bash
export DECK_DIR=example                  # the folder holding storyboard.json
python scripts/media.py                  # trim clips, copy images -> media/
python scripts/build_html.py             # index.html, a click-through deck
python scripts/narrated.py render        # stills for the preview
python scripts/narrated.py tts           # Kokoro voice (can run in its own venv)
python scripts/narrated.py compose       # out/narrated-preview.mp4
python scripts/build_pptx.py             # out/deck-draft.pptx (--template for your own master)
python scripts/com_finish.py             # Windows with PowerPoint: click order, PNG of each slide
```

Needs `python-pptx`, `lxml`, `pillow`, Playwright (Chromium) and ffmpeg; `kokoro` and `soundfile` for the voice.

## Principles

- **One message per slide,** stated in the title as a full sentence. A label such as "Results" makes the
  audience work out the point.
- **The voice carries the story and the screen carries the evidence.** Don't show what the speaker will
  say; put it in the notes.
- **Let the picture fill the slide.** Many good slides have no words beyond the title.
- **Redraw figures at slide size.** Shrinking a paper figure shrinks its labels. Keep text at 24 pt or more.
- **Builds only where order matters.** Start videos on a click, so the speaker controls the pace.
- **Mark what is real.** If a deck mixes built, designed and simulated work, tag each picture.
- **Trace every number to its source,** and recount it if the source covers only part of what the slide claims.
- **State a caveat once, plainly.** Repeated hedging drains a talk. Dropping a needed caveat misleads.
  Keep a failure if it teaches something: what went wrong, what changed, what happens now.
- **End on the message** and one link, not on "Questions?".

The speaker's own style wins over these defaults when the two disagree, except on legibility and accuracy.

## Storyboard fields

| Field | Meaning |
| --- | --- |
| `layout` | `title`, `full-media`, `two-media`, `numbers`, `statement` or `title-only` |
| `title`, `onscreen` | the claim, and any other words on the slide |
| `media` | list of `{path, kind: image or clip, fit: contain or cover, in, out, audio, credit}` |
| `builds`, `notes` | clicks (`{"click": 1, "what": "play the clip"}`); "Click after 'phrase'" in `notes` times one in the preview |
| `say` | the spoken text; `[pause 2 s]` leaves silence |
| `tag`, `cite`, `backup` | status tag, citation, or `true` to move the slide after the talk |
