# Setup and environment notes

Optional reading: what to install, and what differs between machines.

## Install

`pip install python-pptx lxml pillow playwright`, then `python -m playwright install chromium`, and ffmpeg on
PATH. Run the scripts from the skill folder with `DECK_DIR` pointing at the folder that holds
`storyboard.json`; outputs go to `DECK_DIR/media/`, `DECK_DIR/index.html` and `DECK_DIR/out/`.

## Fonts

The layouts were drawn for Aptos, Office's default. Where it is missing (Linux, macOS without Office, older
Office) the HTML deck falls back to Segoe UI, Arial or Liberation Sans, and PowerPoint or LibreOffice pick
their own substitute, so line breaks move. Set `talk.font` (and `talk.title_font`) to a font installed where
the talk will be shown, and read the warnings from `narrated.py render`, which measures every text box in the
fonts the machine actually has. With `--template`, the deck keeps the template's theme fonts unless the
storyboard names one.

## Checking slides without PowerPoint

LibreOffice renders a .pptx well enough to catch overflow and layout problems:

```bash
soffice -env:UserInstallation=file:///tmp/lo-profile --headless --convert-to pdf --outdir out out/deck-draft.pptx
pdftoppm -png -r 80 out/deck-draft.pdf out/check     # or PyMuPDF
```

The `-env:UserInstallation` flag gives the run its own profile, so conversions running side by side don't
share one.

For a faithful render, install open fonts with the same widths as the deck's: Carlito for Calibri, Caladea
for Cambria, Gelasio for Georgia, Liberation for Arial, Times New Roman and Courier New. Aptos and Segoe UI
have no such stand-in, so judge line breaks in those fonts on a machine that has them.

## PowerPoint finishing (`com_finish.py`)

It needs Windows with PowerPoint and `pywin32`. It sets every click (Appear for shapes named
`build-<click>-…`, Play for clips named `play-<click>-…`), removes transitions, hides backup slides in their
own section and exports a PNG of each slide. Elsewhere, set these by hand in the Animation Pane: the shape
names already say which click each one belongs to.

## The voice

The narrated preview uses [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) on a CPU. Give it its own
environment, since it pins older libraries; `layout.py` imports nothing else, so the tts step runs there. What
worked in December 2026 on Linux:

```bash
uv venv -p 3.12 tts && VIRTUAL_ENV=tts uv pip install kokoro soundfile pip "torch<2.10" \
    --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
tts/bin/python scripts/narrated.py tts
```

`pip` must be inside the environment (spaCy downloads its English model with it), and torch 2.16 removed
`torch.jit.script`, which spaCy's transformer package still calls. Pronunciation fixes go in an optional
`say.json` beside the storyboard: `[["\\bCALPHAD\\b", "[CALPHAD](/kˈælfæd/)"]]`.
