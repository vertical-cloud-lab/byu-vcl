"""Removals for the BO Hackathon AI-history SI, its companion file and the AC-BO thread export.

Applied after the conversation archive's own pass (credentials, tokens, keys, e-mail addresses, IP addresses,
phone numbers and share links, by pattern and gitleaks):

1. The two people who asked to be taken off the paper: their names (in full, reversed, or a first name on its
   own), GitHub handles and e-mail name become [name removed]; links to their repositories or pages become
   [link removed]. Kept: other people with similar names (Yifeng (Oliver) Tang, Shi Xuan Leong, and the cited
   authors Jiale Y. Wang and Jialei Wang), and published citations that list one of them among a cited
   paper's authors (reference 3 of the manuscript, Jablonka et al. 2023, Digital Discovery, 10.1039/D3DD00113J).
2. Private links: Overleaf projects, Slack, Zoom meetings, and GitHub repositories that are private
   (PRIVATE_REPOS, checked through the GitHub API on 30 December 2026) become [link removed].
3. Contact details the archive's patterns miss: postal addresses (POSTAL) become [contact details removed].
   POSTAL is empty: every postal address in the exported threads (checked 30 December 2026) is an
   institutional one printed in the paper's affiliations (BYU, University of Toronto), so none is removed.
   E-mail addresses, share links and credentials are removed by the conversation archive's own patterns,
   which write [REDACTED ...] markers.
"""
from __future__ import annotations

import re

NAME = "[name removed]"
LINK = "[link removed]"
CONTACT = "[contact details removed]"

HANDLES = ("shijiale0609", "DandanTang0", "jialele")
_H = "|".join(HANDLES)
# Links that carry a handle: github.com/<handle>/..., <handle>.github.io, raw/gist URLs, user-attachments by them.
PERSON_LINK = re.compile(
    r"(?i)(?:https?://)?(?:www\.)?(?:(?:gist\.|raw\.)?github(?:usercontent)?\.com/(?:" + _H + r")\b|(?:" + _H +
    r")\.github\.io)[^\s)\]>\"'`|]*")
# Word boundaries that also hold inside URL-encoded text ("and%20Jiale%20Shi"): a name starts after a
# non-letter and ends before one, and the parts of a name may be joined by spaces, %20 or +.
_B, _E, _SP = r"(?<![A-Za-z])", r"(?![A-Za-z])", r"(?:\s|%20|\+)+"
# A published citation that lists Jiale Shi among the cited paper's authors (reference 3) is left as it is:
# the name must sit in an author list (between commas, "and" or braces) with the citation's own text within
# CONTEXT_CHARS. A name quoted or discussed in running text is removed.
CITATION_CONTEXT = re.compile(r"Jablonka|D3DD00113J|14 examples of how|jablonka2023", re.I)
CONTEXT_CHARS = 300
IN_AUTHOR_LIST = re.compile(r"(?:,\s*|\band\s+|\{\s*)$")
AFTER_IN_LIST = re.compile(r"^(?:\s*,|\s+and\b|\s*\})")
# Full names in given-name-first order go first, so that in a list such as "Yifeng Tang, Dandan Tang" the
# surname-first form below cannot match across two people ("Tang, Dandan") and cut into the other name.
PERSON_FULL = re.compile(
    r"(?i)" + _B + r"(?:Jiale" + _SP + r"Shi|Shi" + _SP + r"Jiale|Dandan" + _SP + r"Tang|Dandan" + _SP +
    r"Tal|Tang" + _SP + r"Dandan)" + _E)
PERSON_NAME = re.compile(
    r"(?i)" + _B + r"(?:Shi,\s*Jiale|Tang,\s*Dandan)" + _E +
    # a "Jiale Shi" still here after PERSON_FULL is a published citation it kept, so its first name stays too
    r"|(?<!Wang, )" + _B + r"Jiale(?!i|\s+Y\.|" + _SP + r"Shi" + _E + r")" + _E +
    r"|" + _B + r"Dandan" + _E +
    r"|@?" + _B + r"(?:" + _H + r")" + r"(?![A-Za-z0-9])" +
    r"|" + _B + r"Shi,\s*J\.(?!\s*X)|" + _B + r"J\.\s*Shi" + _E + r"|" + _B + r"Tang,\s*D\.|" + _B + r"D\.\s*Tang" + _E)
