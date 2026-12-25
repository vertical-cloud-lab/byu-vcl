"""NET-2 effect estimate, from the committed day-300 checkpoints (no simulation): cross-validated R^2 of the aluminum
atomize node (a fresh gp.Node, BoTorch defaults, 5 folds) on the same lots, fed (a) what BOFN.datasets feeds it (the
design's stored atomizer settings) and (b) the settings each lot was atomized at (L['proc'])."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
import numpy as np, torch
torch.set_num_threads(1)
from twin import ckpt6
from twin.opt.gp import Node
st = ckpt6.load(sys.argv[1])
c = st["tw"].campaigns["flaime_al"]
pol = getattr(c.policy, "inner", c.policy)
v = c.view(300 * 24.0)
Xa, Xb, y = [], [], []
for lid, L in v["lots"].items():
    m = L["measured"]
    if L.get("gas") or "yield" not in m or pol.sim_of(v, L["design"]) is None:
        continue
    yy = ((m["yield_node"] if "yield_node" in m else m["yield"]) or {}).get("cut_yield_frac")
    if yy is None:
        continue
    d = v["design_inputs"][L["design"]]
    Xa.append(pol.atom_x(v, L["design"], d))
    Xb.append(pol.atom_x(v, L["design"], dict(d, **L["proc"])))
    y.append(float(yy))
Xa, Xb, y = np.array(Xa), np.array(Xb), np.array(y)
X_fed = np.array(pol.datasets(v)["atomize"][0])
print("rows", len(y), "| rows equal to what datasets() feeds the node:", bool(np.allclose(X_fed, Xa)))
rng = np.random.default_rng(0)
folds = rng.permutation(len(y)) % 5
for name, X in (("fed now (stored settings)", Xa), ("lot's own settings", Xb)):
    pred = np.zeros(len(y))
    for f in range(5):
        tr, te = folds != f, folds == f
        nd = Node("gp", 1, max_n=None, seed=0)
        nd.fit(X[tr], y[tr])
        pred[te] = nd.predict(X[te])[0]
    r2 = 1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)
    print(f"{name}: cross-validated R^2 {r2:.2f}")
