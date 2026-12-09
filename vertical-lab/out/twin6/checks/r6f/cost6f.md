# Round 6f: what each GP arm's suggestions cost, uncapped

Made 2026-12-09T16:26:22Z by `python -m twin.opt.think6_cost` (`twin/opt/think6_cost.py`), from `think6.LAWS` (seconds on the reference machine: one core of an AMD EPYC 9V74 (a GitHub-hosted runner, 4 vCPUs), round 6's pin (TWIN_PIN=portable: one thread for OpenMP, OpenBLAS and MKL); torch 2.15.0 (CPU), BoTorch 0.18.1, gpytorch 1.15.2; JAX 0.9.2 in float32 (BoTorch's default) for the SAAS GP's NUTS, pinned to one CPU). One run of each arm: the hours its suggestions take on that machine, which the lab waits for (`think`) and the run spends computing, uncapped (round 6f) and capped (round 6e's rule: a GP stops changing past its cap). Everything is simulated.

| arm | lab | horizon | SAAS threshold | think h (uncapped) | of which fits | rebuilds | NUTS | decisions | think h (capped) | extra h | rows at the end | SAAS switched |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gpbo | vertical | 2y |  | 0.2 | 0.0 | 0.0 | 0.0 | 0.2 | 0.2 | 0.0 | al 238; cu 216 | - |
| gpbo | vertical | 5y |  | 34.2 | 32.3 | 0.2 | 0.0 | 1.7 | 1.3 | 32.9 | al 1,950; cu 502 | - |
| gpbo | vertical | 10y |  | 2,839.1 | 2,745.7 | 16.5 | 0.0 | 76.9 | 3.0 | 2,836.2 | al 5,924; cu 956 | - |
| gpbo | conventional | 2y |  | 0.2 | 0.0 | 0.0 | 0.0 | 0.2 | 0.2 | 0.0 | al 196; cu 7 | - |
| gpbo | conventional | 5y |  | 0.7 | 0.1 | 0.0 | 0.0 | 0.6 | 0.7 | 0.0 | al 500; cu 19 | - |
| gpbo | conventional | 10y |  | 3.8 | 2.4 | 0.0 | 0.0 | 1.4 | 1.6 | 2.2 | al 1,019; cu 44 | - |
| saasbo | vertical | 2y | 0.5 h | 4.1 | 0.0 | 0.0 | 4.0 | 0.1 | 4.1 | 0.0 | al 238; cu 216 | - |
| saasbo | vertical | 5y | 0.5 h | 172.1 | 30.9 | 0.2 | 137.2 | 3.9 | 50.2 | 122.0 | al 1,950; cu 502 | al n = 898 (day 1295) |
| saasbo | vertical | 10y | 0.5 h | 3,088.6 | 2,740.7 | 16.5 | 247.0 | 84.3 | 75.3 | 3,013.2 | al 5,924; cu 956 | al n = 898 (day 1295); cu n = 936 (day 3568) |
| saasbo | vertical | 2y | 0.25 h | 4.1 | 0.0 | 0.0 | 4.0 | 0.1 | 4.1 | 0.0 | al 238; cu 216 | - |
| saasbo | vertical | 5y | 0.25 h | 98.4 | 31.6 | 0.2 | 63.6 | 3.0 | 50.2 | 48.2 | al 1,950; cu 502 | al n = 691 (day 1194) |
| saasbo | vertical | 10y | 0.25 h | 2,940.2 | 2,744.6 | 16.5 | 99.2 | 80.0 | 75.3 | 2,864.9 | al 5,924; cu 956 | al n = 691 (day 1194); cu n = 727 (day 2730) |
| saasbo | vertical | 2y | 1 h | 4.1 | 0.0 | 0.0 | 4.0 | 0.1 | 4.1 | 0.0 | al 238; cu 216 | - |
| saasbo | vertical | 5y | 1 h | 356.7 | 28.1 | 0.2 | 322.2 | 6.2 | 50.2 | 306.6 | al 1,950; cu 502 | al n = 1,159 (day 1464) |
| saasbo | vertical | 10y | 1 h | 3,285.7 | 2,739.9 | 16.5 | 442.2 | 87.1 | 75.3 | 3,210.4 | al 5,924; cu 956 | al n = 1,159 (day 1464) |
| saasbo | conventional | 2y | 0.5 h | 0.9 | 0.0 | 0.0 | 0.9 | 0.0 | 0.9 | 0.0 | al 196; cu 7 | - |
| saasbo | conventional | 5y | 0.5 h | 10.2 | 0.0 | 0.0 | 9.4 | 0.8 | 10.2 | 0.0 | al 500; cu 19 | - |
| saasbo | conventional | 10y | 0.5 h | 74.2 | 1.0 | 0.0 | 67.7 | 5.4 | 21.6 | 52.5 | al 1,019; cu 44 | al n = 898 (day 3224) |
| bofn3 | vertical | 2y |  | 43.7 | 3.5 | 5.4 | 0.0 | 34.8 | 7.1 | 36.6 | al print 1,957; cu ded 2,735 | - |
| bofn3 | vertical | 5y |  | 703.9 | 72.3 | 206.9 | 0.0 | 424.7 | 19.5 | 684.4 | al print 4,896; cu ded 6,841 | - |
| bofn3 | vertical | 10y |  | 7,044.2 | 544.8 | 3,297.8 | 0.0 | 3,201.6 | 41.8 | 7,002.4 | al print 9,793; cu ded 13,682 | - |
| bofn3 | conventional | 2y |  | 0.8 | 0.0 | 0.0 | 0.0 | 0.8 | 0.8 | 0.0 | al print 270; cu ded 90 | - |
| bofn3 | conventional | 5y |  | 2.3 | 0.0 | 0.0 | 0.0 | 2.3 | 2.1 | 0.2 | al print 675; cu ded 225 | - |
| bofn3 | conventional | 10y |  | 7.1 | 0.2 | 0.2 | 0.0 | 6.8 | 4.4 | 2.8 | al print 1,351; cu ded 450 | - |
| pkgfn3 | vertical | 2y |  | 66.9 | 3.5 | 5.6 | 0.0 | 57.8 | 8.2 | 58.7 | al print 1,611; cu ded 3,000 | - |
| pkgfn3 | vertical | 5y |  | 983.2 | 66.0 | 213.4 | 0.0 | 703.8 | 24.3 | 958.9 | al print 4,030; cu ded 7,504 | - |
| pkgfn3 | vertical | 10y |  | 8,995.2 | 497.1 | 3,403.3 | 0.0 | 5,094.8 | 54.1 | 8,941.1 | al print 8,059; cu ded 15,008 | - |
| pkgfn3 | conventional | 2y |  | 0.1 | 0.0 | 0.0 | 0.0 | 0.1 | 0.1 | 0.0 | al print 252; cu ded 90 | - |
| pkgfn3 | conventional | 5y |  | 1.0 | 0.0 | 0.0 | 0.0 | 0.9 | 0.7 | 0.3 | al print 630; cu ded 225 | - |
| pkgfn3 | conventional | 10y |  | 5.5 | 0.2 | 0.1 | 0.0 | 5.2 | 1.8 | 3.7 | al print 1,261; cu ded 450 | - |
| bofn3_saas | vertical | 2y | 0.5 h | 1,253.9 | 5.0 | 5.2 | 1,208.9 | 34.8 | 45.1 | 1,208.8 | al print 1,957; cu ded 2,735 | al print n = 896 (day 334); cu ded n = 925 (day 247); cu pip n = 944 (day 306); cu screen n = 946 (day 355) |
| bofn3_saas | vertical | 5y | 0.5 h | 1,913.5 | 61.3 | 206.8 | 1,220.6 | 424.7 | 69.2 | 1,844.2 | al print 4,896; cu ded 6,841 | al print n = 896 (day 334); cu ded n = 925 (day 247); cu pip n = 944 (day 306); cu screen n = 946 (day 355) |
| bofn3_saas | vertical | 10y | 0.5 h | 8,273.3 | 463.7 | 3,298.3 | 1,309.8 | 3,201.6 | 95.5 | 8,177.9 | al print 9,793; cu ded 13,682 | al print n = 896 (day 334); cu ded n = 925 (day 247); cu pip n = 944 (day 306); cu screen n = 946 (day 355) |
| bofn3_saas | conventional | 2y | 0.5 h | 9.3 | 0.0 | 0.0 | 8.5 | 0.8 | 9.3 | 0.0 | al print 270; cu ded 90 | - |
| bofn3_saas | conventional | 5y | 0.5 h | 104.6 | 0.0 | 0.0 | 102.3 | 2.3 | 18.2 | 86.4 | al print 675; cu ded 225 | - |
| bofn3_saas | conventional | 10y | 0.5 h | 294.6 | 0.2 | 0.1 | 287.5 | 6.8 | 27.9 | 266.7 | al print 1,351; cu ded 450 | al print n = 894 (day 2416) |

Rows at the end: GP-BO's and SAASBO's GP (results), or a network's largest node. Decisions: acquisitions (GP-BO, SAASBO) or the network's decisions. BOFN-SAAS: BOFN's rates and decisions with a SAAS GP on its print, section and pip nodes (aluminum) and ded, pip and screen nodes (copper), its decisions at BOFN's law (a lower bound); capped, its nodes stop at the networks' cap.