CITED = re.compile(r"Shi,\s*Jiale|Jiale\s+Shi|Shi,\s*J\.|J\.\s*Shi")
# The surname alone, where the text makes clear which of the two is meant (every bare "Shi" and "Tang" in the
# exported threads and Edison answers was read on 30 December 2026): a list of the cohort's new posts with
# affiliations, and a list of participants by surname. Other bare surnames there are other people or
# published citations.
SURNAME_ONLY = re.compile(r"(?<![A-Za-z])Shi \(Toledo\)|(?<=Sudhakar, )Shi(?=, and others)")

PRIVATE_HOSTS = re.compile(
    r"https?://(?:www\.)?(?:overleaf\.com/(?:project|read|\d)[^\s)\]>\"'`|]*|[a-z0-9-]+\.slack\.com/[^\s)\]>\"'`|]*"
    r"|app\.slack\.com/[^\s)\]>\"'`|]*|[a-z0-9-]*\.?zoom\.us/[jw]/[^\s)\]>\"'`|]*)", re.I)
# GitHub repositories named or linked in the exported threads that a public reader cannot open (checked
# through the GitHub API on 30 December 2026: every owner/repo in the threads, and the two gists, which are
# public). A link to one, or its name, becomes [link removed].
PRIVATE_REPOS: tuple[str, ...] = ("sgbaird/byu-finances", "ME-EN-372/me-en-372-machine-design-private")
POSTAL: tuple[re.Pattern, ...] = ()


def _private_repo_link():
    if not PRIVATE_REPOS:
        return None
    alt = "|".join(re.escape(r) for r in PRIVATE_REPOS)
    return re.compile(r"(?i)(?:(?:https?://)?(?:www\.)?github\.com/)?(?<![\w.-])(?:" + alt + r")(?![\w.-])[^\s)\]>\"'`|,]*")


def text(s: str, counts: dict | None = None) -> str:
    """The removals above, on one string."""
    if not isinstance(s, str) or not s:
        return s
    counts = counts if counts is not None else {}

    def bump(kind):
        counts[kind] = counts.get(kind, 0) + 1

    def link(m):
        bump("former author: link")
        return LINK
    s = PERSON_LINK.sub(link, s)
    rx = _private_repo_link()
    if rx is not None:
        def plink(m):
            bump("private repository link")
            return LINK
        s = rx.sub(plink, s)

    def host(m):
        bump("private link")
        return LINK
    s = PRIVATE_HOSTS.sub(host, s)

    def name(m):
        lo, hi = max(0, m.start() - CONTEXT_CHARS), min(len(s), m.end() + CONTEXT_CHARS)
        if (CITED.fullmatch(m.group(0)) and IN_AUTHOR_LIST.search(s[max(0, m.start() - 6):m.start()])
                and AFTER_IN_LIST.match(s[m.end():m.end() + 6]) and CITATION_CONTEXT.search(s[lo:hi])):
            bump("kept: published citation")
            return m.group(0)
        bump("former author: name or handle")
        return NAME
    s = PERSON_FULL.sub(name, s)
    s = PERSON_NAME.sub(name, s)
    s = SURNAME_ONLY.sub(name, s)
    for rx in POSTAL:
        def post(m):
            bump("postal address")
            return CONTACT
        s = rx.sub(post, s)
    return s


def record(r: dict, counts: dict | None = None) -> dict:
    """The removals on every string (and list of strings) in one archive record."""
    out = {}
    for k, v in r.items():
        if isinstance(v, str):
            out[k] = text(v, counts)
        elif isinstance(v, list):
            out[k] = [text(x, counts) if isinstance(x, str) else (record(x, counts) if isinstance(x, dict) else x)
                      for x in v]
        elif isinstance(v, dict):
            out[k] = record(v, counts)
        else:
            out[k] = v
    return out
