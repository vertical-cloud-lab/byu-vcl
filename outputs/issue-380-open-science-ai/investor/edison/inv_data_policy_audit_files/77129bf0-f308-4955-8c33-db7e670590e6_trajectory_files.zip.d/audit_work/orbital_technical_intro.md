Technical Introduction to Orb - our AI-based universal interatomic potential, designed for simulating advanced materials at scale. | Orbital Industries

[Skip to content](https://www.orbitalindustries.com/news/blog/technical-blog-introducing-the-orb-ai-based-interatomic-potential#main-content)

[CurieOS](https://www.orbitalindustries.com/curieos/features)

Platform

* [Features](https://www.orbitalindustries.com/curieos/features)
* [Accelerated CFD](https://www.orbitalindustries.com/curieos/accelerated-cfd)
* [Compare](https://www.orbitalindustries.com/#compare)
* [Vision](https://www.orbitalindustries.com/curieos/vision)

Use cases

* [Chemistry](https://www.orbitalindustries.com/curieos/chemistry)
* [Hardware](https://www.orbitalindustries.com/curieos/hardware)
* [Engineering](https://www.orbitalindustries.com/curieos/engineering)

[Orbital IT](https://it.orbitalindustries.com)[News](https://www.orbitalindustries.com/news)[AI Research](https://www.orbitalindustries.com/ai-research)[Careers](https://jobs.ashbyhq.com/orbitalindustries)[About](https://www.orbitalindustries.com/about)

[Contact](https://www.orbitalindustries.com/contact)

CurieOS delivers frontier performance across science and engineering tasks at up to 58% lower cost than Claude Code. [Read the blog](https://www.orbitalindustries.com/news/blog/curieos-agent-harness-benchmarks)

BASF ECMS deploys CurieOS for AI-driven materials discovery. [Read the announcement](https://www.orbitalindustries.com/news/press/basf-ecms-ai-materials-discovery-platform)

BLOG

# Technical Introduction to Orb - our AI-based universal interatomic potential, designed for simulating advanced materials at scale.

March 9, 2024 · Orbital

![Technical Introduction to Orb - our AI-based universal interatomic potential, designed for simulating advanced materials at scale.](https://www.orbitalindustries.com/_next/image?url=%2Fassets%2Fposts%2Ftechnical-blog-introducing-the-orb-ai-based-interatomic-potential%2Fhero.jpg&w=3840&q=75)

Orb is Orbital Materials’ AI-based universal interatomic potential, designed for simulating advanced materials at scale. It achieves state of the art performance in terms of both speed and accuracy relative to other AI-based interatomic potentials. Orb models can be used directly for accurate energy estimation and geometry/cell optimization of crystalline materials, as well as being fast enough to be used directly in molecular dynamics or monte carlo simulations.

## Orb achieves a number of technical milestones:

* State of the Art results on the Matbench Discovery benchmark,
    with **a model 7x smaller than MatterSim**, the next best model

* **3x the throughput and 5x more scalable for simulations of large
    systems** than MACE, a popular open source UIP.

* Demonstrates that equivariant models are a modeling *choice, not
    a requirement*, by showing strong scaling with an attention augmented
    MPNN architecture.

## Model Architecture

Orb uses an attention augmented [Graph Network-based Simulato](https://arxiv.org/abs/2002.09405)r (GNS), a type of [Message Passing Neural Network (MPNN)](https://arxiv.org/abs/1704.01212).

MPPNs operate on graphs and have an iterative message passing phase, in which latent representations of each node are updated as an aggregation of messages passed between a node’s neighboring nodes and edges. In physical terms, early iterations of message passing capture local atomic interactions, which are hierarchically re-used and composed in later iterations to model larger chemical structures.

## Pretraining and Finetuning

The base GNS backbone model undergoes 2 steps of training. First, we train a [Denoising Diffusion Model](https://arxiv.org/abs/2006.11239), which learns to remove random noise added to atomic positions. This has close parallels to learning effective forcefields and is a very effective technique for unsupervised pretraining of Foundation Models designed to be used as neural network potentials.

![](https://www.orbitalindustries.com/assets/posts/technical-blog-introducing-the-orb-ai-based-interatomic-potential/66d612b81fbb0388b6a1c294ad4nxepf9fthomkfrclf53ojywemhnq3e7ciomwf6wmbthhutbqhc0x0gcghoyso53dcyllbv0gxc49qzkzduogv8nc1ws9iowteabk0fivbubymw1tuer9xerp9aeuhdoqslhdshxdxz2nfqlebdqok-n7f7u.jpg)

*Figure 1: An example diffusion process. Our LINUS model is trained to reverse noise added to the atomic positions of systems of molecules/crystals. We find that this makes a very effective base model for multiple other downstream applications.*

Secondly, we finetune these pretrained backbone models on a mix of publicly available data commonly used for training forcefield models (MP-traj and Alexandria). All models are finetuned to predict per atom forces, system energy and unit cell stress. The test sets used for evaluation are not used in training.

## Datasets

Our dataset for pretraining consists of 3D molecular and crystallography data from a variety of sources. Our main focus is collecting and normalizing the structures associated with the result of computational optimization procedures (trajectories from molecular dynamics, GCMC and DFT). We collect and store the 3D atomic structure (atomic numbers, 3D Cartesian coordinates, unit cell parameters, forces and stresses) as well as dataset specific metadata.

These datasets are used in two ways; for pretraining our foundation model using the 3D structure, and for finetuning the resulting foundation model for predicting specific molecular properties, such as band gaps or energies.

![](https://www.orbitalindustries.com/assets/posts/technical-blog-introducing-the-orb-ai-based-interatomic-potential/66d612b8b1c930cf054d60baad4nxdh9cpes56biry-bnoakyumefxovrybhpkwd2ug4h-uvleob9p4cfv4plk-pyk256ze20oz5ptvdctqip0ybtth2qm29z11bzzm5alxcqal9ffnfjkkkoiicvisiowiyaniktwxuynpzdfa8auc-bwwb.jpg)

*Figure 2: LINUS Training data size. Our base model architecture is more scalable than many equivariant architectures, allowing us to include systems of up to 5000 atoms in pretraining.*

## Results

Our Orb models achieve the best performance on the [Matbench Discovery benchmark](https://matbench-discovery.materialsproject.org/). Additionally, even when constrained to only using the MPTrj dataset during both pretraining and fine tuning (a strict requirement of Matbench Discovery to be included in their main results page), we outperform all models by a substantial margin, demonstrating the effectiveness of our pretraining regime and model specification in addition to the scale of our data collection efforts.

![](https://www.orbitalindustries.com/assets/posts/technical-blog-introducing-the-orb-ai-based-interatomic-potential/66d612b9e06e8936987a3d1fad4nxec1cxgkd8-eptjoh9xn3b107au2lj7gg8dbcdzvb5fx28fchroshek8jh3q1qmhs644aaqkcnhadswvqlfyizfnculzqyg1kwnld06i9aqc6z2bikm03rjknung6fao7yjc2-rsybaaa32dlo37wgkbomb.jpg)

*Figure 3: Matbench Discovery F1 Results. Matbench Discovery is a task designed to simulate a high-throughput discovery campaign for new stable inorganic crystals. It requires both structural relaxation and accurate energy estimation.*

![](https://www.orbitalindustries.com/assets/posts/technical-blog-introducing-the-orb-ai-based-interatomic-potential/66d70f40eec96d783e1e31d55f88e8d6.jpg)

*Figure 4: Speed comparisons with MACE, a popoular opensource model. Speed comparisons are not available with Mattersim & GNome because they are proprietary,*

## Availability

The Orb forcefields are [publicly available on Github](https://github.com/orbital-materials/orb-models) under a permissive community license. If you have an interesting use case for Orb, please get in touch or open an issue on Github. We are working on a technical report which will be available soon - watch this space!

Commercial and Licensing - please contact dan[@orbitalmaterials.com](mailto:dan@orbitalmaterials.com)

Questions? Get in touch at [info@orbitalmaterials.com](mailto:info@orbitalmaterials.com)

## More posts

Previous [![Orbital Materials uses AI to create climate-friendly materials](https://www.orbitalindustries.com/assets/posts/read-write/hero.jpg) PRESS Feb 21, 2024 ##### Orbital Materials uses AI to create climate-friendly materials](https://readwrite.com/orbital-materials-uses-ai-to-create-climate-friendly-materials/)

Next [![Green materials developer appoints former Climeworks head of science as advisor](https://www.orbitalindustries.com/assets/posts/carbon-pulse/hero.jpg) PRESS Jul 31, 2024 ##### Green materials developer appoints former Climeworks head of science as advisor](https://carbon-pulse.com/309257/)

Orbital Industries is an AI Industrial, with frontier AI embedded at every step in the production of critical physical products — from creating advanced materials to engineering and manufacturing.

COMPANY

* + Platform

      - [Features](https://www.orbitalindustries.com/curieos/features)
      - [Accelerated CFD](https://www.orbitalindustries.com/curieos/accelerated-cfd)
      - [Compare](https://www.orbitalindustries.com/#compare)
      - [Vision](https://www.orbitalindustries.com/curieos/vision)
  + Use cases

      - [Chemistry](https://www.orbitalindustries.com/curieos/chemistry)
      - [Hardware](https://www.orbitalindustries.com/curieos/hardware)
      - [Engineering](https://www.orbitalindustries.com/curieos/engineering)
* [Orbital IT](https://it.orbitalindustries.com)
* [AI Research](https://www.orbitalindustries.com/ai-research)
* [About](https://www.orbitalindustries.com/about)

RESOURCES

* [News](https://www.orbitalindustries.com/news)
* [Glossary](https://www.orbitalindustries.com/glossary)
* [Careers](https://jobs.ashbyhq.com/orbitalindustries)
* [Contact](https://www.orbitalindustries.com/contact)

© 2026 Orbital Industries.

[Terms & Conditions](https://www.orbitalindustries.com/legal/terms-and-conditions)[Privacy Policy](https://www.orbitalindustries.com/legal/privacy-policy)[Cookie Notice](https://www.orbitalindustries.com/legal/cookie-notice)

