"""Round 6f: JAX kept every NUTS chain it compiled, about 220 MB a chain; clearing its caches after each fit releases it
and changes no draw.

    python out/twin6/checks/r6f/jax_cache.py memory keep|clear    # memory after each of 10 fits at n = 20, 24, ..., 56
    python out/twin6/checks/r6f/jax_cache.py same keep|clear      # a hash of each fit's model state, 4 fits

From ``vertical-lab/`` under round 6's pin (``TWIN_PIN=portable PYTHONHASHSEED=0``), one CPU each. ``keep`` makes
``jax.clear_caches`` a no-op, which is the engine before round 6f's fix (``saas6.fit_nuts``); ``clear`` is the engine
as it is. The fits are ``saas6.fit_nuts`` on ``saas6.saas_model`` of synthetic data (d = 23, aluminum's inputs), with
short chains (the memory is the compiled programs', whatever the chain's length). Results are in
``jax_cache.json`` (written by hand from the runs' output, README.md). Everything is simulated.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
if str(VL) not in sys.path:
    sys.path.insert(0, str(VL))
os.environ.setdefault("JAX_PLATFORMS", "cpu")


def _rss_mb():
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS"):
            return round(int(line.split()[1]) / 1024.0)
    return None


def main(argv) -> int:
    what, mode = argv[0], argv[1]
    import gc

    import jax
    import numpy as np

    from twin.opt import saas6 as S
    if mode == "keep":
        jax.clear_caches = lambda: None            # the engine before the fix
    rng = np.random.default_rng(0)
    d = 23
    X0 = rng.random((80, d))
    y0 = np.sin(X0 @ rng.random(d))
    if what == "memory":
        out = dict(mode=mode, start_mb=_rss_mb(), fits=[])
        for n in range(20, 60, 4):
            m = S.saas_model(X0[:n], (y0[:n] - y0[:n].mean()) / y0[:n].std())
            r = S.fit_nuts(m, seed=n, warmup=32, samples=32, thinning=16)
            del m
            gc.collect()
            out["fits"].append(dict(n=n, rss_mb=_rss_mb(), wall_s=r["wall_s"], compile_s=r["nuts"]["compile_s"]))
            print(json.dumps(out["fits"][-1]), flush=True)
    else:
        out = dict(mode=mode, fits=[])
        for n in (20, 24, 28, 24):
            m = S.saas_model(X0[:n], (y0[:n] - y0[:n].mean()) / y0[:n].std())
            S.fit_nuts(m, seed=n, warmup=48, samples=32, thinning=4)
            h = hashlib.sha256()
            for name, t in sorted(m.state_dict().items()):
                h.update(name.encode())
                h.update(t.detach().cpu().numpy().tobytes())
            out["fits"].append(dict(n=n, state_sha256=h.hexdigest()[:16]))
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
