"""Shared helpers for the audit of issue 594 (``test_audit594_*.py``): a small synthetic aluminum view built from
designs and their measured results, and readers for the committed result rows. No twin run is started here."""
import collections
import json
import lzma
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from twin import oracle, spaces  # noqa: E402
from twin.opt import policies2 as P2  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "out" / "twin6" / "runs"
SAAS_RUNS = ROOT / "out" / "twin6" / "saas" / "runs"
SP = spaces.AL


def design(comp, **proc):
    """An aluminum design: composition in wt%, the planners' default process settings unless given."""
    d = {e: float(comp.get(e, 0.0)) for e in SP.elements}
    d.update(P2.P1.AL_PROC)
    d.update(proc)
    return d


def dkey(d):
    """The engine's identity of a design: its composition rounded to 3 decimals (``Campaign.design_id``)."""
    return tuple(round(float(d.get(e, 0.0)), 3) for e in SP.elements)


def full_key(d):
    """Composition and process settings together."""
    return tuple(round(float(d[k]), 6) for k in SP.names())


def make_view(rows):
    """A planner's view after one lot, one build and one tensile test per row.

    ``rows`` is a list of ``(design, ys_MPa, el_pct, rel_density, crack_density)``. Designs are registered the way
    the engine registers them: one id per composition, keeping the first design seen (``Campaign.design_id``).
    """
    camp = oracle._camp("flaime_al")
    designs, inputs, lots, builds, tests, index = {}, {}, {}, {}, [], {}
    for d, ys, el, dens, crack in rows:
        key = dkey(d)
        if key not in index:
            index[key] = len(index) + 1
            designs[index[key]] = SP.composition({e: d[e] for e in SP.elements})
            inputs[index[key]] = dict(d)
        did = index[key]
        lid, bid = 1000 + len(lots), 2000 + len(builds)
        lots[lid] = dict(id=lid, design=did, remaining_g=0.0, _printed=1,
                         measured=dict(runs=2, failed_runs=0, cut_g=60.0))
        builds[bid] = dict(id=bid, lot=lid, design=did, bars_at=0, _asked=True, tested=True,
                           measured=[dict(rel_density=dens, crack_density=crack,
                                          params={k: d[k] for k in P2.P1.AL_PROC})])
        tests.append(dict(build=bid, design=did, params={}, e8=False, t=0.0,
                          measured=dict(ys_MPa=ys, el_pct=el, uts_MPa=1.2 * ys)))
    return dict(key="flaime_al", now_h=1000.0, budget_left=1e9, spent=0.0, space=SP, designs=designs,
                design_inputs=inputs, sims=[], lots=lots, builds=builds, tests=tests, deposits={}, corr=[],
                inflight=0, wip=10 ** 6, estimate=camp.estimate, vertical=True, large_g=1000.0, crucible_cm3=225,
                async_=True, pending=[], imm={}, plan_left=1e9, horizon_h=1e6, load=lambda *a, **k: 0.0)


# Eight tested aluminum designs, as early in a campaign: the three reference alloys (every planner's own starting
# designs) and five others. Al-Zr (Zr at its 1.0 wt% bound) printed dense; most results score 0, as in the logs.
EARLY_ROWS = [
    (design({"Si": 10.0, "Mg": 0.35}), 255.0, 6.0, 0.9962, 0.0),
    (design({"Mn": 3.6, "Cr": 0.5, "Zr": 0.9}), 380.0, 3.0, 0.9905, 0.4),
    (design({"Zr": 1.0}), 190.0, 14.0, 0.9981, 0.0),
    (design({"Cu": 3.1, "Si": 2.6, "Zn": 3.1}, P_W=180.0, v_mm_s=1500.0), 210.0, 3.0, 0.985, 0.2),
    (design({"Mg": 4.0, "Mn": 1.0}, P_W=380.0, v_mm_s=400.0), 230.0, 5.0, 0.983, 0.0),
    (design({"Fe": 0.4, "Ce": 3.0}, T0_C=60.0), 150.0, 9.0, 0.991, 0.0),
    (design({"Ni": 0.5, "Ti": 0.3}, h_um=150.0), 120.0, 18.0, 0.989, 0.0),
    (design({"Si": 6.0, "Cu": 1.0}, t_um=55.0), 205.0, 4.0, 0.981, 0.1),
]


def read_rows(path):
    """The result rows of one committed file (``.jsonl``, ``.jsonl.xz`` or a single ``.json.xz``)."""
    path = Path(path)
    with (lzma.open(path, "rt") if path.suffix == ".xz" else open(path)) as f:
        txt = f.read()
    try:
        d = json.loads(txt)
        return [d] if isinstance(d, dict) else list(d)
    except json.JSONDecodeError:
        return [json.loads(line) for line in txt.splitlines() if line.strip()]


def repeat_stats(row, key="flaime_al"):
    """Lots, distinct alloys, tests, distinct tested designs and the most-tested design of one campaign of a row."""
    a = row["campaigns"][key]
    dem = a.get("demonstrated") or []
    c = collections.Counter(d["design"] for d in dem)
    top, n = c.most_common(1)[0] if c else (None, 0)
    return dict(lots=a.get("n_lots", 0), alloys=a.get("n_alloys_made", 0), tests=len(dem), tested=len(c),
                top=top, top_n=n, top_u=[d["u"] for d in dem if d["design"] == top], best=a.get("best"))
