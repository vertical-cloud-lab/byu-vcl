#!/usr/bin/env python3
"""Collect the Edison Scientific tasks behind the paper from every branch of the AC-BO repository.

  python3 -I export_edison.py AC-BO-CLONE data/edison-tasks.jsonl

A task is a task id in a task-id file (edison_output/*task_ids.json, edison_output/followon/task_ids.json,
outputs/*/_task_id.json). For each one this records the answer file next to it (<key>_answer.md), the query
as the submitting script states it, the job name, and the commit that first added the task-id file. Queries
are read from the scripts with Python's ast module, without running them: a module-level string constant, or
an f-string built from such constants. A part filled in only at run time is shown in braces and noted. The
text is cleaned with the archive's patterns and clean.py, like the conversation records.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import clean as cl  # noqa: E402

_spec = importlib.util.spec_from_file_location("transcripts", ROOT / "transcripts-archive" / "transcripts.py")
tr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tr)

TASK_FILE = re.compile(r"(^|/)(?:[\w-]*task_ids\.json|_task_id\.json)$")
SCRIPT_FOR = {  # task-id file name -> the script that writes it (stated in each script's docstring)
    "edison_output/task_ids.json": "scripts/edison_suggest_reviewers.py",
    "edison_output/reviewer_feedback_task_ids.json": "scripts/edison_reviewer_feedback.py",
    "edison_output/followon/task_ids.json": "scripts/edison_followon_search.py",
    "edison_output/llm_bo_interplay_task_ids.json": "scripts/edison_llm_bo_interplay.py",
    "edison_output/bo_gui_tools_task_ids.json": "scripts/edison_bo_gui_tools.py",
}


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


def show(repo, ref, path):
    try:
        return git(repo, "show", f"{ref}:{path}")
    except subprocess.CalledProcessError:
        return None


class Consts:
    """Module-level string constants of a script, evaluated without running it."""

    def __init__(self, src: str):
        self.tree = ast.parse(src)
        self.values: dict[str, str] = {}
        self.runtime: set[str] = set()
        for node in self.tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                v = self.eval(node.value)
                if isinstance(v, str):
                    self.values[node.targets[0].id] = v

    def eval(self, n):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            return n.value
        if isinstance(n, ast.Name):
            if n.id in self.values:
                return self.values[n.id]
            self.runtime.add(n.id)
            return "{" + n.id + "}"
        if isinstance(n, ast.JoinedStr):
            out = []
            for v in n.values:
                if isinstance(v, ast.Constant):
                    out.append(str(v.value))
                elif isinstance(v, ast.FormattedValue):
                    inner = self.eval(v.value)
                    if not isinstance(inner, str):
                        inner = "{" + ast.unparse(v.value) + "}"
                        self.runtime.add(ast.unparse(v.value))
                    out.append(inner)
            return "".join(out)
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
            a, b = self.eval(n.left), self.eval(n.right)
            if isinstance(a, str) and isinstance(b, str):
                return a + b
        return None

    def jobs(self):
        """{task key: (job name or None, query text)} from dict literals, plus TaskRequest(name=..., query=NAME)."""
        out, by_query_name = {}, {}
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", "")) == "TaskRequest":
                kw = {k.arg: k.value for k in node.keywords}
                job = kw.get("name")
                job = job.attr if isinstance(job, ast.Attribute) else None
                q = kw.get("query")
                if isinstance(q, ast.Name):
                    by_query_name[q.id] = job
                by_query_name.setdefault("*", job)
            if isinstance(node, ast.Dict):
                for k, v in zip(node.keys, node.values):
                    if not (isinstance(k, ast.Constant) and isinstance(k.value, str)):
                        continue
                    job, qnode = None, v
                    if isinstance(v, ast.Tuple) and len(v.elts) == 2:
                        job = v.elts[0].attr if isinstance(v.elts[0], ast.Attribute) else None
                        qnode = v.elts[1]
                    text = self.eval(qnode)
                    if isinstance(text, str) and len(text) > 80:
                        qname = qnode.id if isinstance(qnode, ast.Name) else None
                        out[k.value] = (job, text, qname)
        for name, text in self.values.items():
            if name.endswith("_QUERY"):
                key = name[:-6].lower()
                out.setdefault(key, (None, text, name))
        final = {}
        for key, (job, text, qname) in out.items():
            final[key] = (job or by_query_name.get(qname) or by_query_name.get("*"), text)
        return final


def clean(t: str) -> str:
    if not t:
        return t
    return cl.text(tr.redact_text(t, {}))


def main(repo: str, out: str) -> None:
    repo = pathlib.Path(repo)
    branches = [b for b in git(repo, "branch", "-r", "--format=%(refname:short)").split() if not b.endswith("/HEAD")
                and b != "origin"]
    # main first, then the revision branch (PR 171), then the rest, so a task first committed on a commit that
    # several branches share is listed under the branch people work from
    branches.sort(key=lambda b: (b != "origin/main", not b.startswith("origin/copilot/address-dd"), b))
    tasks: dict[str, dict] = {}
    for br in branches:
        for path in git(repo, "ls-tree", "-r", "--name-only", br).split("\n"):
            if not TASK_FILE.search(path):
                continue
            raw = show(repo, br, path)
            try:
                data = json.loads(raw)
            except (TypeError, ValueError):
                continue
            if "task_id" in data:
                entries = {data.get("purpose") or pathlib.Path(path).parent.name: data["task_id"]}
                single = data
            else:
                entries, single = {k: v for k, v in data.items() if isinstance(v, str)}, None
            log = git(repo, "log", "--diff-filter=A", "--format=%H %aI %an", br, "--", path).strip().split("\n")
            first = log[-1].split(" ", 2) if log and log[-1] else ["", "", ""]
            blob_commit = git(repo, "log", "-1", "--format=%H", br, "--", path).strip()
            script = SCRIPT_FOR.get(path)
            consts = None
            if script:
                src = show(repo, br, script)
                consts = Consts(src) if src else None
            jobs = consts.jobs() if consts else {}
            folder = str(pathlib.PurePosixPath(path).parent)
            for key, tid in entries.items():
                if tid in tasks:
                    tasks[tid]["files"].append({"path": path, "branch": br, "commit": blob_commit})
                    if first[1] and first[1] < tasks[tid]["first_commit_date"]:
                        tasks[tid].update(first_commit=first[0], first_commit_date=first[1],
                                          first_commit_author=first[2], branch=br)
                    continue
                answer_path = None
                if single:
                    cand = [p for p in git(repo, "ls-tree", "-r", "--name-only", br, folder + "/").split("\n")
                            if p.endswith("_answer.md")]
                    answer_path = cand[0] if cand else None
                else:
                    for cand in (f"{folder}/{key}_answer.md", f"{folder}/{key}.md"):
                        if show(repo, br, cand) is not None:
                            answer_path = cand
                            break
                answer = show(repo, br, answer_path) if answer_path else None
                job, query = jobs.get(key, (None, None))
                if single:
                    job = single.get("job") or job
                notes = []
                query_source = script if query else ""
                # Edison's own record of the query, when the answer file starts with it, is the text as submitted
                m = re.match(r"\s*Question:\s*(.+?)\s*(?:\n\s*\n|$)", answer or "", re.S)
                if m:
                    query, query_source = m.group(1), f"{answer_path} (its Question: line, as Edison recorded it)"
                elif consts and query and any("{" + r + "}" in query for r in consts.runtime):
                    notes.append("parts of the query in braces were filled in at run time")
                tasks[tid] = {
                    "task_id": tid, "key": key, "job": job or "", "branch": br,
                    "query": clean(query or ""), "query_source": query_source,
                    "answer": clean(answer or ""), "answer_source": answer_path or "",
                    "created_at": (single or {}).get("created", ""),
                    "first_commit": first[0], "first_commit_date": first[1], "first_commit_author": first[2],
                    "files": [{"path": path, "branch": br, "commit": blob_commit}]
                    + ([{"path": answer_path, "branch": br, "commit": git(repo, "log", "-1", "--format=%H", br, "--",
                                                                         answer_path).strip()}] if answer_path else [])
                    + ([{"path": script, "branch": br, "commit": git(repo, "log", "-1", "--format=%H", br, "--",
                                                                    script).strip()}] if script and consts else []),
                    "notes": notes,
                }
    cl.assert_clean(list(tasks.values()))
    with open(out, "w", encoding="utf-8") as fh:
        for t in sorted(tasks.values(), key=lambda t: (t["first_commit_date"], t["task_id"])):
            fh.write(json.dumps(t, ensure_ascii=False) + "\n")
    for t in sorted(tasks.values(), key=lambda t: t["first_commit_date"]):
        print(t["first_commit_date"][:16], t["task_id"][:8], f"{t['key'][:28]:28s}", f"{t['job'][:16]:16s}",
              "q" if t["query"] else "-", "a" if t["answer"] else "-", t["first_commit_author"], t["branch"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
