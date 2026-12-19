# Open science at the 25 companies: who has a record, and who is still releasing

The question (Sterling Baird, [PR #267](https://github.com/vertical-cloud-lab/byu-vcl/pull/267), 2 December 2026): *"who are the main individuals within each of these companies who have a history in open science and are pushing for continued open science in their work?"*

Checked on 2026-12-02. The question has two parts, and this page keeps them apart:

1. **Record.** The person has public open-science work under their own name: open-source scientific software they wrote or maintain; open datasets, databases, benchmarks or model weights they released; open-science projects they led; or published arguments for openness.
2. **Still pushing.** Since joining the company, the person has released something openly through it, or keeps releasing openly while the company lists them, or argues for openness in public. A company release counts for a person only if they are an author, maintainer or named lead of it.

A strong academic record does not mean someone is releasing openly at a closed company, and several of the strongest records here are at the least open companies.

## Short answer

**Releasing openly through the company now (both parts).** Roughly in order of how much is released:
- **DP Technology:** founder and chief scientist **Zhang Linfeng**, a DeePMD-kit co-author. He co-leads the OpenLAM initiative, whose launch post says "open-source and openness will play an increasingly important role", and is last author of UniLabOS, an open (GPL-3.0) operating system for autonomous labs. Researchers **Guolin Ke** (creator of LightGBM; Uni-Mol, Uni-Mol2, Uni-3DAR, visible to mid-2025), **Chun Cai** (LAMBench) and **Xinzijian Liu** (openlam) do much of the work. The Bohrium platform stays proprietary.
- **Entalpic:** co-founders **Victor Schmidt** (CTO; #2 contributor to CodeCarbon) and **Alexandre Duval** (CSO; FAENet) run LeMaterial with Hugging Face: CC-BY datasets and Apache-2.0 code, released from 2024-12 to 2026-11. Researcher **Ali Ramlaoui** maintains much of it.
- **Orbital Industries (formerly Orbital Materials):** **Tim Duignan** and **Ben Rhodes** carry the Apache-2.0 Orb family through the 2026 pivot. Duignan committed OrbMol-v2 to the repository (May 2026), and Rhodes was first author of Orb-v3 and release manager up to v0.7.0. CEO **Jonathan Godwin** (co-first author of DeepMind's jraph) co-authored both Orb papers. **Mark Neumann** (AllenNLP, scispaCy) was Orb's first author. His GitHub profile still names Orbital Materials, but he has made no commits since April 2025 and is not on the About page.
- **Radical AI:** **Gerbrand Ceder** (reported as a co-founder), of the Materials Project and pymatgen, co-authored TorchSim and MATRIX. **Curtis Chong** leads LitXBench, and co-founder **Jorge Colindres** co-authored it. TorchSim is now community-governed. Its steering committee is **Rhys Goodall**, **Orion Cohen** ("Invested in open source and open science"), **Abhijeet Gangan** and **Janosh Riebesell** (Matbench Discovery), all Radical AI authors on the TorchSim paper. Riebesell now lists a Max Planck institute, and the others' current ties to the company are unclear.
- **Deep Principle:** co-founders **Chenru Duan** (CTO; molSimplify, OA-ReactDiff) and **Haojun Jia** (CEO), and researcher **Qiyuan Zhao** (the RGD1 reaction database). They release React-OT, ReactBench, HORM and llmeo, but the code is under CC BY-NC-SA, a non-commercial licence; only the Zenodo data are fully open (CC BY).
- **CuspAI:** CTO **Max Welling** and researchers **Nicholas Gao**, **Jonas Köhler** (bgflow) and **Felix Musil** (librascal) are behind six Apache-2.0 simulation-tooling repos (kUPS and others, 2025-26). That is tooling only: CuspAI has released no trained weights or data. CSO **Aron Walsh** wrote ["Open computational materials science"](https://doi.org/10.1038/s41563-023-01699-7) (Nature Materials, 2024) and still commits to SMACT, but through Imperial, not CuspAI.
- **Citrine Informatics:** this comes from staff scientists, not leadership. **James Saal**, an OQMD developer, co-created ORCHID (2026): CC BY 4.0 phase-equilibrium data and MIT code, with Citrine as his affiliation. **Ken Kroenlein** (ThermoML at NIST) maintains the Apache-2.0 GEMD data model and Citrine's SDK. The platform is closed.
- **Telescope Innovations:** founder **Jason Hein**, whose UBC group's GitLab has 93 public projects, and staff **Ryan Corkery**, **Veronica Lai** and **Ryan Jansonius** co-create open releases that list Telescope: IvoryOS (MIT), the HeinSight4.0 hardware files and data, and lithium-processing data. All are led by UBC or NRCan, not released under Telescope's name.
- **Intrepid Labs:** CSO **Pauric Bannigan**, R&D director **Riley Hickman** (lead developer of Olympus and Atlas) and CEO **Christine Allen** put out the company's first open release in October 2026: CC-BY data and MIT code for a pellet-optimisation campaign. The ANDROMEDA planner that ran it is proprietary.
- **Lila Sciences:** **Kenneth Stanley** and **Joel Lehman** (POET) released two datasets on Lila's Hugging Face org (October 2026). Materials leaders **Rafael Gómez-Bombarelli** and **John Gregoire**, and researcher **Santiago Miret** (Open MatSci ML Toolkit), release code and data with Lila listed as an affiliation, but through MIT, Cornell-led papers or Zenodo, not through Lila. Nothing open has come from the autonomous-lab side.
- **Weaker cases:**
  - **Atinary:** **Loïc Roch** (Phoenics, Gryffin, ChemOS) has one MIT-licensed release since founding (chem-MFBO, 2024-25).
  - **Emerald Cloud Lab:** **Brian Frezza** fronted the 2023 open-sourcing of Symbolic Lab Language (GPL-3.0, "to support the mission of open science"). It runs only with Mathematica and an ECL account.
  - **Matlantis:** PFP is closed. **So Takamoto**'s HME21 dataset dates from 2022, and **Kohei Shinohara** (spglib, moyo) releases through PFN and the community, not Matlantis.
  - **Altrove:** CTO **Joonatan Laulainen** (pyxem) is last author on five open-access preprints, but only one released code or data.

**Strong record, nothing open through the company.**
- **Periodic Labs:** co-founder **Ekin Dogus Cubuk** (GNoME, whose code is Apache-2.0 and whose data are CC BY-NC) and **Dzmitry Bahdanau** (TapeAgents, PipelineRL, BabyAI). The company has no GitHub or Hugging Face org, and its launch post calls lab data "high-quality data … that exists nowhere else".
- **Aionics:** CEO **Venkat Viswanathan** (Battery Data Genome). His Michigan group still releases Apache-2.0 code; the company releases nothing.
- **Mitra Chem:** **William Chueh** (the open Severson 2019 cycle-life data) and CTO **Chirranjeevi Gopal** (a Battery Data Genome co-author).
- **Chemify:** **Lee Cronin**. XDL is AGPL-3.0 from his Glasgow group, while Chemify itself is gated and its one affiliated piece argues for "data security".
- **Dunia Innovations:** CEO **Alexander Hammer** (ChemPU code and data, Glasgow).
- **Others:** **Alán Aspuru-Guzik**, still open through U of T and the Acceleration Consortium but not through Intrepid; Entalpic CEO **Mathieu Galtier** (Substra); Matlantis CEO **Daisuke Okanohara**; Citrine's **Steven Kauwe** (CrabNet); Telescope's **Lars Yunker** (PythoMS).

**Left the company:**
- **Bryce Meredig** (Citrine; now Travertine Labs).
- **Julia Ling** (Citrine, 2021).
- **Matthew Horton** (Materials Project, MatterGen). His GitHub reads "Formerly Periodic Labs".
- **Janosh Riebesell** and **Adeesh Kolluru** (Radical AI).
- **Alán Aspuru-Guzik** and **Christoph Kreisbeck** (Kebotix).

**Advisors with strong open records:**
- **CuspAI:** **Kristin Persson** (Materials Project) and **Yann LeCun**.
- **Altrove:** **Anubhav Jain** (FireWorks, matminer).
- **Periodic:** **Chris Wolverton** (OQMD).
- **MatNex:** **Gábor Csányi** (QUIP, MACE), who co-authored the company's 2026 preprint, and **Eva Zurek** (XtalOpt).
- **Atinary:** **Joshua Schrier** and **Alex Norquist** (Dark Reactions Project, ESCALATE), **Paco Laveille** (Swiss CAT+) and **José Miguel Hernández-Lobato**.
- **Emerald Cloud Lab:** **Erika DeBenedictis** (Align to Innovate), **Gabe Gomes** and **Andrew Trister**.
- **DP Technology:** **Weinan E**.
- **Matlantis:** **Ju Li**.

**No one found:** Medra, Tetsuwan Scientific, Mattiq and Polymerize. Kebotix too: everyone with an open record has left.

## At a glance

| Company | What the company itself releases openly | People meeting both parts |
|---|---|---|
| [Aionics](#aionics-aionics--profile) | nothing | borderline: one developer's RDKit contributions, in his own name |
| [Altrove](#altrove-altrove--profile) | 5 open-access preprints; 1 with code and data | Laulainen (weak) |
| [Atinary](#atinary-atinary--profile) | 1 MIT benchmark codebase; SDK wrappers | Roch (one release) |
| [Chemify](#chemify-chemify--profile) | nothing (XDL is Glasgow's) | none |
| [Citrine](#citrine-informatics-citrine-informatics--profile) | Apache-2.0 SDK, GEMD and lolo; staff-led open data | Saal, Kroenlein |
| [CuspAI](#cuspai-cuspai--profile) | six Apache-2.0 tooling repos (2025-26) | Welling, Gao, Köhler, Musil |
| [Deep Principle](#deep-principle-deep-principle--profile) | code CC BY-NC-SA; data CC BY | Duan, Jia, Zhao |
| [DP Technology](#dp-technology-dp-technology--profile) | DeePMD-kit, Uni-Mol, UniLabOS, LAMBench, OpenLAM | Zhang, Ke, Cai, Liu |
| [Dunia](#dunia-innovations-dunia-innovations--profile) | nothing | none (one researcher's academic data) |
| [Emerald Cloud Lab](#emerald-cloud-lab-emerald-cloud-lab--profile) | SLL, GPL-3.0 (needs Mathematica and an ECL account) | Frezza (weak) |
| [Entalpic](#entalpic-entalpic--profile) | LeMaterial with Hugging Face | Schmidt, Duval, Ramlaoui |
| [Intrepid Labs](#intrepid-labs-intrepid-labs--profile) | 1 dataset + code (2026-10); planner proprietary | Bannigan, Hickman, Allen |
| [Kebotix](#kebotix-kebotix--profile) | nothing | none (open-science founders gone) |
| [Lila Sciences](#lila-sciences-lila-sciences--profile) | 2 Hugging Face datasets (open-endedness team) | Stanley, Lehman; Gómez-Bombarelli, Gregoire, Miret via academic partners |
| [MatNex](#materials-nexus-now-matnex-materials-nexus--profile) | 1 BSD repo (2026-11), 1 open preprint | none (advisor Csányi collaborates) |
| [Matlantis](#matlantis-matlantis--profile) | tutorials, examples; HME21 data (2022) | Takamoto (2022 only) |
| [Mattiq](#mattiq-mattiq-formerly-stoicheia--profile) | nothing | none |
| [Medra](#medra-medra--profile) | nothing | none |
| [Mitra Chem](#mitra-chem-mitra-chem--profile) | nothing | none (Chueh, Gopal: record only) |
| [Orbital](#orbital-materials-now-orbital-industries-orbital-materials--profile) | Orb models and weights, Apache-2.0; MofasaDB, CC BY | Duignan, Rhodes, Godwin (Neumann unclear) |
| [Periodic Labs](#periodic-labs-periodic-labs--profile) | nothing | none (Cubuk, Bahdanau: record only) |
| [Polymerize](#polymerize-polymerize--profile) | nothing | none |
| [Radical AI](#radical-ai-radical-ai--profile) | TorchSim (now community-run), LitXBench, MATRIX and other HF datasets | Ceder, Chong, Colindres; Goodall, Cohen, Gangan (ties unclear) |
| [Telescope](#telescope-innovations-telescope-innovations--profile) | nothing under its name; staff co-create UBC/NRCan releases | Hein, Corkery, Lai, Jansonius |
| [Tetsuwan](#tetsuwan-scientific-tetsuwan-scientific--profile) | nothing (site down) | none |

## What the pattern looks like

1. **Open where it is infrastructure, closed where it is the product.** What gets released:
   - interatomic potentials (Orb);
   - simulators (TorchSim, kUPS, DeePMD-kit);
   - datasets (LeMaterial, MofasaDB, ORCHID);
   - benchmarks (LitXBench, LAMBench, ReactBench).

   What stays closed is the lab data, the platforms (CurieOS, SDLabs, ANDROMEDA, Bohrium, PFP, the Citrine platform) and the discovery models. DP Technology's UniLabOS is the only open-sourced lab operating system among the 25.
2. **Staff and technical founders carry it, not CEOs.** At Citrine, Orbital, CuspAI, Telescope and Radical AI, the open work is committed and maintained by staff scientists and engineers. Elsewhere it is CTOs and chief scientists: Zhang, Schmidt, Duval, Duan, Welling and Hein. Four CEOs are authors of an open release: Godwin, Allen, Jia and Krause (TorchSim).
3. **Much of it runs through academic appointments.** Walsh (Imperial), Gómez-Bombarelli (MIT), Hein (UBC), Viswanathan (Michigan), Cronin (Glasgow) and Aspuru-Guzik (Toronto) release openly from their university groups, with the company at most listed as a second affiliation. Advisors Schrier and Csányi do the same.
4. **The biggest records are at the least open company.** Periodic Labs has GNoME's lead, an inventor of neural attention and an OQMD founder on its advisory board, and has released no code, weights or data.
5. **Licences matter as much as releases.** The following are open in name more than in use:
   - Deep Principle's code (CC BY-NC-SA, not open source by the OSI definition);
   - GNoME's data (CC BY-NC);
   - Coscientist's code (Apache 2.0 with Commons Clause);
   - ECL's SLL (GPL-3.0, but it needs Mathematica and an ECL login).
6. **Open projects outlive company ties.** TorchSim moved from Radical AI's GitHub to its own org with a steering committee. An edit on 2026-10-10 dropped "Radical AI" from its lead maintainer's label, and several of its creators have since left the company.
7. **Published arguments for openness are rare.** Explicit statements were found from:
   - Aron Walsh (the 2024 Nature Materials piece);
   - Zhang Linfeng's OpenLAM launch post;
   - Orion Cohen's GitHub bio;
   - ECL's 2023 announcement;
   - Aspuru-Guzik's "open innovation approach" for SDL software;
   - the Entalpic and Hugging Face launch of LeMaterial.

   Everyone else here is judged by what they released, not by what they said.

## How to read the company sections

Tiers in the tables:
- **A**: has a record *and* visible open work or public advocacy through the company since joining. This tier answers the question.
- **B**: has a strong record, but nothing open is visible since joining the company. The table says what was checked.
- **C**: an advisor, board member or investor-side person with an open-science record.
- **D**: has left the company; listed only where they were one of its main open-science figures.

Source marks:
- **(snippet):** a search-result summary that was not opened. Everything else was opened directly, or read from an API record.
- **(GH) / (GitHub API):** read through the GitHub API (licences, contributor and commit counts, public org members, the "company" field on a profile).
- **(OA) / (OpenAlex):** author lists and affiliations from OpenAlex.
- **"cited in the company profile":** the source is already linked in that company's page under [`companies/`](companies/).

Lila Sciences titles and dates come from this survey's Wayback-sourced team-page data ([`data/lila-sciences.json`](data/lila-sciences.json)).

## Method and limits

- **Sources.** Repository and contributor data (GitHub API, GitLab, Hugging Face API), author lists and affiliations (arXiv, OpenAlex, Crossref), dataset records (Zenodo, figshare), and the companies' own sites, blogs and press releases. No LinkedIn, nothing logged in, and no Pi.
- **How it was run.** Five research passes ran in parallel, four to six companies each. Each was told to treat the starting leads as unverified, and several leads were rejected:
  - Tian Xie and Sam Schoenholz at Periodic;
  - Han Wang and Jinzhe Zeng at DP Technology;
  - Curtis Berlinguette as a Telescope co-founder;
  - Julia Ling as a lolo author.

  The key claims for each company were then re-checked against the APIs: licences, contributor counts, arXiv author lists, the Zenodo creator and affiliation records, the TorchSim governance file and the OpenLAM quote.
- **Whose names appear.** This page goes beyond the survey's [leadership-only rule](README.md#whose-names-appear). It names researchers for their own open-science work, as published under their name, and only where their tie to the company is public in that work, on a company page or in a company GitHub org. Nothing else about them is recorded.
- **Limits.**
  - GitHub "company" fields are self-reported and can be stale. Steven Kauwe's still says University of Utah, for example.
  - An affiliation on a 2025 paper does not prove someone still works there. Where a departure or an unclear tie was found, the table says so.
  - Advisors were checked lightly, and each company section lists who was not checked.
  - "Nothing open found" means nothing was found in GitHub, Hugging Face, Zenodo, OpenAlex and the company's site. It does not mean nothing exists.
- **Related.** The first round of [#380](https://github.com/vertical-cloud-lab/byu-vcl/issues/380) scored company-level openness for Citrine, CuspAI, Orbital, Periodic and Radical AI. This page agrees with it except on CuspAI, which has released Apache-2.0 tooling since that round ([cusp-ai-oss](https://github.com/cusp-ai-oss)). See also [`related.md`](related.md).

## By company

### Aionics (`aionics`) · [profile](companies/aionics.md)
**Company-level open output:** none found. Checked:
- The GitHub org [aionics-io](https://github.com/aionics-io) has only two forks: ase-espresso (GPL-3.0) and PSPs.
- [OpenAlex raw-affiliation "Aionics"](https://api.openalex.org/works?filter=raw_affiliation_strings.search:%22Aionics%22) shows company papers from 2020-2024 by Sendek and Pellouchoud, mostly closed access (e.g. [2022](https://doi.org/10.1002/aenm.202200553), [2024](https://doi.org/10.1021/acs.jpcc.4c02079)), with no released code or data.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Venkat Viswanathan | Co-founder (2020); CEO by 2026-03; sole executive officer on the 2026 Form D ([Form D 2026](https://www.sec.gov/Archives/edgar/data/2023133/000202313326000001/primary_doc.xml), [about](https://aionics.io/about), both cited in the company profile) | **B** | Co-author of [Principles of the Battery Data Genome (Joule 2022)](https://doi.org/10.1016/j.joule.2022.08.008), a perspective arguing for open battery data (Crossref; his affiliation in it is CMU) | Nothing open through Aionics. His University of Michigan group keeps releasing Apache-2.0 code: the [smirk tokenizer](https://github.com/BattModels/smirk) ([arXiv 2409.15370](https://arxiv.org/abs/2409.15370), where he is last author) and [MIST](https://github.com/BattModels/mist) (pushed 2026-10). The [BattModels org](https://github.com/BattModels) describes itself as his group's. So he is open as an academic but not at the company. The "Julia SciML" lead was not checked |
| Jeremy E. Monat | Scientific software developer (his [GitHub bio](https://github.com/bertiewooster)); title at Aionics not verified. Aionics affiliation appears on his blog posts from 2023 to 2025 (OpenAlex raw affiliation, e.g. [2023](https://doi.org/10.59350/f8ww5-je422), [2025](https://doi.org/10.59350/nn2wt-zg923)) | **A** (personal capacity; see notes) | Conceived and coded the RDKit `MolsMatrixToGridImage` feature, and was technical writer for SymPy's 2022 Season of Docs ([blog](https://bertiewooster.github.io/)) | 11 commits to [rdkit/rdkit](https://github.com/rdkit/rdkit/commits?author=bertiewooster) between 2022-12 and 2025-05 (GitHub API), plus open cheminformatics tutorials into 2026 |

- **Checked, not included:**
  - **Austin Sendek** (co-founder and former CEO, off the leadership page by 2026-03 per the company profile): his Aionics papers are mostly closed and come with no open code or data.
  - **Lenson Pellouchoud:** the same; co-author of two closed Aionics papers.
- **Leads not verified:**
  - Viswanathan's open-source scientific ML in Julia was not checked.
  - Whether Monat is still at Aionics: his 2025-26 posts carry no affiliation.
- **Notes:**
  - Monat's open work is in his own name. Aionics publishes nothing open, so treat him as a peripheral A.

### Altrove (`altrove`) · [profile](companies/altrove.md)
**Company-level open output:**
- **Repositories:** No GitHub or Hugging Face organisation (checked `altrove` and `altrove-ai` on both).
- **Preprints:** Five open-access arXiv preprints carry Altrove affiliations (2025-11 to 2026-11): [2511.01790](https://arxiv.org/abs/2511.01790), [2611.21116](https://arxiv.org/abs/2611.21116), [2611.22623](https://arxiv.org/abs/2611.22623), [2611.30066](https://arxiv.org/abs/2611.30066) and [2611.30070](https://arxiv.org/abs/2611.30070).
- **Code and data:** Only 2611.21116 releases any, through the first author's own accounts: code ([MIT](https://github.com/Natalija-Stepurko/mlip-embedding-probes)) and embeddings ([CC-BY-4.0/Apache-2.0](https://huggingface.co/datasets/NatalijaStepurko/orb-mp-embeddings)).

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Joonatan Laulainen | Co-founder, CTO (2024-01; [TechCrunch](https://techcrunch.com/2024/07/03/altrove-uses-ai-models-and-lab-automation-to-create-new-materials/)). Altrove affiliation is on [2611.30070](https://arxiv.org/abs/2611.30070). | A (weak) | [pyxem](https://github.com/pyxem/pyxem) (GPL-3.0, 4D-STEM): #5 contributor with 183 commits, the last in 2022-07, as [JoonatanL](https://github.com/JoonatanL), a profile that names him. | Last author of all five Altrove preprints. Only one of them (2611.21116, 2026-11) released code and data. His `joonatan-altrove` GitHub account has no public repositories. |
| Anubhav Jain | Scientific advisor ([about](https://altrove.ai/about), live 2026-12-02: "Co-lead Materials Project") | C | [FireWorks](https://github.com/materialsproject/fireworks): #1 contributor with 2,474 commits. [matminer](https://github.com/hackingmaterials/matminer): #2 with 712. Profile: [computron](https://github.com/computron). | Not applicable (advisor) |

- **Checked, not included:**
  - **Thibaud Martin (CEO):** no open-science record found.
  - **Harry Sevi (Altrove; first author of two preprints):** no code or data.
  - **Thomas Clozel, Mickey Kertesz, Martin Gassinklo (advisors):** no authored open-science record found.
- **Leads not verified:**
  - Michal Valko and Luc Vincent: open records not checked.
- **Notes:**
  - Natalija Stepurko (Altrove affiliation in her own preprint) is the only Altrove author found releasing code or data.

### Atinary (`atinary`) · [profile](companies/atinary.md)
**Company-level open output:** Small. The org [Atinary-technologies](https://github.com/Atinary-technologies) holds:
- Apache-2.0 copies of phoenics (2019) and gryffin (2021);
- SDK wrappers for the proprietary SDLabs platform (nexus_sdk, sdlabs_wrapper);
- one recent research release, [chem-MFBO](https://github.com/Atinary-technologies/chem-MFBO) (MIT, 2024-10), the code for a Nat Comput Sci 2025 paper.

The [about page](https://atinary.com/about-us/) says nothing about openness.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Loïc Roch | Co-founder & CTO (2019; [about](https://atinary.com/about-us/)) | A (one release) | Co-author of Phoenics ([ACS Cent Sci 2018](https://doi.org/10.1021/acscentsci.8b00307)), Gryffin ([APR 2021](https://doi.org/10.1063/5.0048164)) and Olympus ([MLST 2021](https://doi.org/10.1088/2632-2153/abedc8)); first author of ChemOS ([PLoS ONE 2020](https://doi.org/10.1371/journal.pone.0229862)). All four list Harvard or Toronto/Vector, not Atinary (OA). Phoenics and Gryffin code is Apache-2.0 (GH); I did not re-check whether Olympus and ChemOS code is open | Last author, under Atinary, of "Best practices for multi-fidelity Bayesian optimization in materials and molecular research" ([Nat Comput Sci 2025](https://doi.org/10.1038/s43588-025-00822-9)). Its code is MIT-licensed in chem-MFBO, whose README says it was "created in a collaboration between Atinary Technologies Inc. and" EPFL's LIAC/LPDC labs. He is not a committer on it |
| Joshua Schrier | Scientific Advisory Board ([about](https://atinary.com/about-us/)) | C | Dark Reactions Project ([Nature 2016](https://doi.org/10.1038/nature17439)) and ESCALATE ([MRS Commun 2019](https://doi.org/10.1557/mrc.2019.72)); the project code is MIT on [github.com/darkreactions](https://github.com/darkreactions) (ESCALATE, ESCALATE_Capture, rapid) (GH) | Still releasing openly from his university, not through Atinary: [SynthGPT](https://github.com/jschrier/SynthGPT) (MIT, "Code and Data for …", 2024), [SeparationLLM](https://github.com/jschrier/SeparationLLM) (MIT, 2025), [rodeostat_wolfram](https://github.com/jschrier/rodeostat_wolfram) (MIT, 2026), and a CC BY blog |
| Alex Norquist | Scientific Advisory Board ([about](https://atinary.com/about-us/)) | C | Last author of the Dark Reactions paper (Nature 2016) and co-author of ESCALATE (2019); darkreactions code is MIT | Nothing through Atinary found |
| José Miguel Hernández-Lobato | Scientific Advisory Board ([about](https://atinary.com/about-us/)) | C | Not checked beyond the item at right. The GAUCHE lead is rejected: he is not in its [author list](https://arxiv.org/abs/2212.04450) | Co-author, under Cambridge, of Atinary's open chem-MFBO release (Nat Comput Sci 2025, OA) |
| Paco Laveille | Scientific Advisory Board ([about](https://atinary.com/about-us/)) | C | First author of the Swiss CAT+ infrastructure paper ([Chimia 2023](https://doi.org/10.2533/chimia.2023.154)); last author of the PyCatDat FAIR-data workflow ([Digital Discovery 2025](https://doi.org/10.1039/d4dd00350k); open access and code on ETH GitLab, both from a search snippet) | Nothing through Atinary found |

- **Checked, not included:**
  - **Hermann Tribukait (Co-founder & CEO):** economist and entrepreneur; no open-science record, and not a chem-MFBO author.
  - **Stephen Buchwald (SAB):** no open-science lead; not checked further.
  - **Horst Simon (SAB):** HPC leadership (ADIA AI Lab, formerly LBNL); I did not check for an open-science record in this field.
  - **Riccardo Barbano and Daniel Pacheco Gutiérrez:** Atinary co-authors of chem-MFBO (OA), and Pacheco Gutiérrez commits as `atinary-dpacheco`. I did not check whether they have a separate open-science record.
- **Leads not verified:**
  - **GitHub user `loicRoch`:** the profile (company "o'Clock", three.js repos) is probably a different person, so I did not attribute it to him.
  - **Dark Reactions database:** I did not check whether it can still be downloaded; its `DRP` repo has no licence.
- **Notes:**
  - Roch's strongest open record (Phoenics, ChemOS, Gryffin, Olympus) predates Atinary or carries academic affiliations. Since founding, Atinary's visible open output is one MIT-licensed benchmark codebase plus SDK wrappers for the proprietary SDLabs platform.
  - The advisory board (Schrier, Norquist) carries most of Atinary's open-science weight, but that open work comes from their universities, not from Atinary.

### Chemify (`chemify`) · [profile](companies/chemify.md)
**Company-level open output:** None found.
- No Chemify GitHub org (the search turned up only an unrelated "Chemify-Education"), no HF org, and no Zenodo records with a Chemify affiliation.
- OpenAlex has one Chemify-affiliated work: Cronin's 2024 GEN piece titled "...A call for data security and supply chain resilience" ([doi](https://doi.org/10.1089/gen.44.07.10); title only).
- The [home page](https://www.chemify.io/) describes gated access ("Partners access this integrated capability through Genesis, with allocated threads of chempute") and "All rights reserved", and does not mention XDL, standards or open source.
- XDL itself is the Cronin Group's (University of Glasgow), not Chemify's. It is public on [GitLab](https://gitlab.com/croningroup/chemputer/xdl) under AGPL-3.0, dual-licensed: AGPLv3 for non-profit use and a commercial licence "with the Cronin Group" ([licence page](https://www.chem.gla.ac.uk/cronin/media/license/), which does not mention Chemify). Its default branch has had 0 commits since 2025-01-01 (GitLab API), although the project shows activity on 2026-11-01.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Lee (Leroy) Cronin | Founder, CEO, board (2019-10; Companies House and About page, via the company profile) | B | His group publishes XDL and the ChemPU libraries as open source (AGPLv3; [GitLab](https://gitlab.com/croningroup/chemputer/xdl), created 2020). He is a creator of the [code and data for the 2022 ChemPU literature-database paper](https://doi.org/10.5281/zenodo.6534009) and co-author of [Chemputation and the Standardization of Chemical Informatics](https://doi.org/10.1021/jacsau.1c00303) (JACS Au 2021). | Since founding Chemify, his open work continues under Glasgow only: the 2024 cross-lab XDL paper with Hein ([Nature Synthesis](https://doi.org/10.1038/s44160-023-00473-6), green OA, Glasgow affiliation only). Nothing open has come through Chemify. The company's site is closed and its only affiliated publication argues for "data security". |

- **Checked, not included:**
  - Knut Sauer (CTO): OpenAlex shows 13 works, in computing, and no open code or data release.
  - XDL's top GitLab contributors are Cronin-group developers. None has a public Chemify affiliation in OpenAlex or Zenodo, so none is named here.
- **Leads not verified:**
  - Mike Bell (CTO named in the Series B release) was not checked.
  - Kim Branson (advisor; OpenAlex profile at GSK, 59 works): his open-science record was not checked.
  - It is not known whether Chemify promotes XDL as an open standard anywhere other than its home page; nothing on that page does.
- **Notes:**
  - Two other companies here have Cronin-group roots. Dunia's CEO and CTO are Cronin alumni, and Telescope's Hein co-authored the XDL portability paper. The "XDL as a shared standard" push is academic (Glasgow), not Chemify's.

### Citrine Informatics (`citrine-informatics`) · [profile](companies/citrine-informatics.md)
**Company-level open output:** The SDK and data-model libraries are Apache-2.0 and still actively maintained in 2025-26: [citrine-python](https://github.com/CitrineInformatics/citrine-python), [gemd-python](https://github.com/CitrineInformatics/gemd-python) and [lolo](https://github.com/CitrineInformatics/lolo) (GitHub API). The platform itself is proprietary, and its 2026 description is a paper, not code ([arXiv 2607.25039](https://arxiv.org/abs/2607.25039)). [python-citrination-client](https://github.com/CitrineInformatics/python-citrination-client) and [MPEA_dataset](https://github.com/CitrineInformatics/MPEA_dataset) are archived (GitHub API). The live [about page](https://citrine.io/about/) says nothing about open source or open data. Openness now comes from individual staff scientists, not from the platform.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| James E. Saal | Staff scientist, title not verified. Citrine-affiliated in papers 2022-2026 ([OpenAlex, Citrine institution](https://api.openalex.org/works?filter=institutions.id:I4210143896,publication_year:2022-2026)) and on Zenodo records dated 2026-10-28 | **A** | Co-developer of the open OQMD: co-author of [Reflections on one million compounds in the OQMD (2022)](https://doi.org/10.1088/2515-7639/ac7ba9). Co-author of the open [MPEA alloy dataset (Sci. Data 2020)](https://doi.org/10.1038/s41597-020-00768-9) (Crossref author list), released as [CitrineInformatics/MPEA_dataset](https://github.com/CitrineInformatics/MPEA_dataset) (Apache-2.0) | **ORCHID (2026)**, co-created with Arróyave (Texas A&M) and Shin (ORNL); Zenodo lists Saal's affiliation as "Citrine Informatics". Open CALPHAD and phase-equilibrium data, CC BY 4.0 ([umbrella record](https://zenodo.org/records/23736065)); [ORCHID-Bench](https://zenodo.org/records/23748414) (code MIT, data CC BY 4.0); [orchid-mcp](https://zenodo.org/records/23748397) (MIT); [main record](https://doi.org/10.5281/zenodo.23748334); [arXiv 2610.41164](https://arxiv.org/abs/2610.41164). Also co-author of the [HUGO-CS cold-spray dataset (arXiv 2605.04257, 2026)](https://arxiv.org/abs/2605.04257); I did not check its release terms. Co-author of the [Roadmap on data-centric materials science (2024)](https://doi.org/10.1088/1361-651x/ad4d0d) |
| Ken (Kenneth) Kroenlein | Maintainer of Citrine's open libraries, title not verified. GitHub profile company is "@CitrineInformatics" ([profile](https://github.com/kroenlein)); first gemd-python commit 2019-09-18 (GitHub API); Citrine-affiliated papers 2022-2026 ([OpenAlex author](https://openalex.org/A5022004120)) | **A** | At NIST 2009-2024 ([OpenAlex affiliations](https://openalex.org/A5022004120)), working on the open ThermoML data-exchange standard: co-author of [Update on ThermoML (2017)](https://doi.org/10.1515/ci-2017-0314) | Top committer to the open GEMD data model, [gemd-python](https://github.com/CitrineInformatics/gemd-python) (489 commits; 14 since 2025). Most active committer to [citrine-python](https://github.com/CitrineInformatics/citrine-python) since 2025 (33 commits) and to [lolo](https://github.com/CitrineInformatics/lolo) (20). Co-author of the [HUGO-CS dataset paper (2026)](https://arxiv.org/abs/2605.04257) |
| Vinay I. Hegde | Research scientist, title not verified. Citrine-affiliated in papers 2022-2024 (OpenAlex) | **A, but only through 2024** (not seen at Citrine since) | OQMD: co-author of [Reflections on one million compounds in the OQMD (2022)](https://doi.org/10.1088/2515-7639/ac7ba9), affiliated with Citrine | Main contributor (14 commits) to the MIT-licensed [closed-loop-acceleration-benchmarks](https://github.com/aced-differentiate/closed-loop-acceleration-benchmarks), the code for the Citrine-affiliated [Digital Discovery 2023 paper](https://doi.org/10.1039/d2dd00133k). Contributor to [auto-electrocatalyst-discovery](https://github.com/aced-differentiate/auto-electrocatalyst-discovery) (MIT), which goes with the [2024 paper](https://doi.org/10.1039/d3dd00244f). Both repos sit in the ARPA-E DIFFERENTIATE org, not Citrine's |
| Steven K. Kauwe | Scientist; title not public. Citrine affiliation on the 2026 platform paper ([arXiv 2607.25039](https://arxiv.org/abs/2607.25039)); OpenAlex gives Citrine as his last known institution ([OpenAlex](https://openalex.org/A5104010248)) | B | Co-author of CrabNet ([npj Comput. Mater. 2021](https://doi.org/10.1038/s41524-021-00545-1)), whose code is MIT-licensed ([anthony-wang/CrabNet](https://github.com/anthony-wang/CrabNet)), and author of the [CBFV](https://github.com/Kaaiian/CBFV) featurisation repo (no licence file) | Nothing open found since joining: his GitHub account ([Kaaiian](https://github.com/Kaaiian)) has no pushes after 2022 and still names the University of Utah, and his Citrine paper describes the proprietary platform. (Checked by the lead run, not the group agent.) |
| Bryce Meredig | Co-founder, former CSO. The live [about page](https://citrine.io/about/) names him only as co-founder; his 2026 PNAS paper lists [Travertine Labs](https://api.crossref.org/works/10.1073/pnas.2520324123) ([paper](https://doi.org/10.1073/pnas.2520324123)) | **D** | Co-author of the [MPEA open dataset](https://doi.org/10.1038/s41597-020-00768-9). Co-author of Citrine's open closed-loop benchmark work ([2023](https://doi.org/10.1039/d2dd00133k), [2024](https://doi.org/10.1039/d3dd00244f), both gold OA; code in the MIT repos above) | Left Citrine (evidence above). He was one of Citrine's main open-data figures while there |

- **Checked, not included:**
  - **Julia Ling:** left in about April 2021 and moved to X, the Moonshot Factory ([village.ai](https://village.ai/person/julia-ling-MTc2MzI0Ng), snippet; CTO in a [2021 interview](https://emerald.vc/insights-based-decision-making-julia-ling-citrine-informatics), snippet). She is absent from the live about page. The "lolo" lead is wrong: she is not among lolo's top contributors (GitHub API). Her open code, [sandialabs/tbnn](https://github.com/sandialabs/tbnn) (BSD-3), comes from her time at Sandia, before Citrine.
  - **Greg Mulholland (CEO):** last author of the 2026 platform paper, which describes a proprietary platform. No open code or data record found.
- **Leads not verified:**
  - **Max Hutchinson:** wrote most of lolo (565 commits) and was a large contributor to GEMD and citrine-python. His last commits to Citrine repos are from 2021-08 to 2021-10 (GitHub API), so he has probably left, but I could not verify his current affiliation.
  - **Maxwell C. Venetos:** Citrine-affiliated (first author of [arXiv 2607.25039](https://arxiv.org/abs/2607.25039)), with 12 lolo commits since 2025. I did not check his open-science record from before Citrine.
  - The finding in #380's first round that Citrination's public data service shut down was not re-checked.
- **Notes:**
  - The open work that is still going on is staff-led (Saal, Kroenlein) and partly co-owned with academic and national-lab partners (ORCHID). Leadership publishes nothing open.

### CuspAI (`cuspai`) · [profile](companies/cuspai.md)
**Company-level open output:** The first round of #380 found no open code; that is out of date.
- **Open-source organisation:** CuspAI's GitHub profile points to [cusp-ai-oss](https://github.com/cusp-ai-oss) ([profile README](https://github.com/cusp-ai)). It holds six Apache-2.0 repositories:
  - [kUPS](https://github.com/cusp-ai-oss/kUPS): a JAX toolkit for atomistic simulation, created 2026-04-16, still being pushed on 2026-12-02, 238 stars. It is on PyPI up to 1.0.8 ([PyPI](https://pypi.org/project/kups/) (snippet)).
  - tojax, tonno, slub and nanoargs (all 2026).
  - [widom](https://github.com/cusp-ai-oss/widom) (2025).
- **Hugging Face:** [CuspAI](https://huggingface.co/CuspAI) hosts JAX conversions of third-party weights (Orb, MACE, MatterSim), not models CuspAI trained.
- **Not found:** any CuspAI-trained model or dataset.
- **On the homepage:** "open source" appears only in a partner quote from Meta FAIR's Rob Fergus about Meta's own models ([cusp.ai](https://www.cusp.ai/)).

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Max Welling | Co-founder, CTO (2024-03; [CH officers](https://find-and-update.company-information.service.gov.uk/company/15549537/officers), [cusp.ai](https://www.cusp.ai/)) | A | Co-author of widely used papers released with open code, e.g. GCN ([tkipf/gcn](https://github.com/tkipf/gcn), MIT, cited as Kipf & Welling 2017). This is a PI and co-author record, not a maintainer record. | A named author in the [kUPS](https://github.com/cusp-ai-oss/kUPS) citation (2026, Apache-2.0), next to "CuspAI Team". |
| Aron Walsh | Chief Scientific Officer (2026-01; [Imperial](https://www.imperial.ac.uk/news/articles/engineering/materials/2026/imperial-expert-leads-science-at-2-billion-ai-materials-company-cuspai/), [cusp.ai](https://www.cusp.ai/)); keeps his Imperial chair | A (through Imperial, not CuspAI) | [SMACT](https://github.com/WMD-group/SMACT): 71 commits. Wrote "Open computational materials science", Nat. Mater. 23, 16 (2024) ([doi](https://doi.org/10.1038/s41563-023-01699-7) (snippet)). | 13 SMACT commits since 2026-01-01 ([commits](https://github.com/WMD-group/SMACT/commits?author=aronwalsh)). Active since 2026-06 on the open AIforMaterials course repos ([org](https://github.com/AIforMaterials)). He is **not** a named author of any CuspAI release. |
| Nicholas Gao | Researcher; GitHub [profile](https://github.com/n-gao) says "Cusp AI" | A (record modest) | Public neural-wavefunction research code: [pesnet](https://github.com/n-gao/pesnet) (2021, non-standard licence) and [neural-pfaffian](https://github.com/n-gao/neural-pfaffian) (2024, no licence file). | First-named kUPS author with 258 of its commits, and top tojax committer. |
| Jonas Köhler | Researcher; GitHub [profile](https://github.com/jonkhler) says "@Cusp-AI" | A | [bgflow](https://github.com/noegroup/bgflow) (MIT; Boltzmann generators, Noé group): #2 contributor with 84 commits. | kUPS co-author (67 commits) and main tonno committer (23 commits). |
| Felix Musil | Researcher; GitHub [profile](https://github.com/felixmusil) says "CuspAI" | A (small contribution since joining) | [librascal](https://github.com/lab-cosmo/librascal) (LGPL-2.1, EPFL COSMO): #1 contributor with 1,137 commits. | 4 commits to kUPS and 1 to tojax. Not a named kUPS citation author. |
| Kristin Persson | Advisor ([cusp.ai](https://www.cusp.ai/), live) | C | Founder and director of the open Materials Project ([Berkeley](https://mse.berkeley.edu/people_new/persson/) (snippet), [LBNL Q&A](https://newscenter.lbl.gov/2020/05/08/materials-project-qa-persson/) (snippet)). | Not applicable (advisor) |
| Yann LeCun | Advisor ([cusp.ai](https://www.cusp.ai/), live) | C | Long-running public advocate for open-source AI ([TechCrunch 2023](https://techcrunch.com/2023/11/01/metas-yann-lecun-joins-70-others-in-calling-for-more-openness-in-ai-development) (snippet)). He left Meta and launched AMI Labs ([MIT Tech Review 2026-01](https://www.technologyreview.com/2026/01/22/1131661/yann-lecuns-new-venture-ami-labs/amp/) (snippet)). | Not applicable (advisor) |

- **Checked, not included:**
  - **Felix Hanke (VP Scientific Engineering):** a named kUPS author, but no open record from before CuspAI was found. His Nov 2025 DFT-interoperability preprint ([2511.11524](https://arxiv.org/abs/2511.11524)) lists him at Dassault Systèmes.
  - **Will Kay (VP Product and Data):** no open record found under his name.
  - **Geoffrey Hinton, Susumu Kitagawa, Verity Harding, Martin van den Brink, John Browne, John Giannandrea, Abhi Talwalkar (advisors):** no authored open-science record in this sense, and none was looked for further.
- **Leads not verified:**
  - **Pim de Haan:** kUPS author and sole committer of widom (21 commits), and his GitHub profile says CuspAI. His earlier open record was not verified: he is not among the top contributors of the GATr repository.
  - **Michał Krompiec (VP Scientific Discovery on the site):** a `michalkrompiec` account has 2 tojax commits, but it shows no name.
  - **Berend Smit, Susana Garcia:** only a secondary source names them, and neither is on the live leadership or advisor lists.
  - **Alexander G. de G. Matthews (GPflow):** has 2 kUPS commits, but no CuspAI affiliation is shown.
- **Notes:**
  - CuspAI's openness is in tooling (simulation and JAX infrastructure). No weights it trained and no data were found. The platform itself is not released.

### Deep Principle (`deep-principle`) · [profile](companies/deep-principle.md)
**Company-level open output:** The GitHub org [deepprinciple](https://github.com/deepprinciple) was created 2024-05-16. It holds React-OT, ReactBench, HORM and llmeo. Most of the code is under CC BY-NC-SA 4.0, a non-commercial licence that does not meet the OSI open-source definition. The Hugging Face weights carry the same licence ([yhong55/HORM](https://huggingface.co/yhong55/HORM)) and sit on a staff member's personal account; I did not check for a company HF org. The data on Zenodo is CC BY 4.0 ([13131875](https://zenodo.org/records/13131875), [14328055](https://zenodo.org/records/14328055)). The React-OT README calls it "part of the open-source work at Deep Principle", but the [company site](https://www.deepprinciple.com/about.html) says nothing about openness.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Chenru Duan (段辰儒) | Founder & CTO ([about](https://www.deepprinciple.com/about.html)); Deep Principle Inc. on HORM ([Sci Data 2025](https://doi.org/10.1038/s41597-025-06350-5), OA); [GitHub bio](https://github.com/chenruduan) | A | Fourth-largest contributor to the Kulik group's [molSimplify](https://github.com/hjkgrp/molSimplify) (312 commits). First author of OA-ReactDiff ([Nat Comput Sci 2023](https://doi.org/10.1038/s43588-023-00563-7), MIT (OA)) and sole committer to its code ([MIT licence](https://github.com/chenruduan/OAReactDiff)) | First author of React-OT ([Nat Mach Intell 2025](https://doi.org/10.1038/s42256-025-01010-0)); its [repo](https://github.com/deepprinciple/React-OT) is in the company org (code CC BY-NC-SA, data and model on Zenodo CC BY). Co-author of HORM (Hessian database; code and weights CC BY-NC-SA). Last author of ReactBench ([Adv Sci 2025](https://doi.org/10.1002/advs.202506240)) and llmeo ([JACS 2025](https://doi.org/10.1021/jacs.5c02097)), and a named creator of the llmeo Zenodo data (CC BY) |
| Haojun Jia (贾皓钧) | Founder & CEO ([about](https://www.deepprinciple.com/about.html)); Deep Principle Inc. on HORM and llmeo (OA) | A | Co-author with Kulik at MIT of OA-ReactDiff (2023; code MIT) and React-OT (2025) (OA) | Co-author of HORM (Sci Data 2025), ReactBench (2025) and llmeo (JACS 2025), and a named creator of the llmeo [Zenodo dataset](https://zenodo.org/records/14328055) (CC BY 4.0). Not a committer on the org repos I checked |
| Qiyuan Zhao (赵祺源) | Researcher. Deep Principle Inc. (with a deepprinciple.com address) on HORM; Deep Principle on llmeo (OA) | A | First author of the RGD1 open reaction database ([Sci Data 2023](https://doi.org/10.1038/s41597-023-02043-z), Purdue (OA)) | First author of ReactBench; commits to React-OT ([QiyuanZhaoDP](https://github.com/QiyuanZhaoDP), 9 commits); co-author of HORM and llmeo |

- **Checked, not included:**
  - **Zhang Luyang (COO):** not on any open-release author list.
  - **Taoyong Cui, Yunhong Han, Jieyu Lü, Zhangde Song:** company co-authors of HORM and llmeo, and committers or Hugging Face uploaders. I did not check whether they have an open-science record of their own.
- **Leads not verified:**
  - **Duan's other affiliation:** React-OT and llmeo (2025) list him at Shanghai Jiao Tong University, while HORM (2025-12) lists Deep Principle. He may hold both posts; I did not resolve this.
  - **The Mira AI-scientist platform:** the React-OT README links it, but I did not check whether it is open.
- **Notes:**
  - "Open source" here usually means code under a non-commercial licence. Industrial users cannot use the React-OT, HORM or ReactBench code commercially. Only the data deposits are fully open.
  - Both founders' openness predates the company (OA-ReactDiff, molSimplify) and has carried on through it.

### DP Technology (`dp-technology`) · [profile](companies/dp-technology.md)
**Company-level open output:** Large and still active. DP's own org [dptech-corp](https://github.com/dptech-corp) (Uni-Dock Apache-2.0, Uni-Core MIT, Uni-3DAR MIT, Uni-pKa, Uni-GBSA, Uni-Fold, pushes into 2026-12). The community org [deepmodeling](https://github.com/deepmodeling) is staffed by DP people and hosts deepmd-kit (LGPL-3.0), Uni-Mol (MIT), [Uni-Lab-OS](https://github.com/deepmodeling/Uni-Lab-OS) (GPL-3.0, created 2025-04-17, 190 stars, active 2026-12), LAMBench (MIT) and openlam (LGPL-2.1). [HF dptech](https://huggingface.co/dptech) hosts Uni-Mol-Models, Uni-Mol2 (MIT) and Uni-3DAR (GH/HF API). Proprietary: the Bohrium "Science-as-a-Service" family (Bohrium, Bohrium Uni-Lab, SciMaster), per [dp.tech/en/about](https://www.dp.tech/en/about).

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Zhang Linfeng (张林峰) | Founder and CSO (2018-11; [dp.tech about](https://www.dp.tech/en/about)) | A | Co-author of DeePMD-kit, the code DeepModeling grew from ([CPC 2018](https://doi.org/10.1016/j.cpc.2018.03.016), Wang, Zhang, Han, E (OA); [repo](https://github.com/deepmodeling/deepmd-kit), LGPL-3.0) | Named project lead, with Han Wang, of the [OpenLAM initiative](https://blogs.deepmodeling.com/openlam/). Its 2023-12-01 launch post says "open-source and openness will play an increasingly important role". Last author of [UniLabOS](https://arxiv.org/abs/2512.21766) (2025-12, DP Technology (OA); code GPL-3.0). Co-author with a DP affiliation of [DPA-3](https://doi.org/10.1038/s41524-026-02146-2) (npj 2026), [LAMBench](https://doi.org/10.1038/s41524-025-01929-3) (npj 2026; code MIT), [The OpenLAM Challenges](https://arxiv.org/abs/2501.16358) (2025), [Uni-Mol2](https://arxiv.org/abs/2406.14969) (2024; [weights MIT](https://huggingface.co/dptech/Uni-Mol2)) and [Uni-3DAR](https://arxiv.org/abs/2503.16278) (2025) |
| Guolin Ke | Researcher, not leadership. DP Technology on [Uni-Mol2](https://arxiv.org/abs/2406.14969) (2024, OA); public member of the dptech-corp GitHub org (GH) | A (visible to mid-2025) | First author of LightGBM ([NeurIPS 2017](https://proceedings.neurips.cc/paper_files/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html), Microsoft (OA)); [GitHub bio](https://github.com/guolinke) "Creator of LightGBM" | Largest committer to [Uni-Mol](https://github.com/deepmodeling/Uni-Mol) (MIT, 41 commits, last 2023-07). Last author of Uni-Mol2 (weights MIT) and Uni-3DAR, where he made 17 of the repo's 19 commits in 2025 ([code MIT](https://github.com/dptech-corp/Uni-3DAR)). 12 commits to [Uni-Core](https://github.com/dptech-corp/Uni-Core) (MIT) in 2025, the last in 2025-05 (GH) |
| Chun Cai | Researcher. AISI + DP Technology on [DPA-3](https://doi.org/10.1038/s41524-026-02146-2) (2026) and DPA-2 (OA); public member of the dptech-corp and deepmodeling orgs (GH) | A | Record is DeepModeling-era only | Second author of [LAMBench](https://doi.org/10.1038/s41524-025-01929-3) and its second-largest committer ([repo](https://github.com/deepmodeling/LAMBench), MIT, 289 commits); co-author of DPA-2 and DPA-3 |
| Xinzijian Liu | Researcher. AISI + DP Technology on [DPA-2](https://doi.org/10.1038/s41524-024-01493-2) (2024, OA); company "DP Technology" on his [GitHub profile](https://github.com/zjgemi) | A | Record is DeepModeling-era only | Largest committer to [openlam](https://github.com/deepmodeling/openlam) (LGPL-2.1, 26 commits); second author of [The OpenLAM Challenges](https://arxiv.org/abs/2501.16358) (2025) |
| Weinan E (鄂维南) | Chief Scientific Adviser ([dp.tech about](https://www.dp.tech/en/about)) | C | Co-author of DeePMD-kit ([CPC 2018](https://doi.org/10.1016/j.cpc.2018.03.016)) | Co-author, under Peking University, of LAMBench (2026), Uni-Mol2 (2024) and Uni-3DAR (2025) (OA, arXiv) |

- **Checked, not included:**
  - **Sun Weijie (Founder and CEO):** business and VC background. Not an author of any open release I checked: UniLabOS, DPA-3, LAMBench, OpenLAM Challenges, Uni-Mol2 or Uni-3DAR.
  - **Han Wang:** this lead is rejected; he does not work at DP. He leads DeePMD-kit and co-leads OpenLAM, but he is listed under Peking University + IAPCM on DPA-3 and LAMBench (2026, OA), and his GitHub handle is `wanghan-iapcm`.
  - **Jinzhe Zeng:** this lead is rejected; he does not work at DP. He is deepmd-kit's largest committer (1406 commits), but he is listed under Rutgers on DPA-2 and under USTC on DPA-3. His [GitHub profile](https://github.com/njzjz) says assistant professor at USTC.
  - **Anyang Peng:** lead developer of LAMBench (754 commits), but listed only under AISI on LAMBench and DPA-3.
  - **Wang Xiaoxu (VP, intelligent R&D):** not on any author list I checked.
- **Leads not verified:**
  - **"Zhang Linfeng co-founded DeepModeling":** the [DeepModeling Manifesto](https://blogs.deepmodeling.com/manifesto/) (2021-06-10) credits only unnamed "early developers of the deepmd-kit project". His DeePMD-kit authorship is verified; the founder role is not.
  - **Junhan Chang:** second author of UniLabOS, but listed under Peking University (OA). His DP role, "Senior Researcher @ DP Technology", appears only in his own [GitHub bio](https://github.com/TablewareBox).
  - **DPA-2/DPA-3 weights:** the code is in deepmd-kit (LGPL-3.0). I did not check where the weights are hosted or under what licence.
  - **Guolin Ke after mid-2025:** OpenAlex's "last known" institutions (Peking University, CMU) may come from a merged profile.
- **Notes:**
  - DP's open work is co-branded with AISI (the Beijing AI for Science Institute) and with PKU/IAPCM, and many authors list both AISI and DP. That makes it hard to say what is "DP's" open output.
  - Uni-Lab-OS is open (GPL-3.0), but "Bohrium Uni-Lab" sits in the same commercial product list and the Uni-Lab-OS docs are hosted on bohrium.com. The English about page never says "open source", though DP news headlines tie it to Uni-Dock and OpenLAM.

### Dunia Innovations (`dunia-innovations`) · [profile](companies/dunia-innovations.md)
**Company-level open output:** None found. Checks:
- GitHub org search for "dunia" found no Dunia Innovations org.
- The Hugging Face orgs `dunia`, `dunia-ai` and `duniaai` all return 404.
- The only Zenodo records with a "Dunia" affiliation belong to unrelated organisations.
- OpenAlex has 3 Dunia-affiliated works.

The [home page](https://dunia.ai/) frames lab data as an asset ("building the foundation for obtaining the world's largest materials dataset for AI training"). Its "Awards & Publications" section is empty.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Alexander J. S. Hammer | Co-founder & CEO (2022-06; Handelsregister via the company profile) | B | Cronin-group alumnus. Co-creator of the [code and data for the ChemPU literature-database paper](https://doi.org/10.5281/zenodo.6534009) (2022) and co-author of [Chemputation and the Standardization of Chemical Informatics](https://doi.org/10.1021/jacsau.1c00303) (2021). | Since founding Dunia, his only Dunia-affiliated output is a co-founder perspective, [Matter 2022](https://doi.org/10.1016/j.matt.2022.11.018) (bronze OA, no code or data; its text was not read for advocacy). Nothing open has been released under Dunia's name. |
| Pierre-Adrien Payard | Researcher; Dunia affiliation alongside CNRS/Lyon in [JACS 2025](https://doi.org/10.1021/jacs.5c01968) and [Org. Chem. Front. 2026](https://doi.org/10.1039/d5qo01424g); title not public | A (weak) | Open computational datasets on Zenodo ([2023](https://doi.org/10.5281/zenodo.8188762), [2025](https://doi.org/10.5281/zenodo.15527499)) | The CP2K data for the JACS 2025 paper, which lists Dunia, is open on [Zenodo](https://zenodo.org/records/14639627) (CC-BY-SA-4.0, a supplement to that paper). But the deposit lists Lyon, and the work is academic, not a Dunia release. |

- **Checked, not included:**
  - Marcus Tze-Kiat Ng (co-founder & CTO): Cronin-group and earlier electrocatalysis papers. OpenAlex shows only routine crystal-structure deposits and no open code or data.
  - Ahmed S. M. Ismail (co-founder & COO): X-ray spectroscopy papers, with no open code or data found.
- **Leads not verified:**
  - Carlos Haertel (chairman) was not checked.
  - Whether Hammer's and Ng's Glasgow papers from 2023-24 (written after Dunia was founded, with no Dunia affiliation) released code was not checked.
- **Notes:**
  - A Deep Science Ventures profile ([link](https://www.deepscienceventures.com/articles/deeptech-from-scratch-2-dunia), snippet) describes a planned million-material dataset to underpin Dunia's AI. Nothing says it will be public.

### Emerald Cloud Lab (`emerald-cloud-lab`) · [profile](companies/emerald-cloud-lab.md)
**Company-level open output:** ECL announced on 2023-08-22 that its proprietary Symbolic Lab Language (SLL) "will now be open source for research use", to "support the mission of open science" ([trade report](https://outsourcing-pharma.com/Article/2023/08/25/emerald-cloud-lab-makes-symbolic-lab-language-open-source), snippet; the page now returns 410). The code is public at [emeraldsci/SymbolicLabLanguage](https://github.com/emeraldsci/SymbolicLabLanguage) under GPL-3.0 (created 2024-03-08, updates into 2025-11; GitHub API). Running it needs Mathematica, and any lab or database action needs an ECL login (README). The lab itself stays a paid service.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Brian Frezza | Co-founder, co-CEO (2010; Form D, cited in the company profile) | **A (weak; record is only from his time at ECL)** | No open-science record from before ECL was found | Quoted as the voice of the SLL open-sourcing: "making SLL open source will make it easier for the scientific community to adopt highly automated cloud labs" (snippet, link above). Co-author with ECL colleagues of [ML anomaly detection of automated HPLC in the cloud lab (Digital Discovery 2025, gold OA)](https://doi.org/10.1039/d5dd00253b); its data and code statement was not verified (the RSC page returned 403) |
| Erika Alden DeBenedictis | AI Scientific Advisory Board (2023-04; [press release](https://itdigest.com/artificial-intelligence/emerald-cloud-lab-establishes-ai-scientific-advisory-board/), cited in the company profile) | **C** | Founder of Align to Innovate, whose Open Datasets Initiative publishes datasets, protocols and pipelines ([Align datasets page](https://bullfrog-cat-skny.squarespace.com/datasets-in-detail), snippet; the page now returns 404). Co-author of a [2025 FAS piece on open life-science datasets](https://fas.org/publication/collaborative-datasets-life-sciences/) (snippet) | Align's site lists Emerald Cloud Lab among its automation partners (snippet, same page). This is the strongest tie between openness and ECL among the advisors, but it is unverified |
| Gabe Gomes | AI Scientific Advisory Board (2023-04; cited in the company profile) | **C** | His CMU group org [gomesgroup](https://github.com/gomesgroup) has open repos, e.g. `simg` (CC-BY-4.0), `iron-mind-public` (MIT, 2026-10) and `PRISM` (MIT, 2026-11) | Coscientist ([Nature 2023](https://doi.org/10.1038/s41586-023-06792-0)), co-authored with Ben Kline, whose affiliation is ECL (OpenAlex). Its [repo](https://github.com/gomesgroup/coscientist) holds supporting data and a "simple implementation" under Apache 2.0 *with Commons Clause*, which makes it source-available, not fully open |
| Andrew Trister | AI Scientific Advisory Board (2023-04; cited in the company profile) | **C** | Senior author of the open [mPower Parkinson's dataset (Sci. Data 2016)](https://doi.org/10.1038/sdata.2016.11), from his time at Sage Bionetworks (Crossref author list) | Nothing tied to ECL found |

- **Checked, not included:**
  - **D.J. Kleinbaum** (co-CEO): no open-science record found beyond co-authoring with Frezza a 2026 SLL book that calls SLL open source ([Wolfram Library](https://library.wolfram.com/infocenter/Books/9930/), snippet).
  - **Stephen Wolfram and Christopher Wolfram:** their work is the proprietary Wolfram Language. Not assessed further.
  - **Armaghan Naik:** not assessed (budget).
- **Leads not verified:**
  - **Ben Kline** (ECL; affiliation in the Coscientist and Digital Discovery 2025 papers per OpenAlex): his only open-ish output is the Coscientist repo, which is under Commons Clause.
  - The partnership between DeBenedictis's Align and ECL (snippet only).
  - Open access for CMU Cloud Lab users was not checked.
- **Notes:**
  - ECL is the only company in this group that made an explicit public commitment to openness at company level (2023), and it followed through with a GPL-3.0 release. In practice SLL is useful only alongside Mathematica and ECL's paid lab.

### Entalpic (`entalpic`) · [profile](companies/entalpic.md)
**Company-level open output:** Entalpic co-leads [LeMaterial](https://huggingface.co/blog/lematerial) with Hugging Face. The launch post (2024-12-10) calls it "an open-source collaborative project led by Entalpic and Hugging Face".
- **Datasets on [HF LeMaterial](https://huggingface.co/LeMaterial):**
  - LeMat-Bulk (CC-BY-4.0, 2024-12)
  - LeMat-Traj (2025)
  - LeMat-Synth (2025–26)
  - LeMat-Rho (CC-BY-4.0)
  - Atompack (2026-11-20)
- **Code on [GitHub LeMaterial](https://github.com/LeMaterial):** all Apache-2.0, with pushes up to 2026-11-27.
  - lemat-genbench
  - lematerial-fetcher
  - lematerial-hasher
  - atompack
  - lematerial-llm-synthesis
- **Also:** LeMat-Ads and LeMat-Cat datasets on [HF Entalpic](https://huggingface.co/Entalpic) (2025-09; no licence in their metadata).
- **The company site** ([entalpic.ai](https://entalpic.ai/)) does not mention any of this in its served HTML.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Victor Schmidt | Co-founder, CTO (2024-05; [Cathay](https://www.cathaycapital.com/behind-the-term-sheet-entalpics-8-5m-seed/); GitHub [profile](https://github.com/vict0rsch) says "@Entalpic") | A | [CodeCarbon](https://github.com/mlco2/codecarbon): #2 contributor, 240 commits. Mila [gflownet](https://github.com/alexhernandezgarcia/gflownet): 357 commits. [FAENet](https://github.com/vict0rsch/faenet): top committer. | Co-author of [LeMat-Traj](https://arxiv.org/abs/2508.20875) (2025). Commits to lemat-genbench (16), lematerial-hasher (17) and atompack (2). |
| Alexandre Duval | Co-founder, CSO (2024-05; [Mila](https://mila.quebec/en/news/entalpic-a-startup-leveraging-generative-ai-to-reduce-co2-emissions)). An entalpic.ai e-mail is on [2512.04562](https://arxiv.org/abs/2512.04562). | A | FAENet (ICML 2023) co-author, with 6 commits to [faenet](https://github.com/vict0rsch/faenet). | Last author of [LeMat-Bulk](https://arxiv.org/abs/2511.05178), [LeMat-Traj](https://arxiv.org/abs/2508.20875) and [LeMat-GenBench](https://arxiv.org/abs/2512.04562); co-author of [LeMat-Synth](https://arxiv.org/abs/2510.26824). Named in the LeMaterial [launch post](https://huggingface.co/blog/lematerial). |
| Ali Ramlaoui | Researcher; GitHub [profile](https://github.com/Ramlaoui) says "Entalpic" | A (record built at Entalpic) | Only LeMaterial work, see the next column. | First author of LeMat-Traj; co-author of LeMat-Bulk and GenBench. Top maintainer of [lematerial-fetcher](https://github.com/LeMaterial/lematerial-fetcher) (35 commits) and atompack (24). |
| Mathieu Galtier | Co-founder, CEO (2024-05; [Cathay](https://www.cathaycapital.com/behind-the-term-sheet-entalpics-8-5m-seed/)) | B | First author of [Substra](https://arxiv.org/abs/1910.11567) (2019), Owkin's open federated-learning framework. | Nothing open under his name. He is not an author on any LeMat paper or on the launch post, and has no LeMaterial commits. |

- **Checked, not included:** These people's open record is LeMaterial itself.
  - **Martin Siron:** LeMat-Bulk first author and top hasher committer. His employer is unconfirmed: the launch post lists him among the Entalpic and LeMaterial contributors, and his GitHub shows no company.
  - **Inel Djafar:** GitHub says Entalpic.
  - **Samuel Gleason:** GitHub says Entalpic; 130 GenBench commits.
  - **Siddharth Betala:** entalpic.ai e-mail on GenBench; 186 LeMaterial commits.
- **Leads not verified:**
  - Duval's Crystal-GFN contribution: he is not in gflownet's top contributors.
- **Notes:**
  - Thomas Wolf and Leandro von Werra are Hugging Face co-leads of LeMaterial, not Entalpic staff.
  - `Entalpic/siesta` (MIT) is an internal terminal assistant, not science.

### Intrepid Labs (`intrepid-labs`) · [profile](companies/intrepid-labs.md)
**Company-level open output:** One open release so far, in October 2026: the pellet-optimisation campaign. Its data is CC-BY-4.0 on Zenodo ([dataset](https://zenodo.org/records/23668271), [photos](https://zenodo.org/records/23651222)) and its code is MIT on [github.com/intrepid-pbannigan/xtend-pellet-reproducibility](https://github.com/intrepid-pbannigan/xtend-pellet-reproducibility), with a companion [chemRxiv preprint](https://doi.org/10.26434/chemrxiv.15011645/v1). All five authors list Intrepid Labs: Bannigan, Hickman, Allen, Craig and Saputra. The release leaves out the core. The README says "The ANDROMEDA experiment-planning software is not included", and the 2026 Corbion case study calls it "Intrepid Labs' proprietary AI algorithm (ANDROMEDA 1)" ([arXiv 2610.08368](https://arxiv.org/abs/2610.08368)). Neither that paper's PDF nor the HTML of the Andromeda 2 paper has a data or code availability statement; Andromeda 2 works from "structured in-house experimental evidence" ([arXiv 2609.19099](https://arxiv.org/abs/2609.19099)). The other public accounts hold nothing original. The [intrepidlabsai](https://github.com/intrepidlabsai) GitHub org has two forks (PyLabRobot and an Opentrons wrapper), and no upstream PyLabRobot PR mentions Intrepid. The [Hugging Face org](https://huggingface.co/intrepid-labs) has 0 models, datasets and spaces.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Pauric Bannigan | Co-founder, CSO (2023; [AC news](https://acceleration.utoronto.ca/news/intrepid-build-better-medicines-fast) (snippet), Radical Ventures, via the company profile) | A | Released the code for the long-acting-injectables ML paper ([Zenodo software 7309141](https://doi.org/10.5281/zenodo.7309141), creators Bannigan, Bao and Hickman; [paper record 7309021](https://doi.org/10.5281/zenodo.7309021)) | Co-corresponding author and owner of the 2026 open release (MIT code, CC-BY data). It sits on his GitHub account, whose profile says "Intrepid Labs Inc" ([intrepid-pbannigan](https://github.com/intrepid-pbannigan)), where he also forked Atlas and Chimera in 2026-08. The Zenodo records give him an older academic affiliation that matches his ORCID; the preprint lists him at Intrepid, so this is not a departure. |
| Riley J. Hickman | Co-founder, R&D Director (2023; Radical Ventures, via the company profile, AC news (snippet)) | A | Lead developer of MIT-licensed [Olympus](https://github.com/the-matter-lab/olympus) (124 commits, top contributor) and [Atlas](https://github.com/the-matter-lab/atlas) (117 commits, top contributor). Co-creator of the LAI code (7309141) and of the organic-laser-emitter code and data ([8357375](https://doi.org/10.5281/zenodo.8357375), [10909257](https://doi.org/10.5281/zenodo.10909257)). | Co-corresponding author of the 2026 release; on [Zenodo](https://zenodo.org/records/23651222) he is a creator listed with "Intrepid labs". His upstream open-source work stopped early, though: his last commits were Atlas in 2023-10 and Olympus in 2023-08 (GitHub commits API), and his GitHub bio still reads "PhD student @ U of T". |
| Christine Allen | Co-founder, CEO (2023; company profile) | A (modest record) | Senior author of the LAI ML paper with open code and data ([7309021](https://doi.org/10.5281/zenodo.7309021)). Lists the Acceleration Consortium (AC) affiliation on the [2024 perspective](https://doi.org/10.1002/adhm.202401312). | Creator, listed with Intrepid Labs, on both 2026 CC-BY datasets. She is also senior author of the Corbion study built on the proprietary ANDROMEDA 1, which has no availability statement. |
| Gary Tom | Researcher (Intrepid affiliation in the author list of the [2026-10 Corbion–Intrepid PDF](https://arxiv.org/abs/2610.08368); an `intrepid-gtom` account, likely his, is a member of the [HF org](https://huggingface.co/intrepid-labs)) | B | Atlas contributor as [gkwt](https://github.com/gkwt) (24 commits); author of the MIT [rank-bo](https://github.com/gkwt/rank-bo) repo | Nothing open through Intrepid. His one Intrepid paper uses the proprietary algorithm, and the HF org is empty. His GitHub profile names a different employer, possibly out of date. |
| Alán Aspuru-Guzik | Co-founder (2023; [AC news](https://acceleration.utoronto.ca/news/intrepid-build-better-medicines-fast) (snippet)) | B (for Intrepid) | Director of the Acceleration Consortium ([U of T Magazine](https://magazine.utoronto.ca/campus/the-lab-that-almost-runs-itself/) (snippet)). His group's [the-matter-lab](https://github.com/the-matter-lab) org has 98 public repos, including Olympus and Atlas. Quoted backing an "open innovation approach" for SDL software ([AC news](https://acceleration.utoronto.ca/news/acceleration-consortium-matter-lab-and-vector-institute-collaborate-on-software-to-power-self-driving-labs) (snippet)). | Not an author of Intrepid's open release. On Intrepid's own 2024 perspective he lists only U of T and the AC, not Intrepid (OpenAlex raw affiliations). His open work continues at U of T, not through Intrepid. |

- **Checked, not included:** Michael Craig and Nico Saputra are Intrepid staff and co-creators of the 2026 release; their earlier records were not checked. Siddarth Chandrasekaran is listed at Intrepid on the Corbion paper; his record was not checked.
- **Leads not verified:** Whether the 2024 perspective argues for open data (content not read).
- **Notes:**
  - Intrepid is the AC's first spin-out ([AC news](https://acceleration.utoronto.ca/news/intrepid-build-better-medicines-fast), snippet).
  - Its pattern is open experiment-level data and code with a proprietary core optimiser (ANDROMEDA 1 and 2).

### Kebotix (`kebotix`) · [profile](companies/kebotix.md)
**Company-level open output:** none found. Checked: the [Kebotix GitHub org](https://github.com/Kebotix) has 0 public repos (GitHub API). [OpenAlex](https://api.openalex.org/works?filter=institutions.id:I4210123304,publication_year:2022-2026) lists 7 Kebotix-affiliated works from 2022-2026, all co-authored by Semion Saikin. They are photophysics papers, mostly closed access. I checked only titles and OA status, and found no released code or data.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Alán Aspuru-Guzik | Co-founder, then director and executive officer. Gone from the Form D by 2024-07 ([Form D 2024](https://www.sec.gov/Archives/edgar/data/1749021/000174902124000001/primary_doc.xml), cited in the company profile) | **D** | [selfies](https://github.com/the-matter-lab/selfies) (Apache-2.0, pushed 2025-05, GitHub API). [Phoenics](https://doi.org/10.1021/acscentsci.8b00307) and [ChemOS](https://doi.org/10.1371/journal.pone.0229862), both from his academic group | None through Kebotix. His open-science work is academic (Harvard, then Toronto) |
| Christoph Kreisbeck | Co-founder and Chief Product Officer ([AIChE bio](https://aiche.org/community/bio/christoph-kreisbeck), snippet). Kebotix tenure 2018-11 to 2022-12, then CEO of Aixelo ([TheOrg](https://theorg.com/org/aixelo-inc/org-chart/christoph-kreisbeck), snippet, a directory). Kebotix affiliation 2019-2021 in [OpenAlex](https://openalex.org/A5061856019) | **D** | Co-author of [Phoenics (2018)](https://doi.org/10.1021/acscentsci.8b00307) and of ChemOS ([Sci. Robot. 2018](https://doi.org/10.1126/scirobotics.aat5559); [PLOS One 2020](https://doi.org/10.1371/journal.pone.0229862)), with Harvard affiliation | Nothing open through Kebotix. Left by 2023 (snippet) |

- **Checked, not included:**
  - **Semion Saikin** (executive officer, per the Form D in the company profile): the only person publishing under Kebotix in 2022-2026, but in mostly closed photophysics papers, e.g. the [2024 paper](https://doi.org/10.1039/d3tc04126c). The 2026 [Sci. Adv.](https://doi.org/10.1126/sciadv.aed0037) paper is gold OA. No open code or data found.
  - **Dennis Sheberla** (executive officer): no Kebotix-affiliated works after 2021 ([OpenAlex](https://openalex.org/A5085298831)) and no open code or data record found.
- **Leads not verified:** none outstanding. The Kreisbeck lead is confirmed: he co-authored Phoenics and ChemOS, and he has left Kebotix.
- **Notes:**
  - Both open-science figures linked to Kebotix (Aspuru-Guzik and Kreisbeck) have left. The current officers have no open record.

### Lila Sciences (`lila-sciences`) · [profile](companies/lila-sciences.md)
**Company-level open output:** small. A Hugging Face org, [LilaSciences](https://huggingface.co/LilaSciences) (8 members, 0 models), holds 2 datasets released 2026-10-19 with the "Creative Priming" paper ([arXiv 2611.11740](https://arxiv.org/abs/2611.11740)): [infinite-chats-scored](https://huggingface.co/datasets/LilaSciences/infinite-chats-scored) (ODC-BY / CC-BY-4.0) and [novelty-bench-llm-judge](https://huggingface.co/datasets/LilaSciences/novelty-bench-llm-judge) (MIT). I found no Lila GitHub org; the `lila-ai` org belongs to an unrelated Brazilian firm (lilainsights.com.br). Lila does let staff publish: an [OpenAlex query](https://api.openalex.org/works?filter=raw_affiliation_strings.search:%22Lila%20Sciences%22,from_publication_date:2025-01-01) finds 43 works since 2025 with a Lila affiliation.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Kenneth O. Stanley | SVP, Open-endedness (on the team page since launch in 2025-03 and still on [the 2026-09-24 page](https://web.archive.org/web/20260924090313/https://www.lila.ai/team)) | A | Senior author of POET ([arXiv 1901.01753](https://arxiv.org/abs/1901.01753)), whose code is Apache-2.0 ([uber-research/poet](https://github.com/uber-research/poet)) | Senior author of Creative Priming (Lila affiliation, Nov 2026), whose two datasets are on Lila's own Hugging Face org (above). These are the only Lila-org releases found. The field is AI open-endedness, not materials. |
| Rafael Gómez-Bombarelli | CSO, Materials, later CSO, Physical Sciences (since 2025-03; team page) | A | His MIT group's org ([learningmatter-mit](https://github.com/learningmatter-mit), "Rafael Gomez-Bombarelli Group @ MIT") publishes the MIT-licensed [NeuralForceField](https://github.com/learningmatter-mit/NeuralForceField) (since 2020, last updated 2026-07) | Senior author of "Atomistic Language Models" ([arXiv 2606.21395](https://arxiv.org/abs/2606.21395), Lila affiliation per OpenAlex), with Apache-2.0 code at [learningmatter-mit/alm](https://github.com/learningmatter-mit/alm) (created 2026-06-23). The code came out through his MIT group, not through Lila. |
| John M. Gregoire | SVP Materials Science, later Chief Autonomous Science Officer (since 2025-03; team page) | A | Co-creator of Caltech MEAD high-throughput datasets under CC-BY-SA-4.0 (e.g. [10.25989/zzwj-8367](https://doi.org/10.25989/zzwj-8367); creators Soedarmadji and Gregoire) | Lila-affiliated co-author of two Cornell-led papers that release code and data: [DeepSciReasoner](https://arxiv.org/abs/2610.34021) (ICML 2026) and [DeepDOSReasoner](https://arxiv.org/abs/2611.29132), which releases predicted eDOS for 91,405 and phDOS for 127,768 Materials Project entries. Lila's own high-throughput catalyst paper ([arXiv 2609.30133](https://arxiv.org/abs/2609.30133), 22 authors including him and Gómez-Bombarelli) has no code or data statement in its abstract. I did not check its full text. |
| Santiago Miret | Researcher; title not public. His own papers carry the Lila affiliation (10 works, OpenAlex), as does his Zenodo creator entry. | A | First author of the [Open MatSci ML Toolkit](https://arxiv.org/abs/2210.17484) (Intel Labs), whose code is MIT-licensed and now archived ([IntelLabs/matsciml](https://github.com/IntelLabs/matsciml)) | Co-creator, listed as "Miret, Santiago, Lila Sciences", of the AutoREC dataset on Zenodo ([10.5281/zenodo.19987299](https://doi.org/10.5281/zenodo.19987299), Nov 2026 version), and co-author of the SurfKit dataset and models ([ChemRxiv](https://doi.org/10.26434/chemrxiv.15002790/v2)). I did not check the licences. |
| Joel Lehman | Researcher; Lila affiliation on 3 works (OpenAlex) | A | POET co-author (above) | Co-author of Creative Priming and its Lila datasets (above) |

- **Checked, not included:** Andrew Beam (CTO). His only Lila-affiliated item is a commentary ([Eur J Epidemiol 2026](https://doi.org/10.1007/s10654-026-01489-w)) with nothing released alongside it. I did not verify his writing on reproducibility.
- **Leads not verified:**
  - George Church: listed as Chief Scientist on the launch team page (Wayback 2025-03-10) but absent from the 2026-09-24 page, per this survey's data; he may have changed role rather than left. He has no Lila-affiliated works in OpenAlex, and I did not re-check his open-data record (Personal Genome Project) this session.
  - Tommaso Biancalani: two Lila-affiliated bioRxiv preprints (2026); I did not check them for code or data.
  - Milad Abolhasani and Julie Shah: not checked.
  - Alon Albalak: first author of Creative Priming (aalbalak@lila.ai) and a member of the Hugging Face org; prior record not checked.
- **Notes:** The company itself releases little: 2 datasets, both from the open-endedness team, and nothing from the materials or autonomous-lab side. The open code and data from the materials leaders come out through their academic groups or partners (MIT, Cornell), with Lila listed as an affiliation.

### Materials Nexus, now MatNex (`materials-nexus`) · [profile](companies/materials-nexus.md)
**Company-level open output:** Minimal.
- **Code:** The GitHub org [MaterialsNexus](https://github.com/MaterialsNexus), now named "MatNex", has one company repository: [crystal-sim](https://github.com/MaterialsNexus/crystal-sim). It is BSD-3-Clause, "Copyright (c) 2026 Materials Nexus", created 2026-11-23, with one unnamed committer. The rest is forks and a 2020 upload of a third party's grain-growth code.
- **Hugging Face:** no organisation.
- **Papers:** One open preprint, [2604.08143](https://arxiv.org/abs/2604.08143) (2026-04, magnetic MACE). At least seven of its authors are at Materials Nexus, and CEO Jonathan Bean is a corresponding author. Its code is in the first author's [MACE fork](https://github.com/CheukHinHoJerry/mace/tree/2fc7d9b305f012c5b1a59c5b92f2d132888b7d75), and no data release was found.
- **IP:** The site ([materialsnexus.com](https://www.materialsnexus.com/), now [matnex.ai](https://matnex.ai/)) says "MatNex designs and owns the material IP".

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Gábor Csányi | Scientific advisor (live [site](https://www.materialsnexus.com/), 2026-12-02) | C | [QUIP](https://github.com/libAtoms/QUIP): 171 commits, profile says Cambridge. MACE co-author. | The tie is active: co-corresponding author of the 2026-04 preprint with Materials Nexus co-authors, which used compute the company provided ([2604.08143](https://arxiv.org/abs/2604.08143)). |
| Eva Zurek | Scientific advisor (live [site](https://www.materialsnexus.com/)) | C | [XtalOpt](https://github.com/xtalopt/XtalOpt) (BSD-3); its README credits "Eva Zurek's group". | Not applicable (advisor) |

- **Checked, not included:**
  - **Jonathan Bean (CEO) and Robert Forrest (CTO):** arXiv searches found no open-science record from before the company. Their only open output is 2604.08143, whose code sits in an external fork.
- **Leads not verified:**
  - Mike Payne, Roy Chantrell, Kathy Christofidou, Gustavo Castelluccio: open records not checked.
  - The identity of the crystal-sim committer.
- **Notes:**
  - All six scientific advisors are still listed on the live site. Csányi's tie is a working research collaboration, not just a name on the site.

### Matlantis (`matlantis`) · [profile](companies/matlantis.md)
**Company-level open output:** The core model, PFP, is proprietary. The PFP paper states: "The code and trained parameters are not open-source, but PFP can be used to reproduce the results through software-as-a-service" ([Nat Commun 2022, code availability](https://europepmc.org/article/PMC/PMC9151783)). The open pieces are:
- the HME21 dataset ([figshare](https://doi.org/10.6084/m9.figshare.19658538), CC BY 4.0, 2022-04-28) and the TeaNet benchmark code in the same paper's supplement;
- the GitHub org [matlantis](https://github.com/matlantis): matlantis-contrib (user examples, Apache-2.0), atomistic-simulation-tutorial (CC BY 4.0) and matlantis-agent-skills (Apache-2.0, 2026-05);
- PFN's [torch-dftd](https://github.com/pfnet-research/torch-dftd) (MIT, still maintained 2024-2026).

The [company profile](https://matlantis.com/en/company/profile/) says nothing about openness.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Daisuke Okanohara | CEO (Representative) since founding in 2021-06 ([profile](https://matlantis.com/en/company/profile/)); also PFN co-founder and CEO ([GitHub bio](https://github.com/hillbig)) | B | Author of open-source libraries on [github.com/hillbig](https://github.com/hillbig): esaxx, redsvd, tx-trie, ux-trie and wat-array (moved over from Google Code), rsdic (Go, 2014) and binary_net (Chainer, 2016) | Nothing open under his name through Matlantis. He is not a contributor to or a public member of the matlantis org, and not a PFP author. PFN's open projects (Chainer, CuPy, Optuna) are company releases; I did not credit them to him |
| So Takamoto | Lead author of PFP (PFN; [Nat Commun 2022](https://doi.org/10.1038/s41467-022-30687-9), OA); public member of the [matlantis GitHub org](https://github.com/orgs/matlantis/people) (GH) | A (2022 only) | torch-dftd contributor (MIT, 20 commits, 2021-08 to 2021-09) | First author of the HME21 dataset (figshare, CC BY 4.0, 2022) and of the TeaNet benchmark code released with the PFP paper. Nothing newer found: no torch-dftd commits since 2021 and none in the matlantis org repos |
| Kohei Shinohara | PFN ([Spglib paper 2024](https://doi.org/10.1080/27660400.2024.2384822) (OA); [GitHub profile](https://github.com/lan496)); public member of the matlantis GitHub org (GH) | A (outside Matlantis) | Co-maintainer of [spglib](https://github.com/spglib/spglib) (BSD-3, 307 commits) and co-author of the 2024 Spglib paper | Created [moyo](https://github.com/spglib/moyo) (Apache-2.0, 2023-10, 1213 commits). At least 100 commits each to moyo and spglib since 2024, the latest in 2026-11. None are in the matlantis org (0 commits there) |
| Ju Li | Technical Advisor since 2024-08 ([profile](https://matlantis.com/en/company/profile/)) | C | Author of AtomEye, a free atomistic viewer. The official page is [mt.seas.upenn.edu](https://mt.seas.upenn.edu/Archive/Graphics/A/) (snippet; it redirects to li.mit.edu, which refused my connection). Forks credit him, e.g. [jameskermode/AtomEye](https://github.com/jameskermode/AtomEye), "Modified fork of Ju Li's atomistic configuration viewer" | Nothing open through Matlantis found |

- **Checked, not included:** the other public members of the matlantis org (Iori Kurata, a PFP co-author; Yuta Tsuboi, PFN; and a PFN account that has been torch-dftd's most active committer since 2024). I did not check whether they have an open-science record under their own names.
- **Leads not verified:**
  - **Kosuke Nakago:** PFP co-author (PFN, 2022) and second-largest committer to [chainer-chemistry](https://github.com/chainer/chainer-chemistry) (347 commits). He made 14 commits to matlantis-contrib (2022-07 to 2023-12) and 3 to the tutorial. However, matlantis-contrib takes contributions from users, and I found no source tying him to Matlantis itself or showing activity after 2023.
  - **PFP v8 and LightPFP (2025):** listed on the profile as product releases; no open component found.
- **Notes:**
  - Matlantis was founded in 2021-06 as Preferred Computational Chemistry (PFN 51%, ENEOS 49%; Mitsubishi joined in 2024). The open-science people tied to it are PFN employees, and their open work (spglib/moyo, torch-dftd, HME21) is branded PFN or community, not Matlantis.
  - Matlantis's own open output is teaching material (tutorials, examples, agent skills), not models or data. The only open dataset tied to PFP is HME21, from 2022.

### Mattiq (`mattiq`, formerly Stoicheia) · [profile](companies/mattiq.md)
**Company-level open output:** none found. Checked:
- OpenAlex raw-affiliation searches. "Mattiq" returns 2 works, both from 2023: a [CRADA abstract with NETL](https://doi.org/10.2172/2332996) and a closed [ECS abstract by Andrey Ivankin](https://doi.org/10.1149/ma2023-01362022mtgabs). "Stoicheia" returns 0.
- The GitHub org [stoicheia-ai](https://github.com/stoicheia-ai) ("Mattiq AI") has 0 public repos.
- A web search for open megalibrary data from Mattiq, Mirkin or Ivankin returned nothing relevant.

No people qualify.
- **Checked, not included:** Chad Mirkin, Andrey Ivankin, Ben Schlatka, Alex Mantis and Carolin Wahl. No open release tied to Mattiq was found. I did not assess their personal academic records.
- **Leads not verified:** none.

### Medra (`medra`) · [profile](companies/medra.md)
**Company-level open output:** none found.
- A GitHub org [medra-ai](https://github.com/medra-ai) exists, but it gives no name or website, so its link to Medra is unconfirmed. Its 17 repos are forks of robotics libraries (OMPL, TOPPRA, optik, the xArm SDK, Depth-Anything-3, i2rt) and small utilities, with no original scientific code, data or models.
- There is no Hugging Face org.
- A web search found no open release. Coverage describes a data-generation strategy and a contract-lab model ([GEN interview](https://www.genengnews.com/topics/artificial-intelligence/data-is-a-robotics-problem-medra-ceo-says-physical-ai-will-transform-biology/), snippet).

People: none found.

- **Checked, not included:** Michelle Lee (founder and CEO). Her open record is the MIT-licensed code for her Stanford vision-and-touch paper ([stanford-iprl-lab/multimodal_representation](https://github.com/stanford-iprl-lab/multimodal_representation), 7 commits as amichlee). Nothing open found since she founded Medra.
- **Leads not verified:** none.
- **Notes:** none.

### Mitra Chem (`mitra-chem`) · [profile](companies/mitra-chem.md)
**Company-level open output:** none found. Checked:
- The GitHub org [mitrachem](https://github.com/mitrachem) has one repo, `linear_actuator_python`, an Arduino actuator utility with no licence.
- OpenAlex raw-affiliation "Mitra Chem" returns only two closed ECS meeting abstracts by Gopal ([2025](https://doi.org/10.1149/ma2025-015637mtgabs), [2026](https://doi.org/10.1149/ma2026-015627mtgabs)).

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| William Chueh | Co-founder, director, chief scientific advisor (2021; [team page](https://www.mitrachem.com/team), cited in the company profile) | **B** | Co-author of [Severson et al., Nature Energy 2019](https://doi.org/10.1038/s41560-019-0356-8), the open cycle-life dataset (Crossref author list). [Attia et al. 2020 data and code repo](https://github.com/chueh-ermon/battery-fast-charging-optimization) (no licence; last push 2020-02) | Nothing open through Mitra Chem. I did not check his academic open output from 2024-26 |
| Chirranjeevi (Balaji) Gopal | CTO, co-founder (team page, cited in the company profile) | **B** | Co-author of [Principles of the Battery Data Genome (2022)](https://doi.org/10.1016/j.joule.2022.08.008), with his affiliation given as Toyota Research Institute (OpenAlex) | Only closed ECS abstracts under Mitra Chem (above). Nothing open found |

- **Checked, not included:** Vivas Kumar (CEO): no open code or data record found. OpenAlex shows no Mitra Chem works by him.
- **Leads not verified:** the claim that Chueh still publishes open data in 2024-26 was not checked.
- **Notes:**
  - Both people's open records come from Stanford and Toyota Research Institute, before Mitra Chem. Gopal is a new name that the leads missed (Battery Data Genome co-author).

### Orbital Materials, now Orbital Industries (`orbital-materials`) · [profile](companies/orbital-materials.md)
**Company-level open output:** The company still releases openly after the pivot.
- **Code and weights:** Apache-2.0 Orb, OrbMol and OrbMol-v2 code and weights at [orbital-materials/orb-models](https://github.com/orbital-materials/orb-models). The last push was 2026-11-09 and release v0.7.0 came out on 2026-05-26 ([releases](https://github.com/orbital-materials/orb-models/releases)). The weights are also on Hugging Face: [OrbMol](https://huggingface.co/Orbital-Materials/OrbMol) (Apache-2.0, 2025-08) and [orbmol-v2](https://huggingface.co/Orbital-Materials/orbmol-v2) (2026-05; its card says Apache-2.0).
- **Data:** [MofasaDB](https://huggingface.co/datasets/Orbital-Materials/MofasaDB), CC-BY-4.0, 2025-11.
- **Company statements:** The company blog has "Today we've open-sourced 'Orb'" (2024-09-02; [ai-research](https://www.orbitalindustries.com/ai-research)). The [OrbMol-v2 post](https://www.orbitalindustries.com/news/blog/introducing-orbmol-v2) (2026-06-02) says "The model and code are released as part of the open-source Orb family".
- **Not open:** The [homepage](https://www.orbitalindustries.com/) shows no open release of the CurieOS platform.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Jonathan Godwin | Co-founder, CEO (2022-09; [CH officers](https://find-and-update.company-information.service.gov.uk/company/14332843/officers), [Fortune 2026-05](https://fortune.com/2026/05/28/exclusive-orbital-industries-raises-50-million-series-b-funding-round-ai-to-discover-exotic-new-materials/)) | A | Co-first author of DeepMind's open-source [jraph](https://github.com/google-deepmind/jraph) GNN library (2020; its README citation lists "Jonathan Godwin* and Thomas Keck*"). | Co-author of [Orb](https://arxiv.org/abs/2410.22570) (2024) and [Orb-v3](https://arxiv.org/abs/2504.06231) (2025), both released Apache-2.0. Runs a company that kept open-sourcing after the pivot (OrbMol-v2, 2026). He has no commits to orb-models of his own. |
| Mark Neumann | ML researcher; his GitHub [profile](https://github.com/DeNeutoy) says "Orbital Materials" (undated). | A (current status unverified) | [AllenNLP](https://github.com/allenai/allennlp): #3 contributor, 309 commits. [scispaCy](https://github.com/allenai/scispacy): #2 contributor, 105 commits. | First author of [Orb](https://arxiv.org/abs/2410.22570) and last author of [Orb-v3](https://arxiv.org/abs/2504.06231). Published orb-models releases v0.3 to v0.5.4 (2024-09 to 2025-04). But he has no orb-models commit after 2025-04-30, he is not on the [About page](https://www.orbitalindustries.com/about), and a web search on 2026-12-02 for him with either company name turned up nothing about him. |
| Tim Duignan | Researcher. His Orbital Materials affiliation (with University of Queensland) and an Orbital e-mail domain are on [arXiv 2503.13789](https://arxiv.org/abs/2503.13789) (2025-03). | A | Open preprints, plus public MIT-licensed research code on [GitHub](https://github.com/timduignan) from 2023 and 2024 (exponential-fitter, Scalable-Electrolyte-Simulation). | Co-author of Orb-v3. Wrote the commit "Add OrbMol-v2 with learnable electrostatics (#162)" (2026-05-26) and a D3 fix (#171, 2026-07-09) ([commits](https://github.com/orbital-materials/orb-models/commits?author=timduignan)). Released Apache-2.0 code with his Orbital-affiliated papers ([CAII-Orb-d3-v2](https://github.com/timduignan/CAII-Orb-d3-v2), KcsA-SF_Orb-d3-v2). |
| Ben Rhodes | Researcher ([About page](https://www.orbitalindustries.com/about), live 2026-12-02) | A | MIT-licensed research code from before Orbital ([tre_code](https://github.com/benrhodes26/tre_code) 2020, enhanced_discrete_gradient_mcmc 2022), plus pyseer-plus 2023 (Apache-2.0). | First author of [Orb-v3](https://arxiv.org/abs/2504.06231). Release manager for orb-models up to v0.6.0 through v0.7.0 (2026-03 to 2026-05) ([releases](https://github.com/orbital-materials/orb-models/releases)). |

- **Checked, not included:**
  - **James Gin-Pollock (CTO):** co-author of both Orb papers, listed as "James Gin". No open-science record from before the company was found.
  - **Vaidotas Šimkus:** the most active maintainer in 2026, with 18 commits, the latest on 2026-09-26, and an Orb-v3 co-author. His earlier GitHub code carries no licence, and his profile still says University of Edinburgh.
  - **Steven Bennett:** Orb (2024) co-author. His last commit was 2024-09-26 and his [profile](https://github.com/stevenkbennett) now lists Imperial College London, so he has probably left. His earlier record is small MIT-licensed hackathon repos, not a main figure.
  - **Arthur Hussey:** Orb (2024) co-author with 10 commits, the last in 2025-02. No earlier record checked.
  - **Zhiyi Li, Hitarth Choubisa:** Orb (2024) co-authors, not checked.
- **Leads not verified:**
  - Whether Neumann is still employed there.
  - Sander Vandenhaute (Orb-v3 co-author): affiliation and record not checked.
  - Who wrote the Mofasa paper (hosted at mofux.ai).
  - Tim Duignan's "public posts on open models": no such posts were opened.
- **Notes:**
  - The 2026 open work is carried by three or four researchers (Duignan, Rhodes, Šimkus) plus outside contributors. No new paper by leadership was found after Orb-v3 (2025-04).

### Periodic Labs (`periodic-labs`) · [profile](companies/periodic-labs.md)
**Company-level open output:** none found. There is no GitHub org (the API returns 404 for periodiclabs, PeriodicLabs, periodic-labs and periodiclabsai) and no Hugging Face org (404). The [homepage](https://periodic.com/), the [news index](https://periodic.com/news) (4 posts, Sep 2025 to Sep 2026) and the [launch post](https://periodic.com/news/introducing-periodic-labs) say nothing about releasing code, models or data. The posts describe Periodic Neon as deployed in the company's own labs. The launch post calls lab data "high-quality data … that exists nowhere else". The homepage does announce an academic grant program ("support bold thinkers and pioneering research"; grants@periodic.com). That program funds research; it does not release anything.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Ekin Dogus Cubuk | Co-founder (launch 2025-09-30; [TechCrunch](https://techcrunch.com/2025/09/30/former-openai-and-deepmind-researchers-raise-whopping-300m-seed-to-automate-science)) | B | Corresponding author of GNoME ([Nature 2023, via OpenAlex](https://api.openalex.org/works/doi:10.1038/s41586-023-06735-9)). GNoME's code is Apache-2.0 and its database is CC BY-NC 4.0 (non-commercial) ([google-deepmind/materials_discovery](https://github.com/google-deepmind/materials_discovery)). | None found (checked GitHub, Hugging Face, periodic.com and the news posts). |
| Dzmitry Bahdanau | Team member; title and start date not public. His own GitHub profile gives his company as "Periodic Labs" ([rizar](https://github.com/rizar)). periodic.com names no staff, but its founding-team line credits "the neural attention mechanism". | B | Main contributor to Apache-2.0 [TapeAgents](https://github.com/ServiceNow/TapeAgents) (239 commits, 2024) and [PipelineRL](https://github.com/ServiceNow/PipelineRL) (174 commits, 2025) at ServiceNow, and to BSD-3 [BabyAI](https://github.com/mila-iqia/babyai) (185 commits). | None found. His only public repos since 2025 are forks (pplx-kernels, rllm) ([repos](https://github.com/rizar?tab=repositories)). |
| Matthew Horton | Former. His own GitHub bio reads: "Formerly Periodic Labs, Microsoft Research, Lawrence Berkeley National Laboratory." ([mkhorton](https://github.com/mkhorton)). Role and dates are not public. | D | MatterGen co-author ([MSR publication page](https://www.microsoft.com/en-us/research/publication/a-generative-model-for-inorganic-materials-design/), snippet). His profile links to materialsproject.org. | Nothing visible. Launch copy credits the founding team with "MatterGen", and [Felicis](https://felicis.com/blog/periodic-labs-investment) (snippet) adds "the Materials Project". Both fit him, but no source names him. |
| Chris Wolverton | Scientific Advisory Board ([periodic.com](https://periodic.com/)) | C | Senior author of the paper describing OQMD, an open DFT database ([JOM 2013](https://doi.org/10.1007/s11837-013-0755-4), author list checked via OpenAlex) | n/a (advisor) |

- **Checked, not included:**
  - Liam Fedus (co-founder): no open-science release or advocacy found. Only a light check.
  - Tian Xie (MatterGen lead): lead rejected. His GitHub profile says "Microsoft" and "Researcher at Microsoft Research" ([txie-93](https://github.com/txie-93)).
  - Sam Schoenholz (GNoME co-author, JAX MD): lead rejected. OpenAlex gives his last known institution as OpenAI, and no source puts him at Periodic.
  - Bertozzi, Kanatzidis, Kivelson, Shen (advisory board): open-science records not checked.
- **Leads not verified:** Alexandre Passos. Only Maginative calls him a founder (per the company profile). A search summary says TechCrunch lists him on the team, but the TechCrunch launch article I opened names only Fedus and Cubuk. OpenAlex gives his last known institution as Google, and his GitHub profile gives no company.
- **Notes:** Periodic is the clearest case of strong open records producing nothing open. Cubuk (GNoME), Bahdanau (open-source RL and agent frameworks) and an advisor (OQMD) all have real records, but the company has released no code, weights or data, has no public org on GitHub or Hugging Face, and treats lab data as the asset. The one known Materials Project figure, Horton, says he has left.

### Polymerize (`polymerize`) · [profile](companies/polymerize.md)
**Company-level open output:** None found. I checked:
- the [Polymerize GitHub org](https://github.com/Polymerize): only `.github` and an MIT `docker-elk` infrastructure template (GH);
- a GitHub repo search for "polymerize.io": only job candidates' interview assignments (GH);
- a web search for the founders plus open source, open data or publications: funding news only, e.g. [TechNode 2022](https://technode.global/2022/05/25/polymerize-raises-4-2m-in-series-a-funding-led-by-elevation-capital/) (snippet).

No one qualifies.

- **Checked, not included:**
  - **Kunal Sandeep (Co-founder, CEO):** SaaS entrepreneur; no open code, data or publications found.
  - **Abhijit Salvekar (Co-founder; CTO according to aggregator sites):** OpenAlex lists 14 works, with Nanyang Technological University as the last known institution ([OpenAlex](https://api.openalex.org/authors?search=Abhijit%20Salvekar)). No open code or datasets found.
- **Leads not verified:** none.
- **Notes:** a closed SaaS product (formulation and data management) with no visible open output.

### Radical AI (`radical-ai`) · [profile](companies/radical-ai.md)
**Company-level open output:** substantial.
- **TorchSim** (MIT): created 2025-03-03 in the Radical-AI org and now in an independent [TorchSim org](https://github.com/TorchSim/torch-sim) (510 stars, commits through 2026-11-30). Its [GOVERNANCE.md](https://github.com/TorchSim/torch-sim/blob/main/GOVERNANCE.md) calls it "an open-source project spun out of Radical AI … supported by Radical AI, Globus Labs at The University of Chicago and Argonne". Paper: [AI for Science 2025](https://doi.org/10.1088/3050-287x/ae1799), with every author affiliated to Radical AI, Inc.
- **LitXBench** (MIT): [Radical-AI/litxbench](https://github.com/Radical-AI/litxbench), paper [arXiv 2604.07649](https://arxiv.org/abs/2604.07649).
- **Hugging Face** ([radical-ai](https://huggingface.co/radical-ai)): the MATRIX dataset (MIT) and MATRIX-PT LoRA (Apache-2.0) ([arXiv 2602.00376](https://arxiv.org/abs/2602.00376)), the FireAndEyes dataset (Apache-2.0), matlitbench (no licence tag) and semsketch (licence "other").
- **Not open:** the autonomous lab itself.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Gerbrand Ceder | Co-founder per [Scientific American](https://www.scientificamerican.com/article/gerbrand-ceder/) (snippet). Radical AI affiliation on TorchSim (2025) and on MATRIX (Jan 2026, [arXiv HTML](https://arxiv.org/html/2602.00376v1)). | A | Co-author of the Materials Project commentary ([APL Mater. 2013](https://doi.org/10.1063/1.4812323)), senior author of the pymatgen paper ([CMS 2013](https://doi.org/10.1016/j.commatsci.2012.10.028)), and co-author of Matbench Discovery ([NMI 2025](https://doi.org/10.1038/s42256-025-01055-1)) | Co-author of TorchSim (MIT) and of MATRIX (released openly on the company's Hugging Face org) |
| Rhys Goodall | TorchSim lead maintainer. The steering committee listed him as "(Radical AI)" until 2026-10-10 ([GOVERNANCE.md history](https://github.com/TorchSim/torch-sim/commits/main/GOVERNANCE.md)). | A | [aviary](https://github.com/CompRhys/aviary) (MIT, 401 commits); Matbench Discovery co-author | Top TorchSim committer (74 commits), last commit 2026-10-10. That day's edit changed his label from "(Radical AI)" to "(TorchSim lead maintainer)", so his current tie to the company is unclear. |
| Orion Cohen | First author of TorchSim, with Radical AI affiliation ([paper](https://doi.org/10.1088/3050-287x/ae1799)) | A | [solvation-analysis](https://github.com/MDAnalysis/solvation-analysis) (GPL-3.0, 686 commits). His GitHub bio reads "Invested in open source and open science." ([orionarcher](https://github.com/orionarcher)) | TorchSim co-creator and steering-committee member; last commit 2026-03-05. His current employer is not public. |
| Curtis Chong | Researcher. His GitHub bio reads "Materials discovery research @Radical-AI" ([curtischong](https://github.com/curtischong)); Radical AI affiliation on LitXBench and MATRIX. | A (company-era record) | None found before Radical AI | First author and main committer (12 of 14 commits) of LitXBench; MATRIX co-author; 24 TorchSim commits, latest 2026-10-22 |
| Jorge Colindres | Co-founder (secondary coverage, per the company profile); jc@radical-ai.com on LitXBench | A (company-era record) | None found before Radical AI | Senior author (2nd of 2) of LitXBench; TorchSim co-author |
| Abhijeet Gangan | TorchSim co-author (affiliations UCLA and Radical AI, 2025) | A (company-era record) | None found before TorchSim (light check) | TorchSim co-creator and steering-committee member; 47 commits, latest 2026-10-27 |
| Janosh Riebesell | TorchSim co-author with Radical AI affiliation (2025). His [GitHub profile](https://github.com/janosh) now lists "Max Planck Institute for ML Molecular Dynamics". | D | First author and maintainer of [Matbench Discovery](https://github.com/janosh/matbench-discovery) (MIT, 537 commits); [pymatviz](https://github.com/janosh/pymatviz) (MIT) | Still on the TorchSim steering committee; last TorchSim commit 2026-03-16; still committing to Matbench Discovery (2026-11-30) |
| Adeesh Kolluru | Senior author of MATRIX, footnoted "Work done while at Radical AI" (Jan 2026) | D | Contributor to the Open Catalyst code base [fairchem](https://github.com/facebookresearch/fairchem) (12 commits) | TorchSim co-author; MATRIX released on the company's Hugging Face org |

- **Checked, not included:**
  - Joseph Krause (CEO): TorchSim co-author only; no other open record or advocacy found.
  - Stefano Falletta: TorchSim co-author whose GitHub profile now says Meta (left).
- **Leads not verified:** none outstanding. Ceder's exact title beyond "co-founder" (in a snippet) is unconfirmed, as is the current employment of Cohen and Goodall.
- **Notes:**
  - TorchSim went from a company repo to community governance. The steering committee includes Globus Labs, and the 2026-10-10 edit dropped the words "representing Radical AI".
  - Several original TorchSim creators have left or have an unclear status (Riebesell, Kolluru, Falletta, possibly Goodall and Cohen). At the company, the person still visibly carrying open work is mainly Curtis Chong (LitXBench, MATRIX), alongside Ceder and Colindres as authors.

### Telescope Innovations (`telescope-innovations`) · [profile](companies/telescope-innovations.md)
**Company-level open output:** Nothing under Telescope's own name. No GitHub or Hugging Face org was found, and the [team page](https://telescopeinnovations.com/the-team/) and home page make no open-source statements. Telescope staff are, however, named co-creators, with a Telescope affiliation, of several open releases led by Hein's UBC group or by NRCan:
- [IvoryOS](https://doi.org/10.1038/s41467-025-60514-w) (Nat Commun 2025, gold OA). The code is MIT on [GitHub](https://github.com/ivoryos-ai/IvoryOS) and [GitLab](https://gitlab.com/heingroup/ivoryos), active in 2026-11. Lai, Corkery, Liu, Sato, Prieto and Hein list Telescope.
- [HeinSight4.0 hardware files](https://zenodo.org/records/17595647) (CC-BY-4.0, 2025) and the [HeinSight4.0 dataset and models](https://doi.org/10.5281/zenodo.15605098).
- An [in-silico SDL training tool](https://zenodo.org/records/22216115) (CC-BY, 2026).
- Lithium-processing data and code ([17122531](https://doi.org/10.5281/zenodo.17122531), 2025; [22133299](https://zenodo.org/records/22133299), 2026).

The products themselves (DirectInject-LC and SDL deployments for pharma) are commercial.

| Person | Role at company (since; source) | Tier | Open-science record (links) | Since joining: open work / advocacy (links) |
|---|---|---|---|---|
| Jason Hein | Founder; Director & CTO ([team page](https://telescopeinnovations.com/the-team/), 2026-12-02; "Founder and CTO" in the [2025 Newsfile release](https://www.newsfilecorp.com/release/239977/Telescope-Innovations-Founder-and-CTO-Professor-Jason-Hein-Honoured-with-2025-R.-U.-Lemieux-Award) title (snippet)) | A | His group's [GitLab](https://gitlab.com/heingroup) has 93 public projects (IvoryOS, HeinSight, an SDL onboarding course, and more), active to 2026-11-27. Co-author with Cronin of the cross-lab XDL portability paper ([Nature Synthesis 2024](https://doi.org/10.1038/s44160-023-00473-6), green OA, UBC affiliation only). | Corresponding author of IvoryOS (MIT, open access), where he lists Telescope with UBC (OpenAlex raw affiliations). Creator, alongside Telescope staff, of the 2025 lithium active-learning [dataset](https://doi.org/10.5281/zenodo.17122531). |
| Ryan Corkery | Robotics Engineer ([team page](https://telescopeinnovations.com/the-team/)) | A (staff; record is company-era) | Earlier record not checked; the open work found is company-era (right column). | Co-creator, listed with "Telescope Innovations Corp.", of the CC-BY [HeinSight4.0 hardware design files](https://zenodo.org/records/17595647) and of the [dataset and models](https://doi.org/10.5281/zenodo.15605098). Co-author of IvoryOS with a Telescope affiliation. |
| Veronica Lai | Software Developer ([team page](https://telescopeinnovations.com/the-team/)) | A (staff; record is company-era) | Earlier record not checked; the open work found is company-era (right column). | Co-creator, listed with Telescope, of the CC-BY [in-silico SDL training tool](https://zenodo.org/records/22216115) (2026-09; GitLab `heingroup/colour-match-sdl` active 2026-11). Co-author of IvoryOS with a Telescope affiliation. |
| Ryan P. Jansonius | VP, Chemistry Contract Services ([team page](https://telescopeinnovations.com/the-team/)) | A (staff; record is company-era) | Earlier record not checked; the open work found is company-era (right column). | Co-creator, listed with Telescope, of the 2025 lithium human-in-the-loop [dataset](https://doi.org/10.5281/zenodo.17122531) and of the 2026 NaOH-neutralisation [code and simulation data](https://zenodo.org/records/22133299) ([GitHub](https://github.com/vahid2364/selective-recovery-thermodynamic-modeling-battery-metals)). Both are led by NRCan, with Telescope chemist Cara Cronin also a co-creator. |
| Lars Yunker | VP, Automation & Integration ([team page](https://telescopeinnovations.com/the-team/)) | B | Author of [PythoMS](https://github.com/larsyunker/PythoMS) (MIT, 39 stars, last push 2020-05) and FTIR-python-tools (2016) | No open release with a Telescope affiliation: he is absent from the 10 OpenAlex works with a Telescope raw affiliation, and his GitHub has only forks since 2020. |

- **Checked, not included:**
  - Henry Dubina (Chairman & CEO): one OpenAlex work, from industry, and no open code or data record.
  - Curtis Berlinguette, rejected as a co-founder: he is not on the team page, and a search found no source calling him a founder. Company material names Hein as founder.
  - Paloma Prieto (VP Operations), Junliang Liu, Yusuke Sato and Corey Sanz: co-authors with a Telescope affiliation on the releases above. Their separate records were not checked.
- **Leads not verified:**
  - Sebastian Steiner (VP R&D on the team page) shares a name with the first author of Cronin's 2018/19 Chemputer *Science* paper ([doi](https://doi.org/10.1126/science.aav2211)). It is not confirmed that this is the same person, or that he wrote open Chempiler/XDL code. OpenAlex has no Telescope-affiliated works for him.
  - Advisors Jordi Bures, Barry Sharpless, Jeffrey Sherman and Paul Reinhart were not checked.
- **Notes:**
  - Telescope's openness runs through Hein's academic group: staff co-author UBC/NRCan open releases. The company itself publishes nothing open and states no position on openness.

### Tetsuwan Scientific (`tetsuwan-scientific`) · [profile](companies/tetsuwan-scientific.md)
**Company-level open output:** none found.
- The GitHub org [Tetsuwan-Scientific](https://github.com/Tetsuwan-Scientific) has one repo, plr-sandbox (2026-04-07, 2 commits by tetsuwan-yoo). It has no licence, so it is not open source.
- A [UniteLabs post](https://unitelabs.io/resources/blog/tetsuwan-expands-unitelabs/) (snippet) says Tetsuwan connected its first devices using the open-source PyLabRobot project. That is use, not contribution: none of the top 60 PyLabRobot contributors' GitHub profiles mention Tetsuwan.
- tetsuwan.com resolves but gave no HTTP response within 15 s from this runner on 2026-12-02, while periodic.com returned 200 from the same runner. That fits the reported outage.

People: none found.

- **Checked, not included:** Cristian Ponce and Théo Schäfer (co-founders): no open code or data record found (GitHub search, PyLabRobot contributor profiles, [web search incl. TechCrunch 2024](https://techcrunch.com/2024/12/22/tetsuwan-scientific-is-making-robotic-ai-scientists-that-can-run-experiments-on-their-own)).
- **Leads not verified:** none.
- **Notes:** none.

---

Back to the [survey README](README.md).
