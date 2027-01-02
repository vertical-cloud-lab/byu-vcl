# BO Hackathon paper: revised submission files (v4)

Files for the revision of "Bayesian Optimization Hackathon for Chemistry and Materials" (Digital Discovery,
DD-ART-06-2026-000353), built on 30 December 2026 and, for the manuscript files, again on 2 January 2027 (v4),
from AC-BO PR 171 at `9c09b44` plus the two patches in [`patches/`](patches/). Nothing here has been uploaded, submitted or published. The original June cover letter is
used, so this folder has no cover letter.

## What changed in v4

- **AI statement.** The clause after the Zenodo link ("; they are not complete session logs, and they do not
  include the January 2025 summarization prompt, which is not in the hackathon repository") is cut, so the
  sentence ends at the link and the next sentence is "The authors reviewed and edited all AI-generated
  content...". Nothing else in the text or the figures changed. Rebuilt as `_v4`: manuscript, marked-up copy
  (latexdiff against the same baseline, `6d2c616`) and LaTeX source zip; [patch 0032](patches/) carries the same
  cut. The ESI files, the Zenodo folder, the data availability statement and the response letter are unchanged.
- **Checks.** The text of each v4 PDF differs from v3 only by that clause. Pages 1 to 21 of the manuscript and 1
  to 23 of the marked-up copy are unchanged; after that, the reference list starts a few lines higher, so its page
  breaks move. In the zip only `main.tex` changed. The marked-up build log has the same 24 latexdiff table-markup
  errors as a rebuild of v3 on the same machine, whose text matches the committed v3 copy.

## What changed in v3

- **AI history (ESI).** Sessions and passages that concerned only paper administration, journal uploads or
  repository settings are not included, and the prompts and outputs are as recorded, lightly edited for privacy and
  consistency (rules in [`ai-history/clean.py`](ai-history/clean.py)). 77 rows; every count and the figure are
  recomputed. Every permalink points to one Zenodo record, version DOI
  10.5281/zenodo.25774361 (reserved, unpublished until its files are checked).
- **Zenodo folder.** [`ai-history/zenodo/`](ai-history/zenodo/) holds the record's files, ready to upload (see
  below). The lookup command was tested against the local file.
- **AI statement and data availability statement.** Checked against the records (see "The AI statement" below)
  and pointed to the ESI and the new DOI. Rebuilt as `_v3`: manuscript, marked-up copy, LaTeX source zip and data
  availability statement. [Patch 0032](patches/) replaces the earlier patch 0032 for AC-BO PR 171.

## Files

| File | Portal designation | Notes |
| --- | --- | --- |
| [`response/Response_to_Referees_v2.pdf`](response/Response_to_Referees_v2.pdf) | Letter to Referees | 6 pages, unchanged. Its page pointers were rechecked against the v4 manuscript: pages 1 to 21 are unchanged from v3, and page 22 still holds the Acknowledgements with the AI statement, so every pointer (pages 20, 21 and 22) still holds. It refers to no cover letter. Source: [`response/Response_to_Referees.md`](response/Response_to_Referees.md). |
| [`manuscript/BO_Hackathon_Manuscript_Revised_v4.pdf`](manuscript/BO_Hackathon_Manuscript_Revised_v4.pdf) | Main Article | 26 pages, 0 errors, 0 unresolved references or citations. |
| [`manuscript/BO_Hackathon_Manuscript_Revised_marked_changes_v4.pdf`](manuscript/BO_Hackathon_Manuscript_Revised_marked_changes_v4.pdf) | Revised manuscript with changes marked | 28 pages, latexdiff against the submitted source (`6d2c616`), 0 unresolved. |
| [`manuscript/BO_Hackathon_Manuscript_Revised_LaTeX_source_v4.zip`](manuscript/BO_Hackathon_Manuscript_Revised_LaTeX_source_v4.zip) | LaTeX source files | Unzipped into an empty folder and compiled with plain `pdflatex`/`bibtex`: 26 pages, 0 errors, 0 unresolved. Its text is that of the v4 PDF, except that one line falls at the foot of page 8 instead of the top of page 9. Needs TeX Live 2023. |
| [`esi/ESI_AC-BO-Hackathon-2024-All-Projects_Revised.pdf`](esi/ESI_AC-BO-Hackathon-2024-All-Projects_Revised.pdf) | Electronic Supplementary Information | The project ESI, unchanged. |
| [`esi/ESI_AI_History.pdf`](esi/ESI_AI_History.pdf) | Electronic Supplementary Information | *History of the AI prompts and posted outputs*, 41 pages (a copy of `ai-history/zenodo/ESI_AI_History.pdf`). |
| [`esi/ESI_AI_History_Outputs.zip`](esi/ESI_AI_History_Outputs.zip) | Electronic Supplementary Information | Its companion file (HTML and JSONL), zipped. |
| [`figures/Fig1.tif`](figures/) to `Fig5.tif` | Figure | Unchanged. |
| [`toc/TOC_entry_revised.tif`](toc/TOC_entry_revised.tif) + [`.docx`](toc/TOC_entry_revised.docx) | Table of Contents Entry | Unchanged; text in [`toc/TOC_text.txt`](toc/TOC_text.txt). |
| [`das/Data_Availability_Statement_Revised_v3.docx`](das/Data_Availability_Statement_Revised_v3.docx) | Data Availability Statement | Generated from the manuscript's Data availability section ([text](das/Data_Availability_Statement_v3.txt)). |
| [`biographies/Author_Biographies.docx`](biographies/Author_Biographies.docx) | Author biographies | Unchanged. |

