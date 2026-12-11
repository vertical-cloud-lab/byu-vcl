# Pre-registration: closed data vs. open data (issue #380, round 2, part 4)

Written 2026-12-02 at about 18:40 UTC and committed before any of the data below was fetched. The only calls made
beforehand checked that the sources answer and what their fields are called: the column names of Epoch AI's
`notable_ai_models.csv`, the field names of one Hugging Face Hub API response (the two most-downloaded datasets,
which showed that the download ranking is topped by an unremarkable personal dataset with 4.1M downloads in 30 days)
and three Wayback Machine index rows for `arxiv.org/robots.txt`. No hypothesis-relevant count was computed.

## The request

> continue. Also, consider from the angle of what is closed vs. open. Look at this through the lens of data, closed
> data vs. open data.

Parts 1 to 3 asked what open *software and hardware* earn the people who pay for them. Data is a different good. It
can't be sold twice once it is open, it is what AI models are made from, and AI has created a market for licensing
closed data. This part asks six questions an investor would ask before backing a venture that opens its data, such
as one built on DAL, whose autonomous runs produce data as their main output.\*

## I am not blind

I know several of the cases before counting: the PDB trained AlphaFold; Periodic Labs and Lila Sciences raised large
sums on proprietary lab data; Wiley, Taylor & Francis, Reddit and News Corp disclosed AI licensing income; Wikimedia
signed AI licensing deals in 2026; AI crawlers have loaded open infrastructure (part 1's evidence file). The bars
below are set so that these known cases can't decide a result on their own, and every case in a frame is counted,
including those that cut against the concern.

## Hypotheses

Numbering continues from part 2 ([`../owners/PREREGISTRATION.md`](../owners/PREREGISTRATION.md)). Each is phrased as an
investor's concern, with the result that would weaken it.

| # | Concern | Test | Concern stands if | Concern weakened if |
| --- | --- | --- | --- | --- |
| H12 | Popular open data is released by organizations that don't sell data, so a company that sells data competes with free data paid for by others (the data version of H7) | Frame C: share of likes by owner class | Core companies hold less than half the likes held by all companies (core + complement) | Core companies hold at least half |
| H13 | Open data creates value that others capture: AI models for science are trained mostly on open data, by industry, and kept closed | Frame D: (a) share of models with stated training data that used open data only; (b) among those, the share with an industry developer; (c) among those industry models, the share without open weights | (a) ≥ 70%, (b) ≥ 50% and (c) ≥ 50% | (a) < 50%, or (b) or (c) < 33% |
| H14 | The open commons is closing to AI, so an open-data strategy loses part of its reach and the commons that open science relies on shrinks | Frame E: share of open-group hosts whose robots.txt blocks at least one AI training crawler from the whole site, now and in mid-2023 | Share now ≥ 20% and up ≥ 10 points since 2023-06 | Share now < 10%, or up < 5 points |
| H15 | Opening data forgoes material AI licensing income that closed owners now earn | Frame F: disclosed AI licensing income as a share of the owner's revenue for the same years, annualized | Median ≥ 5% | Median < 2% |
| H16 | Private capital in AI for science goes to closed data, so an open-data venture competes for capital against a closed-data thesis that investors prefer | Frame G: share of disclosed capital raised by companies classed `closed` | ≥ 75% | < 50% |
| H17 | The open data infrastructure that AI for science depends on runs on thin, mostly public budgets, a supply risk for anyone building on it | Frame H: median latest annual budget, and the share whose largest funder is a government | Median < $10M and at least half mostly government-funded | Median ≥ $10M, or fewer than a third mostly government-funded |

Results between the two bars are reported as "on the line". H13 (a) on its own is not a concern: it measures how much
open data is worth to model builders, and is reported whichever way it falls.

## Frames (fixed before fetching)

- **Frame C, popular open data.** The 1,000 most-liked public datasets on the Hugging Face Hub on 2026-12-02, from
  the public API sorted by likes (likes play the role that stars played in part 2; downloads are reported as a
  sensitivity, since the probe showed the download ranking is noisy). Owners are the dataset namespaces. Personal
  accounts are classed `individual` automatically from the API. Every organization is classed by the rules below,
  before any financial figure is looked up, with its basis and a judgment-call flag.
- **Frame D, notable AI models in science.** Every model in Epoch AI's notable-models database, downloaded on
  2026-12-02, whose `Domain` includes a label that names a natural science, medicine or earth science (the labels
  that match will be listed). Training data comes from Epoch's `Training dataset` field; models with none stated
  are reported as `unstated` and left out of the denominator, with a sensitivity that counts them as closed.
  Developer type comes from `Organization categorization` (industry = any industry developer, alone or with
  academia), weights from `Model accessibility` and `Open model weights?`.
- **Frame E, robots.txt of 107 hosts**, listed in the table at the end, in six groups fixed now: subscription
  publishers and paid databases (`closed`); open-access publishers, preprint servers, open data repositories and
  databases, and open knowledge commons (together, `open`); and commercial hubs that host openly licensed content
  (`hubs`, reported separately). Each host's `/robots.txt` is read live on 2026-12-02 (from the runner, through the
  lab Pi if the runner is refused) and from the Wayback Machine snapshot with status 200 closest to 2023-06-01,
  2024-06-01 and 2025-06-01, within 60 days. The baseline predates OpenAI's GPTBot announcement (2023-08-07).
