"""Archive the GitHub conversations of public project repos on Zenodo, one record per repo.

GitHub releases (and so the Zenodo release records) hold code only. This keeps the discussion around it:
issue and pull request titles and bodies, issue comments, review comments, reviews, timeline events
(labels, renames, closes, cross-references) and the full edit history of every edited body, which matters
for the @claude progress comments that sessions rewrite as they work. Also discussions, reactions (who
reacted; reactions don't change updated_at, so every run compares each item's counts with the last run's) and the
files attached through GitHub's editor (outside git, so the release archive misses them), into
attachments-<year>-<month>.zip.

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
import hashlib
import importlib.util
import json
import mimetypes
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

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


_LOGIN = "... on User{login} ... on Bot{login} ... on Organization{login} ... on Mannequin{login}"
REACTORS_Q = """query($ids:[ID!]!){ nodes(ids:$ids){ id ... on Reactable { reactionGroups{ content
  reactors(first:100){ nodes{ %s } } } } } }""" % _LOGIN
_DFIELDS = ("id databaseId body author{login} authorAssociation createdAt updatedAt lastEditedAt url upvoteCount "
            "reactionGroups{content reactors{totalCount}}")
_DCOMMENT = _DFIELDS + " isAnswer isMinimized minimizedReason deletedAt replyTo{id}"
_DREPLIES = "replies(first:50%s){ pageInfo{hasNextPage endCursor} nodes{ " + _DCOMMENT + " } }"
_DCOMMENTS = "comments(first:30%s){ pageInfo{hasNextPage endCursor} nodes{ " + _DCOMMENT + " " + (_DREPLIES % "") + " } }"
DISC_Q = """query($o:String!, $n:String!, $after:String){ repository(owner:$o, name:$n){ hasDiscussionsEnabled
  discussions(first:10, after:$after, orderBy:{field:CREATED_AT, direction:ASC}){ pageInfo{hasNextPage endCursor}
    nodes{ %s number title closed closedAt locked category{name} answer{id} %s } } } }""" % (_DFIELDS, _DCOMMENTS % "")
DISC_MORE = """query($id:ID!, $after:String){ node(id:$id){ ... on Discussion { %s } } }""" % (_DCOMMENTS % ", after:$after")
REPLIES_MORE = """query($id:ID!, $after:String){ node(id:$id){ ... on DiscussionComment { %s } } }""" % (
    _DREPLIES % ", after:$after")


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


REACT_KEYS = ("+1", "-1", "laugh", "hooray", "confused", "heart", "rocket", "eyes")
GQL_REACT = {"THUMBS_UP": "+1", "THUMBS_DOWN": "-1"}


def reaction_counts(item: dict) -> dict:
    """{content: count} for the nonzero reactions, from a REST item or a GraphQL node's reactionGroups."""
    if "reactionGroups" in item:
        return {GQL_REACT.get(g["content"], g["content"].lower()): g["reactors"]["totalCount"]
                for g in item.get("reactionGroups") or [] if g["reactors"]["totalCount"]}
    r = item.get("reactions") or {}
    return {k: r[k] for k in REACT_KEYS if r.get(k)}


def rec_issue(i: dict) -> dict:
    pr = i.get("pull_request") or {}
    return {"kind": "pull_request" if pr else "issue", "number": i["number"], "id": i["id"], "node_id": i["node_id"],
            "reactions": reaction_counts(i),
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
            "body": c.get("body"), "reactions": reaction_counts(c), "user": _login(c.get("user")), "author_association": c.get("author_association"),
            "created_at": c.get("created_at"), "updated_at": c.get("updated_at"),
            "via_app": (c.get("performed_via_github_app") or {}).get("slug"), "url": c.get("html_url")}


def rec_review_comment(c: dict) -> dict:
    return {"kind": "review_comment", "number": _num(c.get("pull_request_url")), "id": c["id"], "node_id": c["node_id"],
            "review_id": c.get("pull_request_review_id"), "in_reply_to": c.get("in_reply_to_id"),
            "path": c.get("path"), "line": c.get("line"), "original_line": c.get("original_line"),
            "side": c.get("side"), "commit": c.get("commit_id"), "diff_hunk": c.get("diff_hunk"),
            "body": c.get("body"), "reactions": reaction_counts(c), "user": _login(c.get("user")),
            "author_association": c.get("author_association"),
            "created_at": c.get("created_at"), "updated_at": c.get("updated_at"), "url": c.get("html_url")}


