"""Pending work for BOFN and pKGFN, from the committed day-300 checkpoints (no simulation): every entry of the engine's
pending list (``Campaign.pending``, what ``v['pending']`` shows the network policies) should have a result still
queued (``Twin6._loop``'s event queue); one without is stale and would never clear."""
import os, sys, collections
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
from twin import ckpt6
st = ckpt6.load(sys.argv[1])
tw = st["tw"]
loop = getattr(tw, "_loop", None)
q = None
if isinstance(loop, dict):
    q = loop.get("q")
print("loop keys", list(loop.keys()) if isinstance(loop, dict) else type(loop))
queued = collections.defaultdict(set)
for item in (q or []):
    tr, _, k, p = item
    if isinstance(p, dict) and p.get("aid") is not None:
        queued[k].add(p["aid"])
for k, c in tw.campaigns.items():
    pend = c.pending
    stale = [a for a in pend if a not in queued[k]]
    kinds = collections.Counter(pend[a]["kind"] for a in stale)
    print(k, "pending", len(pend), "with a result queued", len(pend) - len(stale), "stale", len(stale), dict(kinds))
    pol = getattr(c.policy, "inner", c.policy)
    print("  policy-private sets: started", len(getattr(pol, "started", ())), "go_large_lots", len(getattr(pol, "go_large_lots", ())))
