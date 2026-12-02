# Closed data vs. open data (issue #380, round 2, part 4)

Sterling asked to "consider from the angle of what is closed vs. open … through the lens of data, closed data vs.
open data". This folder does that with six pre-registered tests (H12–H17). Read [`FINDINGS.md`](FINDINGS.md) first;
the hypotheses, frames, classes and bars were fixed beforehand in [`PREREGISTRATION.md`](PREREGISTRATION.md)
(committed in [`451c55e`](https://github.com/vertical-cloud-lab/byu-vcl/commit/451c55e) before any data was fetched).

## Pipeline

Run from this folder with the Python 3.12 venv described in [`../README.md`](../README.md) (plus `beautifulsoup4`,
`lxml` and `curl_cffi`, as for part 2).

| Step | Script or rules | Output |
| --- | --- | --- |
| H12. The 1,000 most-liked Hugging Face datasets and their owners' profiles (public API, 2026-12-02) | `scripts/hf_harvest.py` | `data/c_datasets.csv`, `data/c_owners.csv`, `data/c_harvest_log.json` |
| H12. Classify the 338 organizations (rules: [`classify_rules_data.md`](classify_rules_data.md)), four agents, blind to finances | by hand (agents) | `data/c_classify/output_*.csv` |
| H13. Epoch AI's notable-models database (2026-12-02), science domains; every named training dataset classed by access | `scripts/h13_epoch.py` | `data/d_epoch/` |
| H14. robots.txt of 107 hosts, live and from the Wayback Machine (2023-06, 2024-06, 2025-06) | `scripts/robots_txt.py` | `data/e_robots.csv`, `data/e_robots_snapshots.jsonl.gz` |
| H15–H17. Sourced tables (rules: [`research_rules.md`](research_rules.md)), research agents; the group revenue of the three divisions in H15, added by hand for a sensitivity | by hand (agents) | `data/f_licensing.csv`, `data/f_group_revenue.csv`, `data/g_companies_*.csv`, `data/g_exclusions_*.csv`, `data/h_budgets.csv` |
| Analysis and figures | `scripts/part4_analysis.py`, `scripts/part4_figures.py` | `data/h1x_*.csv`, `data/results_summary.json`, `figures/` |
| Edison: two literature questions, and blind audits of the H12 and H16 classifications | `../scripts/edison_submit.py`, `../scripts/edison_fetch.py`, `../scripts/edison_files.py`; `scripts/audit_prep.py` draws the samples (for H16, the random 30 and the six largest companies not drawn, mixed together; `data/g_audit_sample_key.csv` records which is which), and `scripts/audit_compare.py` (H12) and `scripts/audit_compare_h16.py` (H16) compare the classes | `../edison/inv_data_*`, `data/c_classify/audit_comparison.csv`, `data/h12_audit_summary.json`, `data/g_audit_comparison.csv`, `data/h16_audit_summary.json` |

The two literature tasks also left PaperQA document indexes in Edison's storage (Python pickles of 93 MB and 81 MB
holding chunks of the papers' full text). They are not committed: the text is copyrighted, this repository is public,
and loading a pickle runs code. `edison_files.py` downloads them again from the task ids in `_task_ids.json`; the
`_listing.json` in each task's folder records that they exist. The H16 audit likewise downloaded two publishers' supplements
while checking releases, the AlphaFold 3 paper's PoseBusters archive (122 MB) and the Chroma paper's supplementary
PDF (32 MB). They are left out for the same reason, and the first is over GitHub's 100 MB file limit;
`edison_files.py inv_data_policy_audit` fetches them again.

The Wayback Machine refuses clients that ask too fast, so `robots_txt.py` asks it one request at a time, five
seconds apart, and caches every answer in `/tmp/robots_cache.jsonl` so a restart doesn't ask again. Hugging Face
likes and downloads, Epoch's database and live robots.txt files all change; the dates above are when they were read.
