"""NET-4 evidence, from the committed day-300 pKGFN checkpoint (no simulation): aluminum candidates' KG against the
baseline the code uses (the best measured utility, raised by the kriging believer) and against the best posterior
mean of the alternatives (the network's max of mu_n, as in Buathong et al. 2024)."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
import numpy as np, torch
torch.set_num_threads(1)
from twin import ckpt6
st = ckpt6.load(sys.argv[1])
for key in ("flaime_al", "onr_cu"):
    c = st["tw"].campaigns[key]
    pol = getattr(c.policy, "inner", c.policy)
    v = c.view(300 * 24.0)
    pol._new_t = -1e9                                   # recompute the new designs' list now
    P = pol._pend(v)
    C = pol._candidates(v, P)                           # scored and ranked as the policy would (its own fit, caches)
    best = pol.best_obs(v)
    kb = pol._best_kb
    mus = pol._mus
    vals_code, vals_mu, n = [], [], 0
    for x in C:
        f = x.get("kg")
        if not callable(f) or x.get("mu") is None:
            continue
        others = [m for m in mus if m != x["mu"]] or [0.0]
        vals_code.append(f(max(kb, others[0])))
        vals_mu.append(f(others[0]))
        n += 1
    vc, vm = np.array(vals_code), np.array(vals_mu)
    print(f"{key}: best measured {best:.3f}, kriging-believer incumbent {kb:.3f}, best posterior mean of any "
          f"candidate {max(mus) if mus else float('nan'):.3f}; candidates with a KG {n}; KG > 1e-7 against the code's "
          f"baseline: {int((vc > 1e-7).sum())}; against the best posterior mean: {int((vm > 1e-7).sum())}; "
          f"policy counters kg_flat={pol.counts['kg_flat']} recompute={pol.counts['recompute']} "
          f"new_recompute={pol.counts['new_recompute']}")

# the network's own posterior mean at the tested aluminum alloys (the test node at its training inputs), for the
# baseline max_x mu_n(x) taken over tested designs too
c = st["tw"].campaigns["flaime_al"]
pol = getattr(c.policy, "inner", c.policy)
v = c.view(300 * 24.0)
import math
from twin.opt.policies2 import logit
mus_t, meas = [], []
obs = dict(pol.observed(v))
for t in v["tests"]:
    B = v["builds"].get(t["build"]) if t["build"] else None
    if B is None or not isinstance(B.get("pip"), dict) or pol.section_out(B) is None:
        continue
    mb, pm = B["measured"][B["bars_at"]], B["pip"]
    fp = np.array([[float(logit(mb["rel_density"])), math.log10(mb["crack_density"] + 0.01)]])
    fpip = np.array([[pm["ys_MPa"] / 400, pm["uts_MPa"] / 500, pm["ue_pct"] / 20]])
    fsec = np.array([pol.section_out(B)])
    u = pol.utility_samples_al([v["designs"][t["design"]]], None, 256, fixed_print=fp, fixed_pip=fpip, fixed_section=fsec)
    mus_t.append(float(u.mean()))
    meas.append(obs.get(t["design"], np.nan))
print(f"aluminum: tested alloys {len(mus_t)}; best measured utility {np.nanmax(meas):.3f}; the network's best "
      f"posterior mean over tested alloys {max(mus_t):.3f}")
