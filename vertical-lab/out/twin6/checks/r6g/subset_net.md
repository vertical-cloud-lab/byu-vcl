# Round 6g: which rows a network's node keeps

Both network studies together (`subset_net_bofn3.md`, `subset_net_pkgfn3.md`): 12 cases (a node output at half and a quarter of its rows), each rule ranked 1-6 among the six on the next results' RMSE and log density and on its mean's rank correlation with the full GP's; the mean rank, lower is better. Made by `subset.py --tally`. Everything is simulated.

| rule | RMSE | log density | rank corr. | all |
|---|---|---|---|---|
| half | 2.83 | 2.83 | 2.67 | 2.78 |
| newest | 2.75 | 2.58 | 4.33 | 3.22 |
| 6g_spread | 3.08 | 3.25 | 3.42 | 3.25 |
| 6g_both | 4.00 | 3.67 | 3.67 | 3.78 |
| random | 3.67 | 4.17 | 3.67 | 3.84 |
| 6g | 4.67 | 4.50 | 3.25 | 4.14 |

`half` is round 6e's cap rule at m: the newest half and a random half of the rest (gp.recent_rows). `6g` keeps the newest quarter, the best quarter of the rest and a space-filling half (gp.subset_rows, tail top), `6g_both` the best eighth and the worst eighth instead of the best quarter, `6g_spread` no best share (the newest quarter and a space-filling three quarters).
