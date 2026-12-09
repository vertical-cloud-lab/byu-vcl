# Round 6g: what each GP arm's suggestions cost, every GP bounded

Made 2026-12-09T22:57:50Z by `python -m twin.opt.think6_cost 6g` (`twin/opt/think6_cost.py`), from `think6.LAWS` (seconds on the reference machine: one core of an AMD EPYC 9V74 (a GitHub-hosted runner, 4 vCPUs), round 6's pin (TWIN_PIN=portable: one thread for OpenMP, OpenBLAS and MKL); torch 2.15.0 (CPU), BoTorch 0.18.1, gpytorch 1.15.2; JAX 0.9.2 in float32 (BoTorch's default) for the SAAS GP's NUTS, pinned to one CPU). One run of each arm: the hours its suggestions take on that machine, which the lab waits for (`think`) and the run spends computing, with round 6g's bound (a default GP fits on all its rows until a suggestion that refits it would take longer than the threshold, then on that many rows: `think6.bound_rows`) at the grid's 0.5 h and, for the automated lab's GP-BO, BOFN and pKGFN, at 0.1, 0.25, 1 h; beside each, the same arm unbounded (round 6f's). Everything is simulated.

| arm | lab | horizon | SAAS threshold | bound | think h | of which fits | rebuilds | NUTS | decisions | unbounded (6f) | rows at the end | bounded (n, day, rows kept) | SAAS switched |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gpbo | vertical | 2y |  | 0.5 h | 0.2 | 0.0 | 0.0 | 0.0 | 0.2 | 0.2 | al 238; cu 216 | - | - |
| gpbo | vertical | 2y |  | 0.1 h | 0.2 | 0.0 | 0.0 | 0.0 | 0.2 | 0.2 | al 238; cu 216 | - | - |
| gpbo | vertical | 2y |  | 0.25 h | 0.2 | 0.0 | 0.0 | 0.0 | 0.2 | 0.2 | al 238; cu 216 | - | - |
| gpbo | vertical | 2y |  | 1 h | 0.2 | 0.0 | 0.0 | 0.0 | 0.2 | 0.2 | al 238; cu 216 | - | - |
| gpbo | vertical | 5y |  | 0.5 h | 34.2 | 32.3 | 0.2 | 0.0 | 1.7 | 34.2 | al 1,950; cu 502 | - | - |
| gpbo | vertical | 5y |  | 0.1 h | 23.9 | 22.3 | 0.1 | 0.0 | 1.4 | 34.2 | al 1,950; cu 502 | al n = 1,408, day 1564, 1,407 | - |
| gpbo | vertical | 5y |  | 0.25 h | 34.1 | 32.2 | 0.2 | 0.0 | 1.7 | 34.2 | al 1,950; cu 502 | al n = 1,912, day 1802, 1,911 | - |
| gpbo | vertical | 5y |  | 1 h | 34.2 | 32.3 | 0.2 | 0.0 | 1.7 | 34.2 | al 1,950; cu 502 | - | - |
| gpbo | vertical | 10y |  | 0.5 h | 533.3 | 514.1 | 3.1 | 0.0 | 16.1 | 2,839.1 | al 5,924; cu 956 | al n = 2,409, day 2037, 2,408 | - |
| gpbo | vertical | 10y |  | 0.1 h | 128.9 | 122.7 | 0.8 | 0.0 | 5.5 | 2,839.1 | al 5,924; cu 956 | al n = 1,408, day 1564, 1,407 | - |
| gpbo | vertical | 10y |  | 0.25 h | 292.6 | 281.0 | 1.7 | 0.0 | 9.8 | 2,839.1 | al 5,924; cu 956 | al n = 1,912, day 1802, 1,911 | - |
| gpbo | vertical | 10y |  | 1 h | 942.0 | 909.6 | 5.5 | 0.0 | 26.9 | 2,839.1 | al 5,924; cu 956 | al n = 3,035, day 2325, 3,034 | - |
| gpbo | conventional | 2y |  | 0.5 h | 0.2 | 0.0 | 0.0 | 0.0 | 0.2 | 0.2 | al 196; cu 7 | - | - |
| gpbo | conventional | 5y |  | 0.5 h | 0.7 | 0.1 | 0.0 | 0.0 | 0.6 | 0.7 | al 500; cu 19 | - | - |
| gpbo | conventional | 10y |  | 0.5 h | 3.8 | 2.4 | 0.0 | 0.0 | 1.4 | 3.8 | al 1,019; cu 44 | - | - |
| saasbo | vertical | 2y | 0.5 h | 0.5 h | 4.1 | 0.0 | 0.0 | 4.0 | 0.1 | 4.1 | al 238; cu 216 | - | - |
| saasbo | vertical | 5y | 0.5 h | 0.5 h | 172.1 | 30.9 | 0.2 | 137.2 | 3.9 | 172.1 | al 1,950; cu 502 | - | al n = 898 (day 1295) |
| saasbo | vertical | 10y | 0.5 h | 0.5 h | 784.5 | 510.8 | 3.1 | 247.0 | 23.6 | 3,088.6 | al 5,924; cu 956 | al n = 2,409, day 2037, 2,408 | al n = 898 (day 1295); cu n = 936 (day 3568) |
| saasbo | vertical | 2y | 0.25 h | 0.5 h | 4.1 | 0.0 | 0.0 | 4.0 | 0.1 | 4.1 | al 238; cu 216 | - | - |
| saasbo | vertical | 5y | 0.25 h | 0.5 h | 98.4 | 31.6 | 0.2 | 63.6 | 3.0 | 98.4 | al 1,950; cu 502 | - | al n = 691 (day 1194) |
| saasbo | vertical | 10y | 0.25 h | 0.5 h | 634.4 | 512.9 | 3.1 | 99.2 | 19.2 | 2,940.3 | al 5,924; cu 956 | al n = 2,409, day 2037, 2,408 | al n = 691 (day 1194); cu n = 727 (day 2730) |
| saasbo | vertical | 2y | 1 h | 0.5 h | 4.1 | 0.0 | 0.0 | 4.0 | 0.1 | 4.1 | al 238; cu 216 | - | - |
| saasbo | vertical | 5y | 1 h | 0.5 h | 356.7 | 28.1 | 0.2 | 322.2 | 6.2 | 356.7 | al 1,950; cu 502 | - | al n = 1,159 (day 1464) |
| saasbo | vertical | 10y | 1 h | 0.5 h | 979.9 | 508.2 | 3.1 | 442.2 | 26.3 | 3,285.7 | al 5,924; cu 956 | al n = 2,409, day 2037, 2,408 | al n = 1,159 (day 1464) |
| saasbo | conventional | 2y | 0.5 h | 0.5 h | 0.9 | 0.0 | 0.0 | 0.9 | 0.0 | 0.9 | al 196; cu 7 | - | - |
| saasbo | conventional | 5y | 0.5 h | 0.5 h | 10.1 | 0.0 | 0.0 | 9.2 | 0.8 | 10.1 | al 500; cu 19 | - | - |
| saasbo | conventional | 10y | 0.5 h | 0.5 h | 72.9 | 1.0 | 0.0 | 66.5 | 5.4 | 72.9 | al 1,019; cu 44 | - | al n = 898 (day 3224) |
| bofn3 | vertical | 2y |  | 0.5 h | 36.1 | 2.8 | 3.5 | 0.0 | 29.9 | 43.7 | al print 1,957; cu ded 2,735 | al print day 701, 1,878; cu ded day 444, 1,661; cu pip day 539, 1,661; cu screen day 713, 1,898 | - |
| bofn3 | vertical | 2y |  | 0.1 h | 21.2 | 1.2 | 1.2 | 0.0 | 18.8 | 43.7 | al print 1,957; cu ded 2,735 | al print day 404, 1,081; cu ded day 258, 964; cu pip day 313, 964; cu screen day 413, 1,100 | - |
| bofn3 | vertical | 2y |  | 0.25 h | 29.5 | 2.1 | 2.3 | 0.0 | 25.1 | 43.7 | al print 1,957; cu ded 2,735 | al print day 554, 1,483; cu ded day 351, 1,315; cu pip day 427, 1,315; cu screen day 564, 1,502 | - |
| bofn3 | vertical | 2y |  | 1 h | 41.3 | 3.4 | 4.7 | 0.0 | 33.2 | 43.7 | al print 1,957; cu ded 2,735 | cu ded day 560, 2,097; cu pip day 680, 2,097 | - |
| bofn3 | vertical | 5y |  | 0.5 h | 148.6 | 8.9 | 16.3 | 0.0 | 123.3 | 703.9 | al print 4,896; cu ded 6,841 | al print day 701, 1,878; cu ded day 444, 1,661; cu pip day 539, 1,661; cu screen day 713, 1,898 | - |
| bofn3 | vertical | 5y |  | 0.1 h | 70.4 | 2.6 | 4.0 | 0.0 | 63.8 | 703.9 | al print 4,896; cu ded 6,841 | al print day 404, 1,081; al atomize day 1351, 1,339; cu ded day 258, 964; cu pip day 313, 964; cu screen day 413, 1,100; cu imm_cond day 1817, 1,376 | - |
| bofn3 | vertical | 5y |  | 0.25 h | 106.3 | 5.3 | 8.9 | 0.0 | 92.1 | 703.9 | al print 4,896; cu ded 6,841 | al print day 554, 1,483; cu ded day 351, 1,315; cu pip day 427, 1,315; cu screen day 564, 1,502 | - |
| bofn3 | vertical | 5y |  | 1 h | 211.2 | 14.9 | 29.7 | 0.0 | 166.6 | 703.9 | al print 4,896; cu ded 6,841 | al print day 886, 2,375; cu ded day 560, 2,097; cu pip day 680, 2,097; cu screen day 900, 2,397 | - |
| bofn3 | vertical | 10y |  | 0.5 h | 377.4 | 14.9 | 40.1 | 0.0 | 322.4 | 7,044.2 | al print 9,793; cu ded 13,682 | al print day 701, 1,878; al atomize day 2360, 2,339; cu ded day 444, 1,661; cu pip day 539, 1,661; cu screen day 713, 1,898; cu imm_cond day 3146, 2,383 | - |
| bofn3 | vertical | 10y |  | 0.1 h | 171.4 | 4.1 | 9.2 | 0.0 | 158.1 | 7,044.2 | al print 9,793; cu ded 13,682 | al print day 404, 1,081; al atomize day 1351, 1,339; cu ded day 258, 964; cu pip day 313, 964; cu screen day 413, 1,100; cu imm_cond day 1817, 1,376; cu atomize day 2445, 1,376; cu tensile day 3036, 1,100 | - |
| bofn3 | vertical | 10y |  | 0.25 h | 266.1 | 8.6 | 21.3 | 0.0 | 236.2 | 7,044.2 | al print 9,793; cu ded 13,682 | al print day 554, 1,483; al atomize day 1860, 1,843; cu ded day 351, 1,315; cu pip day 427, 1,315; cu screen day 564, 1,502; cu imm_cond day 2486, 1,883; cu atomize day 3346, 1,883 | - |
| bofn3 | vertical | 10y |  | 1 h | 543.6 | 25.3 | 75.3 | 0.0 | 443.0 | 7,044.2 | al print 9,793; cu ded 13,682 | al print day 886, 2,375; al atomize day 2989, 2,963; cu ded day 560, 2,097; cu pip day 680, 2,097; cu screen day 900, 2,397 | - |
| bofn3 | conventional | 2y |  | 0.5 h | 0.8 | 0.0 | 0.0 | 0.0 | 0.8 | 0.8 | al print 270; cu ded 90 | - | - |
| bofn3 | conventional | 5y |  | 0.5 h | 2.3 | 0.0 | 0.0 | 0.0 | 2.3 | 2.3 | al print 675; cu ded 225 | - | - |
| bofn3 | conventional | 10y |  | 0.5 h | 7.1 | 0.2 | 0.2 | 0.0 | 6.8 | 7.1 | al print 1,351; cu ded 450 | - | - |
| pkgfn3 | vertical | 2y |  | 0.5 h | 51.7 | 2.5 | 2.9 | 0.0 | 46.3 | 66.9 | al print 1,611; cu ded 3,000 | cu ded day 402, 1,652; cu pip day 639, 1,652 | - |
| pkgfn3 | vertical | 2y |  | 0.1 h | 31.7 | 1.1 | 1.0 | 0.0 | 29.6 | 66.9 | al print 1,611; cu ded 3,000 | al print day 490, 1,081; cu ded day 232, 953; cu pip day 369, 953; cu screen day 508, 1,085 | - |
| pkgfn3 | vertical | 2y |  | 0.25 h | 43.2 | 1.8 | 2.0 | 0.0 | 39.4 | 66.9 | al print 1,611; cu ded 3,000 | al print day 672, 1,482; cu ded day 318, 1,305; cu pip day 505, 1,305; cu screen day 697, 1,488 | - |
| pkgfn3 | vertical | 2y |  | 1 h | 59.2 | 3.0 | 4.0 | 0.0 | 52.2 | 66.9 | al print 1,611; cu ded 3,000 | cu ded day 509, 2,088 | - |
| pkgfn3 | vertical | 5y |  | 0.5 h | 231.2 | 7.9 | 14.8 | 0.0 | 208.4 | 983.2 | al print 4,030; cu ded 7,504 | al print day 851, 1,878; cu ded day 402, 1,652; cu pip day 639, 1,652; cu screen day 883, 1,885 | - |
| pkgfn3 | vertical | 5y |  | 0.1 h | 111.9 | 2.3 | 3.7 | 0.0 | 105.9 | 983.2 | al print 4,030; cu ded 7,504 | al print day 490, 1,081; al atomize day 1283, 1,338; cu ded day 232, 953; cu pip day 369, 953; cu screen day 508, 1,085 | - |
| pkgfn3 | vertical | 5y |  | 0.25 h | 168.3 | 4.7 | 8.1 | 0.0 | 155.5 | 983.2 | al print 4,030; cu ded 7,504 | al print day 672, 1,482; al atomize day 1766, 1,843; cu ded day 318, 1,305; cu pip day 505, 1,305; cu screen day 697, 1,488 | - |
| pkgfn3 | vertical | 5y |  | 1 h | 318.4 | 13.1 | 26.6 | 0.0 | 278.7 | 983.2 | al print 4,030; cu ded 7,504 | al print day 1077, 2,376; cu ded day 509, 2,088; cu pip day 807, 2,088; cu screen day 1116, 2,384 | - |
| pkgfn3 | vertical | 10y |  | 0.5 h | 598.1 | 13.4 | 37.2 | 0.0 | 547.6 | 8,995.2 | al print 8,059; cu ded 15,008 | al print day 851, 1,878; al atomize day 2244, 2,341; cu ded day 402, 1,652; cu pip day 639, 1,652; cu screen day 883, 1,885; cu imm_cond day 3218, 2,358 | - |
| pkgfn3 | vertical | 10y |  | 0.1 h | 279.6 | 3.7 | 8.5 | 0.0 | 267.4 | 8,995.2 | al print 8,059; cu ded 15,008 | al print day 490, 1,081; al atomize day 1283, 1,338; cu ded day 232, 953; cu pip day 369, 953; cu screen day 508, 1,085; cu imm_cond day 1840, 1,348; cu atomize day 2549, 1,348; cu tensile day 2886, 1,085 | - |
| pkgfn3 | vertical | 10y |  | 0.25 h | 430.1 | 7.7 | 19.7 | 0.0 | 402.7 | 8,995.2 | al print 8,059; cu ded 15,008 | al print day 672, 1,482; al atomize day 1766, 1,843; cu ded day 318, 1,305; cu pip day 505, 1,305; cu screen day 697, 1,488; cu imm_cond day 2534, 1,857; cu atomize day 3512, 1,857 | - |
| pkgfn3 | vertical | 10y |  | 1 h | 839.0 | 22.9 | 69.6 | 0.0 | 746.4 | 8,995.2 | al print 8,059; cu ded 15,008 | al print day 1077, 2,376; al atomize day 2844, 2,968; cu ded day 509, 2,088; cu pip day 807, 2,088; cu screen day 1116, 2,384 | - |
| pkgfn3 | conventional | 2y |  | 0.5 h | 0.1 | 0.0 | 0.0 | 0.0 | 0.1 | 0.1 | al print 252; cu ded 90 | - | - |
| pkgfn3 | conventional | 5y |  | 0.5 h | 1.0 | 0.0 | 0.0 | 0.0 | 0.9 | 1.0 | al print 630; cu ded 225 | - | - |
| pkgfn3 | conventional | 10y |  | 0.5 h | 5.5 | 0.2 | 0.1 | 0.0 | 5.2 | 5.5 | al print 1,261; cu ded 450 | - | - |
| bofn3_saas | vertical | 2y | 0.5 h | 0.5 h | 1,245.5 | 3.4 | 3.3 | 1,208.9 | 29.9 | 1,253.9 | al print 1,957; cu ded 2,735 | al print day 701, 1,878; cu ded day 444, 1,661; cu pip day 539, 1,661; cu screen day 713, 1,898 | al print n = 896 (day 334); cu ded n = 925 (day 247); cu pip n = 944 (day 306); cu screen n = 946 (day 355) |
| bofn3_saas | vertical | 5y | 0.5 h | 0.5 h | 1,368.7 | 8.6 | 16.2 | 1,220.6 | 123.3 | 1,913.5 | al print 4,896; cu ded 6,841 | al print day 701, 1,878; cu ded day 444, 1,661; cu pip day 539, 1,661; cu screen day 713, 1,898 | al print n = 896 (day 334); cu ded n = 925 (day 247); cu pip n = 944 (day 306); cu screen n = 946 (day 355) |
| bofn3_saas | vertical | 10y | 0.5 h | 0.5 h | 1,686.6 | 14.5 | 39.9 | 1,309.8 | 322.4 | 8,273.3 | al print 9,793; cu ded 13,682 | al print day 701, 1,878; al atomize day 2360, 2,339; cu ded day 444, 1,661; cu pip day 539, 1,661; cu screen day 713, 1,898; cu imm_cond day 3146, 2,383 | al print n = 896 (day 334); cu ded n = 925 (day 247); cu pip n = 944 (day 306); cu screen n = 946 (day 355) |
| bofn3_saas | conventional | 2y | 0.5 h | 0.5 h | 9.3 | 0.0 | 0.0 | 8.5 | 0.8 | 9.3 | al print 270; cu ded 90 | - | - |
| bofn3_saas | conventional | 5y | 0.5 h | 0.5 h | 104.6 | 0.0 | 0.0 | 102.3 | 2.3 | 104.6 | al print 675; cu ded 225 | - | - |
| bofn3_saas | conventional | 10y | 0.5 h | 0.5 h | 294.6 | 0.2 | 0.1 | 287.5 | 6.8 | 294.6 | al print 1,351; cu ded 450 | - | al print n = 894 (day 2416) |

Rows at the end: GP-BO's and SAASBO's results, or a network's largest node, all of them (the GP fits on at most its bound's rows). Bounded: when its GP (GP-BO, SAASBO after its switch) or each network node passed the threshold, and the rows it keeps from then on. Decisions: acquisitions (GP-BO, SAASBO) or the network's decisions. BOFN-SAAS: BOFN's rates and decisions with a SAAS GP on its print, section and pip nodes (aluminum) and ded, pip and screen nodes (copper), its decisions at BOFN's law (a lower bound).

