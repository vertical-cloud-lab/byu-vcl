"""The py-spy dumps of the s10 worker as a markdown table. For each dump: the UTC time, the worker's CPU seconds and
RSS, the simulated day (run_async's ``step``, in the dumps taken with --locals), the innermost twin/ frame and the
innermost frame, and inside a GP hyperparameter fit (--locals dumps): the node and its rows (``BOFN.fit``'s ``k`` and
``n``), BoTorch's attempt (``_fit_fallback``'s ``attempt``) and L-BFGS-B's iteration count (``_minimize_lbfgsb``'s
``n_iterations``). Usage: summarize_dumps.py DUMPS_DIR [--since HH:MM]"""
import glob
import re
import sys


def frames(txt):
    """[(function, file, line, {name: value})] innermost first."""
    out, cur = [], None
    for line in txt.splitlines():
        m = re.match(r"^    (\S.*?) \((.+?):(\d+)\)$", line)
        if m:
            cur = [m.group(1), m.group(2), int(m.group(3)), {}]
            out.append(cur)
            continue
        m = re.match(r"^            (\w+): (.*)$", line)
        if m and cur is not None:
            cur[3][m.group(1)] = m.group(2)
    return out


since = sys.argv[sys.argv.index("--since") + 1] if "--since" in sys.argv else None
print("| UTC | worker CPU-s | RSS GB | simulated day | innermost twin/ frame | innermost frame | GP fit: node, rows | "
      "attempt | L-BFGS-B iterations |")
print("|---|---|---|---|---|---|---|---|---|")
docs = []
for p in glob.glob(sys.argv[1] + "/dump_*.txt") + glob.glob(sys.argv[1] + "/extra_*.txt"):
    txt = open(p).read()
    docs.append((txt.splitlines()[0], txt))
for head, txt in sorted(docs):
    m = re.match(r"# (\S+) cpu_s=(\S+) rss_gb=(\S+)", head)
    when, cpu, rss = m.group(1)[11:19], float(m.group(2)), float(m.group(3))
    if since and when[:5] < since:
        continue
    F = frames(txt)
    loc = {f[0]: f[3] for f in reversed(F)}            # innermost wins
    step = loc.get("Twin6.run_async", {}).get("step")
    day = f"{int(step) / 24:.2f}" if step and step.isdigit() else ""
    twin = next((f"{f[0]} ({f[1]}:{f[2]})" for f in F if f[1].startswith("twin/")), "")
    top = f"{F[0][0]} ({F[0][1]}:{F[0][2]})" if F else "(no Python frame)"
    fit = any(f[0] == "fit_gpytorch_mll" for f in F)
    node = ""
    if fit:
        b = loc.get("BOFN.fit", {})
        node = f"{b.get('k', '?').strip(chr(34))}, {b.get('n', '?')}" if b else "yes"
    att = loc.get("_fit_fallback", {}).get("attempt", "") if fit else ""
    nit = loc.get("_minimize_lbfgsb", {}).get("n_iterations", "") if fit else ""
    print(f"| {when} | {cpu:,.0f} | {rss:.2f} | {day} | `{twin}` | `{top}` | {node} | {att} | {nit} |")
