# Weekly transcript archive to Zenodo (public, redacted)

[`transcripts-archive.yml`](../.github/workflows/transcripts-archive.yml) runs Saturdays at
11:00 UTC. It publishes redacted copies of Claude Code session transcripts (the
`claude-execution-log` artifacts, which GitHub deletes after 90 days) from **public** repos, one
Zenodo record per archive. Each archive is a job in that file calling
[`transcripts-archive-run.yml`](../.github/workflows/transcripts-archive-run.yml) with its own
title, creator and sources (owners, meaning all their public repos, and/or `owner/repo`):

| Archive | Sources | Record title |
|---|---|---|
| `vcl` | `vertical-cloud-lab` | Vertical Cloud Lab: Claude Code session transcripts (redacted) |
| `aurora` | `borysgroup/aurora-cloud-infra`, `borysgroup/streamingLambda` | AURORA PCL: Claude Code session transcripts (redacted) |

The title is how a run finds its record's earlier versions, so don't change it once published.

Each archive publishes in production with its own account's token, named by the job's
`production_token_secret` input: `ZENODO_API_TOKEN` (the BYU VCL Gmail account) for `vcl`, and
`ZENODO_AURORA_API_TOKEN` (aurora.cloud.infra@gmail.com) for `aurora`. Nothing falls back to another
account's token. Sandbox runs all use `ZENODO_SANDBOX_API_TOKEN`. Each account is a curator of its
Zenodo community (`vcl`, `aurora-pcl`), so after publishing, a run accepts its own inclusion request;
if that fails, the request waits for a community owner in the community's Requests tab.

**No PAT.** A public repo's artifacts can be downloaded with any run's own `GITHUB_TOKEN`, even
across accounts (tested 2026-12-05), so this needs no PAT or app key. Since 2026-12-06, public
repos upload the transcript encrypted with [age](https://age-encryption.org), because GitHub masks
secrets in logs but never in artifacts. The collect job decrypts with the private key in
`CLAUDE_TRANSCRIPT_AGE_IDENTITY`, a secret of the `transcripts-archive` environment, which deploys
only from `main`. Its public half is `CLAUDE_TRANSCRIPT_AGE_RECIPIENT` (and the fallback in each
repo's `claude.yml`); Sterling keeps the private key. Otherwise the job uses only the Claude seats
and the Zenodo tokens the MongoDB backup already uses.

1. **collect** fetches the record's `index.json`, downloads every artifact not yet in it (all repos, those
   GitHub deletes soonest first), and cuts each
   ~20 MB transcript to about 1.5 MB: prompts, replies, thinking, every tool call, and the first
   4,000 and last 1,000 characters of each tool result. It then redacts by pattern: tokens in each
   service's own format, private keys, credentials in URLs and assignments, e-mail and IP
   addresses, phone numbers, tailnet names, OneDrive share links, and long random strings.
2. **review**: a Claude session with read-only tools audits the result against
   [`REVIEW.md`](REVIEW.md) and lists extra literal redactions and transcripts to hold back. A
   plain step in the same job applies them and deletes the list, so the strings it found are
   never uploaded (this repo is public, and so are its artifacts).
3. **publish** re-scans (any new hit fails the run), packs the week into
   `transcripts-DATE.tar.gz`, updates `index.json`, and uploads a new version that keeps all
   earlier weeks. Without a "publish" verdict it leaves an unpublished draft.

The target is the sandbox until the repo variable `TRANSCRIPTS_ZENODO_TARGET` is `production`.
Zenodo can't delete a published file. If something slips through, ask Zenodo support to remove
that version, and add a pattern to `transcripts.py` or a rule to `REVIEW.md` so it doesn't recur.

The full, unredacted artifacts of all lab repos, public and private (plus borysgroup's
aurora-cloud-infra, streamingLambda and the private astera-proposal), are archived privately by a
weekly task on Sterling's machine into his OneDrive (`VCL actions archive/`), not by this workflow.

Local test (uses the `gh` CLI's login): `python transcripts-archive/transcripts.py collect --out raw
--limit 5`, then `reduce`, `scan`, `apply` and `bundle` (see `--help`).
