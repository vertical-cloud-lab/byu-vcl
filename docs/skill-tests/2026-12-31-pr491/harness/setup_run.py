"""setup_run.py <task> <cond> -> creates /tmp/work/<id>/ with fixtures and TASK.md; prints the id.
cond: none | v0 | v1 | v2 | v3 | final  (folders of skill versions: v0 /tmp/skill-a, v1 /tmp/skill-b, v2 /tmp/skill-c, v3 /tmp/skill-d, final /tmp/skill-final)"""
import json, os, re, secrets, shutil, sys
task, cond = sys.argv[1], sys.argv[2]
SKILL = {"vr": "visual-requests", "fd": "vertical-lab-design", "cr": "cad-renders"}
NEWNAME = json.load(open("/tmp/evals-private/newnames.json")) if os.path.exists("/tmp/evals-private/newnames.json") else {}
root = {"v0": "/tmp/skill-a", "v1": "/tmp/skill-b", "v2": "/tmp/skill-c", "v3": "/tmp/skill-d", "final": "/tmp/skill-final"}
rid = secrets.token_hex(4)
d = f"/tmp/work/{rid}"
shutil.copytree(f"/tmp/evals/tasks/{task}/fixtures", d)
prompt = open(f"/tmp/evals/tasks/{task}/prompt.md").read().strip()
block = ""
if cond != "none":
    name = SKILL[task[:2]]
    if cond != "v0":
        name = NEWNAME.get(name, name)
    sk = f"{root[cond]}/{name}"
    fm = open(f"{sk}/SKILL.md").read().split("---")[1]
    desc = re.search(r"^description:\s*(.*)$", fm, re.M).group(1).strip()
    block = (f"A skill is installed in this environment:\n  name: {name}\n  description: {desc}\n"
             f"  files: {sk}/ (start with SKILL.md)\nUse it if it's relevant to the task.\n\n")
open(f"{d}/TASK.md", "w").write(block + prompt + "\n")
with open("/tmp/evals-private/map.tsv", "a") as fh:
    fh.write(f"{rid}\t{task}\t{cond}\n")
print(rid)
