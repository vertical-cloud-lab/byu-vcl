# H16 company data-policy audit: coding notes

**Observation date:** 2026-12-02. **Scope:** all 36 supplied companies, with exact input names and input order preserved in `data_policy_audit.csv`. I applied the H16 section of `part4_preregistration.md` as the controlling rubric. I did not use financial figures to assign classes.

## Counts

| Data class | Companies |
|---|---:|
| closed | 17 |
| partial | 12 |
| open | 0 |
| unclear | 7 |

These are descriptive counts of this 36-company mixed sample, not an estimate for all AI-for-science companies and not a test of the capital-weighted H16 hypothesis. The input does not identify the random and researcher-selected subsets, and I did not try to infer them.

## How I applied the rubric

- **Closed needs positive data-asset evidence.** I required a stated proprietary or in-house data resource plus no qualifying substantial open-licensed own release located. Commercial activity, proprietary software, missing GitHub repositories, and absence of datasets alone were insufficient. This is why seven companies remain unclear.
- **Open licence means reuse including commercial reuse and modification.** CC BY, CC0, ODbL and comparable permissive data grants qualify. NonCommercial, NoDerivatives, confidentiality, evaluation-only and access-on-request terms do not. H16 does not define this boundary, so affected classes are flagged.
- **Data are not limited to new wet-lab measurements.** I counted substantial original experimental data, generated structures, simulations, new annotations and company-generated analytical results. Merely using or mirroring public training inputs does not qualify. I counted MindRank’s substantive new assay-condition annotation/standardization resource, but flag the distinction from its underlying public experimental sources.
- **Substantiality is contextual, not a preregistered numerical threshold.** H16 supplies no minimum number of records. Large reusable research tables, spectral libraries and structure collections qualify; a small set of 12 antibody designs or a three-peptide analytical study does not establish a substantial release of a much larger proprietary library. Borderline cases are flagged rather than assigned an invented threshold.
- **Partial needs both sides.** A public dataset alone does not establish either a proprietary core or that most generated data are open. I found no company for which the evidence established the open class’s most-data-open/default-open or business-built-on-its-published-open-data condition.
- **Attribution matters.** I count documented joint work with a concrete company contribution and acquired-predecessor assets. I do not automatically credit an affiliate, founder’s academic work, repository fork or public dataset used in training. CuspAI, Outpace, Earendil and Osmo illustrate these boundaries.
- **Paper supplements can be data releases.** I accept a substantial original Source Data/supplementary dataset covered by an explicit article-level CC BY grant, absent a conflicting notice. Healx and Isomorphic are flagged because the files lack separate standalone licence notices. An open paper or code licence without an actual data release is insufficient.
- **Model weights do not change data classes.** See the separate interpretation below.
- **Judgment flag:** 1 marks a concrete plausible alternative arising from the inspected evidence or a real definitional boundary. It is not a confidence score. A flag of 0 does not prove a search was exhaustive.

## Hardest classifications

| Company or group | Final class | Why another class is plausible |
|---|---|---|
| MindRank AI | partial | PharmaBench is substantial, explicitly CC0 and company-created, with new structured assay-condition annotations; its underlying measurements are public-source. Excluding such value-added curation would give closed. |
| Isomorphic Labs | partial | The joint AlphaFold 3 supplement contains original predictions and checks, not just public inputs. Its 428 complexes are substantial computational data, but the CC BY grant is article-level and the ZIP has no licence file. Closed is plausible under narrower rules. |
| Healx | partial | Its released evidence chains/rules are generated from a proprietary knowledge graph. The Source Data workbook is a real substantial release, but the full graph and restricted upstream databases are not opened; standalone-licence or derived-output requirements could give closed. |
| Xaira Therapeutics, ChemLex, Network Bio | closed | Each has substantial real public data, but with noncommercial and/or no-derivatives restrictions. Calling those licences open would give partial. ChemLex additionally has different code and data licences. |
| Asteromorph, Outpace Bio | unclear | Asteromorph has a modest CC BY research corpus; Outpace participates in OpenFold. The substantiality/attribution and core-data-asset requirements do not all become established from these facts. |
| CuspAI | partial | Its concrete generated-MOF/DFT contribution to joint ODAC25 is documented. The original portal is gated, but an openly licensed public redistribution is accessible. Attribution and the proprietary-core boundary require judgment. |
| Chai Discovery, Seismic Therapeutic, Cambium, Capable | closed | I treat explicitly important internal experimental/clinical data loops as in-house assets. Requiring the literal term proprietary for the data would give unclear. |
| Cradle, Nuritas | closed | Small publicly reported or shared experiments do not establish a substantial open release of their proprietary core datasets; Cradle also has promised future releases. Partial becomes plausible under a lower substantiality bar or a newly verified completed release. |

