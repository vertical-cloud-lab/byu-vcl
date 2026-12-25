"""NUTS fit time at a late frozen decision point (issue 591, round 7, step 8's cost): BoTorch's
``SaasFullyBayesianSingleTaskGP`` fitted by ``fit_fully_bayesian_model_nuts`` at its defaults (``bo7.Fit(k, "saas")``),
on the decision's own rows, for the quantities named. CPU seconds, one process, one thread.

    cd vertical-lab
    OMP_NUM_THREADS=1 python out/twin6/checks/acqopt591/round7/saas_cost.py NPZ OUT.json ys log_por
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[4]))


def main(npz, out, keys):
    import points
    from twin.opt import bo7
    D = points.load(npz, "flaime_al")
    res = dict(npz=npz, fits={})
    for k in keys:
        X, Y = D["q"][k]
        t0 = time.process_time()
        f = bo7.Fit(k, "saas", n_min=2)
        f.update(X, Y)
        res["fits"][k] = dict(n=len(Y), nuts_fit_cpu=round(time.process_time() - t0, 1))
        print(k, res["fits"][k], flush=True)
        Path(out).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
