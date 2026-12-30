# History of the AI prompts and posted outputs: Bayesian Optimization Hackathon for Chemistry and Materials

Version DOI: [10.5281/zenodo.25774361](https://doi.org/10.5281/zenodo.25774361)

These files go with the paper "Bayesian Optimization Hackathon for Chemistry and Materials"
(Digital Discovery, manuscript DD-ART-06-2026-000353, revised). They list each request made to an AI tool for the
paper, with what the tool posted in reply, as recorded, lightly edited for privacy and consistency. They record
prompts and posted outputs, not complete session logs. Sessions and passages that concerned only paper administration, journal uploads or repository
settings are not included.

| File | What it is |
| --- | --- |
| `ESI_AI_History.pdf` | The ESI file *History of the AI prompts and posted outputs*: summary and history, the session table, every prompt, and what is missing. |
| `ESI_AI_History_Outputs.html` | Companion file: every prompt and every posted output in full, one section per session (anchors `#S001` to `#S077`), and each project summary as first drafted and as printed. |
| `ESI_AI_History_Outputs.jsonl` | The same content, one JSON object per session and one per project summary. |
| `github-threads.jsonl` | The GitHub threads behind the sessions, in one file: AC-BO-Hackathon/ac-bo-hackathon.github.io issues and pull requests 159 to 168 and 170 to 176, and vertical-cloud-lab/byu-vcl issue 185 and pull request 186. It holds issues, pull requests, comments, reviews, review comments, timeline events, and edit records (the full text of a body at each revision). Fields follow the byu-vcl conversation archive: `kind`, `repo`, `number`, `id`, `node_id`, `user`, `body`, timestamps, `url` and `captured`. E-mail addresses, credentials and share links are replaced with `[REDACTED ...]` markers. |
| `sessions.csv` | The session table, one row per session. |
| `prompts.jsonl` | The prompt text of each session, with the ids of its prompt and output items. |

## Looking up an item

The permalink of a comment, review, issue or pull request is this record's DOI, the file `github-threads.jsonl`,
and the item's `id`, which is the number at the end of its GitHub link. With `curl` and `jq`:

```bash
curl -sL https://zenodo.org/api/records/25774361/files/github-threads.jsonl/content \
  | jq -c 'select(.id == 5348222241 and .kind != "event") | {kind, url, user, created_at, body}'
```

Replace `5348222241` with the id. A body that was edited also has `edit` records, one per revision, with the
same `node_id`. With the file downloaded, the same filter works on it directly:
`jq -c 'select(.id == 5348222241 and .kind != "event")' github-threads.jsonl`.

The scripts that build these files from the public records are in
[`docs/bo-hackathon-submission/ai-history/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/main/docs/bo-hackathon-submission/ai-history)
of vertical-cloud-lab/byu-vcl.