def rec_discussion(d: dict, kind: str, number: int) -> dict:
    r = {"kind": kind, "number": number, "id": d.get("databaseId"), "node_id": d["id"], "body": d.get("body"),
         "reactions": reaction_counts(d), "upvotes": d.get("upvoteCount"), "user": _login(d.get("author")),
         "author_association": d.get("authorAssociation"), "created_at": d.get("createdAt"),
         "updated_at": d.get("updatedAt"), "last_edited_at": d.get("lastEditedAt"), "url": d.get("url")}
    if kind == "discussion":
        r.update(title=d.get("title"), category=(d.get("category") or {}).get("name"), closed=d.get("closed"),
                 closed_at=d.get("closedAt"), locked=d.get("locked"), answer=(d.get("answer") or {}).get("id"))
    else:
        r.update(reply_to=(d.get("replyTo") or {}).get("id"), is_answer=d.get("isAnswer"),
                 minimized=d.get("minimizedReason") if d.get("isMinimized") else None, deleted_at=d.get("deletedAt"))
    return r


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

    # Reactions don't change an item's updated_at, so each item's reaction counts are kept here and compared
    # on every listing; a change queues a fetch of who reacted (REST per item, GraphQL for discussions).
    react = dict(cursors.get("reactions") or {})              # "target:id" -> "content=n,..."
    checked, queue = set(), []
    disc = dict(cursors.get("discussions") or {})             # node_id -> [signature, updated_at]

    def react_check(target, item, number, node_id=None):
        key = f"{target}:{node_id or item['id']}"
        if key in checked:
            return
        checked.add(key)
        sig = ",".join(f"{k}={v}" for k, v in sorted(reaction_counts(item).items()))
        if react.get(key, "") != sig:
            queue.append((key, target, item.get("id") if not node_id else node_id, number, sig))

    def drain():
        rest = {"issue": "issues/{n}/reactions", "issue_comment": "issues/comments/{i}/reactions",
                "review_comment": "pulls/comments/{i}/reactions"}
        gql = [q for q in queue if q[1] not in rest]
        for k in range(0, len(gql), 10):
            got = {}
            for node in graphql(REACTORS_Q, {"ids": [q[2] for q in gql[k:k + 10]]}).get("nodes") or []:
                if node:
                    got[node["id"]] = [{"user": _login(u), "content": GQL_REACT.get(g["content"], g["content"].lower())}
                                       for g in node.get("reactionGroups") or [] for u in g["reactors"]["nodes"]]
            for key, target, nid, number, sig in gql[k:k + 10]:
                recs.append({"kind": "reactions", "repo": repo, "captured": NOW, "target": target, "node_id": nid,
                             "number": number, "counts": sig, "reactions": got.get(nid, [])})
                react[key] = sig
        while queue:
            key, target, iid, number, sig = queue[0]
            if target in rest:
                who = [{"user": _login(x.get("user")), "content": x.get("content"), "created_at": x.get("created_at")}
                       for x in pages(f"/repos/{repo}/" + rest[target].format(n=number, i=iid), {})] if sig else []
                recs.append({"kind": "reactions", "repo": repo, "captured": NOW, "target": target, "id": iid,
                             "number": number, "counts": sig, "reactions": who})
                react[key] = sig
            queue.pop(0)
        for k in [k for k, v in react.items() if not v]:
            del react[k]

    def discussions():
        """All discussions, every run (few repos have any); records only for nodes that changed."""
        o, n = repo.split("/")
        after, nodes = None, []
        while True:
            data = graphql(DISC_Q, {"o": o, "n": n, "after": after}).get("repository") or {}
            conn = data.get("discussions") or {"nodes": [], "pageInfo": {"hasNextPage": False}}
            for d in conn["nodes"]:
                comments, info = list(d["comments"]["nodes"]), d["comments"]["pageInfo"]
                while info["hasNextPage"]:
                    more = graphql(DISC_MORE, {"id": d["id"], "after": info["endCursor"]})["node"]["comments"]
                    comments += more["nodes"]
                    info = more["pageInfo"]
                nodes.append(("discussion", d, d["number"]))
                for c in comments:
                    replies, rinfo = list(c["replies"]["nodes"]), c["replies"]["pageInfo"]
                    while rinfo["hasNextPage"]:
                        more = graphql(REPLIES_MORE, {"id": c["id"], "after": rinfo["endCursor"]})["node"]["replies"]
                        replies += more["nodes"]
                        rinfo = more["pageInfo"]
                    nodes.append(("discussion_comment", c, d["number"]))
                    nodes += [("discussion_comment", x, d["number"]) for x in replies]
            if not conn["pageInfo"]["hasNextPage"]:
                break
            after = conn["pageInfo"]["endCursor"]
        for kind, d, number in nodes:
            r = rec_discussion(d, kind, number)
            sig =f"{r['updated_at']}|{r['last_edited_at']}|{r['upvotes']}|{sorted(r['reactions'].items())}|" \
                  f"{r.get('answer') or r.get('is_answer')}|{r.get('closed')}|{r.get('minimized')}|{r.get('deleted_at')}"
            old = disc.get(d["id"])
            if old and old[0] == sig:
                continue
            r["repo"], r["captured"] = repo, NOW
            recs.append(r)
            if r["last_edited_at"] and (not old or r["last_edited_at"] > (old[1] or "")):
                pending_edits.setdefault(d["id"], old[1] if old else None)
            react_check(kind, d, number, node_id=d["id"])
            disc[d["id"]] = [sig, r["updated_at"]]

    def save():
        new["pending_prs"] = pending_prs
        new["pending_edits"] = sorted(pending_edits.items(), key=lambda kv: kv[0])
        new["reviews_seen"] = sorted(seen)
        new["reactions"] = react
        new["discussions"] = disc

    try:
        since = cursors.get("issues")
        params = {"state": "all", "sort": "updated", "direction": "asc", **({"since": since} if since else {})}
        at = set(cursors.get("issues@") or [])
        for i in pages(f"/repos/{repo}/issues", params):
            if i["updated_at"] == since and i["id"] in at:
                continue                      # `since` is inclusive: already recorded last run
            add(rec_issue(i), since)
            react_check("issue", i, i["number"])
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

        lists = (("issue_comments", "issues/comments", rec_comment, "issue_comment", "issue_url"),
                 ("review_comments", "pulls/comments", rec_review_comment, "review_comment", "pull_request_url"))
        for kind, path, conv, target, parent in lists:
            since = cursors.get(kind)
            params = {"sort": "updated", "direction": "asc", **({"since": since} if since else {})}
            at = set(cursors.get(kind + "@") or [])
            for c in pages(f"/repos/{repo}/{path}", params):
                if c["updated_at"] == since and c["id"] in at:
                    continue
                add(conv(c), since)
                react_check(target, c, _num(c.get(parent)))
                mark(kind, c)
        drain()

        discussions()
        drain()

        # Reaction sweep: a full listing (cheap: 100 per request) of what an earlier run already recorded,
        # so reactions added to old items are caught. Skipped for lists this run read from the start.
        if cursors.get("issues"):
            for i in pages(f"/repos/{repo}/issues", {"state": "all"}):
                react_check("issue", i, i["number"])
        for kind, path, _, target, parent in lists:
            if cursors.get(kind):
                for c in pages(f"/repos/{repo}/{path}", {}):
                    react_check(target, c, _num(c.get(parent)))
        drain()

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

