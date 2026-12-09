"""Round 6f's switches off give round 6e's runs exactly (round 6's standard: a new switch, off, changes nothing).

    python out/twin6/checks/r6f/identity.py          # from vertical-lab; writes identity.json beside this file

Round 6c's short GP-check runs (``twin.gpcheck6``'s ``runs_r6c``: BOFN and pKGFN, each in its own pinned interpreter,
as the check runs them) on this tree, with round 6f's two switches, ``uncap`` and ``think``, left out of
``round6c.R6C`` (so ``r6c=True`` asks for exactly round 6e's switches), against the reference round 6e wrote on its
own engine (``out/twin6/checks/gpcheck_r6c.json``, as committed before round 6f re-writes it): each run's row, event
log and GP state must hash the same.

Everything is simulated.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
if str(VL) not in sys.path:
    sys.path.insert(0, str(VL))
OFF = ("uncap", "think")


def one(name: str) -> dict:
    from twin import round6c
    round6c.R6C = tuple(k for k in round6c.R6C if k not in OFF)
    from twin import gpcheck6 as G
    return G.run(name)


def main(argv) -> int:
    if len(argv) > 1 and argv[0] == "_one":
        print(json.dumps(one(argv[1])))
        return 0
    from twin import gpcheck6 as G
    ref_file = Path(argv[0]) if argv else G.REF_R6C
    ref = json.loads(Path(ref_file).read_text())["runs_r6c"]
    out = dict(what="round 6f's switches (uncap, think) off: round 6c's short GP-check runs against round 6e's "
                    "reference", reference=str(Path(ref_file).resolve().relative_to(VL)), runs={})
    ok = True
    for name in sorted(ref):
        p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "_one", name], cwd=VL, env=G._env(),
                           capture_output=True, text=True)
        lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
        if p.returncode != 0 or not lines:
            out["runs"][name] = dict(error=(p.stderr or p.stdout)[-1500:])
            ok = False
            continue
        r = json.loads(lines[-1])
        same = {k: r[k] == ref[name][k] for k in ("row", "log", "gp")}
        ok &= all(same.values())
        out["runs"][name] = dict(same=same, seconds=r.get("seconds"), n_results=r.get("n_results"),
                                 n_bookings=r.get("n_bookings"))
        print(name, same, r.get("seconds"), flush=True)
    out["ok"] = ok
    (HERE / "identity.json").write_text(json.dumps(out, indent=1) + "\n")
    print("identity:", "the same" if ok else "DIFFERENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
