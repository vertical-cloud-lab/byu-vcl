# Issue 593: the planner audit's count scripts

The tests are in `twin/tests/test_audit593*.py`; these scripts are the counts and fixed-model checks behind the numbers
the tests' docstrings and the issue's report quote. Run each from `vertical-lab/` with the pinned environment
(`out/twin6/requirements.txt`). They read only committed files (event logs in `out/twin6/events/`, run rows, the day-300
checkpoints in `out/twin6/checks/late/`) and run no campaign. The prefix says which reader wrote the script.

| Script | Finding | What it counts or checks |
|---|---|---|
| `obj_cu_objective.py` | OBJ-1 | copper planners' utility (reference rate 9.0) against the reported score (6.65), noise-free, 600 designs |
| `base_count_funnel_stream.py` | BASE-3 | copper designs the funnel made from its own screen against the HPC stream, seed 0 |
| `base_count_k_range.py` | SPACE-2 | designs made outside `k_range`, per arm |
| `base_atom_fail.py` | FAIR-1 | atomizer failure chance at random settings against the standard settings |
| `gpbo_count_spacefill.py` | GP-3 | GP-BO designs started before its 4th result, and what they found |
| `gpbo_fixed_model_ei.py` | GP-6 | incumbent, the 1e-12 clamp and EI per dollar on fixed GP-BO models |
| `gpbo_saas_ei.py` | GP-5 | SAASBO's moment-matched EI against EI averaged over the NUTS draws |
| `net_count_node_rows.py` (`.out`, `net_count_twin3b.out`, `net_count_twin5.out`) | NET-1 | the day each network node passed its 300-row cap and froze |
| `net_ckpt_inspect2.py` | NET-1, NET-2 | rows held by the frozen GPs in the day-300 checkpoints |
| `net_atom_cv.py` | NET-2 | the atomize node's cross-validated R² fed the registered settings against the lot's own |
| `net_kg_counts.py`, `net_kg_baseline.py`, `net_kg_noise.py` | NET-3, NET-5 | how often pKGFN's KG is zero and falls back to BOFN's rule; KG's Monte Carlo bias |
| `net_pending_check.py` | checked correct | every BOFN/pKGFN pending entry has a queued result (day-300 checkpoints) |
| `net_starts_by_arm.py` | fairness | designs started per arm |
| `engine_count_logs.py` (`engine_counts_summary.txt`) | ENG-3, ENG-4, ENG-6, ENG-7 | per-run counts from 271 event logs: held results, atomizer hours, pending, refusals |
| `engine_atom_mismatch.py` (`engine_mismatch_conv_pkgfn3_r6g.txt`) | ENG-1 | lots made at other settings than their design's registered ones (short runs) |
| `parts_*.py` | P6-1 to P6-7 | parts6 counts and probes; pass a PR 580 or 589 checkout's `vertical-lab` (or its `out/parts6/runs/runs.jsonl`) as the first argument |

**Correction from the second reader (parts6).** `parts_count_lots.py` counts `max(lots - bars sets, 0)` per run, which
hides pKGFN's lost lots (it puts several bars sets on one lot), so its "pKGFN 0-2 %" is wrong. Counted by lot id
(seed-level spot checks), lots that never became a bars set: BOFN 62-75 %, pKGFN 21-44 %, StdGP 11 %.
`base_atom_fail.py` uses the nominal superheat; through the engine's liquidus the aluminum ratio is 1.16x, not 2.5x
(copper 1.9x holds).
