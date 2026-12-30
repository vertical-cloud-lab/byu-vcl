#!/usr/bin/env python3
"""Checks on the ESI history of AI prompts and posted outputs; prints Markdown (saved as checks.md).

  python3 -I check_history.py RAW_DIR [--live 40] [--acbo-repo PATH]

RAW_DIR holds the thread export as fetched, before any cleaning (written by `export_threads.py collect`, kept
outside the repository): acbo-all.jsonl (every AC-BO thread), acbo.jsonl (AC-BO threads 159 to 180) and
byu-vcl.jsonl (byu-vcl threads 113, 185 and 186). --acbo-repo is a clone of the AC-BO repository with every branch
fetched, for the Edison queries and the summaries (default /tmp/acbo). Run build_history.py first. The live link
check reads a GitHub token from GH_TOKEN (read-only use) and never prints it.

1. Coverage: every request to a tool and every posted reply in the sources has a row, or is left out by clean.py.
2. Prompt text: every prompt equals its source, apart from the marked omissions, the list entries clean.py leaves
   out and clean.py's light edits; so does every Edison query, and the ESI shows each Edison query as the files give
   it.
3. Links: every GitHub link the builder wrote has an expected form, and a random sample resolves live.
4. GPT-4o: no text of the January 2025 GPT-4o drafts is in the edited summaries the manuscript prints.
5. Cleaning: no listed name, old marker or text a light edit replaces is left in the outputs (clean.leftovers);
   the search of every final file is in ../search-results.md, and that of the Zenodo folder and the ESI zip for the
   light edits in ../search-results-zenodo.md.
6. Author count: the figures derived from the paper's author count, recomputed from trajectories.json (AC-BO
   7e2aca6) for the current author list, against the manuscript's Section VI (in the source zip) and the cleaned
   reply that gives them.

Items in RAW_DIR created after the thread export was captured (its "captured" time) are not counted: the export
keeps its capture, and clean.py's rules are applied to it again in place (export_threads.py reclean).
"""
import ast
import csv
import html
import json
import os
import random
import re
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clean  # noqa: E402
import sessions as S  # noqa: E402

MARKER = re.compile(r"\[(?:passage omitted: paper administration|REDACTED [^\]]+)\]")
TOOL_USERS = ("claude[bot]", "Copilot", "copilot-swe-agent[bot]", "copilot-pull-request-reviewer[bot]")
SEED = 20261230


def latest(recs):
    """The newest capture of each item."""
    out = {}
    for r in recs:
        if r["kind"] in S.ITEM_KINDS:
            k = (r["kind"], r["id"])
            if k not in out or r["captured"] >= out[k]["captured"]:
                out[k] = r
    return out


def first_revision(recs, item):
    es = [e for e in recs if e["kind"] == "edit" and e.get("node_id") == item.get("node_id")]
    es.sort(key=lambda e: (e.get("edited_at") or "", e.get("captured") or ""))
    return es[0].get("text") if len(es) > 1 else None


def same_apart_from_markers(shown, source):
    """True if `shown` equals `source` once each removal marker in `shown` may stand for any non-empty text."""
    if shown == source:
        return True
    parts = MARKER.split(shown)
    if len(parts) == 1:
        return False
    return re.fullmatch("(?:.+?)".join(re.escape(p) for p in parts), source, re.S) is not None


def script_strings(src):
    """Every string literal in a script, plus the value of each module-level string constant, evaluated without
    running the script (adjacent literals, + and f-strings that name earlier constants)."""
    tree = ast.parse(src)
    env = {}

    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            return n.value
        if isinstance(n, ast.Name):
            return env.get(n.id)
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
            a, b = ev(n.left), ev(n.right)
            return a + b if a is not None and b is not None else None
        if isinstance(n, ast.JoinedStr):
            parts = []
            for v in n.values:
                if isinstance(v, ast.FormattedValue):
                    if v.conversion != -1 or v.format_spec is not None:
                        return None
                    v = v.value
                x = ev(v)
                if x is None:
                    return None
                parts.append(x)
            return "".join(parts)
        return None

    out = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            v = ev(node.value)
            if v is not None:
                env[node.targets[0].id] = v
                out.append(v)
    return out


