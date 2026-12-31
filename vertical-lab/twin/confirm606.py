"""PR 606: confirm before recommending, the same rule for every arm (random search included).

Round 8 (``out/twin6/checks/acqopt591/round8/``, section 4) found that the recommended alloy, the tested alloy with the
largest posterior mean of the utility, was often one lucky test whose true utility is 0. A real lab would build and
test its best candidates again before naming one. This module is that step, run by the lab, not by the planner:

* **When.** At fixed simulated days (``DAYS``, aluminum: days 300 and 330), whatever the arm.
* **Which.** The ``TOP_K`` (3) new alloys with the largest posterior mean utility, constraints included, under the
  common models: gpbo7's quantity models (``bo7.Fit``: a BoTorch ``SingleTaskGP`` per measured quantity, a fresh MAP
  fit) fitted to the arm's own measurements that day (the planner's view, nothing hidden), scored by
  ``bo7.recommend``'s rule (the mean over 512 Sobol draws of the utility times every constraint met). An alloy
  confirmed at an earlier date is not sent again; the next one down takes its place. An aluminum alloy above the
  mineral-burden cap is never a candidate (``over_cap``, the planner's own rule: its utility is 0; PR 606).
* **What.** The build of the candidate's best measured test, repeated exactly: a print on the same lot (all nine cube
  settings and the bars' place as before) if it holds the powder a print needs (``PRINT_G``), else on another lot of
  the same design that does, else a new lot of the design (atomized, then printed by the planner's own step, as any
  lot is). The planner's own step tests the build if it is sound, as for any build. It costs the lab's time and money
  like any print (and lot), and it waits for the printer like any downstream step (``GPBO3.rejected``; a confirmation
  turned away for capacity waits at the front of the planner's list, one turned away for any other reason is recorded
  and dropped).
* **Recommending.** At ``REC_DAYS`` and at the end, the alloy with the largest posterior mean (round 8's rule, now on
  data that include the repeats) and, beside it, the alloy with the largest low quantile (``QUANT``, the 10th
  percentile) of the same posterior utility: a guard against the winner's curse, since a constrained utility's 10th
  percentile is 0 unless the models give the alloy at least a 90 % chance of passing every rule.

**Part 2's rule** (stage 0, 2026-12-31; ``RULE = "part2"``, which the benchmark's job script sets; the library default
``"pilot"`` reproduces the pilot's runs). PR 606's part 2 (``out/twin6/checks/pilot606/results/noise/``) replayed this
rule on the pilot's saved data and chose V1 + V2 + V3 on seeds 0-3: the crack model on each build's nine-cube mean
with each build's known variance and a learned extra noise (``noisefix606.fit_fixed``), the other quantity models as
before, and every candidate scored on the predictive distribution of a new measurement (each model's noise added to
the posterior draws; the crack model's per row: the row's own variance plus the learned extra), not the latent value.
``rank`` uses it for aluminum, so both the confirmations and the recommendations follow it, for every arm. The pilot's
rule is recorded beside it (``rec_v0``). Copper keeps the pilot's rule (part 2 studied aluminum; a copper deposit's
blocks are each a row already).

Copper has no confirmation step: a copper confirmation is a second large deposit (1–2 kg of powder, usually a new
atomization) and a 30-day immersion, and in one simulated year most arms test 0–3 copper alloys in the conventional lab
(round 8). Copper's recommendations are reported by both rules without it.

The truth is read only to report the true utility of what was recommended (``Campaign.demonstrated``: the twin's own
score of each tested part), never to choose. The candidate fits save and restore every random state, so the run's own
draws are untouched except by the confirmation work itself. Everything is simulated.
"""
from __future__ import annotations

import random
import time

import numpy as np

DAYS = {"flaime_al": (300, 330)}       # confirmation dates, per campaign (simulated days)
RULE = "pilot"                          # "part2": part 2's rule for aluminum (stage 0); "pilot": the pilot's
TOP_K = 3
QUANT = 0.10                            # the low quantile of the posterior utility
MC = 512
PRINT_G = 30.0                          # the powder a print needs (``bo7.PRINT_G``)
REC_DAYS = (120, 150, 180, 210, 240, 270, 300, 330, 365)


