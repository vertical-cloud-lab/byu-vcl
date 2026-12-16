"""Weekly MongoDB backup to Zenodo (see README.md and .github/workflows/mongodb-backup.yml).

Each Zenodo version is a full snapshot: one gzipped JSON-lines file per collection, in
MongoDB canonical Extended JSON sorted by _id, plus manifest.json. The concept DOI always
points to the newest version.

Subcommands (all print statuses and counts only, never a URI or token):

  export      Dump every database on each cluster in BACKUP_SOURCES to --out.
  fetch       Download the newest published version of the Zenodo record to --out.
  diff        Compare --cur with --prev: write the new/changed documents and a summary
              to --review, and say whether anything changed.
  profile     Describe every collection in --snapshot (field names, counts, date range)
              for the review session, which writes the record's description from it.
  scan        Deterministic check of the new/changed documents for things that should
              never be public (credentials, tokens, IP addresses, non-noreply e-mails).
  verify      Load the snapshot into a MongoDB (a throwaway one in CI) and compare counts.
  publish     Upload the snapshot as a new version, with a description of what the
              record holds now and a changelog carried forward from earlier versions.
              Publishes only with --publish; otherwise leaves an unpublished draft.
  restore     Load a published version (newest, or --version-doi) into --uri.

Environment:
  BACKUP_SOURCES   space-separated NAME=ENVVAR pairs, e.g.
                   "alloy=MONGODB_BACKUP_URI_ALLOY powder-doser=MONGODB_BACKUP_URI_POWDER_DOSER"
  ZENODO_BASE_URL  ends in /api (https://sandbox.zenodo.org/api for the sandbox)
  ZENODO_TOKEN     personal access token with deposit:write + deposit:actions
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import gzip
import hashlib
import html
import html.parser
import json
import os
import pathlib
import re
import sys

TITLE = "Vertical Cloud Lab MongoDB backups"
SKIP_DBS = {"admin", "local", "config"}
SEP = "__"  # Zenodo records are flat: <source>__<db>__<collection>.jsonl.gz


# --------------------------------------------------------------------------- helpers

def die(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with gzip.open(path, "rb") as fh:  # hash the content, not the gzip wrapper
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: pathlib.Path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                yield line.rstrip("\n")


def doc_key(line: str) -> str:
    """The _id of a canonical-JSON line, as a stable string."""
    return json.dumps(json.loads(line)["_id"], sort_keys=True)


def load_manifest(d: pathlib.Path) -> dict:
    p = d / "manifest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"files": {}}


def zenodo():
    import requests

    base = os.environ.get("ZENODO_BASE_URL", "").rstrip("/")
    token = os.environ.get("ZENODO_TOKEN", "")
    if not base.endswith("/api") or not token:
        die("ZENODO_BASE_URL (ending in /api) and ZENODO_TOKEN must be set")
    s = requests.Session()
    s.headers["Authorization"] = f"Bearer {token}"

    def call(method, url, ok=(200, 201, 202, 204), **kw):
        r = s.request(method, url if url.startswith("http") else base + url, timeout=600, **kw)
        if r.status_code not in ok:
            # Zenodo error bodies don't echo the token; keep them short anyway.
            die(f"Zenodo {method} {url.split('?')[0].replace(base, '')} -> {r.status_code}: {r.text[:300]}")
        return r

    return base, call


def latest_deposition(call) -> dict | None:
    """Our newest *published* deposition with TITLE, found among this token's own uploads."""
    # all_versions: otherwise an unpublished draft (from a held-back run) hides the published version.
    r = call("GET", "/deposit/depositions", params={"q": f'title:"{TITLE}"', "size": 100, "sort": "mostrecent",
                                                    "all_versions": "true"})
    mine = [d for d in r.json() if d.get("title") == TITLE and d.get("submitted")]
    if not mine:
        return None
    concepts = {d.get("conceptrecid") for d in mine}
    if len(concepts) > 1:
        die(f"several records titled {TITLE!r} ({sorted(concepts)}); keep one")
    return max(mine, key=lambda d: d["id"])


