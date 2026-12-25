"""Frozen decision points of ``gpbo7`` rebuilt from a run's trace (issue 591, round 8).

Round 7's per-decision ``.npz`` logs (``TWIN_ACQOPT_LOG``) are gone; the trace (``round7/trace_row.py``) and the
decision log (``round7/paired/decisions/``) are not. ``frozen_point(trace_path, key, day)`` rebuilds what
``bo7.data_al`` would have handed the models at ``day``, and ``build_acq`` the models and acquisition the way
``round7/search_budget.py`` built them::

    import frozen
    P = frozen.frozen_point("out/twin6/checks/acqopt591/round7/paired/runs/vertical_gpbo7_s0.trace.json.xz",
                            "flaime_al", 270.4583)
    acq, dom = frozen.build_acq(P)

* **Results** are the lots, builds and tests whose result came back by ``day`` (the trace's ``t_d`` is the release
  time, ``Campaign.release``). Rows are made as ``bo7.data_al`` makes them: one row a build, at the composition, the
  lot's atomizer settings and the bars' print settings; log porosity and log crack density for every build, strength
  and log elongation for a build whose test is back; a lot is made if it gave 30 g. The trace rounds settings to
  1e-4 and densities to 1e-6, so the rows are within rounding of the run's.
* **Designs in flight** are those started before ``day`` with no test back and work still to do: started at the last
  decision that picked the design before its first lot came back (``*.decisions.jsonl.xz``, matched on the
  composition and settings), or, for a design no decision picked (the old start), ``LAG_D`` before that lot; done when
  its test came back; failed at its last result if it never had a test and nothing was pending when the run ended.
  Approximate: the engine's own pending list is not in the trace. Each is a row of ``X_pending`` at its own registered
  settings, as ``bo7`` passes them.

Aluminum (``flaime_al``) only: copper's deposits are traced differently. Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import math
from pathlib import Path

import numpy as np

LAG_D = 1.86        # median days from the deciding pick to the first lot's result (paired gpbo7 seed 0, 489 designs)


def _decisions_path(trace_path, key):
    """``.../paired/runs/<lab>_<policy>_s<seed>.trace.json.xz`` -> ``.../paired/decisions/<lab>_<key>_<policy>_s<seed>
    .decisions.jsonl.xz`` (None if absent)."""
    p = Path(trace_path)
    stem = p.name.split(".")[0]
    lab, rest = stem.split("_", 1)
    q = p.parent.parent / "decisions" / f"{lab}_{key}_{rest}.decisions.jsonl.xz"
    return q if q.exists() else None


def _domain(key):
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    dom = AO.Domain(SP.SPACES[key])
    if key == "flaime_al":
        bo7.add_cap(dom, bo7.mbs_row(dom), bo7.AL_MBS_MAX, f"MBS <= {bo7.AL_MBS_MAX}")
    return dom


def frozen_point(trace_path, key="flaime_al", day=270.0, decisions="auto"):
    """``bo7.Data``'s inputs at ``day`` from a run's trace: ``dict(q={name: (X, Y)}, made=(X, y), base, Xp, obs, info)``,
    unit rows (``Domain.to_unit``) as ``bo7.data_al`` makes them. ``decisions``: the run's decision log (``"auto"``: next
    to the trace's folder; ``None``: start a design ``LAG_D`` before its first lot came back)."""
    if key != "flaime_al":
        raise NotImplementedError("frozen_point rebuilds aluminum's rows (bo7.data_al) only")
    from twin import policies as P1
    from twin import spaces as SP
    from twin.opt import bo7
    sp = SP.SPACES[key]
    dom = _domain(key)
    tr = json.load(lzma.open(trace_path, "rt"))
    C = tr["campaigns"][key]
    day = float(day)
    if decisions == "auto":
        decisions = _decisions_path(trace_path, key)
    picks = {}
    dec_rec = None
    if decisions:
        for line in lzma.open(decisions, "rt"):
            r = json.loads(line)
            for p in r.get("picks") or []:
                z = np.asarray(p["z"], float)
                picks.setdefault(tuple(np.round(z[:dom.E], 3)), []).append((float(r["day"]), z))
            if r["day"] <= day + 1e-6:
                dec_rec = r                                      # the last decision at or before ``day``

    def zrow(des, proc=None):
        z = dom.from_design(des)
        for j, v in enumerate(dom.proc):
            if proc and proc.get(v.name) is not None:
                z[dom.E + j] = float(proc[v.name])
        return z

    made_rows, q_rows, test_rows, inflight, n_matched = [], [], [], [], 0
    for D in C["designs"]:
        if not D["lots"]:
            continue
        des = D["design"]
        lots = sorted(D["lots"], key=lambda L: (L["t_d"], L["id"]))
        builds = sorted(D["builds"], key=lambda B: (B["t_d"], B["id"]))
        tests = sorted(D["tests"], key=lambda t: t["t_d"])
        for L in lots:
            if L["t_d"] <= day:
                made_rows.append((L["t_d"], L["id"], dom.to_unit(zrow(des, L["proc"]))[0],
                                  1.0 if float(L.get("cut_g") or 0.0) >= bo7.PRINT_G else 0.0))
        # tests matched to the builds that were tested, in time order (one each in the traces of round 7)
        tested = [B for B in builds if B.get("tested")]
        tmap = {B["id"]: t for B, t in zip(tested, tests)}
        lot_of = {L["id"]: L for L in lots}
        for B in builds:
            if B["t_d"] > day:
                continue
            L = lot_of.get(B["lot"]) or {}
            proc = dict(L.get("proc") or {})
            proc.update({k: x for k, x in (B.get("params") or {}).items() if k not in proc})
            x = dom.to_unit(zrow(des, proc))[0]
            rho = float(B["meas_density"])
            crack = float(B["meas_crack"])
            q_rows.append((B["t_d"], B["id"], x, math.log(max(1.0 - rho, bo7.LOG_POR_FLOOR)),
                           math.log(max(crack, 0.0) + bo7.CRACK_OFF)))
            t = tmap.get(B["id"])
            if t is not None and t["t_d"] <= day:
                comp = sp.composition({e: des.get(e, 0.0) for e in sp.elements})
                test_rows.append((B["t_d"], B["id"], x, float(t["ys"]), math.log(max(float(t["el"]), bo7.EL_FLOOR)),
                                  P1.al_obs_utility(t["ys"], t["el"], comp, rho, crack < bo7.CRACK_FREE)))
        # in flight: started by ``day``, no test back, work left
        t_lot = lots[0]["t_d"]
        z_own = dom.from_design(des)
        cand = [d for d, zz in picks.get(tuple(np.round(z_own[:dom.E], 3)), [])
                if d <= t_lot + 1e-6 and np.allclose(zz[dom.E:], z_own[dom.E:], rtol=1e-3, atol=1e-3)]
        if cand:
            n_matched += 1
        t_start = max(cand) if cand else t_lot - LAG_D
        t_test = tests[0]["t_d"] if tests else math.inf
        live_at_end = bool(D.get("pending") or D.get("todo"))
        last = max([x["t_d"] for x in lots + builds + tests])
        t_end = t_test if tests else (math.inf if live_at_end else last)
        if t_start < day - 1e-6 and day < t_end:          # a decision's own picks are not yet in flight at it
            inflight.append((t_start, D["id"], dom.to_unit(z_own)[0]))
    made_rows.sort(key=lambda r: r[:2])
    q_rows.sort(key=lambda r: r[:2])
    test_rows.sort(key=lambda r: r[:2])
    inflight.sort(key=lambda r: r[:2])
    q = {"ys": (np.array([r[2] for r in test_rows]), np.array([r[3] for r in test_rows])),
         "log_el": (np.array([r[2] for r in test_rows]), np.array([r[4] for r in test_rows])),
         "log_por": (np.array([r[2] for r in q_rows]), np.array([r[3] for r in q_rows])),
         "log_crack": (np.array([r[2] for r in q_rows]), np.array([r[4] for r in q_rows]))}
    made = (np.array([r[2] for r in made_rows]), np.array([r[3] for r in made_rows]))
    base = np.array([r[2] for r in test_rows]).reshape(-1, dom.d)
    Xp = np.array([r[2] for r in inflight]).reshape(-1, dom.d)
    obs = np.array([r[5] for r in test_rows])
    info = dict(trace=str(trace_path), key=key, day=day, decisions=str(decisions) if decisions else None,
                rows={k: int(len(v[1])) for k, v in q.items()}, n_base=int(len(base)), n_lots=int(len(made[1])),
                n_fail_lots=int((made[1] < 0.5).sum()), pending=int(len(Xp)),
                best_obs=float(obs.max()) if len(obs) else None, designs_started_matched_to_a_pick=n_matched,
                inflight_ids=[r[1] for r in inflight])
    if dec_rec is not None:
        info["decision_log"] = dict(day=dec_rec["day"], n_q=dec_rec["n_q"], n_base=dec_rec["n_base"],
                                    n_lots=dec_rec["n_lots"], n_fail_lots=dec_rec["n_fail_lots"],
                                    pending=dec_rec["pending"], best_obs=dec_rec.get("best_obs"),
                                    picks=[dict(z=p["z"], value=p["value"], log_nei=p["log_nei"],
                                                log_p_made=p["log_p_made"]) for p in dec_rec.get("picks") or []])
    return dict(q=q, made=made, base=base, Xp=Xp, obs=obs, info=info)


def build_acq(P, key="flaime_al", seed=0, mc=128):
    """The models and the acquisition at a frozen point, as ``round7/search_budget.py`` builds them: a MAP
    ``bo7.Fit`` per quantity fitted on the point's rows, ``bo7.MadeModel`` on its lots, ``bo7.Acq`` with a constant cost
    (the cost line is not in the trace) and ``mc`` QMC samples. Returns ``(acq, dom)``."""
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    dom = _domain(key)
    fits = {}
    for k, (X, Y) in P["q"].items():
        f = bo7.Fit(k, "gp", n_min=2)
        f.update(X, Y)
        fits[k] = f
    made = bo7.MadeModel(list(range(dom.E + 3)))
    made.update(P["made"][0], P["made"][1])
    acq = bo7.Acq(key, {k: f.model for k, f in fits.items()}, P["base"], P["Xp"], made,
                  AO.CostModel(1000.0, np.zeros(dom.E)), dom, seed=seed, mc=mc)
    return acq, dom
