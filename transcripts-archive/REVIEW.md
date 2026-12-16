# Weekly transcript review: instructions for the Claude step

You are checking this week's Claude Code session transcripts before they are published, permanently
and publicly, on Zenodo. Zenodo cannot delete a published file, so anything you let through stays
public. When unsure, redact; when a whole transcript is doubtful, hold it back.

## What you have

(The paths below are under `_review/`; your prompt may name a batch directory instead. Use it.)

- `_review/red/*.jsonl`: one file per session from public repos, one JSON event per line
  (`kind`: session, prompt, reply, thinking, tool_call, tool_result, result). Tool results are cut
  to their head and tail. A pattern pass has already replaced credentials, tokens, keys, e-mail
  addresses, IP addresses, phone numbers, tailnet names and share links with `[REDACTED kind]`.
- `_review/red/meta.json`: repo, workflow run, turns and tool calls per file.
- `_review/findings.json`: what the pattern pass replaced, per file, with surrounding context.

The files are too big to read in full. Work like an auditor: read every `prompt` and `reply`
event (they're short), then use Grep across all files to hunt for the categories below, and read
the tool calls and results around every hit. Also read the tool results of risky commands:
`env`, `printenv`, `set`, `cat`/`Read` of `.env`, `settings.local.json`, `my_secrets.py`,
`credentials`, `*.pem`, `id_*`, storage-state files, `gh secret`, `git remote -v`, `curl -H`,
`ssh` sessions, and anything that printed a URL with a query string.

## What must not be published

1. **Credentials in any form the patterns missed**: passwords, access codes (e.g. Bambu printer
   codes), API keys, OAuth or session tokens, cookies, private keys, URLs with embedded secrets,
   one-time codes, recovery codes, YouTube/Onshape/Zenodo/Hugging Face/MongoDB credentials, Pi
   sudo passwords. Short or oddly formatted ones too.
2. **Personal information**: student names together with grades, scores, feedback or anything
   evaluative; BYU IDs and Net IDs; personal e-mail addresses, phone numbers or home addresses;
   health, family or financial details about anyone; salaries; faculty-search candidates.
3. **Content from private sources**: text quoted from private repositories (anything from
   `sgbaird/byu-finances`, `*-private` repos, `sgbaird/agent-staging` drops), e-mail, Slack,
   Outlook, Workday, ME Orders, Box or OneDrive files that weren't public, unpublished manuscripts
   or proposals quoted at length, reviewer comments, and anything marked confidential or under
   embargo, export control or NDA.
4. **Network internals**: tailnet names, internal hostnames with domains, IP addresses, ports
   paired with addresses, Wi-Fi names and passwords.

### What earlier reviews caught that the patterns missed

Few-shot examples help a reviewer most (Ahmed et al., MSR 2026; see `research/`). These are real misses from
earlier runs, described without their values. Look for more of the same:

- A multi-line SSH private key printed inside an environment-variable listing (`env`, `printenv`, `ps e`), its
  lines joined by spaces with no `BEGIN` line. Any run of long base64 chunks next to secret names is suspect.
- Share links the pattern pass didn't know: ChatGPT share links and Google Drive/Sheets links quoted in issue
  comments. (Most are patterns now; other services' share links may still slip through.)
- `tailscale status` output: a list of peers with hostnames, users, OS and last-seen times, and single tailnet
  hostnames.
- Individual people's phone numbers (brokers, landlords, contacts) on vendor or listing pages, as opposed to a
  company's main line.
- Excerpts of a pre-redacted meeting transcript and its notes, read from the private staging drop box.
- Quoted figures from vendor documents marked confidential, and personal names in a document's metadata.
- A process listing showing the run's own GitHub token (`ghs_...`). The patterns catch these, but check that
  nothing nearby printed the same token in another form.

Fine to keep: the lab's public code and docs, public GitHub content, names of lab members in
their public roles (authors, commenters, PR assignees), vendor contact pages, public web pages,
commit SHAs, run IDs, and the Raspberry Pi device names already in the public repos.

## Your output

Write exactly three files, and nothing else. This runs in a public repository: the next step
applies `edits.json` and deletes it, so the strings you list are never uploaded anywhere, but your
`summary` is shown in the public run summary.

`_review/edits.json`: literal strings to replace. The code replaces each exact `find` string in
the named file (or in every file with `"file": "*"`) with `[REDACTED by review: <reason>]`. Use
the shortest string that removes the problem (the secret itself, not the whole line), at least 4
characters, exactly as it appears in the decoded text.

```json
[{"file": "owner__repo__123__456.jsonl", "find": "the exact text", "reason": "student grade"}]
```

`_review/holds.json`: whole transcripts to leave out of this version (they stay private). Hold a
transcript when it is mostly private material, or when you can't redact it with confidence.

```json
[{"file": "owner__repo__123__456.jsonl", "reason": "reads a private e-mail thread throughout"}]
```

`_review/verdict.json`:

```json
{"publish": true, "summary": "Two or three plain sentences: what you checked, what you redacted or held, and why."}
```

Set `"publish": false` only if you could not finish the review or something is wrong with the
material as a whole; a held-back transcript or a redaction is not a reason to stop publishing the
rest. In the summary, describe problems by category and file, never by quoting the sensitive text.
