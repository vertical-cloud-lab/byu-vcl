# Copying the twin6 raw data off ORC (PR 427: ORC session 427-51741765495 on 25 December 2026, and 427-52681185319 on 30 December)

Built on PR 566's `twin_archive.py` (inventory, scrubbed per-job `tar.zst` bundles of at most 5 GB, a `PROVENANCE.json`
a job, `MANIFEST.csv`) and CLAUDE.md's "ORC provenance and archiving". Nothing on ORC was deleted, moved or changed:
the packs read the plans and write only to each session's own folder, `~/vcl_hpc/runs/427-51741765495/` and
`~/vcl_hpc/runs/427-52681185319/` (the second also has a folder in ORC's archive area,
`archive:vcl_hpc/runs/427-52681185319/`). The sections down to "Ledgers here" are the 25 December copy, to Box and
OneDrive; the 30 December copy, to Box only, has
[its own section](#30-december-2026-the-older-saves-box-only-orc-session-427-52681185319).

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
in it yet: rerun `keepcheck.py` and `resume_list.py` first. (The 30 December session did, and the file now holds them;
the table above is as of 25 December.)

## 30 December 2026: the older saves, Box only (ORC session 427-52681185319)

Sterling asked for the saves still only on ORC, in this order: those made after 11:43 UTC on 25 December, then
priority 3, then priority 4. **Box only** this time (`BOX_ORC_UPLOAD_LINK`), so the whole uplink goes there:
OneDrive is skipped for these saves, his choice for this copy in place of the usual pair. A save still counts as
copied only when Box's SHA-1 matches. Nothing on ORC deleted or moved, the earlier pack folders included; the plans'
folders stay read-only; other people's and other sessions' jobs left alone. No simulations, and nothing published.

**Keepcheck at 16:00 UTC** ([`../saves_20261230T1600Z.csv`](../saves_20261230T1600Z.csv),
[`../keep_20261230T1600Z.json`](../keep_20261230T1600Z.json)): 1,990 kept saves in the 11 plans, 0 size mismatches,
0 problems, every live checkpoint kept, and no twin6 task queued or running. 34 saves are new since 11:43 UTC on
25 December (17.0 GB): `bound_max` 24, `saas_max` 8 and `saas_orc` 2, one a run, each its run's newest, saved from
11:50 UTC on 25 December to 00:13 UTC on 26 December. None of the earlier saves is gone. Since 25 December ORC's keep
sweep has moved most saves from home to the archive area (1,554 of the 1,990 are there now, 436 in home). The
inventory finds them in either place, and the manifests write those paths as `archive:<path>`.

**Home and the keep sweep's 1,400 GB.** The keep sweep (`twin_keep.sh --all`, cron every 10 minutes) moves
superseded twin6 saves out of home once `orcquota` shows home at 1,400 GB or more. That is tighter than Sterling's
1.9 TiB cap, and crossing it would have ORC move files. Home was at 1,115.9 GB and 1,457,268 files (of 2,000,000) at
15:51 UTC. The first four packs (`pack7a`–`pack7d`, 146.7 GB) went to this session's folder in home, which took home
to 1,262.7 GB. The other nine (511.6 GB) went to this session's folder in the archive area (Lustre, a 20 TiB quota
of which 0.94 TiB was used before), each linked from the home folder so the fetcher reads the same paths. This session
added fewer than 200 files to home.

**Packing.** `inventory.sbatch` (job `16908815`, 16:01–16:03 UTC) listed 6,298 files, 888.2 GB. [`lists7/`](lists7/)
names each pack's saves, one `arc<TAB>sha256` a line, taken from `saves_copy_status.csv`'s only-on-ORC rows.
`select_saves.py`'s new `list` mode checks that every listed save is in the inventory and that its sha256 on ORC is
keep/index.tsv's; all 1,174 were. `pack7a` is the 34 new saves; `pack7b`–`pack7e` are priority 3, by plan;
`pack7f`–`pack7m` are priority 4. For those, each run's remaining saves are taken in van der Corput order (the middle
one, then the quarter points, and so on) and dealt round-robin across runs, so every pack thins every run evenly and
a copy cut off partway still covers every run. `pack7.sbatch` packs on one m12 node (32 CPUs, 320 GB, 30 workers) at
about 3 GB of saves a minute; with up to five packs at once, all 13 were done in 77 minutes (16:04–17:22 UTC).

