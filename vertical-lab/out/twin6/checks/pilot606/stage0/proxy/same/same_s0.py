"""Decision 10 (PR 606, 2026-12-31): compare the same short runs at ac32eba and at this commit (``same_s0.sh``): every
design's record in the trace (lots, runs, builds, tests and the truth beside them), the recommendations and the row's
campaign results (the recommendation file's ``cpu_run_s``, the run's own CPU seconds, aside). Prints one line a run and
writes ``same_s0.json``; exits 1 if anything else differs. Everything is simulated."""
import json
import lzma
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = {}
for d in sorted(Path("/tmp/s0same/ac32eba").iterdir()):
    name = d.name
    a, b = Path("/tmp/s0same/ac32eba") / name, Path("/tmp/s0same/head") / name
    r = {}
    ta = json.load(lzma.open(a / f"{name}.trace.json.xz"))
    tb = json.load(lzma.open(b / f"{name}.trace.json.xz"))
    r["trace_campaigns_equal"] = ta["campaigns"] == tb["campaigns"]
    r["n_designs"] = {k: len(v["designs"]) for k, v in ta["campaigns"].items()}
    ra_, rb_ = json.load(open(a / f"{name}.rec.json")), json.load(open(b / f"{name}.rec.json"))
    r["rec_differs_in"] = sorted(k for k in set(ra_) | set(rb_) if ra_.get(k) != rb_.get(k))
    r["rec_equal"] = r["rec_differs_in"] in ([], ["cpu_run_s"])      # the run's own CPU seconds aside
    ra, rb = pickle.load(lzma.open(a / f"{name}.row.pkl.xz")), pickle.load(lzma.open(b / f"{name}.row.pkl.xz"))
    r["row_campaigns_equal"] = ra["campaigns"] == rb["campaigns"]
    out[name] = r
    print(name, r, flush=True)
(HERE / "same_s0.json").write_text(json.dumps(out, indent=1))
sys.exit(0 if all(v["trace_campaigns_equal"] and v["rec_equal"] and v["row_campaigns_equal"] for v in out.values())
         else 1)
