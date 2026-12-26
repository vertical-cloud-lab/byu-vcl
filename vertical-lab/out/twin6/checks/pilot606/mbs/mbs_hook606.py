"""PR 606, the mineral-burden cap: a read-only record of qLogNEI's incumbent at each decision, for the before/after count.

Installed by ``run_mbs606.py`` around ``pilot606.py`` (the same run, the same settings). At each model decision it reads
the first acquisition's cached baseline (the designs tested and in flight that qLogNEI kept, ``acqf.X_baseline``), the
posterior samples BoTorch drew there and the objective's values on them (``baseline_samples``, ``baseline_obj``), and
writes one line to ``OUT/NAME.inc.jsonl``:

* the per-sample incumbent: the kept row with the largest objective among those meeting every constraint in that
  sample (``compute_best_feasible_objective``'s rule), and whether that row is above the cap (MBS_lin > 0.174, from its
  amounts, ``usgs.mineral_burden``'s formula through ``bo7.mbs_row``);
* ``share_inc_capped``: the share of samples whose incumbent is a design above the cap with a positive objective;
  ``modal_capped``: whether the most frequent such incumbent is one; ``capped_max_obj``: the largest objective any
  design above the cap reached in any sample (0 after the fix);
* how many rows given to the acquisition were above the cap (``n_capped_base``, ``n_capped_pend``: before pruning).

``gpbo7``'s family and ``saasbo7`` through ``bo7.Acq`` (cached at construction, ``cache_root=True``); ``bofn7`` through
``bofn7.NetAcq`` (read when the decision releases it, after the search's last evaluation); ``gpbo7_ei`` has no noisy
incumbent (its incumbent is the best observed utility, ``policies.al_obs_utility``, already 0 above the cap), so only
the counts are written. The record reads tensors that exist anyway, draws no random number, and any error in it is
written to the file, never raised, so the run's decisions are the ones it makes without the record. Aluminum only.
Everything is simulated."""
import json
import os

import numpy as np

CAP, TOL = 0.174, 1e-12          # policies.al_obs_utility's cap; bo7.AL_MBS_TOL (kept here so the record runs on the
_S = dict(day=None, want_acq=False, want_net=False, path=None, key=None)   # code from before the fix too)


def _capped(dom, X):
    from twin.opt import bo7
    X = np.asarray(X, float).reshape(-1, dom.d)
    return (X[:, :dom.E] * dom.hi) @ bo7.mbs_row(dom) > CAP + TOL


def _write(rec):
    with open(_S["path"], "a") as fh:
        fh.write(json.dumps(rec) + "\n")


def _incumbent(dom, Xb, bs, bo, cons):
    import torch
    n = int(bo.shape[-1])
    bo2 = bo.reshape(-1, n)
    bs2 = bs.reshape(-1, n, bs.shape[-1])
    feas = torch.ones_like(bo2, dtype=torch.bool)
    for c in cons or []:
        feas &= c(bs2) <= 0
    val = torch.where(feas, bo2, torch.full_like(bo2, -float("inf")))
    mx, am = val.max(-1)
    capped = torch.as_tensor(_capped(dom, Xb.detach().numpy()))
    pos = mx > 0
    win = pos & capped[am]
    out = dict(n_kept=n, n_capped_kept=int(capped.sum()), samples=int(len(mx)), share_pos=round(float(pos.double().mean()), 4),
               share_inc_capped=round(float(win.double().mean()), 4), e_inc=round(float(mx.clamp_min(0).mean()), 6),
               capped_max_obj=(round(float(bo2[:, capped].max()), 6) if bool(capped.any()) else None))
    if bool(pos.any()):
        vals, cnt = torch.unique(am[pos], return_counts=True)
        m = int(vals[int(cnt.argmax())])
        out.update(modal_capped=bool(capped[m]), modal_share=round(float(cnt.max()) / float(pos.sum()), 4))
        # the incumbent's value without the designs above the cap (what the fix leaves): its E[max] over the rest
        val_u = val.clone()
        val_u[:, capped] = -float("inf")
        mu = val_u.max(-1).values
        out["e_inc_uncapped_rows"] = round(float(torch.where(torch.isfinite(mu), mu, torch.zeros_like(mu))
                                                .clamp_min(0).mean()), 6)
    else:
        out.update(modal_capped=False, modal_share=None)
    return out


