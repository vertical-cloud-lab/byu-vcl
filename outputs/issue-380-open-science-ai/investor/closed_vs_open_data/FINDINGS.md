# Closed data vs. open data: findings (issue #380, round 2, part 4)

Parts 1 to 3 asked what open software and hardware earn the people who pay for them. This part looks at the same
question through data, which behaves differently: once open, it can't be sold again; it is what AI models are made
from; and AI has created a market for licensing closed data. The six tests were committed before any data was
fetched ([`PREREGISTRATION.md`](PREREGISTRATION.md), [`451c55e`](https://github.com/vertical-cloud-lab/byu-vcl/commit/451c55e)).

<!-- RESULTS TABLE -->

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

<!-- H14-H16 -->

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
- **The web is closing faster than science is.** In August–September 2025, 10.6% of the top million websites fully
  blocked GPTBot and 9.5% blocked CCBot; 34% of news sites blocked GPTBot (Bouchaud and Ramaciotti 2025). Among the
  largest domains behind the C4, RefinedWeb and Dolma training sets, the share of tokens blocked by robots.txt rose
  from under 3% in mid-2023 to 20–33% by April 2024 (Longpre et al. 2024). 60% of reputable news sites blocked at
  least one AI agent, against 9% of misinformation sites (Steinacker-Olsztyn et al. 2026). H14 sets the science
  hosts beside these figures.
- **Specialist biodata resources are fragile** (Wood et al. 2026; Imker 2025), as described under H17.
