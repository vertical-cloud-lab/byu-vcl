# BO Hackathon manuscript: Digital Discovery revision (DD-ART-06-2026-000353)

Prepared 27 November 2026 and updated 29 and 30 December 2026 for
[issue 185](https://github.com/vertical-cloud-lab/byu-vcl/issues/185). This folder holds the
complete revised upload set, built from
[AC-BO-Hackathon PR 171](https://github.com/AC-BO-Hackathon/ac-bo-hackathon.github.io/pull/171)
at `8321260` plus the patches in [`patches/`](patches/) (0001 to 0030 are now applied on PR 171, at
`9c09b44`; 0031 onward apply on top of `9c09b44`). It replaces the 27 November set
(branch `claude/issue-185-20261127-1859`, `8e27023`), which replaced the 8 October set.

## Where it stands (29 December 2026)

- **Not submitted yet.** It goes in as a **Perspective**; the cover letter says so.
- **New Zenodo version:** draft 25766339 of the AC-BO Hackathon 2024 record, with the reserved
  DOI **10.5281/zenodo.25766339**, is not published, so the DOI does not resolve yet. Its
  `ac-bo-hackathon-2024-all-projects.md` already leaves Jiale Shi and Dandan Tang out of project
  22 (and its creators no longer include them); it still lists `project-22.zip`. The published
  version, 10.5281/zenodo.20496810, still names both.
- PR 171 is still at `8321260`.
- The CRediT statement has been rebuilt and is handled separately, so it is not in this folder.

## Upload set

"Replaces" refers to the six files of the original submission in the portal (screenshot in
issue 185). The portal rejects a file with the same name as one already there, so no file
below reuses a name.

| File | Portal designation | Replaces | Notes |
| --- | --- | --- | --- |
| [`cover-letter/cover-letter.docx`](cover-letter/cover-letter.docx) ([PDF](cover-letter/cover-letter.pdf)) | Cover letter field, or a file | Letter_to_Referees_BYU_letterhead_signed_fullpage.docx | **Draft.** Letterhead, editor's name, date, signature, and the bracketed authorship check. Says it goes in as a Perspective; declares the AI use and the authorship change. |
| [`response/Response_to_Referees_v2.pdf`](response/Response_to_Referees_v2.pdf) | Letter to Referees | Response_to_Referees.pdf (uploaded 29 December) | 6 pages. The 29 December letter without the authorship line under Other changes (the author change is in the cover letter only); otherwise the same text. Every page pointer rechecked against the manuscript PDF on 29 December. "Letter to Referees" is the portal's designation for it; the original cover letter was filed under it too. |
| [`manuscript/BO_Hackathon_Manuscript_Revised.pdf`](manuscript/BO_Hackathon_Manuscript_Revised.pdf) | Main Article | BO_Hackathon_Manuscript_Final.pdf | 26 pages, 0 unresolved references or citations. "Main Article" is the portal's name for the main file. |
| [`manuscript/BO_Hackathon_Manuscript_Revised_marked_changes.pdf`](manuscript/BO_Hackathon_Manuscript_Revised_marked_changes.pdf) | Revised manuscript with changes marked | (new) | 28 pages, latexdiff against the submitted source (`6d2c616`). The author list is typeset as it stands (latexdiff cannot mark it), so the two removals show only in the letters. |
| [`manuscript/BO_Hackathon_Manuscript_Revised_LaTeX_source.zip`](manuscript/BO_Hackathon_Manuscript_Revised_LaTeX_source.zip) | LaTeX source files | (new) | Unzipped into an empty folder and compiled with plain `pdflatex`/`bibtex`: 26 pages, 0 errors, 0 unresolved. Needs TeX Live 2023 (see below). |
| [`figures/Fig1.tif`](figures/) to `Fig5.tif` | Figure | (new) | Unchanged since 27 November. TIFF at 600 dpi or more at print width. |
| [`esi/ESI_AC-BO-Hackathon-2024-All-Projects_Revised.pdf`](esi/ESI_AC-BO-Hackathon-2024-All-Projects_Revised.pdf) | Supplementary Information | ESI_AC-BO-Hackathon-2024-All-Projects.pdf | **One complete ESI**, 20 pages: the Zenodo record's summary of all 45 projects (pages 1 to 14), then ESI Tables S1 (page 15), S2 (16) and S3 (18). `project-22.zip` left out (see the switch below). |
| [`toc/TOC_entry_revised.tif`](toc/TOC_entry_revised.tif) + [`toc/TOC_entry_revised.docx`](toc/TOC_entry_revised.docx) | Table of Contents Entry | TOC_entry.pdf | Renamed only. 8.0 x 2.7 cm at 600 dpi; the 202-character text is in [`toc/TOC_text.txt`](toc/TOC_text.txt). |
| [`das/Data_Availability_Statement_Revised.docx`](das/Data_Availability_Statement_Revised.docx) | Data Availability Statement | Data_Availability_Statement.docx | Generated from the manuscript's Data availability section, so the two match ([text](das/Data_Availability_Statement.txt)). |
| [`biographies/Author_Biographies.docx`](biographies/Author_Biographies.docx) | Other (or as the editor asks) | (new) | **Draft** biographies of Sterling G. Baird and Mehrad Ansari, 99 words each, with marked photo placeholders. Sources in [`author-biographies.md`](biographies/author-biographies.md). |
| CRediT statement | Other | Author_Contributions_CRediT.pdf | Rebuilt and handled separately. |

## What changed after the 29 December upload

1. **Response letter, v2.** The line "At their request, [the two former authors] are no longer
   authors" under Other changes is gone, with nothing in its place: the author change belongs in
   the cover letter only. Rebuilt with [`scripts/make_response_letter.sh`](scripts/make_response_letter.sh)
   (the AC-BO build, with pdflatex in the TeX Live 2023 image); the only change in the PDF's text is
   the deleted line, and every page pointer still matches the manuscript.
   [Patch 0031](patches/) makes the same change to `RESPONSE_TO_REVIEWERS.md` and
   `RESPONSE_TO_REVIEWERS.pdf` on PR 171 at `9c09b44` (tested: it applies cleanly and gives a PDF
   identical to `Response_to_Referees_v2.pdf`).

## What changed on 29 December

1. **New Zenodo DOI.** 10.5281/zenodo.20496810 is now 10.5281/zenodo.25766339 in the
   manuscript, both copies of the data availability statement, the cover letter, the response
   letter and the ESI.
2. **Project 22.** Its repository was private or removed when checked, and the link carried a
   GitHub username. Table III, ESI Table S2 and ESI Table S3 now say "repository no longer
   available" instead of linking it (one list in `process_spreadsheet.py` feeds all three), and
   ESI Table S2 says why. In the ESI, project 22's team leads are Qianxiang Ai and Christoph
   Griehl. The project, its summary and its video link stay. Section IV says 42 projects "had"
   a repository rather than "link to" one, and the Table V caption likewise; the counts are
   unchanged. The marked-up PDF shows the old GitHub icon as removed without its old link.
3. **One complete ESI** (`latex/esi.tex`, built by `scripts/make_esi.sh` in the AC-BO
   repository). Part 1 is `ac-bo-hackathon-2024-all-projects.md` from Zenodo draft 25766339,
   copied unchanged into `latex/esi_all_projects.md` (md5 `95239c20d863e18364cd39f941a29d7f`, the
   same as the draft's file; the draft itself was only read) and converted with pandoc. Part 2
   is ESI Tables S1 to S3. The original ESI had no numbered tables, so nothing was renumbered.
   - **The `project-22.zip` switch:** `PROJECT22_ZIP=1 scripts/make_esi.sh` keeps it in the file
     listing and in project 22's entry, as in the draft; the default, `0`, leaves it out. Use
     whichever matches the version you publish, and if it drops the zip, make the same edit to
     the record's markdown so the ESI and the record agree.
   - The build adds "GitHub: repository no longer available" to project 22's entry (every other
     entry has a GitHub line) and fails if the markdown changes in a way it does not expect.
4. **Perspective.** The cover letter says in one sentence that it goes in as a Perspective, and
   says "manuscript" where it said "the article". Nothing else called it a Paper or an article
   type. RSC's requirements are checked in the next section.
5. **CRediT** is off the open items.
6. **File names:** none of the three names the portal already holds is reused.
7. **Checks:** every PDF, docx, figure and the source zip searched ([results](#search-results));
   the zip compiled from an empty folder; every page pointer in the response letter rechecked
   (one corrected: the Acknowledgements run onto page 22, where Özkan's name is); the 30 patches
   applied to a fresh `8321260` checkout and reproduce the build tree exactly.

## RSC requirements for a Perspective

From the [Digital Discovery author guidelines](https://www.rsc.org/publishing/publish-with-us/publish-a-journal-article/digital-discovery),
checked 29 December 2026.

| Requirement | What the guidelines say | This submission |
| --- | --- | --- |
| Article type | "Perspectives present an authoritative state-of-the-art account of a research field." Nothing says they are invited only, and nothing covers changing type at revision. | **Needs the editor.** The ID is an article ("ART") ID; ask the office to accept it as a Perspective. The ID may change. The 2023 LLM hackathon paper (reference 3, 53 authors) appeared in this journal as a Perspective (10.1039/D3DD00113J). |
| Length | No limit for Perspectives (only Communications and Opinions have one). | About 12,700 words from the Introduction to Conflicts of interest, 8,500 of them the 45 project summaries; 26 pages; 113 references. Met, but long: Energy & Environmental Science, for one, asks for 5,000 to 10,000 words of text in a Perspective, and the editor could ask for the summaries to move to the ESI. |
| Biographies | Not required by Digital Discovery, and no word limit. Photos "4 cm wide x 5 cm high (individual photograph)", "minimum 600 dpi", "TIFF, PDF or JPEG". | **Not met yet:** two drafts here, 99 words each (Chemical Science allows 200 words for a Perspective biography and 100 for a Review's); photos missing (at least 945 x 1181 px). |
| Data availability | "A data availability statement (DAS) is required to be submitted alongside all articles." Journal rule: "Referees must have access to the code and data during the peer-review process." | Statement present, after Conflicts of interest. **Not met until the Zenodo version is published:** the reserved DOI does not resolve, so referees could not reach the code. |
| Code DOIs | "DOIs for both the most recent and archived versions of the software or code" go in the DAS at acceptance. | Planned: the DAS promises a snapshot of the hackathon repository at acceptance. |
| Abstract | "around 50 to 250 words" | 184 words. Met. |
| TOC entry | Required at revision; at most 8 cm x 4 cm, TIFF at 600 dpi or more; text "1-2 sentences long, using a maximum of 250 characters". | 8.0 x 2.7 cm at 600 dpi; one sentence, 202 characters. Met. |
| More than ten co-authors | The corresponding author must give the editor each co-author's contribution. | The CRediT statement, handled separately. |
| AI and LLM use | Declare AI tools in the Acknowledgements; for LLMs give the model identifier and generation date, and "Provide log files that include the inputs and outputs used in their study." | Declared, with models and dates. **Inputs not archived:** the summarization prompt and transcripts (Mehrad). |
| Corresponding authors | Two are allowed; name them on the first page and in the cover letter. A different present address goes in a footnote. | Both named. **Check:** Mehrad Ansari's own site says he moved to Lila Sciences in June 2025, but the manuscript gives only the Acceleration Consortium and a utoronto.ca address. |

## Search results

`scripts/search_upload_set.py` searched the text, the link targets and the metadata of every
PDF, the XML of every docx, every file in the source zip, and (by OCR) every figure and image,
for the two names (full names, initials and first names alone), the GitHub username behind
project 22's old link (and Dandan Tang's handle and Jiale Shi's e-mail name), and the old DOI.
Full output, with the context of every match: [`search-results.md`](search-results.md).

| File | Jiale Shi | Dandan Tang | Username | Old DOI |
| --- | --- | --- | --- | --- |
| cover letter (docx and PDF) | 1 | 1 | 0 | 0 |
| response letter (v2) | 0 | 0 | 0 | 0 |
| manuscript PDF | 1 | 0 | 0 | 0 |
| marked-up PDF | 1 | 0 | 0 | 3 |
| source zip | 1 | 0 | 0 | 0 |
| ESI, DAS, TOC, biographies, Figs. 1 to 5 | 0 | 0 | 0 | 0 |

- **Cover letter:** the authorship note, as intended. The response letter no longer names them (v2).
- **Manuscript, marked-up PDF and source zip, "J. Shi":** reference 3, Jablonka et al. 2023,
  *14 examples of how LLMs can transform materials science and chemistry* (Digital Discovery),
  lists Jiale Shi among that paper's authors. This is their published co-authorship of a cited
  paper, not an authorship of this one, and was left as it is. If it should go, the entry's
  author list in `latex/references.bib` could be shortened to "et al.", but references
  elsewhere in the manuscript list every author.
- **Marked-up PDF, old DOI:** the submitted version's sentence ("archived on Zenodo at
  10.5281/zenodo.20496810"), shown as deleted, and its two link targets. That is what a
  marked-up file is for; the revised text cites only the new DOI.
- Yifeng (Oliver) Tang and Shi Xuan Leong are still in the manuscript and the ESI, and two
  cited authors with similar first names (Jiale Y. Wang, Jialei Wang) were not counted.
- Not in the upload set, but public: patches 0006 and 0020 (27 November) add the old project 22
  rows with the username, and 0026 removes them, so the username is in `patches/`. The AC-BO
  repository's project 22 page and registration CSV still name both people and link the
  repository.

## What still needs a person

In roughly this order:

1. **Publish the new Zenodo version (Sterling)** before submitting, so the DOI resolves and
   referees can reach the code. Decide `project-22.zip` first: if the version keeps it, rebuild
   the ESI with `PROJECT22_ZIP=1`; if it drops it, make the same edit to the record's markdown.
2. **Check the revision is still open and ask about the type (Sterling).** In ScholarOne, find
   DD-ART-06-2026-000353 and its due date (Gage submitted the original, so the draft may be in
   his Author Center). Ask DigitalDiscovery-rsc@rsc.org to accept the revision as a Perspective.
3. **Authorship change (Sterling).** Remove Jiale Shi and Dandan Tang in the portal's author
   step, and send the e-mail in [`authorship-change-email.md`](authorship-change-email.md) with
   their requests. RSC needs every author's agreement, and the office may send a form.
4. **Biographies (Sterling, Mehrad Ansari).** Approve or edit the two drafts and supply the
   photos (4 x 5 cm, 600 dpi or more). Mehrad: confirm your current affiliation; if you have
   moved, add a present-address footnote and use a corresponding e-mail you still read.
5. **Read and approve the AI statement (Sterling)** in the Acknowledgements and the cover
   letter: the models, whether anyone checked the Table IV assignments by hand, and the dead
   ChatGPT link in the abstract's source comment.
6. **Cover letter (Sterling):** letterhead, editor's name, date, signature, and the bracketed
   check in the authorship paragraph. Do not mention the invitation in the letter; RSC wants
   that in the submission form only.
7. **Participant spreadsheet (Sterling).** `AC-bo-hackathon-2024.csv` in the public AC-BO
   repository holds 131 participants' e-mail and postal addresses, and the Data availability
   statement sends referees to that repository.
8. **Apply the new patches to PR 171 (Sterling)**, so the repository matches what is uploaded.
   0001 to 0030 and the two-typo fix below are already on `copilot/address-dd-reviewer-feedback`
   (`9c09b44`). On top of it: `git am --keep-cr docs/bo-hackathon-submission/patches/003[1-9]-*.patch`.
   For a fresh `8321260` checkout instead: `git am --keep-cr` on 0001 to 0030, then
   `sed -i 's/Los Angles/Los Angeles/g; s/Departmentt/Department/' latex/authors-hardcoded.tex`
   (two affiliation typos kept out of the patches, because that file's context lines carry
   co-authors' personal e-mail addresses).
9. **Decisions on project 22 (Sterling)**, none blocking: its video, linked from Table III and
   ESI Table S3, is on Jiale Shi's own YouTube channel; the hackathon website's project 22 page,
   which Table III's caption points to, still lists both people as team leads with their GitHub
   handles and links the removed repository; and reference 3 above.
10. **Summarization prompt and inputs (Mehrad Ansari)**, to archive with the raw outputs (the
    journal asks for LLM log files with inputs and outputs). Without them, say in the letter
    that the prompt was not kept.
11. **Upload** the files in the table above and delete the six original files the revision
    carries over (the original manuscript and ESI still name both people), update the abstract
    in the form, check ScholarOne's built PDF, and submit.

Still open from 27 November, none blocking: Fig. 1 may need "Adapted from ref. 2 (CC BY 4.0)"
in its caption; authors employed by Merck KGaA, which develops BayBE, under conflicts of
interest; and a Zenodo snapshot of the AC-BO repository at acceptance.

## Changes in the 27 November set

The 8 October set was `8321260` as it stood. Patches 0001 to 0025 changed:

1. **Referee 4, point 3 (datasets).** The fix for AC-BO issue 176 (`0258d7a`) sat on an
   unmerged branch, so the 8 October reply pointed to a "future work section" that did not say
   what it claimed. Ported: thirteen summaries name their data source, Section IV gains a
   data-provenance paragraph, and the reply points to them.
2. **RSC's AI policy.** Generative-AI use is declared in the cover letter and, with model
   names, in the Acknowledgements
   ([author responsibilities](https://web.archive.org/web/20261013084246/https://www.rsc.org/publishing/journals/processes-and-policies/author-responsibilities)).
3. **Numbers that changed with the author list:** Section VI recounted for 124 authors (73
   students, 94 with a visible output, 56 of the students; percentages unchanged); nine faculty
   moves became eight.
4. **References** checked against Crossref ([`reference-check.md`](reference-check.md)): three
   wrong DOIs, seven wrong author lists, four preprints since published, 27 missing DOIs, five
   duplicates, BayBE cited as its paper, and Ament et al. cited where *Sustainable concrete via
   Bayesian optimization* had been cited by mistake.
5. **Table III and Table V.** Table III linked project 15 to project 13's repository; links now
   come from the project pages. Table V: 19 MIT and 5 inaccessible, checked 27 November.
6. **ESI Tables S2 and S3 (new):** repository status per project (Referee 1's documentation,
   dependency and maintenance request; Referee 4's point 2), and the full URL behind every
   Table III icon (Referee 4, minor 11).
7. **Presentation:** Data availability after Conflicts of interest with full URLs; follow-up
   papers in Section VI as numbered references; Gavel and Crowd-BT cited; the summaries'
   generation date; accented names extract correctly; Scientific lessons covers batch size and
   overhead.
8. **From an independent second-round read:** Table I's ninth place is project 45; five
   continents, not four; seven projects without video; project 23, not 1, is the case of little
   advantage over random search; mixed teams not claimed as an asset; formulas; model phrasing
   in three summaries; the hackathon-definition quote sourced; LinkedIn tracking tokens removed;
   the consent question (R4.13) answered.

The full mapping from each referee point to the revision is in
[`point-by-point-check.md`](point-by-point-check.md).

## What referees may still come back on

1. **The summarization prompt and inputs** (see item 10 above).
2. **Classification criteria.** Table IV's categories were proposed by an AI agent and are not
   defined beyond "mature software"; the first-place project (23) and two projects that became
   papers (15, 36) are "preliminary concept".
3. **Consent and ethics beyond Figs. 4 and 5:** the per-person review in Section VI lives in a
   public GitHub comment; Fig. 3 contains third-party thumbnails and logos; Table III uses brand
   icons.
4. **Confidentiality:** the referee reports are quoted in full in public AC-BO issue 170.
5. **Counts that need a list:** "roughly 19 of the 45 projects" continued, and "6 of 45 (8
   under a broader definition)" used LLMs.
6. **Affiliations:** duplicate institution names, ETH Zurich and EPFL merged in one, and a DTU
   affiliation with an Athens address.

## How this was built

- **Manuscript, latexdiff and ESI:** `texlive/texlive:TL2023-historic` in Docker. TeX Live 2024
  and 2025 cannot build the manuscript: `revtex4-2` (2022/06/05, still current) replaces
  internals of `array` that `array` v2.6 rewrote, so every table with array-style columns stops
  with "Extra \or". The manuscript: `latexmk -pdf -shell-escape main.tex`. The marked-up PDF:
  `scripts/make_latexdiff.sh`. The ESI: `scripts/make_esi.sh` (pandoc 3 for Part 1, on the
  runner, then `pdflatex esi.tex` twice in the image).
- **Source zip:** [`scripts/make_source_zip.sh`](scripts/make_source_zip.sh) lays out the source
  with [`make_source_tree.py`](scripts/make_source_tree.py) (the two shell-escape pipes replaced
  with their output; only the files the build reads; the commented-out personal e-mail
  addresses dropped, leaving the two printed corresponding-author addresses), compiles it once
  for `main.bbl`, zips it, then unzips it into an empty folder and compiles it there with plain
  `pdflatex`/`bibtex`. The same script reproduces the 27 November zip exactly from the 27
  November tree. The clean build has the same 26 pages and the same text as the manuscript PDF;
  a few lines on pages 8 and 9 break differently, because TeX typesets the inlined text very
  slightly differently from text read through a pipe.
- **Response letter:** `scripts/make_response_letter.sh` in the AC-BO repository (pandoc), with
  `pdflatex` in the same image.
- **Cover letter:** [`scripts/make_cover_letter.sh`](scripts/make_cover_letter.sh) (pandoc).
- **Data availability statement:** [`scripts/make_das.py`](scripts/make_das.py) takes the
  section from `main.tex`.
- **Biographies:** [`scripts/make_biographies.py`](scripts/make_biographies.py).
- **Search:** [`scripts/search_upload_set.py`](scripts/search_upload_set.py).
- **Figures:** lossless TIFF (Deflate), RGB, white background, resolution tag set to the print
  width (27 November, unchanged).
