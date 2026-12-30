"""The cleaning behind the BO Hackathon AI-history SI, its companion file and the thread export on Zenodo.

The SI says: "Sessions and passages that concerned only paper administration, journal uploads or repository
settings are not included." This module is that sentence as rules, applied after the conversation archive's own
pass (credentials, tokens, keys, e-mail addresses, IP addresses, phone numbers and share links, by pattern and
gitleaks, which write [REDACTED ...] markers), so that every output is built from the same records:

- DROP_THREADS, DROP_ITEMS, DROP_EVENTS and DROP_COMMITS are left out whole, with their edit history.
- REPLACED: sessions that also changed the manuscript are kept as a table row, with REPLACED_TEXT in place of
  their prompt and output; their edit history is left out.
- PASSAGES: blocks of a kept text (a paragraph, list item, table row or fenced code block) cut whole and marked
  OMITTED. Neighboring cut blocks share one marker.
- Entries in lists of people (author lists quoted in Edison answers, participant and project-lead lists) whose
  name tokens are in NAME_DIGESTS are left out, with no marker. NAME_DIGESTS holds salted SHA-256 digests of
  lowercased name tokens, which keeps the names out of the text of this repository (a digest of a common token
  can be reversed by trying words, so this is not a secret). KEEP_DIGESTS are the n-grams of other people with
  similar names, and CITATION_CONTEXT marks a published citation (reference 3 of the manuscript), which stay.
- Private links (Overleaf projects, Slack, Zoom meetings and private GitHub repositories) are cut as a passage.
- Light edits for privacy and consistency (edit_text, last in text()), with no marker: TRIMS moves the start of a
  reply to an anchor (the text cut is held only as a digest), AUTHOR_COUNT gives the paper's author count and the
  figures derived from it as they are for the current author list, and SENTENCES_CUT cuts sentences (in one case
  the clause that gives the figure) whose figures were computed over an earlier author list and cannot be
  recomputed. So the prompts and outputs are as recorded, lightly edited for privacy and consistency.

assert_clean() fails if a listed name token is left anywhere outside a kept context, if an old marker ("name
removed", "link removed") is present, or if text that a light edit replaces is left.
"""
from __future__ import annotations

import hashlib
import html
import re

OMITTED = "[passage omitted: paper administration]"
REPLACED_TEXT = "text not reproduced; the session was mainly journal upload preparation"
ACBO = "AC-BO-Hackathon/ac-bo-hackathon.github.io"
BYU = "vertical-cloud-lab/byu-vcl"

# AC-BO 169 and 177 to 180 changed only the repository's workflows; 181 and 182 only the hackathon website.
# byu-vcl 113 tracked the submission itself.
DROP_THREADS = {(ACBO, n) for n in (169, 177, 178, 179, 180, 181, 182)} | {(BYU, 113)}
KEEP_THREADS = {ACBO: set(range(159, 177)) - {169}, BYU: {185, 186}}
# Comments, by id: the prompts and replies of sessions left out (paper administration and journal uploads).
DROP_ITEMS = {
    5348660187, 5348662510,   # AC-BO 171
    6049053183, 6049055937,   # AC-BO 171
    6067988920, 6067996212,   # byu-vcl 185
    6068059113, 6068067129,   # byu-vcl 185
    8198245155, 8198257576,   # AC-BO 171
    8203910083, 8203928659,   # byu-vcl 185
    8205744034, 8205768284,   # byu-vcl 185
    7372584745,               # byu-vcl 612
}
# Timeline events of those sessions (created_at, to the second).
DROP_EVENTS = {
    (ACBO, 171): {"2026-08-19T22:15:51Z", "2026-08-19T22:31:45Z", "2026-10-07T23:39:25Z", "2026-10-07T23:45:05Z",
                  "2026-10-08T00:47:34Z", "2026-12-29T20:04:03Z", "2026-12-29T20:04:04Z", "2026-12-29T20:18:26Z"},
    (BYU, 185): {"2026-10-08T20:00:16Z", "2026-10-08T20:04:32Z", "2026-10-08T20:06:17Z", "2026-10-08T20:16:56Z",
                 "2026-12-29T23:52:22Z", "2026-12-29T23:52:23Z", "2026-12-30T01:11:13Z"},
}
# Commits of those sessions (prefixes of the sha).
DROP_COMMITS = ("43bd117", "fb971e5", "1bb174a", "1fecc48", "9c09b44", "13cb546", "7edb903")
# Sessions kept as a row only: (prompt id, reply id).
REPLACED = {7226061043: 7226074182, 8196955199: 8196976981}
REPLACED_IDS = set(REPLACED) | set(REPLACED.values())
# Commits whose message is a passage about who is or isn't an author.
OMIT_COMMIT_MESSAGE = ("9d5e538",)

