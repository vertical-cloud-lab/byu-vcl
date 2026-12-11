# Who owns popular open source, and what do the owners earn? Findings (issue #380, round 2, part 2)

The first part of this round worked from 39 listings and the first round's case files, which people chose because
the companies were notable. This part starts from the open-source work and follows the money back. It takes the
2,000 most-starred repositories on GitHub (Frame A, at least 22,741 stars each) and the 100 most-starred in each of
22 science topics (Frame B, 1,548 repos). It classifies their 2,930 owners, then looks up what the owners raised,
were worth, earned and became. The hypotheses and tests were committed before any data was fetched
([`PREREGISTRATION.md`](PREREGISTRATION.md), [`608d7c2`](https://github.com/vertical-cloud-lab/byu-vcl/commit/608d7c2)),
and the classes were frozen before any financial figure was looked up
([`efd5a76`](https://github.com/vertical-cloud-lab/byu-vcl/commit/efd5a76)).

## Results against the pre-registered hypotheses

| # | Concern | What the data show | Verdict |
| --- | --- | --- | --- |
| H7 | Most popular open source is paid for by organizations that don't sell it | Of the stars on company-owned software repos in Frame A, **59.5% sit with companies that sell the project in another form** (org-level bootstrap 95% CI 50.3–68.1%). The other 40.5% sit with companies that give it away as a complement, Microsoft and Alphabet above all (2.25M and 2.20M stars). Across all owners, companies hold 40% of the stars: 24% for sellers, 16% for complements. Personal accounts hold 30%, community projects 21%, nonprofits 7% and universities or governments 1% | **Weakened by the pre-registered rule (≥ 50%), but not robustly.** Moving every judgment call against selling gives 38.5%; moving them toward it gives 67.7%. Edison's blind re-classification gives 59.3% |
| H8 | Popularity converts poorly into money | Among companies that sell the project and have a disclosed value, **Spearman ρ between stars and latest value is 0.18 (95% CI −0.11 to 0.45), n = 49** (first published: 0.13, n = 44). Counting shutdowns as zero: 0.28 (0.01 to 0.52), n = 59. Peak value: 0.26 (−0.03 to 0.51). Capital raised: **0.08 (−0.07 to 0.23), n = 197** (was 0.07, n = 171). Value per star varies 5.6-fold between the 25th and 75th percentiles (median $34,000 per star) | **Concern stands.** Stars barely rank companies by what they are worth, and not at all by what they raised |
| H9 | Outcomes are worse than the famous examples suggest | Of the 339 companies that sell a top-2,000 project: 279 private and operating, 38 acquired, 4 listed, 9 shut down, 9 unclear. **37 (10.9%) ever had a disclosed value of $1B or more** (first published: 35, 10.3%); 43 can't be told. Of the 38 acquisitions, 8 have a disclosed or reported price, and all 8 exceeded the capital raised | **Concern stands by the pre-registered bar** (≥ 25% reaching $1B). But 11% is well above published base rates for Series A companies, and it rises to 28% among companies that raised at least $10M and 24% among the oldest projects. Shutdowns (2.7%) are still likely undercounted |
| H10 | Open science software and hardware attracts little private capital | In the 22 science topics, **companies hold 30.3% of software stars** (sellers 18.8%, complements 11.5%), universities and governments 15.9%, community projects 24.2% and personal accounts 27.1%. **8 of the 55 companies selling a science-topic project have raised $10M or more** (first published: 5): Hugging Face, Opentrons, HPC-AI Tech, TileDB, comma.ai, Seqera, Charm and Layabox. Two reached $1B: Hugging Face (being bought by NVIDIA) and Opentrons | **On the line.** The star share clears the 30% bar by 0.3 points, but moves between 15% and 39% on judgment calls and falls to 25.5% without the largest company owner. The capital test still fails (8, against a bar of 10) |
| H11 | The organizations that keep the commons running have thin, flat budgets | Of 23 US nonprofits owning repos in either frame with a recent Form 990 (first published: 21, before the Rust and OpenJS foundations' filings were read from ProPublica's pages), **median revenue was $2.45M in their latest year** ($2.43M without the Linux Foundation). Five had $10M or more. **9 of the 16 with an FY2019 base grew in real terms (56%).** The Linux Foundation alone has 59% of their combined $376M. Community projects: **79 of 609 have an Open Collective with money, with a median yearly budget of $2,125** | **Concern stands** on both tests (bars: median ≥ $10M, two-thirds growing). The Python Software Foundation (−25% real since FY2019) and the Apache Software Foundation (−23%) shrank in real terms |

![Who owns the stars](figures/who_owns_the_stars.png)

![Popularity and value](figures/popularity_vs_value.png)

## What this means for an investor

- **Selling an open project is the most common way a company owns popular open source, but popularity is not the
  thing being priced.** Stars rank companies by value only weakly, and not at all by the capital they raised. An
  investor can't underwrite on GitHub popularity. This matches the literature Edison found: in a non-random sample of
  44 developer-tools projects the stars–funding correlation was r = 0.34 overall, 0.61 for open-core and SaaS
  companies and 0.08 for community-only projects (Pandey 2025). Startups gain financing from substantive GitHub
  engagement rather than from visibility (Conti, Peukert and Roche 2021). Stars are also cheap to fake: about
  6 million suspected fake stars, concentrated in AI and crypto repositories since 2024 (He et al., ICSE 2026).
- **The outcome distribution is better than a random venture cohort and worse than the famous examples.** About one
  company in nine reached a disclosed $1B, and more than one in four of those that raised $10M or more. The oldest
  projects (first repo 2014 or earlier) reached $1B 24% of the time, while those from 2020–22 reached it 5% of the
  time. That is partly time and partly the market they were born into. The companies were selected on traction, so
  these rates are not what a seed investor in an arbitrary open-source company should expect.
- **Exits are frequent but mostly opaque.** There were 38 acquisitions, but only 8 disclosed a price or had one
  reported: Hugging Face to NVIDIA ($12.9B, announced 2026-09 and under DOJ review), HashiCorp to IBM ($6.4B), Modular
  to Qualcomm ($3.9B, from Qualcomm's filing), Anyscale to Nscale ($1.65B, reported), Neon to Databricks ($1B,
  reported), Streamlit to Snowflake ($800M), NGINX to F5 ($670M) and Rancher to SUSE ($600M, reported). Each exceeded
  the capital raised. 24 of the 38 were announced in 2025–26, and several went to AI companies that bought the team
  and the tool: Bun to Anthropic, Astral and Promptfoo to OpenAI, and Continue to Cursor. That is a new and real exit
  route, but at undisclosed prices. Announced deals count as acquisitions even before they close.
- **For open science specifically, from a venture investor's chair, the private capital is thin.** In the science topics, the companies
  that sell a project are small: 55 of them, 8 with $10M or more raised. Hugging Face, the largest, is a general AI
  platform rather than a science company. Opentrons, the one lab-automation company with a reported $1.8B mark,
  shows that a lab-hardware company can get there. It also shows the frame's limits: its main repository carries none
  of the 22 topic tags, so only a 12-star side repository brought it in. Companies' share of stars is higher in the
  topics closest to DAL (chemistry, materials and lab automation: 41%, with universities and
  governments at 23%), but I chose that subset after seeing the data, so it is not a pre-registered test.
- **The commons is mostly run on small budgets, with one large exception.** The Linux Foundation's $221M (2024)
  comes from corporate members that use the software as a complement. Most other foundations that own popular
  projects have a few million dollars a year or less. Edison's literature answer put the Python Software
  Foundation's revenue at "$20–30 million"; its Form 990 says $4.1M for 2024. A project that depends on a foundation
  or on donations should be underwritten as such.

## The data

| Step | What | Result |
| --- | --- | --- |
| Harvest | GitHub search on 2026-11-25 | 2,000 + 1,548 repos (319 and 155 flagged as content by the pre-registered rule), 2,930 owners: 1,713 organizations and 1,217 personal accounts |
| Classes | Every organization, by rules in [`classify_rules.md`](classify_rules.md), before any financial lookup | 387 core, 262 complement, 117 nonprofit, 303 academic, 33 government, 609 community, 2 unknown |
| Audit of the classes | Edison classified a random 120 blind ([answer](../edison/inv_owner_class_audit_answer.md), [files](../edison/inv_owner_class_audit_files/)) | 112 of 120 agree (93.3%, Cohen's κ = 0.908). All 8 disagreements were flagged as judgment calls; Edison chose `core` in 5 of them ([comparison](data/class_audit_comparison.csv)) |
| Company finances | 392 GitHub organizations (the 387 classed `core` and 5 whose company built a project and gave it to a foundation), by rules in [`finance_rules.md`](finance_rules.md) and, for the fourth pass, [`fourth_pass_rules.md`](fourth_pass_rules.md) | 387 distinct companies, since some own several organizations. Status for all; disclosed equity funding for 200, capital raised (counting Form D) for 202, a disclosed latest value for 51 ([`core_financials.csv`](data/core_financials.csv)). Before the fourth pass: 164, 175 and 46 |
| Source check | [`check_sources.py`](scripts/check_sources.py) fetched every cited page and looked for the figure, from the runner, then with a browser's TLS fingerprint, then through the lab Pi, then from the Internet Archive | After the fourth pass: **254 of 308 fetched figures appear on their page (82%)**. Of the 54 that don't, 50 are funding totals, 41 of them noted as sums of rounds or lower bounds. 3 couldn't be fetched by any route ([`source_checks.csv`](data/source_checks.csv)). Pages came from the runner (248), the browser fingerprint (21), the Internet Archive (20) and the Pi (19). When first published, from the runner alone: 178 of 219 fetchable figures (81%), with 44 not fetchable |
| Audit of the finances | Edison re-researched 40 randomly drawn companies blind: 20 whose row had a sourced figure and 20 whose row had none, with neither the figures nor the strata shown ([answer](../edison/inv_finance_audit_answer.md), [files](../edison/inv_finance_audit_files/), [comparison](data/finance_audit_comparison.csv)) | **Same status for 35 of 40, and the same $1B call in all 33 cases where both reached one.** Edison found a shutdown (OpenBB, 2026-08) and an acquisition (Anki, by AnkiHub) that my passes missed, and three companies I had as unclear still operating. Where both found funding, 14 of 18 totals agree within 25%. In the other 4, Edison's total is higher because it found a later round. I read Edison's sources and adopted what they support (`third_1.csv`); the agreement figures are from before |
| SEC Form D | Every Form D of 230 US companies, by legal name ([`sec_form_d.py`](scripts/sec_form_d.py)) | 49 matched; 2 were the wrong company and are excluded (Meteor's filer became Apollo GraphQL; "Tiny Ltd." is a Canadian holding company, not tinygrad's) |
| Listed companies | Yahoo, 2026-11-26 | Elastic $8.8B, MongoDB $25.2B, GitLab $7.5B, Z.ai (Zhipu) $19.4B, plus 48 complement parents |
| Nonprofits | Form 990s from ProPublica's API ([`nonprofit_finances.py`](scripts/nonprofit_finances.py)) and, where the API had none or stopped early, its organization pages ([`nonprofit_html.py`](scripts/nonprofit_html.py)) | 27 organizations with data (first published: 26). The pages added the Rust Foundation (FY2025, $5.27M) and a current year for the OpenJS Foundation (FY2024, $2.41M; the API stopped at 2017). Ladybird and DigitalPlat have no 990 yet ([`h11_nonprofits.csv`](data/h11_nonprofits.csv)) |
| Open Collective | Every owner, by GitHub handle | 268 matches, 133 with money after removing name mismatches ([`h11_opencollective.csv`](data/h11_opencollective.csv)) |
| Donations, for context | FUNDING.yml of every repo, GitHub Sponsors of every owner | 37% of Frame A software repos have a FUNDING.yml (60% of community repos). Of the 532 owners with a Sponsors listing, the median has 2 public active sponsors |

## How the financial research was done, and its weak points

Eight agents researched about 49 companies each, with web search and fetch, each number tied to a URL that states it.
They shared one web-search budget for the session (about 200 searches), which ran out halfway. The 276 rows left
blank, unsourced or resting on memory went to a second pass that used no search engine.
[`news_leads.py`](scripts/news_leads.py) pulled headlines about raises, valuations, acquisitions and shutdowns from
the Hacker News and TechCrunch APIs. It then fetched the best pages and kept the sentences that state amounts
([`leads.jsonl`](data/finance_passes/leads.jsonl)). Eight more agents then wrote complete rows from those leads,
reading further pages where needed. I corrected two rows by hand: Opentrons' $1.8B mark, from a 2024 journal article
citing CB Insights that the first part of this round had already found, and Zama's 2025 Series B, which TechCrunch
reports took its valuation "north of $1 billion".

- **Coverage leans toward US and VC-backed companies.** Hacker News and TechCrunch cover them well. Small Chinese
  companies (FIT2CLOUD, DCloud, Chaitin, labring and others) and very new 2025–26 AI projects are thinly covered,
  so their blanks mean "not found", not "zero".
- **Some figures come from aggregators or reports,** and are marked so in the notes: Sacra, CB Insights, VCBacked
  and "reported" acquisition prices (Modular, Neon). Several totals are sums of the rounds found, so they understate.
- **`ever_1b` is a floor.** It is `yes` only with a sourced figure. Tailscale, Ollama, Laravel and Zed, among others,
  raised large rounds at undisclosed valuations and count as `unknown`.
- **Shutdowns are undercounted, and funding totals understate.** A company that quietly stops is less visible than
  one that raises money. Rows with no evidence of any event were recorded as private if the project is still active.
  Edison's audit found one missed shutdown and one missed acquisition in 40 companies, and later rounds that my
  passes missed in 4 of 18 funding totals. The fourth pass below re-checked all 387 companies and found two more
  shutdowns and five more acquisitions, so some events are surely still missing.
- **Stars measure attention, not use,** and the top of Frame A is now crowded with 2025–26 AI repositories. One of
  them, a single `CLAUDE.md` file, has 235k stars. An exploratory version of H8 that counts only repos created before
  2025 gives ρ = 0.13 (0.06 before the fourth pass).

## The fourth pass (2026-12-02): what changed

The first passes ran out of web searches halfway, and the second had only Hacker News and TechCrunch. A fourth pass
revisited every company by [`fourth_pass_rules.md`](fourth_pass_rules.md). For each company,
[`search_leads.py`](scripts/search_leads.py) collected Google News and Bing News headlines (also in Chinese for
Chinese companies) and the sentences about money or deals on up to four pages. Pages that refuse datacenter clients
were read through a lab Raspberry Pi's residential connection ([`via_pi.py`](scripts/via_pi.py), every fetch
logged in [`pi_fetch_log.csv`](data/pi_fetch_log.csv)). Eight agents then rewrote each row, with every new number
read on a page. They changed 82 of the 387 companies ([`fourth_pass_changes.csv`](data/fourth_pass_changes.csv)):
36 funding totals filled and 13 corrected; valuations, peaks and exit prices filled in 14 places and changed in 16;
13 statuses changed. 17 `ever_1b` calls were settled (15 no, 2 yes) and 7 reopened from `no` to `unknown`, where a
later round made "clearly small" doubtful. I made two corrections by hand ([`fourth_hand.csv`](data/finance_passes/fourth_hand.csv)). Anyscale counts as
acquired by Nscale on its signed agreement, as Turso, Chroma and Hugging Face do. e2b's `ever_1b` is `unknown`
rather than `no`, because "clearly small" doesn't fit a company reporting $120M of annual recurring revenue. The new
statuses: five acquisitions (Hugging Face by NVIDIA, Anyscale by Nscale, VoidZero's Vite and Oxc by Cloudflare,
Better Auth by Vercel, Chroma by Replit), two shutdowns (Linera, Bloop AI) and five companies confirmed as operating.
SEC Form D was searched for the one new US legal name (Locust Technologies), with no filing found.

| Measure | First published | After the fourth pass |
| --- | --- | --- |
| Companies with disclosed equity funding / capital raised / latest value | 164 / 175 / 46 | 200 / 202 / 51 |
| H8: ρ(stars, latest value) | 0.13 (−0.18 to 0.44), n = 44 | 0.18 (−0.11 to 0.45), n = 49 |
| H8: ρ(stars, capital raised) | 0.07 (−0.09 to 0.23), n = 171 | 0.08 (−0.07 to 0.23), n = 197 |
| H9: ever $1B, of 339 | 35 (10.3%); 53 unknown | 37 (10.9%); 43 unknown |
| H9: ever $1B among those that raised $10M or more | 30 of 113 (27%) | 36 of 129 (28%) |
| H9: acquired / shut down / unclear | 33 / 7 / 12 | 38 / 9 / 9 |
| H9: acquisitions with a disclosed or reported price, all above capital raised | 5 | 8 |
| H10: science-topic companies that raised $10M or more | 5 of 55 | 8 of 55 |
| H11: nonprofits / median revenue / share growing in real terms | 21 / $2.45M / 9 of 15 | 23 / $2.45M / 9 of 16 |

No verdict changed. The before-and-after tables are in [`data/before_4th_pass/`](data/before_4th_pass/).

## Deviations from the pre-registration

1. **Research method.** The search budget ran out, so half the rows were researched from news-API leads instead of
   web search, as described above.
2. **Company level, not organization level.** H8 and H9 count each company once, even when it owns several GitHub
   organizations (Docker owns `docker` and `moby`; FIT2CLOUD owns four). H8 drops 2 companies whose only frame repos
   are content-flagged and so have no software stars (Daytona, whose repo is archived with no language, and Letta).
3. **Capital raised** is the larger of the disclosed equity total and the Form D total, since both understate.
4. **Market caps** are from 2026-11-26, two days after the pre-registered date.
5. **H11** first left out OpenJS, whose latest machine-readable 990 was for 2017; its FY2024 990, read from
   ProPublica's organization page, is now in, as is the Rust Foundation's FY2025 990. It reports the four fiscal hosts
   separately, because they host projects rather than own them: Open Source Collective $12.1M (+168% in real terms
   since FY2019), NumFOCUS $8.4M (+35%), Software Freedom Conservancy $2.5M (−39%) and Software in the Public
   Interest $0.7M (−42%). Open Collective matches count only if the collective's name matches the owner, or if I
   checked it by hand (Bootstrap, Yjs, MNE-Python). Budgets are in each collective's own currency; 119 of 133 are in
   US dollars.
6. **Additions, labelled exploratory:** H9 by the year of the company's first repository and by capital raised
   ([`h9_by_cohort.csv`](data/h9_by_cohort.csv)); H8 with stars on pre-2025 repos only; Edison's classes as an
   H7/H10 sensitivity; the FUNDING.yml and Sponsors counts.

## Files

| Path | What it is |
| --- | --- |
| [`data/core_financials.csv`](data/core_financials.csv) | One row per GitHub organization of the 392 companies: status, funding, valuations, exit, Form D, market cap and a source URL for every figure, with the pass that produced it |
| [`data/finance_passes/`](data/finance_passes/) | The inputs, the first pass (`output_*.csv`), the leads and second pass (`leads_*.md`, `second_*.csv`), the hand corrections from Edison's audit (`third_1.csv`), and the fourth pass's leads, rows and hand corrections (`pi_leads_*.md`, `fourth_*.csv`, `fourth_hand.csv`) |
| [`data/h8_correlations.csv`](data/h8_correlations.csv), [`data/h9_outcomes.csv`](data/h9_outcomes.csv), [`data/h9_by_cohort.csv`](data/h9_by_cohort.csv), [`data/h10_core_companies.csv`](data/h10_core_companies.csv), [`data/h11_nonprofits.csv`](data/h11_nonprofits.csv), [`data/results_summary.json`](data/results_summary.json) | Results tables |
| [`data/h7_sensitivity.csv`](data/h7_sensitivity.csv), [`data/h10_sensitivity.csv`](data/h10_sensitivity.csv) | H7 and H10 under every sensitivity |
| [`data/form_d_*.csv`](data/), [`data/form990_*.csv`](data/), [`data/opencollective.csv`](data/opencollective.csv), [`data/listed_financials.csv`](data/listed_financials.csv) | Primary-source pulls |
| [`../edison/inv_github_popularity_financing_answer.md`](../edison/inv_github_popularity_financing_answer.md) | Edison's literature answer on popularity and financing (submitted before any result) |
