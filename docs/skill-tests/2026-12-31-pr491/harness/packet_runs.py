"""packet_runs.py <task> <name> <label=rid> ...: blind packet /tmp/grade/<name>/ from explicit runs; key in keys/<name>.json"""
import json, os, random, shutil, sys
task, name, pairs = sys.argv[1], sys.argv[2], [a.split("=") for a in sys.argv[3:]]
dst = f"/tmp/grade/{name}"
shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
letters = list("ABCDEFG")[:len(pairs)]; random.shuffle(letters)
key = {}
for (cond, rid), L in zip(pairs, letters):
    shutil.copytree(f"/tmp/work/{rid}", f"{dst}/{L}", ignore=shutil.ignore_patterns("TASK.md", "venv", ".venv", "__pycache__", "*.pyc", ".cache"))
    key[L] = {"cond": cond, "run": rid}
json.dump(key, open(f"/tmp/evals-private/keys/{name}.json", "w"), indent=1)
prompt = open(f"/tmp/evals/tasks/{task}/prompt.md").read()
crit = open(f"/tmp/evals-private/criteria/{task}.md").read()
open(f"{dst}/README.md", "w").write(
    "# Grading packet\n\n## The task each agent was given\n\n" + prompt +
    f"\n\nThe original input files are in /tmp/evals/tasks/{task}/fixtures/. Each folder here ({', '.join(sorted(letters))}) "
    "is one agent's working folder at the end, inputs included.\n\n## Criteria\n\n" + crit)
print(dst, sorted(L for L in key))
