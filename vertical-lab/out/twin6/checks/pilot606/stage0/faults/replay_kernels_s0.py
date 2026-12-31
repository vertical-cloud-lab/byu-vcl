"""Fault 4 (PR 606, 2026-12-31): how far part 2's stated posterior mean moves when only the CPU's kernels change.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/replay_kernels_s0.py OUT.json      # in one environment

``test_noisefix606.test_part2_rule_reproduces_the_replays_picks`` failed on stage 0's hosted test job (an AMD EPYC
9V74) for two of its five cases: the pick matched, the stated posterior mean differed from the replay's by 6.5e-4 and
1.4e-3, against a tolerance of 1e-4. This prints, for the same five cases, the rule's pick, its stated mean and its
feasibility in whatever environment it runs in; ``faults_s0.md`` runs it under several kernel settings on one machine
(torch's vector kernels, numpy's and OpenBLAS's), so that any difference is the kernels' round-off and nothing else.
Everything is simulated."""
import json
import os
import platform
import sys
from pathlib import Path

sys.path.insert(0, ".")
import twin                                               # noqa: E402,F401
from twin import confirm606 as CF                         # noqa: E402
from twin.tests import test_noisefix606 as T              # noqa: E402

CASES = [("conventional_gpbo7_s0", 365), ("conventional_bofn7_s2", 240), ("vertical_gpbo7_score_s1", 300),
         ("vertical_random_filtered_s3", 180), ("vertical_bofn7_s5", 365)]
out = dict(env={k: os.environ.get(k) for k in ("ATEN_CPU_CAPABILITY", "OPENBLAS_CORETYPE", "NPY_DISABLE_CPU_FEATURES",
                                               "MKL_ENABLE_INSTRUCTIONS", "MKL_CBWR", "TWIN_PIN")},
           cpu=next((x.split(":", 1)[1].strip() for x in open("/proc/cpuinfo") if x.startswith("model name")), "?"),
           machine=platform.machine(), cases={})
for name, day in CASES:
    f = T.PILOT / "noise" / "replay" / f"{name}.jsonl"
    rec = {int(round(json.loads(x)["day"])): json.loads(x) for x in f.read_text().splitlines() if x.strip()}[day]
    want = rec["recs"]["V23|obs"]
    v = T._trace_view(name, day)
    sc, info = CF.rank("flaime_al", v, seed=int(name.rsplit("_s", 1)[1]), rule="part2")
    best = max(sc, key=lambda d: (sc[d]["mean"], -d))
    out["cases"][f"{name}-{day}"] = dict(pick=int(best), want_pick=int(want["design"]), mean=float(sc[best]["mean"]),
                                         want_mean=float(want["mean"]), p_feas=float(sc[best]["p_feas"]),
                                         want_p_feas=float(want["p_feas"]))
    print(name, day, out["cases"][f"{name}-{day}"], flush=True)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