def _secret_forms(sec: str) -> set[str]:
    """gitleaks reads the JSON text, so a secret may be in escaped form; return the decoded forms too."""
    forms = {sec}
    for cand in (sec, sec.rstrip("\\")):
        try:
            forms.add(json.loads(f'"{cand}"'))
        except ValueError:
            pass
    return {f for f in forms if len(f) >= 6}


def scrub(recs: list[dict], tmp: pathlib.Path, name: str) -> tuple[list[dict], dict]:
    """Pattern redaction, then gitleaks over the JSON Lines; its findings are replaced in each record's
    decoded strings (never in the JSON text, so a replacement can't break a line or hold back a batch)."""
    counts: dict = {}
    for r in recs:
        for f in TEXT_FIELDS:
            if f in r:
                r[f] = redact(r[f], counts)
    if not shutil.which("gitleaks"):
        print("  note: gitleaks not installed; pattern redaction only")
        return recs, counts
    p, rep = tmp / name, tmp / "gitleaks.json"
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    subprocess.run(["gitleaks", "dir", str(p), "--report-format", "json", "--report-path", str(rep),
                    "--exit-code", "0", "--no-banner", "--log-level", "error"], check=True)
    findings = json.loads(rep.read_text(encoding="utf-8") or "[]") or []
    rep.unlink(missing_ok=True)
    p.unlink(missing_ok=True)
    secrets = {}
    for f in findings:
        for form in _secret_forms(f.get("Secret") or f.get("Match") or ""):
            secrets.setdefault(form, f.get("RuleID", "rule"))
    order = sorted(secrets, key=len, reverse=True)
    for r in recs:
        for k, v in r.items():
            if isinstance(v, str) and v:
                for sec in order:
                    if sec in v:
                        v = v.replace(sec, f"[REDACTED gitleaks {secrets[sec]}]")
                        counts[f"gitleaks:{secrets[sec]}"] = counts.get(f"gitleaks:{secrets[sec]}", 0) + 1
                r[k] = v
    return recs, counts


