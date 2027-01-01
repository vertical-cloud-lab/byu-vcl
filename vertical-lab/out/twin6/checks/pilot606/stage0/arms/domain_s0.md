Stage 0's `tiered` and `expert` (twin/opt/arms_s0.py, with the search-limits gate `inside`) against the planners' search limits (`arms_s0.planner_domain`), seeds 0-7. "screened": the 256 designs the funnel's first screen draws (it simulates them, makes none outside unless it passes them); "passed": the ones its screen passes, which it ranks and makes. The run line is the pilot-engine run of the expert before the gate (seed 0, vertical, 75 days). Made by domain_s0.py; the same table without the gate is domain_s0_nogate.md.

| campaign | seed | tiered: screened outside | tiered: passed outside | expert: known systems outside | expert: moves outside | limits broken |
|---|---|---|---|---|---|---|
| flaime_al | 0 | 119/256 | 0/73 | 1/3 | 0/60 | MBS <= # (112); Al >= # (14); Mg + Zn + Li <= # (2); Cu + Mg <= # (1); # elements, outside ## (1) |
| onr_cu | 0 | 28/256 | 0/165 | 0/3 | 0/52 | liquidus <= # degC (open CALPHAD) (27); Cu >= # (2) |
| flaime_al | 1 | 117/256 | 0/75 | 1/3 | 0/60 | MBS <= # (111); Al >= # (15); Cu + Mg <= # (2); Mg + Zn + Li <= # (1); # elements, outside ## (1) |
| onr_cu | 1 | 32/256 | 0/167 | 0/3 | 0/52 | liquidus <= # degC (open CALPHAD) (29); Cu >= # (3) |
| flaime_al | 2 | 99/256 | 0/86 | 1/3 | 0/60 | MBS <= # (95); Al >= # (14); # elements, outside ## (1) |
| onr_cu | 2 | 43/256 | 0/153 | 0/3 | 0/52 | liquidus <= # degC (open CALPHAD) (43) |
| flaime_al | 3 | 122/256 | 0/69 | 1/3 | 0/60 | MBS <= # (113); Al >= # (15); Cu + Mg <= # (2); # elements, outside ## (1) |
| onr_cu | 3 | 45/256 | 0/164 | 0/3 | 0/52 | liquidus <= # degC (open CALPHAD) (45); Cu >= # (1) |
| flaime_al | 4 | 115/256 | 0/83 | 1/3 | 0/60 | MBS <= # (110); Al >= # (15); Cu + Mg <= # (1); # elements, outside ## (1) |
| onr_cu | 4 | 37/256 | 0/173 | 0/3 | 0/52 | liquidus <= # degC (open CALPHAD) (37); Cu >= # (1) |
| flaime_al | 5 | 117/256 | 0/84 | 1/3 | 0/60 | MBS <= # (116); Al >= # (6); Cu + Mg <= # (1); Mg + Zn + Li <= # (1); # elements, outside ## (1) |
| onr_cu | 5 | 46/256 | 0/163 | 0/3 | 0/52 | liquidus <= # degC (open CALPHAD) (46) |
| flaime_al | 6 | 113/256 | 0/74 | 1/3 | 0/60 | MBS <= # (106); Al >= # (19); Cu + Mg <= # (1); # elements, outside ## (1) |
| onr_cu | 6 | 42/256 | 0/170 | 0/3 | 0/52 | liquidus <= # degC (open CALPHAD) (41); Cu >= # (1) |
| flaime_al | 7 | 108/256 | 0/85 | 1/3 | 0/60 | MBS <= # (106); Al >= # (12); # elements, outside ## (1) |
| onr_cu | 7 | 38/256 | 0/168 | 0/3 | 0/52 | liquidus <= # degC (open CALPHAD) (36); Cu >= # (3) |
| flaime_al | run vertical_expert_s0.trace.json.xz | made: 2/9 | | | | # elements, outside ## (2) |
| onr_cu | run vertical_expert_s0.trace.json.xz | made: 0/0 | | | | - |
