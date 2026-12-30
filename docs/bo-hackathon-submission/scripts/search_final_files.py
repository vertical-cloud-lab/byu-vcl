#!/usr/bin/env python3
"""Search every file in this folder, the Zenodo folder (ai-history/zenodo/) included, for the terms of the name
search and for the phrases "name removed", "link removed", "author list", "co-author" next to "remov" and
"asked to be". Prints Markdown (saved as search-results.md).

Usage, from docs/bo-hackathon-submission: python3 scripts/search_final_files.py > search-results.md
(needs PyMuPDF, tesseract and python-docx; the PDFs are read page by page)

The name terms are those of ai-history/clean.py: name tokens matched by their salted SHA-256 digests
(clean.NAME_DIGESTS, so that this script does not spell them), a surname with an initial (clean.INITIAL_FORMS),
and a given name inside a longer word. A hit is put in one of these groups: another person with a similar name
(clean.KEEP_DIGESTS), a published citation (clean.CITATION_CONTEXT, reference 3 of the manuscript), the search
terms in code, or a hit to explain, listed with its file and line, page or row. Name hits are listed without their
text, so that this report does not spell the names either; phrase hits are quoted, with any name token masked.

What is searched, per file type: PDF, the text of each page, every link target and the metadata; docx, every
XML part, and images inside by OCR; zip, every member; TIFF and PNG, OCR; text files and code as text; a
patch's binary hunks are skipped (the PDFs they carry are searched as files).
"""
import bisect
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ai-history"))
import clean  # noqa: E402

PHRASES = {
    "name removed": re.compile(r"name\s+removed", re.I),
    "link removed": re.compile(r"link\s+removed", re.I),
    "author list": re.compile(r"author\s+list", re.I),
    "co-author next to remov": re.compile(r"co-?authors?\b.{0,60}\bremov|\bremov\w*.{0,60}\bco-?authors?\b", re.I | re.S),
    "asked to be": re.compile(r"asked\s+to\s+be", re.I),
}
CODE = {"clean.py", "check_history.py", "search_final_files.py"}   # they hold the terms they search for
TEXT = (".md", ".txt", ".html", ".json", ".jsonl", ".csv", ".tsv", ".svg", ".py", ".sh", ".tex", ".patch")


def ocr(data, suffix):
    with tempfile.NamedTemporaryFile(suffix=suffix) as f:
        f.write(data)
        f.flush()
        return subprocess.run(["tesseract", f.name, "-", "--psm", "3"], capture_output=True, text=True).stdout


def lines_of(label, text):
    """The whole text, labelled so that main() can give each hit its line number."""
    yield f"{label}\x00lines", text


def parts(path):
    suf = path.suffix.lower()
    if suf == ".pdf":
        doc = pymupdf.open(path)
        for i, page in enumerate(doc, 1):
            yield f"page {i}", re.sub(r"-\n(?=[a-z])", "", page.get_text())
            uris = [ln.get("uri") for ln in page.get_links() if ln.get("uri")]
            if uris:
                yield f"page {i} link targets", "\n".join(uris)
        yield "metadata", "\n".join(f"{k}={v}" for k, v in (doc.metadata or {}).items())
    elif suf == ".docx":
        z = zipfile.ZipFile(path)
        for name in z.namelist():
            if name.endswith((".xml", ".rels")):
                yield name, re.sub(r"<[^>]+>", " ", z.read(name).decode("utf-8", "replace"))
            elif re.search(r"\.(png|jpe?g|tiff?)$", name, re.I):
                yield f"OCR of {name}", ocr(z.read(name), Path(name).suffix)
    elif suf == ".zip":
        z = zipfile.ZipFile(path)
        for name in z.namelist():
            data = z.read(name)
            if re.search(r"\.(png|jpe?g|tiff?)$", name, re.I):
                yield f"OCR of {name}", ocr(data, Path(name).suffix)
            elif name.endswith(".pdf"):
                doc = pymupdf.open(stream=data, filetype="pdf")
                for i, page in enumerate(doc, 1):
                    yield f"{name} page {i}", page.get_text()
            else:
                yield from lines_of(name, data.decode("utf-8", "replace"))
    elif suf in (".tif", ".tiff", ".png"):
        yield "OCR", ocr(path.read_bytes(), suf)
    elif suf in TEXT:
        text = path.read_text(encoding="utf-8", errors="replace")
        if suf == ".patch":
            text = re.sub(r"GIT binary patch\n(?:.+\n)+", "GIT binary patch (skipped)\n", text)
        yield from lines_of("", text)


COMPANION = "ESI_AI_History_Outputs"
ITEM_ROW, NODE_ID = {}, {}     # item id or Edison task id -> session row; edit record's node id -> record id


