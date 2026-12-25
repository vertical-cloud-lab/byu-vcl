# Copying the twin6 raw data off ORC (PR 427, ORC session 427-51741765495, 25 December 2026)

Built on PR 566's `twin_archive.py` (inventory, scrubbed per-job `tar.zst` bundles of at most 5 GB, a `PROVENANCE.json`
a job, `MANIFEST.csv`) and CLAUDE.md's "ORC provenance and archiving". Nothing on ORC was deleted or changed: the
packs read the plans and write only to this session's folder, `~/vcl_hpc/runs/427-51741765495/`.

## Rules used

- **Kept on Box** means Box's own SHA-1 of the stored file, returned by its upload API (the `files/content` or
  upload-session `commit` response), equals the local file's SHA-1, and that local file's sha256 equals the
  pack manifest's, which twin_archive.py computed on ORC. The Box link is upload-only, so nothing can be read back.
- **OneDrive** copies are **size-checked only**. Its request-files link returns no hash, and the upload session's
  item can't be read with that link (404). The size comes from the upload session's last response (201). Each
  ledger row also records the file's local quickXorHash, OneDrive's own hash, so anyone who can read the folder can
  check it later. Under Sterling's rule (a file is kept only when its sha256 matches there), OneDrive copies don't
  count as kept yet.
- Scrubbing: twin_archive.py replaces the username and home path (same length, so pickles still load) and the
  domain. Every SAAS save and every big save held the home path (pickled code locations), so each one in a bundle is
  a scrubbed copy; `orc_sha256` in the manifest is the original's. `scripts/zenscan.py` then decompressed every
  member of the public batch, saves included, and found no username, home path, domain, login host or e-mail.

## Measured

- Size: 1,956 kept saves, 869.7 GB, across the 11 plans at 11:43 UTC (plus r6g_arms's one save). The forecast was
  about 0.5 TB: `tier2_orc`–`tier5_orc` kept 483 saves (194 GB), and the six stopped plans grew. The first group
  (every file but the saves) packs to 0.74 GB.
- Speed: ORC → runner 40 MB/s with one `scp` stream, 199 MB/s with four. Runner → Box 24–44 MB/s; runner → OneDrive
  13–15 MB/s a stream, 23–25 MB/s with two. With Box and two OneDrive streams side by side the runner's uplink carries
  about 50–55 MB/s, so about 85–90 GB of saves an hour reaches both services (measured from the upload records).
  Repacking (decompress, scrub, recompress at xz preset 1) runs at about 2 GB of saves a minute on 16 CPUs, so it keeps
  ahead of the upload.

## Ledgers here

`packN.MANIFEST.csv` is each pack's manifest with the `box` and `onedrive` columns filled: every bundle, and every
file inside it (its sha256 on ORC as `orc_sha256` when the bundled copy is scrubbed). `uploads/*.jsonl` are the
uploader's own records (one line per file and service: local sha256, SHA-1 or quickXorHash, what the service
reported, batch and time).

