"""PR 606, the mineral-burden cap: is every decision made before a design above the cap reaches the acquisition the same
before and after the fix?

    cd vertical-lab
    python out/twin6/checks/pilot606/mbs/compare606.py OUT.json AFTER_DIR:BEFORE ...

``AFTER_DIR`` is a run directory of the fixed code (``run_mbs606.py``: its decision logs and its incumbent record
``NAME.inc.jsonl``); ``BEFORE`` the same arm, lab and seed before the fix, a run directory or a ``logs_NAME.tar.xz``
of decision logs. Aluminum's decisions (``logs_NAME/flaime_al_*/decisions.jsonl``) are compared in order, by their
picks (each pick's design, ``z``) and day. The first decision whose picks differ is reported with the first decision
at which a design above the cap was given to the acquisition (tested or in flight, from the record). The fix predicts
that no decision before that one differs. Everything is simulated."""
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


def _picks(r):
    return [[round(float(v), 9) for v in p.get("z", [])] for p in (r.get("picks") or [])]


def compare(after: Path, before: Path):
    A, B = _decisions(after), _decisions(before)
    inc = [json.loads(x) for x in next(after.glob("*.inc.jsonl")).read_text().splitlines() if x.strip()] \
        if list(after.glob("*.inc.jsonl")) else []
    first_cap = next((r["day"] for r in inc if "error" not in r and (r.get("n_capped_base", 0) + r.get("n_capped_pend", 0)
                                                                    + r.get("n_capped_kept", 0)) > 0), None)
    if A is None or B is None:
        return dict(after=str(after), before=str(before), error="no decision log")
    n = min(len(A), len(B))
    diff = next((i for i in range(n) if _picks(A[i]) != _picks(B[i]) or abs(A[i]["day"] - B[i]["day"]) > 1e-9), None)
    out = dict(after=str(after), before=str(before), decisions_after=len(A), decisions_before=len(B), compared=n,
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
