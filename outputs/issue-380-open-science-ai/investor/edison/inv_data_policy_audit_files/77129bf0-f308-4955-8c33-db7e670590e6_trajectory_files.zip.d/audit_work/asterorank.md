AsteroRank: Context Reranking for Scientific Search

On this page

* [Introduction](https://blog.asteromorph.com/asterorank/#introduction)
* [Evaluation](https://blog.asteromorph.com/asterorank/#evaluation)
* [Setup](https://blog.asteromorph.com/asterorank/#setup)
* [Results (nDCG@10)](https://blog.asteromorph.com/asterorank/#results-ndcg10)
* [Results (RCP-nDCG@10)](https://blog.asteromorph.com/asterorank/#results-rcp-ndcg10)
* [Context reranking](https://blog.asteromorph.com/asterorank/#context-reranking)
* [Concepts: query, context, and filters](https://blog.asteromorph.com/asterorank/#concepts-query-context-and-filters)
* [What context can carry](https://blog.asteromorph.com/asterorank/#what-context-can-carry)
* [Query + Context examples](https://blog.asteromorph.com/asterorank/#query--context-examples)
* [Prompting search agents to write context](https://blog.asteromorph.com/asterorank/#prompting-search-agents-to-write-context)
* [1\. Give context its own argument](https://blog.asteromorph.com/asterorank/#1-give-context-its-own-argument)
* [2\. Describe the paper you want to find](https://blog.asteromorph.com/asterorank/#2-describe-the-paper-you-want-to-find)
* [3\. Carry forward what the agent has learned](https://blog.asteromorph.com/asterorank/#3-carry-forward-what-the-agent-has-learned)
* [4\. One need per search](https://blog.asteromorph.com/asterorank/#4-one-need-per-search)
* [5\. Keep preferences out of context](https://blog.asteromorph.com/asterorank/#5-keep-preferences-out-of-context)
* [A system prompt you can start from](https://blog.asteromorph.com/asterorank/#a-system-prompt-you-can-start-from)
* [Try AsteroRank](https://blog.asteromorph.com/asterorank/#try-asterorank)
* [Appendix: evaluation details](https://blog.asteromorph.com/asterorank/#appendix-evaluation-details)
* [Benchmarks at a glance](https://blog.asteromorph.com/asterorank/#benchmarks-at-a-glance)
* [Candidate pools and labels](https://blog.asteromorph.com/asterorank/#candidate-pools-and-labels)
* [Scoring and truncation](https://blog.asteromorph.com/asterorank/#scoring-and-truncation)
* [RCP-nDCG](https://blog.asteromorph.com/asterorank/#rcp-ndcg)
* [MAIR query coverage](https://blog.asteromorph.com/asterorank/#mair-query-coverage)
* [Dataset attribution and licenses](https://blog.asteromorph.com/asterorank/#dataset-attribution-and-licenses)
* [Contributions](https://blog.asteromorph.com/asterorank/#contributions)

# AsteroRank: Context Reranking for Scientific Search

Haneul Choi, Kyungmin Kim · 2026-11-06

---

![Title card with the Asteromorph logo and the word AsteroRank over flowing gradients.](https://blog.asteromorph.com/_astro/thumbnail.UTjjPYBu_287n61.webp "width=2000 | height=1125")![Title card with the Asteromorph logo and the word AsteroRank over flowing gradients.](https://blog.asteromorph.com/_astro/thumbnail-dark.Ba7OkfOM_Z1TCwFy.webp "width=2000 | height=1125")

Summary

* We release **AsteroRank-Lepton**, a 4B reranker for STEM and general search, with open weights on [Hugging Face](https://huggingface.co/Asteromorph/AsteroRank-Lepton). We also present two stronger models, **AsteroRank-Drachma** and **AsteroRank-Talent**, coming via API ([waitlist](https://docs.google.com/forms/d/e/1FAIpQLSf3zotHK_lDC598ph2HuervnqkUH3Epr1tn79orch15TmR6rg/viewform)).
* Talent leads every reference reranker we evaluated on BRIGHT, MAIR and BEIR-Science, and ranks first on Cohere’s RCP-nDCG for BRIGHT and NanoBEIR.
* We propose **context reranking**: the search agent sends a short keyword query plus a few sentences of context describing its detailed search intent instead of instructions that change the task. This lets the reranker focus on what is relevant and useful to the agent’s search.

## Introduction

Search is a core component for accelerating scientific discovery. In empirical research, a finding is useful when its **context** matches search intent. Whether you are evaluating immune responses in mice or testing catalysts in specific conditions, results only transfer when the experimental setups are exchangeable.

Finding those compatible studies is getting harder as scientific output compounds. Published papers double roughly every 17 years ([Bornmann et al., 2021](https://doi.org/10.1057/s41599-021-00903-w)) and surged 47% between 2016 and 2022 alone ([Hanson et al., 2023](https://arxiv.org/abs/2309.15884)), while interventional trials registered on [ClinicalTrials.gov](https://clinicaltrials.gov/) more than doubled from 13,400 in 2010 to 31,100 in 2025. Rising experimental throughput from automated laboratories and CROs makes the literature harder to connect by topic alone. Effective retrieval must also capture experimental context.

Standard search pipelines often miss that context. A paper’s relevance can depend on a single measurement or boundary condition, and a short keyword query rarely states either. A research agent that has already explored the surrounding literature can supply that missing context in one sentence:

Why do naked mole-rats so rarely get cancer? Keywords bring back general work on cancer resistance in long-lived rodents. [Tian et al. (2013)](https://doi.org/10.1038/nature12234) proposed a mechanism: in cultured cells, their fibroblasts secrete hyaluronan of unusually high molecular mass, and removing it leaves the cells open to transformation by oncogenes. Later work disputes how resistant these cells are.

Query:
:   cancer resistance long-lived rodent

Context:
:   The article finds that fibroblasts from the species secrete an extracellular polymer of unusually large size, and that removing it makes the cells susceptible to malignant transformation.

2Faculty Opinions recommendation of the High-molecular-mass hyaluronan paper (review record)

1High molecular weight hyaluronan mediates the cancer resistance of the naked mole-rat

Fibroblasts From Long-Lived Rodent Species Exclude Cadmium

Comparative analysis of long noncoding RNAs in long-lived mammals provides insights into natural cancer-resistance (Figshare)

Comparative analysis of long noncoding RNAs in long-lived mammals provides insights into natural cancer-resistance (RNA Biology)

PubChem Compound: Tariquidar (database record)

PubChem Compound: Elacridar (database record)

Carcinogenesis resistance in the longest-lived rodent, the naked mole-rat (another passage)

4Resistance to experimental tumorigenesis in cells of a long-lived mammal, the naked mole-rat

Pronounced cancer resistance in a subterranean rodent, the blind mole-rat, Spalax: in vivo and in vitro evidence

5Pronounced cancer resistance in a subterranean rodent, the blind mole-rat, Spalax: in vivo and in vitro evidence (BMC Biology)

3Revelations About Aging and Disease from Unconventional Vertebrate Model Organisms

Carcinogenesis resistance in the longest-lived rodent, the naked mole-rat

⋮

Relevance to the context:Off topicSame topicSame questionThe finding

*Tian et al. (2013) ranks 1 of 30 candidate passages at this stage. Real rankings from AsteroRank-Drachma on candidates from Alepho. Shading is an independent relevance judgment.*

In all three cases, initial retrieval pulls the target paper into the candidate pool, but a keyword-only reranking leaves key studies buried. Passing the experimental context to the reranker changes this, it completely pushes every target paper into the top two. This demonstrates the core idea of context reranking: while an instruction tells a reranker how to rank, context specifies what the search is for. We designed AsteroRank precisely for this purpose.

Today, we are releasing the three rerankers that power our research stack:

* **AsteroRank-Lepton** (4B): A lightweight, low-latency reranker built for high-throughput STEM and general workloads.
* **AsteroRank-Drachma**: The default production reranker running inside Thyla 1.0. Drachma outperforms every existing baseline on BRIGHT and BEIR-Science, striking the best balance between deep scientific reasoning and serving speed.
* **AsteroRank-Talent**: Our flagship, compute-intensive model for the hardest retrieval tasks. Talent achieves the highest overall score on every benchmark we evaluated, setting a new state of the art in scientific reranking, and even at general purpose reranking too.

AsteroRank-Lepton weights are available today on [Hugging Face](https://huggingface.co/Asteromorph/AsteroRank-Lepton), and Drachma and Talent are launching via API (join the [waitlist](https://docs.google.com/forms/d/e/1FAIpQLSf3zotHK_lDC598ph2HuervnqkUH3Epr1tn79orch15TmR6rg/viewform)). Below, we break down our benchmark evaluations, introduce context reranking, and show how to prompt search agents to write effective contexts.

## Evaluation

AsteroRank-Talent is the strongest of the three across reasoning-intensive, instruction-following, and scientific reranking. AsteroRank-Drachma trades some of that score for lower latency, and does particularly well on the programming and scientific tasks of BRIGHT, still beating every reference reranker.

* **BRIGHT:** Talent scores 32.30 nDCG@10, and all three AsteroRank models beat every reference reranker.
* **MAIR:** Across six domains with task instructions, Talent scores 64.34 and wins five of the domains.
* **BEIR-Science:** Talent and Drachma just edge out a very tight field.
* **RCP-nDCG:** On Cohere’s refined labels for BRIGHT and NanoBEIR, Talent comes out on top in both. Against Cohere’s published Rerank 5 Pro scores on BRIGHT, Talent leads by 5.02 points and Drachma by 1.67.

### Setup

We chose three public benchmarks, each probing something our search agents rely on:

* **BRIGHT** (reasoning-intensive): Does a reranker find documents that are relevant only through reasoning, with little keyword overlap? Its 12 domains range from biology and economics to coding and math.
* **MAIR** (instruction-following): Can it follow an instruction across 126 tasks in 6 domains? MAIR covers by far the most tasks and the widest range of domains of the three.
* **BEIR-Science** (scientific retrieval): Does it hold up on established scientific and biomedical retrieval benchmarks? This is the subset of BEIR we selected: SciFact, NFCorpus, SciDocs and TREC-COVID.

Every reranker takes the same public candidate lists (retrieved by the first-stage search) and reorders them. We score its top 10 results against the benchmark’s relevance labels using [nDCG@10](https://en.wikipedia.org/wiki/Discounted_cumulative_gain), which rewards ranking relevant documents higher. Only MAIR supplies any context, so the BRIGHT and BEIR-Science figures measure the reranker on its own, with no benefit from context. The reference rerankers are zerank-2, Voyage rerank-3, and Voyage rerank-3-lite. On RCP-nDCG ([Schmidt et al., 2026](https://arxiv.org/abs/2609.35739)), we also compare against Cohere Rerank 5 Pro and Fast, using the results Cohere has published. Candidate pools, query counts and scoring are all in the appendix.

### Results (nDCG@10)

![Bar chart of overall BRIGHT nDCG@10: AsteroRank-Talent leads at 32.30, ahead of zerank-2 at 30.65, with all three AsteroRank models above every reference reranker.](https://blog.asteromorph.com/_astro/bright_overall.DQ7XRJ6U_1pqzs8.svg "width=1200 | height=776")![Bar chart of overall BRIGHT nDCG@10: AsteroRank-Talent leads at 32.30, ahead of zerank-2 at 30.65, with all three AsteroRank models above every reference reranker.](https://blog.asteromorph.com/_astro/bright_overall-dark.DWZxu3_X_1pqzs8.svg "width=1200 | height=776")

AsteroRank-Talent scores 32.30, against 30.65 for zerank-2, the strongest reference reranker. Drachma and Lepton also finish above zerank-2.

![Grouped bar chart of BRIGHT nDCG@10 across 12 tasks; an AsteroRank model leads on 10 of 12, with the largest lead on LeetCode.](https://blog.asteromorph.com/_astro/bright_tasks_plot.h8BPrJzf_2r83dD.svg "width=1200 | height=810")![Grouped bar chart of BRIGHT nDCG@10 across 12 tasks; an AsteroRank model leads on 10 of 12, with the largest lead on LeetCode.](https://blog.asteromorph.com/_astro/bright_tasks_plot-dark.D9IY9m8g_2r83dD.svg "width=1200 | height=810") ![Table of BRIGHT nDCG@10 across 12 tasks with the top two scores in each task highlighted; an AsteroRank model leads on 10 of 12, with the largest lead on LeetCode.](https://blog.asteromorph.com/_astro/bright_tasks.DbAMFTBT_1fjP8F.svg "width=1200 | height=798")![Table of BRIGHT nDCG@10 across 12 tasks with the top two scores in each task highlighted; an AsteroRank model leads on 10 of 12, with the largest lead on LeetCode.](https://blog.asteromorph.com/_astro/bright_tasks-dark.BlCcs4TQ_1fjP8F.svg "width=1200 | height=798")

An AsteroRank model takes the lead on 10 of the 12 tasks, including the science domains it was built for, Biology and Earth Science. The largest lead is on LeetCode, where AsteroRank-Talent is 8.50 points ahead of zerank-2.

![Bar chart of overall BEIR-Science nDCG@10; all six models fall within 1.0 point, with Talent leading at 57.11.](https://blog.asteromorph.com/_astro/beir_science_overall.EgoPw-LL_i6rAj.svg "width=1200 | height=779")![Bar chart of overall BEIR-Science nDCG@10; all six models fall within 1.0 point, with Talent leading at 57.11.](https://blog.asteromorph.com/_astro/beir_science_overall-dark.CVAdbqAi_i6rAj.svg "width=1200 | height=779")

On the four scientific and biomedical BEIR datasets, Talent leads at 57.11 and Drachma follows at 56.90. BEIR separates models only weakly, though, with all six within 1.0 of each other.

![Bar chart of overall MAIR nDCG@10: Talent leads at 64.34, ahead of Voyage rerank-3 at 62.87.](https://blog.asteromorph.com/_astro/mair_aggregate.B5we4dkM_i6rAj.svg "width=1200 | height=779")![Bar chart of overall MAIR nDCG@10: Talent leads at 64.34, ahead of Voyage rerank-3 at 62.87.](https://blog.asteromorph.com/_astro/mair_aggregate-dark.ofHbdHRL_i6rAj.svg "width=1200 | height=779") ![Grouped bar chart of MAIR nDCG@10 across six domains; Talent leads in five, Voyage rerank-3 leads in Finance.](https://blog.asteromorph.com/_astro/mair_domains.ynCc9cPO_Z2t7zch.svg "width=1200 | height=728")![Grouped bar chart of MAIR nDCG@10 across six domains; Talent leads in five, Voyage rerank-3 leads in Finance.](https://blog.asteromorph.com/_astro/mair_domains-dark.C1T9q3nQ_Z2t7zch.svg "width=1200 | height=728")

MAIR is the one benchmark where every query comes with a task instruction, which we pass to AsteroRank as context. Talent tops the aggregate at 64.34, ahead of Voyage rerank-3 at 62.87, and wins five of the six domains. Drachma is second to Talent in Academic, Medical, Code and Legal, and third in the aggregate at 61.71. Voyage rerank-3-lite is at 61.08, ahead of Lepton at 60.68.

### Results (RCP-nDCG@10)

Standard nDCG@10 can only credit documents that the benchmark’s annotators labeled as relevant. A relevant document outside the original judgment set counts as a miss, and many rerankers end up tied. RCP-nDCG (Rubric-Calibrated Preferences) from Cohere labels the whole candidate pool with an LLM judge instead. A listwise tournament orders the documents for each query, a yes/no rubric rates each one against an absolute standard, and item response theory places both on one relevance scale. The [accompanying paper](https://arxiv.org/abs/2609.35739) reports that RCP-nDCG separates 1.9 times as many reranker pairs on NanoBEIR as conventional nDCG@10. When blind human annotators preferred one of two rerankers and exactly one metric agreed with them, that metric was RCP-nDCG in 72.4% of 185 comparisons, against about 53% by chance.

We ran the three AsteroRank models, Voyage rerank-3, and Voyage rerank-3-lite on the BRIGHT and NanoBEIR pools and relevance grades Cohere released. NanoBEIR-science is our subset of the scientific tasks in NanoBEIR.

![Bar chart of RCP-nDCG on Cohere's released BRIGHT, NanoBEIR and NanoBEIR-science pools; Talent scores highest on all three.](https://blog.asteromorph.com/_astro/rcp_overall.B5o1h-YJ_BWb2X.svg "width=1200 | height=718")![Bar chart of RCP-nDCG on Cohere's released BRIGHT, NanoBEIR and NanoBEIR-science pools; Talent scores highest on all three.](https://blog.asteromorph.com/_astro/rcp_overall-dark.JG9ersxL_BWb2X.svg "width=1200 | height=718")

Talent scores highest on all three: 87.26 on BRIGHT, 88.81 on NanoBEIR and 91.32 on NanoBEIR-science. It ranks first on 9 of the 13 NanoBEIR tasks.

![Grouped bar chart of RCP-nDCG on 12 BRIGHT tasks; Talent ranks above every Voyage and Cohere model on all 12.](https://blog.asteromorph.com/_astro/rcp_bright_tasks_plot.Dk9HHOgH_ZociAP.svg "width=1200 | height=761")![Grouped bar chart of RCP-nDCG on 12 BRIGHT tasks; Talent ranks above every Voyage and Cohere model on all 12.](https://blog.asteromorph.com/_astro/rcp_bright_tasks_plot-dark.CndHD3PB_ZociAP.svg "width=1200 | height=761") ![Table of RCP-nDCG on 12 BRIGHT tasks with the top two scores in each task highlighted; Talent ranks above every Voyage and Cohere model on all 12.](https://blog.asteromorph.com/_astro/rcp_bright_tasks.BwgZ_hHG_Zj8UVB.svg "width=1200 | height=750")![Table of RCP-nDCG on 12 BRIGHT tasks with the top two scores in each task highlighted; Talent ranks above every Voyage and Cohere model on all 12.](https://blog.asteromorph.com/_astro/rcp_bright_tasks-dark.RemMjGIb_Zj8UVB.svg "width=1200 | height=750")

On RCP-nDCG, Talent ranks above every Voyage and Cohere model on all 12 BRIGHT tasks.

## Context reranking

Most current SOTA rerankers follow instructions, which lets a search steer which kind of document is preferred (e.g. source, date range, style, format). Scientific search also needs to say what content it is after. In our use case, short keyword queries surfaced papers that used the right terminology but studied a different mechanism, material, or set of experimental conditions, exactly the distinctions researchers care about. Giving a reranker the agent’s search intent lifted nDCG@10 far more than the choice between instruction and description, and agents got back fewer papers matched on terminology alone.

Meanwhile, a search agent usually knows far more than its query can say, and more than explicit filters can express. By the time it issues a search, it has read earlier results, formed a hypothesis, and learned which conditions matter. Compressing all of that into a few keywords and explicit conditions throws most of it away.

So we designed AsteroRank for context reranking. The search agent calls Alepho, our internal search engine for a large corpus of literature, with a short BM25 query and a few sentences of context describing its search intent. Filtering stays with the agent, which applies it in Alepho after first retrieval instead of instructing the reranker to do it. That frees the reranker’s input to become a wider channel for everything else the agent knows. AsteroRank focuses on one question, whether this document is useful and relevant to the given query and context.

Context reranking still has the same input type as instruction. Instruction-following rerankers can accept detailed, implicit descriptions too. What we propose is a different use of that input, and a new name for it. We treat the reranker as the place where the agent’s understanding and search intent go in together, and we train the reranker to use them.

The name matters because of what the channel can carry. An ambiguous instruction is a bad instruction, yet an agent’s understanding mid-search is often implicit and unsettled. Context can hold that information alongside the precise and explicit, so we choose ‘context’ over ‘instruction’.

There is a second reason for the name. An instruction can change the reranker’s task, redefining what ‘relevant’ means for a given query. But we think such general task scoring with a single model belongs to decision models, not the reranker. Rerankers should perform best when their parameter capacity is concentrated on one fixed definition of ‘relevant and useful’.

### Concepts: query, context, and filters

In a search request, three fields do three different jobs, and keeping them separate lets each component do its part well.

| Field       | What it does         | Example              |
| ----------- | -------------------- | -------------------- |
| **Query**   | Names the topic in a few terms, for BM25 | para-selective borylation aryl sulfonate ion pair |
| **Context** | Can describe anything about search intent, usually about what the user expects in the retrieved documents | The article discusses para-selective iridium-catalyzed C–H borylation of aryl sulfonate salts using ion-pairing with bulky ammonium cations… |
| **Filters** | Restrict by source, date, venue, or document type, filtered by metadata in Alepho | Published after 2018; journal articles only |

### What context can carry

In our systems, context mainly describes what retrieved documents should address. It can spell out details too specific for a few keywords, or explain what the user is thinking about. For scientific retrieval, we mostly rely on four kinds of detail:

* **System**: The substrate, material, organism, cell population, or dataset under study.
* **Relationship**: Relation between query’s terms, usually a mechanism or causal link.
* **Conditions**: Catalyst, temperature, dose, model system, or any setting that changes the result.
* **Evidence**: What kind of finding counts, such as a mechanistic study, a measurement, or a method.

What stays out: source, recency, and quality preferences go in filters, keyword lists in the query, and unrelated needs in separate searches.

### Query + Context examples

This query comes from the end-to-end evaluation set of Alepho:

```
query:   para-selective borylation aryl sulfonate ion pair
```

A thin context only restates the query and gives the reranker nothing new:

```
context: Papers about para-selective borylation of aryl sulfonates.
```

A paper that achieves para selectivity through a different strategy shares nearly every term above and could score just as well. The context we actually use separates the two:

```
context: The article discusses para-selective iridium-catalyzed C–H borylation
         of aryl sulfonate salts using ion-pairing with bulky ammonium cations
         to shield ortho and meta positions, enabling high para selectivity.
```

The catalyst, the substrate class, and the causal chain (ion pairing → positional shielding → selectivity) are now explicit. A document matching all three, and not just the terminology, should rank higher.

The same pattern appears in our reranker training data. Here, the context turns a bag of terms into one molecular pathway:

```
query:   S-nitrosohemoglobin nitrite deoxyhemoglobin heme thiol transfer
context: Detailed mechanism of S-nitrosohemoglobin formation from nitrite and
         deoxyhemoglobin through heme-to-thiol NO transfer, involving the role
         of heme iron oxidation and Cys93 thiol nitrosation.
```

## Prompting search agents to write context

The reranker can only use the context it receives, so most of the work happens on the agent side. Below are the patterns we use in our systems.

### 1\. Give context its own argument

Make context a separate, required field in the search tool, with a description that tells the model what belongs in it. Agents fill tool arguments according to their descriptions, so this is the most direct place to shape context.

```
{
  "name": "search_literature",
  "description": "Search the scientific literature. Returns the top 10 documents after reranking.",
  "input_schema": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "3–8 key terms naming the topic."
      },
      "context": {
        "type": "string",
        "description": "1–3 sentences summarizing the paper you want to find: the system studied, the mechanism or relationship, the conditions that matter, and the kind of evidence needed. No source, date, or quality preferences."
      }
    },
    "required": ["query", "context"]
  }
}
```

### 2\. Describe the paper you want to find

Ask the agent to write context as a short summary of the ideal paper, not as a request. Opening with “The article discusses…” makes the agent write down what it expects to find. The ion-pairing context above follows this form.

### 3\. Carry forward what the agent has learned

Context should get sharper as the search goes on. After each round, the agent should fold in the mechanisms, materials, and conditions it found in earlier results. An illustrative two-round sequence:

```
Round 1 context:
  The article reports para-selective C–H borylation of aryl sulfonates
  and explains the origin of the para selectivity.
 
Round 2 context (after results point to ion pairing):
  The article discusses para-selective iridium-catalyzed C–H borylation
  of aryl sulfonate salts using ion-pairing with bulky ammonium cations
  to shield ortho and meta positions, enabling high para selectivity.
```

### 4\. One need per search

If a question has several distinct parts, the agent should search for each separately. A context that mixes two needs may reward documents that half-address both over documents that fully address one. This is good practice for dense retrieval too, since for a given embedding dimension, the sign rank of the qrels an embedder can represent has an upper limit ([Weller et al., 2025](https://arxiv.org/abs/2508.21038)).

### 5\. Keep preferences out of context

Filters or the agent’s own post-processing can handle date ranges, venues, and source quality. Mixed into context, they compete with the scientific description for the reranker’s attention.

### A system prompt you can start from

```
When you call search, always write a context.
- Write the context as a 1–3 sentence summary of the paper you hope to find.
- Name the system, the mechanism or relationship, the conditions that matter,
  and the kind of evidence you need.
- Update the context with what you learned from earlier results.
- If your question has several distinct parts, search for each separately.
- Keep date, venue, and source preferences out of the context.
```

## Try AsteroRank

* **AsteroRank-Lepton**: weights are available on Hugging Face at [Asteromorph/AsteroRank-Lepton](https://huggingface.co/Asteromorph/AsteroRank-Lepton). We provide GGUF and MLX weights with deployment guides.
* **AsteroRank-Drachma and AsteroRank-Talent**: will be available through an API. [Join the waitlist](https://docs.google.com/forms/d/e/1FAIpQLSf3zotHK_lDC598ph2HuervnqkUH3Epr1tn79orch15TmR6rg/viewform) and we will open API access for you.
* **For on-premise use**: Drachma already runs inside Alepho. We also offer custom solutions for enterprise clients. Feel free to reach us at [comm@asteromorph.com](mailto:comm@asteromorph.com).

---

## Appendix: evaluation details

### Benchmarks at a glance

| Benchmark        | What it tests        | Queries | Candidate pool       | Context given to AsteroRank |
| ---------------- | -------------------- | ------- | -------------------- | -------------------- |
| **BRIGHT**       | Reasoning-intensive retrieval, 12 domains | 1,384   | Top 100, BM25 + BGE (RRF) | None                 |
| **MAIR**         | 126 tasks across 6 domains | 9,972   | text-embedding-3-small cache | Task instruction     |
| **BEIR-Science** | SciFact, NFCorpus, SciDocs, TREC-COVID | 1,658   | Top 100, BM25        | None                 |

### Candidate pools and labels

* **BRIGHT**: Top 100 candidates from Castorini’s BM25\_BGE\_RRF runs. Original queries only, without the benchmark’s reasoning field. Binary labels; domains weighted equally. No candidates in the evaluated pools overlap the benchmark’s excluded document IDs.
* **MAIR**: Candidates from the published text-embedding-3-small retrieval cache.
* **BEIR-Science**: Top 100 from the Anserini BM25-flat top-1,000 runs in unicamp-dl/beir-runs. SciFact (300 queries), NFCorpus (308), SciDocs (1,000), TREC-COVID (50). Graded labels retained, TREC-COVID judgments of −1 excluded, datasets weighted equally. Of the 323 NFCorpus test queries, 15 without BM25 pools are skipped, leaving 308 evaluated queries and 1,658 across the four datasets.
* **All candidate pools are public on Hugging Face**; links and pinned revisions are listed under Dataset attribution and licenses.

### Scoring and truncation

Each document is scored independently. AsteroRank uses the logit difference between two tokens under the evaluation prompt, with thinking disabled. For MAIR, the task instruction fills the model’s context parameter alongside the query; for BRIGHT and BEIR-Science, it stays empty. Compared rerankers receive MAIR instructions through their own interfaces and bare queries elsewhere.

When an AsteroRank request exceeds its token limit, we trim the document from the end and keep the query, instruction, and prompt intact. Hosted APIs follow each provider’s own limits; we do not impose a shared input budget. On the RCP pools, documents are capped at 40,000 characters for every model we ran.

### RCP-nDCG

The released pools cover 1,366 BRIGHT and 649 NanoBEIR queries. NanoBEIR-science is our subset of NFCorpus, SciDocs, and SciFact (150 queries). Every model we ran reranks identical queries and documents from these pools.

Cohere’s pools combine Embed v4, BM25, and Octen-Embedding-8B through reciprocal rank fusion, then inject missed human-positive documents and apply judgment filters. We use the corrected v2 gains, linear-gain DCG, the full judged pool for ideal DCG, expected gain within ties, and equal task means. Document text joins title and body with a blank line.

Cohere Rerank 5 Pro and Fast use the per-task RCP-nDCG scores in Cohere’s published evaluation results, which are reported to one decimal place. We average them with equal task weights, and NanoBEIR-science averages their NFCorpus, SciDocs, and SciFact scores. Cohere’s published AoPS score for each Rerank 5 model equals the mean of its other 11 BRIGHT scores; we use it as published.

### MAIR query coverage

When a query ID appears more than once, we keep the last row. This removes 67 excess rows across SParC, SParC-SQL, and QuanTemp, reducing 10,039 raw rows to 9,972 unique IDs. We also skip 122 cached pool entries with no matching query row; these are a separate issue and do not mean 122 evaluation queries are missing. Our averages weight unique queries per task, whereas the public MAIR evaluator weights raw split sizes including duplicates, so our averages differ from a literal reproduction.

### Dataset attribution and licenses

* **RCP-nDCG pools and gains**: [rcp-ndcg-bright](https://huggingface.co/datasets/fabianschmidt-cohere/rcp-ndcg-bright) (revision `b827417`) and [rcp-ndcg-nanobeir](https://huggingface.co/datasets/fabianschmidt-cohere/rcp-ndcg-nanobeir) (revision `cb6c981`), released by Cohere under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/). The metric is described in [Schmidt et al., 2026](https://arxiv.org/abs/2609.35739). The v2 gains come from an LLM judge, [nvidia/Qwen3.5-397B-A17B-NVFP4](https://huggingface.co/nvidia/Qwen3.5-397B-A17B-NVFP4) (Apache-2.0). We use the corpus, queries, qrels, and gains as released; our changes are limited to the document formatting and 40,000-character cap above and the NanoBEIR-science subset. We do not redistribute the data; our released files contain only model scores, metric results, summary statistics, and input hashes.
* **BRIGHT**: [Su et al., 2024](https://arxiv.org/abs/2407.12883), CC-BY-4.0.
* **BEIR-Science and NanoBEIR**: subsets of BEIR ([Thakur et al., 2021](https://arxiv.org/abs/2104.08663)); NanoBEIR via MTEB ([Muennighoff et al., 2023](https://arxiv.org/abs/2210.07316)), CC-BY-4.0. Underlying datasets keep their own terms.
* **MAIR**: [Sun et al., 2024](https://arxiv.org/abs/2410.10127), using MAIR-Bench’s [queries](https://huggingface.co/datasets/MAIR-Bench/MAIR-Queries/tree/7d24eac886a6ae6653a6b67433e1c302cb0e9ac6) (revision `7d24eac`), [documents](https://huggingface.co/datasets/MAIR-Bench/MAIR-Docs/tree/3731fbaca79d4d38f9eee5d6d0216aaa8cde768a) (revision `3731fba`) and [text-embedding-3-small results](https://huggingface.co/datasets/MAIR-Bench/MAIR-Results-text-embedding-3-small/blob/61fd57e3e991d901b1a70611e0761a3807f1098f/text-embedding-3-small.json) (revision `61fd57e`). The datasets declare no license; the [code](https://github.com/sunnweiwei/MAIR) is Apache-2.0. Source datasets keep their own terms.
* **First-stage retrieval runs**: BRIGHT candidates are the BM25\_BGE\_RRF runs in [castorini/rank\_llm\_data](https://huggingface.co/datasets/castorini/rank_llm_data/tree/39db0a25a552dd2a12012df22029686bf7fdc050/retrieve_results/BM25_BGE_RRF) (revision `39db0a2`), released with [RankLLM](https://github.com/castorini/rank_llm) ([Sharifymoghaddam et al., 2025a](https://doi.org/10.1145/3726302.3730331)) and described in [Sharifymoghaddam et al., 2025b](https://arxiv.org/abs/2509.02558). BEIR-Science candidates are the BM25-flat runs in [unicamp-dl/beir-runs](https://huggingface.co/datasets/unicamp-dl/beir-runs/tree/514250ae1fb0faedcedb849e70b11c26a124db11/bm25) (revision `514250a`), produced with [Anserini](https://github.com/castorini/anserini) and documented on its BM25-flat reproduction pages for [SciFact](https://github.com/castorini/anserini/blob/e920b4ad3621da7b61ba81ac9251842dfb1d6f07/docs/reproduce/from-document-collection/beir-v1.0.0-scifact.flat.md), [NFCorpus](https://github.com/castorini/anserini/blob/e920b4ad3621da7b61ba81ac9251842dfb1d6f07/docs/reproduce/from-document-collection/beir-v1.0.0-nfcorpus.flat.md), [SciDocs](https://github.com/castorini/anserini/blob/e920b4ad3621da7b61ba81ac9251842dfb1d6f07/docs/reproduce/from-document-collection/beir-v1.0.0-scidocs.flat.md) and [TREC-COVID](https://github.com/castorini/anserini/blob/e920b4ad3621da7b61ba81ac9251842dfb1d6f07/docs/reproduce/from-document-collection/beir-v1.0.0-trec-covid.flat.md) (commit `e920b4a`). Neither dataset declares a license; the RankLLM and Anserini code is Apache-2.0.

---

## Contributions

* ***Kyungmin Kim***: Project lead. Designed and ran the entire training framework behind all three AsteroRank models and implemented most of it, including data processing and labeling, prompt engineering, loss design, end-to-end speed and memory optimization, experiment design, hyperparameter tuning, and evaluation. Prepared the open-weights release of AsteroRank-Lepton. Co-wrote and finalized this post with Haneul Choi.
* ***Seunghyun Moon***: Built the unlabeled training dataset with Alepho. Co-developed the concept of context reranking and methods for prompting search agents to write context.
* ***Seungwon Kim***: Implemented the initial model code for Qwen3.5 that our training builds on, and integrated optimized kernels for linear attention.
* ***Jimin Kim***: Analyzed the distributions of our data labels and the methods for processing data. Contributed to the Intelligence Engineering team’s end-to-end evaluation of Alepho. Gave valuable feedback on this post.
* ***Haneul Choi***: Machine Learning team lead. Ran the RCP-nDCG and extra nDCG evaluations for this post. Checked the quality of Alepho with various rerankers. Drafted and finalized the post with Kyungmin Kim.

Special thanks to the team members who built Alepho, which we mainly used to prepare the unlabeled dataset.
We are also grateful to our Intelligence Engineering team for the high-quality human evaluation of the engine with various rerankers across scientific fields.

Contributors to the internal search engine and its evaluation, in alphabetical order by surname, are *Hyunjin Cheon*, *Kyungah Cho*, *Youngjun Cho*, *Suyoung Hwang*, *Jiho Jeong*, *Sunwoo Kim*, *Donghyun Koh*, *Jeongyoon Moon*, *Geonho Nah*, *Myungsun Nam*, *Jiho Park*, *Johyun Park*, *Jiho Song*, *Hojin Yoo*, and *Yeochan Yoon*.

For the release, *Subin An*, *Deunsol Lee*, and *Johyun Park* gave valuable feedback on this post, and *Deunsol Lee* helped release the quantized model weights.

Finally, thanks to *Hyoree Park* for designing the figures.

© 2026 Asteromorph Inc. All rights reserved.

[Homepage](https://asteromorph.com)[Careers](https://careers.asteromorph.com)