def _is_ref(space, comp, refs):
    return any(all(abs(comp.get(e, 0.0) - r[e]) < 0.06 for e in r) for r in refs)


def rows_with_designs(key, v, dom, nine=False):
    """``bo7.data_al`` / ``data_cu`` for a view and the design behind each baseline row (each tested part), in order
    (round 8's ``run8.rows_with_designs``). ``nine`` False: the pilot's rows (the bars cube's crack reading) whatever
    the module's noise mode, so that ``rec_v0`` in a ``noise=fixed`` run is the pilot's rule (review of 2026-12-31)."""
    from twin.opt import bo7

    class _CuRef:
        @staticmethod
        def cu_ref_rate(v_):
            return bo7.cu_reference(v_)

    al = key == "flaime_al"
    D = bo7.data_al(None, v, dom, nine=nine) if al else bo7.data_cu(_CuRef, v, dom)
    dids = []
    if al:
        tested = {t["build"] for t in v["tests"] if t.get("build") is not None}
        for bid, B in v["builds"].items():
            if bid in tested:
                dids.append(B["design"])
    else:
        for Dp in v["deposits"].values():
            if Dp.get("lot") is None:
                continue
            if Dp["mode"] == "blown_large" and isinstance(Dp.get("tensile"), dict) and \
                    isinstance(Dp.get("immersion"), dict):
                dids.append(Dp["design"])
    assert len(dids) == len(D.base), (len(dids), len(D.base))
    return D, dids


def posterior_scores(key, models, Xb, dom, ref_rate, mc=MC, seed=0, q=QUANT, noise=None):
    """At each tested row (unit coordinates): the posterior mean of the utility with the density bar and crack rule as
    hard constraints (``bo7.recommend``'s rule, the same objective, constraints and Sobol draws), and its ``q``
    quantile over the same draws. ``noise`` (rows x outputs, variances in the outputs' units; part 2's V1): the draws
    are of a new measurement, the posterior's plus each output's noise (``NormalQMCEngine`` draws, seed + 7717, as
    part 2's ``replay606.scores``)."""
    import warnings
    import torch
    from botorch.sampling import SobolQMCNormalSampler
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    Xb = np.asarray(Xb, float).reshape(-1, dom.d)
    if not len(Xb):
        return np.zeros(0), np.zeros(0), np.zeros(0)
    acq = bo7.Acq(key, models, Xb, np.zeros((0, dom.d)), bo7.MadeModel([0]), AO.CostModel(1000.0, np.zeros(dom.E)),
                  dom, seed=seed, ref_rate=ref_rate, mc=8)
    X = torch.as_tensor(Xb, dtype=torch.double)
    mean, qv, pf = np.empty(len(Xb)), np.empty(len(Xb)), np.empty(len(Xb))
    Z = NV = None
    if noise is not None:
        from botorch.sampling.qmc import NormalQMCEngine
        m_out = len(bo7.AL_OUT if key == "flaime_al" else bo7.CU_OUT)
        Z = NormalQMCEngine(d=m_out, seed=int(seed) + 7717).draw(int(mc)).to(torch.double)      # (mc, m)
        NV = torch.as_tensor(np.asarray(noise, float), dtype=torch.double)                     # (n, m)
    with torch.no_grad(), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        sampler = SobolQMCNormalSampler(sample_shape=torch.Size([int(mc)]), seed=int(seed))
        for i in range(0, len(Xb), 64):
            x = X[i:i + 64].unsqueeze(-2)
            S = sampler(acq.model.posterior(x))
            if Z is not None:
                S = S + NV[i:i + 64].sqrt()[None, :, None, :] * Z[:, None, None, :]
            u = acq.objective_fn(S, x)
            feas = torch.ones_like(u)
            for c in acq.cons:
                feas = feas * (c(S) <= 0).to(u)
            uf = (u * feas).reshape(int(mc), -1)
            mean[i:i + 64] = uf.mean(0).numpy()
            qv[i:i + 64] = torch.quantile(uf, q, dim=0).numpy()
            pf[i:i + 64] = feas.reshape(int(mc), -1).mean(0).numpy()
    return mean, qv, pf