# --------------------------------------------------------------------------- attachments

# Files uploaded through GitHub's web editor (images, GIFs, videos, PDFs...) live outside git, so the release
# archive misses them. Links to repo files (blob/raw) are in git and aren't copied.
ATTACH = re.compile(r"https://(?:github\.com/user-attachments/(?:assets|files)/|(?:private-)?user-images\.githubusercontent"
                    r"\.com/|github\.com/[\w.-]+/[\w.-]+/(?:assets|files)/\d+/)[^\s)\"'<>\]]+")
MAX_ATTACHMENT = 250 * 2**20
MAX_RUN_BYTES = 4 * 2**30     # per repo per run (runner disk); the rest waits for the next run
DL = requests.Session()
DL.headers["User-Agent"] = "vcl-conversations-archive"


def attachment_urls(recs: list[dict]) -> list[str]:
    seen = {}
    for r in recs:
        for f in TEXT_FIELDS:
            for u in ATTACH.findall(r.get(f) or "") if isinstance(r.get(f), str) else []:
                seen.setdefault(u.rstrip(".,;:!?*_`").split("?")[0], None)
    return list(seen)


def member_name(url: str, ctype: str) -> str:
    path = url.split("://", 1)[1].split("/", 1)[1]
    name = re.sub(r"[^\w.-]+", "_", path)[-180:]
    if not re.search(r"\.[A-Za-z0-9]{1,5}$", name):
        name += mimetypes.guess_extension((ctype or "").split(";")[0].strip()) or ""
    return name


def fetch_attachments(urls: list[str], zpath: pathlib.Path, until: float) -> tuple[list[dict], list[str], list[str]]:
    """Download into a new zip; return attachment records, the URLs that failed and those not tried (time)."""
    recs, left, untried, total = [], [], [], 0
    with zipfile.ZipFile(zpath, "w") as zf:
        for i, url in enumerate(urls):
            if time.time() > until or total > MAX_RUN_BYTES:
                untried += urls[i:]
                break
            rec = {"kind": "attachment", "url": url, "captured": NOW}
            try:
                with DL.get(url, stream=True, timeout=300) as r:
                    if r.status_code in (404, 410):
                        recs.append(dict(rec, status=f"gone ({r.status_code})"))
                        continue
                    if r.status_code != 200:
                        left.append(url)
                        continue
                    ctype = r.headers.get("content-type", "")
                    if int(r.headers.get("content-length") or 0) > MAX_ATTACHMENT:
                        recs.append(dict(rec, status="too large; not copied", bytes=int(r.headers["content-length"])))
                        continue
                    data, size = [], 0
                    for chunk in r.iter_content(1 << 20):
                        data.append(chunk)
                        size += len(chunk)
                        if size > MAX_ATTACHMENT:
                            break
            except requests.RequestException:
                left.append(url)
                continue
            if size > MAX_ATTACHMENT:
                recs.append(dict(rec, status="too large; not copied", bytes=size))
                continue
            blob = b"".join(data)
            total += len(blob)
            name = member_name(url, ctype)
            media = ctype.startswith(("image/", "video/", "audio/")) or name.endswith((".zip", ".gz", ".pdf"))
            zf.writestr(name, blob, compress_type=zipfile.ZIP_STORED if media else zipfile.ZIP_DEFLATED)
            recs.append(dict(rec, status="copied", file=name, bytes=len(blob), content_type=ctype.split(";")[0],
                             sha256=hashlib.sha256(blob).hexdigest()))
    return recs, left, untried


# --------------------------------------------------------------------------- Zenodo

