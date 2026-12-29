"""How many L-BFGS-B evaluations the print node's refits took, on average, in each finished network row and in seed
10's checkpoint, from the measured seconds of all GP fits (row `gp.fit_s`) against the seconds the law charged
(`r6...campaigns.flaime_al.by.fit.h`, 199 evaluations a fit at think6's per-evaluation law on the 9V74).

The charge is dominated by the print node's refits, at sizes n, n/1.4, n/1.4^2, ... (2 outputs each), so
charged ~ 2 x 199 x law(n) x 1/(1 - 1.4^-3). The measured seconds are the same fits at the real per-evaluation time,
t(n) = 34.5 s x (n / 4095)^3 on the 7763 (measured here at 4,095 and 3,150 rows), divided by the CPU's speed ratio to
the 7763 (section 6a, the probe's and the short run's ratios giving a range). So
    E x c = measured / (2 x 1.5734 x t_cpu(n)),
E the cost-weighted mean evaluations per output and c >= 1 how much the job's other workers slowed the fits.
Only rows computed on one AMD CPU up to their largest refit are used. Usage: fits_vs_charge.py VERTICAL_LAB_DIR CPU_SPEEDS.json"""
import glob, json, sys
ROOT = sys.argv[1]
sp = json.load(open(sys.argv[2]))
R7763 = "AMD EPYC 7763 64-Core Processor"
G = 1 / (1 - 1.4 ** -3)


def t_cpu(n, cpu):
    t7763 = 34.5 * (n / 4095.0) ** 3
    a = sp[R7763]["probe_x"] / sp[cpu]["probe_x"]
    b = sp[R7763]["run_x"] / sp[cpu]["run_x"]
    return t7763 / max(a, b), t7763 / min(a, b)


def law(n):
    return 0.644431 * (n / 1000.0) ** 3


out = []
for p in sorted(glob.glob(f"{ROOT}/out/twin6/runs/g_arms.slice-r6g_arms-*.jsonl")):
    for line in open(p):
        if not line.strip():
            continue
        r = json.loads(line)
        c = r["cfg"]
        if c["policy"] not in ("pkgfn3", "bofn3"):
            continue
        f = r["r6"]["r6c"]["r6f"]["campaigns"]["flaime_al"]
        n = 1000.0 * (f["max_call_h"] * 3600.0 / (2 * 199.0 * 0.644431)) ** (1 / 3)
        segs = r["timing"].get("segments") or [dict(cpu=r["env"]["cpu"], from_day=0.0, to_day=r["days_run"])]
        # the CPU that computed the run up to (at least) its largest refit: one segment, or a first segment that
        # ends after the day the longest call happened is not known, so keep rows with a single CPU only
        cpus = {s["cpu"] for s in segs}
        if len(cpus) != 1 or not next(iter(cpus)).startswith("AMD"):
            continue
        cpu = next(iter(cpus))
        charged = f["by"]["fit"]["h"] * 3600.0
        meas = r["gp"]["fit_s"]
        lo, hi = t_cpu(n, cpu)
        out.append(dict(policy=c["policy"], seed=c["seed"], cpu=cpu.split()[2], refit_n=round(n), charged_s=round(charged),
                        model_charge_s=round(2 * 199 * law(n) * G), measured_s=round(meas),
                        Ec_lo=round(meas / (2 * G * hi)), Ec_hi=round(meas / (2 * G * lo))))
# seed 10 at day 1446, from its checkpoint's ledger (scripts/nodes_ckpt.py output) and segment
n10 = 2916
lo, hi = t_cpu(n10, "AMD EPYC 9V45 96-Core Processor")
out.append(dict(policy="pkgfn3", seed="10 (to day 1446)", cpu="9V45", refit_n=n10, charged_s=9967, model_charge_s=round(2 * 199 * law(n10) * G),
                measured_s=12521, Ec_lo=round(12521 / (2 * G * hi)), Ec_hi=round(12521 / (2 * G * lo))))
C = json.load(open("/tmp/s10/busy_slowdown.json"))["slowdown"]  # four GP-like processes on four vCPUs, measured here
out.sort(key=lambda x: -x["refit_n"])
print("| Policy | Seed | CPU | Largest refit (rows) | Fits charged, s (the law) | 2 x 199 x law(n) x 1.573, s | GP fits measured, s "
      f"| E x c | E, evaluations an output (c from 1 to {C:.2f}) |")
print("|---|---|---|---|---|---|---|---|---|")
for x in out:
    x["E_lo"], x["E_hi"] = round(x["Ec_lo"] / C), x["Ec_hi"]
    ec = f"{x['Ec_lo']}-{x['Ec_hi']}" if x["Ec_lo"] != x["Ec_hi"] else f"{x['Ec_lo']}"
    print(f"| {x['policy']} | {x['seed']} | {x['cpu']} | {x['refit_n']:,} | {x['charged_s']:,} | {x['model_charge_s']:,} | "
          f"{x['measured_s']:,} | {ec} | {x['E_lo']}-{x['E_hi']} |")
json.dump(out, open("/tmp/s10/fits_vs_charge.json", "w"), indent=1)
