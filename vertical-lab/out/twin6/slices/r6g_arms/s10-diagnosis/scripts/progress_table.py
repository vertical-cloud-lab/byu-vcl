"""The resumed run's progress: from each --locals stack sample of the worker, the UTC time, the worker's CPU seconds
and the simulated day (run_async's ``step``), the CPU seconds per simulated day since the previous one, and aluminum's
print-node rows at that day (from the instrumented copy's log, the same trajectory). Usage:
progress_table.py DUMPS_DIR INSTR.jsonl"""
import glob, json, re, sys, bisect
pts = []
for p in sorted(glob.glob(sys.argv[1] + "/dump_*_locals.txt")):
    txt = open(p).read()
    h = re.match(r"# (\S+) cpu_s=(\S+) rss_gb=(\S+)", txt.splitlines()[0])
    m = re.search(r"Twin6\.run_async.*?\n(?:.*\n)*?\s+step: (\d+)", txt)
    if m:
        pts.append((h.group(1)[11:19], float(h.group(2)), int(m.group(1)) / 24.0, float(h.group(3)),
                    "fit_gpytorch_mll" in txt))
days, rows = [], []
for line in open(sys.argv[2]):
    try:
        e = json.loads(line)
    except Exception:
        continue
    if e.get("ev") == "propose" and e.get("key") == "flaime_al":
        days.append(e["g"] / 24.0)
        rows.append(e["nodes"]["flaime_al:print[0]"])
print("| UTC | worker CPU-s | simulated day | CPU-s a day since the last | RSS GB | aluminum print rows |")
print("|---|---|---|---|---|---|")
prev = None
fit_idx = [i for i, x in enumerate(pts) if x[4]]
keep = set(range(len(pts))) - set(fit_idx[1:-1])  # inside the refit: only its first and last sample
for j, (t, cpu, day, rss, infit) in enumerate(pts):
    if j not in keep:
        continue
    if infit and fit_idx and j == fit_idx[-1] and len(fit_idx) > 2:
        print(f"| ... | | | ({len(fit_idx) - 2} more samples, all in the refit at day 1806.54) | | |")
    i = bisect.bisect_right(days, day) - 1
    r = f"{rows[i]:,}" if i >= 0 and days and day <= days[-1] + 1 else "(instrumented copy not there yet)"
    rate = f"{(cpu - prev[1]) / (day - prev[2]):.1f}" if prev and day > prev[2] and not infit else ""
    if infit:
        rate = "(in the refit)"
    print(f"| {t} | {cpu:,.0f} | {day:.2f} | {rate} | {rss:.2f} | {r} |")
    prev = (t, cpu, day)
