"""twin/like6.py: round 6's comparisons read tier 1 (the baseline) now and tier 1b's rows, unchanged, when they land.

The second test stands tier 1b in with tier 1's committed rows relabelled (``opts['dec4'] = True``, run ids ``r6b_``)
in a scratch ``TWIN6_OUT``: like6 must switch its basis to tier 1b and give the same comparisons. Everything is
simulated.

Both run like6 in a fresh interpreter with ``TWIN6_OUT`` set explicitly. ``bench6`` fixes its output directory when
it is first imported, and another test module (``test_round6b.py``) points ``TWIN6_OUT`` at a scratch directory as
it is collected, so in a shared interpreter like6 would read that directory instead of the committed rows.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

VL = Path(__file__).resolve().parents[2]
OUT6 = VL / "out" / "twin6"
RUNS = OUT6 / "runs" / "arms_pre.jsonl.xz"

pytestmark = pytest.mark.skipif(not RUNS.exists(), reason="tier 1's rows (out/twin6/runs/arms_pre.jsonl.xz) not here")


def _py(code: str, out: Path) -> dict:
    """Run ``code`` in a fresh interpreter with ``TWIN6_OUT=out``; the JSON its last line prints."""
    env = dict(os.environ, TWIN6_OUT=str(out), PYTHONPATH=str(VL))
    for k in ("TWIN6_TIER", "TWIN6_MIN_SEEDS"):
        env.pop(k, None)
    p = subprocess.run([sys.executable, "-c", code], cwd=VL, env=env, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-4000:]
    return json.loads(p.stdout.strip().splitlines()[-1])


TIER1 = """
import json
from twin import bench6 as B6
from twin import like6 as L
A = L.load_all()
assert L.basis(A) == "1"                                   # no tier 1b rows yet
kv = L.gk("vertical", "parallel", "bofn3", "reorder")
kc = L.gk("conventional", "external", "bofn3", "reorder")
assert kv == "r6_vertical_parallel_bofn3_reorder" and kc == "r6_conventional_external_bofn3_reorder", (kv, kc)
assert len(A[kv]) == 16 and len(A[kc]) == 16
T = L.targets()
assert set(T) == {"T1", "T2", "T3"} and all(T["T1"][c] < T["T2"][c] < T["T3"][c] for c in L.CAMPS)
ms = L.median_seed(A[kv], T)
assert ms["labs"] == ["auto", "conv"] and ms["seed"] in A[kv] and len(ms["table"]) == 16
assert all(len(r["dist"]) == 8 for r in ms["table"])
st = L.arm_stats(A[kv], "flaime_al", T["T1"]["flaime_al"])
assert st["n"] == 16 and 0 <= st["hit"] <= 16
d, ok = L.to_target(A[kv][ms["seed"]], "onr_cu", T["T2"]["onr_cu"])
assert d <= L.HORIZON and isinstance(ok, bool)
assert L.counters(A, kv)["onr_cu"]["lots_made"] > 0
# money to day 730 is booked money less the late bookings' fees, never more
r = A[kv][0]
for c in L.CAMPS:
    assert L.own(r, c)["total"] <= L.own(r, c, to730=False)["total"] + 1e-6
assert B6.run_id(r["cfg"]).startswith("r6_")
print(json.dumps(dict(basis=L.basis(A), key=kv, n=len(A[kv]), seed=ms["seed"], labs=ms["labs"],
                      med=L.arm_stats(A[kv], "onr_cu", T["T1"]["onr_cu"])["median"])))
"""

PROBE = """
import json
from twin import like6 as L
A = L.load_all()
T = L.targets()
k = L.gk('vertical', 'parallel', 'bofn3', 'reorder')
ms = L.median_seed(A[k], T)
print(json.dumps(dict(basis=L.basis(A), key=k, n=len(A[k]), seed=ms['seed'], labs=ms['labs'],
                      med=L.arm_stats(A[k], 'onr_cu', T['T1']['onr_cu'])['median'])))
"""


def test_tier1_basis_and_the_videos_names():
    got = _py(TIER1, OUT6)
    assert got["basis"] == "1" and got["key"] == "r6_vertical_parallel_bofn3_reorder" and got["n"] == 16


def test_tier1b_rows_switch_the_basis(tmp_path):
    """Tier 1's rows relabelled as tier 1b's: the basis becomes 1b, the keys r6b_, and the comparisons the same."""
    import lzma
    runs = tmp_path / "runs"
    runs.mkdir()
    with open(runs / "arms.jsonl", "w") as f:
        for line in lzma.decompress(RUNS.read_bytes()).decode().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            r["cfg"]["opts"]["dec4"] = True
            f.write(json.dumps(r) + "\n")
    got = _py(PROBE, tmp_path)
    want = _py(PROBE, OUT6)
    assert want["basis"] == "1" and want["key"] == "r6_vertical_parallel_bofn3_reorder"
    assert got["basis"] == "1b" and got["key"] == "r6b_vertical_parallel_bofn3_reorder" and got["n"] == 16
    assert got["labs"] == ["auto", "conv"] and got["seed"] == want["seed"]
    assert abs(got["med"] - want["med"]) < 1e-9


ERRORS = """
import json, lzma
from twin import bench6 as B6
before = dict(done=sorted(B6._done("arms")), n=len(B6.load("arms")))
B6.fold()
packed = [l for l in lzma.decompress((B6.RUNS / "arms.jsonl.xz").read_bytes()).decode().splitlines() if l.strip()]
print(json.dumps(dict(before=before, packed=[B6.run_id(json.loads(l)["cfg"]) for l in packed],
                      errors_kept=(B6.RUNS / "arms.slice-tier1b-3.errors.jsonl").exists())))
"""


def test_a_slices_errors_are_not_rows(tmp_path):
    """A failed run's line in a slice's errors file (``bench6`` writes ``<name>.slice-<K>.errors.jsonl``, which the
    slice pattern also matches) is not a row: the run stays to do, isn't a seed for like6, and isn't folded in."""
    import lzma
    lines = [l for l in lzma.decompress(RUNS.read_bytes()).decode().splitlines() if l.strip()][:2]
    bad, good = (json.loads(x) for x in lines)
    for r in (bad, good):
        r["cfg"]["opts"]["dec4"] = True
    runs = tmp_path / "runs"
    runs.mkdir()
    (runs / "arms.slice-tier1b-3.errors.jsonl").write_text(
        json.dumps(dict(cfg=bad["cfg"], error="Traceback (most recent call last):\nRuntimeError: a failed run")) + "\n")
    (runs / "arms.slice-tier1b-4.jsonl").write_text(json.dumps(good) + "\n")
    got = _py(ERRORS, tmp_path)
    want = [r for r in got["packed"]]
    assert got["before"]["n"] == 1 and len(got["before"]["done"]) == 1 and got["before"]["done"] == want
    assert len(want) == 1 and want[0].startswith("r6b_") and got["errors_kept"]
