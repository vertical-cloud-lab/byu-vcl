"""One row of a paired campaign with every design traced (issue 591, round 7, step 1).

    cd vertical-lab
    python out/twin6/checks/acqopt591/round7/trace_row.py LAB POLICY SEED DAYS OUT_PREFIX [--r6g] [opt=value ...]

Runs ``bench6.simulate`` as ``paired/run_row.py`` does (round 6c, generous stock), then walks the engine's own records
at the end of the run (``Campaign.designs``, ``lots``, ``builds``, ``tests``, ``pending``, the lot and part truth) and
writes, per design, what happened to it: each atomizer run (failed or not, the physics' failure chance, round 6b's
cause and the lab's reading of it), the powder made, each build's part at the bars' settings (measured and true
porosity and cracks, the pore types, the hetero scatter multiplier), the test, the planner's measured utility and the
true one. ``OUT_PREFIX.row.pkl.xz`` is the row, ``OUT_PREFIX.trace.json.xz`` the trace. ``failures.py`` classifies the
trace. Extra ``key=value`` arguments go into the run's options (``bench6._cfg``). Everything is simulated.
"""
import json
import lzma
import math
import os
import pickle
import sys
import time

a = [x for x in sys.argv[1:] if not x.startswith("--") and "=" not in x]
kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x and not x.startswith("--"))
lab, policy, seed, days, prefix = a[0], a[1], int(a[2]), int(a[3]), a[4]
os.environ["TWIN6_DAYS"] = str(days)                    # read when bench6 is imported
import torch                                            # noqa: E402

torch.set_num_threads(1)
sys.path.insert(0, ".")
from twin import bench6 as B6                          # noqa: E402
from twin import spaces as SP                          # noqa: E402


def _f(x, nd=6):
    try:
        x = float(x)
    except Exception:
        return None
    return None if not math.isfinite(x) else round(x, nd)


def _design_of(c, f, ident):
    if f == "design":
        return ident
    rec = {"lot": c.lots, "into": c.lots, "build": c.builds, "deposit": c.deposits}.get(f, {}).get(ident)
    return rec.get("design") if rec else None


