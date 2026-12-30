#!/usr/bin/env python3
"""Data availability statement, taken from the manuscript so the two copies match.

Usage: python3 make_das.py <ac-bo checkout with patches/ applied> <output dir>
Writes Data_Availability_Statement_v3.txt and Data_Availability_Statement_Revised_v3.docx
(the portal already holds Data_Availability_Statement.docx and, from 29 December,
Data_Availability_Statement_Revised.docx and _v2.docx, and rejects a repeated file name).
"""
import re
import sys
from pathlib import Path

import docx

src, out = Path(sys.argv[1]), Path(sys.argv[2])
tex = (src / "main.tex").read_text(encoding="utf-8")
m = re.search(r"\\section\*\{Data availability\}\s*(.*?)\s*\\section\*", tex, re.DOTALL)
body = m.group(1).strip()
text = re.sub(r"\\url\{([^}]*)\}", r"\1", body)
text = re.sub(r"\\emph\{([^}]*)\}", r"\1", text)
text = re.sub(r"\s+", " ", text)
if "\\" in text or "{" in text or "~" in text:
    sys.exit(f"unconverted LaTeX left in the statement: {text}")
(out / "Data_Availability_Statement_v3.txt").write_text(text + "\n", encoding="utf-8")

d = docx.Document()
d.add_heading("Data availability", level=1)
d.add_paragraph("Manuscript DD-ART-06-2026-000353, Bayesian Optimization Hackathon for "
                "Chemistry and Materials (revised)")
d.add_paragraph(text)
d.core_properties.author = ""
d.core_properties.title = "Data availability"
d.save(out / "Data_Availability_Statement_Revised_v3.docx")
print(text)
