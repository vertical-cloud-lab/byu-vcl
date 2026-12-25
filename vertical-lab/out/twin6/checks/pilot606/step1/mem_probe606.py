"""PR 606, step 1: where ``bofn7``'s memory goes late in the automated lab's year. Rebuilds one decision of the step-1
run from its own decision log (``dNNNNN.npz``: every node's rows, the tested designs, the designs in flight, the "made"
rows) and measures the peak resident memory (``ru_maxrss``) after each step of the acquisition: building it (the
baseline pruned, the designs in flight pruned with it), scoring 64 new designs (one chunk of the search), scoring 64
reprints, and the network's sampling path (``NetModel.n_cached`` / ``n_plain``). Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/step1/mem_probe606.py NPZ [chunk]
"""
import json
import resource
import sys
import time
import warnings

import numpy as np
import torch

sys.path.insert(0, ".")
from twin.opt import acqopt as AO                         # noqa: E402
from twin.opt import bofn7 as BF                          # noqa: E402

torch.set_num_threads(1)


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def main(argv):
    z = np.load(argv[0], allow_pickle=True)
    chunk = int(argv[1]) if len(argv) > 1 else None
    out = dict(npz=argv[0], start_mb=rss_mb())
    pol = BF.BOFN7("flaime_al", 0, None)
    pol._setup_opt()
    dom = pol.dom
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for nd in pol.nodes:
            X, Y = z[f"{nd.name}_X"], z[f"{nd.name}_Y"]
            pol.nfits[nd.name].update(X, Y)
        pol.made_m.update(z["made_X"], z["made_y"])
    out["fitted_mb"] = rss_mb()
    net = pol.network()
    obj, cons = pol.objective(9.0)
    cost = AO.CostModel(1000.0, np.zeros(dom.E))
    t0 = time.process_time()
    acq = BF.NetAcq(net, z["base"], z["Xp"], pol.made_m, cost, dom, obj, cons, seed=1, mc=pol.MC)
    if chunk:
        acq.chunk = chunk
    out.update(n_base=int(len(z["base"])), n_pend=int(len(z["Xp"])), kept=acq.n_base_kept, pend_kept=acq.n_pend,
               mc=pol.MC, chunk=acq.chunk, built_mb=rss_mb(), built_s=round(time.process_time() - t0, 1))
    rng = np.random.default_rng(0)
    Z = dom.from_unit(rng.random((64, dom.d)))
    t0 = time.process_time()
    net.n_cached = net.n_plain = 0
    v = acq(Z)
    out.update(new64_mb=rss_mb(), new64_s=round(time.process_time() - t0, 1), new64_cached=net.n_cached,
               new64_plain=net.n_plain, new64_finite=int(np.isfinite(v).sum()))
    t0 = time.process_time()
    net.n_cached = net.n_plain = 0
    v2 = acq.reuse_values(rng.random((64, dom.d)))
    out.update(reuse64_mb=rss_mb(), reuse64_s=round(time.process_time() - t0, 1), reuse64_cached=net.n_cached,
               reuse64_plain=net.n_plain)
    acq2 = acq.with_pending(np.vstack([acq.Xp_kept, dom.to_unit(Z[:2])]), seed=2)
    net.n_cached = net.n_plain = 0
    v3 = acq2(Z)
    out.update(pick3_mb=rss_mb(), pick3_cached=net.n_cached, pick3_plain=net.n_plain,
               values=[float(np.nanmax(v)), float(np.nanmax(v2)), float(np.nanmax(v3))])
    print(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1:])
