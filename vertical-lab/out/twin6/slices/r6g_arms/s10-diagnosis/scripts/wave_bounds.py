"""What each stuck wave says about the stuck step: this copy's time to reach hour 43,357 from day 1446 (about 6,750
CPU-s on the 7763) and one evaluation at 4,095 rows (34.5 s on the 7763), scaled to each wave's CPU by the GP checks'
speeds (cpu_speeds.json: the kernel probe and the short pKGFN run, the two ratios giving a range), give the time left
inside the call before the 325-minute timeout and the evaluations the call must take to outlast it. The least of the
range uses the slower scaling for both. Usage: wave_bounds.py CPU_SPEEDS.json"""
import json, sys
sp = json.load(open(sys.argv[1]))
REACH_7763, EVAL_7763, STEP_S = 6750.0, 34.5, 325 * 60
x7763 = sp["AMD EPYC 7763 64-Core Processor"]
waves = [("50437352752", "AMD EPYC 7763 64-Core Processor", "5.2"),
         ("51223794131", "AMD EPYC 9V74 80-Core Processor", "5.2"),
         ("51278550181", "INTEL(R) XEON(R) PLATINUM 8573C", "5.2"),
         ("51342959216", "AMD EPYC 9V45 96-Core Processor", "4.4"),
         ("51414486147", "AMD EPYC 9V45 96-Core Processor", "4.4")]
print("| Wave | CPU | `--hours` | To reach hour 43,357 | Left of the 325 min | One evaluation at 4,095 rows | Evaluations the call must take |")
print("|---|---|---|---|---|---|---|")
for w, cpu, hrs in waves:
    x = sp[cpu]
    r = [x["probe_s"] / x7763["probe_s"], x["run_s"] / x7763["run_s"]]       # this CPU's time / the 7763's
    reach = [REACH_7763 * f for f in r]
    ev = [EVAL_7763 * f for f in r]
    left = [STEP_S - a for a in reach]
    need = sorted(l / e for l, e in zip(left, ev))
    name = cpu.replace("AMD EPYC ", "").split(" ")[0] if cpu.startswith("AMD") else "Xeon 8573C"
    note = " (Intel: its numbers can differ from the AMD runners', so its path may too)" if "INTEL" in cpu else ""
    def rng(a, b, fmt):
        x, y = fmt.format(a), fmt.format(b)
        return x if x == y else f"{x}-{y}"
    print(f"| {w} | {name}{note} | {hrs} | {rng(min(reach) / 3600, max(reach) / 3600, '{:.1f}')} h | "
          f"{rng(min(left) / 3600, max(left) / 3600, '{:.1f}')} h | {rng(min(ev), max(ev), '{:.0f}')} s | "
          f"more than {rng(need[0], need[1], '{:,.0f}')} |")
