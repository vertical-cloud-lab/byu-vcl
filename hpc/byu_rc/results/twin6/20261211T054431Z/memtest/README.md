# Does the image change the twin's memory?

`tier1b_orc` job 1's first run, `r6c_vertical_parallel_pkgfn3_generous_s0`, was run alone on one CPU with
`--hours 0.35`, once natively (job 16276946) and once in the image (job 16276947). Each had its own scratch
worktree at `dbcb303`, outside every plan. Both ran on an EPYC 7763.

| | stopped at | peak memory (`sacct` `MaxRSS`, the job's own processes) | checkpoint |
|---|---|---|---|
| native (RHEL 9, glibc 2.34) | day 301 | 1.07 GiB | 26.5 MB |
| image (glibc 2.43, `amd64v3`) | day 310 | 1.73 GiB | 44.9 MB |
| GitHub runner (Ubuntu 26.04, Xeon 8370C, the reference platform) | day 310 | 1.87 GiB (GNU `time`, [`runner.log`](runner.log)) | 44.9 MB |

The image and the runner reach the same day with the same checkpoint and about the same peak. Natively the run
leaves the reference trajectory, which is the GP check's failure: it reached day 301, with a smaller state. So the
image doesn't inflate memory. It reproduces the reference run, memory and all, and the network runs' memory is the
twin's own.

`memtest.sbatch`'s own sampler (the last line of each log, `max RSS KiB`) took the largest `python` process of the
user's on the node. That includes plan tasks sharing it, so its numbers are not this run's; the table uses `sacct`.