- **Frame F, disclosed AI licensing income.** Every organization that disclosed, between 2023-01-01 and 2026-11-30,
  a figure for revenue or contract value from licensing its content or data to AI developers, in a filing, an
  earnings release or its own statement, or as reported by a major outlet citing the company. Found by searching
  news, SEC full-text search and the Ithaka S+R tracker of scholarly publishers' AI deals (as a lead list).
  Multi-year contract values are spread evenly over the stated term; values with no stated term are reported but
  left out of the median, with a sensitivity that spreads them over three years.
- **Frame G, AI-for-science companies.** Private companies founded in 2012 or later whose main business is using AI
  or automation to discover or design molecules, proteins, cells, materials, chemicals or chemical processes, or
  running autonomous or cloud laboratories for that purpose (including general "AI scientist" labs), that
  announced at least one equity round of $30M or more between 2023-01-01 and 2026-11-30. Compiled by news search
  for rounds in that window, plus the open hardware and science ventures in part 3 and the companies in Edison's
  precedent answers that meet the rule. A compiled frame, not a census.
- **Frame H, open data infrastructure for science and AI**, fixed now: RCSB PDB, UniProt, Materials Project,
  NOMAD/FAIRmat, AFLOW, OQMD, Crystallography Open Database, Crossref, ORCID, DataCite, OurResearch (OpenAlex),
  arXiv, openRxiv (bioRxiv and medRxiv), Zenodo, Dryad, Center for Open Science (OSF), Common Crawl Foundation,
  Wikimedia Foundation, Internet Archive, OpenStreetMap Foundation, Software Heritage, GBIF, Our World in Data and
  EMBL-EBI. For comparison, the revenue of the closed scholarly-data businesses: Elsevier (RELX's STM segment),
  Springer Nature, Wiley, Taylor & Francis (Informa), Clarivate, CAS (American Chemical Society) and the CCDC
  (Cambridge Structural Database). Budgets come from Form 990s, annual reports, statutory accounts and, for
  grant-funded resources, the grant records that cover their core funding. Where no annual figure can be found the
  budget is reported as unknown, not estimated.

## Classification rules

**Owners of open datasets (H12)**, the classes of part 2 applied to data:

| Class | Rule |
| --- | --- |
| **Core company** | Its main paid product is data: the dataset or data like it in another form (paid API or feed, commercial licence, a larger or fresher paid version), or data collection, labelling or generation as a service. Example: a data-labelling company publishing a sample of its data |
| **Complement company** | Publishes the data but earns most of its revenue from other products: models, APIs, cloud, compute, chips, hosting, software, advertising. Example: a chip maker publishing training data |
| **Nonprofit** | A foundation or nonprofit research institute |
| **Academic** | A university, university lab or academic research institute |
| **Government** | A government agency or national laboratory |
| **Community** | A volunteer project or research collective with no owning legal entity |
| **Individual** | A personal account. Not investigated further |
| **Unknown** | Not identifiable from public sources |

**Training data (H13).** Each named dataset is `open` (downloadable by anyone, at most a free account and click-through
terms, no fee), `controlled` (access needs an application, credentials or a data-use agreement but no commercial
purchase, e.g. UK Biobank, MIMIC), `closed` (proprietary, internal or sold under commercial licence, e.g. the
Cambridge Structural Database, Reaxys, a company's own assays) or `unclear`. A model is `open only` if every named
dataset is open, `uses closed` if any is closed, `controlled` if none is closed and one is controlled.

**Robots.txt (H14).** The AI training crawlers are GPTBot, CCBot, ClaudeBot, anthropic-ai, Google-Extended,
Applebot-Extended, Bytespider, Meta-ExternalAgent and cohere-ai. A host blocks a crawler from the whole site if,
under RFC 9309 (the groups naming the crawler, or `*` if none does; longest match, `Allow` winning ties), the path `/`
is disallowed. Partial blocks, blocks of AI answer agents (ChatGPT-User, OAI-SearchBot, PerplexityBot, Claude-User,
Claude-SearchBot) and Cloudflare-style `Content-Signal: ai-train=no` lines are reported as secondary measures. A
host whose robots.txt can't be read from any route is `unreachable` and left out.

**Data policy of AI-for-science companies (H16).** Assigned from the company's own pages, papers and repositories,
each with a quoted sentence and URL, before any funding total is collected:

| Class | Rule |
| --- | --- |
| `closed` | Proprietary or in-house data is the stated asset, and the company has released no substantial dataset of its own under an open licence |
| `partial` | Its core data stays proprietary, but it has released at least one substantial dataset of its own (or an open benchmark built from its own data) under an open licence |
| `open` | It releases most of the data it generates openly by default, or its business is built on open data it publishes |
| `unclear` | Not determinable from public sources |

Whether the company releases open model weights is recorded separately; it does not change the data class.

## What will be reported

All of it: every table with its sources, every classification with its basis and judgment-call flag, and every
result, including those that favour openness. Edison answers a neutral literature question on the economics of open
and closed data, submitted before any result, and audits a random sample of the H12 and H16 classifications blind.
Where I deviate from this plan, the deviation is listed with its reason.

## Known weaknesses, stated in advance

- Likes, like stars, measure attention. Hugging Face skews toward machine-learning data, not laboratory data.
- Epoch's "notable" criteria (state of the art, citations, historical importance) favour well-known models, and its
  `Training dataset` field is incomplete; it is not checked against every paper.
- robots.txt is a declared policy, not enforcement. Network-level blocks (for example Cloudflare's default blocking
  of AI crawlers since 2025) are invisible to it, and sites can block for load as well as for licensing. The Wayback
  Machine misses some snapshots.
- Frames F and G are compiled by search, so they favour what is reported. Disclosed AI licensing income is a
  selected sample: owners with small or embarrassing figures may not disclose them.
- Budgets of grant-funded resources are hard to separate from their host institutions; some will be unknown.
- Frame G's capital share is dominated by its few largest companies, so it is reported with and without the top
  three.

## Frame E hosts

| Group | Hosts |
| --- | --- |
| Subscription publishers and paid databases (`closed`, 34) | www.sciencedirect.com, www.elsevier.com, www.cell.com, www.thelancet.com, www.scopus.com, www.reaxys.com, link.springer.com, www.nature.com, onlinelibrary.wiley.com, www.tandfonline.com, journals.sagepub.com, academic.oup.com, www.cambridge.org, pubs.acs.org, www.cas.org, pubs.rsc.org, iopscience.iop.org, journals.aps.org, pubs.aip.org, www.science.org, ieeexplore.ieee.org, www.jstor.org, www.degruyterbrill.com, jamanetwork.com, www.nejm.org, www.emerald.com, www.worldscientific.com, karger.com, www.thieme-connect.com, asmedigitalcollection.asme.org, www.webofscience.com, www.ccdc.cam.ac.uk, www.researchgate.net, www.academia.edu |
| Open-access publishers (`open`, 14) | journals.plos.org, elifesciences.org, www.frontiersin.org, www.mdpi.com, peerj.com, www.biomedcentral.com, f1000research.com, publications.copernicus.org, www.beilstein-journals.org, scipost.org, joss.theoj.org, openreview.net, www.jmlr.org, www.scielo.org |
| Preprint servers (`open`, 11) | arxiv.org, www.biorxiv.org, www.medrxiv.org, chemrxiv.org, papers.ssrn.com, osf.io, www.preprints.org, www.researchsquare.com, www.techrxiv.org, engrxiv.org, eartharxiv.org |
| Open data repositories and databases (`open`, 33) | www.rcsb.org, www.ebi.ac.uk, alphafold.ebi.ac.uk, www.uniprot.org, www.ncbi.nlm.nih.gov, pubchem.ncbi.nlm.nih.gov, pmc.ncbi.nlm.nih.gov, europepmc.org, next-gen.materialsproject.org, materialsproject.org, nomad-lab.eu, aflowlib.org, oqmd.org, www.crystallography.net, zenodo.org, figshare.com, datadryad.org, dataverse.harvard.edu, data.mendeley.com, www.ensembl.org, genome.ucsc.edu, string-db.org, cellxgene.cziscience.com, physionet.org, www.gbif.org, openalex.org, www.semanticscholar.org, www.crossref.org, orcid.org, catalog.data.gov, www.earthdata.nasa.gov, cds.climate.copernicus.eu, www.ncei.noaa.gov |
| Open knowledge commons (`open`, 9) | en.wikipedia.org, www.wikidata.org, commons.wikimedia.org, archive.org, www.openstreetmap.org, commoncrawl.org, www.gutenberg.org, openlibrary.org, ourworldindata.org |
| Commercial hubs hosting openly licensed content (`hubs`, 6) | github.com, huggingface.co, www.kaggle.com, gitlab.com, stackoverflow.com, www.protocols.io |

Some placements are judgment calls, fixed here so they can't move later: SSRN (owned by Elsevier, free to read) is a
preprint server; Mendeley Data (Elsevier) is an open repository; ResearchGate and Academia.edu are commercial
platforms and sit with `closed`; JSTOR is nonprofit but sells access.

\* Edited on 2026-12-03 at Sterling's request: a second example was removed from this sentence. Nothing else changed.
The version committed before any data is at [`451c55e`](https://github.com/vertical-cloud-lab/byu-vcl/blob/451c55e/outputs/issue-380-open-science-ai/investor/closed_vs_open_data/PREREGISTRATION.md).
