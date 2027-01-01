"""PR 606, step 5: an oracle that no run beats, and each seed's targets recomputed from it.

    cd vertical-lab
    python out/twin6/checks/pilot606/oracle/oracle606.py collect            # every finished run's best part -> runs606.json
    python out/twin6/checks/pilot606/oracle/oracle606.py search SEED KEY    # one seed's oracle -> search/SEED_KEY.json
    python out/twin6/checks/pilot606/oracle/oracle606.py report             # oracle606.json, oracle606.md, twin/targets606 cache

**Why.** Round 7's oracle (``twin/targets7.py``) searched compositions with random draws (1,500 designs at 12 print
settings, the best 40 at 400, a 300-step composition climb at 48) while every print or deposit setting came from one
fixed random grid of 400 and the atomizer was held at its defaults (150 K, 200 mbar, 0.8). The planners search every
setting, the atomizer's included, and they go to the settings' limits, which a random grid never reaches: ``gpbo7``'s
best part in issue 605's automated lab, seed 1 (0.863 against that seed's oracle of 0.825) was printed at 2,000 mm/s,
a 60 um hatch, a 20 um layer and a 200 degC plate, all four at their limits, from a lot melted at 231 K superheat and
poured at 115 mbar. Scored by the same truth at its own settings it is 0.862, so that oracle was simply searched too
weakly.

**The oracle here** (``search``), for one truth seed and campaign (the truth is the seed's; the lab plays no part):

* the space is the planners' own (``acqopt.Domain``: every element bound, the 0.05 wt% floor, the element counts, the
  caps and copper's rules, every atomizer and print or deposit setting between its limits);
* a design's value is its true utility as ``oracle.true_utility`` scores it (the campaign's own score of a part made
  from a lot atomized at the true liquidus plus the design's superheat), at the design's own settings, averaged over
  ``K`` atomizer draws with common random numbers (the atomizer's draws move a design's utility by about 1e-5);
* the search: ``acqopt``'s GA (the planners' own operators, every limit exact) restarted ``N_GA`` times, each seeded
  with a different share of the starts (every finished run's best part at that seed, from every arm and lab of rounds
  7 and 8 and issue 605, at its own settings; round 7's oracle design at its best setting; the reference alloys; the
  best of ``N_RANDOM`` random designs with random settings), then a local climb from the best designs found
  (``climb``: random moves of the amounts and settings that shrink when they stop paying, settings pushed to their
  limits, elements switched off);
* the targets as round 7 defines them: T1 the best reference alloy at its best settings (now searched the same way,
  every setting free, the composition fixed), T2 halfway from T1 to the oracle.

Copper's 1,250 degC liquidus cap (round 8's ``CU_LIQUIDUS_CAP``, a limit of the planners' search on the open CALPHAD
node) is not a limit here: an oracle without it is at least as high, which is what "no run above it" needs; the
report says whether each copper oracle sits under the cap.

Everything is simulated.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json                 # noqa: E402
import lzma                 # noqa: E402
import math                 # noqa: E402
import pickle               # noqa: E402
import sys                  # noqa: E402
import time                 # noqa: E402
from pathlib import Path    # noqa: E402

import numpy as np          # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[4]                                   # vertical-lab
sys.path.insert(0, str(LAB))
CHECKS = LAB / "out" / "twin6" / "checks"
RUN_DIRS = {"round 7": CHECKS / "acqopt591" / "round7" / "paired" / "runs",
            "round 8": CHECKS / "acqopt591" / "round8" / "paired" / "runs",
            "issue 605": CHECKS / "bofn605" / "paired" / "runs"}
KEYS = ("flaime_al", "onr_cu")
K_SEARCH, K_FINAL = 2, 16
# the budget: seed 1's aluminum search ran first at N_RANDOM 6000, 4 GA restarts of 96 x 120 and 4 climbs of 1,500
# steps (``BIG``); every other seed and campaign at the leaner budget below, on a crowded runner
BIG = dict(N_RANDOM=6000, N_GA=4, GA_POP=96, GA_GENS=120, CLIMB_STEPS=1500, TOP_CLIMB=4)
LEAN0 = dict(N_RANDOM=2000, N_GA=3, GA_POP=64, GA_GENS=60, CLIMB_STEPS=600, TOP_CLIMB=3)   # seed 0 (both campaigns)
LEAN = dict(N_RANDOM=1000, N_GA=3, GA_POP=64, GA_GENS=50, CLIMB_STEPS=400, TOP_CLIMB=3)    # seeds 1-7 but 1 Al
N_RANDOM, N_GA, GA_POP, GA_GENS, CLIMB_STEPS, TOP_CLIMB = (LEAN[k] for k in ("N_RANDOM", "N_GA", "GA_POP", "GA_GENS",
                                                                             "CLIMB_STEPS", "TOP_CLIMB"))


# ------------------------------------------------------------------------------------------------------ the truth
_CAMPS = {}


def camp_of(key, seed):
    from twin import oracle
    k = (key, int(seed))
    if k not in _CAMPS:
        _CAMPS[k] = oracle._camp(key, int(seed))
    return _CAMPS[k]


def u_design(camp, d: dict, k: int = K_SEARCH, draw0: int = 0) -> float:
    """The mean true utility of design ``d`` (composition and every setting) over ``k`` atomizer draws (common random
    numbers: draw j is seeded ``draw0 + j``), scored as ``oracle.true_utility`` does at the design's own settings."""
    from twin import oracle
    names = [v.name for v in camp.space.process]
    proc = {n: float(d[n]) for n in names}
    return float(np.mean([oracle.true_utility(camp, d, [proc], np.random.default_rng(draw0 + j))[0]
                          for j in range(k)]))


