"""Each runner CPU's speed on this engine, from every version of every r6g plan's GP check in git history
(out/twin6/slices/r6g_*/job-*/gpcheck.json): the median seconds of the kernel probe and of the fixed short pKGFN run
(conventional lab), per CPU, and each relative to the AMD EPYC 9V45. Usage: cpu_speeds.py VERTICAL_LAB_DIR OUT.json"""
import glob, json, os, statistics as st, subprocess, sys
from collections import defaultdict
os.chdir(sys.argv[1])
res = defaultdict(list)
for f in sorted(glob.glob("out/twin6/slices/r6g_*/job-*/gpcheck.json")):
    for h in subprocess.run(["git", "log", "--format=%h", "--", f], capture_output=True, text=True).stdout.split():
        try:
            d = json.loads(subprocess.run(["git", "show", f"{h}:vertical-lab/{f}"], capture_output=True, text=True).stdout)
        except Exception:
            continue
        res[d["env"]["cpu"]].append((d.get("probe_seconds"), d["runs"]["conventional_pkgfn3"]["seconds"]))
ref = res["AMD EPYC 9V45 96-Core Processor"]
p0, r0 = st.median(x[0] for x in ref), st.median(x[1] for x in ref)
out = {}
print("| CPU | GP checks | kernel probe, s (median) | × 9V45 | short pKGFN run, s (median) | × 9V45 |")
print("|---|---|---|---|---|---|")
for cpu, L in sorted(res.items(), key=lambda kv: st.median(x[1] for x in kv[1])):
    p, r = st.median(x[0] for x in L), st.median(x[1] for x in L)
    out[cpu] = dict(n=len(L), probe_s=p, run_s=r, probe_x=p / p0, run_x=r / r0)
    print(f"| {cpu} | {len(L)} | {p:.1f} | {p / p0:.2f} | {r:.1f} | {r / r0:.2f} |")
json.dump(out, open(sys.argv[2], "w"), indent=1)
