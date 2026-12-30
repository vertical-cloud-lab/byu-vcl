# Checks on the ESI history of AI prompts and posted outputs

Written by `check_history.py` for the build of 2026-12-30 (77 rows). Re-run with `python3 -I check_history.py RAW_DIR` after `build_history.py`.

## 1. Coverage

Each source item that is a request to a tool or a reply from one, and whether a row of the session table holds it. Sources: AC-BO threads 159 to 180 and byu-vcl threads 113, 185 and 186 as fetched, the Edison task files, the summary commits and the commit history. Items that clean.py leaves out (sessions and passages that concerned only paper administration, journal uploads or repository settings) are counted in their own line.

| Source item | Found | Without a row |
| --- | --- | --- |
| pull request opened by a tool | 5 | 0 |
| reply comment by Copilot | 18 | 0 |
| review-thread reply by Copilot | 1 | 0 |
| request to Claude or Copilot (a person's item naming @claude or @copilot outside code) | 45 | 0 |
| code review by Copilot | 1 | 0 |
| left out by clean.py (paper administration, journal uploads or repository settings) | 21 | 0 |
| reply comment by claude[bot] | 29 | 0 |
| Copilot work period (copilot_work_started event) | 25 | 0 |
| Edison task | 17 | 0 |
| commit of raw project summaries | 4 | 0 |

Items without a row: none.

The thread export was captured on 2026-12-30T01:18:15Z. Items in the sources created after that are not counted: byu-vcl #185 3.

AC-BO threads 1 to 158 (the 2024 hackathon's project pages and discussions): 158 threads, 348 issues, pull requests, discussions and comments. 0 of them mention `@claude` or `@copilot` outside code, and 0 are by Claude or Copilot.

## 2. Prompt text

51 prompts compared with their source item as fetched from GitHub, before any cleaning: 48 identical, 1 identical apart from the marked omissions and `[REDACTED ...]` markers, 0 identical apart from those and the list entries clean.py leaves out, 2 identical apart from those and clean.py's light edits (S033, S035), 0 different. Rows S076 and S077 hold "text not reproduced; the session was mainly journal upload preparation" in place of the prompt and are not compared. 0 prompts were edited after posting; the text as first posted matches the first revision in the record in 0 of 0.

Markers in the prompts: `[passage omitted: paper administration]` 2, `[REDACTED e-mail address]` 1.

24 rows have no prompt item in the record, so there is no text to compare: LLM summarization script (run locally (outputs committed)) S001, S002, S003, S004; GitHub Copilot (coding agent) S010, S016; GitHub Copilot (code review) S022; Edison Scientific (LITERATURE_HIGH) S030, S036, S037, S038, S051, S054, S056, S057, S058, S062, S063, S064; Edison Scientific (ANALYSIS) S031, S039; Edison Scientific (LITERATURE) S053, S055; Edison Scientific (job not recorded) S061. Their requests are described from the files, commits or timeline instead.

Edison queries: 16 tasks have a query in their files; 16 match the committed file they were read from (the answer file's `Question:` line, as Edison recorded it, or a string in the script that sent the task), apart from marked omissions and markers, and the ESI shows 16 of 16 as the files give them. Of the matches, fbb0650a also differs by a list entry clean.py leaves out (a project lead and repository in a list of projects). No query in the files: 3ca67d53. No problems.

## 3. Links

1005 GitHub links written by the builder: the session table's request and next-comment links, and every link in the ESI and the companion file outside quoted text (prompts and outputs keep the links they were posted with). By form: comment 341, commit 339, file at a commit 232, issue 50, review 23, pull request 11, review comment 6, repository 3. None has an unexpected form.

Live test of 40 distinct links drawn at random (seed 20261230): the page answers HTTP 200, and the GitHub API finds the issue, pull request, comment, review, commit or file the link points to (for an issue or pull request, that the link uses the matching `/issues/` or `/pull/` path; for a comment or review, that it belongs to that thread). **40 of 40 pass.**

| Link | Pass | GitHub API | Page |
| --- | --- | --- | --- |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/a8f8042/project_video_summaries/project_42.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/166#issuecomment-4593826698 | yes | comment 200, on #166 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/164#issuecomment-4571583694 | yes | comment 200, on #164 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/commit/c90ba9d582d24ec5b3fdef465c35b07506f778db | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/19ee87095836bfbae2b9b38dfc7809f4bee4a34d | yes | commit 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/commit/7af4f1957ab3ad38e13b175e9d7e28b99a864b1a | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/a8f8042/project_video_summaries/project_29.json | yes | file 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/issues/185#issuecomment-5348694592 | yes | comment 200, on #185 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/fc3b4d8c90e8073646f4e09b55775f8153ea5cef | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/161#pullrequestreview-2876378672 | yes | review 200, on #161 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/a8f8042/project_video_summaries/project_43.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/161#issuecomment-2918240389 | yes | comment 200, on #161 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/9c09b44/_projects/json_summaries/project_42.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/cea1424/project_video_summaries/project_2.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/8672b3c11aa9c41e5b05fc7736a080f87d39cafd | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/164 | yes | pull request 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/171#issuecomment-5139194967 | yes | comment 200, on #171 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/92d3d2840ee079198794096cf6123d09a8105b93 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/171#issuecomment-5822149397 | yes | comment 200, on #171 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/277d6d3cd67a36ef21c0ff2800694953a696c79c | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/83212607e5e556f0228c23f70a867e05b9089fca | yes | commit 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/issues/185#issuecomment-5349040790 | yes | comment 200, on #185 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/e21dbb4238130f22d88183b463ba49e3bb626a80 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/171#issuecomment-5825920561 | yes | comment 200, on #171 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/47dda1fcf9dccbb72b4f597fa6ffb8c32b43849b | yes | commit 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/commit/38e8bd2e3d1c23b8e3f2053ca53b48a1f464bc33 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/issues/167 | yes | issue 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/e190ce6896cc766e3b683222af1202d08db713a1 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/8e196c4 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/96eb7df52a25f90c4accc362a0a4ba7b4accee0d | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/ad20a17/edison_output/followon/event_descendants_v2_answer.md | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/8e196c4/project_video_summaries/project_5.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/9c09b44/_projects/json_summaries/project_10.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/9c09b44/_projects/json_summaries/project_40.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/ca958672ec68fdcdec7d5f88a833c5c2e5d98f26 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/5f86db1 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/ad20a172307c62ea6df419b0a64246b3c6233e3d | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/9c09b44/_projects/json_summaries/project_41.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/161#issuecomment-2917731061 | yes | comment 200, on #161 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/3ebfe1268eb3fbd0d26ba167ef94ef0e1ed7d39d | yes | commit 200 | 200 |

## 4. GPT-4o text in the summaries

The first drafts (commit 8e196c4, made with GPT-4o according to the description of AC-BO PR #159) against the edited summaries the manuscript prints (`_projects/json_summaries/` at 9c09b44) and the final raw output of the later model (commit a8f8042). A run of words that a GPT-4o draft shares with the edited text but that the later model's draft does not contain would be GPT-4o text that survived. **Runs of six or more words of that kind: 0.**

| Project | GPT-4o draft | 6-word runs shared with the edited text only through the GPT-4o draft | 4-word runs of that kind |
| --- | --- | --- | --- |
| 1 | 171 words | 0 | 0 |
| 2 | 212 words | 0 | 0 |
| 3 | 216 words | 0 | 0 |
| 4 | (draft failed, empty) | | |
| 5 | 193 words | 0 | 2: comparable to traditional bo; to traditional bo methods |

Four-word runs of that kind are common technical phrases, not sentences carried over.

The same test on the drafts of the next two commits, 99d6af9 ("made the prompt more technical"; its model is not recorded, and it came before the switch to Sonnet) and cea1424 ("switched to sonnet"), gives these counts of six-word runs: 99d6af9 (4 drafts): 0; cea1424 (4 drafts): 0.

## 5. Cleaning

`clean.leftovers` on the thread export, the companion file, the prompts, the Edison tasks, the summaries, the ESI page, the session table and the commit list: 0 listed name tokens, old markers or texts that a light edit replaces left. The thread export holds 631 records, with `[passage omitted: paper administration]` 39 times (edit records included). The search of every final file, with each hit explained, is in `../search-results.md`, and the search of the Zenodo folder and the ESI zip for the light edits in `../search-results-zenodo.md`.

## 6. Author count

`trajectories.json` (AC-BO 7e2aca6) holds 126 records, one per author of August 2026. Leaving out the records of the people who are no longer authors (by `clean.name_spans`) leaves 124, the paper's author count. Recomputed for those 124: 73 were students in April 2024 (59%: 58 PhD, 8 master's, 5 undergraduate, 2 other), 94 have a later output (76%), 56 of the 73 students do (77%), confidence 86 high, 32 medium and 6 low (124), 8 moved to a faculty or group-leader post, and 19 mention the hackathon publicly.

The manuscript's Section VI (`main.tex` in the source zip) gives 124 co-authors, 73 students (59%), 94 with a later output (76%) and 56 of 73 students (77%): **the same.**

The cleaned reply of the participant-trajectory session (AC-BO #172, comment 5348017006) states: "73 of the 124 co-authors (59 percent) were students at hackathon time: 58 PhD, 8 master's, 5 undergrad, 2 ambiguous." yes; "94 of 124 (76 percent) have at least one post-April-2024" yes; "For the students it is 56 of 73 (77 percent)" yes; "86 of 124 records are high confidence, 32 medium, 6 low" yes; "- 8 cohort members took faculty or group-leader posts since the event:" yes; "19 co-authors explicitly mention the hackathon publicly" yes; "124 per-person before/after records" yes. Its list of faculty and group-leader posts says 8 and names 8 (**the same**).

The Edison answer of task 3ca67d53 states the author count as 124, and its table of authors with traceable activity has 26 rows, with no count of them in the text.