| Pack (ORC job) | What | On ORC in | Bundles | GB | Saves | Box kept (SHA-1) |
| --- | --- | --- | --- | --- | --- | --- |
| `pack7a` (`16908958`) | the 34 saves made after 11:43 UTC on 25 Dec (priority 1) | home | 11 | 16.997 | 34 | 11 |
| `pack7b` (`16908959`) | priority 3: `tier1b_orc` | home | 16 | 51.643 | 96 | 16 |
| `pack7c` (`16909464`) | priority 3: `bound_max` | home | 12 | 38.909 | 72 | 12 |
| `pack7d` (`16909465`) | priority 3: `decade_bofn3` and `decade_pkgfn3` | home | 12 | 39.188 | 72 | 12 |
| `pack7e` (`16909829`) | priority 3: `tier2_orc`–`tier5_orc` | archive | 48 | 46.500 | 130 | 48 |
| `pack7f` (`16909103`) | priority 4, part 1 of 8 | archive | 21 | 59.953 | 94 | 21 |
| `pack7g` (`16909631`) | priority 4, part 2 | archive | 21 | 59.898 | 100 | 21 |
| `pack7h` (`16909632`) | priority 4, part 3 | archive | 20 | 59.852 | 100 | 20 |
| `pack7i` (`16909971`) | priority 4, part 4 | archive | 22 | 59.882 | 99 | 22 |
| `pack7j` (`16909972`) | priority 4, part 5 | archive | 22 | 59.790 | 106 | 22 |
| `pack7k` (`16910218`) | priority 4, part 6 | archive | 22 | 59.759 | 96 | 22 |
| `pack7l` (`16910219`) | priority 4, part 7 | archive | 21 | 59.980 | 102 | 21 |
| `pack7m` (`16910220`) | priority 4, part 8 | archive | 16 | 45.989 | 73 | 16 |
| **total** | | | 264 | 658.340 | 1,174 | 264 |

Each pack's own `MANIFEST.csv` goes to Box as well (SHA-1 checked), as `pack7x-<stamp>.MANIFEST.csv`, once all its
bundles are kept. The ledgers here are `pack7a.MANIFEST.csv`–`pack7m.MANIFEST.csv`, filled from the upload records
`uploads/g7*_box*.jsonl`; their `onedrive` column is empty.

**`pack7g` and `pack7h` started in the same second,** so 19 of their bundle names are the same
(`<plan>-job-<n>.20261230T163338Z.tar.zst`). The uploader first tracked bundles by name alone, so it took 17 of
`pack7h`'s for the `pack7g` bundles of the same name already on Box and deleted the runner's copies before uploading
them. Neither Box nor ORC was touched, and the ledgers, which match each pack's own records by sha256, never showed
them as kept. Now a pack's bundles count as kept only from its own upload records (`upall7.py`), the 17 were fetched
from ORC again, and `pack7h`'s 19 same-named bundles went to Box as `pack7h.<name>`. The ledger's `box` column gives
that name (`kept as pack7h.<name>: …`), and `ledger.py` accepts it for the pack whose folder holds the manifest.
Start later pack jobs at least a second apart so that each gets a stamp of its own.

**Measured.** Runner → Box: three upload workers (a headless Chromium each) took bundles from one queue in pack
order, 58 MB/s in all on average from 16:23 to 19:33 UTC (42–73 MB/s in any 15 minutes), about 208 GB an hour: 277 files, 658.3 GB, every one SHA-1 checked. Each upload costs about 28 s on top of its bytes, and one worker moves 24–29 MB/s, so `pack7e`'s many
small bundles went slower. The three kept the runner's 4 CPUs busy (load about 4), so no fourth was added. Packing
on ORC and `scp` to the runner (4 streams) kept ahead of the upload throughout: the fetcher spent most of the session
waiting for room on the runner's disk.

