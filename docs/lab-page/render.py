"""Rebuild the data-driven sections of docs/index.html from docs/lab-page/*.yml.

    python3 docs/lab-page/render.py          # rewrite docs/index.html in place
    python3 docs/lab-page/render.py --check  # exit 1 if the page is stale or a rule is broken

Generated sections sit between `<!-- BEGIN name -->` and `<!-- END name -->` in
index.html: people, projects, publications, talks, recent and updated. The rest
of the page is hand-written. Edit the YAML, then run this script; don't edit a
generated block by hand, because the next run overwrites it.

It also enforces the page's public-only rules (see PROMPT.md):
- no e-mail addresses anywhere in the data files;
- a student, postdoc or staff member is shown only with `listed: true` AND
  `agreed:` set (the date they agreed);
- a photo only with `photo_ok: true`, and the file must exist;
- publications must be published or public preprints, each with a DOI or URL.

Standard library only. PyYAML is used if it's installed; otherwise a small
parser reads the subset of YAML these files use (mappings, lists, quoted or
plain scalars, and [flow, lists]).
"""

import argparse
import difflib
import hashlib
import html
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
DOCS = HERE.parent
INDEX = DOCS / "index.html"


# ---------------------------------------------------------------- YAML subset

def _strip_comment(line):
    out, q = [], None
    for i, c in enumerate(line):
        if q:
            if c == q:
                q = None
        elif c in "'\"":
            q = c
        elif c == "#" and (i == 0 or line[i - 1] in " \t"):
            break
        out.append(c)
    return "".join(out).rstrip()


def _split_flow(s):
    items, cur, q = [], "", None
    for c in s:
        if q:
            cur += c
            if c == q:
                q = None
        elif c in "'\"":
            q = c
            cur += c
        elif c == ",":
            items.append(cur.strip())
            cur = ""
        else:
            cur += c
    if cur.strip():
        items.append(cur.strip())
    return items


def _scalar(s):
    s = s.strip()
    if s == "" or s in ("~", "null", "Null", "NULL"):
        return None
    if s.startswith("[") and s.endswith("]"):
        return [_scalar(x) for x in _split_flow(s[1:-1])]
    if len(s) >= 2 and s[0] == s[-1] == '"':
        return bytes(s[1:-1], "utf-8").decode("unicode_escape").encode("latin-1").decode("utf-8")
    if len(s) >= 2 and s[0] == s[-1] == "'":
        return s[1:-1].replace("''", "'")
    if s in ("true", "True", "yes"):
        return True
    if s in ("false", "False", "no"):
        return False
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    return s


def _key_value(text):
    m = re.match(r"^([A-Za-z0-9_][\w -]*?):(?:\s+(.*))?$", text)
    if not m:
        return None
    return m.group(1), (m.group(2) or "")


def _parse(lines, i, indent):
    """Parse the block starting at lines[i], all of whose lines are indented `indent`."""
    if lines[i][0] != indent:
        raise ValueError(f"line {lines[i][2]}: unexpected indentation")
    if lines[i][1].startswith("- ") or lines[i][1] == "-":
        out = []
        while i < len(lines) and lines[i][0] == indent and (lines[i][1].startswith("- ") or lines[i][1] == "-"):
            body = lines[i][1][2:].strip() if lines[i][1] != "-" else ""
            kv = _key_value(body)
            if kv and not body.startswith(("'", '"', "[")):
                # A mapping that starts on the dash line: re-read it as a block
                # at the dash's indent + 2.
                lines[i] = (indent + 2, body, lines[i][2])
                val, i = _parse(lines, i, indent + 2)
                out.append(val)
            elif body:
                out.append(_scalar(body))
                i += 1
            else:
                i += 1
                if i < len(lines) and lines[i][0] > indent:
                    val, i = _parse(lines, i, lines[i][0])
                    out.append(val)
                else:
                    out.append(None)
        return out, i
    out = {}
    while i < len(lines) and lines[i][0] == indent:
        kv = _key_value(lines[i][1])
        if not kv:
            raise ValueError(f"line {lines[i][2]}: expected 'key: value', got {lines[i][1]!r}")
        k, v = kv
        i += 1
        if v.strip():
            out[k] = _scalar(v)
        elif i < len(lines) and lines[i][0] > indent:
            out[k], i = _parse(lines, i, lines[i][0])
        elif i < len(lines) and lines[i][0] == indent and lines[i][1].startswith("- "):
            # YAML allows a list at the same indent as its key.
            out[k], i = _parse(lines, i, indent)
        else:
            out[k] = None
    return out, i


