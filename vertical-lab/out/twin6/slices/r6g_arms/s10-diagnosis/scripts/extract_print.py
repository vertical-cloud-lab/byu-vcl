"""The training rows of aluminum's print node 0 as the checkpoint holds them (day 1446: 3,150 rows), in fitprobe's
format, with the torch state and hyperparameters the checkpoint holds."""
import sys, os, pickle
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
os.environ.setdefault("TWIN_PIN", "portable")
from twin import repro  # noqa
from twin import ckpt6
import numpy as np
st = ckpt6.load(sys.argv[1])
pol = st["tw"].campaigns["flaime_al"].policy.inner
nd = pol.nodes["print"][0]
X = nd.model.train_inputs[0].detach().numpy().copy()
y = nd.model.train_targets.detach().numpy().copy() * nd.ystd + nd.ymean
pickle.dump(dict(X=X, y=y, torch_rng=st["globals"]["torch"], node="flaime_al:print[0] (checkpoint)", n=len(y),
                 n_fit=nd.n_fit, state=nd.state, kind=nd.kind), open(sys.argv[2], "wb"))
print(X.shape, y.shape, nd.n, nd.n_fit)