def part_u(camp, comp, lot_proc, params, T_melt_set_TL, ox, sat):
    """A run's own part rebuilt: the lot melted as the lab melted it (its believed liquidus, ``T_melt_set_TL``), its
    recorded oxygen and satellites, the part's own settings. For checking the reconstruction against the run's
    recorded utility."""
    t = camp.truth
    run = t.atomize(comp, lot_proc, T_melt_set_TL, np.random.default_rng(0))
    lot = dict(composition=run["composition"], oxygen_ppm=ox, satellite_frac=sat, carbon_ppm=run.get("carbon_ppm", 30.0))
    p = dict(lot_proc)
    p.update(params)
    if camp.key == "flaime_al":
        part = t.build(lot, p, np.random.default_rng(0))
        return float(camp._al_score(part, t.strength(part), None)[0])
    from twin import campaign as C
    part = t.deposit(lot, p, "blown_large", np.random.default_rng(0))
    s, c = t.strength(part), t.corrosion(part)
    ref = camp._cu_ref_rate()
    ni = part["composition"].get("Ni", 0.0)
    feas = part["rel_density"] >= 0.99 and part["crack_free"]
    dd = [C._desir(s["ys_MPa"], 100, 400), C._desir(s["el_pct"], 5, 35), C._desir(3.0 * ref - c["rate_um_yr"], 0, 2.5 * ref),
          C._desir(30 - ni, 0, 30)]
    return float(np.prod(dd) ** 0.25) * (1.0 if feas else 0.0)


# ------------------------------------------------------------------------------------------------------ the runs
def _runs():
    for rnd, d in RUN_DIRS.items():
        for rp in sorted(d.glob("*.row.pkl.xz")):
            name = rp.name[:-len(".row.pkl.xz")]
            tp = d / f"{name}.trace.json.xz"
            if not tp.exists():
                continue
            lab, rest = name.split("_", 1)
            pol, s = rest.rsplit("_s", 1)
            yield rnd, lab, pol, int(s), rp, tp


