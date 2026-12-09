"""Round 6f: a suggestion that takes the lab more than an hour (switch ``think``) is held, and a checkpoint keeps it.

    python out/twin6/checks/r6f/hold.py [--k 20000] [--stop-day 150]     # hold.json beside it

From ``vertical-lab/`` under round 6's pin (``TWIN_PIN=portable PYTHONHASHSEED=0``). When a policy's suggestion takes
the reference machine past the hour it was asked in (``Twin6.DT_H``), round 6f's loop holds its actions until the hour
it is ready, submits them then, and doesn't ask that policy again meanwhile; a run stopped while one is pending saves
it in its checkpoint (``_loop["thk"]``). The grid's runs get there only late, with GPs of thousands of rows, and no
test or pilot reaches it, so this check makes every suggestion slower: each child process patches ``think6.charge``
to charge ``K`` times the law's seconds. It then runs the GP check's short run of the conventional lab's BOFN with
round 6c's switches on (``gpcheck6.run('conventional_bofn3_r6c')``, 290 days), three times, each in a fresh
interpreter:

* ``full``: to its end, with its row, event log and GP state hashed as the GP check hashes them, and each time the
  policy is asked logged (the hour, and the hours it was charged);
* ``stop``: stopped at the first day boundary past ``--stop-day`` and saved;
* ``resume``: carried on from that save to the end, and hashed.

It checks that some suggestions were held (from the log); that no campaign was asked again before its held
suggestion was ready; that the save held a pending suggestion (the stop day is the first day boundary from
``--stop-day`` at which ``full``'s log has one pending); and that ``resume`` gives ``full``'s hashes. Nothing
in ``twin/`` changes. Everything is simulated.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
if str(VL) not in sys.path:
    sys.path.insert(0, str(VL))
RUN = "conventional_bofn3_r6c"


def _patch(k: float, log: list | None):
    from twin.opt import net3
    from twin.opt import think6
    orig = think6.charge

    def charge(led, what, s):
        orig(led, what, float(s) * k)
    think6.charge = charge
    if log is not None:
        prop = net3.Net3.propose

        def propose(self, v, n):
            led = getattr(self, "think", None)
            s0 = led["s"] if led is not None else 0.0
            out = prop(self, v, n)
            log.append((self.key, float(v["now_h"]), ((led["s"] - s0) / 3600.0) if led is not None else 0.0,
                        len(out or [])))
            return out
        net3.Net3.propose = propose


def child(what: str, k: float, ckpt: str, stop_day: float | None) -> dict:
    from twin import gpcheck6 as G
    log = [] if what == "full" else None
    _patch(k, log)
    t0 = time.time()
    if what == "full":
        out = G.run(RUN)
    elif what == "stop":
        out = G.run(RUN, ckpt=ckpt, stop_day=stop_day)
        from twin import ckpt6
        st = ckpt6.load(ckpt)
        thk = (st["tw"]._loop or {}).get("thk")
        out["pending"] = {c: (None if v is None else dict(ready_h=round(v[0], 4), acts=len(v[1])))
                          for c, v in (thk or {}).items()}
        out["stopped_g_h"] = st["tw"]._loop["g"]
    else:
        out = G.run(RUN, ckpt=ckpt)
    out["calls"] = log
    out["wall_s"] = round(time.time() - t0, 1)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=float, default=20000.0)  # at 3,000 none was still pending at a midnight,
                                                         # where a checkpoint is taken
    ap.add_argument("--stop-day", type=float, default=150.0)
    a = ap.parse_args(argv)
    env = dict(os.environ, TWIN_PIN=os.environ.get("TWIN_PIN", "portable"),
               PYTHONHASHSEED=os.environ.get("PYTHONHASHSEED", "0"), PYTHONPATH=str(VL))
    res = {}
    dt = 1.0                                             # Twin6.DT_H

    def go(what, stop_day):
        p = subprocess.run([sys.executable, __file__, "--child", what, str(a.k), ck, str(stop_day)],
                           capture_output=True, text=True, cwd=VL, env=env)
        line = [x for x in p.stdout.splitlines() if x.startswith("{")]
        if p.returncode or not line:
            print(p.stderr[-3000:], file=sys.stderr)
            raise SystemExit(1)
        res[what] = json.loads(line[-1])
        print(what, json.dumps({x: y for x, y in res[what].items() if x != "calls"})[:600], flush=True)

    with tempfile.TemporaryDirectory() as td:
        ck = str(Path(td) / "hold.ckpt.xz")
        go("full", a.stop_day)
        calls = res["full"]["calls"]
        # a day boundary with a suggestion pending: asked before it, ready at or after it (the loop checks the stop at
        # the top of an hour, before releasing what is ready in that hour)
        cand = sorted({math.ceil(g / 24.0) for _, g, s_h, _ in calls
                       if s_h >= dt - 1e-9 and g < 24.0 * math.ceil(g / 24.0) <= g + s_h})
        later = [d for d in cand if d >= a.stop_day]
        stop_day = float(later[0] if later else (cand[-1] if cand else a.stop_day))
        go("stop", stop_day)
        go("resume", stop_day)
    full, stop, resume = res["full"], res["stop"], res["resume"]
    held, early = 0, []
    by = {}
    for key, g, s_h, n in calls:
        by.setdefault(key, []).append((g, s_h, n))
    for key, cs in by.items():
        for (g, s_h, n), nxt in zip(cs, cs[1:] + [None]):
            if s_h >= dt - 1e-9:                         # held: ready in a later hour than it was asked in
                held += 1
                if nxt is not None and nxt[0] < g + s_h - 1e-9:
                    early.append(dict(campaign=key, asked_h=g, ready_h=round(g + s_h, 4), next_asked_h=nxt[0]))
    pend = {c: v for c, v in (stop.get("pending") or {}).items() if v is not None}
    same = {x: full[x] == resume.get(x) for x in ("row", "log", "gp")}
    ok = held > 0 and not early and bool(pend) and all(same.values())
    rec = dict(what=__doc__.strip().splitlines()[0], k=a.k, run=RUN, days=full.get("days"),
               calls=len(calls), calls_charged=sum(1 for c in calls if c[2] > 0), calls_held=held,
               longest_h=round(max((c[2] for c in calls), default=0.0), 3),
               asked_before_ready=early, stop_days_with_one_pending=cand,
               stopped_at_day=round(stop["stopped_g_h"] / 24.0, 3), pending=pend,
               resume_same=same, n_results=dict(full=full.get("n_results"), resume=resume.get("n_results")),
               wall_s={x: res[x]["wall_s"] for x in res}, ok=ok, cpu=_cpu())
    (HERE / "hold.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({x: y for x, y in rec.items() if x != "asked_before_ready"}))
    return 0 if ok else 1


def _cpu() -> str:
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return "?"


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--child":
        _, _, what, k, ck, sd = sys.argv
        print(json.dumps(child(what, float(k), ck, float(sd))))
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
