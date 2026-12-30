"""Turn the public records into one list of AI sessions for the BO Hackathon paper.

A session is one request to an AI tool and what the tool posted in reply. Everything is read from records:

- the cleaned threads of AC-BO-Hackathon/ac-bo-hackathon.github.io (159 to 168 and 170 to 176) and
  vertical-cloud-lab/byu-vcl (185 and 186) in one file, zenodo/github-threads.jsonl (export_threads.py), which
  is also the file in the Zenodo record (RECORD_DOI) that every permalink points to;
- the commit lists of both repositories (data/commits.tsv), the Edison task files (data/edison-tasks.jsonl),
  the January 2025 summary commits (data/summaries.jsonl) and the workflow runs of the Claude sessions
  (data/workflow-runs.json).

Nothing is inferred about what a person thought; where the record is silent the session says "not recorded".
Adapted from vertical-cloud-lab/tensegrity-optimization PR 151 (jmi/ai-history/sessions.py) for two
repositories.
"""

import gzip
import json
import os
import re
from collections import defaultdict
from datetime import datetime, timedelta

import clean

ACBO = "AC-BO-Hackathon/ac-bo-hackathon.github.io"
BYU = "vertical-cloud-lab/byu-vcl"
SHORT = {ACBO: "AC-BO", BYU: "byu-vcl"}
RECORD_DOI = "10.5281/zenodo.25774361"           # this paper's AI-history record (reserved, version DOI)
RECORD_FILE = "github-threads.jsonl"
BYU_THREADS = (185, 186)
# The Claude workflow reached AC-BO with PR #169, merged 2026-07-30T19:39:10Z. byu-vcl had it long before.
CLAUDE_WORKFLOW_ADDED = {ACBO: "2026-07-30T19:39:10Z", BYU: ""}

# Threads left out of the record are not in the export (clean.DROP_THREADS); none is excluded here.
EXCLUDED_THREADS: dict = {}
# Local commits with an AI trailer that belong to threads left out (repository settings).
EXCLUDED_COMMITS = {
    "4aab3a4": "local Claude Code commit of PR #177 (Claude workflow); tooling, not the paper",
    "9ddcbc1": "local Claude Code commit of PR #178 (Claude workflow); tooling, not the paper",
    "b988e49": "local Claude Code commit of PR #179 (Claude workflow); tooling, not the paper",
    "b75d277": "local Claude Code commit of PR #180 (Claude workflow); tooling, not the paper",
}

BOTS = {"claude[bot]", "Copilot", "copilot-swe-agent[bot]", "claude", "copilot-pull-request-reviewer[bot]",
        "github-actions[bot]", "github-project-automation[bot]", "dependabot[bot]"}

PERSON = {"sgbaird": "S. G. Baird", "sgbaird-alt": "S. G. Baird", "gage-erickson": "G. Erickson",
          "mehradans92": "M. Ansari"}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def gh(repo):
    return f"https://github.com/{repo}"


def is_human(user):
    return bool(user) and user not in BOTS and not user.endswith("[bot]")


def ts(s):
    """Parse a GitHub, git or Edison timestamp to a naive UTC datetime."""
    if not s:
        return None
    s = s.replace(" ", "T").replace("+00:00", "Z")
    s = re.sub(r"\.\d+", "", s)
    if s.endswith("Z"):
        s = s[:-1]
    if re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d$", s):
        s += ":00"
    m = re.match(r"(.*T\d\d:\d\d:\d\d)([+-]\d\d:\d\d)$", s)
    if m:
        base = datetime.fromisoformat(m.group(1))
        sign = 1 if m.group(2)[0] == "+" else -1
        hh, mm = map(int, m.group(2)[1:].split(":"))
        return base - sign * timedelta(hours=hh, minutes=mm)
    return datetime.fromisoformat(s)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ") if dt else ""


# ---------------------------------------------------------------- loading

def read_jsonl_gz(path):
    raw = gzip.open(path, "rb").read().decode("utf-8")
    # Split on "\n" only: some bodies hold U+2028, which splitlines() would cut.
    return [json.loads(line) for line in raw.split("\n") if line.strip()]


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    raw = open(path, encoding="utf-8").read()
    return [json.loads(line) for line in raw.split("\n") if line.strip()]


ITEM_KINDS = ("issue", "pull_request", "issue_comment", "review_comment", "review")


def archive_records(path, repo, threads):
    """The records of the given threads (and the edit records of their items) from the Zenodo file."""
    recs = read_jsonl_gz(path)
    keep = [r for r in recs if r.get("repo") == repo and r.get("number") in threads and r["kind"] != "edit"]
    nodes = {r.get("node_id") for r in keep if r.get("node_id")}
    keep += [r for r in recs if r["kind"] == "edit" and r.get("repo") == repo and r.get("node_id") in nodes]
    return keep