def collect():
    """Every finished run's best tested part per campaign (true utility as the run recorded it), the design behind it
    at the settings that part was made at (its lot's atomizer settings and the part's own print or deposit settings),
    and that design scored by this script's truth: rebuilt as the lab made it (a check) and at the true liquidus (the
    oracle's own scoring)."""
    from twin import spaces as SP
    out = []
    for rnd, lab, pol, seed, rp, tp in _runs():
        row = pickle.load(lzma.open(rp))
        tr = json.load(lzma.open(tp, "rt"))
        stopped = row.get("stopped")
        for k in KEYS:
            c = row["campaigns"][k]
            dem = [x for x in c["demonstrated"] if not x.get("ref")]
            rec = dict(round=rnd, lab=lab, policy=pol, seed=seed, campaign=k, best_new=float(c["best_new"]),
                       days=row.get("days_run"), stopped=bool(stopped), n_tested=int(c.get("n_new_alloys") or 0))
            if not dem or c["best_new"] <= 0:
                rec.update(design=None)
                out.append(rec)
                continue
            b = max(dem, key=lambda x: x["u"])
            xs = [x for x in tr["campaigns"][k]["designs"] if x["id"] == b["design"]]
            if not xs:
                rec.update(design=None, why="design not in the trace")
                out.append(rec)
                continue
            x = xs[0]
            camp = camp_of(k, seed)
            sp = SP.SPACES[k]
            comp = sp.composition(x["design"])
            lots = {L["id"]: L for L in x.get("lots") or []}
            cands = []
            for B in x.get("builds") or []:
                if k == "flaime_al" and not B.get("tested"):
                    continue
                if k == "onr_cu" and not (B.get("mode") == "blown_large" and B.get("tensile") and B.get("immersion")):
                    continue
                L = lots.get(B["lot"])
                if L is None or L.get("oxygen_true") is None:
                    continue
                params = B["params"] if isinstance(B["params"], dict) else B["params"][0]
                runs = [r for r in L.get("runs") or [] if not r.get("failed")]
                tm = float(np.mean([r["T_melt"] for r in runs])) if runs else None
                lot_proc = dict(L["proc"])
                set_tl = (tm - lot_proc["superheat_K"]) if tm is not None else x.get("TL_believed")
                u_lab = part_u(camp, comp, lot_proc, params, set_tl, L["oxygen_true"], L["sat_true"])
                cands.append((abs(u_lab - b["u"]), u_lab, B, L, params, tm))
            if not cands:
                rec.update(design=None, why="no tested part rebuilt")
                out.append(rec)
                continue
            _, u_lab, B, L, params, tm = min(cands, key=lambda t: t[0])
            d = {e: float(x["design"].get(e, 0.0)) for e in sp.elements}
            d.update({n: float(L["proc"][n]) for n in ("superheat_K", "pour_mbar", "amplitude")})
            d.update({n: float(v) for n, v in params.items() if n not in ("superheat_K", "pour_mbar", "amplitude")})
            u_true_tl = u_design(camp, d, k=8)
            th = camp.truth.thermo(comp)
            tl_true = th["T_liquidus_C"] if k == "flaime_al" else th["liquidus_C"]
            rec.update(design_id=int(b["design"]), u_recorded=float(b["u"]), u_rebuilt=round(u_lab, 5),
                       u_true_liquidus=round(u_true_tl, 5), design=d, T_melt=tm, TL_true=round(float(tl_true), 2),
                       sh_true=round(tm - tl_true, 2) if tm is not None else None,
                       t_d=round(b["t_h"] / 24.0, 3))
            out.append(rec)
            print(rnd, lab, pol, seed, k, "best", round(c["best_new"], 4), "rebuilt", round(u_lab, 4), "true TL",
                  round(u_true_tl, 4), flush=True)
    (HERE / "runs606.json").write_text(json.dumps(out, indent=1))
    return out


def sh_range():
    """The true superheats (melt temperature less the true liquidus) of the lots behind every tested part in the
    finished runs, by campaign: (min, max)."""
    out = {k: [math.inf, -math.inf] for k in KEYS}
    for rnd, lab, pol, seed, rp, tp in _runs():
        tr = json.load(lzma.open(tp, "rt"))
        for k in KEYS:
            for x in tr["campaigns"][k]["designs"]:
                if not x.get("true"):
                    continue
                for L in x.get("lots") or []:
                    for r in L.get("runs") or []:
                        if not r.get("failed") and r.get("sh_true") is not None:
                            out[k][0] = min(out[k][0], float(r["sh_true"]))
                            out[k][1] = max(out[k][1], float(r["sh_true"]))
    return out


# ------------------------------------------------------------------------------------------------------ the search
class TrueAcq:
    """``acqopt.optimize``'s acquisition interface on the truth: designs in ``Domain`` units -> mean true utility over
    ``k`` atomizer draws (common random numbers). Counts its evaluations."""

    def __init__(self, camp, dom, k=K_SEARCH):
        self.camp, self.dom, self.k = camp, dom, int(k)
        self.n_eval = 0
        self.cache = {}

    def value(self, z):
        key = tuple(np.round(np.asarray(z, float), 9))
        v = self.cache.get(key)
        if v is None:
            v = u_design(self.camp, self.dom.to_design(z), k=self.k)
            self.cache[key] = v
            self.n_eval += 1
        return v

    def __call__(self, Z):
        Z = np.atleast_2d(np.asarray(Z, float))
        return np.array([self.value(z) for z in Z])