### Illustrative sensitivities (each scenario applied separately)

| Alternative interpretation | closed | partial | open | unclear |
|---|---:|---:|---:|---:|
| Final coding | 17 | 12 | 0 | 7 |
| Exclude MindRank’s public-source-derived annotation/curation | 18 | 11 | 0 | 7 |
| Require standalone data licences for Healx and Isomorphic | 19 | 10 | 0 | 7 |
| Apply both preceding restrictions | 20 | 9 | 0 | 7 |
| Accept the restricted public licences of Xaira, ChemLex and Network Bio as open | 14 | 15 | 0 | 7 |

These are transparent recodings, not alternative estimates selected to support an outcome. Other flagged ownership/substantiality judgments are not bundled into these scenarios.

## Company-by-company reasons

### 1. Asteromorph
**Data:** unclear; **weights:** yes; **judgment:** 1.

Spacer contains a modest CC BY 4.0 research corpus, but neither a most-data-open policy nor a clearly stated proprietary core dataset is established. Its size and the role of internally produced training labels make partial versus unclear a judgment.

Primary basis: "All supplementary materials are available on our Github Repository." ([source](https://arxiv.org/html/2508.17661v1)).

### 2. Seismic Therapeutic
**Data:** closed; **weights:** unknown; **judgment:** 1.

A company recruitment page explicitly identifies Seismic clinical and complex biomarker data as an internally managed resource. I count this as an in-house asset, but an express proprietary-data policy is not stated; unclear is plausible.

Primary basis: "You will also serve as the steward of Seismic’s clinical and complex biomarker data, ensuring that data are organized, standardized, and linked to available biospecimens and external collaborations." ([source](https://seismictx.com/join-us/)).

### 3. Medra
**Data:** unclear; **weights:** unknown; **judgment:** 1.

Its launch page describes granular experimental data driving protocol optimization, but does not establish ownership or a company dataset-release policy. A service that uses customer laboratory data is not automatically a proprietary company-data business.

Primary basis: "It analyzes the granular experimentation data and real-world experimental results, suggesting protocol optimizations for the Physical AI to execute." ([source](https://www.medra.ai/launch)).

### 4. Earendil Labs
**Data:** unclear; **weights:** unknown; **judgment:** 1.

The experimental/design loop is documented, but ownership and default release of its core data are not clear. Affiliate Helixon released OmegaFold weights; I do not automatically attribute an affiliate release to Earendil itself.

Primary basis: "Our platform generates high-quality sequences, predicts antibody properties, validates findings through experiments, and self-improves iteratively." ([source](https://www.earendil.bio/technology/)).

### 5. Insilico Medicine
**Data:** partial; **weights:** yes; **judgment:** 0.

The company explicitly uses proprietary data. URSA contributes 1,000 newly expert-labelled reaction-plausibility examples under Apache 2.0. Other public Insilico datasets have noncommercial or evaluation-only restrictions and are not the basis of partial.

Primary basis: "Insilico Medicine’s MMAI Gym is a training ground for LLMs that leverages Insilico Medicine’s proprietary data, reasoning datasets, and validated models to boost the LLM’s intelligence in drug discovery and development related tasks." ([source](https://insilico.com/mmai)).

### 6. Lila Sciences
**Data:** partial; **weights:** unknown; **judgment:** 0.

The company describes a proprietary RNA dataset and separately releases substantial original catalyst experiments under an explicit data-specific CC BY 4.0 licence. I verified the catalyst data licence and a 1,125-row CSV; code has a separate MIT licence.

Primary basis: "The data files in this directory are licensed under the Creative Commons Attribution 4.0 International License." ([source](https://raw.githubusercontent.com/fl97inc/lila_oer_manuscript/main/data/LICENSE)).

### 7. MegaRobo
**Data:** unclear; **weights:** unknown; **judgment:** 1.

Megalaxy Lab generates experimental data, but public sources do not establish who owns the data or the company-wide policy. Poreva Open validation results are scheduled for April 2027, after this audit; a promise is not a completed release.

Primary basis: "Poreva Open is initiated by Megarobo and validated at Megalaxy Lab." ([source](https://porevaopen.megalaxylab.com/)).

### 8. LabGenius
**Data:** closed; **weights:** unknown; **judgment:** 0.

Its company-authored antibody paper expressly withholds the generated datasets for commercial sensitivity, and its platform describes proprietary experimental data. Public software and a fork of another company’s repository are not own datasets.

Primary basis: "The datasets generated and/or analyzed during the current study are not publicly available due to commercial sensitivity." ([source](https://www.tandfonline.com/doi/full/10.1080/19420862.2025.2598093)).

### 9. Pinnacle Medicines
**Data:** unclear; **weights:** unknown; **judgment:** 1.

PinFormatics integrates experimental and computational data streams, but the public page does not establish data ownership or openness. I found no qualifying release and did not infer closed merely from proprietary software or a commercial business.

Primary basis: "PinFormatics marries custom cheminformatics with experimental and computational data streams, enabling seamless SAR analysis across sequence and chemical structure space, generating insights from historical data and accelerating design." ([source](https://www.pinnaclemedicines.com/science)).

### 10. Orbital Materials (Orbital Industries)
**Data:** partial; **weights:** yes; **judgment:** 0.

The company describes a proprietary dataset and releases MofasaDB: more than 200,000 generated MOF structures under CC BY 4.0. Orb/OrbMol model releases are recorded separately.

Primary basis: "Our researchers harness this ability to reason over multiple constraints, leveraging our proprietary dataset that includes process, wet lab data, manufacturing, and performance factors." ([source](https://orbital-materials.webflow.io/)).

### 11. Xellar Biosystems
**Data:** closed; **weights:** unknown; **judgment:** 1.

The company explicitly exploits biological and imaging data generated by its experiments. A company-affiliated organ-chip paper makes data available only on reasonable request. This supports closed, though the company-wide policy is not explicit.

Primary basis: "At Xellar Biosystems, we recognize that the vast amount of biological and imaging data generated from our experiments requires advanced computational tools for efficient analysis and interpretation." ([source](https://xellarbio.com/technology/computation/)).

### 12. MindRank AI
**Data:** partial; **weights:** unknown; **judgment:** 1.

I count PharmaBench’s original extraction and standardization of assay-condition annotations as a substantial company-created data resource, rather than mere rehosting. Its CC0 benchmark and joint CC BY PharmKG coexist with internal clinical data. Excluding public-source-derived curation gives closed instead.

Primary basis: "Its proprietary Molecule Arts Platform (MAP) integrates biology, chemistry, computation, experimental evidence and clinical learning into a unified R&D system designed to support the discovery and development of new medicines." ([source](https://www.mindrank.ai/en/news/detail/170)).

### 13. Latent Labs
**Data:** unclear; **weights:** unknown; **judgment:** 1.

The platform grants customers rights to generated sequences, but this is not release of a substantial company dataset. Proprietary models and customer terms do not alone establish a proprietary company-data asset; the data class remains unclear.

Primary basis: "Users can keep and use the generated protein sequences via a non-exclusive license." ([source](https://www.latentlabs.com/latent-x/)).

### 14. Mirador Therapeutics
**Data:** closed; **weights:** unknown; **judgment:** 0.

Mirador describes its integrated public/private, internally curated database as foundational to its discovery engine. I found no substantial own dataset released with an explicit open licence.

Primary basis: "Our comprehensive database of curated, harmonized, high-quality public and private data, with integrated multiomics and clinical data, is the foundation of our engine." ([source](https://www.miradortx.com/science)).

### 15. Evozyne
**Data:** partial; **weights:** no; **judgment:** 0.

Its platform expressly accumulates proprietary datasets, while its company-attributed Rubisco activase sequence/activity deposit is explicitly CC BY 4.0 and includes thousands of records, including engineered variants. The ProT-VAE paper separately states that trained models cannot be shared.

Primary basis: "Every design cycle generates proprietary datasets that refine EvoGen." ([source](https://evozyne.com/platform/)).

### 16. Osmo
**Data:** partial; **weights:** unknown; **judgment:** 1.

I count the explicitly CC BY experimental odor-perception datasets and ODbL scent taxonomy. The paper documents transfer of relevant data ownership from Google to Osmo. The transfer, incomplete chemical identities and taxonomy substantiality are caveats; the larger proprietary scent system is not open by default.

Primary basis: "This work is licensed under the Open Data Commons Open Database License (ODbL) v1.0." ([source](https://raw.githubusercontent.com/osmoai/taxonomy/main/LICENSE.md)).

### 17. Generate:Biomedicines
**Data:** partial; **weights:** yes; **judgment:** 0.

Chroma has a substantial original split-GFP experimental-data deposit with an explicit CC BY 4.0 data licence. This is stronger than the separately released list of public PDB training identifiers. Its model weights use restrictive research terms, not the Apache code licence.

Primary basis: "All experimental and computational results are available in the Supplementary Information and Extended Data Tables 1 and 2." ([source](https://www.nature.com/articles/s41586-023-06728-8#data-availability)).

### 18. Healx
**Data:** partial; **weights:** unknown; **judgment:** 1.

The proprietary knowledge graph is not open. I count the substantial article-associated Source Data workbook of generated biological evidence chains and rules under CC BY 4.0. A narrower interpretation excluding derived outputs or requiring a separate workbook licence would give closed.

Primary basis: "The Healx KG is built from several publicly available and proprietary data sources and internally curated data." ([source](https://www.nature.com/articles/s41467-024-50024-6)).

### 19. CHARM Therapeutics
**Data:** closed; **weights:** unknown; **judgment:** 1.

The company describes model adaptation to internal discovery-program data; the company-authored paper also discusses proprietary X-ray structures. Its public FEP input repository has no verified open data licence. The paper PDF was inaccessible, so the CSV uses a directly readable company sentence.

Primary basis: "For the purposes of this blogpost we have applied Boltz-2 affinity predictions to an internal target (“Target A”) that we described in our recent DragonFold-FEP manuscript." ([source](https://charmtx.com/dragon-a-top-performing-structure-prediction-model-for-small-molecule-discovery/)).

### 20. Anew Labs
**Data:** partial; **weights:** yes; **judgment:** 1.

A company-authored paper identifies internal active-program evaluation data, while AnewDPSA releases substantial original molecular-dynamics-derived features under an explicit CC BY 4.0 deposit licence. These computed features count; the pre-existing public peptide labels alone do not.

Primary basis: "To further validate the real-world applicability and robustness of AnewSampling, we extended our evaluation to an independent, internal dataset comprising 17 structurally diverse protein-ligand complexes (similarity: [0.06, 0.62]) derived from active drug discovery pipelines." ([source](https://www.biorxiv.org/content/10.64898/2026.03.10.710952v2.full)).

### 21. Chai Discovery
**Data:** closed; **weights:** yes; **judgment:** 1.

I count the explicitly important lab-in-the-loop data platform and data-generation program as an in-house data asset under H16. No substantial own dataset under an open licence was established. Requiring an explicit proprietary-data ownership statement would give unclear; Chai-1 weights do not change the data class.

Primary basis: "You will set the vision and execute scaling of Chai’s lab-in-the-loop data platform, working hand-in-hand with our science and research teams." ([source](https://jobs.ashbyhq.com/chaidiscovery/f9536a79-5e81-4d88-be04-8a654c5082d5)).

### 22. Metaphore Biotechnologies
**Data:** closed; **weights:** unknown; **judgment:** 0.

Its website directly states that proprietary functional data and machine learning drive antibody design. I found no substantial own dataset under an explicit open licence.

Primary basis: "Metaphore starts with biology in living systems, using proprietary functional data and AI/ML to design antibodies with new capabilities." ([source](https://www.metaphorebio.com/)).

### 23. Nuritas
**Data:** closed; **weights:** unknown; **judgment:** 1.

A proprietary peptide library is a stated asset. A company-authored CC BY analytical paper includes a small study of three peptides, not a substantial library release. Calling that small supplement substantial would give partial; this is flagged.

Primary basis: "Over the last seven years, we have built a proprietary plant-based peptide library in our laboratories and computing power that’s amassed over six million peptides with potential benefits, not yet used in nutrition." ([source](https://www.nuritas.com/12-functional-food-beverage-trends/)).

### 24. Holyvolt
**Data:** closed; **weights:** unknown; **judgment:** 0.

The company explicitly combines proprietary experimental knowledge with high-throughput physical testing and accumulated internal battery data. I found no substantial own open-licensed data release, including under the acquired Wildcat identity.

Primary basis: "We combine AI with two decades of proprietary experimental knowledge and high-throughput physical laboratories to discover, test and validate new material science breakthroughs faster - beginning with battery chemistry." ([source](https://www.holyvolt.com/)).

### 25. Xaira Therapeutics
**Data:** closed; **weights:** no; **judgment:** 1.

Xaira has real, substantial public data: X-Atlas/Orion and Pisces. Their CC BY-NC-SA terms prohibit commercial reuse, so they do not satisfy my open-licence interpretation. Its internal/proprietary discovery data are explicit. X-Cell says weights are coming soon and contains no parameter file.

Primary basis: "X-Design was built using a combination of public and proprietary data that we have expanded and improved over the past several years." ([source](https://www.xaira.com/news/de-novo-design-of-progressable-antibodies-to-therapeutic-targets)).

### 26. ChemLex
**Data:** closed; **weights:** yes; **judgment:** 1.

Its substantial reaction experiments are publicly released with CC BY-NC data terms, while the code has BSD-3-Clause terms. I apply the data-specific restriction rather than assuming the software licence overrides it. A separately confirmed permissive grant over the data would change this to partial.

Primary basis: "The HTE dataset generated in this study has been deposited in Zenodo at 10.5281/zenodo.12920294." ([source](https://pmc.ncbi.nlm.nih.gov/articles/PMC12081921/)).

### 27. Network Bio
**Data:** closed; **weights:** yes; **judgment:** 1.

The acquired Exai-1 release includes actual cfRNA data and parameters under CC BY-NC-ND, and other data require academic criteria and transfer agreements. I credit the documented acquired-predecessor release but do not treat its restricted data as open.

Primary basis: "Other data are available from the corresponding authors upon request provided criteria for academic research use are met and data transfer agreements are in place." ([source](https://www.nature.com/articles/s42256-025-01148-x)).

### 28. Cambium
**Data:** closed; **weights:** unknown; **judgment:** 1.

The company describes an internal data layer spanning synthesis, testing, qualification and manufacturing that improves subsequent programs. I treat this as an in-house asset; an explicit proprietary-data statement is absent, so unclear is plausible.

Primary basis: "Our unified data layer connects AI-driven molecular design to real synthesis, testing, qualification and manufacturing data, so every program that runs through the system makes the next one faster." ([source](https://www.cambium-usa.com/)).

### 29. Cradle
**Data:** closed; **weights:** yes; **judgment:** 1.

The company explicitly identifies a proprietary data foundation. A small Proteinbase collection contains 12 antibody designs/results, and a broader antibody-data initiative is announced; neither establishes a substantial completed own open-data release. The later CRADLE-1 availability statement still promises internal data in a future publication.

Primary basis: "Your project builds on Cradle’s proprietary data foundation." ([source](https://www.cradle.bio/platform)).

### 30. Capable
**Data:** closed; **weights:** unknown; **judgment:** 1.

Its progress report explicitly describes in-house design, synthesis and testing, with results used to train the next generation. I treat that as an in-house asset, but an explicit comprehensive data-sharing policy is absent; unclear is plausible.

Primary basis: "We largely design, synthesize, and test on cells and animals in-house, then use the results to design the next generation." ([source](https://capable.com/progress/towards-autonomy)).

### 31. Outpace Bio
**Data:** unclear; **weights:** yes; **judgment:** 1.

The company is an OpenFold founding member and a company-affiliated coauthor, but OpenProteinSet generation is attributed to academic collaborators and public-input processing. Its proprietary scripts are not themselves proprietary data. The company’s own core-data policy remains unclear.

Primary basis: "Using advanced protein design software combined with our proprietary scripts that encode biological knowledge, the Outpace team can generate over 50,000 novel proteins in under three days." ([source](https://www.outpacebio.com/our-science)).

### 32. CuspAI
**Data:** partial; **weights:** yes; **judgment:** 1.

CuspAI documents a concrete contribution of generated MOFs and new DFT calculations to joint ODAC25. The dataset is CC BY 4.0, separate from model terms. The original portal is gated, but a public ColabFit redistribution supplies the licensed data. Joint attribution and the proprietary-core boundary are flagged.

Primary basis: "For ODAC25, CuspAI contributed new, synthetic MOF structures, designed by one of its proprietary generative AI models." ([source](https://cusp.ai/blog/opendac-2025-the-largest-open-dataset-for-direct-air-capture)).

### 33. Enveda
**Data:** partial; **weights:** yes; **judgment:** 0.

Its proprietary spectra coexist with Enveda-180 v3, a substantial company-generated experimental spectral library explicitly licensed CC BY 4.0 at the original deposit. The library’s third-party purchased compounds are experimental inputs, not pre-existing spectral data.

Primary basis: "At Enveda, we have trained a foundation model at the scale of the entire discipline, training on virtually all publicly available quality spectra combined with an equal number of proprietary spectra gathered on Enveda’s high-throughput profiling platform." ([source](https://enveda.com/prism-a-foundation-model-for-lifes-chemistry/)).

### 34. Isomorphic Labs
**Data:** partial; **weights:** yes; **judgment:** 1.

I count the joint AlphaFold 3 prediction supplement: 428 newly predicted complexes and checks, in 1,712 verified files. It is attached to a CC BY 4.0 paper, but has no separate ZIP licence. Excluding computational prediction outputs or requiring a standalone data licence would give closed; public training structures and the AlphaFold Database are not counted.

Primary basis: "We are generating the data, training the AI models, developing the software, and laying down the physical infrastructure to make new medicines; taking these potential therapeutics all the way to patients in the clinic." ([source](https://www.isomorphiclabs.com/articles/building-a-new-path-to-make-medicines-with-ai)).

### 35. Cartography Biosciences
**Data:** closed; **weights:** unknown; **judgment:** 0.

Its cellular atlas is expressly described as a proprietary biological-data base used for target ranking. A public academic single-cell deposit involving a founder/consultant was not established as company-generated or openly data-licensed; it was not attributed to Cartography.

Primary basis: "To generate this high-quality data, we have developed proprietary methods that break apart complex tissues into individual cells without disrupting or damaging the underlying cellular biology." ([source](https://cartography.bio/our-platform/)).

### 36. Character Biosciences
**Data:** closed; **weights:** unknown; **judgment:** 0.

The company explicitly calls its longitudinal patient databases proprietary and combines clinical, retinal-imaging and genetic data. Public study summaries are not a licensed reusable dataset; I found no qualifying company release.

Primary basis: "At Character Bio, we're leveraging proprietary longitudinal databases to characterize patient subtypes and discover genetic drivers of disease progression for more precise drug targeting." ([source](https://www.characterbio.com/)).

## Interpreting the separate weights column

I use **yes** for an actual released parameter/checkpoint artifact available publicly or through a publicly offered research-download process; this includes some noncommercial, eligibility-limited or approval-gated releases. It does **not** mean unrestricted open-source licensing, permission to redistribute, availability of every model, or release of training data. The preregistration separates weights but supplies no weight-licence definition. Readers requiring unrestricted/open-licence weights should not treat all yes entries as equivalent.

I use **no** where I found affirmative non-release evidence for the inspected company models, and **unknown** where no attributable release or decisive non-release statement was established. A no is scoped to the inspected releases, not a proof about every present or future company model.

| Company | Recorded weights | Evidence and restriction |
|---|---|---|
| Asteromorph | yes | AsteroRank-Lepton has actual safetensors files; CC BY-NC 4.0, not unrestricted. |
| Insilico Medicine | yes | Precious3GPT has a real downloadable parameter artifact; CC BY-NC 4.0. |
| Orbital Materials (Orbital Industries) | yes | Orb/OrbMol checkpoints; current OrbMol card specifies Apache 2.0. |
| Generate:Biomedicines | yes | Chroma parameters are released through a research-download process, restricted to eligible academic/nonprofit uses under separate terms. Apache 2.0 covers code, not weights. |
| Anew Labs | yes | The company identifies released Protenix-family weights and AnewOmni has a checkpoint; Protenix-v2 is expressly excluded from the release. |
| Chai Discovery | yes | Chai-1 weights are released under Apache 2.0; this does not assert Chai-2 weights are released. |
| ChemLex | yes | Its company repository identifies pretrained Bayesian reaction models and a parameter-download location. Dataset restrictions are separate. |
| Network Bio | yes | Acquired Exai-1 archive includes Exai-1_parameters.pt; its CC BY-NC-ND data/model archive is not unrestricted. |
| Cradle | yes | An older company fluorescence-prediction/DistilProtBert research checkpoint exists on Hugging Face; this does not open CRADLE-1 or the production platform. |
| Outpace Bio | yes | Narrowly the coauthored OpenFold consortium model parameters, CC BY 4.0; not the Outpace therapeutic-design stack. |
| CuspAI | yes | Narrowly the joint ODAC25 model release; model terms differ from the CC BY dataset terms and the original portal is gated. |
| Enveda | yes | Company-attributed GrAFF-MS repository provides a trained checkpoint; this is separate from the Enveda-180 data release. |
| Isomorphic Labs | yes | Joint AlphaFold 3 parameters have a research access/approval process and restrictive noncommercial terms; not ungated or unrestricted weights. |
| Evozyne | no | The ProT-VAE paper expressly says trained models and outputs cannot be shared for commercial/legal reasons. |
| Xaira Therapeutics | no | Official X-Cell repository says weights are coming soon; the Hugging Face file inventory contains only a card/image, not parameters. |

Earendil remains unknown because the confirmed OmegaFold release is attributed to affiliate Helixon rather than directly to Earendil. The other unknown values mean that model/API availability, open code or a third-party model did not establish released company parameters.

### Weight-release sources

- **Asteromorph:** https://huggingface.co/Asteromorph/AsteroRank-Lepton
- **Insilico Medicine:** https://huggingface.co/insilicomedicine/precious3-gpt
- **Orbital Materials (Orbital Industries):** https://huggingface.co/Orbital-Materials/OrbMol ; https://huggingface.co/Orbital-Materials/OrbMol/tree/main ; https://github.com/orbital-materials/orb-models/blob/main/orb_models/forcefield/pretrained.py
- **Evozyne:** https://www.pnas.org/doi/10.1073/pnas.2408737122#data-availability
- **Generate:Biomedicines:** https://github.com/generatebio/chroma#model-weights-license
- **Anew Labs:** https://anewbt.com/research/folding explicitly states: "Except for model weights of Protenix-v2 which shall be closed source, other model weights, inference code, and training code are released under a permissive license (Apache 2.0), removing the access barrier around AlphaFold3 and correcting issues in its original implementation." Anew claims Protenix as part of its suite. Also https://github.com/bytedance/AnewOmni says: "The trained model checkpoint (`model.ckpt`) is provided at [github release]" and links https://github.com/bytedance/AnewOmni/releases/tag/init and the downloadable checkpoint. The project MIT licence was read at https://raw.githubusercontent.com/bytedance/AnewOmni/main/LICENSE . Yes means at least one released model, not all Anew models; Protenix-v2 is expressly an exception. No inference is drawn from the web demo alone.
- **Chai Discovery:** https://www.chaidiscovery.com/news/introducing-chai-1 says exactly: "We are also releasing the model weights and inference code as a software library under an Apache 2.0 License." Current repository https://github.com/chaidiscovery/chai-lab and https://raw.githubusercontent.com/chaidiscovery/chai-lab/main/LICENSE corroborate Apache 2.0. https://huggingface.co/chaidiscovery/chai-1 is the official model repository. Yes is for Chai-1; Chai-2 access announcements do not demonstrate downloadable Chai-2 weights.
- **Xaira Therapeutics:** https://huggingface.co/Xaira-Therapeutics/X-Cell ; https://xaira-therapeutics.github.io/X-Cell/ ; https://huggingface.co/api/models/Xaira-Therapeutics/X-Cell
- **ChemLex:** https://github.com/Chemlex-AI/bayesian-reactivity-prediction ; https://drive.google.com/drive/folders/1yAW-vPn8cIvr2b8iHesoaLLWM3BKA3kl?usp=drive_link
- **Network Bio:** https://www.nature.com/articles/s42256-025-01148-x#data-availability ; https://zenodo.org/records/16943244 ; https://github.com/exai-oss/exai-1
- **Cradle:** https://huggingface.co/cradle-bio/tape-fluorescence-prediction-tape-fluorescence-evotuning-DistilProtBert ; https://huggingface.co/api/models/cradle-bio/tape-fluorescence-prediction-tape-fluorescence-evotuning-DistilProtBert
- **Outpace Bio:** https://www.nature.com/articles/s41592-024-02272-z ; https://github.com/aqlaboratory/openfold ; https://registry.opendata.aws/openfold/
- **CuspAI:** https://www.nature.com/articles/s44286-026-00445-5 ; https://huggingface.co/facebook/ODAC25
- **Enveda:** https://github.com/murphy17/graff-ms ; https://arxiv.org/html/2301.11419v1 ; https://enveda.webflow.io/posts/a-new-scalable-ml-model-for-accurate-prediction-of-small-molecule-mass-spectra
- **Isomorphic Labs:** https://github.com/google-deepmind/alphafold3 ; https://github.com/google-deepmind/alphafold3/blob/main/WEIGHTS_TERMS_OF_USE.md ; https://www.isomorphiclabs.com/articles/alphafold-3-predicts-the-structure-and-interactions-of-all-of-lifes-molecules

## Search and verification limitations

I searched company websites and company-affiliated publications, GitHub, Hugging Face and linked dataset repositories. I inspected actual data-availability and licence statements, not only open-source marketing claims. All 36 final CSV quotations were checked against retrievable primary text, including a readable replacement company source for CHARM. Every quote contains at most 40 whitespace-delimited words (maximum in this CSV: 37). I checked original deposit metadata for the central licensed datasets; I did not assume a code licence licenses a separate dataset.

Negative findings remain bounded searches. Some organizations have sparse or changing websites; unindexed repositories, private agreements and later releases may alter a class. CHARM’s paper PDF and the ChemSAM external archive could not be fully verified; neither is treated as a qualifying positive. The original ODAC25 portal is gated, so I also checked an openly licensed public redistribution. I did not infer data ownership from privacy policies for customer data, from publications without company data-producing attribution, or from financial characteristics.

## Files and source records

- `data_policy_audit.csv`: the requested seven columns, 36 rows, exact input order; literal quotation marks surround each data_basis sentence. The open_datasets field distinguishes qualifying releases, small exceptions, restricted public releases and public-input/attribution caveats.
- `data_policy_audit_sources.bib`: full saved BibTeX records for the primary pages, papers and dataset deposits used in this audit. Exact URLs also appear in the CSV and these notes.
- `data_policy_audit_notes.md`: these coding rules, reasons, sensitivities and weight restrictions.

### Evidence-search provenance

I reconciled the search batches against the supplied H16 text, rather than treating automated search outcomes as final classifications. Supporting evidence was generated by the following source-search tasks and independently checked at adjudication:

- g1: source-search task `da022868-f70f-4ea1-977b-8b91af135812`.
- g2: source-search task `04693999-bb29-4127-8a43-c087517310b6`.
- g3: source-search task `d12d1796-4b5e-4fa3-898a-64742193f4c1`.
- g4: source-search task `5b659316-bf57-45de-a8cf-d58f01ddd324`.
- g5: source-search task `3d065db0-4b59-45dc-922e-1186b3ad70e5`.
- g6: source-search task `d9d0c3de-8db6-4e9d-903c-9a536ee326ac`.
- challenge_proteins: source-search task `39ab2b04-daeb-460f-8c49-8e4040ca0eee`.
- challenge_data: source-search task `8998fa40-743b-4c52-9675-afb38d406a85`.
