# Two lab posters, read against the principles

Both posters already break with the wall-of-text format, and both are recognisably #betterposter
descendants. The notes below say what to keep and what to change, citing the rule each point rests
on ([principles.md](../principles.md)). Text sizes are estimated from the PDFs' word boxes, so they
are good to a few points.

| | [Powder doser](https://vertical-cloud-lab.github.io/powder-doser/static/powder-doser-poster.pdf) | CrabNet / SAASBO (OneDrive, shared in [#492](https://github.com/vertical-cloud-lab/byu-vcl/issues/492)) |
| --- | --- | --- |
| Size | 36 × 46 in portrait | 54 × 36 in landscape |
| Layout | portrait #betterposter: takeaway band, four panels, author strip | "L"-shaped: claim in a dark left column, four panels on the right |
| Takeaway | ~119 pt, top band, three lines, key clause in yellow | ~124 pt, left column, five lines |
| Smallest text | price labels, demo note, citation at 15–18 pt | table, plot axes and citation at ~10–15 pt |
| Typefaces | Segoe UI (Black, regular), Calibri, Abadi, plus a sci-fi display face and a condensed face in images | Quattrocento Sans, Arial, Calibri, Consolas, plus a film-title display face in an image |

## Powder doser: *AI agents helped us design the best powder dispenser (maybe) but engineers still have job security*

![powder-doser poster](powder-doser-poster.jpg)

**Keep**
- **The headline is the finding, in plain English, and it's funny.** "(maybe)" is honest hedging in
  grey, and the yellow clause lands the punchline. This is the #betterposter main finding done well
  (Morrison 2019, 14:13–14:44; OSF template slide 6).
- **Every panel heading is a sentence with the key phrase in bold** ("AI can get you X% of the way,
  **but an expert is needed for it to be usable**"). That's Doumont's "state the message, not the
  topic", applied to the panels, and it means the headings alone tell the story.
- **A live-demo QR code and a preprint QR code**, both labelled with what you get. The cartoon sits
  next to the ✓/✗ part comparison and explains the problem faster than a paragraph would.

**Change**
1. **Two titles compete.** "SPATIAL REASONING: THE FINAL AI FRONTIER" (an image whose letters are about as
   tall as the headline's) and the starship sit right under the real takeaway and pull the eye away from it.
   On an eye-tracking heat map it would probably be the second hot spot, ahead of the evidence. Either cut
   it or make it the "hat" for the finding (OSF template slide 9: a hat icon "reinforces your
   finding … can be interpreted at a glance"). A franchise image is also someone else's copyrighted
   artwork, so it is worth replacing on a poster that is published online.
2. **The evidence row is the smallest text on the poster.** The $75k / $100k / $300k comparison is
   the reason the problem matters, but the prices and "Jamming (fine powders)" are 15–18 pt on photos.
   Make the cost comparison one simple bar or dot chart with direct labels at ≥ 36 pt, or put the
   prices in the heading ("Commercial powder dispensers cost **$75k–300k**").
3. **Too many alignment axes.** The four panels have four different widths and left edges, and the
   lower-left panel is narrower than its heading. Doumont: "foresee sharp alignment axes, just one or
   two". A two-column grid with equal gutters would look calmer, and nothing would need to move far.
4. **Four or five typefaces.** Use one family in several weights: Black for the takeaway, regular for
   panels, and grey for qualifiers, which the headings already do well.
5. **Three QR codes compete with the demo QR.** Keep one big "VIDEO DEMO" code and one preprint code.
   Move the two quote QR codes to the preprint page, or collect everything behind one link page.
6. **Two QR codes point at feature branches.** Decoded, the preprint code opens
   `powder-doser/blob/copilot/draft-base-manuscript-digital-discovery/paper/main.pdf` and a quote
   code opens `blob/copilot/record-of-designs/DESIGN-LOG.md`. Both stop working when those branches
   are merged or deleted, and posters live on in PDFs and photos. Point codes at `main`, a release,
   a DOI, or the project's GitHub Pages site (which already hosts the poster). The other two codes
   (the YouTube playlist and issue 60) are fine.
7. **The finding doesn't say how good the dispenser is.** "the best powder dispenser (maybe)" asks
   for the number: dispense accuracy or time against the $75k balance. One number in the headline
   or the hero panel would turn the joke into a result.

**What it looks like with these changes:** [`poster-template/examples/powder-doser/`](../poster-template/examples/powder-doser/poster.html)
rebuilds the poster in the portrait template, using only the poster's own text and figures: the
finding as the one headline, the cartoon as the hat in place of the starship, one typeface, a
two-column grid, and one QR code to the project site.

<img src="../poster-template/examples/powder-doser/preview.jpg" width="420" alt="powder-doser poster rebuilt in the portrait template">

## CrabNet / SAASBO: *Stop using design of experiments! Use Bayesian optimization instead.*

![CrabNet SAASBO poster](crabnet-saasbo-poster.jpg)

**Keep**
- **A huge claim in its own column, readable from across the room.** The design-of-experiments
  versus Bayesian-optimisation loop diagram explains the claim without words: the "silent
  presenter" doing its job.
- **Assertion headings with coloured key phrases** ("SAASBO **decreased model error** by 12% and
  **set a record**…") and author photos next to names, which help people find you later.

**Change**
1. **The headline is advice; the finding is in a panel.** The result that will persuade
   ("SAASBO cut model error by 12% and set a benchmark record") sits in the lower right at ~40 pt.
   #betterposter puts the finding itself, translated into plain English, in the billboard.
   Try: "**Bayesian optimization** tuned **23 hyperparameters at once** and **cut error 12%**,
   setting a record on the experimental band-gap benchmark". The call to action can follow in
   smaller type.
2. **The largest picture on the poster is a film still.** The "Curse of Dimensionality" vs
   "SAASBO" duel is the first thing the eye goes to and the one element that carries no data. It
   also uses a studio's copyrighted still and trade dress. If you keep the joke, use your own
   drawing at a third of the size, as the hat.
3. **The hyperparameter table is a wall of data at ~14 pt.** No one at a poster session will read 23
   rows. Show the count and the 3–4 parameters that mattered (they're already in the
   feature-importance plot) and move the table to the ammo bar or behind the QR code ("Need to know
   > nice to know").
4. **The plots were made for a paper, not a poster.** Their axis labels and tick labels are
   10–15 pt, rotated, and the right-hand plot is dark-themed on a light poster. Re-export them with
   ≥ 28 pt labels, direct labels instead of rotated tick names, and the poster's own background.
   Keep the "Lower is better" arrow: it is the best annotation on the poster.
5. **The truncated author line** ("Taylor D.") and the QR code labelled only "All the things"
   (it opens `linktr.ee/crabnet_hyperparameter`, a good use of a link page): say what's behind it
   ("Paper, code and data") and keep every name on one line (OSF template notes: "don't split names
   onto two lines").

## What both posters suggest for the lab template

- Both build the takeaway first and both use sentence headings. Keep doing that: the
  [poster template](../poster-template/) and its `build.py` check now enforce it.
- Both lose most where paper figures were pasted in unchanged. Figures need a poster version:
  bigger labels, direct labels, one message each.
- Both use pop-culture imagery as the attention hook. It works as humour, but it competes with the
  finding for attention and it's someone else's IP. A hand-drawn hat icon or the lab's own photo
  does the same job without either problem.
