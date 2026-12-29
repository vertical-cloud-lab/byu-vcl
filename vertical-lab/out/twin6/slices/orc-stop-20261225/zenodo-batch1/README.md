# Vertical-lab digital twin, round 6, on BYU's ORC cluster: raw data (batch 1)

Raw outputs of the round-6 digital-twin campaigns of the BYU Vertical Cloud Lab, simulated on BYU's ORC cluster
from December 2026 (vertical-cloud-lab/byu-vcl, PR 427; plans in `vertical-lab/out/twin6/slices/`). Everything
here is simulated: no laboratory measurement is involved.

**Caveat (issue 591, found 24 December 2026).** These runs used planners with two bugs: none of the Bayesian-
optimization planners optimized its acquisition function, and the GP-BO and SAASBO planners kept failed designs
as pending forever. Results from these runs describe those planners, bugs included.

## This batch

1. **All 12 plans' records**, one bundle a plan (`zen-<plan>-records.20261225T072023Z.tar.zst`, and
   `zen-r6g_arms-records.20261225T094854Z.tar.zst`), with files under `<plan>/job-<k>/` and `<plan>/plan/`: each finished
   run's row (`runs/*.jsonl`) and event log (`events/*.json`), the rows staged for collection, SAAS timing rows
   (`saas/timings.d/*.jsonl`), errors files, every wave's `ids.log` and GP check (`gpcheck.json`), every Slurm
   log, the plan file, the keep index (sha256 of every save kept on ORC) and one `PROVENANCE.json` per job
   (commit, image, environment lock, every Slurm task with node, times, state and peak memory).
   Plans: tier1b_orc, bound_max, decade_pkgfn3, decade_bofn3, saas_orc, saas_max, saas_bofn, tier2_orc, tier3_orc,
   tier4_orc, tier5_orc, and r6g_arms job 3 (packed after its run s10 finished on 25 December, so its row and event log are here). Left out: the 136 staged copies of event logs (`stage/events/`), each identical (sha256)
   to the run's `events/` copy here; they are kept in the lab's Box and OneDrive copies.
2. **Every kept save of `saas_orc`** (`zen-saas_orc-saves.20261225T073742Z.tar.zst`, 167 saves, under
   `saas_orc/job-<k>/checkpoints/<run>/`): the SAASBO and
   GP-BO arms, saved at the end of each one-day compute wave. A save holds the whole twin at that simulated day
   (campaign histories, policies and their fitted GP models, random-generator states), so a run can be resumed or
   read back from it.

## Formats

- Bundles are tar archives compressed with zstd (`tar --zstd -xf <bundle>`).
- Event logs are plain JSON. On ORC they are `.json.xz`; the content is byte-identical (`raw_sha256`).
- Saves are `.ckpt.zst`: the pickled checkpoint (cloudpickle, `twin/ckpt6.py` format 1), zstd-compressed. On ORC
  they are `.ckpt.xz` with the same decompressed bytes (`raw_sha256` in the manifest). To load one, check out the
  plan's commit (engine `twin/` at `8a547b595f9508f937ffcf9c49fd9e0c0df64ddc`), then
  `pickle.loads(zstandard.ZstdDecompressor().decompress(open(path, "rb").read()))`, or turn it back into the
  engine's own format with `zstd -d x.ckpt.zst -o x.ckpt && xz -1 x.ckpt` and use `twin.ckpt6.load`.
- Home paths and the cluster username were replaced, with the same number of characters, in every file (paths in
  the saves read `/home/_______/...`), so each save still loads. Short compute-node names (`m12-1-5` and so on)
  are kept.

## MANIFEST.csv

One row per file: `kind` bundle (a file in this record), member (a file inside a bundle) or doc. A record holds at
most 100 files, so the per-job bundles kept in the lab's Box and OneDrive copies are merged here, one bundle a plan. `sha256` is of
the file as stored here; `raw_sha256` of a re-wrapped member's decompressed content; `orc_sha256` of the original
file on ORC; `source_bundle` names the bundle (or, for a merged bundle, the bundles, separated by `; `) it was re-wrapped from, which is also kept, unchanged, in the
lab's Box and OneDrive (its sha256 in `source_bundle_sha256`). Later batches add more saves to this record.
