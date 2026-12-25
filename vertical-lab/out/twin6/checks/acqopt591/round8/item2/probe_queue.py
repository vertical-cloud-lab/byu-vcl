"""Probe (read-only): the queue rule on copper's large deposit in the automated lab, seed 0, at the in-house MX-Lab's
online date, with a Mines X2 booking (and its floor redo 52 days later) like gpbo7 seed 0's 4th Mines deposit."""
import sys, time
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
t0 = time.process_time()
from twin import bench2 as B2, bench6 as B6, campaign as C, repro as R, round6 as R6, round6b as R6B, round6c as R6C
from twin import round5 as R5
H = 24.0
cfg = B6._cfg("vertical", "parallel", "random_uniform", "generous", 0, r6c=True)
R.seed_globals(0)
specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], 0, 1.0, stock="generous") for k in ("flaime_al", "onr_cu")}
tw = R6C.Twin6c(specs, B6.make_policies("random_uniform", 0), plan=cfg["plan"], seed=0, horizon_days=365,
                opts=cfg["opts"], pol_names=B6.pol_names("random_uniform"))
print("built in", round(time.process_time() - t0, 1), "s cpu", type(tw).__name__)
c = tw.campaigns["onr_cu"]
F = c.fac
print("camp class", type(c).__mro__[:4])
t_on = F.res["utah_mxlab@vcl"].online_h
print("mxlab@vcl online_h", t_on, "d", t_on / H, "cell_h", F.cell_h / H, "robots_on", F.robots_on(t_on))
print("cands mines_x2", F.cands("mines_x2", t_on), "per_period", F.res["mines_x2"].st.per_period, "ship", F.ship.get("mines_x2"))
print("d4", c.d4)
a = dict(kind="large_ded", lot=1, params={})
# the Mines era: a large deposit admitted ~20 days before the in-house MX-Lab, routed as round 5 routes it
t_m = t_on - 20 * H
print("gate before (mines era):", c.gate(dict(a)) if (setattr(c, "now_h", t_m) or True) else None)
ok0 = c.gate_ok(dict(a), t_m)
print("gate_ok at t_m", ok0, "_gate_kind", c._gate_kind)
steps = R5.CU_STEPS["large_mines"][0] + R5.CU_STEPS["large_mines"][1]
tr, usd = c._route(R5.CU_STEPS["large_mines"][0], t_m, "blown_large", tag=dict(design=1, node="ded_large", lot=1))
c._side(list(R5.CU_STEPS["large_mines"][1]), tr, "blown_large", dict(design=1, node="ded_large", lot=1))
print("routed; Mines starts", [round(s / H, 2) for s in F.res["mines_x2"].period_starts], "kind_st keys", list(c._kind_st))
print({r: (sorted(s), h) for r, (s, h) in c._kind_st["large_ded"].items()})
# the floor redo: the same session booked again a period later
s0 = F.res["mines_x2"].period_starts[-1]
s1, d1, i1 = F.res["mines_x2"].find(s0 + 1.0, 5.0, "onr_cu")
F.res["mines_x2"].commit(s1, d1, i1, "onr_cu", "blown_large")
print("redo at", round(s1 / H, 2))
for dd in (1, 10, 20, 30, 40, 50):
    now = t_on + dd * H
    c._qcache = (None, None, None)
    nq = dict(c.queue_refused)
    base = R5.Campaign5.gate_ok(c, dict(a), now)
    ok = c.gate_ok(dict(a), now)
    jw = {k: round(R6B._joint_wait(F, k, now, R6B._probe_h(F.res[k], 5.0 if k == "mines_x2" else 8.0), "onr_cu") / H, 1)
          for k in ("mines_x2", "utah_mxlab@vcl")}
    print(f"day {now / H:6.1f}: base gate {base}  gate_ok {ok}  queue refused +{c.queue_refused.get('large_ded', 0) - nq.get('large_ded', 0)}  joint wait d {jw}  gate {c.gate(dict(a))[1]}")
print("cpu", round(time.process_time() - t0, 1))