def load_rows():
    """Fill ITEM_ROW from the companion file (each row's prompt items and outputs) and NODE_ID from the thread
    export, so that a hit in a data file can be given its session row."""
    for line in Path(f"ai-history/zenodo/{COMPANION}.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        for it in (r.get("prompt_items") or []) + (r.get("outputs") or []) if r.get("row") else []:
            if it.get("id") is not None:
                ITEM_ROW.setdefault(str(it["id"]), r["row"])
    for line in Path("ai-history/zenodo/github-threads.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r.get("kind") != "edit" and r.get("node_id") and r.get("id") is not None:
            NODE_ID[r["node_id"]] = str(r["id"])


def row_of(path, where, text):
    """For a JSONL or CSV line, the session row it belongs to; for a line that is not part of a session, what it is
    (a project summary, or the thread of a record that no row holds)."""
    m = re.search(r'"row": "(S\d{3})"|^(S\d{3}),|"sid": "(S\d{3})"', text)
    row = next((g for g in (m.groups() if m else ()) if g), "")
    if row or not text.startswith("{"):
        return row
    try:
        r = json.loads(text)
    except ValueError:
        return ""
    if "project_summary" in r:
        ps = r["project_summary"]
        return f"summary of project {ps.get('project_number')} ({ps.get('kind')})"
    if "task_id" in r:
        return ITEM_ROW.get(str(r["task_id"]), "")
    if "kind" in r and "repo" in r:
        rid = str(r["id"]) if r.get("id") is not None else NODE_ID.get(r.get("node_id"), "")
        return ITEM_ROW.get(rid) or f"no row ({'AC-BO' if r['repo'] == clean.ACBO else 'byu-vcl'} #{r.get('number')})"
    return ""


def html_row(text, pos):
    """In the companion HTML, the session (#Snnn) or project summary (#project-n) section that pos is in."""
    best, at = "", -1
    for m in re.finditer(r'id="(S\d{3}|project-\d+)"', text[:pos]):
        best, at = m.group(1), m.start()
    return best.replace("project-", "summary of project ") if at >= 0 else ""


def mask(ctx):
    """ctx with every listed name token replaced by an ellipsis."""
    for a, b, d in reversed(clean._tokens(ctx)):
        if d in clean.NAME_DIGESTS:
            ctx = ctx[:a] + "…" + ctx[b:]
    return ctx


def name_hits(text):
    """(kind, context) for each name term in text."""
    out = []
    toks = clean._tokens(text)
    for i, (a, b, d) in enumerate(toks):
        word = text[a:b]
        ctx = text[max(0, a - 70):b + 70].replace("\n", " ")
        if d in clean.GIVEN | clean.HANDLE or d in clean.FAMILY:
            if clean._kept(text, toks, i):
                out.append(("another person with a similar name", ctx, a))
            elif clean._cited(text, a, b):
                out.append(("published citation (reference 3)", ctx, a))
            elif d in clean.FAMILY:
                out.append(("surname token", ctx, a))
            else:
                out.append(("name or handle", ctx, a))
        else:
            low = word.lower()
            for n in (5, 6):
                for k in range(0, max(0, len(low) - n) + 1):
                    if len(low) > n and clean.digest(low[k:k + n]) in clean.GIVEN:
                        out.append(("another person's name containing a search term", ctx, a))
    return out


def main():
    load_rows()
    files = sorted(p for p in Path(".").rglob("*") if p.is_file()
                   and p.suffix.lower() in (".pdf", ".docx", ".zip", ".tif", ".tiff", ".png") + TEXT
                   and "build" not in p.parts and "__pycache__" not in p.parts and not p.name.startswith("search-results"))
    groups = {}
    per_file = []
    for f in files:
        n = 0
        for where, text in parts(f):
            by_line = where.endswith("\x00lines")
            label = where.replace("\x00lines", "")
            starts = [0] + [i + 1 for i, ch in enumerate(text) if ch == "\n"] if by_line else [0]

            def place(pos):
                if not by_line:
                    return label, row_of(f, label, text)
                k = bisect.bisect_right(starts, pos) - 1
                line = text[starts[k]:text.find("\n", starts[k]) if text.find("\n", starts[k]) >= 0 else len(text)]
                if (label or f.name).endswith(COMPANION + ".html"):
                    return f"{label} line {k + 1}".strip(), html_row(text, pos)
                return f"{label} line {k + 1}".strip(), row_of(f, label, line)
            for kind, ctx, pos in name_hits(text):
                key = "search terms in code" if f.name in CODE else kind
                groups.setdefault(key, []).append((f, *place(pos), ctx))
                n += 1
            for name, rx in PHRASES.items():
                for m in rx.finditer(text):
                    ctx = text[max(0, m.start() - 80):m.end() + 80].replace("\n", " ")
                    key = "search terms in code" if f.name in CODE else f"phrase: {name}"
                    groups.setdefault(key, []).append((f, *place(m.start()), ctx))
                    n += 1
        per_file.append((f, n))
    print("# Search of the final files\n")
    print(f"Written by `scripts/search_final_files.py`: {len(files)} files in `docs/bo-hackathon-submission/`, the "
          "Zenodo folder `ai-history/zenodo/` included. Name terms are matched by digest (see the script); phrases: "
          + ", ".join(f'"{k}"' for k in PHRASES) + ".\n")
    print("| Group | Hits |\n| --- | --- |")
    for k, v in sorted(groups.items()):
        print(f"| {k} | {len(v)} |")
    if not groups:
        print("| (none) | 0 |")
    print()
    for k, v in sorted(groups.items()):
        print(f"## {k} ({len(v)})\n")
        if k.startswith("phrase") or k == "search terms in code":
            for f, where, row, ctx in v:
                print(f"- `{f}`{', ' + where.strip() if where.strip() else ''}{(', row ' + row if row.startswith('S') else ', ' + row) if row else ''}: "
                      f"...{mask(ctx).strip().replace('|', '/')}...")
        else:
            places = {}
            for f, where, row, ctx in v:
                places[(str(f), where.strip(), row)] = places.get((str(f), where.strip(), row), 0) + 1
            print("| File | Line, page or member | Row | Hits |\n| --- | --- | --- | --- |")
            for (f, where, row), n in places.items():
                print(f"| `{f}` | {where} | {row} | {n} |")
        print()
    print("## Files searched\n")
    print("| File | Hits |\n| --- | --- |")
    for f, n in per_file:
        print(f"| `{f}` | {n} |")


if __name__ == "__main__":
    main()
