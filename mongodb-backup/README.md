# Weekly MongoDB backup to Zenodo

The lab's MongoDB databases are on free Atlas clusters (M0), which Atlas doesn't back up.
[`mongodb-backup.yml`](../.github/workflows/mongodb-backup.yml) runs every Sunday at 09:00 UTC
and publishes a **full snapshot** as a new version of one Zenodo record, *Vertical Cloud Lab
MongoDB backups*. The record's concept DOI always points to the newest version; each version
has its own DOI. Sterling decided (2026-12-05) that the data is fine to make public.

## What's backed up

| Source | Atlas org / project / cluster | Databases (2026-12-05) |
|---|---|---|
| `alloy` | Vertical Cloud Lab @ BYU / `byu-vcl` / `alloy` | `digital-wetlab` (sensor data, lab supplies), `digital-alloy-lab` (atomizer inventory), `samples` |
| `powder-doser` | BYU Vertical Cloud Lab's Org - 2026-07-21 / `Project 0` / `Cluster0` | `powder_doser` (dose and battery runs, optimization, parts inventory) |

Every database on each cluster is included, so new databases and collections are picked up
without changes here. A new **cluster** needs a read-only user, a secret in the
`mongodb-backup` environment, and an entry in `BACKUP_SOURCES` in the workflow.

The first snapshot was about 23 MB uncompressed, far under Zenodo's 50 GB per version.

## How a run works

1. **snapshot**: exports every collection with the read-only `vcl-backup-ro` users
   (`readAnyDatabase`, each limited to its own cluster), downloads the last published
   version, and compares them document by document. If nothing changed, the run stops there
   and nothing is published. It also scans the new and modified documents for credentials,
   tokens, IP addresses, tailnet names, non-`noreply` e-mails and fields named like secrets,
   and loads the snapshot into a throwaway MongoDB to check the counts.
2. **review**: a Claude session reads only the new and modified documents, following
   [`REVIEW.md`](REVIEW.md), and writes a verdict. It has read-only tools and no database or
   Zenodo credentials.
3. **publish**: uploads the snapshot as a new version, and publishes it **only if** the scan
   found nothing **and** the verdict says publish. Otherwise the version stays an
   **unpublished draft** and the flags are posted on the tracking issue (label
   `mongodb-backup`, assigned to sgbaird). Publish the draft yourself on Zenodo if it's fine;
   otherwise fix the data in MongoDB and the next run reuses the same draft.

A version holds one `<source>__<database>__<collection>.jsonl.gz` per collection (gzipped JSON
lines, MongoDB canonical Extended JSON, sorted by `_id`), `manifest.json` (document counts and
the sha256 of each file's uncompressed content) and `CHANGES.md` (what changed since the
previous version).

The weekly connection also keeps both free clusters from pausing for inactivity.

## Sandbox first

The repo variable `ZENODO_BACKUP_TARGET` picks the site. Unset (or anything but `production`)
means **the Zenodo sandbox**, a separate site with its own account, token
(`ZENODO_SANDBOX_API_TOKEN`) and base URL (`ZENODO_SANDBOX_BASE_URL`). Once a sandbox version
looks right, switch to Zenodo proper:

```sh
gh variable set ZENODO_BACKUP_TARGET -R vertical-cloud-lab/byu-vcl --body production
```

Published Zenodo versions are permanent. The API can't delete them. The owner can delete a
version within 30 days of publishing (**Manage → Delete record** on its page); after that,
only Zenodo support can, and only for reasons like exposed personal data.

## Restoring

```sh
pip install pymongo requests
# Newest version (the concept record id is the number in the concept DOI):
python mongodb-backup/backup.py restore --concept <id> --out restored/ --uri "mongodb://localhost:27017"
# A specific version:
python mongodb-backup/backup.py restore --version-doi 10.5281/zenodo.<id> --out restored/ --uri "..."
```

`--uri` is optional: without it the files are only downloaded. Add `--drop` to replace
collections that already exist in the target. For the sandbox, set
`ZENODO_BASE_URL=https://sandbox.zenodo.org/api` first. Each file's sha256 is checked against
the manifest before loading.

## Secrets

| Name | Where | What |
|---|---|---|
| `MONGODB_BACKUP_URI_ALLOY` | environment `mongodb-backup` (main only) | `vcl-backup-ro` on `alloy`, read-only |
| `MONGODB_BACKUP_URI_POWDER_DOSER` | environment `mongodb-backup` (main only) | `vcl-backup-ro` on `Cluster0`, read-only |
| `ZENODO_SANDBOX_API_TOKEN`, `ZENODO_SANDBOX_BASE_URL` | repo | sandbox uploads |
| `ZENODO_API_TOKEN`, `ZENODO_BASE_URL` | repo | Zenodo uploads, once `ZENODO_BACKUP_TARGET=production` |

The backup URIs aren't in `claude.yml`, so `@claude` runs can't reach them. The users were
created from Sterling's machine with the Atlas CLI on 2026-12-05.
