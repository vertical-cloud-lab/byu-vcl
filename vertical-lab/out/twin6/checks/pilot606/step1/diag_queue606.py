"""PR 606, step 1, a diagnostic: why the conventional lab's printer stood idle in days 86-176 of ``bofn7``'s seed-0
run while designs waited (``step1_606.md``). Runs ``run606.py`` with the same arguments (deterministic: the same run
up to ``DAYS``) and records, without drawing any random number, every action the round 6b queue rule turned away
(``Campaign6b.gate_ok``, switch ``queue``): its kind, the queue key it was filed under (round 8's ``a7.routes``: the
kind and its gating role), and the first role whose stations were all booked more than ``QUEUE['max_d']`` days ahead,
with that wait. Writes ``NAME.queue.json`` beside the run's files. Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/step1/diag_queue606.py LAB POLICY SEED DAYS OUT_DIR
"""
import json
import runpy
import sys
from pathlib import Path

sys.path.insert(0, ".")
from twin import round6b as R6B                          # noqa: E402

LAB, POLICY, SEED, DAYS, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5])
LOG = {}
_old = R6B.Campaign6b.gate_ok


def gate_ok(self, a, now_h):
    q0 = dict(getattr(self, "queue_refused", {}))
    ok = _old(self, a, now_h)
    if not ok and getattr(self, "queue_refused", {}) != q0:
        qk = self._gate_kind
        lim, F = R6B.QUEUE["max_d"] * R6B.H, self.fac
        why = None
        for role, (sts, h) in sorted(self._kind_st.get(qk, {}).items()):
            ks = [k for k in F.cands(role, now_h) if k in F.res] or sorted(k for k in sts if k in F.res)
            if not ks:
                continue
            waits = {k: R6B._joint_wait(F, k, now_h, R6B._probe_h(F.res[k], h), self.key) for k in ks}
            if not any(w <= lim for w in waits.values()):
                why = (role, round(min(waits.values()) / 24.0, 1), sorted(ks))
                break
        day = int(now_h // 24)
        rec = LOG.setdefault(self.key, {}).setdefault(str(qk), {})
        k = f"{why[0]} (stations {','.join(why[2])})" if why else "?"
        e = rec.setdefault(k, dict(n=0, days=set(), wait_d=[]))
        e["n"] += 1
        e["days"].add(day)
        if why:
            e["wait_d"].append(why[1])
    return ok


R6B.Campaign6b.gate_ok = gate_ok
sys.argv = ["run606.py", LAB, POLICY, str(SEED), str(DAYS), str(OUT)]
try:
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "run606.py"), run_name="__main__")
finally:
    out = {camp: {qk: {r: dict(n=e["n"], first_day=min(e["days"]), last_day=max(e["days"]), n_days=len(e["days"]),
                             wait_d_median=(sorted(e["wait_d"])[len(e["wait_d"]) // 2] if e["wait_d"] else None),
                             wait_d_max=max(e["wait_d"]) if e["wait_d"] else None)
                       for r, e in rs.items()} for qk, rs in qks.items()} for camp, qks in LOG.items()}
    name = f"{LAB}_{POLICY}_s{SEED}"
    (OUT / f"{name}.queue.json").write_text(json.dumps(out, indent=1))
    print("queue refusals:", json.dumps(out, indent=1)[:3000])
