# Lab safety signs

Three caution signs for the atomizer containment in 154 CB, to print, laminate and put up
([issue #506](https://github.com/vertical-cloud-lab/byu-vcl/issues/506)). Each is 8.5 × 5.5 in, so two
fit on one sheet of Letter paper.

| Sign | On its own |
| --- | --- |
| PUT ON NITRILE GLOVES BEFORE TOUCHING ANYTHING IN CONTAINMENT | [`gloves.pdf`](gloves.pdf) |
| WIPE DOWN TOOLS WITH IPA BEFORE REMOVING THEM FROM CONTAINMENT | [`ipa-wipe.pdf`](ipa-wipe.pdf) |
| WEAR A RESPIRATOR TO OPEN JARS OR HANDLE POWDER | [`respirator.pdf`](respirator.pdf) |

Each sign is laid out as an OSHA caution sign: a black panel with CAUTION in yellow, then the
instruction in black on yellow, as large as it fits. Under it, one or two lines in smaller type give the
reason or say how to follow it. `--plain` (below) gives the text-only, black-on-white version first asked
for in #506.

![The printed page with the gloves and IPA signs](previews/safety-signs-letter-page1.png)

## Printing

1. Print [`safety-signs-letter.pdf`](safety-signs-letter.pdf) in colour at **Actual size** (100 %), not
   *Fit to page*, which shrinks the signs. Page 1 has the gloves and IPA signs; page 2 has the respirator
   sign, with the bottom half left blank. In greyscale the yellow prints light grey, which still reads.
2. Cut each sheet in half on the dashed grey line.
3. Laminate. Half-letter pouches (about 5¾ × 8¾ in) take one sign each. Then round the corners with
   scissors: OSHA asks for signs with "rounded or blunt corners"
   ([1910.145(d)(1)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.145)).

The single-sign PDFs each hold one sign on an 8.5 × 5.5 in page, for reprinting a single sign or
printing on half-letter card.

## Where to put them

Warnings work best right where the action they ask for happens, and people follow them more when doing
so is easy ([Wogalter, Conzola and Smith-Jackson 2002](https://doi.org/10.1016/S0003-6870(02)00009-1);
[Wogalter et al. 1987](https://doi.org/10.1177/001872088702900509)). So put each sign next to what it
asks for:

- **Gloves**: at the strip-curtain entrance, with the gloves kept outside it, so you put them on before
  you go in ([DAL#267](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/267)).
- **IPA**: where tools leave containment, beside the IPA, the Kimwipes and the brush.
- **Respirator**: on the closet or cabinet that holds the powder jars, with the respirators beside it.

In CB154, [`cb154/`](cb154/README.md) marks each sign's spot on the room model from
[PR #441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441), seven signs in all, and lists what has to go
beside each one: glove dispensers and sealed respirator storage outside the strip doors, and an IPA station
with a can for used wipes inside them.

## Why the signs say what they say

The three rules come from [DAL#267](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/267),
and they match how the lab already works and what published studies of metal powder facilities found.
Four changes to #506's wording come from those sources:

- **Gloves: "nitrile", and take them off before you leave.**
  - AMAZEMET's manual (as listed in [DAL#143](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/143#issuecomment-6353376176))
    and the AlSi10Mg SDS in this repo name nitrile ("Use impervious nitrile gloves"). All three metal
    AM sites in the UK HSE's study used single-use nitrile gloves
    ([RR1195](https://www.hse.gov.uk/Research/assets/docs/rr1195.pdf)).
  - In a Swedish powder bed fusion plant, cobalt on operators' fingers was no longer detectable once
    nitrile gloves and powered respirators were required for open powder handling
    ([Ljunggren et al. 2019](https://doi.org/10.1016/j.shaw.2019.07.006)).
  - NIOSH found metals on the wrists of workers at a metal AM facility, including some who never
    handled powder. It recommends changing nitrile gloves often, and before touching office equipment or
    desks ([HHE 2023-0034-3409](https://stacks.cdc.gov/view/cdc/232219), 2025). The SDS says to wash hands
    after handling.
  - Sterling made gloves part of the machine's SOPs in
    [DAL#142](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/142#issuecomment-6353375607).
    The draft atomizer SOP adds that NAB powder contains nickel, a skin sensitizer
    ([DAL PR #326](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4d3088c/SOP/atomizer-sop.md?plain=1#L307)).
- **IPA: get the loose powder off first, and never blow it off.**
  - The rule itself is Gage's daily SOP ("Wipe down table and used tools with IPA",
    [DAL#143](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/143#issuecomment-6353378605)).
    NIOSH's facility cleaned printers "with paper towels and isopropyl alcohol", and NIOSH recommends
    wet-cleaning items before they leave powder rooms (HHE 2023-0034-3409).
  - The AlSi10Mg SDS lists water and alcohols among its incompatible materials, and says that with water
    it "releases flammable gas" (H261). So the bulk comes off dry first, with the brush or the ATEX
    vacuum, and the IPA only wipes off the film left behind. That is the draft atomizer SOP's order
    ("Vacuum with the ATEX vacuum, then wipe",
    [line 276](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4d3088c/SOP/atomizer-sop.md?plain=1#L276))
    and the order WorkSafeBC gives for metal dust: non-sparking brushes and scoops, then a vacuum made
    for metal dust, with water last
    ([WorkSafeBC](https://www.worksafebc.com/en/health-safety/hazards-exposures/combustible-dusts/clean-up/metal-dust)).
  - No blowing: AMAZEMET's manual says "Never use compressed air to clean the atomizer. There is a risk
    of igniting certain metal powders"
    ([DAL#143](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/143#issuecomment-6353376633)),
    and the SDS says not to use it either.
  - The note spells out IPA once, for anyone who doesn't know the abbreviation.
- **Respirator: positive wording, and powder handling as well as jars.**
  - OSHA: "The wording should make a positive, rather than negative suggestion"
    ([1910.145(e)(2)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.145)). #506
    had "DO NOT OPEN ANY JARS WITHOUT WEARING A RESPIRATOR".
  - Opening a jar isn't the only time powder gets into the air. In the measured facilities, the highest
    airborne metal came from moving powder by hand: sieving, decanting, scooping, pouring, and fitting or
    removing containers, plus cleaning (HSE
    [RR1195](https://www.hse.gov.uk/Research/assets/docs/rr1195.pdf);
    [Karlsson et al. 2023](https://doi.org/10.1038/s41598-023-47884-1);
    [Assenhöj et al. 2023](https://doi.org/10.3389/fpubh.2023.1292420)). The draft atomizer SOP already
    says "Wear the full-face P3 respirator to open the chamber or handle powder"
    ([line 30](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4d3088c/SOP/atomizer-sop.md?plain=1#L30)).
  - The note's hazard is the AlSi10Mg SDS's H334: "May cause asthma symptoms or breathing difficulties if
    inhaled".
  - "P3 or P100" covers the respirators the lab has: AMAZEMET's two full-face masks with P3 filters
    ([DAL#143](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/143#issuecomment-6353376541))
    and 3M 6500QL half masks with 2291 P100 filters
    ([#15](https://github.com/vertical-cloud-lab/byu-vcl/issues/15#issuecomment-3923351840)). A surgical
    mask isn't a respirator.
- **The CAUTION panel and the notes.**
  - OSHA classes a sign that cautions "against unsafe practices" as a caution sign. It gives caution
    signs a yellow background and "the panel, black with yellow letters"
    ([1910.145(c)(2) and (d)(4)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.145)).
  - The warnings people rate as most effective have a signal word plus the hazard, the consequence and
    the instruction (Wogalter et al. 1987). Saying why tells people why compliance matters, and more
    explicit warnings go with more intent to act cautiously, but completeness has to be balanced against
    brevity (Wogalter et al. 2002). Hence one or two short lines, not a paragraph.
  - The instructions' capitals are about 0.48 in tall. By the legibility table in ANSI Z535.2-2011
    (Annex B), that reads from about 12 ft in good light and about 6 ft in poor light.

## Before the respirator sign goes up

A posted rule makes respirators required, not voluntary. For anyone the university employs, required use
under OSHA's respiratory protection standard brings a written program, a medical evaluation before the
fit test or first use, a fit test before first use and at least yearly, and training
([1910.134](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134) (c)(1), (e)(1),
(f)(2), (k)). A tight-fitting mask also needs a clean-shaven seal ((g)(1)(i)(A)). Neither repo records a
fit test or medical evaluation. BYU Risk Management runs the university's program;
[`respiratory-protection.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/respiratory-protection.md)
on the vertical-lab branch (#453) covers what the program takes and what it costs.

One thing the signs leave open: where used IPA wipes go. A used wipe holds flammable IPA and metal
powder (the SDS's H228, "Flammable solid"), and AMAZEMET's equipment list asks for a "Container for
flammable waste"
([DAL#143](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/143#issuecomment-6353377323)).
Once that's settled, it can go in the IPA sign's note.

## Changing a sign or adding one

Edit `SIGNS` in [`make_signs.py`](make_signs.py), then run it and commit what it rewrites (the PDFs and
`previews/`):

```bash
pip install reportlab pymupdf
python3 SOP/signs/make_signs.py
```

Each sign has a `header` (`CAUTION`, or `SAFETY INSTRUCTIONS` for OSHA's green-panel safety instruction
sign), the instruction `text` and a `note`. The script sets the instruction in bold capitals, as large as
fits between the header and the note, and centres it. ` / ` marks a line break, in the text and in the
note. Leave the text's breaks out and the script picks the ones that allow the biggest type; check that
it hasn't ended a line on a word like *IN* or *OR*. `--plain` leaves out the header and the note and
prints black on white. `--no-border` drops the border. Any sign added after the third fills the blank
half of page 2.
