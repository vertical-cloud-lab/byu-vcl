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
Line breaks and hyphenation are joined before matching, so a name split
across two lines is still found.
"""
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


files = sorted(p for p in Path(".").rglob("*")
               if p.suffix.lower() in (".pdf", ".docx", ".zip", ".tif", ".tiff")
               and "patches" not in p.parts)
rows, keep_rows = [], []
for f in files:
    found = {k: [] for k in TERMS}
    kept = {k: 0 for k in KEEP}
    look = {k: 0 for k in LOOKALIKES}
    for part, text in parts(f):
        t = norm(text)
        for k, pat in TERMS.items():
            for m in re.finditer(pat, t, re.I):
                ctx = t[max(0, m.start() - 70): m.end() + 70].strip()
                found[k].append(f"{part}: ...{ctx}...")
        for k, pat in KEEP.items():
            kept[k] += len(re.findall(pat, t, re.I))
        for k, pat in LOOKALIKES.items():
            look[k] += len(re.findall(pat, t))
    rows.append((f, found))
    keep_rows.append((f, {**kept, **look}))

print("| File | " + " | ".join(TERMS) + " |")
print("| --- | " + " | ".join("---" for _ in TERMS) + " |")
for f, found in rows:
    print(f"| `{f}` | " + " | ".join(str(len(v)) for v in found.values()) + " |")
print()
print("### Every match, with context\n")
any_hit = False
for f, found in rows:
    for k, hits in found.items():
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
