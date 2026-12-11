"""Round 6g's switch off gives round 6f's runs exactly (round 6's standard: a new switch, off, changes nothing).

    python out/twin6/checks/r6g/identity.py [--on] [REFERENCE]   # from vertical-lab; identity.json (identity_on.json)

Round 6c's short GP-check runs (``twin.gpcheck6``'s ``runs_r6c``: the conventional lab's BOFN and pKGFN and the
automated lab's BOFN, each in its own pinned interpreter, as the check runs them) on this tree, with round 6g's switch
``bound`` left out of ``round6c.R6C`` (so ``r6c=True`` asks for exactly round 6f's switches), against the reference
round 6f wrote on its own engine (``out/twin6/checks/gpcheck_r6c.json`` as committed in dfe40ab, before round 6g
re-writes it): each run's row, event log and GP state must hash the same.

``--on`` runs them with ``bound`` on instead, at the grid's threshold (``round6c.BOUND_H``), with the two things the
switch adds to a row, its name among the switches on (``r6.r6c.switches.bound``) and its report
(``r6.r6c.r6f.campaigns.<campaign>.bound``: the threshold, each GP's bound and rows, and its switches), left out of the
row (the report kept aside): none of these runs reaches the threshold (its bounds are 1,650-2,400 rows; each GP's
rows at the end are recorded, and a switch fails the check), so the row, the event log and the GP state must all be
round 6f's, which shows that the re-written reference (``gpcheck_r6c.json``, whose rows carry both) differs from round
6f's in those two alone.

Everything is simulated.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
if str(VL) not in sys.path:
    sys.path.insert(0, str(VL))
OFF = ("bound",)
BASE = "dfe40ab"                                   # round 6f's head, which round 6g started from


def one(name: str, on: bool) -> dict:
    from twin import round6c
    seen = {}
    if not on:
        round6c.R6C = tuple(k for k in round6c.R6C if k not in OFF)
    else:                                          # the switch's name and report left out of the row (the report
        f6, f6c = round6c.report6f, round6c.report6c   # kept aside)

        def report6f(tw, _f=f6):
            out = _f(tw)
            for k, v in out.get("campaigns", {}).items():
                b = v.pop("bound", None) or {}
                seen[k] = dict(rows_all=b.get("rows_all"), rows_max=b.get("rows_max"), switched=b.get("switched"))
            return out

        def report6c(tw, _f=f6c):
            out = _f(tw)
            out["switches"] = {k: v for k, v in out["switches"].items() if k != "bound"}
            return out
        round6c.report6f, round6c.report6c = report6f, report6c
    from twin import gpcheck6 as G
    r = G.run(name)
    if on:
        r["bound"] = seen
    return r


def main(argv) -> int:
    if len(argv) > 2 and argv[0] == "_one":
        print(json.dumps(one(argv[1], argv[2] == "on")))
        return 0
    on = "--on" in argv
    argv = [a for a in argv if a != "--on"]
    from twin import gpcheck6 as G
    if argv:
        raw = Path(argv[0]).read_bytes()
    else:                                          # round 6f's, as committed before round 6g re-wrote it
        raw = subprocess.run(["git", "show", f"{BASE}:vertical-lab/out/twin6/checks/gpcheck_r6c.json"], cwd=VL,
                             capture_output=True, check=True).stdout
    ref = json.loads(raw)["runs_r6c"]
    out = dict(what=("round 6g's switch (bound) on, at round6c.BOUND_H, its report left out of the row" if on
                     else "round 6g's switch (bound) off")
               + ": round 6c's short GP-check runs against round 6f's reference",
               reference="out/twin6/checks/gpcheck_r6c.json as committed in dfe40ab (round 6f)",
               reference_sha256=hashlib.sha256(raw).hexdigest(), runs={})
    ok = True
    for name in sorted(ref):
        p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "_one", name, "on" if on else "off"],
                           cwd=VL, env=G._env(), capture_output=True, text=True)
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
        if on:                                     # each GP's rows and bound at the end, and no switch
            bnd = r.get("bound") or {}
            out["runs"][name]["bound"] = bnd
            out["runs"][name]["rows_most"] = max((v for b in bnd.values() for v in (b.get("rows_all") or {}).values()),
                                                 default=0)
            ok &= bool(bnd) and not any(b.get("switched") for b in bnd.values())
        print(name, same, r.get("seconds"), out["runs"][name].get("rows_most", ""), flush=True)
    out["ok"] = ok
    (HERE / ("identity_on.json" if on else "identity.json")).write_text(json.dumps(out, indent=1) + "\n")
    print("identity:", "the same" if ok else "DIFFERENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
