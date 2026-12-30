#!/usr/bin/env python3
"""Search every file of the upload set for the two former authors, the GitHub
username behind project 22's old link, and the old Zenodo DOI.

Usage: python3 scripts/search_upload_set.py > search-results.md
(from docs/bo-hackathon-submission; needs pdftotext, tesseract, pypdf, python-docx)

What is searched, per file type:
- PDF: the text (pdftotext), every link target (URI annotations) and the
  document information and XMP metadata.
- docx: the text of every XML part (body, headers, footers, comments,
  footnotes, document properties); images inside are OCRed.
- zip: every member. Text files are searched as text; images are OCRed.
- TIFF and PNG figures: OCR (tesseract).
- Text files (md, txt, html, json, jsonl, csv, tsv, svg) and gzip files (decompressed), including the AI
  history in ai-history/ (30 December). Not searched: this script's own output, and code (the redaction
  and search scripts have to name what they look for).
Line breaks and hyphenation are joined before matching, so a name split
across two lines is still found. A match inside a published citation's author list (the 2023 LLM
hackathon paper, Jablonka et al., which the manuscript cites as reference 3 and which Edison's answers
quote) is counted in its own column, as kept.
"""
import gzip
import io
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from pypdf import PdfReader

TERMS = {  # first names alone too, except two different people (see LOOKALIKES)
    "Jiale Shi (name)": r"(?<!Wang, )Jiale(?!i| Y\.)|\bShi,?\s+J\.|\bJ\.\s*Shi\b",
    "Dandan Tang (name)": r"Dandan|\bTang,?\s+D\.|\bD\.\s*Tang\b",
    "GitHub username": r"shijiale0609|DandanTang0|jialele",
    "old DOI 10.5281/zenodo.20496810": r"20496810",
}
LOOKALIKES = {  # cited authors with a similar first name, not the former authors
    "Jiale Y. Wang": r"Wang, Jiale Y\.|Jiale Y\. Wang|J\. Y\. Wang",
    "Jialei Wang": r"Jialei",
}
KEEP = {  # different people, who stay
    "Yifeng (Oliver) Tang": r"Oliver\s*\)?\s*Tang|Yifeng",
    "Shi Xuan Leong": r"Shi\s+Xuan\s+Leong",
    "new DOI 10.5281/zenodo.25766339": r"25766339",
}


def norm(text):
    text = re.sub(r"-\s*\n\s*", "", text)          # join hyphenated line breaks
    return re.sub(r"\s+", " ", text)


def ocr(data, suffix):
    with tempfile.NamedTemporaryFile(suffix=suffix) as f:
        f.write(data)
        f.flush()
        return subprocess.run(["tesseract", f.name, "-", "--psm", "3"], capture_output=True,
                              text=True).stdout


def pdf_parts(path):
    yield "text", subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True).stdout
    r = PdfReader(str(path))
    uris = []
    for page in r.pages:
        for a in page.get("/Annots") or []:
            a = a.get_object()
            uri = (a.get("/A") or {}).get("/URI")
            if uri:
                uris.append(str(uri))
    yield "link targets", "\n".join(uris)
    meta = "\n".join(f"{k}={v}" for k, v in (r.metadata or {}).items())
    try:
        xmp = r.xmp_metadata
        meta += "\n" + (xmp.stream.get_data().decode("utf-8", "replace") if xmp else "")
    except Exception:
        pass
    yield "metadata", meta


def docx_parts(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    xml = []
    for name in z.namelist():
        if name.endswith(".xml") or name.endswith(".rels"):
            raw = z.read(name).decode("utf-8", "replace")
            xml.append(re.sub(r"<[^>]+>", " ", raw))
        elif re.search(r"\.(png|jpe?g|tiff?)$", name, re.I):
            yield f"OCR of {name}", ocr(z.read(name), Path(name).suffix)
    yield "text and properties", "\n".join(xml)


def zip_parts(path):
    z = zipfile.ZipFile(path)
    for name in z.namelist():
        data = z.read(name)
        if re.search(r"\.(png|jpe?g|tiff?)$", name, re.I):
            yield f"OCR of {name}", ocr(data, Path(name).suffix)
            yield f"{name} (bytes)", data.decode("latin-1")
        else:
            yield name, data.decode("utf-8", "replace")


def parts(path):
    suf = path.suffix.lower()
    if suf == ".pdf":
        yield from pdf_parts(path)
    elif suf == ".docx":
        yield from docx_parts(path.read_bytes())
    elif suf == ".zip":
        yield from zip_parts(path)
    elif suf in (".tif", ".tiff", ".png"):
        yield "OCR", ocr(path.read_bytes(), suf)
        yield "bytes", path.read_bytes().decode("latin-1")
    elif suf == ".gz":
        yield "text (decompressed)", gzip.decompress(path.read_bytes()).decode("utf-8", "replace")
    elif suf in TEXT:
        yield "text", path.read_text(encoding="utf-8", errors="replace")


TEXT = (".md", ".txt", ".html", ".json", ".jsonl", ".csv", ".tsv", ".svg")
CITED = re.compile(r"Schwarting")   # the neighbor of that name in the cited paper's author list


files = sorted(p for p in Path(".").rglob("*")
               if p.suffix.lower() in (".pdf", ".docx", ".zip", ".tif", ".tiff", ".gz") + TEXT
               and "patches" not in p.parts and "build" not in p.parts and p.name != "search-results.md")
rows, keep_rows = [], []
for f in files:
    found = {k: [] for k in TERMS}
    cited = []
    kept = {k: 0 for k in KEEP}
    look = {k: 0 for k in LOOKALIKES}
    for part, text in parts(f):
        t = norm(text)
        for k, pat in TERMS.items():
            for m in re.finditer(pat, t, re.I):
                ctx = t[max(0, m.start() - 70): m.end() + 70].strip()
                if k.startswith("Jiale") and CITED.search(t[max(0, m.start() - 300): m.end() + 300]):
                    cited.append(f"{part}: ...{ctx}...")
                    continue
                found[k].append(f"{part}: ...{ctx}...")
        for k, pat in KEEP.items():
            kept[k] += len(re.findall(pat, t, re.I))
        for k, pat in LOOKALIKES.items():
            look[k] += len(re.findall(pat, t))
    found["published citation (kept)"] = cited
    rows.append((f, found))
    keep_rows.append((f, {**kept, **look}))

COLS = list(TERMS) + ["published citation (kept)"]
print("| File | " + " | ".join(COLS) + " |")
print("| --- | " + " | ".join("---" for _ in COLS) + " |")
for f, found in rows:
    print(f"| `{f}` | " + " | ".join(str(len(v)) for v in found.values()) + " |")
print()
print("### Every match, with context\n")
any_hit = False
for f, found in rows:
    for k, hits in found.items():
        if k == "published citation (kept)":
            continue
        for h in hits:
            any_hit = True
            h = h.replace("|", "/")
            print(f"- `{f}`, {k}: {h}")
if not any_hit:
    print("None.")
print()
print("### People and DOI that should still be there, and look-alikes left out of the search (match counts)\n")
print("| File | " + " | ".join(list(KEEP) + list(LOOKALIKES)) + " |")
print("| --- | " + " | ".join("---" for _ in list(KEEP) + list(LOOKALIKES)) + " |")
for f, kept in keep_rows:
    print(f"| `{f}` | " + " | ".join(str(v) for v in kept.values()) + " |")
