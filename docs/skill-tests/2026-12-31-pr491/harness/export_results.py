"""export_results.py <out_dir>: write each blind grader's report with its key (which folder was which condition)."""
import json, os, sys
P = "/tmp/evals-private"
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rounds = {
 "vr1": ["vr1_final", "vr1_rerun"], "vr2": ["vr2_round1", "vr2_final"],
 "vr3": ["vr3_round1", "vr3_round2", "vr3_final", "vr3_rerun"],
 "fd1": ["fd1_final", "fd1_4way"], "fd2": ["fd2_final", "fd2_4way"], "fd3": ["fd3_final", "fd3_4way"],
 "cr1": ["cr1_final", "cr1_4way"], "cr2": ["cr2_final", "cr2_4way"],
}
label = {"none": "no skill", "v0": "as first committed on the PR (f0f6ca2)", "v1": "rewrite v1",
         "v2": "revision v2", "v3": "revision v3",
         "none_b": "no skill, second run", "final": "the committed text (58dcb6b)"}
for task, keys in rounds.items():
    for i, key in enumerate(keys, 1):
        kp, sp = f"{P}/keys/{key}.json", f"{P}/scores_{key}.md"
        if not (os.path.exists(kp) and os.path.exists(sp)):
            print("skip", key); continue
        k = json.load(open(kp))
        head = [f"# {task}, blind grade {i}", "", "Key (the grader did not see this):", ""]
        head += [f"- Folder {L}: {label[v['cond']]}" for L, v in sorted(k.items())]
        head += ["", "---", ""]
        open(f"{OUT}/{task}-grade{i}.md", "w").write("\n".join(head) + open(sp).read())
        print("wrote", f"{task}-grade{i}.md")
