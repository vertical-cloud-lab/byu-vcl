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
| 6 | flaime_al | 0.8577 | 0.8933 | – | 0.8153 / 0.8365 | 0.8209 (Al-Mn-Cr-Zr) | 0.8571 | 11,654, 27 (5) |
| 6 | onr_cu | 0.7805 | 0.7826 | – | 0.5803 / 0.6804 | 0.5855 (C95800 NAB) | 0.6840 | 9,650, 38 (8) |
| 7 | flaime_al | – | 0.8895 | – | – | 0.7613 (Al-Mn-Cr-Zr) | 0.8254 | 11,712, 26 (6) |
| 7 | onr_cu | – | 0.7491 | – | – | 0.5865 (C95800 NAB) | 0.6678 | 8,807, 52 (8) |
| 8 | flaime_al | – | 0.8771 | – | – | 0.7482 (Al-Mn-Cr-Zr) | 0.8127 | 53,393, 47 (2) |
| 8 | onr_cu | – | 0.7753 | – | – | 0.5599 (C95800 NAB) | 0.6676 | 43,522, 66 (4) |
| 9 | flaime_al | – | 0.8790 | – | – | 0.7478 (Al-Mn-Cr-Zr) | 0.8134 | 53,416, 48 (2) |
| 9 | onr_cu | – | 0.7802 | – | – | 0.5794 (C95800 NAB) | 0.6798 | 43,763, 56 (4) |
| 10 | flaime_al | – | 0.9271 | – | – | 0.7423 (Al-Mn-Cr-Zr) | 0.8347 | 53,026, 47 (2) |
| 10 | onr_cu | – | 0.7789 | – | – | 0.5575 (C95800 NAB) | 0.6682 | 40,600, 50 (4) |
| 11 | flaime_al | – | 0.9228 | – | – | 0.7519 (Al-Mn-Cr-Zr) | 0.8374 | 53,358, 46 (2) |
| 11 | onr_cu | – | 0.7805 | – | – | 0.5812 (C95800 NAB) | 0.6808 | 44,728, 61 (4) |
| 12 | flaime_al | – | 0.9121 | – | – | 0.7689 (Al-Mn-Cr-Zr) | 0.8405 | 53,368, 48 (2) |
| 12 | onr_cu | – | 0.7798 | – | – | 0.6042 (C95800 NAB) | 0.6920 | 43,581, 62 (4) |
| 13 | flaime_al | – | 0.8707 | – | – | 0.7589 (Al-Mn-Cr-Zr) | 0.8148 | 53,448, 45 (2) |
| 13 | onr_cu | – | 0.7725 | – | – | 0.5691 (C95800 NAB) | 0.6708 | 43,789, 66 (7) |
| 14 | flaime_al | – | 0.9105 | – | – | 0.7520 (Al-Mn-Cr-Zr) | 0.8312 | 53,363, 64 (2) |
| 14 | onr_cu | – | 0.7877 | – | – | 0.5560 (C95800 NAB) | 0.6718 | 37,847, 51 (4) |
| 15 | flaime_al | – | 0.8850 | – | – | 0.7860 (Al-Mn-Cr-Zr) | 0.8355 | 53,373, 82 (3) |
| 15 | onr_cu | – | 0.7653 | – | – | 0.5832 (C95800 NAB) | 0.6743 | 43,506, 90 (6) |
| 16 | flaime_al | – | 0.8899 | – | – | 0.7447 (Al-Mn-Cr-Zr) | 0.8173 | 53,199, 71 (2) |
| 16 | onr_cu | – | 0.7796 | – | – | 0.5833 (C95800 NAB) | 0.6814 | 43,568, 76 (4) |
| 17 | flaime_al | – | 0.8993 | – | – | 0.7817 (Al-Mn-Cr-Zr) | 0.8405 | 53,352, 63 (3) |
| 17 | onr_cu | – | 0.7625 | – | – | 0.5770 (C95800 NAB) | 0.6698 | 42,103, 88 (6) |
| 18 | flaime_al | – | 0.8922 | – | – | 0.7750 (Al-Mn-Cr-Zr) | 0.8336 | 53,422, 59 (2) |
| 18 | onr_cu | – | 0.7975 | – | – | 0.5921 (C95800 NAB) | 0.6948 | 39,500, 79 (6) |
| 19 | flaime_al | – | 0.8745 | – | – | 0.7804 (Al-Mn-Cr-Zr) | 0.8274 | 53,426, 79 (4) |
| 19 | onr_cu | – | 0.7674 | – | – | 0.5661 (C95800 NAB) | 0.6667 | 44,351, 97 (4) |
| 20 | flaime_al | – | 0.8978 | – | – | 0.7971 (Al-Mn-Cr-Zr) | 0.8474 | 53,413, 72 (2) |
| 20 | onr_cu | – | 0.7981 | – | – | 0.5726 (C95800 NAB) | 0.6853 | 43,588, 54 (4) |
| 21 | flaime_al | – | 0.9006 | – | – | 0.7708 (Al-Mn-Cr-Zr) | 0.8357 | 53,193, 70 (3) |
| 21 | onr_cu | – | 0.7766 | – | – | 0.6032 (C95800 NAB) | 0.6899 | 38,990, 85 (6) |
| 22 | flaime_al | – | 0.8937 | – | – | 0.7820 (Al-Mn-Cr-Zr) | 0.8379 | 53,372, 71 (2) |
| 22 | onr_cu | – | 0.7883 | – | – | 0.6084 (C95800 NAB) | 0.6983 | 43,692, 72 (4) |
| 23 | flaime_al | – | 0.8920 | – | – | 0.7517 (Al-Mn-Cr-Zr) | 0.8218 | 53,061, 56 (3) |
| 23 | onr_cu | – | 0.7699 | – | – | 0.5657 (C95800 NAB) | 0.6678 | 39,727, 66 (4) |
| 24 | flaime_al | – | 0.8740 | – | – | 0.7720 (Al-Mn-Cr-Zr) | 0.8230 | 52,968, 62 (4) |
| 24 | onr_cu | – | 0.7758 | – | – | 0.6018 (C95800 NAB) | 0.6888 | 43,420, 68 (4) |
| 25 | flaime_al | – | 0.8828 | – | – | 0.7850 (Al-Mn-Cr-Zr) | 0.8339 | 53,089, 66 (3) |
| 25 | onr_cu | – | 0.7780 | – | – | 0.5591 (C95800 NAB) | 0.6685 | 41,925, 69 (4) |
| 26 | flaime_al | – | 0.8997 | – | – | 0.7982 (Al-Mn-Cr-Zr) | 0.8489 | 53,306, 46 (2) |
| 26 | onr_cu | – | 0.7823 | – | – | 0.6418 (C95800 NAB) | 0.7120 | 42,003, 62 (4) |
| 27 | flaime_al | – | 0.9063 | – | – | 0.7829 (Al-Mn-Cr-Zr) | 0.8446 | 53,427, 55 (2) |
| 27 | onr_cu | – | 0.7782 | – | – | 0.5463 (C95800 NAB) | 0.6622 | 43,457, 57 (4) |
| 28 | flaime_al | – | 0.8861 | – | – | 0.7491 (Al-Mn-Cr-Zr) | 0.8176 | 53,292, 44 (2) |
| 28 | onr_cu | – | 0.7860 | – | – | 0.6364 (C95800 NAB) | 0.7112 | 43,211, 78 (4) |
| 29 | flaime_al | – | 0.9040 | – | – | 0.7856 (Al-Mn-Cr-Zr) | 0.8448 | 53,400, 50 (2) |
| 29 | onr_cu | – | 0.7695 | – | – | 0.6015 (C95800 NAB) | 0.6855 | 40,688, 52 (4) |
| 30 | flaime_al | – | 0.8840 | – | – | 0.7881 (Al-Mn-Cr-Zr) | 0.8361 | 53,392, 45 (2) |
| 30 | onr_cu | – | 0.7918 | – | – | 0.6220 (C95800 NAB) | 0.7069 | 43,368, 62 (4) |
| 31 | flaime_al | – | 0.9408 | – | – | 0.7194 (Al-Mn-Cr-Zr) | 0.8301 | 53,408, 54 (2) |
| 31 | onr_cu | – | 0.7834 | – | – | 0.5723 (C95800 NAB) | 0.6779 | 41,326, 66 (4) |

**Runs above their seed's oracle:** new oracle 0 of 100 run-campaigns (largest best/oracle 0.9699); round 7's oracle 1 of 100.

Above round 7's oracle: issue 605 vertical gpbo7 s1 flaime_al 0.8629 > 0.8252.

**The oracle's scoring against the runs'.** Each run's best part, scored the oracle's way (a lot atomized at the true liquidus plus the part's own true superheat, within 50-250 K, at its own settings), is within 0.0006 of what the run recorded (55 parts; largest shortfall -0.0003, round 8 vertical gpbo s1, true superheat 214.15 K). The runs' designs are among the search's starts.

Round 8's stopped run (vertical_gpbo7_s1, flaime_al, no row): of its 339 tested designs, the 12 best measured score at most 0.8204 in truth at any melt from -50 to 350 K true superheat.