# Blocks cut from kept texts, by record id (comments, reviews, issues and pull requests; edits follow their
# record's node id) and a pattern that the block must match. "title" cuts the title too, and the titles in the
# thread's "renamed" events.
PASSAGES: dict[int, list[str]] = {
    4546437858: ["title", r"^Non-corresponding\.", r"^Gage Erickson, Department", r"^Look up the address of Crabtree"],
    4546438640: ["title", r"^Updates the paper's author list", r"^- \*\*New author\*\*", r"^```tex\n\\author",
                 r"^- \[[ x]\] Add Gage Erickson as 3rd author", r"<issue_title>Add Gage Erickson"],
    4396332438: [r"^This PR updates the active LaTeX author metadata", r"^- Adds Gage Erickson as a non-corresponding"],
    5803020035: [r"credit statement needs to be updated"],
    5803056111: [r"^2\. On the credit statement"],
    5361018691: [r"^26\. Checked the author list", r"project 42 team vs author list",
                 r"Project 42's team members are not co-authors"],
    5822152724: [r"the CRediT update plus source zip"],
}

SALT = "bo-ai-history|"
TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9]*")
GIVEN = {"ec17fa5df15ed331", "d2473c8ae87d21d0"}
FAMILY = {"12176cf3552a4364", "e822c57afbbac3b1", "c43102e6db1d6169"}
HANDLE = {"c234b0351603f7cf", "9658db7b35367d8f", "03f5c9fbc66836bc"}
INITIAL_FORMS = {"7f84fd16114ceeee", "6dfdf47c407acf54", "f165b5b32104b827", "2f2a28cf41b4d761"}
NAME_DIGESTS = GIVEN | FAMILY | HANDLE
KEEP_DIGESTS = {"ace2ddcf16c78d79", "4d458bfdd79e0f15", "f6705674e88f7b61", "7882f60ae38ba081",
                "10f6437091bbcb3b", "9d0bf1b95577ed42", "5906cdf897fda01e", "3b085faf445e623c"}
CITATION_CONTEXT = re.compile(r"Jablonka|D3DD00113J|14 examples of how|jablonka2023", re.I)
CONTEXT_CHARS = 300
# Surname-only list entries, where the list makes clear who is meant: a list of the cohort's new posts with
# affiliations, and a list of participants by surname. The group "n" must be a FAMILY token.
SURNAME_ENTRIES = (re.compile(r", (?P<n>[A-Z][a-z]+) \(Toledo\)"), re.compile(r"(?<=Sudhakar), (?P<n>[A-Z][a-z]+)(?=, and others)"))

PRIVATE = re.compile(
    r"https?://(?:www\.)?(?:overleaf\.com/(?:project|read|\d)|[a-z0-9-]+\.slack\.com/|app\.slack\.com/"
    r"|[a-z0-9-]*\.?zoom\.us/[jw]/)", re.I)
# Private GitHub repositories, as digests (like the names) of an "owner/name" or a bare repository name, so that
# this file does not name them either.
PRIVATE_REPOS = {"137fdec9fcc2600e", "8875831a983e97db"}
OLD_MARKERS = re.compile(r"(?i)name removed|link removed")