| Pack (ORC job) | What | Bundles | GB | Saves | Box kept (SHA-1) | OneDrive size-checked |
| --- | --- | --- | --- | --- | --- | --- |
| `pack1` (`16710316`) | group 1: every file but the saves, 11 plans | 105 | 0.735 | 0 | 105 | 105 |
| `pack4` (`16711699`) | group 1 for `r6g_arms` (s10's plan), packed while s10 ran | 2 | 0.000 | 0 | 2 | 2 |
| `pack5` (`16713077`) | group 1 for `r6g_arms` after s10 finished | 2 | 0.001 | 0 | 2 | 2 |
| `pack2` (`16710707`) | group 2: every save of saas_orc, saas_max, saas_bofn to 07:36 UTC | 13 | 10.733 | 351 | 13 | 13 |
| `pack3g` (`16714465`) | group 2: the saas_max saves made since (to 11:14 UTC) | 2 | 0.104 | 5 | 2 | 2 |
| `pack3a` (`16711165`) | group 3: each stopped-plan run's newest save at 07:57 UTC | 20 | 52.257 | 80 | 20 | 20 |
| `pack3b` (`16712596`) | group 3: the saves the ended tasks made, to 09:21 UTC | 9 | 16.677 | 26 | 9 | 9 |
| `pack3c` (`16713291`) | group 3: decade_pkgfn3's last save (09:21 UTC) | 1 | 0.726 | 1 | 1 | 1 |
| `pack6` (`16713115`) | group 3: r6g_arms's day-1446 save (s10) | 1 | 0.382 | 1 | 1 | 1 |
| `pack3d` (`16713369`) | group 3: each tier3_orc and tier5_orc run's newest save | 24 | 34.639 | 81 | 24 | 24 |
| `pack3e` (`16713511`) | group 3: each tier4_orc run's newest save | 16 | 49.199 | 115 | 16 | 16 |
| `pack3f` (`16713944`) | group 3: each tier2_orc run's newest save | 21 | 64.019 | 157 | 21 | 21 |
| **total** | | 216 | 229.474 | 817 | 216 | 216 |

Each pack's own `MANIFEST.csv` went with it, to Box (SHA-1 checked) and OneDrive (size-checked), as
`packN-<stamp>.MANIFEST.csv`. `pack4` is r6g_arms's group 1 packed while s10 was still running; `pack5` repacks it
with s10's row, event log and final Slurm log. Both stay on Box and OneDrive. Every bundle of every pack is on both services.

**What a later session resumes from:** [`saves_copy_status.csv`](saves_copy_status.csv), one row per save kept on ORC
at 11:43 UTC (all 11 plans and r6g_arms). Each row gives the save's priority, sha256 and place on ORC, the
bundle that holds it, whether that bundle is kept on Box and size-checked on OneDrive, and its Zenodo batch.
Priority 1 is each run's newest save (stopped plans and saas_bofn), 2 each finished tier2–5 run's newest, 3 four
evenly spaced saves a run, and 4 the rest:

| Priority | What | Copied (Box kept) | Only on ORC |
| --- | --- | --- | --- |
| 1 | each run's newest save, stopped plans and saas_bofn | 134 (58.4 GB) | 0 (0.0 GB) |
| 2 | each finished tier2–5 run's newest | 353 (147.9 GB) | 0 (0.0 GB) |
| 3 | four evenly spaced saves a run | 109 (1.9 GB) | 370 (177.7 GB) |
| 4 | the rest | 221 (20.6 GB) | 770 (463.6 GB) |

Every copied save's bundled copy traces to the kept save by sha256 (`orc_sha256`; 0 mismatches).

Saves made after 11:43 UTC (the running `saas_max`, `saas_orc` and `bound_max` tasks' final saves, tonight) aren't
in it yet: rerun `keepcheck.py` and `resume_list.py` first.

## Zenodo

Batch 1 is ready to dispatch: see [`../zenodo-batch1/`](../zenodo-batch1/). A Zenodo record holds at most 100 files and
50 GB, counting the files every new version carries over. So batch 1 is one bundle a plan (15 files), and the later
batches should be too. The plan for the rest of the public copy:

| Batch | What | Saves | GB as kept on ORC (xz) | GB re-wrapped (zstd 12, about 1.21×) |
| --- | --- | --- | --- | --- |
| 1 (ready) | every plan's records, and every `saas_orc` save to 07:36 UTC | 167 | 3.6 (saves) | 4.7 (with the records) |
| 2 (planned) | every other SAAS save: `saas_max` and `saas_bofn` (`pack2`), and the SAAS saves made since | 189 | 7.2 | 8.7 |
| 3 (candidates) | each stopped-plan run's save nearest simulated day 730 | 80 | 37.5 | 45.4 |

All three don't fit under 50 GB. Batch 3 can hold about 30 GB of the candidates as kept on ORC (`tier1b_orc`,
`decade_pkgfn3` and `decade_bofn3` come to 26.0 GB, then as many `bound_max` runs as fit), unless the saves are
re-wrapped smaller than zstd 12 makes them. The `zenodo` column of `saves_copy_status.csv` marks each save. A later
session re-wraps those saves from the Box-kept bundles (or packs them afresh on ORC) with `zenodo_prep.py` and
`zen_merge.py`, runs `zenscan.py` and the gate locally, writes `REVIEW.json`, and leaves the encrypted batch as that
run's artifact. A dispatch with the same title opens a new version of the record, and the earlier files carry over.

## Continuing (next session)

1. `select_saves.py IN.json OUT.json after <pack manifests> -- <plans>` picks each run's saves newer than those
   already packed (use it only for plans whose every run is in those manifests); `spaced K` picks K evenly spaced
   saves a run; `newest` the newest. Then
   `sbatch --cpus-per-task=16 --mem=192G --export=ALL,LOGIN_HOST=$(hostname -s),OUT=pack3h,PW=15,DEEPSCAN=0,SEL="..." pack3.sbatch`.
   With 16 CPUs, repacking (decompress, scrub, recompress) runs at about 2 GB of saves a minute.
2. `scripts/fetch3h.sh PACK LOG DEST` copies a pack's bundles to the runner as they're packed (4 `scp` streams,
   none while the disk has 14 GB free or less). It remembers what it fetched, so a bundle deleted after upload isn't
   fetched again. Then it fetches `MANIFEST.csv`.
3. `scripts/upq.py` uploads each bundle as it arrives: one worker for Box and two OneDrive shards. Each one calls
   `orc_upload2.py` through a Python that has Playwright, and deletes the runner's copy once both services hold it.
   OneDrive takes at most 30 files an upload and sometimes stalls; `UP_WATCH=1` notices a 4-minute stall and retries
   once. Box ran at 24–44 MB/s and OneDrive at 23–25 MB/s on two streams, about 50–55 MB/s in all.
4. `python ledger.py PACK_MANIFEST OUT.csv <upload jsonl files>` fills the columns; `python resume_list.py` rebuilds
   `saves_copy_status.csv` from the newest `keepcheck.py` CSV and the ledgers.
5. Never delete anything on ORC. The pack folders there (`pack1`–`pack6` and `pack3a`–`pack3g`; this session's folder was
   229.5 GB at 11:43 UTC, almost all of it the bundles) are derived copies of files that stay where they are, and
   removing them is Sterling's call.
