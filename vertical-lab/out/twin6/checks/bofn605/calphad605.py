"""Issue 605, item 2: how good the open CALPHAD node is as a predictor of the hidden truth's thermodynamics, for each
campaign, before and after copper's node gets an error of its own (``twin/opt/calphad7.py``), and whether the patch
leaves the rows of a planner that reads no simulations alone.

    cd vertical-lab
    python out/twin6/checks/bofn605/calphad605.py --out DIR [--n 2000] [--seeds 0,1] [--invariance WITH WITHOUT]

``calphad7.accuracy`` at ``n`` designs drawn uniformly from each space, for each truth seed, with the old copper node
and with ``calphad7`` installed: per feature the RMSE, bias, R^2 and Spearman rank correlation against the truth, and
the truth's own spread. With ``--invariance``, two row pickles of the same run with and without the patch
(``run605.py`` with ``TWIN605_CALPHAD7=1`` and ``0``) are compared field by field. Writes ``DIR/calphad605.json`` and
``DIR/calphad605.md``. Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))

from twin.opt import calphad7 as C7  # noqa: E402

LABEL = dict(kou_K="Kou crack index (K)", liquidus_C="liquidus (°C)", freezing_range_K="freezing range (K)",
             beta_900="beta at 900 °C (fraction)", kappa_700="kappa at 700 °C (fraction)")


def _diff(a, b, path="", out=None, limit=20):
    """Paths where two nested objects differ (floats to 1e-12), at most ``limit``."""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k in ("timing", "seconds", "env", "code"):              # wall times and the code's own hash
                continue
            if k not in a or k not in b:
                out.append(f"{path}/{k}: only in one")
            else:
                _diff(a[k], b[k], f"{path}/{k}", out, limit)
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} against {len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                _diff(x, y, f"{path}[{i}]", out, limit)
    elif isinstance(a, float) and isinstance(b, float):
        if not (a == b or (np.isnan(a) and np.isnan(b)) or abs(a - b) <= 1e-12 * max(1.0, abs(a))):
            out.append(f"{path}: {a} against {b}")
    elif a != b:
        out.append(f"{path}: {a!r} against {b!r}")
    return out


def main(argv):
    out = Path(argv[argv.index("--out") + 1])
    n = int(argv[argv.index("--n") + 1]) if "--n" in argv else 2000
    seeds = [int(s) for s in (argv[argv.index("--seeds") + 1] if "--seeds" in argv else "0,1").split(",")]
    out.mkdir(parents=True, exist_ok=True)
    rep = dict(n=n, seeds=seeds, version=C7.VERSION, shift_K=C7.SHIFT_K, kappa_rms=C7.KAPPA_RMS, acc={})
    for s in seeds:
        C7.uninstall()
        rep["acc"][f"old_s{s}"] = C7.accuracy(n=n, seed=s, truth_seed=s)
        C7.install()
        rep["acc"][f"calphad7_s{s}"] = C7.accuracy(n=n, seed=s, truth_seed=s)
        C7.uninstall()
    if "--invariance" in argv:
        i = argv.index("--invariance")
        a, b = (pickle.load(lzma.open(p)) for p in argv[i + 1:i + 3])
        d = _diff(a, b)
        rep["invariance"] = dict(files=argv[i + 1:i + 3], differences=d, identical=not d,
                                 cfg=a.get("cfg"), days=a.get("days_run"))
    (out / "calphad605.json").write_text(json.dumps(rep, indent=1, default=str))
    L = [f"Open CALPHAD node against the hidden truth's thermodynamics: {n} designs drawn uniformly from each space, per "
         "truth seed. RMSE and bias in the feature's units; SD is the truth's own spread over the same designs.", "",
         "| Campaign | Feature | Node | Seed | RMSE | Bias | R² | Spearman | Truth SD |", "|---|---|---|---|---|---|---|---|---|"]
    for camp in ("flaime_al", "onr_cu"):
        feats = rep["acc"][f"old_s{seeds[0]}"][camp]
        for k in feats:
            for tag, lbl in (("old", "old (the truth's own beta and kappa)" if camp == "onr_cu" else "open databases"),
                             ("calphad7", "calphad7")):
                if camp == "flaime_al" and tag == "calphad7":
                    continue                                   # aluminum's node is unchanged
                for s in seeds:
                    st = rep["acc"][f"{tag}_s{s}"][camp][k]
                    g = lambda x, f=".3f": "–" if x is None else format(x, f)          # noqa: E731
                    L.append(f"| {camp} | {LABEL.get(k, k)} | {lbl} | {s} | {st['rmse']:.4g} | {st['bias']:+.3g} | "
                             f"{g(st['r2'])} | {g(st['spearman'])} | {st['truth_sd']:.4g} |")
    if "invariance" in rep:
        iv = rep["invariance"]
        L += ["", f"Rows with and without the patch ({iv['cfg'].get('policy') if iv.get('cfg') else '?'}, "
              f"{iv.get('days')} days): " + ("identical, field by field (wall times aside)." if iv["identical"] else
                                             "they differ: " + "; ".join(iv["differences"][:8]))]
    (out / "calphad605.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
