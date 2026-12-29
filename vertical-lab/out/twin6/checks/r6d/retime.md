# Round 6d's CPU factor, timed again

Made by `python out/twin6/checks/r6d/retime.py table` from `retime.jsonl` (`retime.py run`): the pilot's two-year runs again, two at a time on this runner's two cores and nothing else. CPU seconds; 'pilot' is the same run's in `checks/r6c/pilot.jsonl`, where some runs shared the runner with a third process. 'Same row' compares the best new alloy, the new alloys tested and the money of both campaigns. Everything is simulated.

| Lab | Seed | Run | CPU s | Pilot's CPU s | Same row as the pilot |
|---|---|---|---|---|---|
| vertical | 0 | on2y | 101.4 | 100.4 | yes |
| vertical | 0 | no-consum | 101.8 | 103.6 | yes |
| vertical | 0 | r6b | 91.9 | 92.1 | yes |
| vertical | 1 | on2y | 101.5 | 102.5 | yes |
| vertical | 1 | no-consum | 122.7 | 126.3 | yes |
| vertical | 1 | r6b | 109.5 | 111.4 | yes |
| conventional | 0 | on2y | 32.2 | 49.6 | yes |
| conventional | 0 | no-consum | 30.4 | 35.9 | yes |
| conventional | 0 | r6b | 26.0 | 33.4 | yes |
| conventional | 1 | on2y | 32.6 | 33.1 | yes |
| conventional | 1 | no-consum | 31.4 | 31.2 | yes |
| conventional | 1 | r6b | 26.1 | 26.2 | yes |

| Lab | `on2y` / `r6b` (medians of the seeds) | `on2y` / `no-consum` |
|---|---|---|
| vertical | 1.01 | 0.90 |
| conventional | 1.24 | 1.05 |

Every row the pilot's: yes.