def over_cap(key, comp) -> bool:
    """PR 606: an aluminum composition above the mineral-burden cap, by the planner's own rule
    (``policies.al_obs_utility``: ``usgs.mineral_burden(comp)["mbs_lin"] > 0.174``, utility 0). Copper has no such
    rule."""
    if key != "flaime_al":
        return False
    from twin import usgs
    from twin.opt import bo7
    return usgs.mineral_burden(comp)["mbs_lin"] > bo7.AL_MBS_MAX


def rank(key, v, seed=0, rule=None):
    """The common models fitted to a view and every new alloy tested, scored: ``{did: dict(mean, q, p_feas, n)}``
    (each a mean over the alloy's tested rows; ``n`` its tests), with what was fitted. None if a quantity has fewer
    than 2 rows. An alloy above the mineral-burden cap (``over_cap``) is neither recommended nor confirmed: its utility
    is 0 by a rule the lab knows (PR 606). The objective already scores it 0; leaving it out also settles ties at 0. Its
    rows still train the models. ``rule`` (default ``RULE``): ``"part2"`` scores aluminum by part 2's rule (the module
    docstring), ``"pilot"`` by the pilot's."""
    rule = RULE if rule is None else rule
    if rule == "part2" and key == "flaime_al":
        return rank_part2(key, v, seed=seed)
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    space = SP.SPACES[key]
    dom = AO.Domain(space)
    D, dids = rows_with_designs(key, v, dom)
    refs = [{e: w.get(e, 0.0) for e in space.elements} for w in SP.REFERENCE[key].values()]
    comp = v["designs"]
    new = {d for d in set(dids) if not _is_ref(space, comp[d], refs)}
    capped = {d for d in new if over_cap(key, comp[d])}
    new -= capped
    names = bo7.AL_OUT if key == "flaime_al" else bo7.CU_OUT
    if not new or any(len(D.q[q][1]) < 2 for q in names):
        return None, dict(rows={q: len(D.q[q][1]) for q in D.q}, n_new=len(new), n_capped=len(capped))
    models = {}
    for i, q in enumerate(names):
        f = bo7.Fit(q, "gp", growth=0.0, n_min=1, seed=int(seed) * 31 + i)
        f.update(np.array(D.q[q][0]), np.array(D.q[q][1]))
        models[q] = f.model
    ref_rate = getattr(D, "cu_ref", (None, bo7.CU_REF_STATED))[1]
    m, qv, pf = posterior_scores(key, models, np.array(D.base), dom, ref_rate)
    by = {}
    for did, a, b, c in zip(dids, m, qv, pf):
        if did in new:
            by.setdefault(did, []).append((a, b, c))
    out = {did: dict(mean=float(np.mean([x[0] for x in xs])), q=float(np.mean([x[1] for x in xs])),
                     p_feas=float(np.mean([x[2] for x in xs])), n=len(xs)) for did, xs in by.items()}
    return out, dict(rows={q: len(D.q[q][1]) for q in D.q}, n_new=len(new), n_capped=len(capped))


