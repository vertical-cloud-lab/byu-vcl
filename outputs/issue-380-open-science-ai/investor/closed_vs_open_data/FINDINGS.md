# Closed data vs. open data: findings (issue #380, round 2, part 4)

Parts 1 to 3 asked what open software and hardware earn the people who pay for them. This part looks at the same
question through data, which behaves differently: once open, it can't be sold again; it is what AI models are made
from; and AI has created a market for licensing closed data. The six tests were committed before any data was
fetched ([`PREREGISTRATION.md`](PREREGISTRATION.md), [`451c55e`](https://github.com/vertical-cloud-lab/byu-vcl/commit/451c55e)).

| # | Concern | Result | Verdict |
| --- | --- | --- | --- |
| H12 | Popular open data is released by organizations that don't sell data | **9.9% of the likes that companies hold** on the 1,000 most-liked Hugging Face datasets sit with companies that sell data (95% CI 5.1–17.3%; 4.2–21.1% across judgment calls). For software (H7) it was 59.5% | **Stands** (bar: under 50%) |
| H13 | AI models for science are trained on open data, by industry, and kept closed | (a) 49 of 55 models with stated data used open data only (89%); (b) 31 of those 49 had an industry developer (63%); (c) 13 of those 31 released no weights (42%) | **On the line:** (c) falls between 33% and 50% |
| H14 | The open commons is closing to AI crawlers | **21.3% of 61 open hosts** block at least one AI training crawler, up 16.1 points since mid-2023. Preprint servers: 0 of 11 in 2023, 6 of 11 now. Subscription publishers: 70% | **Stands, narrowly.** 19.4% if the six unreachable open hosts count as not blocking, which would be on the line |
| H15 | Opening data forgoes material AI licensing income that closed owners earn | **Median 4.4% of revenue** across 9 licensors with a company-sourced figure. 1.9% if divisions are measured against their groups; 5.4% if lines that include more than AI licensing count | **On the line.** Several licensors' AI income fell in 2025–26 |
| H16 | Private capital in AI for science goes to closed data | Closed-data companies hold **33% of $22.1B** raised by 86 companies, and 31% with Edison's blind classes for the 36 it audited. 55% sits with companies that say nothing public about their data (Isomorphic Labs alone 36%). Edison agrees with only 16 of the 36 classes (κ = 0.15). Neither reading finds a company that opens its core data | **Weakened** under both readings; finer splits depend on the reader |
| H17 | Open data infrastructure runs on thin, mostly public budgets | **Median budget $6.2M** (16 of 24 publish one); government is the largest funder of 9 of 21 (43%). Together $427M a year, 3.7% of seven closed scholarly-data businesses' revenue | **On the line:** the median clears its bar, the government share doesn't |

Every number is in [`data/results_summary.json`](data/results_summary.json), written by
[`scripts/part4_analysis.py`](scripts/part4_analysis.py) (H13 by [`scripts/h13_epoch.py`](scripts/h13_epoch.py)).

## H12: who releases popular open data, and do they sell it?

The data version of part 2's H7. The 1,000 most-liked public datasets on the Hugging Face Hub on 2026-12-02 (likes
from 83 to 9,846) belong to 587 owners: 249 personal accounts and 338 organizations. Four agents classed the
organizations by part 2's classes applied to data ([rules](classify_rules_data.md)), blind to any financial figure.

| Owner class | Owners | Datasets | Likes | Share of likes |
| --- | ---: | ---: | ---: | ---: |
| Company that sells data (`core`) | 27 | 45 | 9,630 | 4.0% |
| Company that gives data away to sell something else (`complement`) | 137 | 350 | 87,465 | 36.4% |
| Nonprofit | 14 | 56 | 16,667 | 6.9% |
| University or academic institute | 106 | 166 | 33,375 | 13.9% |
| Government | 1 | 1 | 167 | 0.1% |
| Community project | 53 | 88 | 22,049 | 9.2% |
| Personal account | 249 | 294 | 71,195 | 29.6% |

- **Of the likes that companies hold, 9.9% sit with companies that sell data** (owner-level bootstrap 95% CI
  5.1–17.3%). The concern stands by a wide margin: the bar was 50%. Moving every judgment call against selling
  gives 4.2%, toward it 21.1%. By 30-day downloads it is 8.8%, by all-time downloads 4.8%.
- **For software it was 59.5%** (H7). Selling the open thing in another form is the most common way a company owns
  popular open software, and a rare way to own popular open data.
- **Who gives data away:** NVIDIA alone holds 5.4% of all likes, more than all 27 data sellers together. Then
  Hugging Face (FineWeb and others), OpenAI, Anthropic, OpenBMB, Google, Meta and Salesforce. These are the
  companies whose models, chips, cloud or hub the data helps sell. In September 2026 NVIDIA agreed to buy Hugging
  Face, the hub where all of this data lives, for $12.9B; the US Department of Justice is reviewing the deal
  ([CNBC](https://www.cnbc.com/2026/10/28/doj-questions-nvidias-12point9-billion-hugging-face-deal.html)). The two
  largest givers of popular open data would then be one company, whose business is selling chips.
- **The data sellers in the frame are mostly new vendors of AI training data** publishing samples: synthetic data
  (Gretel, now NVIDIA's; Glaive; Pleias), expert and RL-environment data for AI labs (Turing, Mercor, Bespoke Labs),
  and recordings for robotics (Build AI's Egocentric-10K, Markov, Bones Studio, Ropedia). 62% of their datasets
  were created in 2025–26, against 36% of all 1,000.
- **Licences:** 65% of likes are on datasets whose licence permits commercial use, 8% non-commercial or
  restricted, 13% state none and 14% state another. 15% of likes are on gated datasets (the user must accept terms).
  The data sellers have the highest non-commercial share (14%).
- **Edison's blind re-classification** of 60 random organizations
  ([answer](../edison/inv_data_owner_audit_answer.md), [files](../edison/inv_data_owner_audit_files/),
  [comparison](data/c_classify/audit_comparison.csv)) agrees on 53 (88%, Cohen's κ = 0.84), and on 59 of 60
  for the class the test turns on, whether the company sells data (κ = 0.90). The one disagreement there is
  paperswithbacktest, which bundles market data with a backtesting platform and which both of us flagged as a judgment
  call. All seven disagreements were flagged by one side or the other. With Edison's classes swapped in for the 60, the
  share is 10.0% instead of 9.9%.

![Who releases popular open software and open data](figures/who_releases_open_data.png)

## H13: what are AI models for science trained on, and who keeps them?

Epoch AI's notable-models database (2026-12-02) has 66 models whose domain is biology, medicine, earth science or
materials science; 55 name their training data. Each of the 39 datasets named was classed by access
([`dataset_classes.csv`](data/d_epoch/dataset_classes.csv)).

- **(a) 49 of 55 (89%) used open data only:** the PDB, UniProt and UniRef, MGnify, BFD, ERA5, ChEMBL, the human
  reference genome and others. If the 11 models with no stated data are counted as closed, 74%. The six that used
  closed data: RoseTTAFold All-Atom (the Cambridge Structural Database), Galactica (Meta's unreleased corpus),
  MedBERT (Cerner Health Facts), and three trained on unreleased data (OpenAI's o1-preview, LG's EXAONE Path 2.0,
  Harrison.rad.1).
- **(b) 31 of those 49 (63%) had an industry developer,** alone or with universities. Alphabet (Google, DeepMind,
  Isomorphic Labs) alone has 14 of the 31: AlphaFold 1–3, AlphaProteo, AlphaMissense, GraphCast, GenCast, FGN,
  WeatherNext 3, MetNet and Med-PaLM 2.
- **(c) 13 of the 31 (42%) released no weights** (hosted, API only or unreleased). Counting non-commercial or
  restricted weights as closed for a business, 20 of 31 (65%).
- **Verdict: on the line.** (a) and (b) clear their bars; (c) falls between 33% and 50%.
- **Exploratory, not pre-registered: the closing is recent.** Industry models trained on open data only released
  weights for any use in 10 of 17 cases from 2016–22 (ESM-1b, ESM-2, the MSA Transformer, AlphaFold 2,
  ProtBERT, ProGen2) and in 1 of 14 since 2023. Seven models in the frame were trained on ERA5, the publicly
  funded European reanalysis (GraphCast, GenCast, FGN, WeatherNext 3, Pangu-Weather, FourCastNet, DLWP); none
  has weights open for any use.

![Science models trained on open data, by who can use the weights](figures/science_models_open_data.png)

## H14: are open science hosts closing to AI crawlers?

The 107 hosts fixed in the pre-registration, each with its robots.txt read live on 2026-12-02 and from the Wayback
Machine near 1 June 2023, 2024 and 2025 ([`e_robots.csv`](data/e_robots.csv); every file read is in
[`e_robots_snapshots.jsonl.gz`](data/e_robots_snapshots.jsonl.gz)). A host blocks if its robots.txt closes the whole
site to at least one of nine AI training crawlers (GPTBot, CCBot, ClaudeBot, Google-Extended and others), matched
by RFC 9309.

| Group | Mid-2023 | Mid-2024 | Mid-2025 | December 2026 |
| --- | ---: | ---: | ---: | ---: |
| Subscription publishers and paid databases | 4 of 31 (13%) | 18 of 32 (56%) | 23 of 33 (70%) | 23 of 33 (70%) |
| **Open hosts, all** | 5 of 62 (8%) | 7 of 64 (11%) | 11 of 64 (17%) | **13 of 61 (21%)** |
| Preprint servers | 0 of 11 | 1 of 11 | 5 of 11 | 6 of 11 |
| Open-access publishers | 1 of 13 | 1 of 14 | 3 of 14 | 3 of 14 |
| Open data repositories and databases | 3 of 29 | 5 of 30 | 3 of 30 | 4 of 28 |
| Open knowledge commons | 1 of 9 | 0 of 9 | 0 of 9 | 0 of 8 |
| Commercial hubs of open content | 1 of 6 | 1 of 6 | 0 of 6 | 1 of 5 |

- **21.3% of the 61 reachable open hosts block now (bar: 20%), up 16.1 points since mid-2023** among the 56 read at
  both dates (bar: 10 points). **Verdict: stands, narrowly.** Six open hosts couldn't be read by any route, the Pi
  included: the Materials Project's two hosts, the Crystallography Open Database, Harvard Dataverse, GBIF and
  Project Gutenberg. Counted as not blocking, the share is 19.4%, which would be on the line. Of the 56 read at both
  dates, nine started blocking and none stopped.
- **The closing is in preprint servers.** Six of 11 block now; none did in mid-2023: bioRxiv, ChemRxiv, SSRN
  (Elsevier's), OSF Preprints, Research Square (Springer Nature's) and TechRxiv (IEEE's). arXiv, medRxiv,
  Preprints.org, engrXiv and EarthArXiv don't. bioRxiv blocks and medRxiv, run by the same nonprofit, doesn't.
  Among open data repositories, PubChem and the UCSC Genome Browser started blocking, and Europe PMC and OQMD
  already did. Among open-access publishers, F1000Research (Taylor & Francis's), SciPost and SciELO block. None of
  the eight reachable knowledge commons does: Wikipedia, Wikidata, Wikimedia Commons, the Internet Archive,
  OpenStreetMap, Common Crawl, Open Library and Our World in Data.
- **Subscription publishers moved first and further:** 70% now, against 21% of open hosts (odds ratio 8.5, Fisher
  p < 0.001). All 23 name AI crawlers. So do 11 of the 13 open hosts that block; SciELO and OQMD instead shut
  every crawler they don't name out of the whole site.
- **Against the wider web.** GPTBot is blocked by 18% of open science hosts and 64% of subscription publishers. In
  August–September 2025 it was blocked by 10.6% of the top million websites and 34% of news sites (Bouchaud and
  Ramaciotti 2025, from Edison's literature answer). Open science hosts block more often than the average website
  and less often than news; paid scholarly hosts block about twice as often as news.
- **Secondary measures.** AI answer agents (ChatGPT-User, PerplexityBot and others, which fetch a page to answer one
  user's question) are blocked by 11% of open hosts and 36% of subscription publishers. Search engines are blocked
  almost nowhere (one subscription publisher). Research Square and Europe PMC also carry Cloudflare's
  `Content-Signal: ai-train=no`. Of the commercial hubs, GitHub blocks one training crawler (Bytespider); Hugging
  Face, GitLab, Kaggle and protocols.io block none.
- **robots.txt is a stated preference, not access.** It governs crawling of web pages. Bulk downloads and APIs, such
  as PubChem's and Europe PMC's full downloads, are outside it, and an openly licensed text stays reusable by
  anyone who obtains it. What H14 measures is that hosts of open science are starting to say no to AI training,
  led by preprint servers that publishers own.

![Hosts whose robots.txt blocks AI training crawlers](figures/commons_closing.png)

## H15: what does closed data earn from AI?

The research agent found 44 disclosures by 20 organizations from January 2023 to November 2026
([`f_licensing.csv`](data/f_licensing.csv)), each with the quoted sentence, its source and the licensor's revenue
for the same period. Six news publishers' figures come only from unnamed sources (News Corp's reported $250M-plus
over five years from OpenAI, the New York Times' reported $20–25M a year from Amazon, and others). Frame F requires
the company as the source, so they are left out. Three disclosures give no amount (HarperCollins' $5,000 per title,
Bloomsbury, and Taylor & Francis for 2025).

The test takes one figure per licensor: recognized income before a contract value, a full year before part of
one, then the latest. It leaves out the rows that the agent flagged as duplicating another row or as covering more
than AI licensing ([shares and flags](data/h15_licensing_shares.csv)).

| Licensor | Figure | Share of revenue |
| --- | --- | ---: |
| Shutterstock | $104M from AI licensing in 2023 (CEO) | 11.9% |
| Taylor & Francis | "$75m+" of data access revenue, 2024 | 8.4% of the division; 1.7% of Informa |
| Reuters News | About $19M of transactional AI licensing, Q3 2026 | 8.2% of the segment; 1.0% of Thomson Reuters |
| Reddit | $203M of data contracts signed in January 2024, over 2–3 years | 6.2% of 2024 revenue |
| Getty Images | 4.4% of 2025 revenue, stated in a lender presentation | 4.4% |
| Wiley | $49.1M of AI licensing revenue, FY2026 | 2.9% |
| GoPro | $2M from licensing users' opt-in video, Q2 2026 | 1.9% |
| Tempus AI | Recursion deal as amended: $118M over six years | 1.5% |
| Dotdash Meredith | At least $16M a year from OpenAI (Adweek, from IAC's filings) | 0.9% of the segment; 0.4% of IAC |

- **The median share is 4.4% (bar: 5%; weakened below 2%). Verdict: on the line.**
- **The verdict depends on the denominator.** Three of the nine figures are for a division. Against the group that
  owns it (Informa, Thomson Reuters, IAC) the median is 1.9%, which would weaken the concern. Other single changes:
  counting lines that include more than AI licensing (Reddit's "other revenue", Shutterstock's whole data line,
  CuriosityStream's library sales, Similarweb, Wikimedia Enterprise) gives 5.4% across 12 licensors, or 6.6% with
  Tempus's two deals added together. Taking the latest figure even where it overlaps another row gives 3.4%.
  Adding the unnamed-source figures that have a revenue figure gives 2.4%, and taking every row instead of one per
  licensor gives 2.9%. Every deal in the primary states a term, so the three-year rule for unstated terms changes
  nothing.
- **Exploratory, not pre-registered: much of it was one-off, and it is shrinking.** Shutterstock's data offering fell
  60% in the first nine months of 2026, and 91% in the third quarter. Informa calls Taylor & Francis's AI income
  "non-recurring data access" revenue, lower in 2025 than 2024's "exceptional" level, and rebased its 2026 guidance
  to exclude it. Tempus and Recursion cut their deal by $42M in September 2026. Wiley's AI licensing revenue was
  $14M in the quarter to July 2026, against $29M a year earlier. Getty's share fell from 4.4% in 2025 to 3.4% for the
  year to June 2026. Bloomsbury's agreement continued "at a lesser quantum". Reuters reported $18M in the last
  quarter of 2023 and about $19M in the third quarter of 2026. Against the trend, Reddit's other revenue, $15M in 2023
  before its data deals, reached $140M in 2025.
- **The disclosed sums are modest.** The nine figures add up to $409M a year, about what the 16 open infrastructures
  in H17 spend ($427M). Edison's literature answer counts at least $677M across the 16 of 73 publicly reported AI data
  deals that stated an amount (Jia et al. 2026). Only three of the nine licensors hold scientific data (Wiley, Taylor
  & Francis, Tempus); Elsevier, Springer Nature and the American Chemical Society haven't disclosed an amount.

## H16: does private capital in AI for science go to closed data?

Frame G: 86 private companies founded in 2012 or later that use AI or automation to discover or design molecules,
proteins, cells, materials or chemicals, or run autonomous labs, and that announced an equity round of $30M or more
in 2023–26 ([biology](data/g_companies_bio.csv), [physical sciences](data/g_companies_physical.csv); 75 companies
looked at and left out, each with a reason, are in the `g_exclusions_*` files). Two agents classed each company's
data policy (one for biology, one for the physical sciences) from its own pages, papers, GitHub and Hugging Face
before looking up any funding. Together the 86 raised $22.1B.

| Data policy | Companies | Capital | Share of capital |
| --- | ---: | ---: | ---: |
| Closed: core data proprietary, nothing substantial released | 47 | $7.3B | 33% |
| Partly open: core proprietary, at least one substantial dataset released under an open licence | 11 | $2.7B | 12% |
| Open | 0 | $0 | 0% |
| Unclear: no public statement either way | 28 | $12.1B | 55% |

- **Closed-data companies hold 33% of the capital (bar: 75%; weakened below 50%). Verdict: weakened, as
  pre-registered.** By count they are 47 of 86 (55%).
- **Most of the capital sits with companies that say nothing.** Isomorphic Labs alone raised $7.9B, including a $5B
  Series C reported in November 2026, and is 36% of the total. Its own pages state no data asset, and our agents
  found no release. With our classes, leaving the unclear class out, closed holds 73%, which would be on the line.
  Counting it as closed gives 88%. Without the three largest companies (Isomorphic, Xaira, Generate:Biomedicines),
  52%. Moving every closed call flagged as a judgment call to partly open gives 14%.
- **Edison's blind audit disagrees with most of the classes, but not with the verdict.** Edison re-classified 36
  companies blind: the random 30 and the six largest not drawn, together 74% of the capital
  ([answer](../edison/inv_data_policy_audit_answer.md), [files](../edison/inv_data_policy_audit_files/),
  [comparison](data/g_audit_comparison.csv), [summary](data/h16_audit_summary.json)). It agrees on 16 of the 36
  (Cohen's κ = 0.15), and on 14 of the random 30. With its classes for those 36, closed-data companies hold 31% of
  the capital, so the verdict is the same. Both sides flagged 18 of the 20 disagreements as judgment calls. They
  come from three places:
  - **Data released with papers.** Edison found datasets our agents missed. The clearest is Enveda's library of 1.2
    million curated mass spectra (CC BY 4.0, 9 GB on Zenodo, July 2026; checked here). Others are MindRank's
    PharmaBench (CC0) and paper datasets from Evozyne, Healx and Anew. It also counted as substantial some smaller
    paper datasets that our agents had judged too small (Lila Sciences, Osmo, Generate:Biomedicines). As a judgment
    call, it counted Isomorphic Labs' supplement to the AlphaFold 3 paper: 428 predicted structures.
  - **Licences.** Edison doesn't count a licence that forbids commercial use as open, so Xaira's 8-million-cell
    atlas (CC BY-NC-SA) and ChemLex's reaction data (CC BY-NC on Zenodo) don't qualify. Our agents counted them,
    ChemLex's from a copy in a BSD-licensed GitHub repository.
  - **Silence.** Seven companies that our agents found no statement for, Edison classed closed from statements
    elsewhere, such as Mirador's "public and private data … is the foundation of our engine". Two of our closed
    calls, Medra and MegaRobo, it classed unclear.
- **How much capital goes to companies that release some data depends on the reader:** 12% with our classes, 19%
  with Edison's for the 36 but Isomorphic left unclear, and 55% with Isomorphic counted as partly open. With
  Edison's classes, leaving the unclear class out, closed holds 36% (63% with Isomorphic left unclear).
- **What both readings agree on: no company opens the data its business runs on.** Neither found an open company.
  Releasing some data alongside a paper is common: Edison found such a release for 12 of the 36. Among the releases
  that both readings count are Tahoe Therapeutics' 100-million-cell atlas (CC0) and CuspAI's ODAC25, made with Meta
  (CC BY).
- **The edge claimed is data the company makes, not data it holds.** The quoted basis for 33 of the 47 closed
  companies mentions generating data or calls it proprietary, for example "we generate and optimize
  miniprotein candidates at speed and scale, and harvest massive datasets" (AI Proteins). Edison's quoted bases read
  the same way, for example Isomorphic's "We are generating the data, training the AI models". This fits H13 and
  Edison's literature answer: what investors are told is the moat is the loop that makes data, not a stock of it.
- Edison Scientific, which runs the Edison platform used for the independent checks here, is in the frame (partly
  open, for its open benchmark datasets). It was not in the audit sample.

![Capital by data policy, AI licensing income and open-data budgets](figures/money_in_data.png)

## H17: how large, and how public, are the budgets of open data infrastructure?

The 24 open data infrastructures fixed in the pre-registration, each with its latest annual budget from its accounts,
Form 990 or grant records, and the revenue of the seven closed scholarly-data businesses for scale
([`h_budgets.csv`](data/h_budgets.csv), every figure with its source).

- **Median latest budget of the 16 with a published figure: $6.2M**, under the $10M bar. Eight publish none: GBIF,
  the Materials Project, NOMAD/FAIRmat, AFLOW, OQMD, the Crystallography Open Database, Zenodo and Software
  Heritage. If all eight spent less than the smallest known budget the median would be $3.6M; if all spent more than
  the largest, $12.1M. Five of the eight are government-funded, so the known figures lean toward the nonprofits that
  file accounts.
- **Government is the largest funder of 9 of the 21 whose funders are known (43%):** the PDB, UniProt, EMBL-EBI,
  the Materials Project, NOMAD, the COD, Zenodo, GBIF and OurResearch. OurResearch's Form 990 books its
  contributions as government grants although a charity, Arcadia, paid for OpenAlex. Counted as philanthropy, the
  share is 38%. Philanthropy is the largest funder of 7 (Wikimedia, the Internet Archive, arXiv, openRxiv, the
  Center for Open Science, Common Crawl, Our World in Data), members' fees of 4 (Crossref, ORCID, Dryad, the
  OpenStreetMap Foundation), and DataCite is mixed.
- **Verdict: on the line.** The median clears its bar; the government share falls between a third and a half.
- **The 16 together spend $427M a year, 3.7% of the $11.5B revenue of the seven closed businesses** (Elsevier's
  STM segment $3.6B, Clarivate $2.5B, Springer Nature $2.2B, Wiley $1.7B, Taylor & Francis $0.9B, CAS with ACS
  Publications $0.7B, the CCDC $14M). Clarivate, Springer Nature and Wiley are whole-company figures that include
  education or patent services, so the ratio is a rough scale, not a like-for-like comparison. Wikimedia ($205M)
  and EMBL-EBI ($123M) are 77% of the open total.
- **Exploratory, not pre-registered: most grew.** 11 of the 14 with an FY2019 figure grew in real terms (median
  +34%; [`h17_growth.csv`](data/h17_growth.csv)), several from small bases: OurResearch fourfold, arXiv and
  DataCite more than doubled. Three shrank: the Internet Archive (−49% real, to $23.7M, net of a $4.8M loss on
  asset sales in 2025), UniProt's NIH grant (−38%; NIH is only part of its funding) and Dryad (−7%). Edison's
  literature answer describes a different picture for specialist biological databases outside this frame: FlyBase,
  PomBase and the HGNC each faced a funding crisis in 2024–26, NIAID did not renew VEuPathDB's main award in 2024,
  and NIH support for model-organism databases has roughly halved since 2016. The frame was fixed on large,
  well-known infrastructures, so it describes the ones that survived and grew.

## What Edison's literature answers add

Two neutral questions, submitted with the pre-registration and before any result:
[data moats in AI for science](../edison/inv_data_moats_science_answer.md) and
[AI licensing, crawler blocking and open-infrastructure funding](../edison/inv_data_licensing_commons_answer.md).
Edison reads its own sources; the claims below are its reading of them, not checked one by one here.

- **A data moat is real only under conditions.** Proprietary data gives a lasting edge when learning from one customer
  quickly improves the product for the next and the data is hard to copy (Hagiu and Wright 2020; Gregory et al.
  2021). The same literature finds diminishing returns to more data and fast catch-up. In science, the academic
  RoseTTAFold reached AlphaFold's frontier quickly (Azoulay, Krieger and Nagaraj 2024), and the open Boltz-2 came close
  to physics-based binding calculations at about a thousandth of the run time. No study randomizes data disclosure
  across comparable companies.
- **Open data made the most celebrated results, and complementary assets decided who profited.** The PDB and UniProt
  trained AlphaFold; DeepMind won half a Nobel prize, and Alphabet's Isomorphic Labs signed pharma deals with
  multibillion-dollar headline values. AlphaFold raised research on previously unsolved proteins by an estimated
  16–25% (Hill and Stein 2026). Azoulay, Krieger and Nagaraj's explanation, that control of compute, talent and
  organization rather than of data decides who captures the value, fits H12 and H13.
- **Open data can help private financing.** After the BRAIN Initiative's open neuroscience data, neurotechnology
  startups raised 31–50% larger venture rounds at 23–41% higher valuations than comparable firms (Rezaei and Yao
  2024). It is one quasi-experiment in one field.
- **Disclosed licensing is a small, opaque market.** Of 73 publicly reported AI data deals through early 2026, 16 stated
  an amount, together at least $677M (Jia et al. 2026); 6 mentioned paying the people who made the data.
- **The web is closing to AI crawlers.** In August–September 2025, 10.6% of the top million websites fully
  blocked GPTBot and 9.5% blocked CCBot; 34% of news sites blocked GPTBot (Bouchaud and Ramaciotti 2025). Among the
  largest domains behind the C4, RefinedWeb and Dolma training sets, the share of tokens blocked by robots.txt rose
  from under 3% in mid-2023 to 20–33% by April 2024 (Longpre et al. 2024). 60% of reputable news sites blocked at
  least one AI agent, against 9% of misinformation sites (Steinacker-Olsztyn et al. 2026). Under H14, open science
  hosts sit between the top million and the news sites, with 18% blocking GPTBot; subscription publishers, at 64%,
  block more often than news sites.
- **Specialist biodata resources are fragile** (Wood et al. 2026; Imker 2025), as described under H17.

## What this means for an investor

1. **Open data is mostly given away by companies that sell something else** (H12). A business that sells data
   competes with free data paid for by chip, cloud and model makers, NVIDIA above all. The data sellers that publish
   on the Hub are mostly new vendors of AI training data showing samples.
2. **Open data is what science models are made from, and the value goes to whoever has the compute and the team**
   (H13 and the literature). Opening data doesn't make the opener the one who captures the value, and industry
   models trained on open data have mostly stopped releasing their weights since 2023.
3. **Closed data earns real but modest, lumpy AI income** (H15). The median licensor disclosed 4.4% of revenue, and
   several saw it fall within two years. On this evidence, keeping data closed in order to license it to AI
   developers is not a large or durable revenue line, though a few sellers did well from it.
4. **Capital goes to companies that make their own data** (H16). Closed-data companies hold about a third of it
   under both blind readings, which disagree on most companies: over whether data released with a paper counts, and
   over what silence means. Both agree that no company opens the data its business runs on, while releasing some data
   alongside papers is common.
5. **The commons is still open, but fraying at the edges** (H14, H17). Preprint servers owned by publishers are
   closing to AI crawlers; the budgets of the infrastructures are small, partly undisclosed and partly
   government-funded, and specialist biological databases have had funding crises.

**For DAL.** Its data would be the kind that the closed companies claim as their edge: made by its own
autonomous lab. The results point to selective disclosure, as the memo already recommends. Publish what makes the
results credible and draws users in: the data behind each paper, benchmarks and validation sets, with a DOI. Keep
the bulk process data that trains the lab's own models in-house for a stated embargo period. Several AI-for-science
companies work this way. Radical AI, an alloy self-driving lab, released an open benchmark, and CuspAI an open
dataset made with Meta. Enveda put 1.2 million curated mass spectra on Zenodo under CC BY while keeping its
proprietary spectra. The first round found no DAL dataset with a DOI yet; one deposit under a written embargo rule
would put DAL where those peers are. Licensing the data to AI developers shouldn't be counted on as revenue (H15). Anything DAL builds on
open databases, such as the Materials Project or OQMD, is a supply risk (H17), best handled by keeping copies of
the bulk downloads their licences allow rather than relying on live access.

**For the SDL-demo kit,** nothing here changes the memo's view: it is a teaching product, and its data policy matters
little to its economics.

## Deviations from the pre-registration

- **H12.** Some namespaces on the Hub hold legacy datasets on behalf of their creators (ILSVRC, BookCorpus and eight
  others). The primary classes them by the data's creators; treating them as Hugging Face's gives 9.6%.
- **H14.** The Wayback Machine refuses clients that ask too fast, so snapshots were fetched one at a time, five seconds
  apart, in two lanes (the runner, and the lab Pi through the SSH tunnel). Both lanes hit the session's 30-minute
  limit on background jobs and were restarted from their cache, so no host was asked twice. Some hosts had no snapshot
  within 60 days of a date, so the counts differ slightly by year.
- **H15.** The pre-registration didn't say how to treat several figures from one licensor, rows that overlap or
  include more than AI licensing, or division against group revenue. The rule of one figure per licensor and the
  exclusion of flagged rows were set after seeing the rows. Every alternative is reported above, and the group
  denominator changes the verdict.
- **H16.** The pre-registration didn't anticipate that the `unclear` class would hold most of the capital; the primary
  keeps it in the denominator, as written. The six largest companies not in the random sample were added to Edison's
  audit after the first result, because the result turns on them.
- **Edison's literature tasks** also returned PaperQA indexes of the papers' full text (Python pickles of 93 MB and
  81 MB). They are not committed: see the [README](README.md).

## Weak points

- **H12:** likes on one hub are a proxy for popularity, and the Hub's own staff own some namespaces.
- **H13:** Epoch's list favours famous models, 11 of 66 state no training data, and its accessibility field, used
  as downloaded, may lag a later release of weights.
- **H14:** 107 hosts fixed in advance, not a census. robots.txt doesn't show access through APIs, bulk downloads or
  firewalls, and an unreachable host may be one that refuses automated clients altogether.
- **H15:** nine licensors, only three with scientific data, and disclosure is selective: companies tend to report a
  figure when it is good. The division-or-group choice changes the verdict.
- **H16:** a compiled frame, not a census. Capital totals are sums of announced rounds, including headline-only
  figures such as Isomorphic's $5B Series C. The classes rest on what companies say in public, and two blind readings
  agree on fewer than half of them: the rules' "substantial dataset" and "core data" need sharper definitions before
  the classes can carry more than the headline share. Our agents also missed releases that Edison found, so the
  partly open share is likely understated for the 50 companies it did not audit.
- **H17:** a frame of large, well-known infrastructures that survived, with 8 of 24 budgets unpublished.
