"""PR 606, step 1, a second diagnostic (the round 6b queue rule refused nothing, ``diag_queue606.py``): every print
the admission rule turned away and every print it admitted, in the conventional lab's ``bofn7`` seed-0 run. Runs
``run606.py`` with the same arguments up to ``DAYS`` and records, drawing no random number:

* for each print turned away by round 5's admission rule (``Campaign5.gate_ok``): the day, and for each candidate
  station of the gating role its queue wait and, for a station reached by shipping, the start of its next slot after
  shipping against the window the rule allows;
* for each print admitted (``submit3`` returning ``ok``): the day it was admitted and the hour its route ends
  (``_t_route``), i.e. how far ahead the lab booked it.

Writes ``NAME.gate.json``. Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/step1/diag_gate606.py LAB POLICY SEED DAYS OUT_DIR
"""
import json
import runpy
import sys
from pathlib import Path

sys.path.insert(0, ".")
from twin import round4 as R4                            # noqa: E402
from twin import round5 as R5                            # noqa: E402
from twin import round6 as R6                            # noqa: E402

LAB, POLICY, SEED, DAYS, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5])
REF, ADM = [], []
_old_gate = R5.Campaign5.gate_ok
_old_submit = R6.Campaign6.submit3


def gate_ok(self, a, now_h):
    ok = _old_gate(self, a, now_h)
    if not ok and self.key == "flaime_al" and a.get("kind") == "print":
        g = self.gate(a)
        det = []
        if g is not None:
            pre, role, h = g
            F = self.fac
            for k in F.cands(role, now_h, self.GATE_W):
                R = F.res[k]
                hh = h * R.factor()
                qw = F.queue_wait(k, now_h, hh, self.key)
                e = dict(station=k, queue_wait_h=round(qw, 1))
                if k in F.ship:
                    s, _, _ = R.find(now_h + F.ship[k][0], hh, self.key)
                    e.update(ship_h=F.ship[k][0], window_h=F.ship[k][1] + self.GATE_W, slot_in_h=round(s - now_h, 1))
                det.append(e)
            REF.append(dict(day=round(now_h / 24.0, 2), role=role, pre=[p[0] for p in pre], cands=det))
        else:
            REF.append(dict(day=round(now_h / 24.0, 2), role=None))
    return ok


def submit3(self, a, now_h):
    st = _old_submit(self, a, now_h)
    if st == "ok" and self.key == "flaime_al" and a.get("kind") == "print":
        t = getattr(self, "_t_route", None)
        ADM.append(dict(day=round(now_h / 24.0, 2), ends_day=round(t / 24.0, 2) if t else None,
                        reprint=bool(a.get("_reuse")), lot=a.get("lot")))
    return st


R5.Campaign5.gate_ok = gate_ok
R6.Campaign6.submit3 = submit3
sys.argv = ["run606.py", LAB, POLICY, str(SEED), str(DAYS), str(OUT)]
try:
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "run606.py"), run_name="__main__")
finally:
    by_day = {}
    for r in REF:
        d = int(r["day"])
        by_day[d] = by_day.get(d, 0) + 1
    name = f"{LAB}_{POLICY}_s{SEED}"
    (OUT / f"{name}.gate.json").write_text(json.dumps(dict(refused=REF, admitted=ADM, refused_by_day=by_day), indent=1))
    print("prints refused:", len(REF), "admitted:", len(ADM))
    for r in REF[:: max(len(REF) // 40, 1)]:
        print(json.dumps(r))
    for a in ADM:
        print("admitted", json.dumps(a))
