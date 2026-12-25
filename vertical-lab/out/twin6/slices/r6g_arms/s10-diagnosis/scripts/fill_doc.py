"""Fills the write-up's measured tables from the files under /tmp/s10 (the template keeps the placeholders, so this
can be rerun as the samples grow). Usage: fill_doc.py TEMPLATE.md OUT.md"""
import glob, json, re, subprocess, sys
D = "/tmp/s10"
S = f"{D}/scripts"
t = open(sys.argv[1]).read()


def run(*a):
    return subprocess.run(["python3", *a], capture_output=True, text=True).stdout.strip()


def frames(txt):
    out, cur = [], None
    for line in txt.splitlines():
        m = re.match(r"^    (\S.*?) \((.+?):(\d+)\)$", line)
        if m:
            cur = [m.group(1), {}]
            out.append(cur)
            continue
        m = re.match(r"^            (\w+): (.*)$", line)
        if m and cur is not None:
            cur[1][m.group(1)] = m.group(2)
    return out


# the fit's trace: every --locals dump inside the fit
rows = []
for p in glob.glob(f"{D}/dumps/*_locals.txt"):
    txt = open(p).read()
    h = re.match(r"# (\S+) cpu_s=(\S+) rss_gb=(\S+)", txt.splitlines()[0])
    F = {f[0]: f[1] for f in reversed(frames(txt))}
    if "fit_gpytorch_mll" not in F or "_minimize_lbfgsb" not in F:
        continue
    rows.append((h.group(1)[11:19], h.group(2), F.get("BOFN.fit", {}).get("n", "?"), F["_fit_fallback"].get("attempt"),
                 int(F["_minimize_lbfgsb"].get("n_iterations", "0")), float(F["_minimize_lbfgsb"].get("f", "nan")), p))
rows.sort()
# thin the trace: every sample up to 05:10 UTC, then one at least 9 minutes after the last kept, and the last sample
def _s(w):
    return int(w[:2]) * 3600 + int(w[3:5]) * 60 + int(w[6:8])
thin, last_kept = [], None
for i, r in enumerate(rows):
    if _s(r[0]) <= _s("05:10:00") or last_kept is None or _s(r[0]) - _s(last_kept[0]) >= 540 or i == len(rows) - 1:
        thin.append(r)
        last_kept = r
all_rows, rows = rows, thin
tr = ["| UTC | worker CPU-s | node, rows | BoTorch attempt | L-BFGS-B iterations | f (the objective: negative marginal log likelihood per row, with the priors) | "
      "CPU-s an iteration since the previous |", "|---|---|---|---|---|---|---|"]
prev = None
for w, cpu, n, att, nit, f, _ in rows:
    rate = ""
    if prev and cpu != "nan" and prev[1] != "nan" and nit > prev[4]:
        rate = f"{(float(cpu) - float(prev[1])) / (nit - prev[4]):.0f}"
    cpu_s = f"{float(cpu):,.0f}" if cpu != "nan" else "(not read)"
    tr.append(f"| {w} | {cpu_s} | print, {n} | {att} | {nit} | {f:.6f} | {rate} |")
    prev = (w, cpu, n, att, nit, f)
t = t.replace("FIT_TRACE", "\n".join(tr))
first, last = rows[0], rows[-1]
okr = [r for r in rows if r[1] != "nan" and r[4] >= 3]
rate = (float(okr[-1][1]) - float(okr[0][1])) / (okr[-1][4] - okr[0][4]) if len(okr) > 1 and okr[-1][4] > okr[0][4] else float("nan")
hours = (int(last[0][:2]) * 3600 + int(last[0][3:5]) * 60 + int(last[0][6:8]) - (4 * 3600 + 41 * 60)) / 3600
t = t.replace("ITERS_PARA", (
    f"- **[measured]** The stuck worker's fit of output 0 (the table in section 4): iteration {last[4]} of its first "
    f"attempt at {last[0]} UTC, {hours:.1f} h into the call, with f down from 24.013434 to {last[5]:.6f}. After the "
    f"first few iterations, whose line searches take several evaluations each, an iteration costs about {rate:.0f} "
    f"CPU-s, a little more than one evaluation. It was still in its first attempt on output 0 when the samples "
    f"stopped, so output 0 alone takes more than {last[4]} iterations."))
