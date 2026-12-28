# Edison job-futurehouse-data-analysis-crow-high: inv_data_owner_audit

Task `0ebc82f5-22f5-4ac3-8228-2bf59424175b` · status success · files attached: audit_h12_sample.csv, classify_rules_data.md

**Query.** You are auditing a classification step in a pre-registered study of who releases popular open datasets. audit_h12_sample.csv lists 60 Hugging Face organizations drawn at random from the 338 organizations that own at least one of the 1,000 most-liked datasets on the Hugging Face Hub, with each organization's profile fields, notes on its top datasets and its Hugging Face URL. classify_rules_data.md gives the classes (core, complement, nonprofit, academic, government, community, unknown) and the tie-breakers. Classify every organization independently by those rules, checking its Hugging Face page or website where you are unsure. Do not use any financial outcome (funding, valuation, revenue) to decide a class. Output a CSV named data_owner_audit.csv with columns owner, cls, entity, parent, basis (at most 15 words), judgment (1 if a judgment call), source_url, one row per input organization in input order, and report the counts by class and the organizations you found hardest to classify, with reasons.

---

I classified all **60 organizations**, preserved input order, and flagged **21 judgment calls**. Every basis is within 15 words.

**CSV:** [data_owner_audit.csv](data_owner_audit.csv)

### Counts by class

| Class | Organizations |
|---|---:|
| core | 6 |
| complement | 24 |
| nonprofit | 4 |
| academic | 15 |
| government | 1 |
| community | 10 |
| unknown | 0 |
| **Total** | **60** |

### Hardest calls

- **lmarena-ai → core:** Arena is now a company, rather than simply a Berkeley academic project. I treated evaluation as its likely principal commercial offering. This remains particularly tentative: the checked pages did not establish its paid-product mix.
- **paperswithbacktest → core:** Its subscription bundles market datasets with research and backtest archives. The boundary between selling research data and selling a software platform is ambiguous.
- **spatialverse → complement:** Its synthetic-data engine suggests `core`, but it belongs to Manycore Tech, whose broader business is spatial-design software. I applied the controlling-company rule.
- **SynthLabsAI, MarkrAI and SciPhi → complement:** I favored post-training/model or software businesses over data-service primacy. Accessible evidence about paid products was limited; Markr’s and SciPhi’s websites failed to load.
- **docling-project → nonprofit:** Its current website identifies Docling as a series of LF Projects, LLC. I prioritized that governance over its IBM origins.
- **HumanLLMs, LocalLaws and mlfoundations → community:** These are identifiable research projects or collaborations, but I could not establish a separately owning institute or clear institutional controller. A generic Hugging Face “non-profit” badge alone was insufficient. **HAERAE-HUB → nonprofit** was also flagged: it explicitly describes itself as a nonprofit research lab, although I did not verify incorporation.
- **KodCode and klue → complement:** Both involve universities and companies. I interpreted Microsoft GenAI’s lead-author internship context and Upstage’s explicit KLUE host role as evidence of company leadership.

### Analytical decisions and limitations

- I classified **current namespace control**, not automatically the original dataset creator. Inferred Hugging Face control of `pixparse`, `legacy-datasets`, `jupyter-agent` and `code-search-net` is flagged for review.
- I followed the explicit government-owned-body rule for **VNPT-AI → government**, despite its commercial activities.
- I used identity, governance and product descriptions—not funding, valuation or revenue—and did not use web search. Checked URLs are in the CSV; blanks indicate classifications based on prior knowledge or the supplied profile information.
