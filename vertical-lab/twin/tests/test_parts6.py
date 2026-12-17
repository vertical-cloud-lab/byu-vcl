"""Checks of the part campaigns (twin/parts6). One fast conventional-lab run per check; a few seconds in all."""
import numpy as np
import pytest

from twin.parts6 import engine as E
from twin.parts6 import network as N
from twin.parts6 import policies as P
from twin.parts6 import sources as SRC
from twin.parts6 import truth as T


def test_topo_puts_every_row_after_its_dependencies():
    rows = [dict(id="c", deps=["b"]), dict(id="a", deps=[]), dict(id="b", deps=["a", "x"])]   # x: unknown, ignored
    order = [r["id"] for r in E._topo(rows)]
    assert order.index("a") < order.index("b") < order.index("c")


def test_interp_hits_low_and_high_and_is_geometric_for_days():
    assert E._interp(10, 40, 0.0) == pytest.approx(10)
    assert E._interp(10, 40, 1.0) == pytest.approx(40)
    assert E._interp(10, 40, 0.5) == pytest.approx(20)            # geometric mean
    assert E._interp(100, 300, 0.5, log=False) == pytest.approx(200)


def test_every_part_network_is_a_dag_ending_in_qualification():
    for part in N.PARTS.values():
        nodes = N.build(part)
        seen = set()
        for n in nodes:
            assert all(p in seen for p in n.parents), (part.id, n.key)
            seen.add(n.key)
        assert nodes[-1].key == "qual"


def test_design_values_are_the_screen_rule_on_many_specimens():
    part = N.PARTS["P6-horn"]
    tr = T.Truth(part, 0)
    u = np.full((1, 8), 0.5)
    meas, true = tr.design_values(u, n=400)
    assert abs(meas - true) < 0.05


@pytest.mark.parametrize("pid", ["P2-tank", "P6-horn"])
def test_a_conventional_run_reports_an_ordered_ladder(pid):
    SRC.apply()
    r = E.Run(pid, "conventional", 1, days=1826)
    out = r.run(P.ARMS["conventional"](r, 1))
    g = out["gates_d"]
    assert list(g) == out["gate_keys"]
    late = [g[k] for k in out["gate_keys"][2:] if g[k] is not None]      # first article onward: one process
    assert late == sorted(late)
    for k, v in out["gates_first_d"].items():                           # first reached is never later
        if v is not None and g[k] is not None:
            assert v <= g[k] + 1e-9