# Light edits. They run last in text(), so every output, every revision in an edit record and every data file
# shows the same text, and they leave text they have already edited as it is.
# TRIMS: anchor -> digest() of the text that stood between the line's quote prefix ("> ") and the anchor. That
# text is cut, with no marker, so the reply starts at the anchor. Only the digest is kept here.
TRIMS = {"Apply blurring to the names for the large group image": "55de9a2015d729bf"}
# CUT_WORDS: the words of each TRIMS cut, as digest() of the lowercased words joined by single spaces, with their
# number, so that leftovers() and scripts/search_zenodo_files.py find them in any spacing or punctuation, with
# straight or curly apostrophes and with HTML or JSON escapes, without this file spelling them.
CUT_WORDS = {"10d3bad1eb9da12b": 5}
WORD = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)*")
# SENTENCES_CUT: figures computed over the author list of August 2026 that cannot be recomputed exactly for the
# current one. In the follow-on search reply on AC-BO #172, the arXiv sweep's totals (edison_output/followon/
# arxiv_fulltext_sweep.json gives them only in all, not per author), each sentence cut with the sentence after it,
# which refers back to it. In the Edison answer of task 3ca67d53, "at least 20 of the 27 authors with traceable
# activity": the 27 are the rows of the answer's own table, which has lost one, and the 20 are Edison's count, which
# no file lists. That figure is the clause after the dash, so the clause is cut and the sentence, which opens the
# answer's "First, ... Second, ..." list of patterns, stays.
SENTENCES_CUT = (
    re.compile(r" To make the negative result solid rather than a failure to look: for each of the 12[46] co-authors"
               r" I pulled every arXiv submission since [^\n]*? One hit credits this event; the other three are the "
               r"2023, 2024 and 2025 LLM hackathon papers\."),
    re.compile(r"Scholar blocks automated access, so the \"look at scholar profiles of all co-authors\" part was done by"
               r" proxy: OpenAlex author records plus the 374-paper arXiv full-text sweep\. That covers preprints and "
               r"indexed articles, and misses theses, talks and patents\. "),
    re.compile(r"—at least 20 of the 27 authors with traceable activity published directly in the BO/active "
               r"learning/SDL space within two years of the hackathon(?=\.)"),
)
# AUTHOR_COUNT: the paper has 124 authors. Figures derived from the count are the manuscript's (Section VI: 73 of 124
# were students, 59%; 94 of 124 have a later output, 76%; 56 of 73 students, 77%) or, where the manuscript gives
# none, recomputed from trajectories.json (AC-BO 7e2aca6) for the current author list: by degree 58 PhD, 8 master's,
# 5 undergraduate, 2 ambiguous (73); confidence 86 high, 32 medium, 6 low (124); 8 faculty or group-leader posts,
# which is also the number of names the list gives. The 19 co-authors who mention the hackathon publicly are 19 for
# the current list too. check_history.py recomputes them all. Other uses of 126 (a journal volume, a commit count,
# ids) are not touched. Longer patterns first.
AUTHOR_COUNT = (
    (re.compile(r"\b74 of the 126 co-authors \(59 percent\) were students at hackathon time: 59 PhD, 8 master's, "
                r"5 undergrad, 2 ambiguous\."),
     "73 of the 124 co-authors (59 percent) were students at hackathon time: 58 PhD, 8 master's, 5 undergrad, "
     "2 ambiguous."),
    (re.compile(r"\b96 of 126 \(76 percent\)"), "94 of 124 (76 percent)"),
    (re.compile(r"\bFor the students it is 57 of 74 \(77 percent\)"), "For the students it is 56 of 73 (77 percent)"),
    (re.compile(r"\b88 of 126 records are high confidence, 32 medium, 6 low\b"),
     "86 of 124 records are high confidence, 32 medium, 6 low"),
    (re.compile(r"(?m)^- 9 cohort members took faculty or group-leader posts since the event:"),
     "- 8 cohort members took faculty or group-leader posts since the event:"),
    (re.compile(r"%20126%20hackathon%20paper%20co-authors"), "%20124%20hackathon%20paper%20co-authors"),
    (re.compile(r"\b126 per-person before/after records\b"), "124 per-person before/after records"),
    (re.compile(r"\bsnapshots for all 126,"), "snapshots for all 124,"),
    (re.compile(r"\b126(?= (?:hackathon )?(?:paper )?co-authors\b| authors\b|-author list\b)"), "124"),
)
# Left behind if a light edit did not apply (assert_clean): the author count of August 2026 and the cut sentences.
EDIT_LEFTOVERS = re.compile(
    r"\b126(?= (?:hackathon )?(?:paper )?co-authors\b| authors\b|-author list\b| per-person\b)|%20126%20hackathon"
    r"|\b(?:74|96|88) of (?:the )?126\b|\b57 of 74\b|^- 9 cohort members took|400 unique papers|374-paper"
    r"|\b20 of the 27 authors\b", re.M)


