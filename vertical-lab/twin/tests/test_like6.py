"""twin/like6.py: round 6's comparisons read tier 1 (the baseline) now and tier 1b's rows, unchanged, when they land.

The second test stands tier 1b in with tier 1's committed rows relabelled (``opts['dec4'] = True``, run ids ``r6b_``)
in a scratch ``TWIN6_OUT``: like6 must switch its basis to tier 1b and give the same comparisons. Everything is
simulated.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

VL = Path(__file__).resolve().parents[2]
RUNS = VL / "out" / "twin6" / "runs" / "arms_pre.jsonl.xz"

pytestmark = pytest.mark.skipif(not RUNS.exists(), reason="tier 1's rows (out/twin6/runs/arms_pre.jsonl.xz) not here")


def test_tier1_basis_and_the_videos_names():
    from twin import bench6 as B6
    from twin import like6 as L
    A = L.load_all()
    assert L.basis(A) == "1"                                   # no tier 1b rows yet
    kv = L.gk("vertical", "parallel", "bofn3", "reorder")
    kc = L.gk("conventional", "external", "bofn3", "reorder")
    assert kv == "r6_vertical_parallel_bofn3_reorder" and kc == "r6_conventional_external_bofn3_reorder"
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
    code = (
        "import json\n"
        "from twin import like6 as L\n"
        "A = L.load_all()\n"
        "T = L.targets()\n"
        "k = L.gk('vertical', 'parallel', 'bofn3', 'reorder')\n"
        "ms = L.median_seed(A[k], T)\n"
        "print(json.dumps(dict(basis=L.basis(A), key=k, n=len(A[k]), seed=ms['seed'], labs=ms['labs'],\n"
        "                      med=L.arm_stats(A[k], 'onr_cu', T['T1']['onr_cu'])['median'])))\n")
    env = dict(os.environ, TWIN6_OUT=str(tmp_path), PYTHONPATH=str(VL))
    out = subprocess.run([sys.executable, "-c", code], cwd=VL, env=env, capture_output=True, text=True, check=True)
    got = json.loads(out.stdout.strip().splitlines()[-1])
    from twin import like6 as L
    A = L.load_all()
    T = L.targets()
    k1 = L.gk("vertical", "parallel", "bofn3", "reorder")
    want = L.median_seed(A[k1], T)
    assert got["basis"] == "1b" and got["key"] == "r6b_vertical_parallel_bofn3_reorder" and got["n"] == 16
    assert got["labs"] == ["auto", "conv"] and got["seed"] == want["seed"]
    assert abs(got["med"] - L.arm_stats(A[k1], "onr_cu", T["T1"]["onr_cu"])["median"]) < 1e-9
