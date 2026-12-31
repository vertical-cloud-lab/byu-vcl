"""How close stage 0's proxy is to the truth's coefficients (review 2, finding 1; 2026-12-31).

For 16 seeds and 256 random designs of each alloy (``spaces.SPACES[key].sample(256, seed=1000 + seed)``), the
Spearman correlation between ``policies.mis_proxy`` with the seed's lognormal factors (stage 0's ``tiered`` and
``pkgfn3_ga``) and with every factor 1 (the truth's own coefficients, the old proxy), and how many of each one's top
24 are the other's. The CALPHAD penalty term (copper's ``beta_900``) is set to 0 in both. Written by the second
independent reviewer; run from ``vertical-lab``: ``python out/twin6/checks/pilot606/stage0/review/proxy_corr_s0.py``.
Everything is simulated."""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[6]))
from twin import policies as P1, spaces  # noqa: E402

for key, al in (("flaime_al", True), ("onr_cu", False)):
    sp = spaces.SPACES[key]
    rs = []
    for seed in range(16):
        ds = sp.sample(256, seed=1000 + seed)
        comps = [sp.composition({e: d.get(e, 0.0) for e in sp.elements}) for d in ds]
        o = {"beta_900": 0.0}
        old = np.array([P1.mis_proxy(al, {k: 1.0 for k in P1.PROXY_KEYS}, c, o) for c in comps])
        new = np.array([P1.mis_proxy(al, P1.proxy_factors(seed), c, o) for c in comps])
        rho = spearmanr(old, new).correlation
        t_old = set(np.argsort(-old)[:24])
        t_new = set(np.argsort(-new)[:24])
        rs.append((rho, len(t_old & t_new)))
    r = np.array(rs)
    print(f"{key}: Spearman(stage 0's proxy, the truth's coefficients) over 16 seeds: min {r[:, 0].min():.3f}, "
          f"median {np.median(r[:, 0]):.3f}; top-24 overlap: min {int(r[:, 1].min())}, median {np.median(r[:, 1]):.0f}")
