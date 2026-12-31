"""prep_grade.py <task> <cond> [<cond> ...]  -> /tmp/grade/<task>/{A,B,...}/ + README.md; key in /tmp/evals-private/keys/"""
import json, os, random, shutil, sys
task, conds = sys.argv[1], sys.argv[2:]
rows = [l.split("\t") for l in open("/tmp/evals-private/map.tsv").read().split("\n") if l.strip()]
latest = {}
for rid, t, c in rows:
    if t == task:
        latest[c] = rid
dst = f"/tmp/grade/{task}"
shutil.rmtree(dst, ignore_errors=True)
os.makedirs(dst)
letters = list("ABCDEFG")[:len(conds)]
random.shuffle(letters)
key = {}
for c, L in zip(conds, letters):
    rid = latest[c]
    shutil.copytree(f"/tmp/work/{rid}", f"{dst}/{L}",
                    ignore=shutil.ignore_patterns("TASK.md", "venv", ".venv", "__pycache__", "*.pyc", ".cache"))
    key[L] = {"cond": c, "run": rid}
json.dump(key, open(f"/tmp/evals-private/keys/{task}.json", "w"), indent=1)
prompt = open(f"/tmp/evals/tasks/{task}/prompt.md").read()
crit = open(f"/tmp/evals-private/criteria/{task}.md").read()
open(f"{dst}/README.md", "w").write(
    "# Grading packet\n\n## The task each agent was given\n\n" + prompt +
    f"\n\nThe original input files are in /tmp/evals/tasks/{task}/fixtures/. Each folder here ({', '.join(sorted(letters))}) "
    "is one agent's working folder at the end, inputs included.\n\n## Criteria\n\n" + crit)
print(dst, sorted(key.items()))
