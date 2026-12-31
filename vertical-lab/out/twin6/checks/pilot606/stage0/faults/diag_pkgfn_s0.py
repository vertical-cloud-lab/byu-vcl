"""Fault 1 (PR 606, 2026-12-31): why stage 0's ``pkgfn3_ga`` printed nothing after the start. A diagnostic, not a run.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/diag_pkgfn_s0.py LAB SEED DAYS CKPT OUT_DIR STOP_DAY [opt=value ...]

Carries the run on from a kept checkpoint (``CKPT``, e.g. the artifact's ``NAME.d120.ckpt.xz``; ``-`` for a fresh run)
through the job script (``pilot606.py``, the run's own arguments and stage 0's switches, ``fast=1``) to ``STOP_DAY``
(``DAYS``: the whole run, which then writes its row), and logs what the planner does with each lot: why
``Net3._cands_al`` skips it (the first rule that does), the print candidates it offers, and every action the engine
turns away with the engine's reason (``Net3.rejected``, which the planner leaves empty). The truth is not read.
Everything is simulated."""
import collections
import json
import runpy
import shutil
import sys
from pathlib import Path

LAB, SEED, DAYS, CKPT, OUT, STOP_DAY = sys.argv[1:7]
EXTRA = sys.argv[7:]
OUT = Path(OUT)
OUT.mkdir(parents=True, exist_ok=True)
NAME = next((x.split("=", 1)[1] for x in EXTRA if x.startswith("name=")), None) or (
    f"{LAB}_pkgfn3_ga_s{SEED}" + (f"_d{DAYS}" if DAYS != "365" else ""))
if CKPT != "-":
    shutil.copyfile(CKPT, OUT / f"{NAME}.ckpt.xz")
sys.path.insert(0, ".")
import twin                                               # noqa: E402,F401  (the pin, as the job script)
from twin.opt import net3                                 # noqa: E402

LOG = open(OUT / "diag.jsonl", "w")
STATS = collections.Counter()


def _rejected(self, a, why):
    STATS[("rejected", a.get("kind"), str(why)[:80])] += 1
    LOG.write(json.dumps(dict(ev="rejected", kind=a.get("kind"), why=str(why), lot=a.get("lot"),
                              acq=a.get("_acq_kind")), default=str) + "\n")


_orig_cands = net3.Net3._cands_al


def _cands_al(self, v, P, pi, best):
    skip = collections.Counter()
    for lid, L in v["lots"].items():
        if L.get("gas"):
            skip["gas"] += 1
        elif L["remaining_g"] < 30:
            skip["under 30 g"] += 1
        elif "print" in P.get(("lot", lid), set()):
            skip["print pending"] += 1
        else:
            bl = [B for B in v["builds"].values() if B["lot"] == lid]
            if bl and (any(self._sound_al(B) for B in bl) or len(bl) >= 3):
                skip["built: sound or 3 builds"] += 1
            elif self.sim_of(v, L["design"]) is None:
                skip["no open-CALPHAD result for its design"] += 1
            else:
                skip["offered"] += 1
    C = _orig_cands(self, v, P, pi, best)
    pr = [c for c in C if c.get("stage") == "print"]
    LOG.write(json.dumps(dict(ev="cands_al", day=round(v["now_h"] / 24.0, 3), lots=len(v["lots"]), skip=skip,
                              print_cands=len(pr), sims=len(v["sims"]),
                              sim_kinds=dict(collections.Counter(s["kind"] for s in v["sims"])),
                              planner_sim_kind=self.sim_kind,
                              lot_designs_simmed=sum(1 for L in v["lots"].values()
                                                     if any(s["design"] == L["design"] for s in v["sims"]))),
                         default=str) + "\n")
    LOG.flush()
    STATS[("cands", tuple(sorted(skip.items())))] += 1
    return C


net3.Net3.rejected = _rejected
net3.Net3._cands_al = _cands_al
sys.argv = ["pilot606.py", LAB, "pkgfn3_ga", SEED, DAYS, str(OUT), f"name={NAME}", "fast=1", "hours=4.5"] + \
    ([f"stop_h={float(STOP_DAY) * 24.0}"] if float(STOP_DAY) < float(DAYS) else []) + \
    [x for x in EXTRA if not x.startswith("name=")]
try:
    runpy.run_path("out/twin6/checks/pilot606/pilot606.py", run_name="__main__")
except SystemExit as e:
    print("job script exit", e.code)
LOG.close()
for k, n in sorted(STATS.items(), key=lambda kv: -kv[1])[:30]:
    print(n, k)
