#!/usr/bin/env python3
"""Export the AI-drafted project summaries, raw and edited, to data/summaries.jsonl.

  python3 -I export_summaries.py AC-BO-CLONE data/summaries.jsonl

Raw: every project_video_summaries/project_N.json that the four January 2025 commits of PR #159 added or
changed, as each commit left it (the drafts and the final raw output). Edited: every
_projects/json_summaries/project_N.json at REVISION (the head of PR #171, which the manuscript prints), with
the list of commits that changed it. Text is cleaned like the conversation records (clean.py).
"""
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clean as cl  # noqa: E402

# The four commits of PR #159 (M. Ansari, January 2025), in order. The script that called the model is not in
# the repository; these commits hold only its output.
SUMMARY_COMMITS = ["8e196c4", "99d6af9", "cea1424", "a8f8042"]
REVISION = "9c09b44"


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


def entry(kind, sha, path, raw):
    d = json.loads(raw)
    out = {"kind": kind, "commit": sha, "path": path, "project_number": d.get("project_number"),
           "project_name": cl.text(d.get("project_name") or ""),
           "video_url": d.get("video_url") or "", "status": d.get("status") or "",
           "summary": cl.text(d.get("summary") or "")}
    if d.get("error"):
        out["error"] = d["error"]
    return out


def main(repo, out):
    rows = []
    for short in SUMMARY_COMMITS:
        sha = git(repo, "rev-parse", short).strip()
        date = git(repo, "log", "-1", "--format=%aI", sha).strip()
        for line in git(repo, "diff-tree", "--no-commit-id", "--name-status", "-r", sha).splitlines():
            status, path = line.split("\t", 1)
            if not path.startswith("project_video_summaries/") or status not in "AM":
                continue
            e = entry("raw", sha, path, git(repo, "show", f"{sha}:{path}"))
            e.update({"change": {"A": "added", "M": "changed"}[status], "commit_date": date})
            rows.append(e)
    rev = git(repo, "rev-parse", REVISION).strip()
    for path in git(repo, "ls-tree", "--name-only", rev, "_projects/json_summaries/").split():
        e = entry("edited", rev, path, git(repo, "show", f"{rev}:{path}"))
        hist = []
        for line in git(repo, "log", "--full-history", "--format=%H%x1f%aI%x1f%an%x1f%s", rev, "--",
                        path).splitlines():
            sha, date, author, subject = line.split("\x1f")
            if sha.startswith(cl.DROP_COMMITS):
                continue
            if sha.startswith(cl.OMIT_COMMIT_MESSAGE):
                subject = cl.OMITTED
            hist.append({"sha": sha, "date": date, "author": cl.text(author), "subject": cl.text(subject)})
        e["history"] = hist[::-1]
        rows.append(e)
    rows.sort(key=lambda r: (r["kind"] != "raw", r.get("commit_date", ""), r["project_number"] or 0))
    with open(out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{sum(r['kind'] == 'raw' for r in rows)} raw files, {sum(r['kind'] == 'edited' for r in rows)} edited")


if __name__ == "__main__":
    main(*sys.argv[1:3])