def trim(s: str) -> str:
    for anchor, dg in TRIMS.items():
        if anchor not in s:
            continue
        lines = s.split("\n")
        for i, line in enumerate(lines):
            at = line.find(anchor)
            if at > 0:
                pre = re.match(r"(?:>[ \t]?)*", line).group(0)
                if at > len(pre) and digest(line[len(pre):at]) == dg:
                    lines[i] = pre + line[at:]
        s = "\n".join(lines)
    return s


def trim_leftovers(s: str) -> list[str]:
    """Lines that still hold a trimmed opening before its anchor (described by the anchor, not quoted)."""
    out = []
    for anchor, dg in TRIMS.items():
        for line in s.split("\n") if anchor in s else []:
            at = line.find(anchor)
            pre = re.match(r"(?:>[ \t]?)*", line).group(0)
            if at > len(pre) and digest(line[len(pre):at]) == dg:
                out.append(f"text before {anchor[:14]!r}")
    return out


def normalized_words(s: str) -> list[str]:
    """The words of s, lowercased, after HTML and JSON escapes are undone and curly apostrophes made straight. The
    JSON escapes are undone in raw text too (a JSONL file read as text), where \\n would join two words."""
    s = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)
    s = re.sub(r"\\[nrt]", " ", s).replace('\\"', '"').replace("\\/", "/")
    s = html.unescape(s)
    s = s.replace("\\'", "'").replace("\u2019", "'").replace("\u2018", "'").replace("\u02bc", "'")
    return WORD.findall(s.lower())


def word_hits(s: str, digests: dict) -> int:
    """How many times a run of words whose digest is in digests (digest -> number of words) occurs in s."""
    ws = normalized_words(s)
    return sum(1 for dg, n in digests.items() for i in range(len(ws) - n + 1) if digest(" ".join(ws[i:i + n])) == dg)


def edit_text(s: str, counts: dict | None = None) -> str:
    """The light edits: TRIMS, SENTENCES_CUT and AUTHOR_COUNT, in that order."""
    if not isinstance(s, str) or not s:
        return s
    counts = counts if counts is not None else {}
    t = trim(s)
    for rx in SENTENCES_CUT:
        t = rx.sub("", t)
    for rx, rep in AUTHOR_COUNT:
        t = rx.sub(rep, t)
    if t != s:
        counts["light edit"] = counts.get("light edit", 0) + 1
    return t


def digest(token: str) -> str:
    return hashlib.sha256((SALT + token.lower()).encode()).hexdigest()[:16]


def _tokens(s: str) -> list[tuple[int, int, str]]:
    return [(m.start(), m.end(), digest(m.group(0))) for m in TOKEN.finditer(s)]


