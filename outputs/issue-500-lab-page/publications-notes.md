# Publication list: how it was built (3 Dec 2026)

Provenance for `docs/lab-page/publications.yml` as first drafted for #500. The weekly refresh keeps the YAML up to date; this file is not updated.

**The YAML lists 40 items, not the 41 below:** JARVIS-Leaderboard is left out until Sterling decides (item 1 under "Included, but worth checking"). Titles in the YAML write en and em dashes as hyphens.

- **ORCID iD:** 0000-0002-4491-6876 (Sterling G. Baird). It was the only hit in the ORCID expanded search. Employment confirms the identity: Assistant Professor, Mechanical Engineering, BYU (2025-12–); Acceleration Consortium (2023-06–2025-06); PhD research assistant, Materials Science & Engineering, University of Utah (2020-08–2023-08).
- **Check run:** 2026-12-03, 10:05–10:19 UTC.

## Sources

- **ORCID:** 44 work groups (18 journal-article, 19 preprint, 1 working-paper, 6 data-set) with 44 unique DOIs.
- **Crossref:** 64 unique DOIs with an author whose given name starts with "Sterling" and whose family name is "Baird". These came from `query.author` ("Sterling G. Baird", rows 0–1000; "Sterling Baird", 1000 rows), `filter=orcid:`, and the ChemRxiv-prefix, posted-content and 2024+ sweeps. Relevance-ranked author queries missed ChemRxiv records with large author lists until the filtered sweeps were run, so other large-collaboration items could still be missing.
- **arXiv API:** 8 entries for "Sterling Baird" / "Sterling G. Baird".
- **DataCite** (creator name and ORCID searches) was used only to find leads. It turned up the ETH repository copy that led to the Chemical Reviews 2024 paper, which was then verified on Crossref.

## DOI checks

- 85 DOIs were checked against `https://doi.org/api/handles/`. All 85 returned responseCode 1 (registered).
- Metadata came from Crossref, or from DataCite for the arXiv and Zenodo DOIs.
- Every listed item, and every `preprint_doi`, has Sterling Baird on its author list.

## Final list (before JARVIS-Leaderboard was left out)

- **41 items:** 29 journal articles, 1 book chapter, 11 preprints; 2019–2026.
- **`source` field:** both = 24, crossref = 14, arxiv = 3. Chemical Reviews is labelled crossref, although it was found through DataCite. "What is missing in autonomous discovery" is labelled arxiv: it was found on arXiv and verified on Crossref.

## Items left out or uncertain

### Included, but worth checking before publishing

1. **JARVIS-Leaderboard** (arXiv 2306.11688, 2023). Sterling G. Baird is on the arXiv author list (38 authors) but **not** on the published npj Computational Materials version (10.1038/s41524-024-01259-w, 37 authors). It is listed as a preprint only. Decide whether to keep it.
2. **Advanced Science 2026** (10.1002/advs.78012) ← **arXiv 2601.09626** ("From Prompt to Protocol: Fast Charging Batteries with Large Language Models"). The two have different titles and no Crossref relation links them. The four authors are identical and in the same order, and both are about LLM-driven battery fast-charging optimization, so the arXiv record was folded in as `preprint_doi`.
3. **Matter 2022** "What is a minimal working example for a self-driving laboratory?" ← **SSRN 10.2139/ssrn.4164234** ("...for a Materials Acceleration Platform?"). The titles differ and there is no Crossref relation. The same two authors wrote both, and SSRN hosts Cell Press preprints, so it was folded in as `preprint_doi`.
4. **Matter 2024** "NLP meets materials science" ← ChemRxiv wd5cr (v1/v2 had a different title), and **Digital Discovery 2024** "frugal twin" review ← ChemRxiv 6z9mq. Neither has a Crossref relation. Both were matched by title and author list.
5. **Microscopy and Microanalysis** 10.1017/s1431927621013611 (EBSD grain-boundary position). It is not on ORCID, and Crossref lists the name as "Sterling Baird" with no ORCID attached. The co-authors are his BYU group (Fullwood, Homer, Johnson), and it is a full article (vol. 28(1), pp. 96-108), not a meeting abstract, so it is included.
6. **"Towards a Quantitative Cartography of the Grain Boundary Energy Landscape"** (ChemRxiv 2021, unpublished). It may be an early form of Acta Materialia 2026 "Characterization of the grain boundary fundamental zone..." (overlapping authors, related topic). The titles differ and there is no relation link, so both are kept separate.
7. **Unpublished preprints that may since have been published:** "Democratizing self-driving labs through user-developed automation infrastructure" (ChemRxiv 2025), "Structure feature vectors derived from Robocrystallographer..." (2023), the CrabNet benchmark dataset (2023), "Honegumi RAG Assistant" (2025) and "On the Need for Autonomous Science Instruments" (2026). A Crossref title search found no published version of any of them.
8. **Dates use Crossref `issued`**, which is the earlier of online and print. J. Mater. Sci. shows 2019-10-25 although its volume year is 2020. Microscopy and Microanalysis shows 2021-11-15 although its print date is 2022-02.

### Left out

- **Journal of Brief Ideas** posts on Zenodo (10.5281/zenodo.6970226, .7369996, .7556225). These are short idea notes, not papers or preprints.
- **"AC-BO Hackathon 2024 — All Projects"** (Zenodo report, 10.5281/zenodo.20436311 and its versions). This is a project compilation. The hackathon's ChemRxiv paper (10.26434/chemrxiv-2025-dzh5z) is listed instead.
- **6 figshare datasets** on ORCID, plus many Zenodo software/dataset deposits (mat_discover, xtal2png, pymatviz, matsci-opt-benchmarks, etc.) and a Code Ocean capsule.
- **Duplicates:** 10.33774/chemrxiv-* (an old alternate DOI for the same ChemRxiv versions, 5 DOIs), older preprint versions, and repository copies of published papers (ETH, KIT, Cambridge Apollo, Humboldt).
- **Peer-review records** (10.1039/...review*) attached to Digital Discovery articles.
