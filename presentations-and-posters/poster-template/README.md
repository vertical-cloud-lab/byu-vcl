# HTML #betterposter template

![Original layout](preview-original.png)

Mike Morrison's [#betterposter](https://osf.io/ef53g/) layouts (CC0) rebuilt in plain HTML and CSS,
so a poster is a text file that people and Claude can edit, diff and review, and that builds to a
print-ready PDF.

| File | What it is |
| --- | --- |
| `poster.html` | **Original** landscape layout: silent presenter, main finding, ammo bar. Starts at 54 × 36 in, the template's size |
| `poster-figure-hero.html` | **Figure Hero** landscape: silent presenter beside a takeaway banner over one big figure, for findings that are a picture |
| `poster-portrait.html` | **Portrait**: takeaway band, title, background, two result cards, methods, limitation, footer with QR |
| `betterposter.css` | Layouts, sizes, themes. Every rule that encodes a principle says where it comes from |
| `build.py` | Fills QR codes, checks the design, exports `build/<name>.pdf` and a PNG preview |
| `preview.js` | Fits the poster to the browser window while you edit; press **g** to show region outlines |
| `fonts/` | Lato subset, renamed PosterSans as the OFL requires for modified versions (`OFL.txt`) |
| `assets/` | Placeholder figure, photo and logo |

## Use it

```bash
cp -r presentations-and-posters/poster-template my-poster && cd my-poster
# edit poster.html: text in place, figures in assets/, the paper's URL in data-qr="..."
pip install playwright segno pillow && playwright install chromium   # once; or CHROME=/usr/bin/google-chrome
python build.py poster.html        # -> build/poster.pdf, build/poster.png, and a check report
```

Open `poster.html` in a browser to see it while you edit (the QR box stays empty until you build).

**Layout, size and colour** are classes on `<body>`: `layout-original`, `layout-figure-hero`, `layout-portrait`; `size-54x36`, `size-48x36`, `size-a0-landscape`,
`size-36x48`, `size-a0-portrait`; `theme-charcoal`, `theme-green`, `theme-navy`, `theme-plum`,
`theme-light`, or set `--center-bg` yourself. Keep the `@page` rule in `<head>` the same size as
the class. A size not listed needs a new `.size-…` rule with `--w`, `--h` and a type scale `--k`.

## What `build.py` checks

| Check | Why ([principles](../principles.md)) |
| --- | --- |
| **Error:** a region's content overflows | cut or move to the ammo bar; never shrink below the minimum size (§2.10) |
| Silent presenter below 28 pt, anything below 24 pt | template rule: never below 28 pt (§3) |
| Silent presenter under 60 % full (note) | enlarge type to fill the space instead of adding words |
| Main finding over ~30 words, centred past two lines, no bold words, mostly bold | one plain-English sentence with the key words emphasised (§2.1, §2.7) |
| Colour in the silent presenter | colour belongs to the centre (§2.8) |
| More than two font families; PosterSans not loaded | one family, weights for hierarchy (§2.7) |
| No QR code rendered | the QR code is how details stay available (§3) |

Exit status is 1 on errors, so it can run in CI. Use `--no-strict` to export anyway.

## Slides

[`../slide-template/`](../slide-template/) uses the same fonts and `build.py`. Each
`<section class="slide">` becomes one 16:9 page, and the check flags titles that are topic labels
rather than message sentences, and slides with too much text.
