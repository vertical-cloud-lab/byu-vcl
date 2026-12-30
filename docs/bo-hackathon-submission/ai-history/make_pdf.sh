#!/usr/bin/env bash
# Print build/ai-history.html (written by build_history.py) to zenodo/ESI_AI_History.pdf
# with headless Chrome, in two passes: the first finds the page of each
# section, the second prints the table of contents with those page numbers.
# Adapted from vertical-cloud-lab/tensegrity-optimization PR 151 (jmi/ai-history/make_pdf.sh).
#
# Usage: bash docs/bo-hackathon-submission/ai-history/make_pdf.sh
# Needs Google Chrome (or Chromium) and a Python with PyMuPDF; set PYTHON to
# choose the interpreter (default: python3).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
py="${PYTHON:-python3}"
chrome="$(command -v google-chrome || command -v chromium)"
tmp="$(mktemp -d)"
print() {
  "$chrome" --headless=new --disable-gpu --no-sandbox --no-pdf-header-footer \
    --generate-pdf-document-outline --print-to-pdf="$2" "file://$1" 2>/dev/null
}
print "$here/build/ai-history.html" "$tmp/pass1.pdf"
"$py" -I - "$here" "$tmp/pass1.pdf" <<'EOF'
import re, sys, pymupdf
here, pdf = sys.argv[1], sys.argv[2]
doc = pymupdf.open(pdf)
src = open(f"{here}/build/ai-history.html", encoding="utf-8", newline="").read()
pages = {}
outline = {re.sub(r"\s+", " ", t).strip(): p for lvl, t, p in doc.get_toc()}
for sec, title in re.findall(r'<h2 id="(sec-[a-z]+)">([^<]+)</h2>', src):
    t = re.sub(r"\s+", " ", title).strip()
    pages[sec] = outline.get(t, "")
def fill(m):
    return f'<span class="pg" data-for="{m.group(1)}">{pages.get(m.group(1), "")}</span>'
out = re.sub(r'<span class="pg" data-for="(sec-[a-z]+)"></span>', fill, src)
open(f"{here}/build/ai-history.final.html", "w", encoding="utf-8", newline="").write(out)
print("section pages:", pages, "of", doc.page_count)
EOF
print "$here/build/ai-history.final.html" "$tmp/pass2.pdf"
"$py" -I - "$tmp/pass1.pdf" "$tmp/pass2.pdf" "$here/zenodo/ESI_AI_History.pdf" <<'EOF'
import sys, pymupdf
a, b, out = sys.argv[1:4]
na, nb = pymupdf.open(a).page_count, pymupdf.open(b).page_count
if na != nb:
    sys.exit(f"page count changed between passes ({na} to {nb}); re-run")
doc = pymupdf.open(b)
doc.set_metadata({
    "title": "ESI: History of the AI prompts and posted outputs behind this paper",
    "author": "The authors of the paper",
    "subject": "Bayesian Optimization Hackathon for Chemistry and Materials (Digital Discovery, DD-ART-06-2026-000353)",
    "creator": "docs/bo-hackathon-submission/ai-history/build_history.py and make_pdf.sh (headless Chrome)",
    "producer": "PyMuPDF", "creationDate": "", "modDate": "",
})
doc.save(out, garbage=3, deflate=True)
print(f"{out}: {nb} pages")
EOF
rm -rf "$tmp"

# The ESI copies for the journal: the PDF, and the companion file (HTML and JSONL) zipped with fixed file
# times so that the same build gives the same zip.
cp "$here/zenodo/ESI_AI_History.pdf" "$here/../esi/ESI_AI_History.pdf"
ztmp=$(mktemp -d)
cp "$here/zenodo/ESI_AI_History_Outputs.html" "$here/zenodo/ESI_AI_History_Outputs.jsonl" "$ztmp"/
touch -d 2026-12-30T00:00:00Z "$ztmp"/ESI_AI_History_Outputs.*
(cd "$ztmp" && TZ=UTC zip -X -9 -q outputs.zip ESI_AI_History_Outputs.html ESI_AI_History_Outputs.jsonl)
mv "$ztmp/outputs.zip" "$here/../esi/ESI_AI_History_Outputs.zip"
rm -rf "$ztmp"
echo "copied to ../esi/: ESI_AI_History.pdf, ESI_AI_History_Outputs.zip"