def open_draft(call, concept: str | None) -> dict | None:
    """An unpublished draft of this record (or of a first version not yet published)."""
    r = call("GET", "/deposit/depositions", params={"status": "draft", "size": 100, "sort": "mostrecent",
                                                    "all_versions": "true"})
    for d in r.json():
        if d.get("submitted") or d.get("title") != TITLE:
            continue
        if concept is None or d.get("conceptrecid") == concept:
            return d
    return None


# --------------------------------------------------------------------------- export

def cmd_export(a) -> None:
    from bson import json_util
    from pymongo import MongoClient

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    opts = json_util.CANONICAL_JSON_OPTIONS
    manifest = {"title": TITLE, "taken_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "format": "gzipped JSON lines, MongoDB canonical Extended JSON, sorted by _id",
                "files": {}}
    sources = os.environ.get("BACKUP_SOURCES", "").split()
    if not sources:
        die("BACKUP_SOURCES is empty")
    for pair in sources:
        name, var = pair.split("=", 1)
        uri = os.environ.get(var)
        if not uri:
            die(f"{var} is not set (source {name})")
        client = MongoClient(uri, serverSelectionTimeoutMS=30000)
        try:
            dbs = sorted(d for d in client.list_database_names() if d not in SKIP_DBS)
        except Exception as e:  # never print the exception text: it can include the host
            die(f"[{name}] cannot list databases: {type(e).__name__}")
        for db in dbs:
            for coll in sorted(client[db].list_collection_names()):
                if coll.startswith("system."):
                    continue
                fname = f"{name}{SEP}{db}{SEP}{coll}.jsonl.gz"
                path = out / fname
                n = 0
                # mtime=0 keeps the gzip bytes identical when the content is.
                with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
                    for doc in client[db][coll].find().sort("_id", 1):
                        gz.write((json_util.dumps(doc, json_options=opts, sort_keys=True) + "\n").encode())
                        n += 1
                manifest["files"][fname] = {"source": name, "database": db, "collection": coll,
                                            "documents": n, "sha256": sha256(path),
                                            "bytes": path.stat().st_size}
                print(f"[{name}] {db}.{coll}: {n} documents")
        client.close()
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    total = sum(f["documents"] for f in manifest["files"].values())
    print(f"exported {len(manifest['files'])} collections, {total} documents")


# --------------------------------------------------------------------------- fetch

def cmd_fetch(a) -> None:
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    _, call = zenodo()
    dep = latest_deposition(call)
    if dep is None:
        print("no published version yet; this will be the first")
        (out / "none").write_text("")
        return
    files = call("GET", f"/deposit/depositions/{dep['id']}/files").json()
    for f in files:
        name = f["filename"]
        if "/" in name or "\\" in name or name.startswith("."):
            die(f"unexpected file name in the record: {name!r}")
        with call("GET", f["links"]["download"], stream=True) as r, open(out / name, "wb") as fh:
            for chunk in r.iter_content(1 << 20):
                fh.write(chunk)
    (out / "zenodo.json").write_text(json.dumps(
        {"id": dep["id"], "conceptrecid": dep.get("conceptrecid"), "doi": dep.get("doi"),
         "version": dep.get("metadata", {}).get("version")}, indent=2), encoding="utf-8")
    print(f"fetched version {dep.get('metadata', {}).get('version')} ({len(files)} files), DOI {dep.get('doi')}")


# --------------------------------------------------------------------------- diff

