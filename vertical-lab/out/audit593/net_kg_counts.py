"""How often pKGFN's KG was flat (every KG < 1e-7, so EI per cost to completion decided): the policy's own counters
in the committed day-300 checkpoint (no simulation)."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
from twin import ckpt6
st = ckpt6.load(sys.argv[1])
for k, c in st["tw"].campaigns.items():
    pol = getattr(c.policy, "inner", c.policy)
    print(k, type(pol).__name__, {kk: pol.counts[kk] for kk in pol.counts})