def _starts(seed, key, dom, rng):
    """Designs (Domain units) to seed the search with, and what each is."""
    from twin import spaces as SP
    sp = SP.SPACES[key]
    S, why = [], []
    runs = json.loads((HERE / "runs606.json").read_text()) if (HERE / "runs606.json").exists() else []
    for r in runs:
        # every finished run's best part, from this seed and from the others (the truth's random field moves a
        # seed's landscape a few percent, so another seed's best is a good start too; seeds 4-7 have no runs yet)
        if r["campaign"] == key and r.get("design"):
            tag = f"run {r['round']} {r['lab']} {r['policy']} s{r['seed']} ({r['u_recorded']:.4f} at s{r['seed']})"
            S.append(dom.from_design(r["design"]))
            why.append(tag)
            if r.get("sh_true") is not None:
                # the same part's melt as the oracle melts (the true liquidus plus a superheat): the run's own true
                # superheat, within the planners' superheat limits
                d = dict(r["design"])
                d["superheat_K"] = float(np.clip(r["sh_true"], dom.plo[0], dom.phi[0]))
                S.append(dom.from_design(d))
                why.append(tag + ", at its true superheat")
    from twin import policies as P1
    base = dict(P1.AL_PROC if key == "flaime_al" else P1.CU_PROC)
    for s7 in range(8):                                  # round 7's oracle designs (cached for seeds 0-3)
        t7 = LAB / "out" / "twin6" / "targets7" / f"seed{s7}.json"
        if not t7.exists():
            continue
        o = json.loads(t7.read_text())["campaigns"][key]
        d = dict(o["oracle_design"])
        for n, v in base.items():
            d.setdefault(n, v)
        S.append(dom.from_design(d))
        why.append(f"round 7's oracle design for seed {s7}")
        if s7 != seed:
            continue
        for name, ref in o["references"].items():
            if ref.get("proc"):
                dr = {e: SP.REFERENCE[key][name].get(e, 0.0) for e in sp.elements}
                dr.update(ref["proc"])
                S.append(dom.from_design(dr))
                why.append(f"reference {name}")
    return S, why


def _clean(dom, Z):
    """Exact designs only (``Domain.check_exact``), each its nearest exact point if it isn't."""
    out = []
    for z in Z:
        z = np.asarray(z, float)
        if dom.check_exact(z):
            zz = dom.make_exact(z)
            if zz is None or dom.check_exact(zz):
                continue
            z = zz
        out.append(z)
    return out


def climb(acq, dom, z0, v0, rng, steps=CLIMB_STEPS):
    """A local climb on the truth from an exact design: each step moves a random subset of the amounts (on the unit
    scale) and of the settings (on their unit scale, log where the space is), sometimes to a setting's limit or an
    element to 0, keeps the move if it is exact and better, and halves the step after 60 misses in a row (and grows it
    after a hit). Returns the best design and value."""
    z, v = np.asarray(z0, float).copy(), float(v0)
    E = dom.E
    hi = dom.hi
    s_amt, s_proc = 0.05, 0.10
    miss = 0
    for _ in range(int(steps)):
        c = z.copy()
        r = rng.random()
        if r < 0.10:                                       # a setting to one of its limits
            j = int(rng.integers(dom.P))
            c[E + j] = dom.plo[j] if rng.random() < 0.5 else dom.phi[j]
        elif r < 0.15:                                     # an element off
            on = np.where(c[:E] > 0)[0]
            if len(on) <= dom.k_range[0]:
                continue
            c[int(rng.choice(on))] = 0.0
        else:
            on = np.where(c[:E] > 0)[0]
            m = rng.random(E) < 0.3
            m &= c[:E] > 0
            if not m.any() and len(on):
                m[int(rng.choice(on))] = True
            c[:E] = np.where(m, np.clip(c[:E] + rng.normal(0, s_amt, E) * hi, 0.0, hi), c[:E])
            mp = rng.random(dom.P) < 0.4
            u = dom.to_unit(c[None])[0, E:]
            u = np.where(mp, np.clip(u + rng.normal(0, s_proc, dom.P), 0.0, 1.0), u)
            c[E:] = dom.from_unit(np.concatenate([dom.to_unit(c[None])[0, :E], u])[None])[0, E:]
        if dom.check_exact(c):
            cc = dom.make_exact(c)
            if cc is None or dom.check_exact(cc):
                continue
            c = cc
        vc = acq.value(c)
        if vc > v + 1e-12:
            z, v = c, vc
            miss = 0
            s_amt, s_proc = min(s_amt * 1.5, 0.2), min(s_proc * 1.5, 0.3)
        else:
            miss += 1
            if miss >= 60:
                s_amt, s_proc = max(s_amt * 0.5, 1e-4), max(s_proc * 0.5, 1e-4)
                miss = 0
    return z, v


