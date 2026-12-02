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
  companies whose models, chips, cloud or hub the data helps sell.
- **The data sellers in the frame are mostly new vendors of AI training data** publishing samples: synthetic data
  (Gretel, now NVIDIA's; Glaive; Pleias), expert and RL-environment data for AI labs (Turing, Mercor, Bespoke Labs),
  and recordings for robotics (Build AI's Egocentric-10K, Markov, Bones Studio, Ropedia). 62% of their datasets
  were created in 2025–26, against 36% of all 1,000.
- **Licences:** 65% of likes are on datasets whose licence permits commercial use, 8% non-commercial or
  restricted, 13% state none and 14% state another. 15% of likes are on gated datasets (the user must accept terms).
  The data sellers have the highest non-commercial share (14%).
- **Edison's blind re-classification** of 60 random organizations: *(pending)*.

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

<!-- H14-H17 -->
