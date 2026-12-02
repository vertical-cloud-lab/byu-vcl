# Labeled metadata for the equipment-utilization analysis (#493)

Everything the utilization figures were built from, with what each record tells us. Built by
`docs/equipment-utilization/scripts/labeled_metadata.py zip`.

| File | One row per | Key columns |
| --- | --- | --- |
| `github_records.csv` | issue, PR, issue comment, PR review comment or default-branch commit in the 23 public `vertical-cloud-lab` repos (upstream history of forked repos left out) | `url`, `created_utc`, `created_local` (America/Denver), `author`, `title`, `body`, `cited_for`, `mentions` |
| `youtube_videos.csv` | video on the two lab channels (uploads and livestream archives) | `url`, `published_utc`, `duration_h`, `live_start_utc`/`live_end_utc`, `playlists`, `cited_for`, `mentions` |
| `evidence_links.csv` | (instrument, day, cited link): **what each link tells us** | `slug`, `date`, `label` (science / engineering / demo, or an acquisition date), `what`, `outcome`, `hours`, `link`, `link_created_utc` |
| `daily_log.csv` | instrument-day of documented use, its highest category | `slug`, `date`, `category`, `what`, `outcome`, `evidence` |
| `sessions.csv` | the same instrument-days, placed in clock time | `hours`, `hours_basis`, `start_local`, `end_local`, `placement`, `bh_hours` |
| `utilization.csv`, `time_utilization.csv`, `costs.csv` | instrument | day-based and time-based utilization, and the cost basis |
| `data/*.csv` | device-side records | livestream archive, CubOS campaigns, A1 mini storage listing, timestamps of cited records |

**Two kinds of label.**

- `cited_for` is the verified label: `slug|YYYY-MM-DD|category` for every instrument-day that the evidence pass
  counted using that record (semicolon-separated if it supports several). Empty means the record was not used.
- `mentions` is a keyword match only (`MENTIONS` in `labeled_metadata.py`): the record names the instrument. It says
  nothing about whether the instrument ran.

**Redaction.** Record text was scanned for credentials before writing: common token formats, connection strings with a
password, private-key blocks, and the values of the session's own credential environment variables. Matches read
`[REDACTED]`. The counts are at the end of this file.

**Caveats.** All 23 repos are public, so nothing here is private, but text is as of the fetch, and edits or deletions
made since are not reflected. Bodies are the full Markdown, so images are links, not files.