def load_yaml(path):
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # noqa: PLC0415

        return yaml.safe_load(text) or {}
    except ImportError:
        pass
    lines = []
    for n, raw in enumerate(text.splitlines(), 1):
        if "\t" in raw[: len(raw) - len(raw.lstrip())]:
            raise ValueError(f"{path.name}:{n}: tabs in indentation")
        s = _strip_comment(raw)
        if s.strip() and s.strip() != "---":
            lines.append((len(s) - len(s.lstrip()), s.strip(), n))
    if not lines:
        return {}
    val, i = _parse(lines, 0, lines[0][0])
    if i != len(lines):
        raise ValueError(f"{path.name}:{lines[i][2]}: could not parse")
    return val


# ------------------------------------------------------------------- helpers

ERRORS = []


def err(msg):
    ERRORS.append(msg)


E = html.escape
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def text(s):
    """Escape, then allow [label](url) links and *italics*. Nothing else."""
    if s is None:
        return ""
    s = E(str(s), quote=False)

    def link(m):
        label, url = m.group(1), html.unescape(m.group(2))
        if not re.match(r"^(https://|http://|#|static/)", url):
            err(f"link to {url!r} is not http(s), #anchor or static/")
            return label
        return f'<a href="{E(url)}">{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<i>\1</i>", s)
    return s


def nice_date(d):
    d = str(d)
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", d)
    if m:
        return f"{int(m.group(3))} {MONTHS[int(m.group(2)) - 1]} {m.group(1)}"
    m = re.fullmatch(r"(\d{4})-(\d{2})", d)
    if m:
        return f"{MONTHS[int(m.group(2)) - 1]} {m.group(1)}"
    if re.fullmatch(r"\d{4}", d):
        return d
    err(f"date {d!r} is not YYYY-MM-DD, YYYY-MM or YYYY")
    return E(d)


def static_exists(rel):
    if not rel:
        return False
    p = DOCS / rel
    if not p.is_file():
        err(f"{rel} does not exist under docs/")
        return False
    return True


def as_list(x):
    if x is None:
        return []
    return x if isinstance(x, list) else [x]


# ---------------------------------------------------------------- sections

STUDENT_GROUPS = {"grad", "undergrad", "student", "postdoc", "staff"}
GROUP_TITLES = [
    ("pi", "Principal investigator"),
    ("postdoc", "Postdoctoral researchers"),
    ("staff", "Staff"),
    ("grad", "Graduate students"),
    ("undergrad", "Undergraduate researchers"),
    ("student", "Students"),
    ("collaborator", "Collaborators"),
]


def initials(name):
    parts = [p for p in re.split(r"\s+", name) if p and not p.endswith(".")]
    if not parts:
        parts = name.split()
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()


def person_links(p):
    out = []
    if p.get("github"):
        out.append(f'<a href="https://github.com/{E(p["github"])}">GitHub</a>')
    for ln in as_list(p.get("links")):
        if isinstance(ln, dict) and ln.get("url") and ln.get("label"):
            if not str(ln["url"]).startswith("https://"):
                err(f"{p.get('name')}: link {ln['url']!r} is not https")
                continue
            out.append(f'<a href="{E(ln["url"])}">{E(ln["label"])}</a>')
    return out