def install(out_dir, name):
    """Wrap ``bo7._BO7.propose``, ``bofn7.BOFN7.propose``, ``bo7.Acq.__init__`` and ``bofn7.NetAcq.release`` (see the
    module docstring)."""
    from twin.opt import bo7, bofn7
    _S["path"] = os.path.join(str(out_dir), f"{name}.inc.jsonl")
    if getattr(bo7, "_mbs_hook606", False):
        return
    p_bo7, p_net = bo7._BO7.propose, bofn7.BOFN7.propose
    a_init, n_rel = bo7.Acq.__init__, bofn7.NetAcq.release

    def propose_bo7(self, v, n):
        if not self.al:
            return p_bo7(self, v, n)
        _S.update(day=round(v["now_h"] / 24.0, 4), want_acq=True, key=self.key)
        try:
            return p_bo7(self, v, n)
        finally:
            _S["want_acq"] = False

    def propose_net(self, v, n):
        if not self.al:
            return p_net(self, v, n)
        _S.update(day=round(v["now_h"] / 24.0, 4), want_net=True, key=self.key)
        try:
            return p_net(self, v, n)
        finally:
            _S["want_net"] = False

    def acq_init(self, campaign, models, base, pending, made, cost, dom, *a, **kw):
        a_init(self, campaign, models, base, pending, made, cost, dom, *a, **kw)
        if not (_S["want_acq"] and cost is not None and campaign == "flaime_al"):
            return
        _S["want_acq"] = False
        try:
            rec = dict(day=_S["day"], via="Acq", incumbent=getattr(self, "incumbent", "noisy"),
                       score=bo7.SCORE in models, n_base=int(len(np.asarray(base).reshape(-1, dom.d))),
                       n_pend=int(len(np.asarray(pending).reshape(-1, dom.d))),
                       n_capped_base=int(_capped(dom, base).sum()) if len(np.asarray(base)) else 0,
                       n_capped_pend=int(_capped(dom, pending).sum()) if len(np.asarray(pending)) else 0,
                       mbs_zero=bool(getattr(self, "MBS_ZERO", False)))
            f = self.acqf
            if getattr(f, "baseline_obj", None) is not None:
                rec.update(_incumbent(dom, f.X_baseline, f.baseline_samples, f.baseline_obj, self.cons))
            _write(rec)
        except Exception as e:                                      # noqa: BLE001 (recorded, never raised)
            _write(dict(day=_S["day"], via="Acq", error=repr(e)[:300]))

    def net_release(self):
        if _S["want_net"] and getattr(self, "acqf", None) is not None:
            _S["want_net"] = False
            try:
                f, dom = self.acqf, self.dom
                rec = dict(day=_S["day"], via="NetAcq", n_base=int(self.n_base), n_pend=int(self.n_pend0),
                           n_base_kept=int(self.n_base_kept), n_pend_kept=int(self.n_pend))
                bo, bs = getattr(f, "baseline_obj", None), getattr(f, "baseline_samples", None)
                if bo is not None and bs is not None:
                    S, n = bo.shape[0], bo.shape[-1]
                    rec.update(_incumbent(dom, f.X_baseline, bs.reshape(S, -1, n, bs.shape[-1])[:, 0],
                                          bo.reshape(S, -1, n)[:, 0], self.cons))
                _write(rec)
            except Exception as e:                                  # noqa: BLE001
                _write(dict(day=_S["day"], via="NetAcq", error=repr(e)[:300]))
        return n_rel(self)

    bo7._BO7.propose = propose_bo7
    bofn7.BOFN7.propose = propose_net
    bo7.Acq.__init__ = acq_init
    bofn7.NetAcq.release = net_release
    bo7._mbs_hook606 = True
