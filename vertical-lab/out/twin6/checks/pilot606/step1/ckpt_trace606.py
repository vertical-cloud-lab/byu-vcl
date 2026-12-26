"""PR 606, step 1: a stopped run's trace, read from its checkpoint (``pilot606.py`` writes the trace only when a run
finishes; a run stopped at its hours saves the twin to ``NAME.ckpt.xz``). Writes ``NAME.ckpt_trace.json.xz`` beside
the checkpoint and prints the aluminum reprints (built on a lot printed before, and tested; issue 605's
``paired605.reprints``) and new alloys tested so far. Reads only; the checkpoint is left as it is. Simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/step1/ckpt_trace606.py out/twin6/checks/pilot606/measure/vertical_bofn7_s0/vertical_bofn7_s0.ckpt.xz
"""
import json
import lzma
import sys
from pathlib import Path

import torch

torch.set_num_threads(1)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "acqopt591" / "round8"))
sys.path.insert(0, str(HERE.parents[1] / "bofn605"))
sys.path.insert(0, ".")
from twin import ckpt6                                   # noqa: E402
from twin.opt import arms606, bofn7, calphad7            # noqa: E402,F401  (classes the checkpoint refers to)
import paired605 as P605                                 # noqa: E402
import trace8                                            # noqa: E402


def main(path):
    path = Path(path)
    st = ckpt6.load(path)
    tw = st["tw"]
    camps = {k: trace8.trace_campaign(c) for k, c in tw.campaigns.items()}
    name = path.name[:-len(".ckpt.xz")]
    out = path.with_name(f"{name}.ckpt_trace.json.xz")
    with lzma.open(out, "wt") as fh:
        json.dump(dict(run_id=st.get("run_id"), days=st.get("days"), campaigns=camps), fh, default=str)
    rp = {k: P605.reprints(c) for k, c in camps.items()}
    tested = {k: sum(1 for x in c["designs"] if x.get("tests") and not x.get("ref")) for k, c in camps.items()}
    rec = dict(name=name, reprints=rp, designs_with_tests=tested)
    path.with_name(f"{name}.ckpt_reprints.json").write_text(json.dumps(rec, indent=1, default=float))
    print(json.dumps(rec, default=float))


if __name__ == "__main__":
    main(sys.argv[1])