def search(seed: int, key: str, out_dir: Path | None = None) -> dict:
    from twin.opt import acqopt as AO
    from twin import spaces as SP
    out_dir = out_dir or (HERE / "search")
    out_dir.mkdir(parents=True, exist_ok=True)
    t0, c0 = time.time(), time.process_time()
    camp = camp_of(key, seed)
    sp = SP.SPACES[key]
    dom = AO.Domain(sp)
    acq = TrueAcq(camp, dom)
    rng = np.random.default_rng([seed, 606, KEYS.index(key)])
    S, why = _starts(seed, key, dom, rng)
    S = _clean(dom, S)
    # random designs with random settings, the best of them as further starts
    R = dom.sample_uniform(N_RANDOM, rng)
    vR = acq(R)
    order = np.argsort(-vR)
    rand_best = [R[i] for i in order[:48] if vR[i] > 0]
    vS = acq(np.array(S)) if S else np.zeros(0)
    log = dict(starts=[dict(what=w, value=round(float(v), 5)) for w, v in zip(why, vS)],
               random=dict(n=int(N_RANDOM), positive=int((vR > 0).sum()), best=round(float(vR.max()), 5)))
    pool = [(float(v), z) for v, z in zip(vS, S)] + [(float(vR[i]), R[i]) for i in order[:48]]
    ga_log = []
    for g in range(N_GA):
        # restart g: the best designs so far (every start and earlier restarts' ends), best first, then a different
        # slice of the random best; the GA keeps the first pop / 2 as seeds
        ranked = [z for _, z in sorted(pool, key=lambda t: -t[0])]
        seeds = ranked[:36] + rand_best[g * 12:(g + 1) * 12]
        cfg = AO.GAConfig(pop=GA_POP, gens=GA_GENS, n_seed=min(len(seeds), GA_POP // 2), polish_top=0, keep_log=False)
        res = AO.optimize(acq, dom, np.array(seeds), seed=int(seed * 1000 + g), cfg=cfg, polish_on=False)
        pop = res.get("pop")
        if res["z"] is not None:
            pool.append((float(res["value"]), np.asarray(res["z"], float)))
        if pop is not None:
            for z in pop[:6]:
                pool.append((acq.value(z), np.asarray(z, float)))
        ga_log.append(dict(restart=g, value=round(float(res["value"]), 5), evals=int(res.get("ga_n_eval", 0))))
        print(seed, key, "GA", g, round(float(res["value"]), 5), "evals", acq.n_eval, flush=True)
    # local climbs from the best distinct designs (distinct element sets first)
    pool.sort(key=lambda t: -t[0])
    picked, seen = [], set()
    for v, z in pool:
        k = tuple((np.asarray(z)[:dom.E] > 0).tolist())
        if k in seen:
            continue
        seen.add(k)
        picked.append((v, z))
        if len(picked) >= TOP_CLIMB:
            break
    climbs = []
    for i, (v, z) in enumerate(picked):
        zc, vc = climb(acq, dom, z, v, np.random.default_rng([seed, 7, i]))
        climbs.append(dict(start=round(v, 5), end=round(vc, 5)))
        pool.append((vc, zc))
        print(seed, key, "climb", i, round(v, 5), "->", round(vc, 5), flush=True)
    pool.sort(key=lambda t: -t[0])
    # the final scoring: the best few re-scored on K_FINAL fresh atomizer draws
    final = []
    for v, z in pool[:12]:
        d = dom.to_design(z)
        final.append((u_design(camp, d, k=K_FINAL, draw0=1000), v, z))
    final.sort(key=lambda t: -t[0])
    uf, v2, zb = final[0]
    db = dom.to_design(zb)
    comp = sp.composition(db)
    th_open = camp.truth.sim_open(comp) if key == "onr_cu" else None
    res = dict(seed=int(seed), campaign=key, oracle=round(float(uf), 5), oracle_k2=round(float(v2), 5),
               design={k2: round(float(x), 5) for k2, x in db.items()},
               open_liquidus_C=round(float(th_open["liquidus_C"]), 1) if th_open else None,
               evals=int(acq.n_eval), cpu_s=round(time.process_time() - c0, 1), wall_s=round(time.time() - t0, 1),
               ga=ga_log, climbs=climbs, log=log,
               top=[dict(u=round(float(a), 5), design={k2: round(float(x), 4) for k2, x in dom.to_design(z).items()})
                    for a, _, z in final[:5]])
    (out_dir / f"s{seed}_{key}.json").write_text(json.dumps(res, indent=1))
    return res


def tune_reference(seed: int, key: str, name: str, steps: int = 500, n_random: int = 300) -> dict:
    """A reference alloy at its best settings: the composition fixed, every setting searched (random settings, then
    the climb on the settings alone, limits included)."""
    from twin.opt import acqopt as AO
    from twin import spaces as SP
    camp = camp_of(key, seed)
    sp = SP.SPACES[key]
    dom = AO.Domain(sp)
    acq = TrueAcq(camp, dom)
    rng = np.random.default_rng([seed, 17, KEYS.index(key)])
    base = {e: SP.REFERENCE[key][name].get(e, 0.0) for e in sp.elements}
    best_v, best_z = -1.0, None
    for i in range(n_random):
        d = dict(base)
        for v in sp.process:
            uu = rng.random()
            if rng.random() < 0.15:
                uu = float(rng.integers(2))
            d[v.name] = float(v.from_unit(uu))
        z = dom.from_design(d)
        val = acq.value(z)
        if val > best_v:
            best_v, best_z = val, z
    z, v = best_z.copy(), best_v
    s, miss = 0.1, 0
    E = dom.E
    for _ in range(steps):
        c = z.copy()
        u = dom.to_unit(c[None])[0]
        if rng.random() < 0.15:
            j = int(rng.integers(dom.P))
            u[E + j] = float(rng.integers(2))
        else:
            mp = rng.random(dom.P) < 0.5
            u[E:] = np.where(mp, np.clip(u[E:] + rng.normal(0, s, dom.P), 0.0, 1.0), u[E:])
        c[E:] = dom.from_unit(u[None])[0, E:]
        vc = acq.value(c)
        if vc > v + 1e-12:
            z, v, miss = c, vc, 0
            s = min(s * 1.5, 0.3)
        else:
            miss += 1
            if miss >= 60:
                s, miss = max(s * 0.5, 1e-4), 0
    uf = u_design(camp, dom.to_design(z), k=K_FINAL, draw0=1000)
    return dict(utility=round(float(uf), 5), proc={v.name: round(float(z[E + j]), 4) for j, v in enumerate(sp.process)})


def references(seed: int, key: str) -> dict:
    from twin import spaces as SP
    return {name: tune_reference(seed, key, name) for name in SP.REFERENCE[key]}


def job(seed: int, key: str, budget: str = "lean"):
    """One seed and campaign: the oracle's search and the references' tuning -> search/s{seed}_{key}.json."""
    global N_RANDOM, N_GA, GA_POP, GA_GENS, CLIMB_STEPS, TOP_CLIMB
    B = BIG if budget == "big" else (LEAN0 if budget == "lean0" else LEAN)
    N_RANDOM, N_GA, GA_POP, GA_GENS, CLIMB_STEPS, TOP_CLIMB = (B[k] for k in ("N_RANDOM", "N_GA", "GA_POP", "GA_GENS",
                                                                              "CLIMB_STEPS", "TOP_CLIMB"))
    t0 = time.process_time()
    res = search(seed, key)
    res["budget"] = dict(B, name=budget)
    res["references"] = references(seed, key)
    res["references_cpu_s"] = round(time.process_time() - t0 - res["cpu_s"], 1)
    (HERE / "search" / f"s{seed}_{key}.json").write_text(json.dumps(res, indent=1))
    print("done", seed, key, res["oracle"], "cpu", res["cpu_s"], "refs", res["references_cpu_s"], flush=True)


def stopped_check(name="vertical_gpbo7_s1", key="flaime_al", seed=1, top=12):
    """Round 8's stopped run (``gpbo7``, automated lab, seed 1, stopped at day 286 with no row): its last search's
    model inputs (``paired/logs/decisions/NAME/KEY.snapshots.tar.xz``) hold every tested design at its settings and
    its measured utility. The ``top`` best measured, scored by the truth at every true superheat from -50 to 350 K (a
    wider range than any lab's melts behind a tested part, so the largest is an upper bound on what the run recorded
    for them)."""
    import io
    import tarfile
    from twin.opt import acqopt as AO
    from twin import spaces as SP
    tp = CHECKS / "acqopt591" / "round8" / "paired" / "logs" / "decisions" / name / f"{key}.snapshots.tar.xz"
    with tarfile.open(tp, "r:xz") as tf:
        mem = sorted((m for m in tf.getmembers() if m.name.endswith(".npz")), key=lambda m: m.name)[-1]
        z = np.load(io.BytesIO(tf.extractfile(mem).read()))
        base, obs = np.asarray(z["base"]), np.asarray(z["obs"])
    dom = AO.Domain(SP.SPACES[key])
    camp = camp_of(key, seed)
    order = np.argsort(-obs)[:top]
    out = []
    for i in order:
        zz = dom.from_unit(base[i][None])[0]
        d = dom.to_design(zz)
        best = 0.0
        for sh in np.linspace(-50.0, 350.0, 41):
            dd = dict(d, superheat_K=float(sh))
            best = max(best, u_design(camp, dd, k=2))
        out.append(dict(measured=round(float(obs[i]), 4), true_max_over_melts=round(best, 4),
                        true_at_design_superheat=round(u_design(camp, d, k=2), 4)))
    return dict(run=name, campaign=key, seed=seed, snapshot=mem.name, n_tested=int(len(obs)), top=out,
                max_true=max(x["true_max_over_melts"] for x in out))


def validate():
    """Each run's best part scored the oracle's way (a lot atomized at the true liquidus) at its own true superheat
    (within the planners' 50-250 K) and its own settings, beside what the run recorded: how far the oracle's scoring is
    from the runs'. Adds ``u_oracle_way`` to ``runs606.json``."""
    runs = json.loads((HERE / "runs606.json").read_text())
    for r in runs:
        if not r.get("design") or r.get("sh_true") is None:
            continue
        d = dict(r["design"])
        d["superheat_K"] = float(np.clip(r["sh_true"], 50.0, 250.0))
        r["u_oracle_way"] = round(u_design(camp_of(r["campaign"], r["seed"]), d, k=4), 5)
    (HERE / "runs606.json").write_text(json.dumps(runs, indent=1))


def report():
    """search/*.json -> oracle606.json (per seed and campaign: the new oracle and targets, round 7's, the best run
    there) and oracle606.md; the check that no run's best tested true utility is above its seed's new oracle."""
    runs = json.loads((HERE / "runs606.json").read_text())
    res = {}
    for f in sorted((HERE / "search").glob("s*_*.json")):
        r = json.loads(f.read_text())
        res[(r["seed"], r["campaign"])] = r
    table, checks = {}, []
    for (seed, key), r in sorted(res.items()):
        refs = r["references"]
        sota = max(refs, key=lambda n: refs[n]["utility"])
        t1 = float(refs[sota]["utility"])
        orc = float(r["oracle"])
        old = None
        t7 = LAB / "out" / "twin6" / "targets7" / f"seed{seed}.json"
        if t7.exists():
            o = json.loads(t7.read_text())["campaigns"][key]
            old = dict(T1=o["T1"], oracle=o["oracle"], T2=o["T2"], sota=o["sota"])
        mine = [x for x in runs if x["seed"] == seed and x["campaign"] == key]
        best = max(mine, key=lambda x: x["best_new"], default=None)
        for x in mine:
            checks.append(dict(run=f"{x['round']} {x['lab']} {x['policy']} s{seed}", campaign=key,
                               best=round(x["best_new"], 4), oracle=round(orc, 4),
                               old_oracle=old["oracle"] if old else None,
                               above=bool(x["best_new"] > orc + 1e-9),
                               above_old=bool(old and x["best_new"] > old["oracle"] + 1e-9),
                               ratio=round(x["best_new"] / orc, 4) if orc > 0 else None))
        table.setdefault(str(seed), {})[key] = dict(
            T1=round(t1, 4), oracle=round(orc, 4), T2=round(t1 + 0.5 * (orc - t1), 4), sota=sota,
            references=refs, oracle_design=r["design"], open_liquidus_C=r.get("open_liquidus_C"),
            old=old, best_run=dict(u=round(best["best_new"], 4), run=f"{best['round']} {best['lab']} {best['policy']}")
            if best else None,
            search=dict(evals=r["evals"], cpu_s=r["cpu_s"], references_cpu_s=r.get("references_cpu_s"),
                        budget=r.get("budget"), ga=r["ga"], climbs=r["climbs"]))
    stopped = None
    sp_ = HERE / "stopped606.json"
    if sp_.exists():
        stopped = json.loads(sp_.read_text())
    out = dict(method=__doc__.split("**The oracle here**")[1].split("Everything is simulated")[0].strip(),
               seeds=table, checks=checks, stopped=stopped,
               n_above=sum(c["above"] for c in checks), n_above_old=sum(c["above_old"] for c in checks),
               max_ratio=max((c["ratio"] for c in checks if c["ratio"] is not None), default=None))
    (HERE / "oracle606.json").write_text(json.dumps(out, indent=1))
    L = ["# Step 5 (PR 606): an oracle no run beats, and each seed's targets from it", "",
         "Written by `oracle606.py report` from `search/*.json` and `runs606.json`. Everything is simulated.", "",
         "| Seed | Campaign | Round 7's oracle | New oracle | Best run there (which) | Round 7's T1 / T2 | New T1 (best reference) | New T2 | Search evaluations, CPU s (refs) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for seed in sorted(table, key=int):
        for key, t in table[seed].items():
            o = t["old"]
            br = t["best_run"]
            L.append(f"| {seed} | {key} | {o['oracle'] if o else '–'} | {t['oracle']:.4f} | "
                     f"{(str(br['u']) + ' (' + br['run'] + ')') if br else '–'} | "
                     f"{(str(o['T1']) + ' / ' + str(o['T2'])) if o else '–'} | {t['T1']:.4f} ({t['sota']}) | {t['T2']:.4f} | "
                     f"{t['search']['evals']:,}, {t['search']['cpu_s']:.0f} ({t['search']['references_cpu_s'] or 0:.0f}) |")
    L += ["", f"**Runs above their seed's oracle:** new oracle {out['n_above']} of {len(checks)} run-campaigns "
          f"(largest best/oracle {out['max_ratio']}); round 7's oracle {out['n_above_old']} of "
          f"{sum(1 for c in checks if c['old_oracle'] is not None)}."]
    ab_old = [c for c in checks if c["above_old"]]
    if ab_old:
        L += ["", "Above round 7's oracle: " + "; ".join(f"{c['run']} {c['campaign']} {c['best']} > {c['old_oracle']}"
                                                         for c in ab_old) + "."]
    ab = [c for c in checks if c["above"]]
    if ab:
        L += ["", "Above the new oracle: " + "; ".join(f"{c['run']} {c['campaign']} {c['best']} > {c['oracle']}"
                                                     for c in ab) + "."]
    gaps = [(r["u_oracle_way"] - r["u_recorded"], r) for r in runs if r.get("u_oracle_way") is not None]
    if gaps:
        g_lo = min(gaps, key=lambda t: t[0])
        L += ["", f"**The oracle's scoring against the runs'.** Each run's best part, scored the oracle's way (a lot "
              "atomized at the true liquidus plus the part's own true superheat, within 50-250 K, at its own settings), "
              f"is within {max(abs(g) for g, _ in gaps):.4f} of what the run recorded ({len(gaps)} parts; largest "
              f"shortfall {g_lo[0]:+.4f}, {g_lo[1]['round']} {g_lo[1]['lab']} {g_lo[1]['policy']} s{g_lo[1]['seed']}, "
              f"true superheat {g_lo[1]['sh_true']} K). The runs' designs are among the search's starts."]
    if stopped:
        L += ["", f"Round 8's stopped run ({stopped['run']}, {stopped['campaign']}, no row): of its {stopped['n_tested']} "
              f"tested designs, the {len(stopped['top'])} best measured score at most {stopped['max_true']} in truth at "
              "any melt from -50 to 350 K true superheat."]
    (HERE / "oracle606.md").write_text("\n".join(L) + "\n")
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "collect":
        collect()
    elif cmd == "shrange":
        print(json.dumps(sh_range()))
    elif cmd == "stopped":
        (HERE / "stopped606.json").write_text(json.dumps(stopped_check(), indent=1))
    elif cmd == "validate":
        validate()
    elif cmd == "report":
        report()
    elif cmd == "job":
        job(int(sys.argv[2]), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "lean")
    else:
        raise SystemExit(f"unknown command {cmd}")