def _kept(s: str, toks: list, i: int) -> bool:
    """Token i is part of another person's name (KEEP_DIGESTS n-grams)."""
    words = [s[a:b].lower() for a, b, _ in toks]
    for n in (1, 2, 3):
        for lo in range(max(0, i - n + 1), min(i, len(toks) - n) + 1):
            if digest(" ".join(words[lo:lo + n])) in KEEP_DIGESTS:
                return True
    return False


def name_spans(s: str) -> list[tuple[int, int]]:
    """Spans of a full name, a handle or a surname-and-initial form."""
    toks, spans = _tokens(s), []
    for i, (a, b, d) in enumerate(toks):
        if _kept(s, toks, i):
            continue
        if d in HANDLE:
            spans.append((a, b))
        elif d in GIVEN:
            lo, hi = a, b
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            prv = toks[i - 1] if i else None
            if nxt and nxt[2] in FAMILY and re.fullmatch(r"(?:\s|%20|\+)+", s[b:nxt[0]]):
                hi = nxt[1]
            elif prv and prv[2] in FAMILY and re.fullmatch(r",\s*", s[prv[1]:a]):
                lo = prv[0]
            spans.append((lo, hi))
        elif d in FAMILY and i + 1 < len(toks):
            a2, b2, _ = toks[i + 1]
            pair = s[a:b] + " " + s[a2:b2]
            if digest(pair) in INITIAL_FORMS and re.fullmatch(r",\s*", s[b:a2]) and s[b2:b2 + 1] == "." \
                    and not re.match(r"\s*[A-Z]\.", s[b2 + 1:b2 + 4]):
                spans.append((a, b2 + 1))
        elif d in FAMILY and i and digest(s[toks[i - 1][0]:toks[i - 1][1]] + " " + s[a:b]) in INITIAL_FORMS \
                and re.fullmatch(r"\.\s+", s[toks[i - 1][1]:a]):
            spans.append((toks[i - 1][0], b))
    spans.sort()
    out = []
    for lo, hi in spans:
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(hi, out[-1][1]))
        else:
            out.append((lo, hi))
    return out


def _cited(s: str, lo: int, hi: int) -> bool:
    return bool(CITATION_CONTEXT.search(s[max(0, lo - CONTEXT_CHARS):hi + CONTEXT_CHARS]))


def drop_entries(s: str, counts: dict | None = None) -> str:
    """Leave out list entries that carry a listed name: a list item, a table row whose first cell is the name, a
    table cell's leading 'name / ', a ' -- lead: ... -- repo: ...' segment, a clause that opens with the name, or
    the name and its list separator."""
    if not isinstance(s, str) or not s:
        return s
    counts = counts if counts is not None else {}
    for rx in SURNAME_ENTRIES:
        s = rx.sub(lambda m: "" if digest(m.group("n")) in FAMILY else m.group(0), s)
    for _ in range(500):
        spans = [sp for sp in name_spans(s) if not _cited(s, *sp)]
        if not spans:
            break
        lo, hi = spans[0]
        ls, le = s.rfind("\n", 0, lo) + 1, s.find("\n", hi)
        le = len(s) if le < 0 else le
        line = s[ls:le]
        seg = None
        m = re.search(r" -- lead: [^\n]*? -- repo: \S+", line)
        if m and ls + m.start() <= lo < ls + m.end():
            seg = (ls + m.start(), ls + m.end())
        elif line.lstrip().startswith("|") and re.fullmatch(r"\|\s*", s[ls:lo]) and re.match(r"\s*\|", s[hi:]):
            seg = (ls, min(le + 1, len(s)))                            # table row about the person
        elif re.search(r"\|\s*$", s[ls:lo]) and re.match(r" / ", s[hi:]):
            seg = (lo, hi + 3)                                           # 'name / affiliation' cell
        elif re.search(r"(?:^|\|\s*|\.\s+)$", s[ls:lo]) and re.match(r" [a-z]", s[hi:]):
            end = re.search(r"[;.](?:\s|$)", s[hi:])                     # a clause that opens with the name
            end_at = hi + end.end() if end else le
            seg = (lo, end_at)
            rest = s[end_at:end_at + 1]
            if rest and rest.islower():
                s = s[:end_at] + rest.upper() + s[end_at + 1:]
        elif re.match(r"^\s*(?:[-*]|\d+\.)\s+", line) and re.match(r"^\s*(?:[-*]|\d+\.)\s+$", s[ls:lo]):
            seg = (ls, min(le + 1, len(s)))                            # a list item that is the name
        else:
            before = re.search(r"(?:\s*[,;]\s*(?:and\s+)?|\s+and\s+)$", s[:lo])
            after = re.match(r"\s*[,;]\s*", s[hi:])
            if before and before.group(0).strip():
                seg = (before.start(), hi)
            elif after:
                seg = (lo, hi + after.end())
            else:
                seg = (lo, hi)
        s = s[:seg[0]] + s[seg[1]:]
        counts["list entry left out"] = counts.get("list entry left out", 0) + 1
    return s


