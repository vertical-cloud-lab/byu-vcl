"""Random search's rows do not depend on the HPC stream's scale or on round 6g's switches.

    python out/twin6/random/checks/stream_identity.py      # from vertical-lab; stream_identity.json/.md beside this

Two checks, both on bench6's rows and event logs; everything is simulated.

1. The stream. It (twin/round6.py ``Twin6._stream_tick``) simulates candidates for the planners that read them (the
   funnel, BOFN, pKGFN) with its own random numbers and the deterministic open-CALPHAD model, so a planner that never
   reads it should run the same campaign at any scale. ``rand6g_hpc64`` (seed 0, both labs, the grid's 64x) is set
   against the same seeds' ``rand6g`` rows (1x, which is how the random arms run). The stream takes design ids too, so
   the same alloy gets another number: design ids are replaced by the alloy's composition and lot, build and deposit
   ids are renumbered in order of first use. Expected to differ, and nothing else: the stream's own bookkeeping (how
   many candidates it designed, ``n_designs`` and ``counters/*/designed``; ``r6/hpc``).
2. The engines. ``rand6c`` (seeds 0-1, both labs: round 6c's engine, the SAASBO comparison's) is set against the same
   seeds' ``rand6g`` rows (round 6g's engine). Round 6g's two switches act only on network planners and on policies
   that track design ids, so the rows should be the same, ids included. Expected to differ: the run's configuration
   only (``cfg``, ``r6/r6g``).

Compared: every field of each campaign (best, curves, spend, counts, demonstrated alloys, spend to each target), the
readouts at two, three and five years, the lab's notes and money by day (``r6``, ``r4``), and the event log's bookings,
results, curves, stock and designs, in order.
"""
from __future__ import annotations

import json
import lzma
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
sys.path.insert(0, str(VL))

from twin import bench6 as B6  # noqa: E402

SKIP_ROW = {"timing", "seconds", "env", "code", "events_sha256", "events_file", "events_kept", "torch_rng_used", "cfg",
            "days_run"}
ID = re.compile(r"^([A-Z]{1,3})(\d+)$")
DESIGN_KEYS = {"design", "did", "best_design", "parent"}


def _events(rid):
    p = B6.EVENTS / f"{rid}.json.xz"
    return json.loads(lzma.decompress(p.read_bytes())) if p.exists() else None


class Norm:
    """Design ids to compositions (the event log's ``designs`` table); lot, build and deposit ids renumbered by first
    use. One per run, applied in the same order to both runs. ``ids=False`` leaves everything as it is."""

    def __init__(self, ev, ids=True):
        self.ids = ids
        self.comp = {}
        for _, m in ((ev or {}).get("designs") or {}).items():
            for did, c in m.items():
                self.comp[str(did)] = tuple(sorted((e, round(float(x), 4)) for e, x in c.items()))
        self.seen = {}

    def __call__(self, x, key=None):
        if not self.ids:
            return x
        if isinstance(x, dict):
            return {k: self(v, k) for k, v in x.items()}
        if isinstance(x, list):
            return [self(v, key) for v in x]
        if key in DESIGN_KEYS and isinstance(x, (int, str)) and str(x) in self.comp:
            return self.comp[str(x)]
        if isinstance(x, str):
            m = ID.match(x)
            if m:
                d = self.seen.setdefault(m.group(1), {})
                return f"{m.group(1)}#{d.setdefault(x, len(d) + 1)}"
        return x


