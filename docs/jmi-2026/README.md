# Journal of Materials Informatics: what could we submit by 31 December 2026?

Notes for [issue 568](https://github.com/vertical-cloud-lab/byu-vcl/issues/568). We were invited to
submit to the *Journal of Materials Informatics* (JMI, OAE Publishing) by the end of the month.
Everything below was read on 2026-12-12 from the journal's own site, fetched through an SSH SOCKS
tunnel to the CubXL Pi (exit on the BYU network, rate-capped), plus Crossref's metadata for every
article JMI has registered.

## The journal in one paragraph

JMI ([home](https://www.oaepublish.com/jmi), ISSN 2770-372X) started in 2021. Editor-in-Chief
Tong-Yi Zhang (Shanghai University / HKUST Guangzhou). Gold open access, CC BY 4.0, **APC $2600**
with no length or color charges ([APC page](https://www.oaepublish.com/jmi/article_processing_charges)).
ESCI-indexed, JCR Q1 (Materials Science, Multidisciplinary), **impact factor 8.0 (2025)**. The
journal reports about 7 days to first decision and 34 days of peer review
([overview](https://www.oaepublish.com/jmi/journal_overview)). Its stated priorities are machine
learning and data-driven materials science, materials foundation models, **AI agents and LLMs**,
generative AI and inverse design, **autonomous materials laboratories**, software and algorithms,
and high-throughput experiments. The [aims and scope](https://www.oaepublish.com/jmi/aims_and_scope)
add "AI Materials Laboratory" and AI control of in-situ characterization, and "strongly encourage"
submitting the data and home-made software behind a paper.

## Article types ([author instructions](https://www.oaepublish.com/jmi/author_instructions))

| Type | Abstract | Length | Notes |
| --- | --- | --- | --- |
| Research Article | ≤ 250 words | no limit | Introduction, Materials and Methods, Results and Discussion, Conclusions |
| Review | ≤ 250 words, unstructured | no limit | |
| Perspective | none required | no limit | "Usually invited by the Editors"; personal assessment, not a comprehensive review |
| Technical Note | ≤ 250 words | no limit | A specific development, technique, procedure or device |
| Rapid Communication | ≤ 150 words | single continuous text | Timely, high-impact AI + materials advances |
| Viewpoints | none | "substantially shorter than articles" | Not peer reviewed |
| Commentary, Opinion, Research Highlight, Editorial, Conference Report | none | Opinion / Highlight / Editorial ≤ 2 pages | |

No limits on figures, tables or references. Title ≤ 16 words if possible, 3–6 keywords, a graphical
abstract (≥ 730 × 1228 px) is recommended, and a declarations block is required (author
contributions, data availability, **AI and AI-assisted tools statement**, funding, conflicts).

For scale, the published pieces closest to what we would write:

| Article | Type | Words | Figures | References |
| --- | --- | --- | --- | --- |
| [Autonomous electrocatalytic materials discovery](https://www.oaepublish.com/articles/jmi.2026.106) (Dec 2026) | Perspective | ~5,100 | 6 | ~49 |
| [Exploring materials data through collaboration: 2024 KRICT ChemDX Hackathon](https://www.oaepublish.com/articles/jmi.2025.65) (Nov 2025) | Perspective | ~6,400 | 6 | ~59 |
| [Additive manufacturing as a tool for high-throughput experimentation](https://www.oaepublish.com/articles/jmi.2022.19) (Aug 2022) | Viewpoints | ~3,400 | 6 | ~29 |
| [Accelerating materials discovery via AI-Agent integration of LLMs and simulation tools](https://www.oaepublish.com/articles/jmi.2025.69) (Jan 2026) | Research Article | ~4,500 | 4 | ~91 |

## Special topics closing on 31 December 2026

Four [ongoing special topics](https://www.oaepublish.com/jmi/ongoing_special_issues) close on
31 December 2026, which matches "by the end of the month". The full list, with deadlines into 2027,
is in [`jmi_special_topics_2026-12-12.csv`](jmi_special_topics_2026-12-12.csv).

| Special topic | Guest editors | Published so far | Fit for us |
| --- | --- | --- | --- |
| [AI-Driven Inverse Design and Automated Platforms for Metamaterials](https://www.oaepublish.com/specials/jmi.10531) | Ankit Agrawal (Northwestern, also a JMI Associate Editor), Jie Wang, Sheng Sun | 0 | **Strong.** Asks for "agentic AI, self-driving laboratories, and closed-loop experimental workflows that continuously connect design, synthesis, characterization, and validation", and "particularly welcome[s]" real experimental data feeding back into the algorithm |
| [Data-Driven Innovations in Additive Manufacturing](https://www.oaepublish.com/specials/jmi.10434) | Chaolin Tan, Pei Wang, Wen Chen | 0 | **Good.** In-situ monitoring, digital twins, AI-driven process-parameter optimization, LLMs and high-throughput experiments for alloy design in AM |
| [New Rare Earth Materials and Artificial Intelligence](https://www.oaepublish.com/specials/jmi.10296) | Xingjun Liu, Xingyu Gao, Xiaoyu Chong | 2 | No |
| [AI-Driven Design and Intelligent Manufacturing of Advanced Copper Alloy](https://www.oaepublish.com/specials/jmi.10362) | Yanbin Jiang, Huadong Fu, Zhu Xiao | 4 | No |

Later deadlines worth knowing: *Large Language Models and Foundation Models for Materials
Informatics and Discovery* (31 May 2027) and *AI-Driven Optoelectronic Materials Discovery and
Design: From Data Mining to Autonomous Laboratories* (31 May 2027).

The [special topic guidelines](https://www.oaepublish.com/jmi/special_issue_guidelines) say
"Overdue submissions may be excluded from the Special Topic and processed as regular submissions",
so missing 31 December costs the special topic, not the journal. The cover letter must say "This
article is for the Special Topic XXXX".

## What JMI has published (2021–2026)

Crossref lists 201 JMI articles (3 in 2021, 20 in 2022, 25 in 2023, 35 in 2024, 56 in 2025, 62 in
2026 so far), all in [`jmi_articles_crossref_2026-12-12.csv`](jmi_articles_crossref_2026-12-12.csv)
with citation counts and rough topic tags from their titles. What stands out:

- **The content is mostly alloys, catalysts and property prediction.** The most-cited papers are
  reviews: [process-parameter optimization of metal AM](https://www.oaepublish.com/articles/jmi.2022.18)
  (93 citations), [high-throughput combinatorial HEA development](https://www.oaepublish.com/articles/jmi.2022.41)
  (77), [GNNs for materials](https://www.oaepublish.com/articles/jmi.2023.10) (60),
  [multi-objective optimization in ML-assisted materials design](https://www.oaepublish.com/articles/jmi.2024.108) (35).
- **Agents are the 2026 topic.** [Agentic material science](https://www.oaepublish.com/articles/jmi.2025.87)
  (Review, Jan 2026), [A survey of agentic materials science and engineering](https://www.oaepublish.com/articles/jmi.2026.07)
  (Review, May 2026, co-authored by the Editor-in-Chief, proposing a Level 0–5 autonomy scale),
  [LLM-driven materials knowledge extraction](https://www.oaepublish.com/articles/jmi.2026.38) (Review,
  Jul 2026) and [an LLM agent that assembles simulation workflows](https://www.oaepublish.com/articles/jmi.2025.69)
  (Research Article, Jan 2026). All of them are about software agents; none runs physical hardware.
- **Physical autonomous labs are nearly absent.** One Perspective,
  [Autonomous electrocatalytic materials discovery](https://www.oaepublish.com/articles/jmi.2026.106)
  (Dec 2026). No paper on low-cost, open-hardware, remote or cloud labs, and nothing on metamaterials.
- **Optimization method papers do appear:** [Mapping Pareto fronts](https://www.oaepublish.com/articles/jmi.2023.02),
  [Bayesian active learning for Mg damping](https://www.oaepublish.com/articles/jmi.2022.06),
  [uncertainty calibration and materials optimization](https://www.oaepublish.com/articles/jmi.2025.70),
  and a [multi-fidelity learning review](https://www.oaepublish.com/articles/jmi.2025.85).
- **Community pieces get in:** a hackathon Perspective ([KRICT ChemDX](https://www.oaepublish.com/articles/jmi.2025.65))
  and a workshop Conference Report ([DCTMD](https://www.oaepublish.com/articles/jmi.2025.44)).
- The journal's [Commentary on ten selected 2025 papers](https://www.oaepublish.com/articles/jmi.2026.36)
  argues that LLMs "cannot autonomously validate hypotheses" and serve best "as assistive agents ...
  rather than as standalone decision-makers ... without human oversight and experimental
  verification". That is the stance a human-gated, agent-operated lab can speak to directly.
- Nobody from the lab has published in JMI. Taylor Sparks has one paper there
  ([jmi.2024.17](https://www.oaepublish.com/articles/jmi.2024.17)).
