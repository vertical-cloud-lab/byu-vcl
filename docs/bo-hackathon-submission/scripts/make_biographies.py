#!/usr/bin/env python3
"""biographies/author-biographies.md -> biographies/Author_Biographies.docx.

Takes each "## Name" section's photo placeholder (the bold line) and the
biography (the paragraph that starts with the name); the sources stay out.
Prints each biography's word count and fails above 100 words.
Usage: python3 scripts/make_biographies.py   (from docs/bo-hackathon-submission)
"""
import re
import sys
from pathlib import Path

import docx
from docx.shared import Cm, Pt

src = Path("biographies/author-biographies.md").read_text(encoding="utf-8")
d = docx.Document()
d.add_heading("Author biographies", level=1)
d.add_paragraph("Bayesian Optimization Hackathon for Chemistry and Materials "
                "(Digital Discovery Perspective, manuscript DD-ART-06-2026-000353)")
note = d.add_paragraph()
note.add_run("[DRAFT: for Sterling G. Baird and Mehrad Ansari to approve. Replace both photo "
             "placeholders and delete this line before upload.]").bold = True
for sec in re.split(r"(?m)^## ", src)[1:]:
    name, _, body = sec.partition("\n")
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    photo = next(p.strip("*") for p in paras if p.startswith("**[PHOTO"))
    bio = next(p for p in paras if p.startswith(name.strip()))
    n = len(bio.split())
    print(f"{name.strip()}: {n} words")
    if n > 100:
        sys.exit(f"{name.strip()}: {n} words, over 100")
    table = d.add_table(rows=1, cols=2)
    left, right = table.rows[0].cells
    left.width, right.width = Cm(4.6), Cm(11.4)
    run = left.paragraphs[0].add_run(photo)
    run.bold, run.font.size = True, Pt(9)
    right.paragraphs[0].add_run(name.strip()).bold = True
    right.add_paragraph(bio)
    d.add_paragraph()
d.core_properties.author = ""
d.core_properties.title = "Author biographies"
d.save("biographies/Author_Biographies.docx")