t = t.replace("SUMMARY_ITERS", (
    f"By {last[0]} UTC, {hours:.1f} h into the call, the first output's first attempt was at iteration {last[4]} and "
    f"still improving (f from 24.013434 to {last[5]:.6f})."))
t = t.replace("STUCK_EXCERPT", run(f"{S}/excerpt.py", last[6]))
t = t.replace("FITS_TABLE", run(f"{S}/fits_table.py", f"{D}/instr.jsonl"))
t = t.replace("WAVE_TABLE", run(f"{S}/wave_bounds.py", f"{D}/cpu_speeds.json"))
t = t.replace("PROGRESS_TABLE_PLACEHOLDER", run(f"{S}/progress_table.py", f"{D}/dumps", f"{D}/instr.jsonl") +
              "\n\nFrom 04:41 UTC the worker is inside the refit at hour 43,357 (day 1806.54) and the day stops moving. The print "
              "rows column shows the last proposal before it (4,077 rows); the refit sees 4,095. The CPU seconds include time "
              "shared with the instrumented copy and the offline fits on the runner's two cores (two threads each), so "
              "they are higher than an unshared run's.")
L = [json.loads(x) for x in open(f"{D}/fit_n3150_print0.jsonl") if x.strip()]
ev = [x for x in L if x["ev"] == "mll_eval"]
end = [x for x in L if x["ev"] in ("attempt_end", "fit_end")]
fast = [x["s"] for x in ev if x["s"] < 100]
if end:
    a = [x for x in L if x["ev"] == "attempt_end"]
    fe = [x for x in L if x["ev"] == "fit_end"]
    t = t.replace("FIT3150_PARA", (
        f"{fe[-1]['evals'] if fe else len(ev)} evaluations in {fe[-1]['attempts'] if fe else len(a)} attempt(s) from "
        f"BoTorch's defaults ({'; '.join(f'attempt {x['attempt']}: {x['nfev']} evaluations, {x['nit']} iterations, {x['message']}' for x in a)}), "
        f"f from {ev[0]['f']:.6f} to {min(x['f'] for x in ev):.6f}, {sum(fast) / len(fast):.1f} s an evaluation "
        f"(`data/fit_n3150_print0.jsonl`; the process was paused from 03:22 to 04:57 UTC to give the copies the CPU)."))
else:
    t = t.replace("FIT3150_PARA", (
        f"still in its first attempt after {len(ev)} evaluations from BoTorch's defaults, f from {ev[0]['f']:.6f} to "
        f"{ev[-1]['f']:.6f} (the warm start below began at 1.094363), {sum(fast) / len(fast):.1f} s an evaluation "
        f"(`data/fit_n3150_print0.jsonl`; paused from 03:22 to 04:57 UTC to give the copies the CPU)."))
gm = [x for x in open(f"{D}/gpcheck_match.md").read().splitlines() if x.startswith("|")]
t = t.replace("FITS_VS_CHARGE", "\n".join("  " + x for x in open(f"{D}/fits_vs_charge.md").read().splitlines() if x.startswith("|")))
t = t.replace("GPMATCH_TABLE", "\n".join(gm))
t = t.replace("CPU_TABLE", "\n".join(x for x in open(f"{D}/cpu_speeds.md").read().splitlines() if x.startswith("|")))
open(sys.argv[2], "w").write(t)
left = [x for x in ("PROGRESS_TABLE_PLACEHOLDER", "STUCK_EXCERPT", "FIT_TRACE", "ITERS_PARA", "FIT3150_PARA", "WAVE_TABLE", "GPMATCH_TABLE", "FITS_VS_CHARGE", "CPU_TABLE") if x in t]
print("filled; left:", left, "| fit rows", len(rows), "| last", last[:6])
