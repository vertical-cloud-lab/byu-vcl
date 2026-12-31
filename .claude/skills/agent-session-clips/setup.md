# Setup and environment notes

Optional reading: what to install, what differs between machines, and the narration commands.

## Install

- Python 3.10 or newer: `pip install playwright` then `python -m playwright install chromium`
  (`--with-deps` on a bare Linux machine). ffmpeg and ffprobe on PATH.
- Render times on a 4-core Linux machine: stills and `--check` take about a second; a full 1080p render takes
  about 1.6 s per second of clip (34 s for the 21 s demo).

## Fonts

`engine.css` asks for Segoe UI, then the system UI font. Windows has Segoe UI; on Linux it usually becomes Noto
Sans or DejaVu Sans, which are wider, so lines wrap and scroll differently. Render the final clip, and run
`--check`, on the machine whose fonts it will use. For the same result everywhere, set `--sans` in
`engine.css` to a font you ship with the scene (`@font-face` with a local file). Emoji need a color emoji
font (Noto Color Emoji on Linux).

## The voice (narration)

Write `scripts/narration/lines.json` as `{"demo": [{"at": 1.0, "text": "..."}]}`, then run `python cues.py`,
`python narration/synth.py --asr` and `python narration/mix.py` from `scripts/`. `synth.py` fails if a line
runs into the next one or the end card, and `--asr` transcribes each line back, which catches mispronounced
names. Re-run `cues.py` after timing changes and `mix.py` after every render.

[Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) runs on a CPU. Give it its own environment, since it pins
older libraries. What worked in December 2026 on Linux:

```bash
uv venv -p 3.12 tts && VIRTUAL_ENV=tts uv pip install kokoro soundfile faster-whisper pip "torch<2.10" \
    --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
tts/bin/python narration/synth.py --asr
```

- `pip` has to be inside the environment: Kokoro's English pronunciation (spaCy) downloads its model with pip
  on first use and fails with "No package installer found" without it.
- `torch<2.10`: torch 2.16 removed `torch.jit.script`, which spaCy's transformer package still calls.
- `espeak-ng` (apt, brew) covers words Kokoro's dictionary doesn't know.

`cues.py` and `mix.py` run in the main environment (Playwright, ffmpeg).

## Reading the record on GitHub

- **A live checklist's history.** An agent that keeps one comment up to date (ticking boxes as it works)
  leaves the earlier versions in the comment's edit history: GraphQL `userContentEdits` on the comment, issue
  or pull request (`createdAt`, `diff`). That gives the order and the minute each box was ticked.
- **Times.** Comments have `created_at`, commits have committer dates, and Actions runs have start and end
  times. Use the times shown to the audience in one stated time zone.
- **Images.** Attachments (`github.com/user-attachments/assets/...`) download with plain `curl -L` for public
  repositories. Keep the files with the scene so the render doesn't depend on the network.

## Long renders on shared or temporary machines

If the machine is reclaimed when a job ends (CI runners, cloud notebooks), copy the MP4, poster and scene
somewhere that outlives it before the job finishes.