**At 19:34 UTC, the end of the copy.** Box holds 264 of the 264 bundles and 13 of the 13 manifests.

| Priority | What | Copied (Box kept) | Only on ORC |
| --- | --- | --- | --- |
| 1 | each run's newest save | 134 (58.7 GB) | 0 (0.0 GB) |
| 2 | each finished tier2–5 run's newest | 353 (147.9 GB) | 0 (0.0 GB) |
| 3 | four evenly spaced saves a run | 479 (178.2 GB) | 0 (0.0 GB) |
| 4 | the rest | 1,025 (502.3 GB) | 0 (0.0 GB) |

None is only on ORC: every save kept on ORC (the 1,990 of the 16:00 UTC keepcheck, and r6g_arms's one) now has a copy on Box whose SHA-1 matches. ORC home: 1,266.8 GB as `orcquota` reports it (of 2.0 TiB), 1,477,071 files of 2,000,000 (73.9%) at 19:35 UTC, against 1,115.9 GB and 1,457,268 files at 15:51 UTC: this session's 146.7 GB in home, and other jobs' files. This session's bundles stay on ORC, 146.7 GB in its home folder (`pack7a`–`pack7d`) and 511.6 GB in its archive-area folder (`pack7e`–`pack7m`), and 427-51741765495's folder is unchanged at 229.5 GB. Removing any of them is Sterling's call. No twin6 task was queued or running at the end, so there are no newer saves.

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

Since 19:34 UTC on 30 December no kept save is only on ORC, so the steps below are for saves made later (if twin6
tasks run again) or a second copy. The Zenodo batches are separate (above).

With the 30 December tools (Box only, in `../scripts/`):

1. On ORC, in a new session folder, copy `env/` from an earlier session's folder, and `keepcheck.py`,
   `resume_list.py`, `ledger.py`, `select_saves.py`, `inventory.sbatch` and `pack7.sbatch` (point `S` and `A` in the
   two `.sbatch` files at the new folder). Rerun `keepcheck.py`, then `resume_list.py` with its CSV, so that
   `saves_copy_status.csv` lists any newer saves.
2. Write each pack's saves as `arc<TAB>sha256` lines, like `lists7/`, run `inventory.sbatch`, then for each pack
   `sbatch --parsable --export=ALL,OUT=<pack>,LIST=lists/<pack>.tsv,OUTROOT=archive,PW=30 pack7.sbatch`.
   `OUTROOT=archive` writes the bundles to the archive area, which keeps home below the keep sweep's 1,400 GB; check
   home's size and file count (`orcquota`) before each pack anyway.
3. On the runner, `fetch7.py` copies each pack's bundles as they're packed, pack by pack (write the pack's Slurm log
   name to `ROOT/<pack>/joblog` when you submit it), and `upall7.py` uploads them to Box with N workers sharing one
   queue, deleting the runner's copy once Box's SHA-1 matches. `start7.sh fetch` and `start7.sh up 2` start them in
   the background, and `UP_TAG=b start7.sh up 1` adds a third worker as a second instance; Playwright's Python is
   expected at `/tmp/pwenv`. Edit the pack lists in `start7.sh` and `hourly7.sh` for new pack names.
4. `hourly7.sh "<message>"` fills the ledgers (`ledger.py`), rebuilds `saves_copy_status.csv` (`resume_list.py`), and
   commits and pushes; run it every hour.
5. Never delete or move anything on ORC. The pack folders (`pack1`–`pack6` and `pack3a`–`pack3g` in
   427-51741765495's folder; `pack7a`–`pack7d` in 427-52681185319's folder in home and `pack7e`–`pack7m` in its
   folder in the archive area) are derived copies of files that stay where they are, and removing them is
   Sterling's call.

With the 25 December tools (Box and OneDrive together):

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
6. `select_saves.py`'s `list FILE` mode (added 30 December) packs exactly the saves a list names, one
   `arc<TAB>sha256` a line, and refuses if any is missing from the inventory or its sha256 differs.
