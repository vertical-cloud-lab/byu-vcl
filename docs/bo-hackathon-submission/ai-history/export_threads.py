#!/usr/bin/env python3
"""Export the GitHub threads behind the BO Hackathon paper's AI use, in the conversation archive's format.

  export_threads.py collect RAW_DIR          GitHub API -> RAW_DIR/*.jsonl, unredacted (keep it outside the repo)
  export_threads.py redact RAW_DIR OUT_DIR   -> OUT_DIR/acbo-conversations.jsonl.gz, byu-vcl-threads.jsonl.gz,
                                                acbo-pr-commits.json

Records are built by conversations-archive/conversations.py: collect() for the AC-BO repository (the whole
repository is read; the threads in ACBO_THREADS are kept) and its record builders for the byu-vcl threads in
BYU_THREADS. Each line therefore has the same fields as conversations-YEAR.jsonl.gz in the byu-vcl
conversation record on Zenodo (kind, repo, number, captured, id, node_id, user, body, timestamps, url; edit
records hold a body's full text at each revision).

Redaction, in order: the archive's own pass (its patterns, then gitleaks if installed), then redact.py (the
two people who asked to be taken off the paper, private links, contact details). Env: GH_TOKEN.
"""
from __future__ import annotations

import gzip
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("conversations", ROOT / "conversations-archive" / "conversations.py")
conv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(conv)
sys.path.insert(0, str(HERE))
import redact  # noqa: E402

ACBO = "AC-BO-Hackathon/ac-bo-hackathon.github.io"
BYU = "vertical-cloud-lab/byu-vcl"
# AC-BO threads 159 to 182 are every thread opened after the 2024 event (the 2024 ones, 2 to 158, are the
# participants' project-page pull requests; none asks an AI tool for anything, which build_ai_history.py checks).
ACBO_THREADS = set(range(159, 183))
# byu-vcl threads that worked on this paper (search of byu-vcl for the paper's names; see the SI's coverage list).
BYU_THREADS = [113, 185, 186, 612]


def write_jsonl(path: pathlib.Path, recs: list[dict]) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")


def read_jsonl(path: pathlib.Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def thread_records(repo: str, n: int) -> list[dict]:
    """One thread, with the archive's record builders (what collect() would store for it)."""
    recs = []
    issue = conv.gh("GET", f"/repos/{repo}/issues/{n}").json()
    recs.append(conv.rec_issue(issue))
    recs += [conv.rec_comment(c) for c in conv.pages(f"/repos/{repo}/issues/{n}/comments", {})]
    if issue.get("pull_request"):
        recs += [conv.rec_review(v, n) for v in conv.pages(f"/repos/{repo}/pulls/{n}/reviews", {})]
        recs += [conv.rec_review_comment(c) for c in conv.pages(f"/repos/{repo}/pulls/{n}/comments", {})]
    for e in conv.pages(f"/repos/{repo}/issues/{n}/events", {}):
        r = conv.rec_event(e)
        r["number"] = n
        recs.append(r)
    edited = [r["node_id"] for r in recs if r.get("node_id") and (
        r["kind"] == "review" or (r.get("updated_at") or "") > (r.get("created_at") or ""))]
    for nid, edits in conv.edit_history(edited).items():
        for ed in edits:
            recs.append({"kind": "edit", "node_id": nid, "edited_at": ed.get("editedAt"),
                         "created_at": ed.get("createdAt"), "editor": conv._login(ed.get("editor")),
                         "deleted_at": ed.get("deletedAt"), "deleted_by": conv._login(ed.get("deletedBy")),
                         "text": ed.get("diff")})
    for r in recs:
        r["repo"], r["captured"] = repo, conv.NOW
    return recs


def pr_commits(repo: str, numbers: list[int]) -> dict:
    out = {}
    for n in numbers:
        out[str(n)] = [{"sha": c["sha"], "author": (c.get("author") or {}).get("login") or c["commit"]["author"]["name"],
                        "date": c["commit"]["author"]["date"], "committer": (c.get("committer") or {}).get("login"),
                        "message": c["commit"]["message"]}
                       for c in conv.pages(f"/repos/{repo}/pulls/{n}/commits", {})]
    return out


def cmd_collect(raw: pathlib.Path) -> None:
    raw.mkdir(parents=True, exist_ok=True)
    recs, _, done = conv.collect(ACBO, {})
    if not done:
        sys.exit("AC-BO collection ran out of time")
    write_jsonl(raw / "acbo-all.jsonl", recs)
    keep_nodes = {r.get("node_id") for r in recs if r.get("number") in ACBO_THREADS and r["kind"] != "edit"}
    kept = [r for r in recs if (r.get("number") in ACBO_THREADS and r["kind"] != "edit")
            or (r["kind"] == "edit" and r.get("node_id") in keep_nodes)]
    write_jsonl(raw / "acbo.jsonl", kept)
    prs = sorted(r["number"] for r in kept if r["kind"] == "pull_request")
    (raw / "acbo-pr-commits.json").write_text(json.dumps(pr_commits(ACBO, prs), indent=1), encoding="utf-8")
    byu = []
    for n in BYU_THREADS:
        byu += thread_records(BYU, n)
    write_jsonl(raw / "byu-vcl.jsonl", byu)
    print(f"AC-BO: {len(recs)} records in all, {len(kept)} kept ({len(prs)} pull requests); byu-vcl: {len(byu)}")


def cmd_redact(raw: pathlib.Path, out: pathlib.Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    with tempfile.TemporaryDirectory() as td:
        for src, dst in (("acbo.jsonl", "acbo-conversations.jsonl.gz"), ("byu-vcl.jsonl", "byu-vcl-threads.jsonl.gz")):
            recs, counts = conv.scrub(read_jsonl(raw / src), pathlib.Path(td), src)
            recs = [redact.record(r, counts) for r in recs]
            report[dst] = counts
            with gzip.open(out / dst, "wt", encoding="utf-8", compresslevel=9) as fh:
                for r in recs:
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    commits = json.loads((raw / "acbo-pr-commits.json").read_text(encoding="utf-8"))
    counts = {}
    for lst in commits.values():
        for c in lst:
            c["message"] = redact.text(conv.redact(c["message"], counts), counts)
            c["author"] = redact.text(c["author"] or "", counts)
    report["acbo-pr-commits.json"] = counts
    (out / "acbo-pr-commits.json").write_text(json.dumps(commits, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "redaction-counts.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=1, sort_keys=True))


if __name__ == "__main__":
    if sys.argv[1:2] == ["collect"]:
        cmd_collect(pathlib.Path(sys.argv[2]))
    elif sys.argv[1:2] == ["redact"]:
        cmd_redact(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))
    else:
        sys.exit(__doc__)
