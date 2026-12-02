---
name: poster
description: Design, build or critique a research poster with the lab's HTML #betterposter template (presentations-and-posters/poster-template), which renders to print-ready PDF and PNG and checks the design against the lab's poster principles. Use when someone asks for a conference poster, a poster draft from a paper, a poster review, or a poster PDF/PNG.
---

# Poster

The template, the reasons behind it and worked critiques all live in
[`presentations-and-posters/`](../../../presentations-and-posters/):

- [`principles.md`](../../../presentations-and-posters/principles.md): why each rule exists, with
  timestamps into the source talks. Read §1–3 before designing.
- [`poster-template/`](../../../presentations-and-posters/poster-template/): `poster.html`
  (Original landscape: silent presenter | main finding | ammo bar), `poster-figure-hero.html`
  (landscape: silent presenter | takeaway banner over one big figure), `poster-portrait.html`,
  `betterposter.css`, `build.py`.
- [`reviews/`](../../../presentations-and-posters/reviews/): two lab posters critiqued. Use them as
  examples of the feedback format.

## 1. Find the message before touching the layout

Write the **main finding** as one plain-English sentence of about 25 words or fewer, a takeaway
a passer-by gets in five seconds, not a title. Put the 2–5 words that carry it in `<strong>`. Good:
"**Bayesian optimization** tuned **23 hyperparameters at once** and **cut error 12%**". Bad:
"Hyperparameter optimization of CrabNet using SAASBO". If the person gives you a paper, the finding
is usually in the abstract's last two sentences, translated out of jargon. If you can't tell what
the finding is, ask: everything else depends on it.

Then sort the rest into **need to know** (silent presenter: background as "who cares?", 3–4 method
steps, essential results) and **nice to know** (ammo bar: extra figures, tables, caveats). Anything
that fits neither goes behind the QR code.

## 2. Build it

1. Copy the whole `poster-template/` folder next to the project (it is self-contained: fonts,
   assets, CSS, `build.py`). Pick `poster.html` (landscape, finding in words),
   `poster-figure-hero.html` (landscape, when one figure *is* the finding) or `poster-portrait.html`.
2. Set the size class on `<body>` **and** the `@page` rule to the conference's size
   (`size-54x36`, `size-48x36`, `size-a0-landscape`, `size-36x48`, `size-a0-portrait`). If the
   conference gives a size not in the list, add a `.size-…` class with `--w`, `--h` and a type scale
   `--k` (≈ width ÷ 54 in for landscape).
3. Pick the centre colour from the key figure or the mood of the finding (`theme-*` or set
   `--center-bg`), not by default from the university palette. Keep sidebar text black/grey.
4. Make **poster versions of the figures**: ≥ 28 pt labels at print size, direct labels instead of
   legends, one message per figure, background matching where it sits (transparent PNG/SVG for the
   dark centre). Paper figures pasted in unchanged are the most common failure in lab posters.
5. Put the paper/preprint/repo URL in `data-qr="…"`. Prefer a permanent link (DOI, Zenodo, a
   GitHub Pages page that links paper + poster PDF + video). Label it with what the reader gets.
6. Build and iterate until there are no errors and every warning is either fixed or deliberate:

   ```bash
   pip install playwright segno pillow && playwright install chromium   # or CHROME=/usr/bin/google-chrome
   python build.py poster.html           # -> build/poster.pdf, build/poster.png, check report
   ```

   An `OVERFLOW` error means cut words or move them to the ammo bar. **Do not shrink type below
   28 pt to make things fit** (template rule). If the silent presenter is under ~60% full, enlarge
   `--fs-body` instead of adding text.
7. Look at `build/poster.png` yourself (Read tool). At 2400 px wide the main finding should be
   readable at a glance and the sidebars should look quiet. Then check the PDF's page size matches
   the conference's.

## 3. Critiquing a poster

Render it (`pdftoppm -png -scale-to 1600`), estimate text sizes from the PDF
(`pdftotext -bbox`: box height × 0.75 ≈ pt), then follow the format in `reviews/README.md`:
**Keep** (what already follows the principles) and **Change** (numbered, most important first,
each with the principle it rests on and a concrete rewrite). Always check: Is the billboard the
finding or a topic? What does the eye land on first, and is that the finding? Smallest text? Number
of typefaces and alignment axes? Figures made for a paper? QR labelled and permanent?

## Things that are easy to get wrong

- **Someone else's artwork.** Film stills, franchise logos and stock characters are copyrighted.
  Draw your own hat icon or use the lab's photos, especially for posters published online.
- **Centred multi-line text** reads slower. Left-align the main finding once it passes two lines.
- **More than one font family.** Use PosterSans/Lato weights (300–900) for hierarchy.
- **Colour in the sidebars.** It pulls the eye from the centre.
- **Author names split across lines.** Wrap each in `<span class="nowrap">`. Bold the first names
  of the people presenting in person.
- **Fonts in SVG figures.** SVGs used as `<img>` can't see the page's web fonts. Outline text or
  set a system font in the SVG.
