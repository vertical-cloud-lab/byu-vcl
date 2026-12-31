"""The best design the CALPHAD screen passes, as a share of each kappa's optimum (review 2, 2026-12-31).

The screen passes a composition whose freezing-range index f is at most 0.25 (``policies.F_SAFE``); it can't see the
nucleant's effect on cracking (kappa). Random search (20 x 200,000 designs), then local perturbation from the best,
seeded; the optimum is ``optimum606.json``'s. Run with the level's venv:
``python analysis/screen_cap606.py > analysis/screen_cap606.txt``. Everything is simulated."""
import json
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "src" / "bofn-prelim"))
import bofn_alloy as B  # noqa: E402

torch.manual_seed(0)
OPT = {float(k): v for k, v in json.load(open(HERE / "optimum606.json"))["optimum"].items()}
F_SAFE = 0.25


def screened(t, x):
    y = t.objective(x)
    return torch.where(t.full(x)["f"] <= F_SAFE, y, torch.full_like(y, -9.0))


for kappa in (1.0, 0.5, 0.0):
    t = B.AlloyTruth(kappa)
    best, x0 = -9.0, None
    for _ in range(20):
        x = torch.rand(200_000, B.D)
        y = screened(t, x)
        i = int(y.argmax())
        if float(y[i]) > best:
            best, x0 = float(y[i]), x[i].clone()
    for scale in (0.05, 0.02, 0.01, 0.005, 0.002):
        for _ in range(30):
            x = (x0 + scale * torch.randn(20_000, B.D)).clamp(0, 1)
            y = screened(t, x)
            i = int(y.argmax())
            if float(y[i]) > best:
                best, x0 = float(y[i]), x[i].clone()
    print(f"kappa {kappa:g}: the best design the screen passes scores {best:.4f}, {100 * best / OPT[kappa]:.1f} % of the "
          f"optimum {OPT[kappa]:.4f} (its f = {float(t.full(x0.unsqueeze(0))['f']):.3f})")
