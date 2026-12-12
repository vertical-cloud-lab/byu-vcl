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
- **Physical autonomous labs are nearly absent.** No research article reports a self-driving or
  autonomous lab experiment. Such labs come up in passing in four reviews and a workshop report, and
  one Perspective, [Autonomous electrocatalytic materials discovery](https://www.oaepublish.com/articles/jmi.2026.106)
  (Dec 2026), is about them. No title or abstract mentions open hardware, remote or cloud labs,
  metamaterials, tensegrity or architected lattices (196 of the 201 records have an abstract).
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

## Our candidates, ranked

Sterling's shortlist on the issue: robot arms, the tensegrity optimization paper, generative CAD or
autonomous assembly, CALIBER. I added what else the org's repos have that could fit. Status is as of
2026-12-12.

| # | Paper | Where in JMI | Type | Ready by 31 Dec? |
| --- | --- | --- | --- | --- |
| 1 | **Tensegrity**: experiment-driven Bayesian optimization of 3D-printed tensegrity-inspired structures ([repo](https://github.com/vertical-cloud-lab/tensegrity-optimization), [project page](https://vertical-cloud-lab.github.io/tensegrity-optimization/), [manuscript PR 76](https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/76)) | *AI-Driven Inverse Design and Automated Platforms for Metamaterials* | Research Article | **Yes.** Full manuscript, SI, data, a journal-neutral arXiv build and a Zenodo archive exist |
| 2 | **Agentic research for metal AM**: how ~6,000 agent sessions built and ran the lab's powder-to-part pipeline, from the MRS Fall 2026 invited talk ([talk page](https://sgbaird.github.io/mrs-2026/), [transcripts on Zenodo](https://doi.org/10.5281/zenodo.24980648)) | *Data-Driven Innovations in Additive Manufacturing*, or a regular Perspective | Perspective | **Tight but feasible.** The talk is the outline; needs writing plus a quantitative pass over the sessions |
| 3 | **CALIBER**: Bayesian optimization of SEM/EDS settings for new alloy powders ([repo](https://github.com/vertical-cloud-lab/caliber), [page](https://vertical-cloud-lab.github.io/caliber/)) | *Artificial Intelligence for Metallic Materials Design and Development* (15 Apr 2027), or AM topic as a Technical Note | Research Article or Technical Note | No. 17 AlSi10Mg spectra so far, and no bulk reference yet, so runs are scored against the middle of the spec (ICP-MS needs HF digestion, which BYU can't do; spark-OES or ICP-OES is being priced) |
| 4 | **Robot arms**: low-cost arm cell with teleoperation and a digital twin ([repo](https://github.com/vertical-cloud-lab/robot-arms), [page](https://vertical-cloud-lab.github.io/robot-arms/)) | Regular Technical Note, later | Technical Note | No. The reliability campaign is pre-registered ([PR 89](https://github.com/vertical-cloud-lab/robot-arms/pull/89)) with no trials yet |
| 5 | **Generative CAD and autonomous assembly** (agent-designed desktop LPBF, [CADSmith fork](https://github.com/vertical-cloud-lab/CADSmith), [design thread](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/363)) | *Large Language Models and Foundation Models for Materials Informatics and Discovery* (31 May 2027) | Research Article | No. Designs and simulations exist, but the CAD-tool comparison ([powder-doser#104](https://github.com/vertical-cloud-lab/powder-doser/issues/104)) has no results |

Not shortlisted, for completeness: the powder doser's optimization paper is drafted for *Additive
Manufacturing* but needs two or three more rig days on metal feedstock
([PR 184](https://github.com/vertical-cloud-lab/powder-doser/pull/184)); the BOFN results now belong
to the *Advanced Materials* collection article ([DAL#121](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/121));
the vertical-lab digital twin is all simulated, on unmerged branches, and overlaps BOFN, so it would
suit *AI-Driven Physics-Based Simulation and Materials Informatics* (31 May 2027) at the earliest;
the CrabNet benchmark is at IMMI; and *Democratizing SDLs* and the BO Hackathon are going to
*Digital Discovery*.

### 1. Tensegrity, for the metamaterials special topic

The special topic asks for "closed-loop experimental workflows that continuously connect design,
synthesis, characterization, and validation" and "particularly welcome[s] studies demonstrating the
seamless integration of design, fabrication, characterization, where real-world experimental data is
utilized to improve algorithmic performance". That is this paper: 35 specimens printed in one piece
from PLA and TPU, drop-tested, and chosen by multi-objective Bayesian optimization over four batches.
The dominated hypervolume grew 56%, the model chose every design on the final Pareto front, and the
best-predicted design brought transmissibility to 0.803, 10% below the best initial specimen, with
about 1% print-to-print scatter. Its keywords overlap the topic's ("closed-loop optimization",
"surrogate modeling", "design-to-fabrication integration"), the topic has no papers yet, and JMI has
never published on metamaterials. The guest editor Ankit Agrawal is also a JMI Associate Editor.

- **The venue is open.** Sterling put the ASME JMD submission on hold on 2026-11-28, and that day's
  comparison recommended *Digital Discovery*. Nothing was submitted then, and I found no sign of a
  submission since ([PR 76](https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/76)).
  Switching needs the co-authors' agreement, Jeffrey Hill's as co-corresponding author included.
- **The preprint is fine.** JMI allows preprints; the cover letter has to give the preprint's DOI and
  license ([editorial policies](https://www.oaepublish.com/jmi/editorial_policies), section 12). I
  couldn't find the paper on arXiv yet, so check whether the November build was posted.
- **What changes:** an introduction that places the prism as a tensegrity unit cell for
  impact-absorbing architected materials (the TMS 2027 lattice abstract,
  [tensegrity-optimization#78](https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/78),
  is the natural "next step" paragraph); JMI's section order (Introduction, Materials and Methods,
  Results and Discussion, Conclusions); an abstract of at most 250 words and 3–6 keywords; the
  declarations block, which takes `manuscript/AI-USE.md` as its AI statement; a graphical abstract;
  and a cover letter that says "This article is for the Special Topic AI-Driven Inverse Design and
  Automated Platforms for Metamaterials". The title is already 12 words.
- **The weak spot:** a referee may ask whether a single printed prism is a metamaterial. Answer it
  in the introduction instead of waiting for the review.

### 2. A Perspective on agentic research for metal additive manufacturing

Every agent paper JMI has published is about software agents: knowledge extraction, simulation
workflows, surveys. None has an agent working in a physical lab, and no JMI research article reports
an autonomous-lab experiment at all. The lab's material is the opposite: agents that helped design the
powder doser and a desktop LPBF machine, help students choose SEM/EDS settings, slice and send prints,
launch a 173,000-run HPC campaign from one sentence, and leave public, redacted transcripts behind.
The MRS Fall 2026 talk already follows the AM pipeline (the alloy search space, atomization, the
doser, the LPBF design, the vertical lab, a literature search for the Pareto front of AM aluminum
alloys), which is theme 4 of the AM special topic ("Utilization of materials databases and large
language models (LLMs) for alloy design in AM"; "High-throughput experimental approaches for alloy
design in AM").

- **Positioning:** place the lab on the Level 0–5 autonomy scale of the Editor-in-Chief's own
  [survey](https://www.oaepublish.com/articles/jmi.2026.07), and answer the journal's
  [commentary](https://www.oaepublish.com/articles/jmi.2026.36) that LLMs work best "as assistive
  agents" under human oversight with the lab's approval gates (print approvals, the plate check,
  sign-off on ORC runs).
- **Needs:** about 5,000 words and 6 figures, like the published JMI Perspectives; one quantitative
  figure from the sessions (counts per repo, duration, what fraction touched hardware, human gates);
  and robot arms, generative CAD and CALIBER as short case studies, which uses Sterling's other three
  ideas without waiting for their data.
- **Check first:** Perspectives are "usually invited by the Editors", so confirm the invitation
  allows one. The AM topic's page "welcomes original research articles and reviews", so also ask
  whether a Perspective can go in it; if not, it goes in as a regular Perspective. It must not
  repeat the *Democratizing SDLs* resubmission or the ThinkFactory paper.

### Before submitting either

1. **Find out what the invitation names.** If it names a special topic, that decides between 1 and 2.
   If it's an open invitation, it may be for a Perspective, which suits 2.
2. **Ask the inviting editor to confirm the APC waiver in writing.** The APC is $2600 per paper. The
   [IF answer on this issue](https://github.com/vertical-cloud-lab/byu-vcl/issues/568) found that
   OAE's fee policy makes invited content generally free at the journal's discretion.
3. **Ask for an extension if needed.** It is 31 December. A late paper becomes a regular
   submission, not a rejection.
