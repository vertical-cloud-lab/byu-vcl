# Lab safety signs

Text-only signs to print, laminate and put up in the lab ([issue #506](https://github.com/vertical-cloud-lab/byu-vcl/issues/506)).
Each sign is 8.5 × 5.5 in, so two fit on one sheet of Letter paper.

| Sign | On its own |
| --- | --- |
| PUT ON GLOVES BEFORE TOUCHING ANYTHING IN CONTAINMENT | [`gloves.pdf`](gloves.pdf) |
| WIPE DOWN TOOLS WITH IPA BEFORE REMOVING THEM FROM CONTAINMENT | [`ipa-wipe.pdf`](ipa-wipe.pdf) |
| DO NOT OPEN ANY JARS WITHOUT WEARING A RESPIRATOR | [`respirator.pdf`](respirator.pdf) |

## Printing

1. Print [`safety-signs-letter.pdf`](safety-signs-letter.pdf) at **Actual size** (100 %), not *Fit to
   page*, which shrinks the signs. Page 1 has the gloves and IPA signs; page 2 has the respirator sign,
   with the bottom half left blank.
2. Cut each sheet in half on the dashed grey line.
3. Laminate. Half-letter pouches (about 5¾ × 8¾ in) take one sign each.

The single-sign PDFs each hold one sign on an 8.5 × 5.5 in page, for reprinting a single sign or
printing on half-letter card.

## Changing a sign or adding one

Edit `SIGNS` in [`make_signs.py`](make_signs.py), then run it and commit what it rewrites (the PDFs
and `previews/`):

```bash
pip install reportlab pymupdf
python3 SOP/signs/make_signs.py
```

It sets each sign's text in bold capitals, as large as fits inside the border, and centres it.
` / ` in the text marks a line break. Leave the breaks out and the script picks the ones that allow
the biggest type; check that it hasn't ended a line on a word like *IN* or *A*. `--no-border` drops
the border. Any sign added after the third fills the blank half of page 2.
