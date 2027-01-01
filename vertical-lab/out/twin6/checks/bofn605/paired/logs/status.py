import json, glob, os, subprocess, time
for f in sorted(glob.glob("/tmp/runs605/decisions/*/*bofn7*/decisions.jsonl")) + sorted(glob.glob("/tmp/runs605/decisions/*gpbo7*/decisions.jsonl")) + sorted(glob.glob("/tmp/runs605/decisions/conventional/*gpbo7*/decisions.jsonl")):
    L = [json.loads(x) for x in open(f)]
    if L:
        w = [r["wall_s"] for r in L[-5:]]
        print(f"{f.split('decisions/')[1][:-16]:45s} n={len(L):4d} day={L[-1]['day']:7.2f} last5 wall={sum(w)/len(w):6.1f}s base={L[-1]['n_base']}")
print("freeze:", sorted(os.path.basename(x) for x in glob.glob("/tmp/runs605/freeze/*/*.pkl.xz")))
print("rows:", sorted(os.path.basename(x) for x in glob.glob("/tmp/runs605/rows/*.trace.json.xz")))
print(time.strftime("%H:%M:%S", time.gmtime()), "load", os.getloadavg()[0])
