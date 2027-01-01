"""PR 606, five years: the campaign's job list lives in ``../stage2/jobs_s2.py`` (the five-year campaign replaced
stage 2 there, with its ledger and resume machinery). This is the same command line, for the five-year folder:

    python out/twin6/checks/pilot606/y5/jobs_y5.py orc            # JSON: ORC's runs (name, lab, policy, seed, days,
                                                                  # screen, opts, mem_gb, cpus, gpu, est_cpu_h ...)
    python out/twin6/checks/pilot606/y5/jobs_y5.py table --groups wave1
    python out/twin6/checks/pilot606/y5/jobs_y5.py spec vertical_gpbo7_cal_s2

Everything it lists is simulated.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stage2"))
import jobs_s2  # noqa: E402

orc_jobs = jobs_s2.orc_jobs
all_jobs = jobs_s2.all_jobs

if __name__ == "__main__":
    jobs_s2.main(sys.argv[1:])
