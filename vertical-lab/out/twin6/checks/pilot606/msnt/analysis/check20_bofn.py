"""Independent check of the BOFN-with-reuse vs Ax numbers at kappa = 1, written by a separate checking agent (PR 606,
2026-12-31 04:37 UTC) for the 16-seed text and re-run unchanged on all 20 seeds (only this docstring and the "all N"
label differ). Recomputes B at $25k/$50k/$100k, spend to T80/T90, sign-flip p-values and equal-treatment checks
straight from results/k1/*.json. Run: /tmp/msnt-venv/bin/python check20_bofn.py > check20_bofn.txt"""
import json, math, itertools, sys
import numpy as np
from scipy import stats
R = "/home/runner/work/byu-vcl/byu-vcl/vertical-lab/out/twin6/checks/pilot606/msnt/"
OPT = {float(k): v for k, v in json.load(open(R+"optimum606.json"))["optimum"].items()}
GRID = np.arange(0, 100001, 250.0)
def load(m, k, s):
    return json.load(open(f"{R}results/k{k:g}/{m}_s{s}.json"))
def curve(rows, k):
    sp = np.array([r["spent"] for r in rows], float)
    bv = np.maximum.accumulate(np.array([r["best_validated"] for r in rows], float))
    idx = np.searchsorted(sp, GRID, side="right") - 1
    return 100.0 * bv[np.clip(idx, 0, None)] / OPT[k]
def B(rows, k, x):
    return curve(rows, k)[int(np.searchsorted(GRID, x))]
def spend_to(rows, k, f):
    for r in rows:
        if r["best_validated"] >= f*OPT[k] - 1e-12:
            return r["spent"], True
    return 100000.0, False
def ci(d):
    d = np.asarray(d, float); n=len(d); m=d.mean(); h=stats.t.ppf(0.95, n-1)*d.std(ddof=1)/math.sqrt(n)
    return m, m-h, m+h
def pflip(d):
    d=np.asarray(d,float); n=len(d); obs=abs(d.mean())
    S=np.array(list(itertools.product((-1.,1.),repeat=n)))
    return float((np.abs(S@d/n)>=obs-1e-12).mean())
k=1.0
import glob, os
seeds = sorted(int(os.path.basename(p).split("_s")[1][:-5]) for p in glob.glob(R+"results/k1/bofn_reuse_s*.json"))
print("bofn seeds:", seeds, len(seeds))
rows=[]
for s in seeds:
    b=load("bofn_reuse",k,s); a=load("ax_bo",k,s)
    # equal treatment checks
    same_first = (b["rows"][0]["spent"]==a["rows"][0]["spent"]==0.0) and abs(b["rows"][0]["best_validated"]-a["rows"][0]["best_validated"])<1e-15
    rows.append(dict(s=s, bud_b=b["budget"], bud_a=a["budget"], first_same=same_first,
        start=100*b["rows"][0]["best_validated"]/OPT[k],
        maxspent_b=max(r["spent"] for r in b["rows"]), maxspent_a=max(r["spent"] for r in a["rows"]),
        B25b=B(b["rows"],k,25000),B25a=B(a["rows"],k,25000),
        B50b=B(b["rows"],k,50000),B50a=B(a["rows"],k,50000),
        B100b=B(b["rows"],k,100000),B100a=B(a["rows"],k,100000),
        T80b=spend_to(b["rows"],k,.8),T80a=spend_to(a["rows"],k,.8),
        T90b=spend_to(b["rows"],k,.9),T90a=spend_to(a["rows"],k,.9),
        cnt_b=b.get("counts"), cnt_a=a.get("counts")))
print("seed budB budA first_same start  B100_bofn  B100_ax  diff  T90b T90a T80b T80a maxspent b/a")
for r in rows:
    print(f"{r['s']:3d} {r['bud_b']:.0f} {r['bud_a']:.0f} {r['first_same']} {r['start']:6.1f} {r['B100b']:7.2f} {r['B100a']:7.2f} {r['B100b']-r['B100a']:7.2f}  {r['T90b'][0]/1e3:6.1f}{'*' if r['T90b'][1] else ' '} {r['T90a'][0]/1e3:6.1f}{'*' if r['T90a'][1] else ' '} {r['T80b'][0]/1e3:6.1f}{'*' if r['T80b'][1] else ' '} {r['T80a'][0]/1e3:6.1f}{'*' if r['T80a'][1] else ' '} {r['maxspent_b']:.0f}/{r['maxspent_a']:.0f}")
d = np.array([r["B100b"]-r["B100a"] for r in rows])
print(f"all {len(rows)}: mean diff B100", ci(d), "p", pflip(d), "wins", (d>1e-9).sum(), "losses", (d<-1e-9).sum())
for x in (25,50):
    dd=np.array([r[f"B{x}b"]-r[f"B{x}a"] for r in rows]); print(f"B{x}", ci(dd), pflip(dd))
for t in ("T80","T90"):
    dd=np.array([r[t+"b"][0]-r[t+"a"][0] for r in rows])/1e3; print(t, ci(dd), pflip(dd), "reach b", sum(r[t+'b'][1] for r in rows), "reach a", sum(r[t+'a'][1] for r in rows))
mask=np.array([r["s"]!=8 for r in rows])
print("without seed 8:", ci(d[mask]), "p", pflip(d[mask]), "n", mask.sum(), "wins", (d[mask]>1e-9).sum())
print("means bofn B100", np.mean([r["B100b"] for r in rows]), "ax on same seeds", np.mean([r["B100a"] for r in rows]))
print("counts sample", rows[0]["cnt_b"], rows[0]["cnt_a"])
