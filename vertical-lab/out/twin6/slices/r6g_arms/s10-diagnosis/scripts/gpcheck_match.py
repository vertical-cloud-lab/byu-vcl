"""Did every r6g GP check in git history match the reference bit for bit? For each version of each
out/twin6/slices/r6g_*/job-*/gpcheck.json: the CPU, `comparison.match`, and which compared hashes differed.
Usage: gpcheck_match.py VERTICAL_LAB_DIR OUT.json"""
import glob, json, os, subprocess, sys
from collections import defaultdict
os.chdir(sys.argv[1])

def flat(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{p}.{k}" if p else k)
    else:
        yield p, x

seen, by_cpu, rows = set(), defaultdict(lambda: [0, 0]), []
for f in sorted(glob.glob("out/twin6/slices/r6g_*/job-*/gpcheck.json")):
    for h in subprocess.run(["git", "log", "--format=%h", "--", f], capture_output=True, text=True).stdout.split():
        try:
            d = json.loads(subprocess.run(["git", "show", f"{h}:vertical-lab/{f}"], capture_output=True, text=True).stdout)
        except Exception:
            continue
        key = (d["env"]["cpu"], json.dumps(d.get("probe"), sort_keys=True), d.get("seconds"), f)
        if key in seen:
            continue
        seen.add(key)
        cmp = d.get("comparison", {})
        bad = [k for k, v in flat(cmp) if v is False]
        ok = bool(cmp.get("match"))
        by_cpu[d["env"]["cpu"]][0 if ok else 1] += 1
        rows.append(dict(file=f, commit=h, cpu=d["env"]["cpu"], match=ok, differed=bad, twin_tree=d.get("code", {}).get("twin_tree")))
print("| CPU | GP checks matching the reference | not matching |")
print("|---|---|---|")
for cpu, (a, b) in sorted(by_cpu.items()):
    print(f"| {cpu} | {a} | {b} |")
for r in rows:
    if not r["match"]:
        print("NO MATCH:", r)
json.dump(dict(by_cpu=by_cpu, rows=rows), open(sys.argv[2], "w"), indent=1)
