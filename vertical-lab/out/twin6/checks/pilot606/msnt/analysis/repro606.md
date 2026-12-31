# Reproduction of the committed runs

Same code, seed and kappa as a run committed in digital-alloy-lab; "same" means the same spend sequence and the same best tested alloy after every purchase (to 1e-9).

| Method here | Committed as | kappa | Runs compared | Same | Different (final best here / committed) |
|---|---|---|---|---|---|
| ax_bo | pr656 `ax_ei` | 0 | 12 | 1 | s0: 0.3896 / 0.4248 (24 vs 24 rows); s1: 0.3720 / 0.2635 (24 vs 24 rows); s10: 0.1997 / 0.2357 (24 vs 24 rows); s11: 0.1932 / 0.1434 (24 vs 24 rows); s2: 0.3962 / 0.4315 (24 vs 24 rows); s3: 0.3019 / 0.2177 (24 vs 24 rows); s5: 0.3382 / 0.3891 (24 vs 24 rows); s6: 0.3629 / 0.2601 (24 vs 24 rows); s7: 0.2040 / 0.2042 (24 vs 24 rows); s8: 0.2153 / 0.1565 (24 vs 24 rows); s9: 0.3442 / 0.4142 (24 vs 24 rows) |
| ax_bo | pr656 `ax_ei` | 0.5 | 12 | 0 | s0: 0.4734 / 0.4672 (24 vs 24 rows); s1: 0.4252 / 0.4793 (24 vs 24 rows); s10: 0.3417 / 0.1741 (24 vs 24 rows); s11: 0.5026 / 0.4949 (24 vs 24 rows); s2: 0.4881 / 0.4955 (24 vs 24 rows); s3: 0.4942 / 0.4324 (24 vs 24 rows); s4: 0.2044 / 0.2044 (24 vs 24 rows); s5: 0.4802 / 0.5112 (24 vs 24 rows); s6: 0.4591 / 0.4684 (24 vs 24 rows); s7: 0.1999 / 0.2159 (24 vs 24 rows); s8: 0.1565 / 0.2167 (24 vs 24 rows); s9: 0.4411 / 0.5082 (24 vs 24 rows) |
| ax_bo | pr656 `ax_ei` | 1 | 20 | 0 | s0: 0.5904 / 0.5841 (24 vs 24 rows); s1: 0.6477 / 0.6383 (24 vs 24 rows); s10: 0.6635 / 0.6747 (24 vs 24 rows); s11: 0.6861 / 0.6833 (24 vs 24 rows); s12: 0.6434 / 0.6820 (24 vs 24 rows); s13: 0.6570 / 0.5753 (24 vs 24 rows); s14: 0.6801 / 0.6536 (24 vs 24 rows); s15: 0.6437 / 0.6478 (24 vs 24 rows); s16: 0.5870 / 0.5631 (24 vs 24 rows); s17: 0.6040 / 0.6575 (24 vs 24 rows); s18: 0.5739 / 0.5288 (24 vs 24 rows); s19: 0.6650 / 0.6611 (24 vs 24 rows); s2: 0.5323 / 0.5443 (24 vs 24 rows); s3: 0.6276 / 0.6161 (24 vs 24 rows); s4: 0.4918 / 0.3975 (24 vs 24 rows); s5: 0.5728 / 0.6703 (24 vs 24 rows); s6: 0.6119 / 0.6082 (24 vs 24 rows); s7: 0.2812 / 0.2931 (24 vs 24 rows); s8: 0.1557 / 0.1553 (24 vs 24 rows); s9: 0.6284 / 0.5734 (24 vs 24 rows) |
| bofn_reuse | pr656 `bofn_reuse_lib` | 1 | 1 | 0 | s0: 0.6931 / 0.6760 (31 vs 29 rows) |
| ei | pr652 `ei_nofloor` | 0 | 1 | 0 | s0: 0.4523 / 0.4701 (24 vs 24 rows) |
| ei | pr652 `ei_nofloor` | 1 | 11 | 0 | s0: 0.6599 / 0.6421 (24 vs 24 rows); s1: 0.5672 / 0.5645 (24 vs 24 rows); s10: 0.6692 / 0.6675 (24 vs 24 rows); s2: 0.6560 / 0.6539 (24 vs 24 rows); s3: 0.5207 / 0.4992 (24 vs 24 rows); s4: 0.3592 / 0.4739 (24 vs 24 rows); s5: 0.6305 / 0.6341 (24 vs 24 rows); s6: 0.6348 / 0.6029 (24 vs 24 rows); s7: 0.2289 / 0.2289 (24 vs 24 rows); s8: 0.0260 / 0.0260 (24 vs 24 rows); s9: 0.5966 / 0.5830 (24 vs 24 rows) |
| pkgfn_twin | pr652 `pkgfn` | 1 | 1 | 0 | s0: 0.5888 / 0.5490 (74 vs 70 rows) |
| random | pr656 `random_stored` | 0 | 12 | 12 | – |
| random | pr656 `random_stored` | 0.5 | 12 | 12 | – |
| random | pr656 `random_stored` | 1 | 20 | 20 | – |
| random | stored `random` | 1 | 20 | 20 | – |
| tiered | pr656 `tiered_lib` | 0 | 1 | 0 | s0: 0.4193 / 0.4317 (25 vs 26 rows) |
| tiered | pr656 `tiered_lib` | 0.5 | 1 | 0 | s0: 0.4511 / 0.4519 (25 vs 28 rows) |
| tiered | pr656 `tiered_lib` | 1 | 1 | 0 | s0: 0.4574 / 0.4588 (26 vs 27 rows) |
