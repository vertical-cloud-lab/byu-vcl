# HTML slide template (Doumont rules)

![slides](preview.png)

16:9 slides (13.333 × 7.5 in) following Jean-luc Doumont's
[*Creating effective slides*](../sources/doumont-2013-creating-effective-slides/notes.md): one message
per slide, stated as a sentence in the title area; the rest of the slide is evidence; one or two
alignment axes; logo on the title slide only; a map slide at transitions; a wallpaper slide for Q&A.
The example slides explain the rules they follow.

```bash
python ../poster-template/build.py slides.html     # -> build/slides.pdf, build/slides-NN.png, checks
```

Slide types: `.title-slide`, `.divider` (map, current part `li.now`), plain `.slide` with
`h2.message` + `.evidence` (or `.evidence.split` for figure + points on the second axis),
`.wallpaper`. Speaker notes go in `<aside class="notes">`, which is never shown on the slide.

The checker flags a `.message` under five words (a topic label, not a message), over 24 words, more
than ~40 words on a slide besides the message, text under 18 pt, and overflow. Reasons:
[`../principles.md`](../principles.md) §4.