def rank_part2(key, v, seed=0):
    """``rank`` by part 2's rule, V1 + V2 + V3 (aluminum): ``bo7.data_al(nine=True)``'s rows (the crack row each
    build's nine-cube mean, with its known variance), the yield, elongation and porosity models as the pilot's rule
    fits them, the crack model by ``noisefix606.fit_fixed``, and every tested row scored on the predictive distribution
    of a new measurement: each model's learned noise, and the crack model's row variance plus its learned extra (part
    2's ``replay606.one_date``, its ``V23|obs``)."""
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    from twin.opt import noisefix606 as NF
    space = SP.SPACES[key]
    dom = AO.Domain(space)
    D = bo7.data_al(None, v, dom, nine=True)
    tested = {t["build"] for t in v["tests"] if t.get("build") is not None}
    bids_all = list(v["builds"].keys())
    bids_t = [b for b in bids_all if b in tested]
    dids = [v["builds"][b]["design"] for b in bids_t]
    assert len(dids) == len(D.base), (len(dids), len(D.base))
    refs = [{e: w.get(e, 0.0) for e in space.elements} for w in SP.REFERENCE[key].values()]
    comp = v["designs"]
    new = {d for d in set(dids) if not _is_ref(space, comp[d], refs)}
    capped = {d for d in new if over_cap(key, comp[d])}
    new -= capped
    info = dict(rows={q: len(D.q[q][1]) for q in D.q}, n_new=len(new), n_capped=len(capped), rule="part2")
    if not new or any(len(D.q[q][1]) < 2 for q in bo7.AL_OUT):
        return None, info
    models = {}
    for i, q in enumerate(bo7.AL_OUT):
        if q == "log_crack":
            models[q] = NF.fit_fixed(D.q[q][0], D.q[q][1], D.yvar[q], int(seed) * 31 + i)
        else:
            f = bo7.Fit(q, "gp", growth=0.0, n_min=1, seed=int(seed) * 31 + i)
            f.update(np.array(D.q[q][0]), np.array(D.q[q][1]))
            models[q] = f.model
    pos = {b: k for k, b in enumerate(bids_all)}
    ix = np.array([pos[b] for b in bids_t], dtype=int)
    var9 = np.asarray(D.yvar["log_crack"], float)
    nz = np.zeros((len(bids_t), len(bo7.AL_OUT)))
    for k, q in enumerate(bo7.AL_OUT):
        m = models[q]
        sd2 = float(m.outcome_transform.stdvs.reshape(-1)[0]) ** 2
        if q == "log_crack":
            nz[:, k] = var9[ix] + float(m.likelihood.second_noise_covar.noise.reshape(-1)[0]) * sd2
        else:
            nz[:, k] = float(m.likelihood.noise.reshape(-1)[0]) * sd2
    m_, qv, pf = posterior_scores(key, models, np.array(D.base), dom, bo7.CU_REF_STATED, noise=nz)
    by = {}
    for did, a, b, c in zip(dids, m_, qv, pf):
        if did in new:
            by.setdefault(did, []).append((a, b, c))
    out = {did: dict(mean=float(np.mean([x[0] for x in xs])), q=float(np.mean([x[1] for x in xs])),
                     p_feas=float(np.mean([x[2] for x in xs])), n=len(xs)) for did, xs in by.items()}
    return out, info


def _rng_state():
    import torch
    return torch.get_rng_state(), np.random.get_state(), random.getstate()


def _set_rng_state(st):
    import torch
    torch.set_rng_state(st[0])
    np.random.set_state(st[1])
    random.setstate(st[2])


def _true(c, did, g):
    tu = [float(d["u"]) for d in c.demonstrated if d["design"] == did and d["t_h"] <= g + 1e-9]
    return (round(float(np.mean(tu)), 4) if tu else None), [round(x, 4) for x in tu]


