"""Evidence from the committed day-300 checkpoints (no simulation is run).
NET-1: are the newest training rows in the GP that holds a capped node? (Node.fit keeps the newest half when it caps.)
NET-2: how far the settings the atomize node is fed are from the settings each lot was atomized at."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
import numpy as np, torch
torch.set_num_threads(1)
from twin import ckpt6
st = ckpt6.load(sys.argv[1])
tw = st["tw"]
for k, c in tw.campaigns.items():
    pol = getattr(c.policy, "inner", c.policy)
    v = c.view(300 * 24.0)
    D = pol.datasets(v)
    for nk, (X, Ys) in D.items():
        nd = pol.nodes[nk][0]
        if not nd.ready() or len(X) <= nd.max_n:
            continue
        T = nd.model.train_inputs[0].numpy()
        Xa = np.array(X)
        new = Xa[-(nd.max_n // 2):]
        hit = sum(bool(np.any(np.all(np.isclose(T, r[None, :], atol=1e-9), axis=1))) for r in new)
        last = next(i for i in range(len(Xa) - 1, -1, -1) if np.any(np.all(np.isclose(T, Xa[i][None, :], atol=1e-9), axis=1)))
        print(f"{k} node {nk}: {len(X)} training rows; GP holds {T.shape[0]}; of the newest {len(new)} rows, "
              f"{hit} are in the GP; newest row in the GP is row {last + 1} of {len(X)}")
    if k == "flaime_al":
        sp = pol.space
        dif = []
        for lid, L in v["lots"].items():
            if L.get("gas") or not L.get("proc"):
                continue
            d = v["design_inputs"][L["design"]]
            u_fed = sp.encode(dict(d))[len(sp.elements):len(sp.elements) + 3]
            u_run = sp.encode(dict(d, **L["proc"]))[len(sp.elements):len(sp.elements) + 3]
            dif.append(np.abs(u_fed - u_run))
        dif = np.array(dif)
        print(f"{k}: lots {len(dif)}; with any atomizer setting fed wrong {int((dif.max(1) > 1e-9).sum())}; "
              f"mean |error| in unit-cube units (superheat, pour, amplitude) {dif.mean(0).round(3)}; "
              f"a uniform random guess would give about 0.333")
