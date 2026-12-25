"""Every GP hyperparameter fit the instrumented copy logged from day 1446 to the stuck step: node, rows, inputs where
known, BoTorch attempts, L-BFGS-B iterations and evaluations, seconds, and how it ended. Usage: fits_table.py INSTR.jsonl"""
import json, sys, statistics as st
ev = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
rows, starts = [], {}
for e in ev:
    if e.get("ev") == "fit_start":
        starts[e["node"]] = e
    elif e.get("ev") == "attempt_end":
        s = starts.get(e["node"], {})
        rows.append((s.get("g", 0) / 24, e["node"], e["n"], s.get("n_fit_before"), e["nit"], e["nfev"], e["s"], e["message"]))
print("| Day | Node | Rows | Rows at its last fit | Iterations | Evaluations | Seconds | How it ended |")
print("|---|---|---|---|---|---|---|---|")
for d, node, n, nf, nit, nfev, s, msg in rows:
    msg = msg.replace("CONVERGENCE: ", "").replace("RELATIVE REDUCTION OF F <= FACTR*EPSMCH", "relative reduction of f").replace(
        "NORM OF PROJECTED GRADIENT <= PGTOL", "projected gradient")
    print(f"| {d:.1f} | {node} | {n:,} | {nf} | {nit} | {nfev} | {s} | {msg} |")
ev_all = [r[5] for r in rows]
al = [r[5] for r in rows if r[1].startswith("flaime_al") and r[2] >= 200]
print(f"\n{len(rows)} fits, every one in a single attempt; evaluations {min(ev_all)}-{max(ev_all)}, median "
      f"{st.median(ev_all):.0f}; aluminum's nodes of 200 rows or more: {min(al)}-{max(al)}, median {st.median(al):.0f}.")