def recommend(c, g, seed=None):
    """The rules at hour ``g`` for campaign ``c`` (its planner's view): the alloy with the largest posterior mean
    (``rec``), the one with the largest 10th percentile (``rec_q``) and the one with the largest posterior mean among
    alloys tested at least twice (``rec_conf``), each with its true utility (the twin's score of its tested parts, for
    the report only)."""
    t0 = time.process_time()
    v = c.view(g)
    sd = int(c.spec.seed) if seed is None else seed
    sc, info = rank(c.key, v, seed=sd)
    dem = [d for d in c.demonstrated if d["t_h"] <= g + 1e-9 and not d.get("ref")]
    out = dict(day=round(g / 24.0, 3), best_true=round(max((float(d["u"]) for d in dem), default=0.0), 4), **info)
    if RULE == "part2" and c.key == "flaime_al":
        # the pilot's rule beside part 2's, for the comparison with the pilot's runs (it decides nothing)
        try:
            s0, _ = rank(c.key, v, seed=sd, rule="pilot")
            if s0:
                b0 = max(s0, key=lambda d: (s0[d]["mean"], -d))
                tm, parts = _true(c, b0, g)
                out["rec_v0"] = dict(design=int(b0), mean=round(s0[b0]["mean"], 4), p_feas=round(s0[b0]["p_feas"], 4),
                                     n=s0[b0]["n"], true=tm, true_parts=parts)
            else:
                out["rec_v0"] = None
        except Exception as e:                               # noqa: BLE001 (reported, never stops the run)
            out["rec_v0"] = dict(error=repr(e))
    if not sc:
        out.update(rec=None, rec_q=None, rec_conf=None, why="fewer than 2 rows of a quantity, or no new alloy tested")
    else:
        best = max(sc, key=lambda d: (sc[d]["mean"], -d))
        best_q = max(sc, key=lambda d: (sc[d]["q"], sc[d]["mean"], -d))
        # a third rule, recorded beside the two: the largest posterior mean among alloys tested at least twice (a
        # repeat that came out unsound and was never tested does not count), None while no alloy has two tests
        conf = [d for d in sc if sc[d]["n"] >= 2]
        best_c = max(conf, key=lambda d: (sc[d]["mean"], -d)) if conf else None
        out["rec_conf"] = None
        for tag, d in (("rec", best), ("rec_q", best_q), ("rec_conf", best_c)):
            if d is None:
                continue
            tm, parts = _true(c, d, g)
            out[tag] = dict(design=int(d), **{k: round(x, 4) if isinstance(x, float) else x for k, x in sc[d].items()},
                            true=tm, true_parts=parts)
        out["top5"] = [[int(d), round(sc[d]["mean"], 4), round(sc[d]["q"], 4), sc[d]["n"]]
                       for d in sorted(sc, key=lambda d: -sc[d]["mean"])[:5]]
    out["cpu_s"] = round(time.process_time() - t0, 2)
    return out


def _measured_u(v, B, t, nine=None):
    """A tested build's utility as the lab read it: the bars cube's density and, under part 2's rule (``nine``,
    default ``RULE == "part2"``), the nine cubes' mean crack reading (V2), else the bars cube's."""
    from twin import policies as P1
    from twin.opt import noisefix606 as NF
    m = B["measured"][int(B.get("bars_at", 0))]
    tm = t["measured"]
    nine = (RULE == "part2") if nine is None else nine
    crack = NF.nine_cubes(B)["mean"] if nine else float(m["crack_density"])
    return P1.al_obs_utility(tm["ys_MPa"], tm["el_pct"], v["designs"][B["design"]], float(m["rel_density"]),
                             crack < 0.05)


def confirm_action(v, did, pol):
    """The repeat of design ``did``'s best measured test: a print on its lot (or another of its lots) at the same nine
    cube settings, or a new lot of the design. ``(action, how)``."""
    tests = [t for t in v["tests"] if t.get("build") is not None and t["design"] == did]
    best = None
    for t in tests:
        B = v["builds"].get(t["build"])
        if B is None:
            continue
        u = _measured_u(v, B, t)
        if best is None or u > best[0]:
            best = (u, t["build"], B)
    if best is None:
        return None, "no tested build"
    _, bid, B = best
    params = [dict(m.get("params") or {}) for m in B["measured"]]
    lots = [B["lot"]] + sorted(lid for lid, L in v["lots"].items() if L["design"] == did and lid != B["lot"])
    for lid in lots:
        if float(v["lots"][lid].get("remaining_g") or 0.0) >= PRINT_G:
            return (dict(kind="print", lot=lid, params=params, bars_at=int(B.get("bars_at", 0)), _confirm=int(did),
                         _confirm_of=int(bid)), "same lot" if lid == B["lot"] else "another lot")
    a = pol.powder_action(dict(v["design_inputs"][did]), v=v)
    a["_confirm"], a["_confirm_of"] = int(did), int(bid)
    return a, "new lot"