def is_request(r):
    if r["kind"] not in ("issue", "pull_request", "issue_comment", "review_comment", "review",
                         "discussion", "discussion_comment"):
        return False
    if not S.is_human(r.get("user")):
        return False
    t = S.strip_code(S.item_text(r) if r["kind"] in S.ITEM_KINDS else (r.get("title") or "") + (r.get("body") or ""))
    return bool(S.CLAUDE_RX.search(t) or S.COPILOT_RX.search(t))


def main():
    raw_dir = sys.argv[1]
    live_n = int(sys.argv[sys.argv.index("--live") + 1]) if "--live" in sys.argv else 40
    data = os.path.join(HERE, "data")
    zen = os.path.join(HERE, "zenodo")
    prompts = S.read_jsonl(os.path.join(zen, "prompts.jsonl"))
    table = list(csv.DictReader(open(os.path.join(zen, "sessions.csv"), encoding="utf-8")))
    export = S.read_jsonl(os.path.join(zen, S.RECORD_FILE))
    in_export = {(r["kind"], r.get("id")) for r in export if r["kind"] != "edit"}
    counts = json.load(open(os.path.join(data, "counts.json"), encoding="utf-8"))
    build_date = counts.get("values", {}).get("build_date") or counts.get("build_date") or "this build"
    out = ["# Checks on the ESI history of AI prompts and posted outputs", "",
           f"Written by `check_history.py` for the build of {build_date} ({len(prompts)} rows). Re-run with "
           "`python3 -I check_history.py RAW_DIR` after `build_history.py`.", ""]

    raw = {"AC-BO": S.read_jsonl(os.path.join(raw_dir, "acbo.jsonl")),
           "byu-vcl": S.read_jsonl(os.path.join(raw_dir, "byu-vcl.jsonl"))}
    arch_recs = []

    # ------------------------------------------------------------------ 1. coverage
    in_items = {(it["kind"], it["id"]) for p in prompts for it in p["items"]}
    in_outputs = {(o["kind"], o["id"]) for p in prompts for o in p["outputs"]}
    in_work = {e for p in prompts for e in p["work_events"]}
    keys = {p["session"] for p in prompts}
    rows_commits = {c for r in table for c in re.split(r"[;, ]+", r["commits"] or "") if c}
    seen, miss, missing = Counter(), Counter(), []

    def tick(label, ok, what):
        seen[label] += 1
        if not ok:
            miss[label] += 1
            missing.append(f"{label}: {what}")

    captured = max(r.get("captured") or "" for r in export)
    later = Counter()
    for short, recs in raw.items():
        items = latest(recs)
        for (kind, iid), r in sorted(items.items(), key=lambda kv: S.item_time(kv[1])):
            n = r.get("number")
            where = f"{short} #{n} {kind} {iid}"
            if (kind, iid) not in in_export and (S.item_time(r) or "") > captured:
                later[f"{short} #{n}"] += 1
                continue
            if (kind, iid) not in in_export:
                if is_request(r) or r.get("user") in TOOL_USERS:
                    seen["left out by clean.py (paper administration, journal uploads or repository settings)"] += 1
                continue
            if is_request(r):
                tick("request to Claude or Copilot (a person's item naming @claude or @copilot outside code)",
                     (kind, iid) in in_items, where)
            user = r.get("user")
            if kind == "issue_comment" and user in ("claude[bot]", "Copilot"):
                tick(f"reply comment by {user}", (kind, iid) in in_outputs, where)
            if kind == "review_comment" and user == "Copilot":
                tick("review-thread reply by Copilot", (kind, iid) in in_outputs, where)
            if kind == "review" and user == "copilot-pull-request-reviewer[bot]":
                tick("code review by Copilot", (kind, iid) in in_outputs, where)
            if kind == "pull_request" and user in TOOL_USERS:
                tick("pull request opened by a tool", (kind, iid) in in_outputs, where)
        for e in recs:
            if e["kind"] == "event" and e.get("event") == "copilot_work_started":
                if ("event", e["id"]) not in in_export and (e.get("created_at") or "") > captured:
                    later[f"{short} #{e.get('number')}"] += 1
                    continue
                if ("event", e["id"]) not in in_export:
                    seen["left out by clean.py (paper administration, journal uploads or repository settings)"] += 1
                    continue
                tick("Copilot work period (copilot_work_started event)", e["id"] in in_work,
                     f"{short} #{e.get('number')} event {e['id']}")
    for t in S.read_jsonl(os.path.join(data, "edison-tasks.jsonl")):
        tick("Edison task", f"edison-{t['task_id']}" in keys, t["task_id"])
    for sha in sorted({r["commit"][:7] for r in S.read_jsonl(os.path.join(data, "summaries.jsonl"))
                       if r.get("kind") == "raw"}):
        tick("commit of raw project summaries", f"summaries-{sha}" in keys, sha)
    commits = S.load_commits(os.path.join(data, "commits.tsv"))
    for sha, c in sorted(commits.items(), key=lambda kv: kv[1]["author_date"]):
        person = S.is_human(c["author"]) and c["author"] not in ("Claude", "Copilot")
        if person and S.MODEL_RX.search(c.get("coauthor_names") or ""):
            if sha[:7] in S.EXCLUDED_COMMITS:
                seen["left out by clean.py (paper administration, journal uploads or repository settings)"] += 1
                continue
            tick("person's commit with a Claude co-author trailer", sha[:7] in rows_commits,
                 f"{S.SHORT.get(c['repo'], c['repo'])} {sha[:7]}")
    out += ["## 1. Coverage", "",
            "Each source item that is a request to a tool or a reply from one, and whether a row of the session "
            "table holds it. Sources: AC-BO threads 159 to 180 and byu-vcl threads 113, 185 and 186 as fetched, the "
            "Edison task files, the summary commits and the commit history. Items that clean.py leaves out (sessions "
            "and passages that concerned only paper administration, journal uploads or repository settings) are "
            "counted in their own line.", "",
            "| Source item | Found | Without a row |", "| --- | --- | --- |"]
    out += [f"| {k} | {n} | {miss.get(k, 0)} |" for k, n in seen.items()]
    out += ["", "Items without a row: " + ("; ".join(missing) if missing else "none") + ".", "",
            f"The thread export was captured on {captured}. Items in the sources created after that are not counted"
            + (": " + ", ".join(f"{k} {v}" for k, v in sorted(later.items())) if later else ": none") + ".", ""]

    allrecs = S.read_jsonl(os.path.join(raw_dir, "acbo-all.jsonl"))
    old = [r for r in allrecs if (r.get("number") or 10 ** 6) < 159 and r["kind"] not in ("event", "edit", "reactions")]
    req = [r for r in old if is_request(r)]
    bots = [r for r in old if r.get("user") in TOOL_USERS]
    out += [f"AC-BO threads 1 to 158 (the 2024 hackathon's project pages and discussions): "
            f"{len({r['number'] for r in old})} threads, {len(old)} issues, pull requests, discussions and comments. "
            f"{len(req)} of them mention `@claude` or `@copilot` outside code, and {len(bots)} are by Claude or Copilot"
            + (": " + ", ".join(f"#{r['number']} {r['kind']} {r['id']}" for r in req + bots) if req or bots else "")
            + ".", ""]

    # ------------------------------------------------------------------ 2. prompt text
    src = {**latest(raw["AC-BO"]), **latest(raw["byu-vcl"])}
    n = same = marked = entries = light = first_n = first_ok = 0
    bad, markers, replaced, entry_rows, light_rows = [], Counter(), [], [], []
    for p in prompts:
        if not p["items"]:
            continue
        it = p["items"][0]
        r = src.get((it["kind"], it["id"]))
        if r is None:
            bad.append(f"{p['row']} (source item not found)")
            continue
        if it["id"] in clean.REPLACED:
            replaced.append(p["row"])
            continue
        n += 1
        text = S.item_text(r)
        markers.update(MARKER.findall(p["prompt"]))
        if p["prompt"] == text:
            same += 1
        elif same_apart_from_markers(p["prompt"], text):
            marked += 1
        elif same_apart_from_markers(p["prompt"], clean.drop_entries(text)):
            entries += 1
            entry_rows.append(p["row"])
        elif same_apart_from_markers(p["prompt"], clean.edit_text(clean.drop_entries(text))):
            light += 1
            light_rows.append(p["row"])
        else:
            bad.append(p["row"])
        if p["prompt_as_first_posted"] is not None:
            first_n += 1
            pool = raw["AC-BO"] + raw["byu-vcl"]
            t0 = first_revision(pool, r)
            if t0 is not None and any(same_apart_from_markers(p["prompt_as_first_posted"], c)
                                      for c in (clean.drop_entries(t0), clean.edit_text(clean.drop_entries(t0)))):
                first_ok += 1
            else:
                bad.append(f"{p['row']} (text as first posted)")
    no_text = [p["row"] for p in prompts if not p["items"]]
    tool_of = {r["row"]: f"{r['tool']} ({r['access_route']})" for r in table}
    no_text_by_tool = {}
    for row in no_text:
        no_text_by_tool.setdefault(tool_of.get(row, "?"), []).append(row)
    out += ["## 2. Prompt text", "",
            f"{n} prompts compared with their source item as fetched from GitHub, before any cleaning: "
            f"{same} identical, {marked} identical apart from the marked omissions and `[REDACTED ...]` markers, "
            f"{entries} identical apart from those and the list entries clean.py leaves out"
            + (f" ({', '.join(entry_rows)})" if entry_rows else "")
            + f", {light} identical apart from those and clean.py's light edits"
            + (f" ({', '.join(light_rows)})" if light_rows else "") + f", {len(bad)} different"
            + (f" ({', '.join(bad)})" if bad else "") + ". "
            + (f"Rows {' and '.join(replaced)} hold \"{clean.REPLACED_TEXT}\" in place of the prompt and are not "
               "compared. " if replaced else "")
            + f"{first_n} {'prompt was' if first_n == 1 else 'prompts were'} edited after posting; the text as first "
            f"posted matches the first revision in the record in {first_ok} of {first_n}.", "",
            "Markers in the prompts: " + (", ".join(f"`{m}` {c}" for m, c in markers.most_common())
                                                 if markers else "none") + ".", "",
            f"{len(no_text)} rows have no prompt item in the record, so there is no text to compare: "
            + "; ".join(f"{tool} {', '.join(rows)}" for tool, rows in no_text_by_tool.items())
            + ". Their requests are described from the files, commits or timeline instead.", ""]

    # Edison queries: the text shown against the committed file it was read from, and against the ESI.
    acbo_repo = sys.argv[sys.argv.index("--acbo-repo") + 1] if "--acbo-repo" in sys.argv else "/tmp/acbo"
    page = open(os.path.join(HERE, "build/ai-history.html"), encoding="utf-8").read()
    e_n = e_ok = e_shown = 0
    e_bad, e_none, e_entries = [], [], []
    for t in S.read_jsonl(os.path.join(data, "edison-tasks.jsonl")):
        q = t["query"]
        if not q:
            e_none.append(t["task_id"][:8])
            continue
        e_n += 1
        path = t["query_source"].split(" (")[0]
        try:
            text = subprocess.run(["git", "-C", acbo_repo, "show", f"{t['branch']}:{path}"], capture_output=True,
                                  text=True, check=True).stdout
        except subprocess.CalledProcessError:
            e_bad.append(f"{t['task_id'][:8]} (source file not found)")
            continue
        if "Question:" in t["query_source"]:
            m = re.match(r"\s*Question:\s*(.+?)\s*(?:\n\s*\n|$)", text, re.S)
            cands = [m.group(1)] if m else []
        else:
            cands = script_strings(text)
        if any(same_apart_from_markers(q, c) for c in cands):
            e_ok += 1
        elif any(same_apart_from_markers(q, clean.drop_entries(c)) for c in cands):
            e_ok += 1
            e_entries.append(t["task_id"][:8])
        else:
            e_bad.append(t["task_id"][:8])
        if html.escape(q) in page:
            e_shown += 1
        else:
            e_bad.append(f"{t['task_id'][:8]} (not shown in the ESI as the files give it)")
    out += [f"Edison queries: {e_n} tasks have a query in their files; {e_ok} match the committed file they were read "
            "from (the answer file's `Question:` line, as Edison recorded it, or a string in the script that sent the "
            f"task), apart from marked omissions and markers, and the ESI shows {e_shown} of {e_n} as the files "
            "give them. "
            + (f"Of the matches, {', '.join(e_entries)} also {'differs' if len(e_entries) == 1 else 'differ'} by a "
               "list entry clean.py leaves out (a project lead and repository in a list of projects). "
               if e_entries else "")
            + (f"No query in the files: {', '.join(e_none)}. " if e_none else "")
            + (f"Problems: {', '.join(e_bad)}." if e_bad else "No problems."), ""]

    # ------------------------------------------------------------------ 3. links
    repos = "|".join(re.escape(r) for r in (S.ACBO, S.BYU))
    forms = {
        "repository": rf"https://github\.com/(?:{repos})",
        "issue": rf"https://github\.com/(?:{repos})/issues/\d+",
        "pull request": rf"https://github\.com/(?:{repos})/pull/\d+",
        "comment": rf"https://github\.com/(?:{repos})/(?:issues|pull)/\d+#issuecomment-\d+",
        "review comment": rf"https://github\.com/(?:{repos})/pull/\d+#discussion_r\d+",
        "review": rf"https://github\.com/(?:{repos})/pull/\d+#pullrequestreview-\d+",
        "commit": rf"https://github\.com/(?:{repos})/commit/[0-9a-f]{{7,40}}",
        "file at a commit": rf"https://github\.com/(?:{repos})/blob/[0-9a-f]{{7,40}}/[\w./%-]+",
        "Actions run": rf"https://github\.com/(?:{repos})/actions/runs/\d+",
    }
    links = []
    for r in table:
        links += [r[c] for c in ("github_link", "next_comment_url") if r[c]]
    for name in ("build/ai-history.html", "zenodo/ESI_AI_History_Outputs.html"):
        doc = open(os.path.join(HERE, name), encoding="utf-8").read()
        doc = re.sub(r"<pre[^>]*>[\s\S]*?</pre>", "", doc)   # quoted text keeps the links it was posted with
        links += [u.replace("&amp;", "&") for u in re.findall(r'href="(https://github\.com/[^"]+)"', doc)]
    kinds, odd = Counter(), []
    for u in links:
        k = next((k for k, rx in forms.items() if re.fullmatch(rx, u)), None)
        if k:
            kinds[k] += 1
        else:
            odd.append(u)
    uniq = sorted(set(links) - set(odd))
    sample = random.Random(SEED).sample(uniq, min(live_n, len(uniq)))
    token = os.environ.get("GH_TOKEN", "")

    def api(path):
        h = {"Accept": "application/vnd.github+json", "User-Agent": "esi-link-check"}
        if token:
            h["Authorization"] = f"Bearer {token}"
        try:
            with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=h),
                                        timeout=30) as resp:
                return resp.status, json.load(resp)
        except urllib.error.HTTPError as e:
            return e.code, None

    results = []
    for u in sample:
        m = re.match(r"https://github\.com/([^/]+/[^/]+)/(issues|pull|commit|blob|actions/runs)/([^#]+)(?:#(.*))?$", u)
        repo, kind, rest, frag = m.groups()
        ok, how = False, ""
        if kind in ("issues", "pull"):
            num = int(rest)
            st, js = api(f"/repos/{repo}/issues/{num}")
            is_pr = bool(js and "pull_request" in js)
            form_ok = st == 200 and is_pr == (kind == "pull")
            if frag and frag.startswith("issuecomment-"):
                st2, js2 = api(f"/repos/{repo}/issues/comments/{frag.split('-', 1)[1]}")
                ok = form_ok and st2 == 200 and js2["issue_url"].endswith(f"/issues/{num}")
                how = f"comment {st2}" + (f", on #{num}" if ok else "")
            elif frag and frag.startswith("discussion_r"):
                st2, js2 = api(f"/repos/{repo}/pulls/comments/{frag[len('discussion_r'):]}")
                ok = form_ok and st2 == 200 and js2["pull_request_url"].endswith(f"/pulls/{num}")
                how = f"review comment {st2}" + (f", on #{num}" if ok else "")
            elif frag and frag.startswith("pullrequestreview-"):
                st2, _ = api(f"/repos/{repo}/pulls/{num}/reviews/{frag.split('-', 1)[1]}")
                ok = form_ok and st2 == 200
                how = f"review {st2}, on #{num}"
            else:
                ok = form_ok
                how = f"{'pull request' if is_pr else 'issue'} {st}"
        elif kind == "commit":
            st, js = api(f"/repos/{repo}/commits/{rest}")
            ok = st == 200 and js["sha"].startswith(rest)
            how = f"commit {st}"
        elif kind == "blob":
            sha, path = rest.split("/", 1)
            st, _ = api(f"/repos/{repo}/contents/{path}?ref={sha}")
            ok = st == 200
            how = f"file {st}"
        else:
            st, _ = api(f"/repos/{repo}/actions/runs/{rest}")
            ok = st == 200
            how = f"run {st}"
        try:
            req = urllib.request.Request(u.split("#")[0], headers={"User-Agent": "esi-link-check"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                page = resp.status
        except urllib.error.HTTPError as e:
            page = e.code
        results.append((u, bool(ok) and page == 200, how, page))
    passed = sum(1 for r in results if r[1])
    out += ["## 3. Links", "",
            f"{len(links)} GitHub links written by the builder: the session table's request and next-comment links, "
            "and every link in the ESI and the companion file outside quoted text (prompts and outputs keep the "
            "links they were posted with). By form: " + ", ".join(f"{k} {c}" for k, c in kinds.most_common()) + ". "
            + (f"Unexpected forms ({len(odd)}): " + ", ".join(sorted(set(odd))) + "." if odd
               else "None has an unexpected form."), "",
            f"Live test of {len(sample)} distinct links drawn at random (seed {SEED}): the page answers HTTP 200, "
            "and the GitHub API finds the issue, pull request, comment, review, commit or file the link points to "
            "(for an issue or pull request, that the link uses the matching `/issues/` or `/pull/` path; for a "
            f"comment or review, that it belongs to that thread). **{passed} of {len(results)} pass.**", "",
            "| Link | Pass | GitHub API | Page |", "| --- | --- | --- | --- |"]
    out += [f"| {u} | {'yes' if ok else '**no**'} | {how} | {page} |" for u, ok, how, page in results]
    out.append("")

    # ------------------------------------------------------------------ 4. GPT-4o
    acbo_repo = sys.argv[sys.argv.index("--acbo-repo") + 1] if "--acbo-repo" in sys.argv else "/tmp/acbo"

    def words(t):
        return re.findall(r"[a-z0-9]+", (t or "").lower())

    def grams(ws, k):
        return {tuple(ws[i:i + k]) for i in range(len(ws) - k + 1)}

    summ = S.read_jsonl(os.path.join(data, "summaries.jsonl"))
    raw_by = {}
    for r in summ:
        if r["kind"] == "raw":
            raw_by.setdefault(r["commit"][:7], {})[r["project_number"]] = r["summary"]
    edited = {r["project_number"]: r["summary"] for r in summ if r["kind"] == "edited"}
    first, final = raw_by.get("8e196c4", {}), raw_by.get("a8f8042", {})
    rows4, total6 = [], 0
    for pn in sorted(first):
        g, e, f = words(first[pn]), words(edited.get(pn)), words(final.get(pn))
        if not g:
            rows4.append(f"| {pn} | (draft failed, empty) | | |")
            continue
        only6 = (grams(g, 6) & grams(e, 6)) - grams(f, 6)
        only4 = (grams(g, 4) & grams(e, 4)) - grams(f, 4)
        total6 += len(only6)
        rows4.append(f"| {pn} | {len(g)} words | {len(only6)} | {len(only4)}"
                     + (": " + "; ".join(" ".join(x) for x in sorted(only4)) if only4 else "") + " |")
    out += ["## 4. GPT-4o text in the summaries", "",
            "The first drafts (commit 8e196c4, made with GPT-4o according to the description of AC-BO PR #159) "
            "against the edited summaries the manuscript prints (`_projects/json_summaries/` at 9c09b44) and the "
            "final raw output of the later model (commit a8f8042). A run of words that a GPT-4o draft shares with "
            "the edited text but that the later model's draft does not contain would be GPT-4o text that survived. "
            f"**Runs of six or more words of that kind: {total6}.**", "",
            "| Project | GPT-4o draft | 6-word runs shared with the edited text only through the GPT-4o draft "
            "| 4-word runs of that kind |", "| --- | --- | --- | --- |"] + rows4 + [
            "", "Four-word runs of that kind are common technical phrases, not sentences carried over.", ""]
    # The second-round drafts (99d6af9) record no model and came before the switch to Sonnet, so they may also be
    # GPT-4o; the third round (cea1424) is the first Sonnet round. The same test on both:
    later = []
    for c in ("99d6af9", "cea1424"):
        n6 = sum(len((grams(words(t), 6) & grams(words(edited.get(pn)), 6)) - grams(words(final.get(pn)), 6))
                 for pn, t in raw_by.get(c, {}).items())
        later.append(f"{c} ({len(raw_by.get(c, {}))} drafts): {n6}")
    out += ["The same test on the drafts of the next two commits, 99d6af9 (\"made the prompt more technical\"; its "
            "model is not recorded, and it came before the switch to Sonnet) and cea1424 (\"switched to sonnet\"), "
            "gives these counts of six-word runs: " + "; ".join(later) + ".", ""]

    # ------------------------------------------------------------------ 5. cleaning
    outputs = [export, S.read_jsonl(os.path.join(zen, "ESI_AI_History_Outputs.jsonl")), prompts,
               S.read_jsonl(os.path.join(data, "edison-tasks.jsonl")), summ,
               [open(os.path.join(HERE, "build/ai-history.html"), encoding="utf-8").read(),
                open(os.path.join(zen, "ESI_AI_History_Outputs.html"), encoding="utf-8").read(),
                open(os.path.join(zen, "sessions.csv"), encoding="utf-8").read(),
                open(os.path.join(data, "commits.tsv"), encoding="utf-8").read()]]
    left = []
    for o in outputs:
        for t in clean.strings(o):
            left += clean.leftovers(t)
    omitted = sum(len(re.findall(re.escape(clean.OMITTED), t)) for t in clean.strings(export))
    out += ["## 5. Cleaning", "",
            f"`clean.leftovers` on the thread export, the companion file, the prompts, the Edison tasks, the "
            f"summaries, the ESI page, the session table and the commit list: {len(left)} listed name tokens, old "
            "markers or texts that a light edit replaces left" + (": " + "; ".join(left[:10]) if left else "") + ". "
            f"The thread export holds {len(export)} records, with `{clean.OMITTED}` {omitted} times (edit records "
            "included). The search of every final file, with each hit explained, is in `../search-results.md`, and "
            "the search of the Zenodo folder and the ESI zip for the light edits in `../search-results-zenodo.md`.", ""]

    # ------------------------------------------------------------------ 6. author count
    traj = json.loads(subprocess.run(
        ["git", "-C", acbo_repo, "show", "7e2aca6:outputs/participant_trajectories/trajectories.json"],
        capture_output=True, text=True, check=True).stdout)["records"]
    cur = [r for r in traj if not clean.name_spans(r["name"])]
    st = [r for r in cur if r["student_2024"] is True]
    deg = Counter(r["stage_2024"] for r in st)
    phd, ms, ug = deg["phd_student"], deg["masters_student"], deg["undergrad"]
    later_out = [r for r in cur if r["bo_after"]]
    st_out = [r for r in st if r["bo_after"]]
    conf = Counter(r["confidence"] for r in cur)
    ment = sum(1 for r in cur if r["hackathon_mention"])
    post = re.compile(r"(?i)\bto (?:an? )?(?:independent )?(?:assistant professor|associate professor|professor"
                      r"|group leader)")
    fac = sum(1 for r in cur if post.search(r["transition"] or ""))

    def pct(a, b):
        return round(100 * a / b)

    expected = [
        f"{len(st)} of the {len(cur)} co-authors ({pct(len(st), len(cur))} percent) were students at hackathon time: "
        f"{phd} PhD, {ms} master's, {ug} undergrad, {len(st) - phd - ms - ug} ambiguous.",
        f"{len(later_out)} of {len(cur)} ({pct(len(later_out), len(cur))} percent) have at least one post-April-2024",
        f"For the students it is {len(st_out)} of {len(st)} ({pct(len(st_out), len(st))} percent)",
        f"{conf['high']} of {len(cur)} records are high confidence, {conf['medium']} medium, {conf['low']} low",
        f"- {fac} cohort members took faculty or group-leader posts since the event:",
        f"{ment} co-authors explicitly mention the hackathon publicly",
        f"{len(cur)} per-person before/after records",
    ]
    reply = next(r["body"] for r in export if r.get("id") == 5348017006 and r["kind"] == "issue_comment")
    m = re.search(r"^- (\d+) cohort members took faculty or group-leader posts since the event: (.+)$", reply, re.M)
    listed = len(re.findall(r"\([^)]*\)", m.group(2))) if m else None
    zpath = os.path.join(HERE, "..", "manuscript", "BO_Hackathon_Manuscript_Revised_LaTeX_source_v3.zip")
    tex = zipfile.ZipFile(zpath).read("main.tex").decode("utf-8")
    ms6 = re.search(r"Of the (\d+) paper co-authors, (\d+) \((\d+)\\%\) were students[^.]*?(\d+) \((\d+)\\%\) had a "
                    r"publicly visible[^.]*?including (\d+) of the (\d+) students \((\d+)\\%\)", tex)
    got = tuple(int(x) for x in ms6.groups()) if ms6 else None
    want = (len(cur), len(st), pct(len(st), len(cur)), len(later_out), pct(len(later_out), len(cur)), len(st_out),
            len(st), pct(len(st_out), len(st)))
    edison = next(t for t in S.read_jsonl(os.path.join(data, "edison-tasks.jsonl")) if t["task_id"].startswith("3ca67d53"))
    rows_ed = [ln for ln in edison["answer"].split("\n") if ln.startswith("|") and not re.match(r"\|\s*-", ln)]
    out += ["## 6. Author count", "",
            f"`trajectories.json` (AC-BO 7e2aca6) holds {len(traj)} records, one per author of August 2026. Leaving "
            f"out the records of the people who are no longer authors (by `clean.name_spans`) leaves {len(cur)}, the "
            f"paper's author count. Recomputed for those {len(cur)}: {len(st)} were students in April 2024 "
            f"({pct(len(st), len(cur))}%: {phd} PhD, {ms} master's, {ug} undergraduate, {len(st) - phd - ms - ug} "
            f"other), {len(later_out)} have a later output ({pct(len(later_out), len(cur))}%), {len(st_out)} of the "
            f"{len(st)} students do ({pct(len(st_out), len(st))}%), confidence {conf['high']} high, {conf['medium']} "
            f"medium and {conf['low']} low ({sum(conf.values())}), {fac} moved to a faculty or group-leader post, and "
            f"{ment} mention the hackathon publicly.", "",
            "The manuscript's Section VI (`main.tex` in the source zip) gives "
            + (f"{got[0]} co-authors, {got[1]} students ({got[2]}%), {got[3]} with a later output ({got[4]}%) and "
               f"{got[5]} of {got[6]} students ({got[7]}%): " if got else "no such sentence: ")
            + ("**the same.**" if got == want else "**different.**"), "",
            "The cleaned reply of the participant-trajectory session (AC-BO #172, comment 5348017006) states: "
            + "; ".join(f"\"{e}\" {'yes' if e in reply else '**no**'}" for e in expected) + ". "
            + (f"Its list of faculty and group-leader posts says {m.group(1)} and names {listed}"
               + (" (**the same**)." if m and str(listed) == m.group(1) == str(fac) else " (**different**).")
               if m else "Its list of faculty and group-leader posts was not found."), "",
            f"The Edison answer of task 3ca67d53 states the author count as {'124' if ' 124 co-authors' in edison['answer'] else 'something else'}"
            f", and its table of authors with traceable activity has {len(rows_ed) - 1} rows, with no count of them "
            "in the text.", ""]
    print("\n".join(out))


if __name__ == "__main__":
    main()
