"""PR 606, step 1, a fourth diagnostic. In the conventional lab, ``bofn7`` seed 0 printed at days 73, 80 and 86, then
not until days 107 and 136, while round 8's ``gpbo7`` on the same engine and seed printed every 3-8 days. Round 5's
admission rule turned prints away only on a few of those days (``diag_gate606.py``), and on days 99-120 no print reached
it at all. This records every action the aluminum campaign submits, with the engine's answer (``submit3``'s status:
``ok``, ``capacity``, ``plan`` and so on), and every action the planner proposes, by kind, so that a print never
proposed shows apart from one proposed and refused before the admission rule. Draws no random number.

Writes ``NAME.sub.json``. Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/step1/diag_sub606.py LAB POLICY SEED DAYS OUT_DIR
"""
import collections
import json
import os
import runpy
import sys
from pathlib import Path

sys.path.insert(0, ".")
from twin.opt import policies3 as P3                     # noqa: E402
from twin import round6 as R6                            # noqa: E402

LAB, POLICY, SEED, DAYS, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5])
SUB = collections.Counter()      # (day, kind, status) -> n
PROP = collections.Counter()     # (day, kind) -> n
EMPTY = collections.Counter()    # day -> propose calls returning nothing
CALLS = collections.Counter()    # day -> propose calls
_old_submit = R6.Campaign6.submit3


def submit3(self, a, now_h):
    st = _old_submit(self, a, now_h)
    if self.key == "flaime_al":
        k = a.get("kind", "?") + ("+reuse" if a.get("_reuse") else "")
        SUB[(int(now_h // 24), k, str(st))] += 1
    return st


R6.Campaign6.submit3 = submit3
if os.environ.get("DIAG_DEFER_SIMS") == "1":           # bofn7's switch from this PR (twin/opt/bofn7.py, DEFER_SIMS)
    from twin.opt import bofn7 as BF                     # noqa: E402
    BF.BOFN7.DEFER_SIMS = True
_old_init = P3.GPBO3.__init__


def _wrap_propose(pol):
    f = pol.propose

    def propose(v, n):
        acts = f(v, n)
        if getattr(pol, "key", None) == "flaime_al" or "flaime" in str(getattr(pol, "key", "")):
            d = int(v["now_h"] // 24)
            CALLS[d] += 1
            if not acts:
                EMPTY[d] += 1
            for a in acts:
                PROP[(d, a.get("kind", "?") + ("+reuse" if a.get("_reuse") else ""))] += 1
        return acts

    pol.propose = propose


def init(self, *aa, **kw):
    _old_init(self, *aa, **kw)
    _wrap_propose(self)


P3.GPBO3.__init__ = init
sys.argv = ["run606.py", LAB, POLICY, str(SEED), str(DAYS), str(OUT)]
try:
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "run606.py"), run_name="__main__")
finally:
    name = f"{LAB}_{POLICY}_s{SEED}"
    days = sorted({k[0] for k in SUB} | {k[0] for k in PROP} | set(CALLS))
    out = []
    for d in days:
        out.append(dict(day=d, calls=CALLS[d], empty=EMPTY[d],
                        proposed={k[1]: n for k, n in PROP.items() if k[0] == d},
                        submitted={f"{k[1]}:{k[2]}": n for k, n in SUB.items() if k[0] == d}))
    (OUT / f"{name}.sub.json").write_text(json.dumps(out, indent=1))
    for r in out:
        print(json.dumps(r))
