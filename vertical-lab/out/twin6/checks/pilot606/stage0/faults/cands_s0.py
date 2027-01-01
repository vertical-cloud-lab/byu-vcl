"""Fault 1 (PR 606, 2026-12-31): summarize a ``pkgfn3_ga`` run's log of print candidates (``diag_pkgfn_s0.py``'s
``cands_al`` events, one a decision): decisions, how many offered a lot for printing, the most offered at once, and the
decisions where a lot was passed over for having no open-CALPHAD result, with their first and last day. Reads the
planner's log only. Everything is simulated.

    python3 -I out/twin6/checks/pilot606/stage0/faults/cands_s0.py LOG.jsonl [LOG.jsonl ...]
"""
import json
import sys

NO_SIM = "no open-CALPHAD result for its design"
for path in sys.argv[1:]:
    ev = [json.loads(x) for x in open(path) if x.strip()]
    ev = [e for e in ev if e.get("ev") == "cands_al"]
    miss = [e for e in ev if (e.get("skip") or {}).get(NO_SIM)]
    out = dict(decisions=len(ev), offered=sum(1 for e in ev if e.get("print_cands", 0) > 0),
               most_offered=max((e.get("print_cands", 0) for e in ev), default=0),
               with_a_lot_lacking_a_result=len(miss), lots_lacking_at_most=max((e["skip"][NO_SIM] for e in miss), default=0),
               first_day=min((e["day"] for e in miss), default=None), last_day=max((e["day"] for e in miss), default=None),
               last_decision_day=max((e["day"] for e in ev), default=None))
    print(path.rsplit("/", 1)[-1], json.dumps(out))