DESCRIPTION = """<p>The GitHub conversations of <a href="https://github.com/{repo}">{repo}</a>: issue and pull request
titles and bodies, issue comments, review comments, reviews, timeline events (labels, renames, closes,
cross-references, merges), discussions with their comments and replies, reactions (who reacted, and with what), the
files attached through GitHub's editor (images, GIFs, videos, documents), and the full edit history of every edited
title or body. Many comments are written by Claude Code sessions run from the repository's <code>@claude</code> workflows,
which rewrite one progress comment as they work; the edit history keeps each revision. The code itself is archived by
the repository's release records.</p>
<p><strong>How it is collected.</strong> Weekly and incremental: each version adds what changed since the previous one,
as new snapshot lines, so a comment edited or deleted later keeps its earlier text here. Reactions are compared every
week and stored again when they change. A comment created and deleted between two runs is missed. Review bodies' edit
histories are recorded when the review is first collected. Attachments over 250 MB are listed but not copied.</p>
<p><strong>Redaction.</strong> Before upload, credentials, tokens, keys, e-mail addresses, IP addresses, phone numbers,
private network names and share links in the text are replaced with <code>[REDACTED kind]</code> by pattern and by
gitleaks. The text is otherwise as it appears on GitHub; attached files are copied as they are. If you find something
that should not be here, contact us and the version will be corrected.</p>
<h3>Files</h3>
<ul><li><code>conversations-YEAR.jsonl.gz</code>: JSON Lines, one record per line, by year of collection. Each record has
<code>kind</code> (issue, pull_request, issue_comment, review_comment, review, event, discussion, discussion_comment,
reactions, attachment, edit), <code>repo</code>, <code>number</code>, <code>captured</code> (collection time) and GitHub's own
fields (<code>id</code>, <code>node_id</code>, <code>user</code>, <code>body</code>, timestamps, <code>url</code>). <code>edit</code>
records give a body's full text at each revision (<code>text</code>, <code>edited_at</code>, <code>editor</code>) and point to
it by <code>node_id</code>; <code>reactions</code> records list who reacted to the item named by <code>target</code> and
<code>id</code> or <code>node_id</code>; <code>attachment</code> records map each attachment <code>url</code> to its
<code>file</code> in the attachments zip, with <code>sha256</code>. Each weekly run appends one gzip member, so the file
reads as one stream with standard tools.</li>
<li><code>attachments-YEAR-MONTH.zip</code>: the attached files first collected that month (the first one holds
all earlier attachments).</li>
<li><code>state.json</code>: where the next run resumes, and counts per version.</li></ul>
<p>Every version carries all earlier data, so the newest version is complete. Made by
<a href="https://github.com/vertical-cloud-lab/byu-vcl/tree/main/conversations-archive">this workflow</a>.</p>"""


class Zenodo:
    walled = False          # the firewall outlasted the waits once; don't wait an hour again for each repo

    def __init__(self, base: str, token: str):
        self.base = base.rstrip("/")
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"
        self.s.headers["User-Agent"] = "vcl-conversations-archive (+https://github.com/vertical-cloud-lab/byu-vcl)"

    def call(self, method, url, ok=(200, 201, 202, 204), **kw):
        r, blocked = None, 0
        for attempt in range(6):
            if hasattr(kw.get("data"), "seek"):
                kw["data"].seek(0)
            try:
                r = self.s.request(method, url if url.startswith("http") else self.base + url, timeout=900, **kw)
            except requests.RequestException:
                r = None
            if r is not None and r.status_code in ok:
                return r
            # Zenodo's firewall sometimes turns a runner away ("unusual traffic", 403) for a while.
            if r is not None and r.status_code == 403 and "unusual traffic" in r.text:
                if blocked >= 5 or Zenodo.walled:
                    Zenodo.walled = True
                    break
                blocked += 1
                print(f"  Zenodo firewall block; waiting {4 * blocked} min")
                time.sleep(240 * blocked)
                continue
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