class Records:
    """One repository's records from the cleaned thread export (zenodo/github-threads.jsonl)."""

    def __init__(self, repo, recs):
        self.repo = repo
        self.gh = gh(repo)
        self.recs = recs
        self.items = {}
        self.edits = defaultdict(list)
        self.events = {}
        for r in recs:
            r["source"] = "record"
            self._add(r)
        self.threads = {}
        for (kind, _), r in self.items.items():
            if kind in ("issue", "pull_request"):
                self.threads[r["number"]] = r
        self.by_thread = defaultdict(list)
        for (kind, _), r in self.items.items():
            if kind in ("issue_comment", "review_comment", "review"):
                self.by_thread[r["number"]].append(r)
        for n in self.by_thread:
            self.by_thread[n].sort(key=lambda r: (item_time(r), r["id"]))
        self.events_by_thread = defaultdict(list)
        for e in self.events.values():
            self.events_by_thread[e.get("number")].append(e)
        for n in self.events_by_thread:
            self.events_by_thread[n].sort(key=lambda e: (e["created_at"], e["id"]))

    def _add(self, r):
        kind = r["kind"]
        if kind in ITEM_KINDS:
            key = (kind, r["id"])
            old = self.items.get(key)
            if old is None or r["captured"] >= old["captured"]:
                self.items[key] = r
        elif kind == "edit":
            self.edits[r["node_id"]].append(r)
        elif kind == "event":
            old = self.events.get(r["id"])
            if old is None or r["captured"] >= old["captured"]:
                self.events[r["id"]] = r

    def revisions(self, item):
        """Edit records of an item, oldest first (the first is the text as posted)."""
        es = self.edits.get(item.get("node_id"), [])
        return sorted(es, key=lambda e: (e.get("edited_at") or "", e.get("captured") or ""))


def item_time(r):
    return r.get("created_at") or r.get("submitted_at") or ""


def item_url(r):
    url = r.get("url") or ""
    if r["kind"] == "review" and not url:
        url = f"{gh(r['repo'])}/pull/{r['number']}#pullrequestreview-{r['id']}"
    return url


def item_text(r):
    if r["kind"] in ("issue", "pull_request"):
        return f"{r.get('title') or ''}\n\n{r.get('body') or ''}"
    return r.get("body") or ""


def thread_label(rec, n):
    t = rec.threads.get(n)
    kind = "PR" if t and t["kind"] == "pull_request" else "issue"
    return f"{SHORT[rec.repo]} {kind} #{n}"


def thread_url(rec, n):
    t = rec.threads.get(n)
    if t and t.get("url"):
        return t["url"]
    return f"{rec.gh}/issues/{n}"


# ---------------------------------------------------------------- commits