def _diff(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append((f"{path}/{k}", "only in the first" if k in a else "only in the second"))
            else:
                _diff(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            out.append((path, f"{len(a)} items against {len(b)}"))
        for i, (x, y) in enumerate(zip(a, b)):
            _diff(x, y, f"{path}[{i}]", out)
    elif a != b and not (isinstance(a, float) and isinstance(b, float) and abs(a - b) <= 1e-9 * max(1, abs(a))):
        out.append((path, f"{a!r} against {b!r}"))
    return out


def compare(a, b, ea, eb, ids, expected):
    """Every difference between two runs (rows ``a``, ``b``; event logs ``ea``, ``eb``), split into the expected ones
    (paths matching a pattern in ``expected``) and the rest."""
    na, nb = Norm(ea, ids), Norm(eb, ids)
    diffs, checked = [], []
    if ea is not None and eb is not None:          # the event log first, in order: ids are renumbered as they appear
        for k in ("events", "results", "curves", "round6"):
            xa, xb = na(ea.get(k)), nb(eb.get(k))
            diffs += _diff(xa, xb, f"events/{k}")
            checked.append(f"events/{k}" + (f" ({len(xa):,} entries)" if isinstance(xa, list) else ""))
        if ids:
            da = {c: sorted(na.comp[str(i)] for i in m) for c, m in (ea.get("designs") or {}).items()}
            db = {c: sorted(nb.comp[str(i)] for i in m) for c, m in (eb.get("designs") or {}).items()}
        else:
            da, db = ea.get("designs"), eb.get("designs")
        diffs += _diff(da, db, "events/designs")
        checked.append("events/designs (" + ", ".join(f"{c} {len(v):,}" for c, v in (da or {}).items()) + ")")
    else:
        checked.append("no event log for " + " and ".join(n for n, e in (("the first", ea), ("the second", eb))
                                                           if e is None))
    for k in sorted(set(a) | set(b)):
        if k in SKIP_ROW:
            continue
        diffs += _diff(na(a.get(k)), nb(b.get(k)), k)
        checked.append(k)
    exp = [d for d in diffs if any(re.search(p, d[0]) for p in expected)]
    rest = [d for d in diffs if not any(re.search(p, d[0]) for p in expected)]
    return exp, rest, checked


def check(name, pairs, rows, ids, expected):
    res = []
    for ra, rb in pairs:
        if ra not in rows or rb not in rows:
            res.append(dict(check=name, run=ra, against=rb, status="missing",
                            have=[i for i in (ra, rb) if i in rows]))
            continue
        exp, rest, checked = compare(rows[ra], rows[rb], _events(ra), _events(rb), ids, expected)
        res.append(dict(check=name, run=ra, against=rb, status="same" if not rest else "different",
                        expected=sorted({re.sub(r"\[\d+\]", "[]", p) for p, _ in exp}), n_expected=len(exp),
                        differences=[f"{p}: {w}" for p, w in rest[:30]], n_differences=len(rest), checked=checked,
                        seconds=[rows[ra].get("seconds"), rows[rb].get("seconds")]))
    return res


def main():
    rows = {}
    for n in ("rand6g", "rand6g_hpc64", "rand6c"):
        for r in B6.load(n):
            rows[B6.run_id(r["cfg"])] = r
    stream = []
    for c in B6.EXPERIMENTS["rand6g_hpc64"]:
        c1 = dict(c, opts=dict(c["opts"], hpc=dict(scale=B6.RAND_HPC)))
        stream.append((B6.run_id(c), B6.run_id(c1)))
    engines = []
    for c in B6.EXPERIMENTS["rand6c"]:
        g = dict(c, opts=dict(c["opts"], r6g=True))
        engines.append((B6.run_id(c), B6.run_id(g)))
    res = (check("stream scale: 64x against 1x", stream, rows, True,
                 [r"/n_designs$", r"/designed$", r"^r6/hpc(/|$)"]) +
           check("engine: round 6c against round 6g", engines, rows, False, [r"^r6/r6g(/|$)"]))
    (HERE / "stream_identity.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# Random search: the same runs at any stream scale and on either engine (generated by stream_identity.py)",
         "", "\n".join(__doc__.strip().splitlines()[2:]).strip(), "",
         "| Check | Run | Against | Result | Differences outside the expected ones | Expected differences (where) | "
         "Seconds (run / against) |", "|---|---|---|---|---|---|---|"]
    for r in res:
        sec = " / ".join("-" if s is None else f"{s:,.0f}" for s in (r.get("seconds") or [None, None]))
        where = ", ".join(f"`{p}`" for p in r.get("expected", [])[:6]) + (" ..." if len(r.get("expected", [])) > 6
                                                                          else "")
        L.append(f"| {r['check']} | `{r['run']}` | `{r['against']}` | **{r['status']}** | "
                 f"{r.get('n_differences', '-')} | {r.get('n_expected', '-')} ({where or 'none'}) | {sec} |")
    done = [r for r in res if r.get("checked")]
    if done:
        L += ["", "Compared in each pair: " + "; ".join(done[0]["checked"]) + "."]
    for r in res:
        if r.get("differences"):
            L += ["", f"Differences in `{r['run']}` against `{r['against']}` (first 30 of "
                      f"{r['n_differences']}):", ""] + [f"- {d}" for d in r["differences"]]
    (HERE / "stream_identity.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if all(r["status"] == "same" for r in res) else 1


if __name__ == "__main__":
    sys.exit(main())
