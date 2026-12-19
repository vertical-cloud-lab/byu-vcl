# Edison job-futurehouse-data-analysis-crow-high: inv_data_policy_audit

Task `77129bf0-f308-4955-8c33-db7e670590e6` · status success · files attached: audit_h16_sample.csv, part4_preregistration.md

**Query.** You are auditing a classification step in a pre-registered study of closed and open data. audit_h16_sample.csv lists 36 private AI-for-science companies (AI or automation for discovering or designing molecules, proteins, cells, materials or chemicals, or autonomous and cloud laboratories) from a compiled list of such companies that announced an equity round of $30M or more in 2023-2026, with each company's domain and website: 30 drawn at random and 6 more that the researchers chose, in an order that does not say which. part4_preregistration.md defines the data-policy classes in its section 'Data policy of AI-for-science companies (H16)': closed, partial, open, unclear. Classify every company independently by those rules from its own website, papers, GitHub and Hugging Face pages, looking for datasets the company itself has released under an open licence. Separately record whether it has released model weights openly (yes, no, unknown); that does not change the data class. Do not use funding, valuation or any other financial figure to decide a class. Output a CSV named data_policy_audit.csv with columns company, data_class, data_basis (a quoted sentence of at most 40 words), data_source (URL), open_datasets (names, licences and URLs of datasets the company released, if any), open_weights, judgment (1 if the class could reasonably be another), one row per input company in input order, and report the counts by class and the companies you found hardest to classify, with reasons.

---

I audited all 36 companies, preserving their exact names and input order, without using financial figures to assign classes.

**[Download data_policy_audit.csv](/workspace/data_policy_audit.csv)**

| Data class | Companies |
|---|---:|
| closed | 17 |
| partial | 12 |
| open | 0 |
| unclear | 7 |

Every row has a verified primary-source quotation of at most 40 words. I flagged 24 classifications with a concrete plausible alternative.

### Hardest classifications

- **MindRank AI — partial:** PharmaBench adds substantial assay-condition annotations and standardization to public-source measurements. Excluding such company-created derivative data would give **closed**.
- **Isomorphic Labs and Healx — partial:** Their substantial released prediction/evidence-chain outputs qualify under my computational-data interpretation. Their article-level CC BY licences, rather than separate licences inside the data files, make **closed** a defensible stricter alternative.
- **Xaira Therapeutics, ChemLex and Network Bio — closed:** All have substantial public datasets, but their noncommercial and/or no-derivatives restrictions do not qualify as open licences under my interpretation. These are not cases of “no datasets released.”
- **Asteromorph and Outpace Bio — unclear:** Public research releases or consortium participation do not fully establish the substantial-own-data and core-data-policy requirements.
- **Cradle and Nuritas — closed:** Small shared experiments—and, for Cradle, promised future releases—do not establish a substantial completed open release of their proprietary core datasets.

I document every company’s reasoning, alternative classifications and weight restrictions in **[the coding notes](/workspace/data_policy_audit_notes.md)**. **[The bibliography](/workspace/data_policy_audit_sources.bib)** contains full primary-source references.

**Important:** A weights **yes** records an actual parameter release, including some research-only or approval-gated releases; it does not imply unrestricted licensing. Negative dataset findings remain bounded searches, not proof that an undiscovered release cannot exist.

### Discretionary analytical decisions
- I required commercial reuse and modification rights for a qualifying open-data licence.
- I counted substantial original computational outputs and annotations, not only wet-lab measurements; I did not count mere use or rehosting of public training inputs.
- I accepted explicitly CC BY-covered data supplements, while flagging material licence-scope uncertainties.
- I kept model weights separate and used **unclear**, rather than defaulting to closed, when positive data-policy evidence was insufficient.