## The Zenodo record (10.5281/zenodo.25774361)

Upload the files of [`ai-history/zenodo/`](ai-history/zenodo/) as they are:

| File | Contents |
| --- | --- |
| `github-threads.jsonl` | The cleaned threads of both repositories in one file: AC-BO 159 to 168 and 170 to 176, byu-vcl 185 and 186 (631 records, conversation-archive format). |
| `ESI_AI_History.pdf` | The SI, 41 pages. |
| `ESI_AI_History_Outputs.html`, `ESI_AI_History_Outputs.jsonl` | The companion file. |
| `sessions.csv`, `prompts.jsonl` | The session table and the prompts. |
| `README.md` | What the files are, and how to look an item up. |

Lookup, tested on the local file:
`jq -c 'select(.id == 5348222241 and .kind != "event") | {kind, url, user, created_at, body}' ai-history/zenodo/github-threads.jsonl`.
After publication the same filter works on
`https://zenodo.org/api/records/25774361/files/github-threads.jsonl/content`.

## The AI statement

As in [patch 0032](patches/), in the Acknowledgements of the v4 manuscript:

> Generative AI tools were used in preparing this article. Draft project summaries were generated from the video
> transcripts in January 2025, as described in Section III: OpenAI's GPT-4o made first drafts of five summaries,
> which were then regenerated, so that none of their text remains in the summaries, and Anthropic's
> claude-3-5-sonnet-20240620 (temperature 0.3) made the drafts that the organizers edited. The GitHub Copilot
> coding agent was used in May 2025 to add the references cited in the project descriptions to the bibliography,
> and in May and June 2026, with Anthropic's Claude Opus 4.8 selected for five of the requests, to make the
> graphical abstract of the first submission and to edit the front matter and acknowledgements. The summaries of
> six of the projects without a video were drafted from their project pages and repositories with the GitHub
> Copilot coding agent in July 2026 and with Anthropic's claude-opus-5 in August 2026. During the revision (July to
> December 2026), Edison Scientific's literature (PaperQA) and data-analysis (Finch) agents were used to search the
> literature for the new sections and to propose the project classification in Table IV and ESI Table S1, and
> Anthropic's claude-opus-5 and claude-fable-5 with Edison's literature agent compiled the follow-up review in
> Section VI in August 2026. The interview cited in Section V was transcribed with faster-whisper (small.en model)
> in September 2026. Anthropic's claude-opus-5, claude-fable-5 and claude-opus-5-5, run through Claude Code, and the
> GitHub Copilot coding agent were used to draft and edit revised text and the response to referees; to write the
> deterministic image-processing scripts that outline the labels in Fig. 2 and pixelate participant names in Figs.
> 4 and 5 (no generative editing of images) and the script that generates the table of contents graphic; to edit
> the LaTeX source; and to check the references against Crossref. The prompts and the outputs the tools posted
> (issue and pull request comments, commits and the Edison task files) are listed in the ESI (*History of the AI
> prompts and posted outputs*), which also gives the record behind each model named here, and are archived on
> Zenodo at https://doi.org/10.5281/zenodo.25774361. The authors reviewed and edited all AI-generated content and
> take full responsibility for the content of this article.

The record behind each model (SI Section 1.5 and Table 3; rows are those of the SI):

