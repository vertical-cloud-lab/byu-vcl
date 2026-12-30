# Checks on the ESI history of AI prompts and posted outputs

Written by `check_history.py` for the build of 2026-12-30 (85 rows). Re-run with `python3 -I check_history.py ARCHIVE RAW_DIR` after `build_history.py`.

## 1. Coverage

Each source item that is a request to a tool or a reply from one, and whether a row of the session table holds it. Sources: AC-BO threads 159 to 182 apart from the workflow-tooling threads #169 and #177 to #180, byu-vcl threads 113, 185, 186 and 612 (archived copy where one exists), the Edison task files, the summary commits and the commit history.

| Source item | Found | Without a row |
| --- | --- | --- |
| pull request opened by a tool | 6 | 0 |
| reply comment by Copilot | 18 | 0 |
| review-thread reply by Copilot | 1 | 0 |
| request to Claude or Copilot (a person's item naming @claude or @copilot outside code) | 52 | 0 |
| code review by Copilot | 1 | 0 |
| reply comment by claude[bot] | 36 | 0 |
| Copilot work period (copilot_work_started event) | 25 | 0 |
| Edison task | 17 | 0 |
| commit of raw project summaries | 4 | 0 |
| person's commit with a Claude trailer, left out as workflow tooling | 4 | 0 |
| person's commit with a Claude co-author trailer | 1 | 0 |

Items without a row: none.

AC-BO threads 1 to 158 (the 2024 hackathon's project pages and discussions): 158 threads, 348 issues, pull requests, discussions and comments. 0 of them mention `@claude` or `@copilot` outside code, and 0 are by Claude or Copilot.

## 2. Prompt text

60 prompts compared with their source item before any removal (the archived copy in the Zenodo record for archived byu-vcl items, otherwise the item as fetched from GitHub): 55 identical, 5 identical apart from the marked removals, 0 different. 1 prompt was edited after posting; the text as first posted matches the first revision in the record in 1 of 1.

Removal markers in the prompts: `[name removed]` 9, `[REDACTED e-mail address]` 1, `[link removed]` 1.

25 rows have no prompt item in the record, so there is no text to compare: LLM summarization script (run locally (outputs committed)) S001, S002, S003, S004; GitHub Copilot (coding agent) S010, S016; GitHub Copilot (code review) S022; Edison Scientific (LITERATURE_HIGH) S030, S036, S037, S038, S051, S054, S056, S057, S058, S062, S063, S064; Edison Scientific (ANALYSIS) S031, S039; Edison Scientific (LITERATURE) S053, S055; Edison Scientific (job not recorded) S061; Claude Code (command-line interface (commits only)) S083. Their requests are described from the files, commits or timeline instead.

Edison queries: 16 tasks have a query in their files; 16 match the committed file they were read from (the answer file's `Question:` line, as Edison recorded it, or a string in the script that sent the task), apart from marked removals, and the ESI shows 16 of 16 exactly. No query in the files: 3ca67d53. No problems.

## 3. Links

1040 GitHub links written by the builder: the session table's request and next-comment links, and every link in the ESI and the companion file outside quoted text (prompts and outputs keep the links they were posted with). By form: comment 387, commit 322, file at a commit 232, issue 55, review 23, pull request 12, review comment 6, repository 3. None has an unexpected form.

Live test of 40 distinct links drawn at random (seed 20261230): the page answers HTTP 200, and the GitHub API finds the issue, pull request, comment, review, commit or file the link points to (for an issue or pull request, that the link uses the matching `/issues/` or `/pull/` path; for a comment or review, that it belongs to that thread). **40 of 40 pass.**

| Link | Pass | GitHub API | Page |
| --- | --- | --- | --- |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/a8f8042/project_video_summaries/project_42.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/171#issuecomment-5271533726 | yes | comment 200, on #171 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/171#issuecomment-5168690396 | yes | comment 200, on #171 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/issues/185#issuecomment-5349044306 | yes | comment 200, on #185 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/1fecc48d0016c4048bf685a17e8b016f7cff28e0 | yes | commit 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/issues/185 | yes | issue 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/a8f8042/project_video_summaries/project_29.json | yes | file 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/issues/185#issuecomment-7226061043 | yes | comment 200, on #185 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/159#issuecomment-2594571733 | yes | comment 200, on #159 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/171 | yes | pull request 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/a8f8042/project_video_summaries/project_43.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/168 | yes | pull request 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/9c09b44/_projects/json_summaries/project_42.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/cea1424/project_video_summaries/project_2.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/92d3d2840ee079198794096cf6123d09a8105b93 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/171#issuecomment-5139194967 | yes | comment 200, on #171 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/171#issuecomment-5801446287 | yes | comment 200, on #171 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/a8f8042947dbfa673018a343a1026df20749be8e | yes | commit 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/commit/785d466bc733748fe66e83f15f6dec5f7a802c61 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/277d6d3cd67a36ef21c0ff2800694953a696c79c | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/8e196c4 | yes | commit 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/issues/185#issuecomment-8196955199 | yes | comment 200, on #185 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/issues/172 | yes | issue 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/commit/7fc6159ff4a6315a5d78e6c7fb33aa6434a2b119 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/50e49ae73cb55c5de0f709695e1de459f912b428 | yes | commit 200 | 200 |
| https://github.com/vertical-cloud-lab/byu-vcl/commit/c95c2b3d4a2dd9aa0435b08052fea2f20be58fd3 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/161#issuecomment-2917590292 | yes | comment 200, on #161 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/issues/170#issuecomment-5135805767 | yes | comment 200, on #170 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/a4ef317c738ef4e6dc74d370ab7834d6257986b8 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/b071ce72ef03965e23463dfc037a15c47ee62766 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/ad20a17/edison_output/followon/event_descendants_v2_answer.md | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/8e196c4/project_video_summaries/project_5.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/9c09b44/_projects/json_summaries/project_10.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/9c09b44/_projects/json_summaries/project_40.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/f55033351666cc479c7b1386a7d038c9dabb7d07 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/780cdd127610ee82c21f16f586011f097676dbcd | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/d0c87a8 | yes | commit 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/blob/9c09b44/_projects/json_summaries/project_41.json | yes | file 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/164 | yes | pull request 200 | 200 |
| https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/commit/4e2406dac7ba5b36bafcabb13cb89c68290e1fcf | yes | commit 200 | 200 |

## 4. Bare surnames

316 places in the ESI, the companion file and the exports hold "Shi" or "Tang" as a word. All but those listed here belong to a name that stays (Shi Xuan Leong, Yifeng (Oliver) Tang, the published author list of reference 3) or to the sentence that says so. None is left over.

