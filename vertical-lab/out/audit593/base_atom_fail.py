"""NOTE (second reader): this uses the nominal superheat; the engine melts at the open-CALPHAD liquidus, through
which aluminum fails 0.350 per run at random settings against 0.303 at the standard ones (1.16x), copper 0.233
against 0.123 (1.9x).

Atomizer failure probability per run (twin/physics.py atomize p_fail) for the process settings each arm uses:
proc0 (heuristic, expert, every seed) vs Space.sample's random settings (random, Sobol, the funnel's and the stream's
candidates). Copper also pays for a melt above 1300 C; liquidus from the open-CALPHAD node of each sampled design."""
import sys, math, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from twin import spaces as S, policies as P1, truth_cu, truth_al
def pf(sh, pour, T_melt=None, cu=False):
    p = 0.06 + 0.55 / (1 + math.exp((sh - 70.0) / 14.0)) + 0.15 / (1 + math.exp(-(pour - 340) / 25))
    if cu and T_melt is not None and T_melt > 1300.0:
        p += 0.10 * (T_melt - 1300.0) / 50.0
    return min(p, 0.95)
tc, ta = truth_cu.CuTruth(0), truth_al.AlTruth(0)
for key, sp, proc0, tr in (("flaime_al", S.AL, P1.AL_PROC, ta), ("onr_cu", S.CU, P1.CU_PROC, tc)):
    ds = sp.sample(400, seed=11)
    ps, p0 = [], []
    for d in ds:
        comp = sp.composition(d)
        TL = tr.sim_open(comp)["liquidus_C"]
        ps.append(pf(d["superheat_K"], d["pour_mbar"], TL + d["superheat_K"], key == "onr_cu"))
        p0.append(pf(proc0["superheat_K"], proc0["pour_mbar"], TL + proc0["superheat_K"], key == "onr_cu"))
    ps, p0 = np.array(ps), np.array(p0)
    print(key, "mean p_fail per run: random settings %.3f, proc0 %.3f; share of random designs with p_fail > 0.2: %.2f"
          % (ps.mean(), p0.mean(), np.mean(ps > 0.2)))
