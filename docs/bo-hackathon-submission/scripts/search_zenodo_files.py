#!/usr/bin/env python3
"""Search the files of the Zenodo record (ai-history/zenodo/) and the ESI zip (esi/ESI_AI_History_Outputs.zip) for
what the light edits of ai-history/clean.py took out, and for wording that would claim the texts are exact
copies. Prints Markdown (saved as search-results-zenodo.md).

Usage, from docs/bo-hackathon-submission: python3 -I scripts/search_zenodo_files.py > search-results-zenodo.md
(needs PyMuPDF; run build_history.py and make_pdf.sh first)

Terms:
- the words cut from the start of one reply (clean.TRIMS), found by the digest of their normalized words
  (clean.CUT_WORDS), so that neither this script nor its report spells them: in any spacing or punctuation, with
  straight or curly apostrophes, and with HTML or JSON escapes undone (clean.normalized_words). Also the same
  words without the first one, which is a looser net;
- "126" as a number of its own, and, counted apart, "126" inside a longer number, id or hash;
- "word for word", "exact" (any word that starts with it, such as "exactly") and, as a similar claim, "verbatim".

A hit of "126", "word for word", "exact" or "verbatim" is "quoted from the record" when the words around it occur in the
record the files are built from (the thread export, the Edison task files, the project summaries and the commit
subjects), so that the file is quoting a prompt or output; otherwise it is the file's own wording and is listed
to be explained. esi/ESI_AI_History.pdf is not searched again: it is byte-identical to zenodo/ESI_AI_History.pdf.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "ai-history"))
import clean  # noqa: E402
import search_final_files as sff  # noqa: E402

FILES = sorted(Path("ai-history/zenodo").iterdir()) + [Path("esi/ESI_AI_History_Outputs.zip")]
# The cut words without their first word (digest of the normalized words, and their number).
LOOSER = {"aa082a948d64b872": 4}
N126 = re.compile(r"126")
EXACT = re.compile(r"word[\s-]+for[\s-]+word|\bexact\w*|\bverbatim\b", re.I)
WHAT_126 = [
    (re.compile(r"Chemical Reviews\W{0,12}(?:2026\W{0,6})?126\(4\)", re.S), "volume 126 of Chemical Reviews, in a citation"),
    (re.compile(r"since January 2025 \(126\)"), "the number of AC-BO commits read (the SI's list of sources)"),
]


def record_corpus():
    """The normalized words of the record the files are built from, as one string."""
    texts = []
    for line in Path("ai-history/zenodo/github-threads.jsonl").read_text(encoding="utf-8").splitlines():
        texts += list(clean.strings(json.loads(line)))
    for name in ("edison-tasks.jsonl", "summaries.jsonl"):
        for line in Path("ai-history/data", name).read_text(encoding="utf-8").splitlines():
            texts += list(clean.strings(json.loads(line)))
    texts.append(Path("ai-history/data/commits.tsv").read_text(encoding="utf-8"))
    return " " + " ".join(" ".join(clean.normalized_words(t)) for t in texts) + " "


def quoted(corpus, text, a, b):
    """True if the words around text[a:b] occur in the record."""
    before, hit, after = (clean.normalized_words(x) for x in (text[max(0, a - 300):a], text[a:b], text[b:b + 300]))
    for k_before, k_after in ((2, 2), (0, 4), (4, 0), (1, 3), (3, 1)):
        win = before[len(before) - k_before:] if k_before else []
        win = win + hit + after[:k_after]
        if len(win) >= 4 and f" {' '.join(win)} " in corpus:
            return True
    return False


def places(path):
    """(where, row, text) for each line of a text file or zip member, and for each page of a PDF. The row is the
    session row (Snnn) the line or the place on the page belongs to, where there is one."""
    last_row = ""
    for where, text in sff.parts(path):
        if where.endswith("\x00lines"):
            label = where.replace("\x00lines", "")
            is_html = (label or path.name).endswith(sff.COMPANION + ".html")
            # the companion HTML's sections (#Snnn, #project-n), as sff.html_row() reads them, found once
            sections = [(m.start(), m.group(1).replace("project-", "summary of project "))
                        for m in re.finditer(r'id="(S\d{3}|project-\d+)"', text)] if is_html else []
            pos, j, row = 0, 0, ""
            for k, line in enumerate(text.split("\n"), 1):
                if is_html:
                    while j < len(sections) and sections[j][0] < pos:
                        row = sections[j][1]
                        j += 1
                else:
                    row = sff.row_of(path, label, line)
                yield f"{label} line {k}".strip(), row, line, None
                pos += len(line) + 1
        else:
            # PDF page: the row is the last row number printed before the hit, on this page or an earlier one
            marks = [(m.start(), m.group(1)) for m in re.finditer(r"(?<![\w#])(S\d{3})\b", text)]
            yield where, last_row, text, marks
            if marks:
                last_row = marks[-1][1]


def row_at(row, marks, pos):
    if marks is None:
        return row
    for at, r in marks:
        if at <= pos:
            row = r
    return row


def main():
    sff.load_rows()
    corpus = record_corpus()
    cut, looser, n126, n126_inside, exact = [], [], [], 0, []
    per_file = []
    for f in FILES:
        counts = {"cut": 0, "looser": 0, "126": 0, "126 inside": 0, "exact": 0}
        for where, row, text, marks in places(f):
            c = clean.word_hits(text, clean.CUT_WORDS)
            if c:
                cut.append((f, where, row, c))
                counts["cut"] += c
            c = clean.word_hits(text, LOOSER)
            if c:
                looser.append((f, where, row, c))
                counts["looser"] += c
            for m in N126.finditer(text):
                a, b = m.span()
                if re.match(r"[\w]", text[a - 1:a] or " ") or re.match(r"[\w]", text[b:b + 1] or " "):
                    n126_inside += 1
                    counts["126 inside"] += 1
                    continue
                ctx = text[max(0, a - 90):b + 60]
                what = next((w for rx, w in WHAT_126 if rx.search(ctx)), None)
                if what is None:
                    what = "quoted from the record" if quoted(corpus, text, a, b) else "the file's own wording"
                n126.append((f, where, row_at(row, marks, a), what, ctx))
                counts["126"] += 1
            for m in EXACT.finditer(text):
                a, b = m.span()
                what = "quoted from the record" if quoted(corpus, text, a, b) else "the file's own wording"
                exact.append((f, where, row_at(row, marks, a), what, text[max(0, a - 70):b + 60]))
                counts["exact"] += 1
        per_file.append((f, counts, hashlib.sha256(f.read_bytes()).hexdigest(), f.stat().st_size))

    def show(ctx):
        return re.sub(r"\s+", " ", ctx.replace("\\n", " ")).strip().replace("|", "/")

    def rowtxt(row):
        return row if row else "(none)"

    out = ["# Search of the Zenodo folder and the ESI zip", "",
           "Written by `scripts/search_zenodo_files.py`: every file in `ai-history/zenodo/` and every member of "
           "`esi/ESI_AI_History_Outputs.zip`, searched as text (JSONL and CSV by line, the companion HTML by line, the "
           "SI PDF by page, with its link targets and metadata). `esi/ESI_AI_History.pdf` is byte-identical to "
           "`ai-history/zenodo/ESI_AI_History.pdf`. Terms: the words cut from the start of the reply in rows S033 and "
           "S035, found by digest and not spelled here, in any spacing, with straight or curly apostrophes and with "
           "HTML or JSON escapes undone; the same words without the first one; \"126\"; \"word for word\"; "
           "\"exact\" and words that start with it; \"verbatim\".", "",
           "| File | sha256 | Bytes | Cut words | Cut words without the first | 126 | 126 inside a longer token "
           "| word for word, exact, verbatim |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for f, c, sha, size in per_file:
        out.append(f"| `{f}` | `{sha}` | {size:,} | {c['cut']} | {c['looser']} | {c['126']} | {c['126 inside']} "
                   f"| {c['exact']} |")
    out += ["", "## The cut words", "",
            f"The whole run of cut words: **{sum(x[3] for x in cut)} hits**"
            + ("" if not cut else ": " + "; ".join(f"`{f}` {w}, row {rowtxt(r)} ({n})" for f, w, r, n in cut))
            + ".", "",
            f"The same words without the first one, a looser net: **{sum(x[3] for x in looser)} hits**"
            + ("" if not looser else ": " + "; ".join(f"`{f}` {w}, row {rowtxt(r)} ({n})" for f, w, r, n in looser))
            + ".", ""]
    groups = {}
    for x in n126:
        groups.setdefault(x[3], []).append(x)
    out += ["## \"126\"", "",
            f"{len(n126)} hits as a number of its own, and {n126_inside} inside a longer number, id or hash (record "
            "ids, commit hashes, byte offsets and the like, not listed).", "",
            "| What it is | Hits |", "| --- | --- |"] + [f"| {k} | {len(v)} |" for k, v in sorted(groups.items())] + [""]
    out += ["| File | Line or page | Row | What it is | Context |", "| --- | --- | --- | --- | --- |"]
    out += [f"| `{f}` | {w} | {rowtxt(r)} | {what} | …{show(ctx)}… |" for f, w, r, what, ctx in n126]
    groups = {}
    for x in exact:
        groups.setdefault(x[3], []).append(x)
    out += ["", "## \"word for word\", \"exact\" and \"verbatim\"", "",
            f"{len(exact)} hits.", "", "| What it is | Hits |", "| --- | --- |"]
    out += [f"| {k} | {len(v)} |" for k, v in sorted(groups.items())] + [""]
    out += ["| File | Line or page | Row | What it is | Context |", "| --- | --- | --- | --- | --- |"]
    out += [f"| `{f}` | {w} | {rowtxt(r)} | {what} | …{show(ctx)}… |" for f, w, r, what, ctx in exact]
    print("\n".join(out))


if __name__ == "__main__":
    main()