def trace_campaign(c):
    pol = c.policy
    al = c.key == "flaime_al"
    pend = {}
    for p in c.pending.values():
        k = p.get("key")
        did = _design_of(c, k[0], k[1]) if k else None
        pend.setdefault(did, []).append(str(p.get("kind")))
    todo = {}
    for act in list(getattr(pol, "todo", [])):
        for f in ("into", "lot", "build", "deposit"):
            if act.get(f) is not None:
                todo.setdefault(_design_of(c, f, act[f]), []).append(str(act.get("kind")))
                break
    obs = {}
    try:
        from twin.opt.policies2 import Base2
        v = c.view(c.horizon_h)
        for d, u in Base2.observed(pol, v):
            obs.setdefault(d, []).append(float(u))
    except Exception as e:                                # noqa: BLE001
        obs = {"error": str(e)}
    true_u = {}
    for d in c.demonstrated:
        true_u.setdefault(d["design"], []).append(dict(u=_f(d["u"]), t_d=_f(d["t_h"] / 24, 3),
                                                       feasible=d.get("feasible"),
                                                       rel_density=_f(d.get("rel_density")),
                                                       crack_free=d.get("crack_free")))
    atom = [v_.name for v_ in SP.ATOMIZER]
    out = []
    for did, D in c.designs.items():
        des = D["design"]
        rec = dict(id=did, design={k: _f(x, 4) for k, x in des.items()}, pending=pend.get(did, []),
                   todo=todo.get(did, []), obs=obs.get(did, []) if isinstance(obs, dict) else [],
                   true=true_u.get(did, []))
        lots = []
        for lid, L in c.lots.items():
            if L["design"] != did:
                continue
            m = L["measured"]
            lt = c._lot_truth.get(lid, {})
            runs = []
            for r in lt.get("runs", []):
                runs.append(dict(failed=bool(r.get("failed")), p_fail=_f(r.get("p_fail")), cause=r.get("cause"),
                                 diag=r.get("diag"), usable=_f(r.get("usable_frac")),
                                 usable_mean=_f(r.get("usable_frac_mean")), cut=_f(r.get("cut_frac")),
                                 d50=_f(r.get("d50_um"), 2), sh_true=_f(r.get("true_superheat_K"), 2),
                                 T_melt=_f(r.get("T_melt_C"), 2), undissolved={k: _f(x) for k, x in
                                                                              (r.get("undissolved") or {}).items()}))
            lots.append(dict(id=lid, t_d=_f(L.get("t", 0) / 24, 3), proc={k: _f(x, 4) for k, x in (L.get("proc") or {}).items()},
                             runs_n=m.get("runs"), failed_runs=m.get("failed_runs"), cut_g=_f(m.get("cut_g"), 2),
                             remaining_g=_f(L.get("remaining_g"), 2), abandoned=m.get("abandoned"),
                             redos=m.get("redos"), oxygen_true=_f(lt.get("oxygen_ppm"), 1),
                             sat_true=_f(lt.get("satellite_frac")), runs=runs, printed=bool(L.get("_printed")),
                             stage=L.get("_stage"), into=None))
        rec["lots"] = lots
        builds = []
        if al:
            for bid, B in c.builds.items():
                if B["design"] != did:
                    continue
                pt = c._part_truth.get(bid, {})
                i = int(B.get("bars_at", 0))
                parts = pt.get("parts", [])
                P = parts[i] if i < len(parts) else {}
                M = B["measured"][i] if i < len(B["measured"]) else {}
                nz = P.get("_n6b") or {}
                mp = P.get("melt_pool") or {}
                builds.append(dict(id=bid, lot=B.get("lot"), t_d=_f(B.get("t", 0) / 24, 3), bars_at=i,
                                   params={k: _f(x, 4) for k, x in (M.get("params") or {}).items()},
                                   meas_density=_f(M.get("rel_density")), meas_arch=_f(M.get("rel_density_archimedes")),
                                   meas_sem=_f(M.get("rel_density_sem")), meas_crack=_f(M.get("crack_density")),
                                   true_porosity=_f(P.get("porosity")), true_crack=_f(P.get("crack_density")),
                                   pores={k: _f(x) for k, x in (P.get("pores") or {}).items()},
                                   lof=_f(mp.get("lof")), kh=_f(mp.get("kh")), Ev=_f(mp.get("Ev"), 2),
                                   edge=_f(P.get("_edge6c")), edge_mult=_f(nz.get("edge_mult")),
                                   nz_por=_f(nz.get("por")), nz_crack=_f(nz.get("crack")),
                                   skip=bool(B.get("skip")), tested=bool(B.get("tested")),
                                   all_meas=[[_f(mm.get("rel_density")), _f(mm.get("crack_density"))]
                                             for mm in B["measured"]],
                                   all_true=[[_f(pp.get("porosity")), _f(pp.get("crack_density"))] for pp in parts]))
        else:
            for dpid, Dp in c.deposits.items():
                if Dp["design"] != did:
                    continue
                pt = c._part_truth.get(dpid, {})
                parts = pt.get("parts", [])
                builds.append(dict(id=dpid, lot=Dp.get("lot"), mode=Dp.get("mode"), t_d=_f(Dp.get("t", 0) / 24, 3),
                                   meas=[[_f(mm.get("rel_density")), _f(mm.get("crack_density"))]
                                         for mm in Dp["measured"]],
                                   true=[[_f(pp.get("porosity")), _f(pp.get("crack_density")),
                                          _f(pp.get("_edge6c"))] for pp in parts],
                                   params=[{k: _f(x, 4) for k, x in (mm.get("params") or {}).items()}
                                           for mm in Dp["measured"]],
                                   tensile=isinstance(Dp.get("tensile"), dict),
                                   immersion=isinstance(Dp.get("immersion"), dict)))
        rec["builds"] = builds
        rec["tests"] = [dict(t_d=_f(t["t"] / 24, 3), ys=_f(t["measured"].get("ys_MPa"), 2),
                             el=_f(t["measured"].get("el_pct"), 3)) for t in c.tests if t["design"] == did]
        try:
            rec["TL_believed"] = _f(c.believed_liquidus(did), 2)
            rec["TL_true"] = _f(c.truth.thermo(D["composition"])["T_liquidus_C"], 2)
        except Exception:                                 # noqa: BLE001
            pass
        out.append(rec)
    return dict(designs=out, n_designs=len(out), horizon_h=c.horizon_h, atom=atom,
                proc=[v_.name for v_ in c.space.process], counts=getattr(pol, "counts", None))


cfg = B6._cfg(lab, "parallel" if lab == "vertical" else "external", policy, "generous", seed, r6c=True,
              **({"r6g": True} if "--r6g" in sys.argv else {}), **kv)
t0, c0 = time.time(), time.process_time()
out, tw = B6.simulate(cfg)
print(B6.run_id(cfg), round(time.time() - t0, 1), "s", flush=True)
for k, c in out["campaigns"].items():
    print(k, "best_new", c["best_new"], "tested", c["n_new_alloys"], "counts", json.dumps(c["policy_counts"],
                                                                                          default=str), flush=True)
with lzma.open(prefix + ".row.pkl.xz", "wb") as fh:
    pickle.dump(out, fh)
tr = dict(cfg=cfg, run_id=B6.run_id(cfg), wall_s=round(time.time() - t0, 1), cpu_s=round(time.process_time() - c0, 1),
          campaigns={k: trace_campaign(c) for k, c in tw.campaigns.items()})
with lzma.open(prefix + ".trace.json.xz", "wt") as fh:
    json.dump(tr, fh, default=str)
print("trace written", prefix, flush=True)