def _blocks(s: str) -> list[str]:
    """Paragraphs, list items, table rows and fenced code blocks, with their separators kept (''.join gives s)."""
    out, i, n = [], 0, len(s)
    while i < n:
        if s.startswith("```", i):
            j = s.find("\n```", i + 3)
            j = n if j < 0 else s.find("\n", j + 4)
            j = n if j < 0 else j + 1
        else:
            j = s.find("\n", i)
            j = n if j < 0 else j + 1
            line = s[i:j]
            if not re.match(r"\s*(?:[-*]|\d+\.|\|)", line) and line.strip():
                # a paragraph runs until a blank line or the next list item, table row or fence
                while j < n:
                    k = s.find("\n", j)
                    k = n if k < 0 else k + 1
                    nxt = s[j:k]
                    if not nxt.strip() or re.match(r"\s*(?:[-*]|\d+\.|\||```)", nxt):
                        break
                    j = k
            elif re.match(r"\s*(?:[-*]|\d+\.)\s", line):
                # a list item runs over its indented continuation lines
                while j < n:
                    k = s.find("\n", j)
                    k = n if k < 0 else k + 1
                    nxt = s[j:k]
                    if not nxt.startswith("  ") or not nxt.strip():
                        break
                    j = k
        out.append(s[i:j])
        i = j
    return out


def cut_passages(s: str, patterns: list[str], counts: dict | None = None) -> str:
    if not isinstance(s, str) or not s or not [p for p in patterns if p != "title"]:
        return s
    counts = counts if counts is not None else {}
    out, held, last_cut = [], [], False
    for b in _blocks(s):
        if not b.strip():
            (held if last_cut else out).append(b)
            continue
        if any(p != "title" and re.search(p, b.strip(), re.M) for p in patterns):
            counts["passage omitted"] = counts.get("passage omitted", 0) + 1
            if last_cut:
                held = []                                   # one marker for neighboring cut blocks
                if not b.endswith("\n") and out[-1].endswith("\n"):
                    out[-1] = out[-1][:-1]
            else:
                out.append(OMITTED + ("\n" if b.endswith("\n") else ""))
            last_cut = True
        else:
            out += held
            held, last_cut = [], False
            out.append(b)
    return "".join(out + held)


def private_repos(s: str) -> list[str]:
    """The private repositories (PRIVATE_REPOS) that s names, as written in s."""
    found = set()
    for seg in re.findall(r"[A-Za-z0-9._/-]+", s):
        parts = [p for p in seg.split("/") if p]
        for i, p in enumerate(parts):
            if digest(p) in PRIVATE_REPOS:
                found.add(p)
            if i + 1 < len(parts) and digest(p + "/" + parts[i + 1]) in PRIVATE_REPOS:
                found.add(p + "/" + parts[i + 1])
    return sorted(found)


def cut_private(s: str, counts: dict | None = None) -> str:
    if not isinstance(s, str):
        return s
    repos = private_repos(s)
    if not PRIVATE.search(s) and not repos:
        return s
    return cut_passages(s, [PRIVATE.pattern] + [re.escape(r) for r in repos], counts)