def cmd_diff(a) -> None:
    cur, prev, review = pathlib.Path(a.cur), pathlib.Path(a.prev), pathlib.Path(a.review)
    review.mkdir(parents=True, exist_ok=True)
    (review / "changed").mkdir(exist_ok=True)
    cm, pm = load_manifest(cur), load_manifest(prev)
    rows, changed_any = [], False
    for fname in sorted(set(cm["files"]) | set(pm["files"])):
        c, p = cm["files"].get(fname), pm["files"].get(fname)
        if c and p and c["sha256"] == p["sha256"]:
            continue
        changed_any = True
        if c is None:
            rows.append((fname, 0, 0, p["documents"], "collection removed"))
            continue
        old = {}
        if p is not None and (prev / fname).exists():
            old = {doc_key(line): hashlib.sha256(line.encode()).hexdigest() for line in read_jsonl(prev / fname)}
        new = modified = 0
        seen = set()
        with gzip.open(review / "changed" / fname, "wt", encoding="utf-8") as out:
            for line in read_jsonl(cur / fname):
                k = doc_key(line)
                seen.add(k)
                h = old.get(k)
                if h is None:
                    new += 1
                elif h != hashlib.sha256(line.encode()).hexdigest():
                    modified += 1
                else:
                    continue
                out.write(line + "\n")
        removed = len(set(old) - seen)
        rows.append((fname, new, modified, removed, "new collection" if p is None else ""))
    lines = [f"# Changes since the last published version ({pm.get('taken_at', 'none: first version')})", "",
             "| File | New | Modified | Removed | Note |", "|---|---:|---:|---:|---|"]
    lines += [f"| `{f}` | {n} | {m} | {r} | {note} |" for f, n, m, r, note in rows]
    if not rows:
        lines.append("| (no changes) | | | | |")
    (review / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    # What publish needs from the previous version to carry its changelog forward.
    (review / "previous").mkdir(exist_ok=True)
    for name in ("CHANGELOG.json", "manifest.json", "zenodo.json"):
        if (prev / name).exists():
            (review / "previous" / name).write_bytes((prev / name).read_bytes())
    if a.force and not changed_any:
        print("nothing changed, but --force: making a new version anyway")
        changed_any = True
    if a.github_output:
        with open(a.github_output, "a") as fh:
            fh.write(f"changed={'true' if changed_any else 'false'}\n")


# --------------------------------------------------------------------------- profile

def _ms(v) -> int | None:
    """Milliseconds since the epoch from a canonical-JSON date, else None."""
    if isinstance(v, dict) and "$date" in v:
        d = v["$date"]
        try:
            if isinstance(d, dict):
                return int(d["$numberLong"])
            if isinstance(d, str):
                return int(dt.datetime.fromisoformat(d.replace("Z", "+00:00")).timestamp() * 1000)
        except (KeyError, ValueError):
            return None
    return None


def _iso(ms: int | None) -> str | None:
    return None if ms is None else dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).date().isoformat()