| Model | Evidence |
| --- | --- |
| GPT-4o | AC-BO PR 159's description ("Generated few summaries with gpt-4o"), for commit `8e196c4` (row 1). [`checks.md`](ai-history/checks.md) Section 4: no run of six or more words reaches the edited summaries only through a GPT-4o draft, and the same holds for the next two rounds of drafts (`99d6af9`, whose model is not recorded, and `cea1424`). |
| claude-3-5-sonnet-20240620, temperature 0.3 | The manuscript's Section III; commit `cea1424` ("switched to sonnet", row 3) before `a8f8042` (row 4). Section III's wording is unchanged and still matches. |
| Claude Opus 4.8 | The `@copilot+claude-opus-4.8` selector in rows 20, 23, 25, 28 and 32 (graphical abstract, PR 164; front matter, PR 166), May and June 2026. All of these commits reached AC-BO main. |
| claude-opus-5 | The AC-BO Claude workflow file at `37a8c78` (31 July 2026, "Change model from claude-fable-5 to claude-opus-5"), which passes `--model claude-opus-5`; it is the head commit of the runs of rows 40 to 48 (31 July to 19 August 2026). No commit trailer, reply or pull request text names it, and those run logs have expired (HTTP 410). Evidence in [`ai-history/data/workflow-runs.json`](ai-history/data/workflow-runs.json). |
| claude-fable-5 | Commit trailers ("Claude Fable 5") of rows 50, 52, 67, 68 and 70 to 75; for row 49, the workflow file at `2b0f956`, under which a bare `@claude` runs claude-fable-5. |
| claude-opus-5-5 | Commit trailers ("Claude Opus 5.5") of row 77; the surviving log of row 76's run, whose Claude Code start-up line names claude-opus-5-5. |
| Copilot coding agent (model not recorded) | Rows 5 to 19, 21, 24, 26, 27, 29 and 35 (no selector; GitHub does not record the default model). |
| Edison agents, faster-whisper | Job names in the task files; row 70's reply ("transcribed it with faster-whisper (small.en)"). |

Row 59 asked for "opus" (19 August 2026, byu-vcl). The byu-vcl workflow passed the alias to Claude Code, which
resolved it at run time; the run log that would name the model has expired, so its version is not recorded. That
row annotated review videos in byu-vcl and changed no manuscript file.

## Patches for AC-BO PR 171

Apply on `9c09b44` (the head of PR 171) with `git am --keep-cr`:
[`0031`](patches/0031-Response-letter-drop-the-authorship-line-from-Other-.patch) (response letter, as before)
and [`0032`](patches/0032-AI-statement-and-data-availability-the-records-behin.patch) (AI statement, data
availability, rebuilt `copilot-main-fixed.pdf` and `copilot-main-diff.pdf`). Both were tested on a fresh
worktree of `9c09b44`; the result is the tree the v4 files were built from. Patches 0001 to 0030 are already in
PR 171 at `9c09b44`.

## Checks

- [`ai-history/checks.md`](ai-history/checks.md): coverage (every request and reply in the threads has a row or
  is left out by `clean.py`), prompt text against the uncleaned source, the Edison queries against their files,
  40 random links checked live (40 of 40 pass), the GPT-4o check, `clean.leftovers` on every output, and the
  figures derived from the author count, recomputed from `trajectories.json` and checked against the manuscript.
- [`search-results.md`](search-results.md): every final file in this folder, the Zenodo folder included,
  searched for the name terms of `clean.py` and the phrases given in the request on issue 185, with each hit
  listed by file and line, page or row (name hits without their text).
- [`search-results-zenodo.md`](search-results-zenodo.md): every file in `ai-history/zenodo/` and every member of
  the ESI zip, searched for the terms of the request of 30 December on issue 185, with each hit explained by file
  and row.
- The SI PDF was read page by page: no layout problems, and four text fixes (pages 1, 5, 34 and 41). The pages
  that changed on 30 December (1, 2, 3, 7, 13, 22, 26 and 40) were read again: no layout problems, and every page
  starts and ends where it did.

## How this was built

- **Threads:** `ai-history/export_threads.py collect` (GitHub API, conversation-archive tools) then `clean`, which
  runs the archive's own redaction and `clean.py` and writes `zenodo/github-threads.jsonl`. After a change to
  `clean.py`, `export_threads.py reclean` and `export_commits.py reclean` apply it to the existing files in place.
  `export_edison.py`, `export_commits.py` and `export_summaries.py` read an AC-BO clone with every branch.
- **SI:** `sessions.py` turns the records into sessions; `build_history.py` writes the HTML, the companion file,
  the figure and the data files; `make_pdf.sh` prints the PDF with headless Chrome (PyMuPDF in a virtual
  environment, `PYTHON=...`) and writes the copies in `esi/`; `check_history.py` writes `checks.md`.
- **Manuscript, latexdiff:** `texlive/texlive:TL2023-historic` in Docker (TeX Live 2024 and 2025 cannot build
  `revtex4-2` tables): `latexmk -pdf -shell-escape main.tex` and the AC-BO repository's
  `scripts/make_latexdiff.sh`.
- **Source zip:** [`scripts/make_source_zip.sh`](scripts/make_source_zip.sh) with
  [`make_source_tree.py`](scripts/make_source_tree.py). **Data availability statement:**
  [`scripts/make_das.py`](scripts/make_das.py). **Response letter:**
  [`scripts/make_response_letter.sh`](scripts/make_response_letter.sh). **Biographies:**
  [`scripts/make_biographies.py`](scripts/make_biographies.py). **Search:**
  [`scripts/search_final_files.py`](scripts/search_final_files.py) and
  [`scripts/search_zenodo_files.py`](scripts/search_zenodo_files.py).
