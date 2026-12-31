import json, os, re
P = "/tmp/evals-private"
rounds = [
 ("vr1","final","vr1_final","scores_vr1_final.md"),("vr1","rerun","vr1_rerun","scores_vr1_rerun.md"),
 ("vr2","r1","vr2_round1","scores_vr2_round1.md"),("vr2","final","vr2_final","scores_vr2_final.md"),
 ("vr3","r1","vr3_round1","scores_vr3_round1.md"),("vr3","r2","vr3_round2","scores_vr3_round2.md"),("vr3","final","vr3_final","scores_vr3_final.md"),("vr3","rerun","vr3_rerun","scores_vr3_rerun.md"),
 ("fd1","final","fd1_final","scores_fd1_final.md"),("fd1","4way","fd1_4way","scores_fd1_4way.md"),
 ("fd2","final","fd2_final","scores_fd2_final.md"),("fd2","4way","fd2_4way","scores_fd2_4way.md"),
 ("fd3","final","fd3_final","scores_fd3_final.md"),("fd3","4way","fd3_4way","scores_fd3_4way.md"),
 ("cr1","final","cr1_final","scores_cr1_final.md"),("cr1","4way","cr1_4way","scores_cr1_4way.md"),
 ("cr2","final","cr2_final","scores_cr2_final.md"),("cr2","4way","cr2_4way","scores_cr2_4way.md"),
]
for task, rnd, key, sc in rounds:
    if not (os.path.exists(f"{P}/keys/{key}.json") and os.path.exists(f"{P}/{sc}")):
        continue
    k = json.load(open(f"{P}/keys/{key}.json"))
    lines = open(f"{P}/{sc}").read().splitlines()
    tot = next(i for i,l in enumerate(lines) if re.match(r"^\|\s*\**Total", l))
    # header = nearest preceding line that starts a table and has letters
    j = tot
    while j > 0 and not (lines[j].startswith("|") and not lines[j-1].startswith("|")):
        j -= 1
    hdr = [c.strip().strip("*") for c in lines[j].strip("|").split("|")]
    vals = [c.strip().strip("*") for c in lines[tot].strip("|").split("|")]
    out = {}
    for h, v in zip(hdr[1:], vals[1:]):
        L = h.split()[-1] if h else h
        if L in k:
            m = re.search(r"([\d.]+)\s*/\s*(\d+)", v)
            out[k[L]["cond"]] = m.group(1) if m else v
    print(f"{task:4} {rnd:6} " + "  ".join(f"{c}={out.get(c,'-')}" for c in ["none","none_b","v0","v1","v2","v3","final"]))