def render_people(data):
    people = as_list(data.get("people"))
    shown, pending = [], 0
    for p in people:
        name = p.get("name")
        if not name:
            err("members.yml: an entry has no name")
            continue
        g, st = p.get("group"), p.get("status", "current")
        if g not in {k for k, _ in GROUP_TITLES}:
            err(f"members.yml: {name}: group {g!r} is not one of pi, postdoc, staff, grad, undergrad, student, collaborator")
        if st not in ("current", "alumni"):
            err(f"members.yml: {name}: status {st!r} is not current or alumni")
        if p.get("photo") and not p.get("photo_ok"):
            err(f"members.yml: {name}: a photo needs photo_ok: true (the person's OK)")
        if p.get("photo") and p.get("photo_ok"):
            static_exists(p["photo"])
        if p.get("listed") is True:
            if g in STUDENT_GROUPS and not p.get("agreed"):
                err(f"members.yml: {name}: listed: true needs agreed: <date they agreed>")
                continue
            shown.append(p)
        else:
            pending += 1

    def card(p):
        if p.get("photo") and p.get("photo_ok"):
            pic = f'<img class="avatar" src="{E(p["photo"])}" alt="" width="64" height="64" loading="lazy">'
        else:
            pic = f'<span class="avatar" aria-hidden="true">{E(initials(p["name"]))}</span>'
        meta = []
        if p.get("start"):
            meta.append(f"since {E(str(p['start']))}")
        meta += person_links(p)
        role = f'\n        <p class="prole">{text(p.get("role"))}</p>' if p.get("role") else ""
        proj = ""
        if p.get("projects"):
            proj = f'\n        <p class="pproj">{text(", ".join(as_list(p["projects"])))}</p>'
        return (
            f'    <div class="person">\n      {pic}\n      <div>\n'
            f'        <p class="pname">{E(p["name"])}</p>{role}{proj}\n'
            f'        <p class="pmeta">{" &middot; ".join(meta)}</p>\n      </div>\n    </div>'
        )

    out = []
    current = [p for p in shown if p.get("status", "current") == "current"]
    for g, title in GROUP_TITLES:
        grp = [p for p in current if p.get("group") == g]
        if grp:
            out.append(f"  <h3>{title}</h3>\n  <div class=\"people\">")
            out += [card(p) for p in grp]
            out.append("  </div>")
    alumni = [p for p in shown if p.get("status") == "alumni"]
    if alumni:
        out.append("  <h3>Alumni</h3>\n  <ul class=\"alumni\">")
        for p in sorted(alumni, key=lambda p: (-(p.get("end") or 0), p["name"])):
            span = ""
            if p.get("start") or p.get("end"):
                span = f" ({E(str(p.get('start') or '?'))} to {E(str(p.get('end') or '?'))})"
            nxt = f", now {text(p['next'])}" if p.get("next") else ""
            role = f", {text(p['role'])}" if p.get("role") else ""
            out.append(f"    <li>{E(p['name'])}{role}{span}{nxt}</li>")
        out.append("  </ul>")
    if pending:
        out.append(
            '  <p class="note">Students and alumni are added here once they have agreed to be listed. '
            "Their work is credited on the project pages below.</p>"
        )
    return "\n".join(out)


def render_projects(data):
    out = ['  <div class="pgrid">']
    for p in as_list(data.get("featured")):
        repo = f"https://github.com/{p['repo']}"
        live = bool(p.get("page_live"))
        href = p["page"] if live and p.get("page") else repo
        if p.get("image"):
            static_exists(p["image"])
        img = (
            f'      <a href="{E(href)}" tabindex="-1" aria-hidden="true"><img src="{E(p["image"])}" alt="" width="640" height="360" loading="lazy"></a>\n'
            if p.get("image") else ""
        )
        links = []
        if live and p.get("page"):
            links.append(f'<a href="{E(p["page"])}">Project page</a>')
        elif p.get("page_note"):
            links.append(f"<span>{text(p['page_note'])}</span>")
        links.append(f'<a href="{E(repo)}">Code and threads</a>')
        out.append(
            f'    <article class="pcard">\n{img}      <div class="pbody">\n'
            f'        <h3><a href="{E(href)}">{E(p["name"])}</a></h3>\n'
            f'        <p>{text(p.get("blurb"))}</p>\n'
            f'        <p class="plinks">{" &middot; ".join(links)}</p>\n      </div>\n    </article>'
        )
    out.append("  </div>")
    if data.get("repos"):
        out.append("  <h3>More from the lab</h3>\n  <div class=\"grid\">")
        for r in as_list(data["repos"]):
            url = r.get("url") or f"https://github.com/{r['repo']}"
            out.append(
                f'    <div class="card">\n      <h4><a href="{E(url)}">{E(r["name"])}</a></h4>\n'
                f'      <p>{text(r.get("blurb"))}</p>\n    </div>'
            )
        out.append("  </div>")
    return "\n".join(out)


PUB_TYPES = {"article": "", "conference": "Conference paper", "chapter": "Book chapter", "preprint": "Preprint", "thesis": "Thesis"}
NOT_PUBLIC = re.compile(r"under review|submitted|in preparation|in prep\b|\bdraft\b|manuscript", re.I)


