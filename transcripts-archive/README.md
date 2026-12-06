# Weekly transcript archive to Zenodo (public, redacted)

[`transcripts-archive.yml`](../.github/workflows/transcripts-archive.yml) runs Saturdays at
11:00 UTC. It publishes a redacted copy of the Claude Code session transcripts (the
`claude-execution-log` artifacts, which GitHub deletes after 90 days) from the **public** repos
listed in `TRANSCRIPT_SOURCES` (owners, meaning all their public repos, and/or `owner/repo`;
`vertical-cloud-lab` to start) as a new version of one Zenodo record.

**No extra credential.** A public repo's artifacts can be downloaded with any run's own
`GITHUB_TOKEN`, even across accounts (tested 2026-12-05), so this needs no PAT or app key. The
only secrets it uses are the Claude seats and Zenodo tokens the MongoDB backup already uses.

1. **collect** fetches the record's `index.json`, downloads artifacts not yet in it, and cuts each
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

The full, unredacted artifacts of all lab repos, public and private, are archived privately by a
weekly task on Sterling's machine into his OneDrive (`VCL actions archive/`), not by this workflow.

Local test (uses the `gh` CLI's login): `python transcripts-archive/transcripts.py collect --out raw
--limit 5`, then `reduce`, `scan`, `apply` and `bundle` (see `--help`).
