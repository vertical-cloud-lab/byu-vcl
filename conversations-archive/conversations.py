"""Archive the GitHub conversations of public project repos on Zenodo, one record per repo.

GitHub releases (and so the Zenodo release records) hold code only. This keeps the discussion around it:
issue and pull request titles and bodies, issue comments, review comments, reviews, timeline events
(labels, renames, closes, cross-references) and the full edit history of every edited body, which matters
for the @claude progress comments that sessions rewrite as they work.

Each run is incremental. A repo's record holds state.json with one cursor per kind; the next run asks the
API only for items updated since then (`since` on issues, issue comments and review comments; events are
read newest first until the cursor). Every changed item is stored again as a new snapshot line, so earlier
text is kept even after an edit or a later deletion. Edit histories come from GraphQL `userContentEdits`.

Records go into conversations-<year>.jsonl.gz (year of capture; each run appends a gzip member) and are
redacted first with the transcript archive's patterns and gitleaks, because a Zenodo version can't be
deleted. Runs stop collecting before the job's time limit and resume from the cursors next time, so the
first backfill can take more than one run. A repo with nothing new gets no new version.

Usage (see .github/workflows/conversations-archive.yml):
  conversations.py run --repos conversations-archive/repos.txt [--only owner/repo ...] [--out DIR] [--publish]
Env: GH_TOKEN; ZENODO_BASE_URL plus ZENODO_TOKEN_<ACCOUNT> (VCL, AURORA) for each account in repos.txt;
DEADLINE_MINUTES (collection budget, default 280).
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import importlib.util
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

import requests

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("transcripts", HERE.parent / "transcripts-archive" / "transcripts.py")
tr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tr)

API = "https://api.github.com"
START = time.time()
DEADLINE = START + 60 * float(os.environ.get("DEADLINE_MINUTES", "280"))
NOW = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
KINDS = ("issues", "issue_comments", "review_comments", "events")
# Version numbers (pip pins, 4-5 part versions) look like IP addresses to the patterns; keep them.
VERSIONS = re.compile(r"(?<=[=<>~!]=)v?\d+(?:\.\d+)+|(?<![\d.])\d+(?:\.\d+){4,}(?![\d.])|\bv\d+(?:\.\d+){3}\b")


class OutOfTime(Exception):
    pass


def die(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


# --------------------------------------------------------------------------- GitHub

GH = requests.Session()
GH.headers.update({"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
                   "Authorization": f"Bearer {os.environ.get('GH_TOKEN', '')}"})


def _wait(r) -> None:
    """Sleep through a rate limit if the reset comes before the deadline; otherwise stop collecting."""
    reset = float(r.headers.get("x-ratelimit-reset") or 0)
    wait = float(r.headers.get("retry-after") or 0) or max(reset - time.time(), 0) + 5 or 60
    if time.time() + wait > DEADLINE:
        raise OutOfTime()
    print(f"  rate limit: waiting {wait / 60:.0f} min")
    time.sleep(wait)


def gh(method: str, url: str, **kw):
    for attempt in range(6):
        if time.time() > DEADLINE:
            raise OutOfTime()
        try:
            r = GH.request(method, url if url.startswith("http") else API + url, timeout=180, **kw)
        except requests.RequestException:
            time.sleep(10 * (attempt + 1))
            continue
        limited = r.status_code == 429 or (r.status_code == 403 and (
            r.headers.get("x-ratelimit-remaining") == "0" or "rate limit" in r.text.lower()))
        if limited:
            _wait(r)
            continue
        if r.status_code >= 500:
            time.sleep(10 * (attempt + 1))
            continue
        r.raise_for_status()
        if r.headers.get("x-ratelimit-remaining", "99") in {str(i) for i in range(5)}:
            _wait(r)
        return r
    die(f"GitHub {method} {url} kept failing ({r.status_code})")


def pages(path: str, params: dict):
    url, params = path, dict(params, per_page=100)
    while url:
        r = gh("GET", url, params=params)
        yield from r.json()
        url, params = r.links.get("next", {}).get("url"), None


EDITS_Q = """query($ids:[ID!]!, $n:Int!){ nodes(ids:$ids){ id ... on Comment { lastEditedAt
  userContentEdits(first:$n){ pageInfo{hasNextPage endCursor}
    nodes{ editedAt createdAt editor{login} deletedAt deletedBy{login} diff } } } } }"""
EDITS_MORE = """query($id:ID!, $after:String){ node(id:$id){ ... on Comment {
  userContentEdits(first:50, after:$after){ pageInfo{hasNextPage endCursor}
    nodes{ editedAt createdAt editor{login} deletedAt deletedBy{login} diff } } } } }"""


def graphql(query: str, variables: dict) -> dict:
    r = gh("POST", "/graphql", json={"query": query, "variables": variables})
    out = r.json()
    if out.get("errors") and not out.get("data"):
        raise RuntimeError(str(out["errors"])[:300])
    return out.get("data") or {}


def edit_history(node_ids: list[str]) -> dict[str, list[dict]]:
    """{node_id: [edit, ...]} for nodes that have edits. Batches of 5, smaller when GitHub times out."""
    out: dict[str, list[dict]] = {}

    def batch(ids, n):
        data = graphql(EDITS_Q, {"ids": ids, "n": n})
        for node in data.get("nodes") or []:
            if not node or not node.get("userContentEdits"):
                continue
            ue = node["userContentEdits"]
            edits = list(ue["nodes"])
            info = ue["pageInfo"]
            while info["hasNextPage"]:
                more = graphql(EDITS_MORE, {"id": node["id"], "after": info["endCursor"]})["node"]["userContentEdits"]
                edits += more["nodes"]
                info = more["pageInfo"]
            if edits:
                out[node["id"]] = edits

    for i in range(0, len(node_ids), 5):
        ids = node_ids[i:i + 5]
        try:
            batch(ids, 50)
        except RuntimeError:
            for one in ids:                      # one big history timed out the batch; go one by one
                try:
                    batch([one], 20)
                except RuntimeError as e:
                    print(f"  edit history of {one} not readable: {str(e)[:120]}")
    return out


# --------------------------------------------------------------------------- records

def _login(u):
    return (u or {}).get("login")


def _num(url: str | None):
    m = re.search(r"/(?:issues|pulls)/(\d+)", url or "")
    return int(m.group(1)) if m else None


def rec_issue(i: dict) -> dict:
    pr = i.get("pull_request") or {}
    return {"kind": "pull_request" if pr else "issue", "number": i["number"], "id": i["id"], "node_id": i["node_id"],
            "title": i.get("title"), "body": i.get("body"), "state": i.get("state"), "state_reason": i.get("state_reason"),
            "user": _login(i.get("user")), "author_association": i.get("author_association"),
            "labels": [x.get("name") for x in i.get("labels") or []],
            "assignees": [_login(x) for x in i.get("assignees") or []],
            "milestone": (i.get("milestone") or {}).get("title"), "locked": i.get("locked"),
            "created_at": i.get("created_at"), "updated_at": i.get("updated_at"), "closed_at": i.get("closed_at"),
            "merged_at": pr.get("merged_at"), "draft": i.get("draft"), "comments": i.get("comments"),
            "via_app": (i.get("performed_via_github_app") or {}).get("slug"), "url": i.get("html_url")}


def rec_comment(c: dict) -> dict:
    return {"kind": "issue_comment", "number": _num(c.get("issue_url")), "id": c["id"], "node_id": c["node_id"],
            "body": c.get("body"), "user": _login(c.get("user")), "author_association": c.get("author_association"),
            "created_at": c.get("created_at"), "updated_at": c.get("updated_at"),
            "via_app": (c.get("performed_via_github_app") or {}).get("slug"), "url": c.get("html_url")}


def rec_review_comment(c: dict) -> dict:
    return {"kind": "review_comment", "number": _num(c.get("pull_request_url")), "id": c["id"], "node_id": c["node_id"],
            "review_id": c.get("pull_request_review_id"), "in_reply_to": c.get("in_reply_to_id"),
            "path": c.get("path"), "line": c.get("line"), "original_line": c.get("original_line"),
            "side": c.get("side"), "commit": c.get("commit_id"), "diff_hunk": c.get("diff_hunk"),
            "body": c.get("body"), "user": _login(c.get("user")), "author_association": c.get("author_association"),
            "created_at": c.get("created_at"), "updated_at": c.get("updated_at"), "url": c.get("html_url")}


def rec_review(v: dict, number: int) -> dict:
    return {"kind": "review", "number": number, "id": v["id"], "node_id": v["node_id"], "state": v.get("state"),
            "body": v.get("body"), "user": _login(v.get("user")), "author_association": v.get("author_association"),
            "commit": v.get("commit_id"), "submitted_at": v.get("submitted_at"), "url": v.get("html_url")}


def rec_event(e: dict) -> dict:
    keep = {"kind": "event", "number": (e.get("issue") or {}).get("number"), "id": e["id"], "event": e.get("event"),
            "actor": _login(e.get("actor")), "created_at": e.get("created_at"), "commit": e.get("commit_id")}
    for k in ("label", "milestone", "rename", "assignee", "requested_reviewer", "lock_reason", "state_reason"):
        v = e.get(k)
        if v:
            keep[k] = _login(v) if k in ("assignee", "requested_reviewer") else (v.get("name") or v.get("title") or v) \
                if isinstance(v, dict) and k != "rename" else v
    if e.get("requested_team"):
        keep["requested_team"] = e["requested_team"].get("slug")
    return keep


def redact(s, counts: dict):
    if not isinstance(s, str) or not s:
        return s
    keep = []

    def hold(m):
        keep.append(m.group(0))
        return f"{len(keep) - 1}"
    s = tr.redact_text(VERSIONS.sub(hold, s), counts)
    return re.sub("(\\d+)", lambda m: keep[int(m.group(1))], s)


TEXT_FIELDS = ("title", "body", "diff_hunk", "text")


# --------------------------------------------------------------------------- collect

def collect(repo: str, cursors: dict) -> tuple[list[dict], dict, bool]:
    """New records for one repo, the cursors to store with them, and whether it finished.

    Out of time, it keeps what it has: the cursors only move past items already recorded, and the pull
    requests whose reviews and the items whose edit histories weren't read yet go into the state as
    pending, first in line next run. Events are read last and all or nothing (newest first, no `before`).
    """
    recs, new = [], dict(cursors)
    pending_prs = list(cursors.get("pending_prs") or [])
    pending_edits = {k: v for k, v in (cursors.get("pending_edits") or [])}   # node_id -> since bound
    seen = set(cursors.get("reviews_seen") or [])

    def add(r, since):
        r["repo"], r["captured"] = repo, NOW
        recs.append(r)
        edited = r["kind"] == "review" or (r.get("updated_at") or "") > (r.get("created_at") or "")
        if r.get("node_id") and edited:
            pending_edits.setdefault(r["node_id"], since)

    def mark(kind, item):
        """Move the cursor to this item; remember every id at the cursor time to skip it next run."""
        if new.get(kind) != item["updated_at"]:
            new[kind], new[kind + "@"] = item["updated_at"], []
        new[kind + "@"] = new.get(kind + "@", []) + [item["id"]]

    def save():
        new["pending_prs"] = pending_prs
        new["pending_edits"] = sorted(pending_edits.items())
        new["reviews_seen"] = sorted(seen)

    try:
        since = cursors.get("issues")
        params = {"state": "all", "sort": "updated", "direction": "asc", **({"since": since} if since else {})}
        at = set(cursors.get("issues@") or [])
        for i in pages(f"/repos/{repo}/issues", params):
            if i["updated_at"] == since and i["id"] in at:
                continue                      # `since` is inclusive: already recorded last run
            add(rec_issue(i), since)
            if i.get("pull_request") and i["number"] not in pending_prs:
                pending_prs.append(i["number"])
            mark("issues", i)

        while pending_prs:
            n = pending_prs[0]
            got = [v for v in pages(f"/repos/{repo}/pulls/{n}/reviews", {}) if v["id"] not in seen]
            for v in got:
                add(rec_review(v, n), None)
                seen.add(v["id"])
            pending_prs.pop(0)

        for kind, path, conv in (("issue_comments", "issues/comments", rec_comment),
                                 ("review_comments", "pulls/comments", rec_review_comment)):
            since = cursors.get(kind)
            params = {"sort": "updated", "direction": "asc", **({"since": since} if since else {})}
            at = set(cursors.get(kind + "@") or [])
            for c in pages(f"/repos/{repo}/{path}", params):
                if c["updated_at"] == since and c["id"] in at:
                    continue
                add(conv(c), since)
                mark(kind, c)

        todo = list(pending_edits)
        for k in range(0, len(todo), 25):
            chunk = todo[k:k + 25]
            for nid, edits in edit_history(chunk).items():
                bound = pending_edits[nid]
                for ed in edits:
                    when = ed.get("editedAt") or ed.get("createdAt")
                    if bound and when and when < bound:
                        continue
                    recs.append({"kind": "edit", "repo": repo, "captured": NOW, "node_id": nid,
                                 "edited_at": ed.get("editedAt"), "created_at": ed.get("createdAt"),
                                 "editor": _login(ed.get("editor")), "deleted_at": ed.get("deletedAt"),
                                 "deleted_by": _login(ed.get("deletedBy")), "text": ed.get("diff")})
            for nid in chunk:
                pending_edits.pop(nid, None)

        since, newest, events = cursors.get("events"), None, []
        for e in pages(f"/repos/{repo}/issues/events", {}):
            if since and e["created_at"] <= since:
                break
            newest = newest or e["created_at"]
            events.append(rec_event(e))
        for r in events:
            add(r, since)
        if newest:
            new["events"] = newest
    except OutOfTime:
        save()
        print(f"  {repo}: out of time; the next run resumes from the cursors")
        return recs, new, False
    save()
    return recs, new, True


# --------------------------------------------------------------------------- redaction pass

def scrub(recs: list[dict], tmp: pathlib.Path, name: str) -> tuple[list[dict] | None, dict]:
    counts: dict = {}
    for r in recs:
        for f in TEXT_FIELDS:
            if f in r:
                r[f] = redact(r[f], counts)
    p = tmp / name
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    if shutil.which("gitleaks"):
        rep = tmp / "gitleaks.json"
        subprocess.run(["gitleaks", "dir", str(p), "--report-format", "json", "--report-path", str(rep),
                        "--exit-code", "0", "--no-banner", "--log-level", "error"], check=True)
        found = tr._apply_gitleaks(tmp, str(rep))
        rep.unlink(missing_ok=True)
        for k, v in found.get(name, {}).items():
            counts[k] = counts.get(k, 0) + v
        if not p.exists():
            return None, counts
        recs = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    else:
        print("  note: gitleaks not installed; pattern redaction only")
    p.unlink(missing_ok=True)
    return recs, counts


# --------------------------------------------------------------------------- Zenodo

DESCRIPTION = """<p>The GitHub conversations of <a href="https://github.com/{repo}">{repo}</a>: issue and pull request
titles and bodies, issue comments, review comments, reviews, timeline events (labels, renames, closes,
cross-references, merges), and the full edit history of every edited title or body. Many comments are written by
Claude Code sessions run from the repository's <code>@claude</code> workflows, which rewrite one progress comment as they
work; the edit history keeps each revision. The code itself is archived by the repository's release records.</p>
<p><strong>How it is collected.</strong> Weekly and incremental: each version adds what changed since the previous one,
as new snapshot lines, so a comment edited or deleted later keeps its earlier text here. Reactions, attachments
(images are linked, not copied) and discussions are not included. A comment created and deleted between two runs is
missed. Review bodies' edit histories are recorded when the review is first collected.</p>
<p><strong>Redaction.</strong> Before upload, credentials, tokens, keys, e-mail addresses, IP addresses, phone numbers,
private network names and share links are replaced with <code>[REDACTED kind]</code> by pattern and by gitleaks. The text is
otherwise as it appears on GitHub. If you find something that should not be here, contact us and the version will be
corrected.</p>
<h3>Files</h3>
<ul><li><code>conversations-YEAR.jsonl.gz</code>: JSON Lines, one record per line, by year of collection. Each record has
<code>kind</code> (issue, pull_request, issue_comment, review_comment, review, event, edit), <code>repo</code>,
<code>number</code>, <code>captured</code> (collection time) and GitHub's own fields (<code>id</code>, <code>node_id</code>,
<code>user</code>, <code>body</code>, timestamps, <code>url</code>). <code>edit</code> records give a body's full text at each
revision (<code>text</code>, <code>edited_at</code>, <code>editor</code>) and point to it by <code>node_id</code>. Each weekly run
appends one gzip member, so the file reads as one stream with standard tools.</li>
<li><code>state.json</code>: where the next run resumes, and counts per version.</li></ul>
<p>Every version carries all earlier data, so the newest version is complete. Made by
<a href="https://github.com/vertical-cloud-lab/byu-vcl/tree/main/conversations-archive">this workflow</a>.</p>"""


class Zenodo:
    def __init__(self, base: str, token: str):
        self.base = base.rstrip("/")
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"

    def call(self, method, url, ok=(200, 201, 202, 204), **kw):
        r = None
        for attempt in range(6):
            try:
                r = self.s.request(method, url if url.startswith("http") else self.base + url, timeout=900, **kw)
            except requests.RequestException:
                r = None
            if r is not None and r.status_code in ok:
                return r
            if r is not None and r.status_code < 500:
                break
            time.sleep(30 * (attempt + 1))
        code = r.status_code if r is not None else "no response"
        body = re.sub(r"<[^>]+>|\s+", " ", r.text[:300]).strip() if r is not None else ""
        raise RuntimeError(f"Zenodo {method} {url.split('?')[0].replace(self.base, '')} -> {code}: {body}")

    def mine(self, title):
        r = self.call("GET", "/deposit/depositions", params={"q": f'title:"{title}"', "size": 100, "sort": "mostrecent",
                                                             "all_versions": "true"})
        return [d for d in r.json() if d.get("title") == title]


def title_of(repo: str) -> str:
    return f"{repo}: GitHub issue and pull request conversations"


def fetch_state(z: Zenodo, repo: str) -> tuple[dict, dict | None]:
    pub = [d for d in z.mine(title_of(repo)) if d.get("submitted")]
    if not pub:
        return {}, None
    dep = max(pub, key=lambda d: d["id"])
    for f in z.call("GET", f"/deposit/depositions/{dep['id']}/files").json():
        if f["filename"] == "state.json":
            return json.loads(z.call("GET", f["links"]["download"]).content), dep
    return {}, dep


def publish(z: Zenodo, repo: str, cfg: dict, prev: dict | None, payload: bytes, state: dict, do_publish: bool) -> None:
    title = title_of(repo)
    year = NOW[:4]
    fname = f"conversations-{year}.jsonl.gz"
    draft = next((d for d in z.mine(title) if not d.get("submitted")), None)
    old = b""
    if prev is not None:
        for f in z.call("GET", f"/deposit/depositions/{prev['id']}/files").json():
            if f["filename"] == fname:
                old = z.call("GET", f["links"]["download"]).content
        if draft is None:
            nv = z.call("POST", f"/deposit/depositions/{prev['id']}/actions/newversion").json()
            draft = z.call("GET", nv["links"]["latest_draft"]).json()
    elif draft is None:
        draft = z.call("POST", "/deposit/depositions", json={}).json()
    keep = set()
    if prev is not None:
        keep = {f["filename"] for f in z.call("GET", f"/deposit/depositions/{prev['id']}/files").json()}
    keep -= {fname, "state.json"}
    for f in z.call("GET", f"/deposit/depositions/{draft['id']}/files").json():
        if f["filename"] not in keep:
            z.call("DELETE", f"/deposit/depositions/{draft['id']}/files/{f['id']}")
    bucket = draft["links"]["bucket"]
    z.call("PUT", f"{bucket}/{fname}", data=old + payload)
    z.call("PUT", f"{bucket}/state.json", data=json.dumps(state, indent=1).encode())
    total = state.get("total", {})
    meta = {"metadata": {
        "title": title, "upload_type": "dataset",
        "description": DESCRIPTION.format(repo=repo)
        + f"<p>This version: {sum(total.values()):,} records in total "
          f"({', '.join(f'{v:,} {k}' for k, v in sorted(total.items()))}), collected up to {NOW[:10]}.</p>",
        "creators": [{"name": cfg["creator"]}],
        "access_right": "open", "license": "cc-by-4.0", "version": NOW[:10], "publication_date": NOW[:10],
        "keywords": ["GitHub", "issues", "pull requests", "Claude Code", "AI agents", "laboratory automation"],
        "related_identifiers": [{"identifier": f"https://github.com/{repo}", "relation": "isSupplementTo",
                                 "resource_type": "software", "scheme": "url"}],
    }}
    z.call("PUT", f"/deposit/depositions/{draft['id']}", json=meta)
    if not do_publish:
        print(f"  left an UNPUBLISHED draft: {draft['links'].get('html')}")
        return
    pub = z.call("POST", f"/deposit/depositions/{draft['id']}/actions/publish").json()
    print(f"  published {pub.get('doi')} (concept {pub.get('conceptdoi')})")
    tr.request_communities(z.call, pub.get("record_id") or pub["id"], cfg["communities"])


# --------------------------------------------------------------------------- main

def read_repos(path: str) -> dict:
    out = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        parts = [x.strip() for x in line.split("|")]
        repo, account, comms, creator = (parts + ["", "", ""])[:4]
        out[repo] = {"account": account or "vcl", "communities": comms.split(), "creator": creator or repo}
    return out


def cmd_run(a) -> None:
    repos = read_repos(a.repos)
    if a.only:
        unknown = set(a.only) - set(repos)
        if unknown:
            die(f"not in {a.repos}: {' '.join(sorted(unknown))}")
        repos = {r: repos[r] for r in a.only}
    base = os.environ.get("ZENODO_BASE_URL", "")
    out = pathlib.Path(a.out) if a.out else None
    report, failed = [], []
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        for repo, cfg in repos.items():
            if time.time() > DEADLINE:
                report.append(f"| {repo} | skipped (out of time) | | |")
                continue
            print(f"{repo}")
            z = None
            if a.publish is not None:
                token = os.environ.get(f"ZENODO_TOKEN_{cfg['account'].upper()}", "")
                if not base.endswith("/api") or not token:
                    die(f"ZENODO_BASE_URL and ZENODO_TOKEN_{cfg['account'].upper()} must be set")
                z = Zenodo(base, token)
                try:
                    state, prev = fetch_state(z, repo)
                except RuntimeError as e:
                    print(f"  {e}")
                    failed.append(repo)
                    report.append(f"| {repo} | | | FAILED to read its Zenodo record |")
                    continue
            else:
                f = out / repo.replace("/", "__") / "state.json" if out else None
                state, prev = (json.loads(f.read_text()) if f and f.exists() else {}), None
            recs, cursors, done = collect(repo, state.get("cursors", {}))
            if not recs:
                report.append(f"| {repo} | nothing new | | {'done' if done else 'partial'} |")
                continue
            recs, counts = scrub(recs, tmp, repo.replace("/", "__") + ".jsonl")
            if recs is None:
                report.append(f"| {repo} | held: a gitleaks redaction broke the JSON; cursors not advanced | | |")
                continue
            by_kind: dict = {}
            for r in recs:
                by_kind[r["kind"]] = by_kind.get(r["kind"], 0) + 1
            total = dict(state.get("total", {}))
            for k, v in by_kind.items():
                total[k] = total.get(k, 0) + v
            new_state = {"repo": repo, "updated": NOW, "complete": done, "cursors": cursors, "total": total,
                         "versions": (state.get("versions") or []) + [{"captured": NOW, "added": by_kind,
                                                                       "redacted": counts}]}
            payload = gzip.compress("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs).encode(), mtime=0)
            red = sum(counts.values())
            print(f"  {len(recs)} records ({', '.join(f'{v} {k}' for k, v in sorted(by_kind.items()))}); "
                  f"{red} redactions ({', '.join(f'{v} {k}' for k, v in sorted(counts.items()))})")
            if out:
                d = out / repo.replace("/", "__")
                d.mkdir(parents=True, exist_ok=True)
                (d / f"conversations-{NOW[:10]}.jsonl.gz").write_bytes(payload)
                (d / "state.json").write_text(json.dumps(new_state, indent=1))
            if z is not None:
                try:
                    publish(z, repo, cfg, prev, payload, new_state, a.publish)
                except RuntimeError as e:
                    print(f"  {e}")
                    failed.append(repo)
                    report.append(f"| {repo} | {len(recs):,} records | {red} | FAILED to upload; retried next run |")
                    continue
            report.append(f"| {repo} | {len(recs):,} records | {red} | {'done' if done else 'partial: resumes next run'} |")
    table = "| Repo | Added | Redactions | Status |\n|---|---|---|---|\n" + "\n".join(report)
    print(table)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as fh:
            fh.write("### GitHub conversation archive\n\n" + table + "\n")
    if failed:
        die(f"upload failed for {' '.join(failed)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("run")
    p.add_argument("--repos", required=True)
    p.add_argument("--only", nargs="*")
    p.add_argument("--out", help="also write each repo's new records and state here")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--publish", dest="publish", action="store_const", const=True, default=None,
                   help="publish a new Zenodo version per changed repo")
    g.add_argument("--draft", dest="publish", action="store_const", const=False,
                   help="leave unpublished Zenodo drafts")
    p.set_defaults(f=cmd_run)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