def fmt_authors(authors, me):
    authors = as_list(authors)
    names = [E(a) for a in authors]
    hit = [i for i, a in enumerate(authors) if re.search(me, a)]
    for i in hit:
        names[i] = f"<b>{names[i]}</b>"
    if len(names) > 12:
        keep = names[:10]
        if hit and hit[0] >= 10:
            keep += ["&hellip;", names[hit[0]]]
        return ", ".join(keep) + f", et al. ({len(names)} authors)"
    return ", ".join(names)


def render_publications(data):
    pubs = as_list(data.get("publications"))
    me = data.get("highlight", r"^S(terling)?\.? ?G?\.? ?Baird$")
    years = {}
    for p in pubs:
        t = p.get("type")
        if t not in PUB_TYPES:
            err(f"publications.yml: {p.get('title')!r}: type {t!r} is not one of {', '.join(PUB_TYPES)}")
        if not (p.get("doi") or p.get("url")):
            err(f"publications.yml: {p.get('title')!r}: needs a doi or url")
        if p.get("doi") and (str(p["doi"]).lower() != str(p["doi"]) or str(p["doi"]).startswith("http")):
            err(f"publications.yml: doi {p['doi']!r} should be lowercase, without https://doi.org/")
        for f in ("title", "venue", "note"):
            if p.get(f) and NOT_PUBLIC.search(str(p[f])):
                err(f"publications.yml: {p.get('title')!r}: {f} says {NOT_PUBLIC.search(str(p[f])).group(0)!r}; only published papers and public preprints go on the page")
        years.setdefault(int(str(p.get("year"))[:4]), []).append(p)
    out = []
    n = sum(len(v) for v in years.values())
    checked = data.get("checked")
    src = []
    for label, key in (("ORCID", "orcid"), ("Google Scholar", "scholar")):
        if data.get(key):
            src.append(f'<a href="{E(data[key])}">{label}</a>')
    out.append(
        f'  <p class="pubnote">{n} published papers and public preprints, newest first'
        + (f"; DOIs checked {nice_date(checked)}" if checked else "")
        + (f". Also on {' and '.join(src)}." if src else ".")
        + "</p>"
    )
    for y in sorted(years, reverse=True):
        out.append(f'  <h3 class="year">{y}</h3>\n  <ol class="pubs">')
        for p in sorted(years[y], key=lambda p: str(p.get("date") or p.get("year")), reverse=True):
            url = f"https://doi.org/{p['doi']}" if p.get("doi") else p.get("url")
            tag = PUB_TYPES.get(p.get("type"), "")
            tag = f' <span class="tag">{tag}</span>' if tag else ""
            venue = f" <i>{E(p['venue'])}</i>." if p.get("venue") else ""
            extra = ""
            if p.get("preprint_doi"):
                extra = f' <a class="sub" href="https://doi.org/{E(p["preprint_doi"])}">Preprint</a>'
            title = str(p.get("title", "")).strip()
            stop = "" if title[-1:] in ".?!" else "."
            out.append(
                f'    <li>{fmt_authors(p.get("authors"), me)}. <a href="{E(url)}">{E(title)}</a>{stop}'
                f'{venue}{tag}{extra}</li>'
            )
        out.append("  </ol>")
    return "\n".join(out)


def yt_button(v, label):
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(v.get("youtube", ""))):
        err(f"talks.yml: {v.get('title')!r}: youtube must be an 11-character video id")
    static_exists(v.get("thumb"))
    return (
        f'<button class="yt" type="button" data-id="{E(v["youtube"])}" data-start="{int(v.get("start") or 0)}" aria-label="{E(label)}">'
        f'<img src="{E(v["thumb"])}" alt="" width="640" height="360" loading="lazy"><span class="play" aria-hidden="true"></span></button>'
    )


