"""Seed 10 against the other seeds of each arm of r6g_arms, at two, three and five years: its best new alloy, its
rank among the arm's 16 seeds, and the arm's median. pKGFN's seed 10 is read off the day-1446 checkpoint
(s10_partial.json, from s10_partial.py): exact at two and three years, a lower bound at five (the best so far only
rises). Usage: seed10_table.py SEED_BY_ARM.json S10_PARTIAL.json"""
import json, sys
by = json.load(open(sys.argv[1]))
s10 = json.load(open(sys.argv[2]))
names = {"conventional_external_pkgfn3_generous": "pKGFN (stuck arm)", "conventional_external_bofn3_generous": "BOFN",
         "conventional_external_expert_generous": "expert", "vertical_parallel_expert_generous": "expert, automated lab"}
print("| Arm | Campaign | Seed 10 at 2 y | rank | median | Seed 10 at 3 y | rank | median | Seed 10 at 5 y | rank | median |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for arm in ("conventional_external_pkgfn3_generous", "conventional_external_bofn3_generous",
            "conventional_external_expert_generous", "vertical_parallel_expert_generous"):
    for k, kn in (("flaime_al", "Al"), ("onr_cu", "Cu")):
        cells = []
        for day in (730, 1096, 1826):
            v = by[arm][f"{k}@{day}"]
            if arm.endswith("pkgfn3_generous"):
                p = next(r for r in s10[k] if r["seed"] == 10)
                if day < 1446:
                    x = p[f"best_{day}"]
                    others = sorted([r[f"best_{day}"] for r in s10[k] if r["seed"] != 10], reverse=True)
                    rank = 1 + sum(o > x for o in others)
                    cells += [f"{x:.4f}", f"{rank}/16", f"{v['median']:.4f}"]
                else:
                    x = p["best_1446"]
                    others = sorted([r["final_best"] for r in s10[k] if r["seed"] != 10], reverse=True)
                    lo = 1 + sum(o > x for o in others)
                    rank = "1/16" if lo == 1 else f"1-{lo}/16"
                    cells += [f"≥ {x:.4f} (day 1446)", rank, f"{v['median']:.4f} (15 seeds)"]
            else:
                cells += [f"{v['s10']:.4f}", f"{v['rank_s10']}/{v['n']}", f"{v['median']:.4f}"]
        print(f"| {names[arm]} | {kn} | " + " | ".join(cells) + " |")
