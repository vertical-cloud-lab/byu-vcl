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

- Size: 856 GB of plan files on ORC at 07:57 UTC; the kept saves are 840 GB of it (forecast was about 0.5 TB:
  `tier2_orc`–`tier5_orc` kept 483 saves, 194 GB, and the six stopped plans grew).
- Speed: ORC → runner 40 MB/s with one `scp` stream, 199 MB/s with four. Runner → Box 30–50 MB/s.
  Runner → OneDrive 13–20 MB/s. Repacking a big save (decompress, scrub, recompress at xz preset 1) takes about
  4 CPU-minutes, so packing, not transfer, sets the pace for the big saves.

## Ledgers here

`packN.MANIFEST.csv` is each pack's manifest with the `box` and `onedrive` columns filled: every bundle, and every
file inside it (its sha256 on ORC as `orc_sha256` when the bundled copy is scrubbed).

| Pack (ORC job) | What | Bundles | GB | Box kept (SHA-1) | OneDrive size-checked |
| --- | --- | --- | --- | --- | --- |
| `pack1` (`16710316`) | group 1: every file but the saves, 11 plans | 105 | 0.735 | 105 | 105 |
| `pack4` (`16711699`) | group 1 for `r6g_arms` (s10's plan) | 2 | 0.00001 | 2 | 2 |
| `pack2` (`16710707`) | group 2: every save of saas_orc, saas_max, saas_bofn (351) | 13 | 10.733 | 13 | 13 |
| `pack3a` (`16711165`) | group 3, first: each stopped-plan run's newest save as of 07:57 UTC (80) | 20 | 52.257 | uploading | uploading |

Each pack's own `MANIFEST.csv` was uploaded with it (Box and OneDrive both).

`*.jsonl` are the uploader's own records (one line per file and service: local sha256, SHA-1 or quickXorHash, what
the service reported, batch and time). `saves_copy_status.csv` is the list a later session resumes from.

## Continuing (next session)

1. `select_saves.py IN.json OUT.json after <pack manifests> -- <plans>` picks each run's saves newer than those
   already packed; `spaced K` picks K evenly spaced saves a run; `newest` the newest. Then
   `sbatch --export=ALL,LOGIN_HOST=$(hostname -s),OUT=pack3c,SEL="..." pack3.sbatch` (more CPUs make the xz pass
   proportionally faster).
2. Copy the bundles to the runner with 4 parallel `scp` streams, check each sha256 against the pack's
   `MANIFEST.csv`, then `python orc_upload2.py box|onedrive OUT.jsonl 3e9 <files>` (OneDrive takes at most 30 files
   an upload; the script sends 25), and `python ledger.py` to fill the columns.
3. `python resume_list.py` rebuilds `saves_copy_status.csv` from the save manifests and the ledgers.
