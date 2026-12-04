# Sources

What [`principles.md`](../principles.md) is built on, what each source allows us to republish, and
how the transcripts and frames were made.

| Source | Licence | What is here |
| --- | --- | --- |
| Jean-luc Doumont, [*Creating effective slides: Design, Construction, and Use in Science*](https://www.youtube.com/watch?v=meBXuTIPJQk), Stanford Center for Teaching and Learning, lecture of 4 April 2013 (63:34) | Standard YouTube licence: all rights reserved | [notes](doumont-2013-creating-effective-slides/notes.md): timestamped, paraphrased notes with short quotes, and a selection of his slides as frames. **Not** a full transcript (see below). |
| Mike Morrison, [*How to create a better research poster in less time*](https://www.youtube.com/watch?v=1RwJbhkCA58) (#betterposter Generation 1), 25 March 2019 (19:31) | CC BY (YouTube "Creative Commons Attribution, reuse allowed") | [full corrected transcript paired with key frames](morrison-2019-betterposter/transcript.md) |
| Mike Morrison, [*How to create a WAY better research poster in less time*](https://www.youtube.com/watch?v=SYk29tnxASs) (#betterposter Generation 2), 13 July 2020 (20:53) | CC BY | [full corrected transcript paired with key frames](morrison-2020-betterposter-gen2/transcript.md) |
| Mike Morrison, [*Better Scientific Poster*](https://osf.io/ef53g/) OSF project: templates, teaching slides, eye-tracking deck | CC0 1.0 | [file list and renders](osf-betterposter/) |

## Why the Doumont lecture has notes rather than a transcript

This repo is public. The two Morrison videos are CC BY, so their transcripts and frames can be
republished with attribution, and they are. The Doumont lecture carries the standard YouTube
licence, so republishing a verbatim transcript would copy his talk wholesale. The notes paraphrase
it section by section, quote short phrases, and show the slides that the principles refer to, which
is enough to study it. To get the full transcript for private use, rerun the pipeline below on
`meBXuTIPJQk`. His book [*Trees, maps, and theorems*](https://www.principiae.be/) covers the same
ground in depth.

## How the transcripts and frames were made (2 December 2026, [#492](https://github.com/vertical-cloud-lab/byu-vcl/issues/492))

Scripts are in [`../tools/`](../tools/).

1. **Fetch through a Pi.** YouTube refuses player extraction from GitHub runners ("Sign in to confirm
   you're not a bot"). `fetch_youtube_via_pi.sh` opens an SSH SOCKS tunnel to the CubXL Pi, so
   YouTube sees BYU's network (AS6510), and runs yt-dlp (with node as its JS challenge solver) on the
   runner, rate-capped at 4 MB/s. Nothing is installed or written on the Pi. Formats: the lecture
   exists only up to 480p (`135`); the Morrison videos at 1080p (`137`); audio `140` (AAC 129 kbps).
2. **Transcribe** with Whisper large-v3-turbo (faster-whisper, int8, beam 5, word timestamps) on the
   runner's 4 vCPUs: `transcribe.py`. About 2× real time sequentially; the hour-long lecture ran in
   batched mode.
3. **Key frames**: `sample_frames.py` samples 2 fps at 160×90 grey; `keyframes.py` splits the video
   into shots (mean absolute difference from the shot's first frame), keeps one *settled* frame per
   shot (the last low-motion sample, so slide builds are captured complete), and merges
   near-duplicates. For the lecture, shots whose median motion is high are camera shots of the
   speaker and are dropped, leaving the slides. `extract_frames.py` pulls full-resolution JPEGs.
4. **Pair**: `pair.py` cuts the word stream at each key frame's shot start and at each YouTube chapter,
   snapping cuts to the nearest sentence end, so every frame sits above what was said while it was on
   screen.
5. **Correct for intent and context**: Claude edited each draft against the frames and YouTube's
   captions. It fixed misheard names and terms (a poster author's name was read off her poster's
   author line on screen), removed disfluencies, added bracketed notes where the meaning depends on
   what is on screen, dropped frames that duplicate the one before, and logged every substantive
   fix at the end of each transcript. Generation 1's caption track is labelled human-made, but it is
   hand-punctuated only up to about 14:35 and machine-like after that, so it was trusted only that far.
6. **Notes, not a transcript, for the lecture**: Claude wrote the Doumont notes from the Whisper
   transcript and checked every quotation against it word for word. The transcript stays private.

## The two lab posters

[`../reviews/`](../reviews/) critiques the [powder-doser poster](https://vertical-cloud-lab.github.io/powder-doser/static/powder-doser-poster.pdf)
and the CrabNet/SAASBO poster (OneDrive link in the issue; its guest link downloads anonymously with
`guestaccess.aspx?share=…&download=1`).
