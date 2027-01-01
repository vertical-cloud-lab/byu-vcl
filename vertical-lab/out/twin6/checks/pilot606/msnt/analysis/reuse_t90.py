"""PR 606, MS&T level (2026-12-31): BOFN with powder reuse minus BOFN without it, paired by seed, on the restricted
mean spend to T90 (a run that never reaches T90 by $100k counts at $100k) and on B at $100k, with the analysis's own
90 % t-intervals and sign-flip p-values (``analyze_msnt606.py``). Added after the independent review asked for the
direct comparison behind "reuse matters". Exploratory. Everything is simulated.

    cd vertical-lab/out/twin6/checks/pilot606/msnt
    python analysis/reuse_t90.py            # -> analysis/reuse_t90.txt
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import analyze_msnt606 as A  # noqa: E402

runs = A.load(HERE / "results")
L = ["BOFN with reuse minus BOFN without reuse, paired by seed (simulated; exploratory)", ""]
j = int(np.searchsorted(A.GRID, 100_000.0))
for k in A.KAPPAS:
    a, b = runs.get(("bofn_reuse", k), {}), runs.get(("eifn", k), {})
    common = sorted(set(a) & set(b))
    d = np.array([A.spend_to(a[s]["rows"], k, 0.9)[0] - A.spend_to(b[s]["rows"], k, 0.9)[0] for s in common]) / 1e3
    reach = (sum(A.spend_to(a[s]["rows"], k, 0.9)[1] for s in common), sum(A.spend_to(b[s]["rows"], k, 0.9)[1] for s in common))
    m, lo, hi = A.mean_ci(d)
    db = np.array([A.curve(a[s]["rows"], k)[j] - A.curve(b[s]["rows"], k)[j] for s in common])
    mb, lob, hib = A.mean_ci(db)
    L.append(f"kappa = {k:g}: {len(common)} pairs; reach T90 by $100k {reach[0]} vs {reach[1]}; "
             f"$ to T90 {m:+.1f}k [{lo:+.1f}, {hi:+.1f}], p = {A.signflip_p(d):.3f}; "
             f"B at $100k {mb:+.1f} points [{lob:+.1f}, {hib:+.1f}], p = {A.signflip_p(db):.3f}")
(HERE / "analysis" / "reuse_t90.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))