def text(s: str, patterns: list[str] | None = None, counts: dict | None = None) -> str:
    """Every rule for one string: passages, private links, list entries, light edits."""
    if not isinstance(s, str) or not s:
        return s
    s = cut_passages(s, patterns or [], counts)
    s = cut_private(s, counts)
    return edit_text(drop_entries(s, counts), counts)


def record(r: dict, node_rules: dict, counts: dict | None = None) -> dict:
    """One archive record, cleaned. node_rules maps a node id to its record's PASSAGES (for edit records)."""
    pats = PASSAGES.get(r.get("id")) or node_rules.get(r.get("node_id")) or []
    out = dict(r)
    if r.get("id") in REPLACED_IDS:
        out["body"] = REPLACED_TEXT
    for k in ("body", "text"):
        if isinstance(out.get(k), str):
            out[k] = text(out[k], pats, counts)
    if isinstance(out.get("title"), str):
        out["title"] = OMITTED if "title" in pats else text(out["title"], [], counts)
    return out


def keep(r: dict, node_of_dropped: set) -> bool:
    repo, n = r.get("repo"), r.get("number")
    if r["kind"] == "edit":
        return r.get("node_id") not in node_of_dropped
    if (repo, n) in DROP_THREADS or (repo in KEEP_THREADS and n not in KEEP_THREADS[repo]):
        return False
    if r.get("id") in DROP_ITEMS:
        return False
    if r["kind"] == "event" and r.get("created_at") in DROP_EVENTS.get((repo, n), ()):
        return False
    if r["kind"] == "event" and (r.get("commit") or "").startswith(DROP_COMMITS):
        return False
    return True


def records(recs: list[dict], counts: dict | None = None) -> list[dict]:
    """The whole thread export, cleaned: drops, replaced sessions, passages and list entries."""
    counts = counts if counts is not None else {}
    kept_parents = [r for r in recs if r["kind"] != "edit"]
    dropped_nodes = {r.get("node_id") for r in kept_parents if not keep(r, set())}
    dropped_nodes |= {r.get("node_id") for r in kept_parents if r.get("id") in REPLACED_IDS}
    dropped_nodes.discard(None)
    node_rules = {r.get("node_id"): PASSAGES[r["id"]] for r in kept_parents if r.get("id") in PASSAGES}
    title_cut = {(r.get("repo"), r.get("number")) for r in kept_parents if "title" in PASSAGES.get(r.get("id"), [])}
    out = []
    for r in recs:
        if not keep(r, dropped_nodes):
            counts["record left out"] = counts.get("record left out", 0) + 1
            continue
        c = record(r, node_rules, counts)
        if c.get("rename") and (c.get("repo"), c.get("number")) in title_cut:
            c["rename"] = {"from": OMITTED, "to": OMITTED}
            counts["passage omitted"] = counts.get("passage omitted", 0) + 1
        out.append(c)
    return out


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def leftovers(s: str) -> list[str]:
    """Listed name tokens still in s outside a kept context or a published citation, old markers, and text that a
    light edit replaces."""
    found = [m.group(0) for m in OLD_MARKERS.finditer(s)]
    found += [f"author count or cut sentence: {m.group(0)!r}" for m in EDIT_LEFTOVERS.finditer(s)]
    found += trim_leftovers(s)
    found += ["the words cut from the start of a reply"] * word_hits(s, CUT_WORDS)
    toks = _tokens(s)
    for i, (a, b, d) in enumerate(toks):
        if d in GIVEN | HANDLE and not _kept(s, toks, i) and not _cited(s, a, b):
            found.append(s[max(0, a - 40):b + 40])
    return found


def assert_clean(objs) -> None:
    bad = []
    for o in objs:
        for s in strings(o):
            bad += leftovers(s)
    if bad:
        raise SystemExit(f"clean.py: {len(bad)} leftovers, e.g. {bad[:3]!r}")