def load_commits(path):
    commits = {}
    with open(path, encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            row = dict(zip(header, line.rstrip("\n").split("\t")))
            row["branch_list"] = [b for b in row.get("branches", "").split(";") if b]
            commits[row["sha"]] = row
    return commits


def load_heads(path):
    """(repo, PR number) -> head branch, from data/pr-heads.tsv."""
    heads = {}
    with open(path, encoding="utf-8") as fh:
        fh.readline()
        for line in fh:
            repo, n, head, _user = line.rstrip("\n").split("\t")
            heads[(repo, int(n))] = head
    return heads


MODEL_RX = re.compile(r"Claude (Opus|Fable|Sonnet|Haiku) ([0-9.]+)( \(1M context\))?")


def trailer_models(row):
    out = []
    for name in row.get("coauthor_names", "").split(";"):
        m = MODEL_RX.search(name)
        if m:
            out.append(f"Claude {m.group(1)} {m.group(2)}" + (" (1M)" if m.group(3) else ""))
    return out


SHA_RX = re.compile(r"(?<![0-9a-f])([0-9a-f]{7,40})(?![0-9a-f])")


def shas_in(text, repo, commits, prefix_index):
    """Commit hashes named in a text that exist in the repository's commit list."""
    found = []
    for m in SHA_RX.finditer(text or ""):
        h = m.group(1)
        if not re.search(r"[a-f]", h) or not re.search(r"[0-9]", h):
            continue
        full = prefix_index.get((repo, h[:7]))
        if full and full.startswith(h) and full not in found:
            found.append(full)
    return found


# ---------------------------------------------------------------- sessions

CLAUDE_RX = re.compile(r"@claude", re.I)
COPILOT_RX = re.compile(r"@copilot", re.I)
COPILOT_SEL_RX = re.compile(r"@copilot\+([A-Za-z0-9.\-]+)")
CLAUDE_SEL_RX = re.compile(r"@claude\+([A-Za-z0-9.\-]+)(?::(\w+))?")
CLAUDE_HEAD_RX = re.compile(r"^\*\*Claude (finished|encountered an error)[^*]*?@([\w\-\[\]]+)'s task")
RUN_RX = re.compile(r"actions/runs/(\d+)")
# The progress spinner the Claude workflow shows while a run is working.
SPINNER = "5ac382c7-e004-429b-8e35-7feb3e8f9c6f"


def strip_code(text):
    """Text without fenced code blocks and inline code spans."""
    t = re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1[^\n]*$", " ", text or "")
    return re.sub(r"(`+)(?:(?!\1).)+?\1", " ", t, flags=re.S)


def copilot_model(sel):
    s = sel.lower()
    m = re.match(r"claude-(opus|sonnet|haiku|fable)-([0-9.]+)", s)
    if m:
        return f"Claude {m.group(1).title()} {m.group(2)}"
    return sel


def new_session(**kw):
    s = dict(
        tool="", route="", model="not recorded", model_source="", requester="", repo=ACBO,
        thread=None, prompt_items=[], prompt_text="", prompt_first_text=None,
        outputs=[], run_ids=[], commits=[], status="", notes=[], replaced=False,
        start="", key="",
    )
    s.update(kw)
    s["notes"] = list(s["notes"])
    return s


def prompt_record(rec, item, text_override=None):
    """The exact prompt text from an item, with its first revision if it was edited."""
    revs = rec.revisions(item)
    final = text_override if text_override is not None else item_text(item)
    first = None
    if item["kind"] not in ("issue", "pull_request") and len(revs) > 1:
        t0 = revs[0].get("text")
        if t0 is not None and t0 != final:
            first = t0
    return final, first


def excluded(rec, n):
    return (rec.repo, n) in EXCLUDED_THREADS


def thread_sessions(rec, commits):
    """The Claude Code Action and GitHub Copilot sessions of one repository's threads."""
    repo = rec.repo
    sessions = []
    claude_triggers, copilot_triggers = [], []
    for (kind, _), it in rec.items.items():
        if kind not in ("issue", "issue_comment", "review_comment", "review"):
            continue
        if not is_human(it.get("user")) or excluded(rec, it["number"]):
            continue
        text = item_text(it)
        if CLAUDE_RX.search(text) or it.get("id") in clean.REPLACED:
            claude_triggers.append(it)
        # GitHub does not treat a name inside a code span or code block as a mention.
        if COPILOT_RX.search(strip_code(text)):
            copilot_triggers.append(it)

    # ---- Claude Code Action sessions
    added = CLAUDE_WORKFLOW_ADDED.get(repo) or ""
    for it in claude_triggers:
        final, first = prompt_record(rec, it)
        s = new_session(
            tool="Claude Code", route="GitHub Action (@claude)", repo=repo,
            requester=it["user"], thread=it["number"], prompt_items=[it],
            prompt_text=final, prompt_first_text=first, start=item_time(it),
            key=f"{SHORT[repo]}-{it['kind']}-{it['id']}", replaced=it.get("id") in clean.REPLACED,
        )
        m = CLAUDE_SEL_RX.search(final)
        if m:
            s["model"] = f"requested: {m.group(1)}" + (f" ({m.group(2)} effort)" if m.group(2) else "")
            s["model_source"] = "selector"
        if added and item_time(it) < added:
            s["notes"].append(f"posted before the Claude workflow reached this repository ({added[:10]}), so no run")
        sessions.append(s)

    by_thread_trig = defaultdict(list)
    for s in sessions:
        by_thread_trig[s["thread"]].append(s)
    for n in by_thread_trig:
        by_thread_trig[n].sort(key=lambda s: s["start"])

    bot_items = [r for (k, _), r in rec.items.items()
                 if k == "issue_comment" and r.get("user") == "claude[bot]" and not excluded(rec, r["number"])]
    bot_items.sort(key=lambda r: (r["created_at"], r["id"]))
    for b in bot_items:
        tb = ts(b["created_at"])
        m = CLAUDE_HEAD_RX.match((b.get("body") or "").strip())
        who = m.group(2) if m else None
        cands = [s for s in by_thread_trig.get(b["number"], [])
                 if ts(s["start"]) <= tb + timedelta(seconds=5)
                 and tb - ts(s["start"]) <= timedelta(minutes=90)
                 and (who is None or who == s["requester"])]
        target = next((s for s in cands if not s["outputs"]), None) or (cands[-1] if cands else None)
        if target is None:
            s = new_session(tool="Claude Code", route="GitHub Action (@claude)", repo=repo,
                            requester=who or "", thread=b["number"], start=b["created_at"],
                            key=f"{SHORT[repo]}-orphan-{b['id']}", outputs=[b])
            s["notes"].append("the request that started this run was not found in the record")
            sessions.append(s)
            continue
        target["outputs"].append(b)

    for s in sessions:
        text = "\n".join(o.get("body") or "" for o in s["outputs"])
        s["run_ids"] = sorted(set(RUN_RX.findall(text[:600] if len(s["outputs"]) == 1 else text)))
        heads = [(o.get("body") or "").strip()[:200] for o in s["outputs"]]
        if s.get("replaced"):
            s["status"] = "finished"
            s["notes"].append("status from the run's conclusion on GitHub (success)")
        elif not s["outputs"]:
            s["status"] = "no reply recorded"
        elif any(h.startswith("**Claude encountered an error") for h in heads) and not any(
                h.startswith("**Claude finished") for h in heads):
            s["status"] = "error"
        elif any(h.startswith("**Claude finished") for h in heads):
            s["status"] = "finished"
        elif any(SPINNER in (o.get("body") or "") for o in s["outputs"]):
            s["status"] = "reply still marked as in progress"
        else:
            s["status"] = "reply posted (no run-status line)"

    # ---- Copilot coding agent sessions
    cop_sessions = []
    for it in copilot_triggers:
        final, first = prompt_record(rec, it)
        s = new_session(
            tool="GitHub Copilot", route="coding agent (@copilot)", repo=repo, requester=it["user"],
            thread=it["number"], prompt_items=[it], prompt_text=final, prompt_first_text=first,
            start=item_time(it), key=f"{SHORT[repo]}-{it['kind']}-{it['id']}",
        )
        if it["kind"] == "review":
            extra = [c for (k, _), c in rec.items.items()
                     if k == "review_comment" and c.get("review_id") == it["id"]]
            s["prompt_items"] += sorted(extra, key=lambda c: (c["created_at"], c["id"]))
        m = COPILOT_SEL_RX.search(final)
        if m:
            s["model"] = copilot_model(m.group(1))
            s["model_source"] = "selector"
        cop_sessions.append(s)
    sessions.extend(cop_sessions)
    cop_by_thread = defaultdict(list)
    for s in cop_sessions:
        cop_by_thread[s["thread"]].append(s)
    for n in cop_by_thread:
        cop_by_thread[n].sort(key=lambda s: s["start"])

    def norm(t):
        return re.sub(r"\s+", " ", (t or "")).strip().lower()

    def leading_quote(body):
        q = []
        for ln in (body or "").lstrip().split("\n"):
            if ln.startswith(">"):
                q.append(ln[1:].strip())
            else:
                break
        return " ".join(q)

    work = [e for e in rec.events.values() if e["event"] == "copilot_work_started"
            and not excluded(rec, e.get("number"))]
    work.sort(key=lambda e: (e["created_at"], e["id"]))
    finished = sorted([e for e in rec.events.values()
                       if e["event"] in ("copilot_work_finished", "copilot_work_finished_failure")],
                      key=lambda f: f["created_at"])
    for e in work:
        e["_finish"] = next((f for f in finished if f.get("number") == e.get("number")
                             and f["created_at"] >= e["created_at"]), None)

    # ---- Copilot code review
    reviews = [r for (k, _), r in rec.items.items()
               if k == "review" and r.get("user") == "copilot-pull-request-reviewer[bot]"
               and not excluded(rec, r["number"])]
    for rv in sorted(reviews, key=lambda r: r["submitted_at"]):
        n = rv["number"]
        req = [e for e in rec.events_by_thread.get(n, [])
               if e["event"] == "review_requested" and e.get("requested_reviewer") == "Copilot"
               and e["created_at"] <= rv["submitted_at"]]
        comments = sorted([c for (k, _), c in rec.items.items()
                           if k == "review_comment" and c.get("review_id") == rv["id"]],
                          key=lambda c: (c["created_at"], c["id"]))
        s = new_session(
            tool="GitHub Copilot", route="code review", repo=repo, thread=n,
            requester=req[-1]["actor"] if req else "",
            start=req[-1]["created_at"] if req else rv["submitted_at"],
            key=f"{SHORT[repo]}-review-{rv['id']}", outputs=[rv] + comments, status="review posted",
        )
        t_req = ts(s["start"])
        for e in work:
            te = ts(e["created_at"])
            if (e.get("number") == n and not e.get("_review")
                    and timedelta(seconds=-10) <= te - t_req <= timedelta(minutes=5)
                    and te <= ts(rv["submitted_at"])):
                e["_review"] = rv["id"]
                s["_work"] = e
                break
        s["notes"].append("started by a review request; there is no prompt text"
                          if req else "no review request found; there is no prompt text")
        sessions.append(s)

    unmatched_work = []
    for e in work:
        if e.get("_review"):
            continue
        te = ts(e["created_at"])
        cands = [s for s in cop_by_thread.get(e.get("number"), [])
                 if ts(s["start"]) <= te + timedelta(seconds=5)
                 and te - ts(s["start"]) <= timedelta(minutes=30) and not s.get("_work")]
        if cands:
            cands[-1]["_work"] = e
        else:
            unmatched_work.append(e)

    # Copilot replies (issue comments and review-thread replies)
    cop_comments = sorted([r for (k, _), r in rec.items.items()
                           if k in ("issue_comment", "review_comment") and r.get("user") == "Copilot"
                           and not (k == "review_comment" and r.get("in_reply_to") is None)
                           and not excluded(rec, r["number"])],
                          key=lambda r: (r["created_at"], r["id"]))
    new_pr_links, stray = [], []
    for c in cop_comments:
        tc = ts(c["created_at"])
        cands = [s for s in cop_by_thread.get(c["number"], []) if ts(s["start"]) <= tc]
        target = None
        if c["kind"] == "review_comment":
            parent = rec.items.get(("review_comment", c.get("in_reply_to")))
            for s in reversed(cands):
                ids = {p["id"] for p in s["prompt_items"]}
                if parent and (parent["id"] in ids or parent.get("review_id") in ids):
                    target = s
                    break
        if target is None:
            q = re.sub(r"(\.\.\.|…)$", "", norm(leading_quote(c.get("body")))).strip()
            if q:
                for s in reversed(cands):
                    p = norm(s["prompt_text"])
                    if p.startswith(q[:60]) or q[:60] in p:
                        target = s
                        break
        if target is None and cands and tc - ts(cands[-1]["start"]) <= timedelta(hours=6):
            target = cands[-1]
        m = re.search(r"opened a new pull request, #(\d+)", c.get("body") or "")
        if target is not None:
            target["outputs"].append(c)
            if m:
                new_pr_links.append((target, int(m.group(1))))
        else:
            stray.append(c)

    first_work_on = {}
    for e in work:
        first_work_on.setdefault(e.get("number"), e)
    linked_new = {n: s for s, n in new_pr_links}
    assigned = [e for e in rec.events.values() if e["event"] == "assigned" and e.get("assignee") == "Copilot"]
    for e in unmatched_work:
        n = e.get("number")
        thread = rec.threads.get(n)
        s = new_session(tool="GitHub Copilot", route="coding agent", repo=repo, requester=e.get("actor") or "",
                        thread=n, start=e["created_at"], key=f"{SHORT[repo]}-work-{e['id']}")
        s["_work"] = e
        te = ts(e["created_at"])
        before = [r for r in rec.by_thread.get(n, [])
                  if is_human(r.get("user")) and r["kind"] in ("review", "review_comment", "issue_comment")
                  and timedelta(0) <= te - ts(item_time(r)) <= timedelta(minutes=3)]
        if before and not (first_work_on.get(n) is e and n in linked_new):
            src = before[-1]
            if src["kind"] == "review_comment" and src.get("review_id"):
                rv = rec.items.get(("review", src["review_id"]))
                if rv and timedelta(0) <= te - ts(item_time(rv)) <= timedelta(minutes=3):
                    src = rv
            items = [src]
            if src["kind"] == "review":
                extra = [c for (k, _), c in rec.items.items()
                         if k == "review_comment" and c.get("review_id") == src["id"]]
                items += sorted(extra, key=lambda c: (c["created_at"], c["id"]))
            final, first = prompt_record(rec, src)
            s["prompt_items"], s["prompt_text"], s["prompt_first_text"] = items, final, first
            secs = int((te - ts(item_time(src))).total_seconds())
            s["notes"].append(f"request matched by time: the work session started {secs} s after this "
                              f"{src['kind'].replace('_', ' ')}, which does not mention @copilot")
            sessions.append(s)
            continue
        if first_work_on.get(n) is e and n in linked_new:
            linked_new[n].setdefault("_child_work", []).append(e)
            continue
        if first_work_on.get(n) is e and thread and thread.get("user") == "Copilot":
            body = thread.get("body") or ""
            mo = re.search(r"<summary>Original prompt</summary>\s*([\s\S]*?)</details>", body)
            src = None
            tp = ts(thread["created_at"])
            for a in sorted(assigned, key=lambda a: a["created_at"]):
                iss = rec.threads.get(a.get("number"))
                if iss and iss["kind"] == "issue" and timedelta(minutes=-1) <= tp - ts(a["created_at"]) <= timedelta(minutes=15):
                    src = iss
            if src is not None:
                final, first = prompt_record(rec, src)
                s["prompt_items"], s["prompt_text"] = [src], final
                s["notes"].append(f"request: issue #{src['number']}, assigned to Copilot just before it opened "
                                  f"PR #{n}")
            elif mo:
                s["prompt_text"] = mo.group(1).strip()
                s["prompt_items"] = [thread]
                s["notes"].append(f"request: the 'Original prompt' section of PR #{n}'s description")
            else:
                s["notes"].append("the request that started this work session was not found")
        else:
            s["notes"].append("the request that started this work session was not found")
        sessions.append(s)

    for s in sessions:
        if s["tool"] != "GitHub Copilot":
            continue
        e = s.get("_work")
        if e and s["route"] == "code review":
            s["work_started"] = e["created_at"]
            continue
        if e:
            s["work_started"] = e["created_at"]
            f = e.get("_finish")
            s["work_finished"] = f["created_at"] if f else ""
            s["status"] = ("finished" if f and f["event"] == "copilot_work_finished"
                           else "failed" if f else "no finish event")
        else:
            s["status"] = "reply posted" if s["outputs"] else "no work session or reply recorded"
        if s.get("_child_work"):
            s["notes"].append("Copilot opened a new pull request for this request: PR #"
                              + ", #".join(str(c.get("number")) for c in s["_child_work"]))
    for c in stray:
        thread_ss = [s for s in sessions if s["tool"] == "GitHub Copilot" and s["thread"] == c["number"]
                     and s.get("_work") and ts(s["start"]) <= ts(c["created_at"])]
        if thread_ss:
            thread_ss[-1]["outputs"].append(c)
        else:
            s = new_session(tool="GitHub Copilot", route="coding agent", repo=repo, thread=c["number"],
                            start=c["created_at"], key=f"{SHORT[repo]}-orphan-{c['id']}", outputs=[c],
                            status="reply posted")
            s["notes"].append("the request this reply answers was not found in the record")
            sessions.append(s)

    # ---- pull requests a session opened: their description is an output
    pr_items = [r for (k, _), r in rec.items.items()
                if k == "pull_request" and r.get("user") in ("claude[bot]", "Copilot")]
    for pr in sorted(pr_items, key=lambda r: r["created_at"]):
        n = pr["number"]
        target = None
        if pr["user"] == "Copilot":
            e = first_work_on.get(n)
            target = next((s for s in sessions if e is not None
                           and (s.get("_work") is e or e in s.get("_child_work", []))), None)
        else:
            tp = ts(pr["created_at"])
            cands = []
            for s in sessions:
                if s["tool"] != "Claude Code" or not s["outputs"] or not s["start"]:
                    continue
                ends = [ts(o.get("updated_at") or o.get("created_at")) for o in s["outputs"]]
                if ts(s["start"]) <= tp <= max(ends) + timedelta(minutes=2):
                    cands.append(s)
            target = cands[-1] if len(cands) == 1 else None
        if target is not None and pr not in target["outputs"]:
            target["outputs"].append(pr)
            target["notes"].append(f"opened PR #{n}; its description is an output")
    return sessions


def edison_sessions(tasks_path, commits):
    """One session per Edison task in data/edison-tasks.jsonl (export_edison.py)."""
    out = []
    for t in read_jsonl(tasks_path):
        tid = t["task_id"]
        query, answer = t.get("query") or "", t.get("answer") or ""
        notes = []
        start = ""
        created = (t.get("created_at") or "").strip()
        if created:
            start = iso(ts(created))
        own_time = bool(start)
        if not start and t.get("first_commit_date"):
            start = iso(ts(t["first_commit_date"]))
            notes.append("no submission time in the task files; the time is that of the commit that first "
                         "added them")
        files = t.get("files") or []
        by_path = {}
        for f in files:
            by_path.setdefault(f["path"], f)
        first = t.get("first_commit") or ""

        def link(path):
            path = re.sub(r"\s*\(.*\)$", "", path or "")
            f = by_path.get(path)
            if not f or not f.get("commit"):
                return ""
            return f"{gh(ACBO)}/blob/{f['commit'][:7]}/{f['path']}"

        q_src = t.get("query_source") or ""
        a_src = t.get("answer_source") or ""
        s = new_session(tool="Edison Scientific", route=t.get("job") or "job not recorded", repo=ACBO,
                        model=t.get("job") or "not recorded", model_source="job name", start=start,
                        key=f"edison-{tid}", prompt_text=query,
                        status="answer file committed" if answer else "no answer file")
        s["edison"] = {
            "task_id": tid, "name": t.get("key") or "", "files": sorted(by_path), "answer_file": a_src,
            "query_file": q_src, "query_url": link(q_src), "answer_url": link(a_src),
            "first_commit": first, "first_commit_date": t.get("first_commit_date") or "",
            "first_commit_author": t.get("first_commit_author") or (commits.get(first) or {}).get("author", ""),
            "branch": (t.get("branch") or "").replace("origin/", ""), "own_time": own_time,
        }
        if answer:
            s["outputs"] = [{"kind": "edison_answer", "id": tid, "body": answer, "created_at": start,
                             "url": s["edison"]["answer_url"], "user": "Edison"}]
        if not query:
            notes.append("the query text is not in the task files")
        elif "Question:" in q_src:
            notes.append("query taken from the Question: line of the answer file")
        else:
            notes.append(f"query taken from {q_src}, the script that sent it (read, not run)")
        if first:
            notes.append(f"task files first added by commit {first[:7]} ({s['edison']['first_commit_author']}) "
                         f"on branch {s['edison']['branch']}")
        s["notes"].extend(notes + list(t.get("notes") or []))
        out.append(s)
    return out


SUMMARY_MODEL = {
    # What the record says about the model behind each January 2025 commit, and where it says it.
    "8e196c4": ("GPT-4o", "PR #159's description: \"Generated few summaries with gpt-4o\""),
    "99d6af9": ("not recorded", ""),
    "cea1424": ("Claude Sonnet (version not given)", "the commit message: \"switched to sonnet\""),
    "a8f8042": ("claude-3-5-sonnet-20240620",
                "the manuscript's AI statement (claude-3-5-sonnet-20240620, temperature 0.3); the commit "
                "message says only \"processed all projects\""),
}


def summary_sessions(summaries_path, commits):
    """The January 2025 project summaries: one session per commit of PR #159 that added or changed them."""
    rows = [r for r in read_jsonl(summaries_path) if r["kind"] == "raw"]
    by_commit = defaultdict(list)
    for r in rows:
        by_commit[r["commit"]].append(r)
    out = []
    for sha, rs in sorted(by_commit.items(), key=lambda kv: kv[1][0]["commit_date"]):
        c = commits.get(sha) or {}
        model, where = SUMMARY_MODEL.get(sha[:7], ("not recorded", ""))
        added = sum(1 for r in rs if r["change"] == "added")
        changed = len(rs) - added
        failed = sum(1 for r in rs if r["status"] != "success")
        s = new_session(tool="LLM summarization script", route="run locally (outputs committed)", repo=ACBO,
                        requester="mehradans92", thread=159, start=iso(ts(rs[0]["commit_date"])),
                        key=f"summaries-{sha[:7]}", commits=[sha], model=model,
                        model_source="record" if model != "not recorded" else "",
                        status="outputs committed; prompt not recorded")
        s["summary_files"] = rs
        s["summary_counts"] = (added, changed, failed)
        s["outputs"] = [{"kind": "summary_file", "id": f"{sha[:7]}:{r['path']}", "user": "summarization script",
                         "created_at": s["start"], "url": f"{gh(ACBO)}/blob/{sha[:7]}/{r['path']}",
                         "body": json.dumps({k: r[k] for k in ("project_number", "project_name", "video_url",
                                                               "summary", "status") if k in r}
                                            | ({"error": r["error"]} if r.get("error") else {}),
                                            ensure_ascii=False, indent=4)}
                        for r in rs]
        s["notes"].append(f"commit {sha[:7]} by {c.get('author') or 'mehradans92'}: \"{c.get('subject', '')}\"; "
                          "the script and the prompt it sent are not in the repository")
        if where:
            s["notes"].append(f"model: {where}")
        out.append(s)
    return out


def local_commit_sessions(commits):
    """Commits made in local sessions (a person's commit with an AI trailer), grouped by repository and day."""
    groups = defaultdict(list)
    skipped = []
    for sha, c in commits.items():
        if c["author"] in ("claude[bot]", "copilot-swe-agent[bot]"):
            continue
        names = c.get("coauthor_names", "")
        if re.search(r"(^|;)Copilot($|;)", names):
            tool = "GitHub Copilot"
        elif MODEL_RX.search(names):
            tool = "Claude Code"
        else:
            continue
        if sha[:7] in EXCLUDED_COMMITS:
            skipped.append(sha)
            continue
        groups[(c["repo"], tool, c["author"], ts(c["author_date"]).strftime("%Y-%m-%d"))].append(c)
    out = []
    for (repo, tool, author, day), cs in sorted(groups.items(), key=lambda kv: kv[0][3]):
        cs.sort(key=lambda c: ts(c["author_date"]))
        models = []
        for c in cs:
            for m in trailer_models(c):
                if m not in models:
                    models.append(m)
        handle = {"Sterling Baird": "sgbaird", "Sterling G. Baird": "sgbaird"}.get(author, author)
        s = new_session(tool=tool, route="command-line interface (commits only)", repo=repo, requester=handle,
                        start=iso(ts(cs[0]["author_date"])), key=f"local-{SHORT[repo]}-{tool}-{day}-{handle}",
                        commits=[c["sha"] for c in cs], model=", ".join(models) if models else "not recorded",
                        model_source="commit trailer" if models else "", status="commits only")
        s["notes"].append("a local session: the prompts were not recorded, only the commits; commits are grouped "
                          "by day because the record does not show where one session ends and the next begins")
        out.append(s)
    return out, skipped


BRANCH_TS_RX = re.compile(r"^claude/issue-(\d+)-(\d{8})-(\d{4})$")


def session_branches(s, commits, heads):
    """The branches a session worked on: its pull request's head, the head of a pull request it opened, or, for a
    Claude run on an issue, the claude/issue-N-YYYYMMDD-HHMM branch named for the minute the run started."""
    out = {heads.get((s["repo"], s["thread"]))} - {None}
    for o in s["outputs"]:
        if o.get("kind") == "pull_request":
            out.add(heads.get((s["repo"], o["number"])))
    if s["tool"] == "Claude Code" and s["start"]:
        t0 = ts(s["start"])
        for row in commits.values():
            if row["repo"] != s["repo"]:
                continue
            for b in row["branch_list"]:
                m = BRANCH_TS_RX.match(b)
                if m and int(m.group(1)) == s["thread"]:
                    tb = datetime.strptime(m.group(2) + m.group(3), "%Y%m%d%H%M")
                    if timedelta(minutes=-2) <= tb - t0 <= timedelta(minutes=3):
                        out.add(b)
    # A head branch deleted after its pull request was merged is not in the commit list; without it the branch
    # cannot be checked, so only the commits the reply names are used.
    known = {b for row in commits.values() if row["repo"] == s["repo"] for b in row["branch_list"]}
    return (out - {None}) & known


def attach_commits(s, commits, prefix_index, heads):
    """The commits a Claude or Copilot session made: those its reply names and those its bot account pushed
    to the session's branch during the session."""
    bot = {"Claude Code": "claude[bot]", "GitHub Copilot": "copilot-swe-agent[bot]"}.get(s["tool"])
    if not bot or s["commits"] or not s["start"] or s["route"] == "code review":
        return
    text = "\n".join((o.get("body") or "") for o in s["outputs"])
    times = [ts(s["start"])]
    for o in s["outputs"]:
        f = o.get("created_at") if o.get("kind") == "pull_request" else (
            o.get("updated_at") or o.get("created_at") or o.get("submitted_at"))
        if f and re.match(r"\d{4}-\d\d-\d\dT", f):
            times.append(ts(f))
    if s.get("work_finished"):
        times.append(ts(s["work_finished"]))
    lo, hi = ts(s["start"]) - timedelta(minutes=1), max(times) + timedelta(minutes=2)
    branches = session_branches(s, commits, heads)
    on_branch = lambda c: not branches or any(b in branches for b in commits[c]["branch_list"])
    named = [c for c in shas_in(text, s["repo"], commits, prefix_index)
             if commits[c]["author"] == bot and lo <= ts(commits[c]["author_date"]) <= hi and on_branch(c)]
    found = sorted((c for c, row in commits.items() if row["repo"] == s["repo"] and row["author"] == bot
                    and branches and lo <= ts(row["author_date"]) <= hi and on_branch(c)),
                   key=lambda c: ts(commits[c]["author_date"]))
    s["branches"] = sorted(branches)
    s["commits"] = sorted(set(named) | set(found), key=lambda c: (ts(commits[c]["author_date"]), c))
    extra = [c for c in found if c not in named]
    if extra:
        s["commits_source"] = "branch"
        s["notes"].append(("the reply names no commit of its own; " if not named else
                           f"besides the {len(named)} commit{'s' if len(named) != 1 else ''} its reply names, ")
                          + "the commits listed include those its bot account pushed to the session's branch during "
                            "the session")


def load_runs(path):
    if not os.path.exists(path):
        return []
    return json.load(open(path, encoding="utf-8"))["runs"]


def run_evidence(s, runs):
    """The model of a Claude session without a commit trailer, from its workflow run: the model its surviving log
    names, else what claude.yml at the run's head commit passes to Claude Code (a fixed model, or for a bare
    @claude the selector's default). A family alias passed on to the CLI is not a version, so it is not used."""
    if s["tool"] != "Claude Code" or not s["start"]:
        return
    t0 = ts(s["start"])
    run = next((r for r in runs if r["repo"] == s["repo"]
                and timedelta(0) <= ts(r["created"]) - t0 <= timedelta(seconds=60)), None)
    if run is None:
        return
    s["run"] = run
    if str(run["run"]) not in s["run_ids"]:
        s["run_ids"] = sorted(set(s["run_ids"]) | {str(run["run"])})
    if s["model_source"] == "commit trailer":
        return
    if run.get("log_model"):
        s["model"], s["model_source"] = run["log_model"], "run log"
        s["notes"].append(f"model from the run's log (actions/runs/{run['run']}): {run['log_note']}")
    elif s["model_source"] == "selector":
        s["notes"].append(f"the selector passes the alias to Claude Code, which resolved it; the run's log "
                          f"(actions/runs/{run['run']}) has expired, so the version is not recorded")
    elif run["workflow_model"].startswith("claude-"):
        s["model"], s["model_source"] = run["workflow_model"], "workflow file"
        s["notes"].append(f"model from {run['workflow']} at {run['head_sha']}, the head commit of its run "
                          f"(actions/runs/{run['run']}; {run['workflow_note']}); the run's log has expired")


def build_sessions(recs, commits, heads, edison_path, summaries_path, runs_path=None):
    runs = load_runs(runs_path) if runs_path else []
    prefix_index = {}
    for sha, row in commits.items():
        prefix_index.setdefault((row["repo"], sha[:7]), sha)
    sessions = []
    for rec in recs.values():
        sessions.extend(thread_sessions(rec, commits))
    sessions.extend(edison_sessions(edison_path, commits))
    sessions.extend(summary_sessions(summaries_path, commits))
    local, skipped = local_commit_sessions(commits)
    sessions.extend(local)

    for s in sessions:
        attach_commits(s, commits, prefix_index, heads)
        if s["tool"] == "Claude Code" and s["commits"] and s["model_source"] != "commit trailer":
            models = []
            for sha in s["commits"]:
                for m in trailer_models(commits[sha]):
                    if m not in models:
                        models.append(m)
            if models:
                s["model"] = ", ".join(models)
                s["model_source"] = "commit trailer"
        run_evidence(s, runs)
        if s.get("replaced"):
            # the AC-BO commits it pushed to the revision branch (subjects not reproduced in commits.tsv)
            t0 = ts(s["start"])
            last = max([ts(commits[c]["author_date"]) for c in s["commits"]] + [t0])
            more = [c for c, row in commits.items() if row["repo"] == ACBO and row["subject"] == clean.REPLACED_TEXT
                    and t0 <= ts(row["author_date"]) <= last + timedelta(minutes=2)]
            if more:
                s["commits"] = sorted(set(s["commits"]) | set(more), key=lambda c: (ts(commits[c]["author_date"]), c))
                s["notes"].append(f"{len(more)} of its commits are on the AC-BO revision branch (PR #171), attributed "
                                  f"by author (claude[bot]) and time")

    sessions.sort(key=lambda s: (s["start"], s["key"]))
    for i, s in enumerate(sessions, 1):
        s["sid"] = f"S{i:03d}"

    # ---- the session whose commit first added an Edison task's files
    owner = defaultdict(list)
    for s in sessions:
        if s["tool"] in ("Claude Code", "GitHub Copilot"):
            for sha in s["commits"]:
                owner[sha].append(s)
    for s in sessions:
        e = s.get("edison")
        if not e or not e["first_commit"]:
            continue
        cands = owner.get(e["first_commit"], [])
        if not cands:
            continue
        parent = min(cands, key=lambda x: x["start"])
        e["committed_by_sid"] = parent["sid"]
        s["requester"] = s["requester"] or ""
        # The session submitted the task if the task's own time (or, without one, its files' first commit)
        # falls inside it; the commit is the session's own, so the files came from that run.
        e["parent_sid"] = parent["sid"]
        s["requester"] = parent["requester"]
        s["notes"].append(f"submitted during the session in row {parent['sid']}, whose commit "
                          f"{e['first_commit'][:7]} first added the task files; 'asked by' is that session's "
                          f"requester")
    return sessions, skipped
