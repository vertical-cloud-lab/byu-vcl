"""Finished rows of the plan's two network arms (pKGFN, BOFN; conventional, external, generous stock): aluminum's
largest GP node at the end (gp_rows_max), its longest charged call (max_call_h), and the hyperparameter refit that
call implies. A call with a refit of the two print nodes is charged 2 x map_fit_s(n, 24) = 2 x 199 x 0.644431 x
(n/1000)^3 s (twin/opt/think6.py), plus a few minutes of acquisition, so inverting it gives the refit's rows to within
about 10 (pKGFN s7: 2,906 from the charge, 2,898 in its own checkpoint). Then the next refit (ceil(1.4 n)) and how far
short of it the node ended. Usage: refits_by_seed.py VERTICAL_LAB_DIR OUT.json"""
import glob, json, math, sys
ROOT = sys.argv[1]
def short(cpu):
    """'AMD EPYC 9V45 96-Core Processor' -> '9V45'; 'INTEL(R) XEON(R) PLATINUM 8573C' -> 'Xeon 8573C'."""
    w = cpu.split()
    if cpu.startswith("AMD EPYC"):
        return w[2]
    return "Xeon " + w[-1]


res = []
for p in sorted(glob.glob(f"{ROOT}/out/twin6/runs/g_arms.slice-r6g_arms-*.jsonl")):
    for line in open(p):
        if not line.strip():
            continue
        r = json.loads(line)
        c = r["cfg"]
        if c["policy"] not in ("pkgfn3", "bofn3"):
            continue
        f = r["r6"]["r6c"]["r6f"]["campaigns"]["flaime_al"]
        call_s = f["max_call_h"] * 3600.0
        n_ref = 1000.0 * (call_s / (2 * 199.0 * 0.644431)) ** (1 / 3)
        segs = r["timing"].get("segments") or [dict(cpu=r["env"]["cpu"], from_day=0.0, to_day=r["days_run"],
                                                     cpu_seconds=r["timing"]["cpu_seconds"])]
        res.append(dict(policy=c["policy"], seed=c["seed"], rows_end=f["gp_rows_max"], max_call_h=f["max_call_h"],
                        refit_n=round(n_ref), next_refit=math.ceil(1.4 * n_ref), short=math.ceil(1.4 * n_ref) - f["gp_rows_max"],
                        fits=r["gp"]["fits"], fit_s=r["gp"]["fit_s"], cpu_s=r["timing"]["cpu_seconds"],
                        segments=[(short(s["cpu"]), s["from_day"], s["to_day"], s["cpu_seconds"]) for s in segs]))
res.sort(key=lambda x: -x["refit_n"])
print("| Policy | Seed | Largest node at day 1826 | Longest charged call (h) | Refit it implies (rows) | Next refit due | Rows short of it | GP fits, measured s | Segments (CPU, days, CPU-s) |")
print("|---|---|---|---|---|---|---|---|---|")
for x in res:
    segs = "; ".join(f"{cpu} {a:g}-{b:g} {s:,.0f}" for cpu, a, b, s in x["segments"])
    print(f"| {x['policy']} | {x['seed']} | {x['rows_end']:,} | {x['max_call_h']:.2f} | {x['refit_n']:,} | {x['next_refit']:,} | "
          f"{x['short']:,} | {x['fits']}, {x['fit_s']:,.0f} | {segs} |")
json.dump(res, open(sys.argv[2], "w"), indent=1)
