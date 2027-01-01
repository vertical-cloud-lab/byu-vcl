"""PR 606, the mineral-burden cap: is every decision made before a design above the cap reaches the acquisition the same
before and after the fix?

    cd vertical-lab
    python out/twin6/checks/pilot606/mbs/compare606.py OUT.json AFTER_DIR:BEFORE ...

Random search writes no decision log; its runs are compared by aluminum's lab events in the traces (lots, builds and
tests, by day), and the first that differs is reported. ``AFTER_DIR`` is a run directory of the fixed code (``run_mbs606.py``: its decision logs and its incumbent record
``NAME.inc.jsonl``); ``BEFORE`` the same arm, lab and seed before the fix, a run directory or a ``logs_NAME.tar.xz``
of decision logs. Aluminum's decisions (``logs_NAME/flaime_al_*/decisions.jsonl``) are compared in order, by their
picks (each pick's design, ``z``) and day. The first decision whose picks differ is reported with the first decision
at which a design above the cap was given to the acquisition (tested or in flight, from the record). The fix predicts
that no decision before that one differs. How many differ in all, and on which days (the first 40), is reported too.
Everything is simulated."""
import json
import lzma
import sys
import tarfile
import tempfile
from pathlib import Path


def _decisions(src: Path):
    if src.is_file() and src.name.endswith(".tar.xz"):
        tmp = Path(tempfile.mkdtemp(prefix="cmp606_"))
        with tarfile.open(src, "r:xz") as tf:
            tf.extractall(tmp, filter="data")
        src = tmp
    files = sorted(src.rglob("flaime_al_*/decisions.jsonl")) + sorted(src.rglob("flaime_al_*/decisions.jsonl.xz"))
    if not files:
        return None
    f = files[0]
    op = lzma.open if f.name.endswith(".xz") else open
    with op(f, "rt") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def _events(d: Path):
    """Aluminum's lab events (lots, builds, tests: day, kind, design, id) from a run directory's trace, in order; None
    if there is no trace (random search writes no decision log, so its runs are compared by what the lab did)."""
    if not d.is_dir():
        return None
    tr = list(d.glob("*.trace.json.xz"))
    if not tr:
        return None
    with lzma.open(tr[0], "rt") as fh:
        D = json.load(fh)["campaigns"]["flaime_al"]["designs"]
    ev = []
    for x in D:
        ev += [(round(l["t_d"], 4), "lot", x["id"], l["id"]) for l in x["lots"]]
        ev += [(round(b.get("t_d", -1), 4), "build", x["id"], b.get("id")) for b in x["builds"]]
        ev += [(round(t.get("t_d", -1), 4), "test", x["id"], t.get("id")) for t in x["tests"]]
    return sorted(ev)


def _picks(r):
    return [[round(float(v), 9) for v in p.get("z", [])] for p in (r.get("picks") or [])]


def compare(after: Path, before: Path):
    A, B = _decisions(after), _decisions(before)
    inc = [json.loads(x) for x in next(after.glob("*.inc.jsonl")).read_text().splitlines() if x.strip()] \
        if list(after.glob("*.inc.jsonl")) else []
    first_cap = next((r["day"] for r in inc if "error" not in r and (r.get("n_capped_base", 0) + r.get("n_capped_pend", 0)
                                                                    + r.get("n_capped_kept", 0)) > 0), None)
    if A is None or B is None:
        ea, eb = _events(after), _events(before)
        if ea is None or eb is None:
            return dict(after=str(after), before=str(before), error="no decision log")
        k = next((i for i in range(min(len(ea), len(eb))) if ea[i] != eb[i]), None)
        return dict(after=str(after), before=str(before), via="trace (no decision log: random search)",
                    events_after=len(ea), events_before=len(eb),
                    first_differing_event=None if k is None else dict(after=ea[k], before=eb[k]),
                    first_differing_day=None if k is None else min(ea[k][0], eb[k][0]))
    n = min(len(A), len(B))
    alldiff = [i for i in range(n) if _picks(A[i]) != _picks(B[i]) or abs(A[i]["day"] - B[i]["day"]) > 1e-9]
    diff = alldiff[0] if alldiff else None
    out = dict(after=str(after), before=str(before), decisions_after=len(A), decisions_before=len(B), compared=n,
               n_differing=len(alldiff), differing_days=[A[i]["day"] for i in alldiff[:40]],
               first_differing=diff, first_differing_day=None if diff is None else A[diff]["day"],
               first_capped_given_day=first_cap,
               identical_before_first_capped=(diff is None or first_cap is None or A[diff]["day"] >= first_cap - 1e-9))
    return out


def main(out, pairs):
    res = []
    for p in pairs:
        a, b = p.split(":", 1)
        r = compare(Path(a), Path(b))
        res.append(r)
        print(json.dumps(r))
    Path(out).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