def cmd_profile(a) -> None:
    """Field names, counts and date ranges per collection: what the description is written from.

    Only structure goes in, never field values, so the session can describe the record
    without reading tens of MB of documents.
    """
    snap, review = pathlib.Path(a.snapshot), pathlib.Path(a.review)
    review.mkdir(parents=True, exist_ok=True)
    m = load_manifest(snap)
    out = {"taken_at": m.get("taken_at"), "collections": []}
    for fname, info in sorted(m["files"].items()):
        fields = collections.Counter()
        lo = hi = None
        for line in read_jsonl(snap / fname):
            doc = json.loads(line)
            stamps = [_ms(v) for v in doc.values()]
            oid = doc.get("_id")
            if isinstance(oid, dict) and isinstance(oid.get("$oid"), str) and len(oid["$oid"]) == 24:
                stamps.append(int(oid["$oid"][:8], 16) * 1000)  # ObjectIds carry their creation time
            for s in stamps:
                if s is not None and s > 0:
                    lo = s if lo is None else min(lo, s)
                    hi = s if hi is None else max(hi, s)
            fields.update(doc.keys())
        out["collections"].append({
            "file": fname, "source": info["source"], "database": info["database"],
            "collection": info["collection"], "documents": info["documents"],
            "compressed_bytes": info["bytes"],
            "top_level_fields": dict(fields.most_common(40)),
            "dates": {"earliest": _iso(lo), "latest": _iso(hi)} if lo else None,
        })
    (review / "profile.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"profiled {len(out['collections'])} collections")


# --------------------------------------------------------------------------- scan

NOREPLY = re.compile(r"(@users\.noreply\.github\.com|^noreply@anthropic\.com)$", re.I)
SCAN = {
    "connection string with credentials": re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@\"]+:[^/\s@\"]+@"),
    "known token prefix": re.compile(
        r"\b(ghp_|gho_|ghs_|github_pat_|sk-ant-|sk-|sk_live_|AKIA|ASIA|xox[abpr]-|hf_|glpat-|AIza)[A-Za-z0-9_\-]{12,}"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "JWT": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    "tailnet name": re.compile(r"\btail[0-9a-f]{4,}\.ts\.net\b"),
    "IPv4 address": re.compile(r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b"),
    "e-mail address": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
}
SECRET_KEYS = re.compile(r"(^|_)(password|passwd|secret|token|api_?key|private_?key|credentials?|cookie)$", re.I)
# Version strings like 1.2.3.4 and 0.0.0.0-style defaults are not addresses worth flagging.
IP_ALLOW = re.compile(r"^(0\.0\.0\.0|127\.0\.0\.1|255\.255\.255\.\d+)$")


def _walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v, path + "[]")
    else:
        yield path, obj


def cmd_scan(a) -> None:
    review = pathlib.Path(a.review)
    findings = []
    for f in sorted((review / "changed").glob("*.jsonl.gz")):
        for line in read_jsonl(f):
            doc = json.loads(line)
            key = doc_key(line)
            for path, val in _walk(doc):
                leaf = path.split(".")[-1].rstrip("[]")
                if SECRET_KEYS.search(leaf) and val not in (None, "", False, True) and not isinstance(val, (int, float)):
                    findings.append({"file": f.name, "_id": key, "field": path, "kind": "field named like a secret"})
                if not isinstance(val, str):
                    continue
                for kind, rx in SCAN.items():
                    for m in rx.finditer(val):
                        s = m.group(0)
                        if kind == "e-mail address" and NOREPLY.search(s):
                            continue
                        if kind == "IPv4 address" and IP_ALLOW.match(s):
                            continue
                        # The value itself is not recorded, only where it is.
                        findings.append({"file": f.name, "_id": key, "field": path, "kind": kind})
    (review / "scan.json").write_text(json.dumps(findings, indent=2) + "\n", encoding="utf-8")
    print(f"scan: {len(findings)} finding(s)")
    for x in findings[:50]:
        print(f"  {x['kind']}: {x['file']} _id={x['_id']} field={x['field']}")
    if a.github_output:
        with open(a.github_output, "a") as fh:
            fh.write(f"findings={len(findings)}\n")


# --------------------------------------------------------------------------- verify / restore

def _load(snapshot: pathlib.Path, uri: str, drop: bool) -> dict:
    from bson import json_util
    from pymongo import MongoClient

    m = load_manifest(snapshot)
    client = MongoClient(uri, serverSelectionTimeoutMS=30000)
    counts = {}
    for fname, meta in sorted(m["files"].items()):
        if sha256(snapshot / fname) != meta["sha256"]:
            die(f"{fname}: sha256 does not match the manifest")
        coll = client[meta["database"]][meta["collection"]]
        if drop:
            coll.drop()
        batch = []
        for line in read_jsonl(snapshot / fname):
            batch.append(json_util.loads(line))
            if len(batch) >= 1000:
                coll.insert_many(batch, ordered=False)
                batch = []
        if batch:
            coll.insert_many(batch, ordered=False)
        counts[fname] = (meta["documents"], coll.count_documents({}))
    return counts


def cmd_verify(a) -> None:
    counts = _load(pathlib.Path(a.snapshot), a.uri, drop=True)
    bad = {f: c for f, c in counts.items() if c[0] != c[1]}
    for f, (want, got) in sorted(counts.items()):
        print(f"  {f}: manifest {want}, restored {got}{'' if want == got else '  <-- MISMATCH'}")
    if bad:
        die(f"{len(bad)} collection(s) did not restore to the manifest count")
    print(f"restore check ok: {len(counts)} collections")


def cmd_restore(a) -> None:
    import requests

    base = (os.environ.get("ZENODO_BASE_URL") or "https://zenodo.org/api").rstrip("/")
    if a.version_doi:
        rec = a.version_doi.rsplit(".", 1)[-1]
    else:
        if not a.concept:
            die("give --concept <concept record id> or --version-doi")
        rec = requests.get(f"{base}/records/{a.concept}/versions/latest", timeout=60).json()["id"]
    r = requests.get(f"{base}/records/{rec}", timeout=60)
    r.raise_for_status()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    entries = r.json()["files"]
    entries = entries.get("entries", {}).values() if isinstance(entries, dict) else entries
    for f in entries:
        name = f["key"]
        url = f["links"].get("content") or f["links"]["self"]
        with requests.get(url, stream=True, timeout=600) as d, open(out / name, "wb") as fh:
            d.raise_for_status()
            for chunk in d.iter_content(1 << 20):
                fh.write(chunk)
    print(f"downloaded record {rec} to {out}")
    if a.uri:
        counts = _load(out, a.uri, drop=a.drop)
        print(f"loaded {len(counts)} collections into the target")


# --------------------------------------------------------------------------- publish

GITHUB = "https://github.com/vertical-cloud-lab/byu-vcl"
DEFAULT_OVERVIEW = (
    "<p>Weekly full snapshots of the MongoDB databases of the Vertical Cloud Lab at Brigham Young "
    "University: lab supplies, the atomizer inventory, sensor readings, and the powder doser's runs "
    "and parts inventory. The list below gives every collection in this version.</p>")
ALLOWED_TAGS = {"p", "br", "strong", "em", "code", "ul", "ol", "li", "a", "h3", "h4"}
ALLOWED_LINKS = re.compile(r"^https://(github\.com/vertical-cloud-lab/|(sandbox\.)?zenodo\.org/|doi\.org/)")
CHANGELOG_SHOWN = 26


class _Sanitizer(html.parser.HTMLParser):
    """Keeps a small set of tags, and links only to the lab's GitHub, Zenodo and doi.org."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.text, self.skip, self.open_a = [], [], 0, []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        elif tag == "a":
            href = dict(attrs).get("href") or ""
            self.text.append(href)
            ok = bool(ALLOWED_LINKS.match(href)) and '"' not in href
            self.open_a.append(ok)
            if ok:
                self.out.append(f'<a href="{html.escape(href)}">')
        elif tag in ALLOWED_TAGS:
            self.out.append(f"<{tag}>")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        elif tag == "a":
            if self.open_a and self.open_a.pop():
                self.out.append("</a>")
        elif tag in ALLOWED_TAGS and tag != "br":
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(html.escape(data, quote=False))
            self.text.append(data)


def _flags(text: str) -> list[str]:
    """What the scan patterns find in text the session wrote (kinds only, never values)."""
    kinds = []
    for kind, rx in SCAN.items():
        for m in rx.finditer(text):
            s = m.group(0)
            if (kind == "e-mail address" and NOREPLY.search(s)) or (kind == "IPv4 address" and IP_ALLOW.match(s)):
                continue
            kinds.append(kind)
    return kinds


def clean_overview(raw) -> str | None:
    if not isinstance(raw, str) or not raw.strip() or len(raw) > 20000:
        return None
    s = _Sanitizer()
    s.feed(raw)
    s.close()
    flagged = _flags(" ".join(s.text))
    if flagged:
        print(f"the session's overview tripped the scan ({', '.join(sorted(set(flagged)))}); using the default")
        return None
    return "".join(s.out).strip() or None


def clean_entry(raw) -> str | None:
    if not isinstance(raw, str):
        return None
    s = " ".join(raw.split())
    if s and _flags(s):
        print("the session's changelog entry tripped the scan; using the counts instead")
        return None
    return s if s and len(s) <= 600 else None


def _counts_entry(summary_md: str) -> str:
    new = mod = rem = 0
    for row in summary_md.splitlines():
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[0].startswith("`"):
            try:
                new, mod, rem = new + int(cells[1]), mod + int(cells[2]), rem + int(cells[3])
            except ValueError:
                pass
    if not (new or mod or rem):
        return "No documents changed since the previous version."
    return f"{new:,} documents added, {mod:,} modified and {rem:,} removed since the previous version."


def build_changelog(prev: pathlib.Path | None, version: str, entry: str) -> list[dict]:
    log = []
    if prev and (prev / "CHANGELOG.json").exists():
        try:
            log = [e for e in json.loads((prev / "CHANGELOG.json").read_text(encoding="utf-8"))
                   if isinstance(e, dict) and isinstance(e.get("version"), str) and isinstance(e.get("text"), str)]
        except ValueError:
            log = []
    elif prev and (prev / "zenodo.json").exists():
        # The previous version predates the changelog: start the changelog with it.
        info = json.loads((prev / "zenodo.json").read_text(encoding="utf-8"))
        pm = load_manifest(prev)
        n = sum(f["documents"] for f in pm["files"].values())
        if info.get("version"):
            log = [{"version": info["version"],
                    "text": f"First version: {len(pm['files'])} collections, {n:,} documents."}]
    return [{"version": version, "text": entry}] + log


def build_description(m: dict, overview: str, log: list[dict], run_url: str) -> str:
    total = sum(f["documents"] for f in m["files"].values())
    rows = "".join(
        f"<li><code>{html.escape(f['source'])}</code> / <code>{html.escape(f['database'])}</code> / "
        f"<code>{html.escape(f['collection'])}</code>: {f['documents']:,} document{'' if f['documents'] == 1 else 's'}</li>"
        for _, f in sorted(m["files"].items()))
    parts = [
        overview,
        f"<h3>In this version</h3><p>{len(m['files'])} collections, {total:,} documents, taken "
        f"{html.escape(str(m.get('taken_at')))}, each listed as source cluster / database / collection:</p>"
        f"<ul>{rows}</ul>",
        "<h3>Files and restoring</h3><p>Each collection is one gzipped JSON-lines file named "
        "<code>source__database__collection.jsonl.gz</code>, in MongoDB canonical Extended JSON sorted by "
        "<code>_id</code>. <code>manifest.json</code> gives every file's document count and the sha256 of its "
        "uncompressed content. <code>CHANGES.md</code> counts the documents added, modified and removed since "
        "the previous version, and <code>CHANGELOG.json</code> holds the full changelog. Every version is a "
        "complete snapshot, so the newest one alone restores everything. To load one into MongoDB, use "
        f"<code>mongodb-backup/backup.py restore</code> in <a href=\"{GITHUB}\">vertical-cloud-lab/byu-vcl</a>.</p>",
        "<h3>Changelog</h3><ul>" + "".join(
            f"<li><strong>{html.escape(e['version'])}</strong>: {html.escape(e['text'])}</li>"
            for e in log[:CHANGELOG_SHOWN]) + "</ul>"
        + ("<p>Older entries are in <code>CHANGELOG.json</code>.</p>" if len(log) > CHANGELOG_SHOWN else ""),
    ]
    if run_url:
        parts.append(f"<p>Made by <a href=\"{html.escape(run_url)}\">this workflow run</a>.</p>")
    return "".join(parts)


def next_version(prev: pathlib.Path | None, today: str) -> str:
    """Today's date, or today.N when a version was already published today."""
    if not (prev and (prev / "zenodo.json").exists()):
        return today
    pv = str(json.loads((prev / "zenodo.json").read_text(encoding="utf-8")).get("version") or "")
    if pv == today:
        return f"{today}.2"
    if pv.startswith(today + ".") and pv[len(today) + 1:].isdigit():
        return f"{today}.{int(pv[len(today) + 1:]) + 1}"
    return today


def request_communities(call, record_id, slugs) -> None:
    """Ask each community to include the published record (one request covers all its versions).

    Runs after publishing, through the records API, so it can only warn: a missing community (the
    sandbox has none of ours), an existing membership or a pending request never undoes a publish.
    The uploading account is a curator of its community, so it then accepts its own request; where
    it isn't (403), the request waits for the community owner in the community's Requests tab.
    """
    for slug in slugs:
        r = call("POST", f"/records/{record_id}/communities", json={"communities": [{"id": slug}]},
                 ok=(200, 201, 400, 403, 404, 409, 422))
        body = r.text[:200].replace("\n", " ")
        if r.status_code not in (200, 201):
            print(f"community {slug}: not requested (HTTP {r.status_code}: {body})")
            continue
        out = r.json() or {}
        errs = out.get("errors") or []
        if errs:
            print(f"community {slug}: not requested ({str(errs)[:160]})")
            continue
        for p in out.get("processed") or []:
            req = p.get("request") or {}
            rid = p.get("request_id") or req.get("id")
            if not rid or req.get("status", "submitted") != "submitted":
                print(f"community {slug}: requested ({req.get('status') or 'no request id'})")
                continue
            a = call("POST", f"/requests/{rid}/actions/accept", json={}, ok=(200, 201, 400, 403, 404, 409))
            print(f"community {slug}: " + ("requested and accepted" if a.status_code in (200, 201) else
                                           f"requested; waiting for the owner (accept: HTTP {a.status_code})"))


def cmd_publish(a) -> None:
    snap = pathlib.Path(a.snapshot)
    m = load_manifest(snap)
    names = ["manifest.json"] + sorted(m["files"])
    extra = [pathlib.Path(p) for p in a.attach or []]
    call = None if a.no_upload else zenodo()[1]
    today = dt.date.today().isoformat()
    prev = pathlib.Path(a.previous) if a.previous else None
    version = next_version(prev, today)

    # The review session writes the overview and this version's changelog entry; everything
    # factual (collection list, counts, format) is generated here, and the session's text is
    # filtered and scanned before it goes anywhere.
    written = {}
    if a.description_json and pathlib.Path(a.description_json).exists():
        try:
            written = json.loads(pathlib.Path(a.description_json).read_text(encoding="utf-8"))
        except ValueError:
            print("the session's description.json is not valid JSON; using the defaults")
        if not isinstance(written, dict):
            written = {}
    else:
        print("no description.json from the session; using the defaults")
    overview = clean_overview(written.get("overview_html")) or DEFAULT_OVERVIEW
    summary_md = pathlib.Path(a.summary).read_text(encoding="utf-8") if a.summary else ""
    entry = clean_entry(written.get("changelog_entry")) or _counts_entry(summary_md)
    log = build_changelog(prev, version, entry)
    changelog_path = snap.parent / "CHANGELOG.json"
    changelog_path.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
    extra.append(changelog_path)
    description = build_description(m, overview, log, a.run_url or "")
    if a.description_out:
        pathlib.Path(a.description_out).write_text(description, encoding="utf-8")
    metadata = {"metadata": {
        "title": TITLE, "upload_type": "dataset", "description": description,
        "creators": [{"name": "Vertical Cloud Lab, Brigham Young University"}],
        "access_right": "open", "license": "cc-by-4.0",
        "version": version, "publication_date": today,
        "keywords": ["MongoDB", "backup", "laboratory automation", "self-driving laboratory"],
        "related_identifiers": [{"identifier": GITHUB,
                                 "relation": "isSupplementTo", "resource_type": "software"}],
    }}
    if a.no_upload:
        print(f"--no-upload: version {version}, description {len(description)} characters")
        return

    dep = latest_deposition(call)
    # A draft left unpublished by an earlier flagged run is reused, not stacked.
    concept = dep.get("conceptrecid") if dep else None
    draft = open_draft(call, concept)
    if draft is not None:
        print(f"reusing the unpublished draft {draft['id']}")
    elif dep is None:
        draft = call("POST", "/deposit/depositions", json={}).json()
        print("creating the first version")
    else:
        nv = call("POST", f"/deposit/depositions/{dep['id']}/actions/newversion").json()
        draft = call("GET", nv["links"]["latest_draft"]).json()
    # A new version starts with the previous version's files; a full snapshot replaces them all.
    for f in call("GET", f"/deposit/depositions/{draft['id']}/files").json():
        call("DELETE", f"/deposit/depositions/{draft['id']}/files/{f['id']}")
    bucket = draft["links"]["bucket"]
    for name in names:
        with open(snap / name, "rb") as fh:
            call("PUT", f"{bucket}/{name}", data=fh)
    for p in extra:
        with open(p, "rb") as fh:
            call("PUT", f"{bucket}/{p.name}", data=fh)
    call("PUT", f"/deposit/depositions/{draft['id']}", json=metadata)
    html = draft["links"].get("html", "")
    result = {"draft_id": draft["id"], "html": html, "published": False}
    if a.publish:
        pub = call("POST", f"/deposit/depositions/{draft['id']}/actions/publish").json()
        result.update(published=True, doi=pub.get("doi"), conceptdoi=pub.get("conceptdoi"),
                      record_url=pub.get("links", {}).get("record_html") or pub.get("links", {}).get("html"))
        print(f"published version {version}: DOI {pub.get('doi')} (concept DOI {pub.get('conceptdoi')})")
        request_communities(call, pub.get("record_id") or pub["id"], os.environ.get("ZENODO_COMMUNITIES", "").split())
    else:
        print(f"left an UNPUBLISHED draft: {html}")
    if a.result:
        pathlib.Path(a.result).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- main

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("export"); s.add_argument("--out", required=True); s.set_defaults(f=cmd_export)
    s = sub.add_parser("fetch"); s.add_argument("--out", required=True); s.set_defaults(f=cmd_fetch)
    s = sub.add_parser("diff")
    s.add_argument("--cur", required=True); s.add_argument("--prev", required=True)
    s.add_argument("--review", required=True); s.add_argument("--github-output")
    s.add_argument("--force", action="store_true", help="report a change even if there is none")
    s.set_defaults(f=cmd_diff)
    s = sub.add_parser("profile"); s.add_argument("--snapshot", required=True)
    s.add_argument("--review", required=True); s.set_defaults(f=cmd_profile)
    s = sub.add_parser("scan"); s.add_argument("--review", required=True); s.add_argument("--github-output")
    s.set_defaults(f=cmd_scan)
    s = sub.add_parser("verify"); s.add_argument("--snapshot", required=True)
    s.add_argument("--uri", default="mongodb://localhost:27017"); s.set_defaults(f=cmd_verify)
    s = sub.add_parser("publish"); s.add_argument("--snapshot", required=True)
    s.add_argument("--attach", nargs="*", help="extra files for the version, e.g. CHANGES.md")
    s.add_argument("--publish", action="store_true", help="publish; without it, leave a draft")
    s.add_argument("--previous", help="previous/ from diff: the last version's CHANGELOG.json, manifest, info")
    s.add_argument("--description-json", help="the review session's description.json")
    s.add_argument("--summary", help="summary.md from diff, for the fallback changelog entry")
    s.add_argument("--description-out", help="also write the description HTML here")
    s.add_argument("--no-upload", action="store_true", help="build the description only (for testing)")
    s.add_argument("--run-url"); s.add_argument("--result"); s.set_defaults(f=cmd_publish)
    s = sub.add_parser("restore", help="download a published version, optionally load it into --uri")
    s.add_argument("--concept", help="concept record id (newest version)")
    s.add_argument("--version-doi", help="a specific version's DOI, e.g. 10.5281/zenodo.123")
    s.add_argument("--out", required=True); s.add_argument("--uri")
    s.add_argument("--drop", action="store_true", help="drop each collection before loading it")
    s.set_defaults(f=cmd_restore)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
