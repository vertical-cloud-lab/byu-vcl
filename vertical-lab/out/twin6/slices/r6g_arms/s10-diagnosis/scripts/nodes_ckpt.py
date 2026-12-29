"""The s10 checkpoint's GP nodes: rows, rows at the last hyperparameter fit, the next refit's row count, kind, and
the fitted noise and lengthscales; plus the data the next fit would see (the policy's datasets at the checkpoint)."""
import sys, os, json, math
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
os.environ.setdefault("TWIN_PIN", "portable")
from twin import repro  # noqa
from twin import ckpt6
st = ckpt6.load(sys.argv[1])
tw = st["tw"]
for k, c in tw.campaigns.items():
    pol = c.policy.inner
    print("==", k, type(pol).__name__, "S", pol.S, "F", pol.F, "K_KG", pol.K_KG, "GROWTH", pol.GROWTH)
    print("   _fitted_at", dict(pol._fitted_at))
    for nk, nodes in pol.nodes.items():
        for i, nd in enumerate(nodes):
            nxt = max(nd.n_fit + nd.refit_every, math.ceil(nd.n_fit * nd.growth)) if nd.state is not None else None
            hyp = {}
            if nd.state:
                for kk, vv in nd.state.items():
                    if "raw" in kk and ("lengthscale" in kk or "noise" in kk or "outputscale" in kk):
                        hyp[kk.split(".")[-1] + ":" + kk.split(".")[-2]] = [round(float(x), 3) for x in vv.flatten()[:12]]
            d = None
            if nd.model is not None:
                d = int(nd.model.train_inputs[0].shape[-1])
            print(f"   {nk}[{i}] kind={nd.kind} n={nd.n} n_fit={nd.n_fit} next_refit_at={nxt} refit_every={nd.refit_every} "
                  f"growth={nd.growth} max_n={nd.max_n} d={d} chunk={getattr(nd, 'chunk', None)}")
            if hyp and i == 0 and nk in ("print", "atomize"):
                print("      raw hypers:", json.dumps(hyp)[:600])
    led = getattr(pol, "think", None)
    if led:
        print("   think ledger:", {kk: (round(vv, 1) if isinstance(vv, float) else vv) for kk, vv in led.items() if not isinstance(vv, (list, dict))})
