#!/usr/bin/env python3
"""Lay out the LaTeX source for the zip from a checkout of the hackathon repository.

Usage: python3 make_source_tree.py <ac-bo checkout with the patches applied> <empty output dir>

- main.tex: the two shell-escape pipes (\\input{|python3 ...}) are replaced
  with what the scripts print, so the zip compiles without shell-escape.
- latex/authors-hardcoded.tex: the commented-out personal e-mail addresses
  are dropped; only the two printed corresponding-author addresses remain.
- Only the files the build reads are copied: no participant spreadsheet,
  no edison_output/, no unused latex/authors.tex.
After this, compile the tree once (pdflatex, bibtex, pdflatex x2) and add
main.bbl and README.txt before zipping (see make_source_zip.sh).
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

src, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
if out.exists() and any(out.iterdir()):
    sys.exit(f"{out} is not empty")
out.mkdir(parents=True, exist_ok=True)

PIPE = re.compile(r"\\input\{\|python3\s+([^}]+)\}")


def expand(m):
    r = subprocess.run([sys.executable, m.group(1).strip()], cwd=src,
                       capture_output=True, text=True, check=True)
    return r.stdout.rstrip("\n")


main = (src / "main.tex").read_text(encoding="utf-8")
main, n = PIPE.subn(lambda m: expand(m), main)
assert n == 2, f"expected 2 pipes, found {n}"
(out / "main.tex").write_text(main, encoding="utf-8")

authors = (src / "latex/authors-hardcoded.tex").read_text(encoding="utf-8")
kept = [l for l in authors.splitlines(keepends=True) if not re.match(r"\s*%.*\\email\{", l)]
(out / "latex").mkdir()
(out / "latex/authors-hardcoded.tex").write_text("".join(kept), encoding="utf-8")

for rel in ["latex/glossary.tex", "latex/references.bib", "latex/revision-refs.bib",
            "latex/summaries-ref.bib"]:
    shutil.copy2(src / rel, out / rel)

# Figures: the latex/figures/ files main.tex includes. (An icon macro defined
# near the top, \includegraphics{figures/huggingface.png}, is never used.)
figs = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{(latex/figures/[^}]+)\}",
                  re.sub(r"(?m)^\s*%.*$", "", main))
(out / "latex/figures").mkdir()
for f in figs:
    shutil.copy2(src / f, out / f)
print(f"{out}: main.tex (2 pipes inlined), {len(authors.splitlines()) - len(kept)} e-mail comment lines dropped, {len(figs)} figures")