def confirm_now(c, g, done, k=TOP_K):
    """At hour ``g``: rank campaign ``c``'s new alloys (its planner's view) and put the repeat of each of the top ``k``
    not confirmed before (``done``, a set of design ids, updated) at the front of the planner's list. Returns the
    record."""
    t0 = time.process_time()
    st = _rng_state()
    try:
        v = c.view(g)
        sc, info = rank(c.key, v, seed=int(c.spec.seed))
    finally:
        _set_rng_state(st)
    rec = dict(day=round(g / 24.0, 3), campaign=c.key, **info, sent=[])
    if not sc:
        rec["why"] = "nothing to rank"
        rec["cpu_s"] = round(time.process_time() - t0, 2)
        return rec
    order = sorted(sc, key=lambda d: (-sc[d]["mean"], d))
    acts = []
    for did in order:
        if len(acts) >= k:
            break
        if did in done:
            continue
        a, how = confirm_action(v, did, c.policy)
        if a is None:
            rec["sent"].append(dict(design=int(did), skipped=how))
            continue
        done.add(did)
        acts.append(a)
        tm, parts = _true(c, did, g)
        rec["sent"].append(dict(design=int(did), how=how, kind=a["kind"], lot=a.get("lot"), of_build=a["_confirm_of"],
                                mean=round(sc[did]["mean"], 4), q=round(sc[did]["q"], 4),
                                p_feas=round(sc[did]["p_feas"], 4), n_tests=sc[did]["n"], true_before=tm,
                                true_parts_before=parts))
    c.policy.todo[0:0] = acts                  # first in the planner's list: issued at its next call
    rec["cpu_s"] = round(time.process_time() - t0, 2)
    return rec


def outcome(c, conf_records, g):
    """What became of each repeat by hour ``g``: the builds made on the confirmations' lots after they were sent, and
    their tests, measured and true (the truth for the report only)."""
    v = c.view(g)
    out = []
    for r in conf_records:
        t_sent = r["day"] * 24.0
        for s in r.get("sent", []):
            if "how" not in s:
                continue
            did = s["design"]
            tests = [t for t in v["tests"] if t.get("design") == did]
            tested_b = {t["build"]: t for t in tests if t.get("build") is not None}
            # a test and its true score are appended together (``Campaign.release``), so the k-th test of a design is
            # its k-th demonstration
            dem = [float(d["u"]) for d in c.demonstrated if d["design"] == did]
            u_of = {id(t): (dem[i] if i < len(dem) else None) for i, t in enumerate(tests)}
            builds = [(bid, B) for bid, B in v["builds"].items() if B["design"] == did and bid > s["of_build"]]
            rows = []
            for bid, B in builds:
                t = tested_b.get(bid)
                m = B["measured"][int(B.get("bars_at", 0))]
                rows.append(dict(build=int(bid), rel_density=round(float(m["rel_density"]), 5),
                                 crack=round(float(m["crack_density"]), 4), tested=t is not None,
                                 measured_u=round(_measured_u(v, B, t), 4) if t is not None else None,
                                 true_u=(round(u_of[id(t)], 4) if t is not None and u_of.get(id(t)) is not None
                                         else None)))
            out.append(dict(day_sent=r["day"], design=did, builds=rows, t_sent_h=t_sent))
    return out


def install():
    """A confirmation turned away for capacity waits at the front of the planner's list (``GPBO3.rejected`` already
    does this for a print, not for a powder action); turned away for any other reason, it is recorded and dropped."""
    from twin.opt import policies3 as P3
    if getattr(P3.GPBO3, "_confirm606", False):
        return
    old = P3.GPBO3.rejected

    def rejected(self, a, why):
        if a.get("_confirm") is not None:
            log = self.__dict__.setdefault("confirm_rejected", {})
            key = f"{a['_confirm']}:{a.get('kind')}:{why}"
            log[key] = log.get(key, 0) + 1
            if why in ("capacity", "plan"):
                self.todo.insert(0, a)
            return None
        return old(self, a, why)

    P3.GPBO3.rejected = rejected
    P3.GPBO3._confirm606 = True
