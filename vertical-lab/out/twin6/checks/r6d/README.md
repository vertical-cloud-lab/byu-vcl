# Round 6d's identity check: `consum` off is round 6c

Round 6d (PR 427, 2026-12-09) adds the switch `consum` to `twin/round6c.py`: argon, the atomizer's plates, the coated
crucibles, the hBN nozzles and the BN spray never run out, stocked as metal is. The check here shows that the switch
changes nothing else: with `consum` off, round 6d's engine does exactly what round 6c's did.

[`identity.py`](identity.py) runs the heuristic on aluminium and the funnel on copper (seed 0, HPC scale 1, generous
metal stock, two years) twice: in round 6c's engine (twin tree `87e6095`, commit `8abda27`, a worktree of that commit,
every round 6c switch on) and in round 6d's (twin tree `895a2d7`, commit `afdedc4`, `r6c=no-consum`). It writes what
each run did, its row (without the config, code, timing and environment) and its event log (the bookings, the results
and round 6's stock, cash, crucible and held-results logs), and compares them key by key. Round 6d's new report fields
(the consumables' tracking, the crucible pools' dates and the fourth switch) are left out of both.

```bash
TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/checks/r6d/identity.py run <round 6c vertical-lab> vertical true old.json
TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/checks/r6d/identity.py run . vertical no-consum new.json
python out/twin6/checks/r6d/identity.py compare old.json new.json
```

| Lab | Row equal | Event log equal | Bookings | Results | Differences | Record |
|---|---|---|---|---|---|---|
| automated | yes | yes | 58,112 | 7,354 | none | [`identity_vertical.json`](identity_vertical.json) |
| conventional | yes | yes | 7,766 | 1,085 | none | [`identity_conventional.json`](identity_conventional.json) |

So every round 6c row and every number in notes section 14 stands for `consum` off, and the pilot's `no-consum` runs
are round 6c's runs. Everything is simulated.
