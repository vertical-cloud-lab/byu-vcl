# Step 5 (PR 606): an oracle no run beats, and each seed's targets from it

Written by `oracle606.py report` from `search/*.json` and `runs606.json`. Everything is simulated.

| Seed | Campaign | Round 7's oracle | New oracle | Best run there (which) | Round 7's T1 / T2 | New T1 (best reference) | New T2 | Search evaluations, CPU s (refs) |
|---|---|---|---|---|---|---|---|---|
| 0 | flaime_al | 0.8714 | 0.8977 | 0.8505 (round 8 vertical gpbo7) | 0.7723 / 0.8219 | 0.7779 (Al-Mn-Cr-Zr) | 0.8378 | 15,221, 36 (5) |
| 0 | onr_cu | 0.7577 | 0.7599 | 0.0 (round 7 conventional gpbo7) | 0.5692 / 0.6634 | 0.5835 (C95800 NAB) | 0.6717 | 12,370, 42 (9) |
| 1 | flaime_al | 0.8252 | 0.8896 | 0.8629 (issue 605 vertical gpbo7) | 0.7375 / 0.7813 | 0.7425 (Al-Mn-Cr-Zr) | 0.8160 | 57,330, 139 (12) |
| 1 | onr_cu | 0.7886 | 0.7913 | 0.618 (round 8 vertical gpbo) | 0.5429 / 0.6657 | 0.5505 (C95800 NAB) | 0.6709 | 9,593, 44 (8) |
| 2 | flaime_al | 0.8714 | 0.8830 | 0.8332 (round 8 vertical gpbo7) | 0.7564 / 0.8139 | 0.7621 (Al-Mn-Cr-Zr) | 0.8225 | 11,702, 27 (5) |
| 2 | onr_cu | 0.7621 | 0.7640 | 0.281 (round 8 vertical gpbo7) | 0.5921 / 0.6771 | 0.6080 (C95800 NAB) | 0.6860 | 10,026, 35 (9) |
| 3 | flaime_al | 0.8989 | 0.8998 | 0.8621 (round 7 vertical gpbo7) | 0.837 / 0.8679 | 0.8420 (Al-Mn-Cr-Zr) | 0.8709 | 11,731, 27 (5) |
| 3 | onr_cu | 0.7748 | 0.7777 | 0.7346 (round 8 vertical gpbo7) | 0.6435 / 0.7091 | 0.6550 (C95800 NAB) | 0.7164 | 9,405, 36 (8) |
| 4 | flaime_al | – | 0.8775 | – | – | 0.7819 (Al-Mn-Cr-Zr) | 0.8297 | 11,651, 27 (6) |
| 4 | onr_cu | – | 0.7823 | – | – | 0.6138 (C95800 NAB) | 0.6980 | 9,507, 35 (9) |
| 5 | flaime_al | – | 0.9142 | – | – | 0.7505 (Al-Mn-Cr-Zr) | 0.8323 | 11,674, 29 (5) |
| 5 | onr_cu | – | 0.7574 | – | – | 0.5675 (C95800 NAB) | 0.6624 | 9,859, 52 (9) |
| 6 | flaime_al | – | 0.8933 | – | – | 0.8209 (Al-Mn-Cr-Zr) | 0.8571 | 11,654, 27 (5) |
| 6 | onr_cu | – | 0.7826 | – | – | 0.5855 (C95800 NAB) | 0.6840 | 9,650, 38 (8) |
| 7 | flaime_al | – | 0.8895 | – | – | 0.7613 (Al-Mn-Cr-Zr) | 0.8254 | 11,712, 26 (6) |
| 7 | onr_cu | – | 0.7491 | – | – | 0.5865 (C95800 NAB) | 0.6678 | 8,807, 52 (8) |

**Runs above their seed's oracle:** new oracle 0 of 100 run-campaigns (largest best/oracle 0.9699); round 7's oracle 1 of 100.

Above round 7's oracle: issue 605 vertical gpbo7 s1 flaime_al 0.8629 > 0.8252.

**The oracle's scoring against the runs'.** Each run's best part, scored the oracle's way (a lot atomized at the true liquidus plus the part's own true superheat, within 50-250 K, at its own settings), is within 0.0006 of what the run recorded (55 parts; largest shortfall -0.0003, round 8 vertical gpbo s1, true superheat 214.15 K). The runs' designs are among the search's starts.

Round 8's stopped run (vertical_gpbo7_s1, flaime_al, no row): of its 339 tested designs, the 12 best measured score at most 0.8204 in truth at any melt from -50 to 350 K true superheat.