def render_talks(data):
    out = []
    talks = as_list(data.get("talks"))
    feat = [t for t in talks if t.get("featured")]
    rest = [t for t in talks if not t.get("featured")]
    for t in feat[:1]:
        meta = " &middot; ".join(x for x in (E(t.get("event", "")), nice_date(t["date"]) if t.get("date") else "", E(t.get("length", ""))) if x)
        links = [f'<a href="https://youtu.be/{E(t["youtube"])}">YouTube</a>']
        if t.get("page"):
            links.insert(0, f'<a href="{E(t["page"])}">{E(t.get("page_label", "Talk page"))}</a>')
        out.append(
            f'  <div class="feature">\n    <div class="embed">{yt_button(t, "Play the talk: " + t["title"])}</div>\n'
            f'    <div class="ftext">\n      <h3>{E(t["title"])}</h3>\n      <p class="vmeta">{meta}</p>\n'
            f'      <p>{text(t.get("blurb"))}</p>\n      <p class="plinks">{" &middot; ".join(links)}</p>\n    </div>\n  </div>'
        )
    for heading, items in (("Talks", rest), ("Videos", as_list(data.get("videos")))):
        if not items:
            continue
        out.append(f"  <h3>{heading}</h3>\n  <div class=\"vgrid\">")
        for t in items:
            meta = " &middot; ".join(x for x in (E(t.get("event", "")), nice_date(t["date"]) if t.get("date") else "", E(t.get("length", ""))) if x)
            blurb = f'\n      <p>{text(t["blurb"])}</p>' if t.get("blurb") else ""
            out.append(
                f'    <article class="vcard">\n      <div class="embed">{yt_button(t, "Play: " + t["title"])}</div>\n'
                f'      <h4><a href="https://youtu.be/{E(t["youtube"])}">{E(t["title"])}</a></h4>\n'
                f'      <p class="vmeta">{meta}</p>{blurb}\n    </article>'
            )
        out.append("  </div>")
    if data.get("channels"):
        links = [f'<a href="{E(c["url"])}">{E(c["label"])}</a>' for c in as_list(data["channels"])]
        out.append(f'  <p class="note">More on {", ".join(links[:-1]) + " and " + links[-1] if len(links) > 1 else links[0]}.</p>')
    return "\n".join(out)


def render_recent(data):
    items = sorted(as_list(data.get("recent")), key=lambda r: str(r.get("date")), reverse=True)
    limit = int(data.get("show", 8))
    out = ['  <ul class="recent">']
    for r in items[:limit]:
        nice_date(r.get("date"))
        out.append(f'    <li><time datetime="{E(str(r["date"]))}">{nice_date(r["date"])}</time> <span>{text(r.get("text"))}</span></li>')
    out.append("  </ul>")
    return "\n".join(out)


def render_updated(data):
    d = data.get("updated")
    if not d:
        err("recent.yml: set updated: YYYY-MM-DD")
        return ""
    return f'<time datetime="{E(str(d))}">{nice_date(d)}</time>'


# -------------------------------------------------------------------- main

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")


def build(src):
    files = {n: HERE / f"{n}.yml" for n in ("members", "projects", "publications", "talks", "recent")}
    data = {}
    for n, p in files.items():
        raw = p.read_text(encoding="utf-8")
        for m in EMAIL.finditer(raw):
            err(f"{p.name}: {m.group(0)!r} looks like an e-mail address; no contact details on the page")
        data[n] = load_yaml(p)
    blocks = {
        "people": render_people(data["members"]),
        "projects": render_projects(data["projects"]),
        "publications": render_publications(data["publications"]),
        "talks": render_talks(data["talks"]),
        "recent": render_recent(data["recent"]),
        "updated": render_updated(data["recent"]),
    }
    out = src
    for name, body in blocks.items():
        pat = re.compile(rf"(<!-- BEGIN {name} -->)(.*?)(<!-- END {name} -->)", re.S)
        if not pat.search(out):
            err(f"index.html has no <!-- BEGIN {name} --> ... <!-- END {name} --> block")
            continue
        inline = name == "updated"
        out = pat.sub(lambda m: m.group(1) + (body if inline else "\n" + body + "\n") + m.group(3), out, count=1)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="don't write; exit 1 if index.html is stale or a rule is broken")
    a = ap.parse_args()
    src = INDEX.read_text(encoding="utf-8")
    out = build(src)
    if ERRORS:
        print("Problems in docs/lab-page/*.yml:", file=sys.stderr)
        for e in dict.fromkeys(ERRORS):
            print("  -", e, file=sys.stderr)
        sys.exit(1)
    if a.check:
        if out != src:
            sys.stdout.writelines(difflib.unified_diff(src.splitlines(True), out.splitlines(True), "index.html", "rendered", n=1))
            print("\ndocs/index.html is out of date: run python3 docs/lab-page/render.py", file=sys.stderr)
            sys.exit(1)
        print("docs/index.html matches docs/lab-page/*.yml")
        return
    if out != src:
        INDEX.write_text(out, encoding="utf-8")
        print(f"Rewrote docs/index.html ({hashlib.sha256(out.encode()).hexdigest()[:12]})")
    else:
        print("docs/index.html already up to date")


if __name__ == "__main__":
    main()