def publish(z: Zenodo, repo: str, cfg: dict, prev: dict | None, payload: bytes, state: dict, do_publish: bool,
            new_zip: pathlib.Path | None = None) -> None:
    title = title_of(repo)
    year = NOW[:4]
    fname = f"conversations-{year}.jsonl.gz"
    zname = f"attachments-{NOW[:7]}.zip"        # monthly, so a weekly run re-uploads at most a month of files
    merged = None
    if new_zip is not None:                   # this month's attachments so far + this run's
        merged = new_zip.with_name(new_zip.stem + "-merged.zip")
        merged.unlink(missing_ok=True)
        if prev is not None:
            for f in z.call("GET", f"/deposit/depositions/{prev['id']}/files").json():
                if f["filename"] == zname:
                    with z.call("GET", f["links"]["download"], stream=True) as r, open(merged, "wb") as fh:
                        for chunk in r.iter_content(1 << 22):
                            fh.write(chunk)
        with zipfile.ZipFile(merged, "a") as out, zipfile.ZipFile(new_zip) as src:
            have = set(out.namelist())
            for info in src.infolist():
                if info.filename not in have:
                    out.writestr(info, src.read(info))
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
    # Title the draft before uploading, so a failed upload leaves a draft the next run finds and reuses.
    z.call("PUT", f"/deposit/depositions/{draft['id']}", json=meta)
    keep = set()
    if prev is not None:
        keep = {f["filename"] for f in z.call("GET", f"/deposit/depositions/{prev['id']}/files").json()}
    keep -= {fname, "state.json"} | ({zname} if merged else set())
    for f in z.call("GET", f"/deposit/depositions/{draft['id']}/files").json():
        if f["filename"] not in keep:
            z.call("DELETE", f"/deposit/depositions/{draft['id']}/files/{f['id']}")
    bucket = draft["links"]["bucket"]
    # Upload from a file: production and sandbox return 500 for in-memory bodies over ~1-2 MB (12-17), files are fine.
    body = (new_zip.parent if new_zip else pathlib.Path(tempfile.gettempdir())) / f"upload-{fname}"
    body.write_bytes(old + payload)
    with open(body, "rb") as fh:
        z.call("PUT", f"{bucket}/{fname}", data=fh)
    body.unlink()
    if merged:
        with open(merged, "rb") as fh:
            z.call("PUT", f"{bucket}/{zname}", data=fh)
        merged.unlink()
    z.call("PUT", f"{bucket}/state.json", data=json.dumps(state, indent=1).encode())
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
            if not recs and not state.get("attachments_pending"):
                report.append(f"| {repo} | nothing new | | {'done' if done else 'partial'} |")
                continue
            recs, counts = scrub(recs, tmp, repo.replace("/", "__") + ".jsonl")
            att_done = set(state.get("attachments") or [])
            tries = dict(state.get("attachment_tries") or {})
            todo = [u for u in dict.fromkeys((state.get("attachments_pending") or []) + attachment_urls(recs))
                    if u not in att_done]
            zpath = tmp / (repo.replace("/", "__") + "-attachments.zip")
            arecs, failed_urls, untried = fetch_attachments(todo, zpath, DEADLINE) if todo else ([], [], [])
            for u in failed_urls:
                tries[u] = tries.get(u, 0) + 1
                if tries[u] >= 3:
                    arecs.append({"kind": "attachment", "url": u, "captured": NOW, "status": "failed 3 runs; not copied"})
                    del tries[u]
            for r in arecs:
                r["repo"] = repo
                att_done.add(r["url"])
            recs += arecs
            copied = sum(1 for r in arecs if r.get("status") == "copied")
            new_zip = zpath if copied else None
            by_kind: dict = {}
            for r in recs:
                by_kind[r["kind"]] = by_kind.get(r["kind"], 0) + 1
            total = dict(state.get("total", {}))
            for k, v in by_kind.items():
                total[k] = total.get(k, 0) + v
            new_state = {"repo": repo, "updated": NOW, "complete": done and not untried, "cursors": cursors,
                         "total": total, "attachments": sorted(att_done),
                         "attachments_pending": [u for u in failed_urls if u in tries] + untried,
                         "attachment_tries": tries,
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
                if new_zip:
                    shutil.copy(new_zip, d / f"attachments-{NOW[:10]}.zip")
            if z is not None:
                try:
                    publish(z, repo, cfg, prev, payload, new_state, a.publish, new_zip)
                except RuntimeError as e:
                    print(f"  {e}")
                    failed.append(repo)
                    report.append(f"| {repo} | {len(recs):,} records | {red} | FAILED to upload; retried next run |")
                    continue
            if new_zip:
                zpath.unlink()
            report.append(f"| {repo} | {len(recs):,} records, {copied} files | {red} | "
                          f"{'done' if done and not untried else 'partial: resumes next run'} |")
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
