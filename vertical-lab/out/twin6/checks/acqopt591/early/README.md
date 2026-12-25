# The first `gpbo_ga` run, before two fixes

One year of the automated lab (round 6c, generous stock, seed 0) with `gpbo_ga` as of commit
[`c361513`](https://github.com/vertical-cloud-lab/byu-vcl/commit/c361513): uniform space-filling designs before the
first results that differ, and no distance rule. Its row is
`row_r6c_vertical_parallel_gpbo_ga_generous_s0_d365.pkl.xz` (2,814 s on a shared AMD EPYC 7763), and its decision
logs are in `logs/` (`TWIN_ACQOPT_LOG`). Everything is simulated.

It showed two problems, both fixed in the code the study and the paired campaigns use:

1. **The start.** While every result is 0, the GP's EI carries no information. The uniform designs, heavier alloys
   than the old planner's cheapest picks, kept scoring 0: the first new alloy above 0 came at day 310. With the old
   planner's start, seed 0 has one at day 178. So `gpbo_ga` and `saasbo_ga` now run the old planner's own `propose`
   until results differ (`OLD_START`), and a paired run differs from the old planner only in the search.
2. **Near copies.** In 7 of the 25 decisions (days 313.9 to 324.7), two or three picks were closer than 0.08 in
   composition features, most at 0.000-0.016: one composition picked three times, with settings apart in the third
   decimal (log EI per dollar −8.576 three times; the GP's mean 0.883 against a best of 0.626, with 229 designs in
   flight). With the kriging believer, a design in flight that the GP rates above the best keeps an EI of about
   mean − best, so an exact search picks it again and again. Now every pick keeps 0.03 from designs tested or in
   flight and 0.08 from the decision's earlier picks (net3's `D_TAKEN`, `D_BATCH`), and the GA's seeds are moved just
   outside those balls first (`Domain.move_out`).

`net_logs_clustered/` holds the first `bofn3_ga` run's GA weeks (commit
[`217adb0`](https://github.com/vertical-cloud-lab/byu-vcl/commit/217adb0), conventional lab, seed 0, to day 207). Its
16 finalists a week were near copies too: median distance to the nearest finalist 0.002-0.04 in composition features,
where net3's batch rule is 0.08, so most of their CALPHAD calculations were wasted. Finalists now keep 0.08 from each
other and 0.03 from designs started, pending or calculated.
