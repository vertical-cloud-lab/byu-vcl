MMMU: A Massive Multi-discipline Multimodal Understanding and Reasoning Benchmark for Expert AGI 

More Research 

[**MMMU-Pro** 🔥](https://huggingface.co/datasets/MMMU/MMMU_Pro)   [**Video-MMMU** 🔥](https://videommmu.github.io/)  [MAmmoTH](https://tiger-ai-lab.github.io/MAmmoTH/)  [TableLlama](https://osu-nlp-group.github.io/TableLlama/)  [MagicBrush](https://osu-nlp-group.github.io/MagicBrush/)  [Mind2Web](https://osu-nlp-group.github.io/Mind2Web/)

# Logo MMMU

## A Massive Multi-discipline Multimodal Understanding and Reasoning Benchmark for Expert AGI

[Xiang Yue\*†](https://xiangyue9607.github.io/),   [Yuansheng Ni\*](https://yuanshengni.github.io/),   [Kai Zhang\*](https://drogozhang.github.io/),   [Tianyu Zheng\*](https://scholar.google.com/citations?hl=en&user=Vq-VZnUAAAAJ),   
Ruoqi Liu, Ge Zhang, Samuel Stevens, Dongfu Jiang, Weiming Ren, Yuxuan Sun, Cong Wei, Botao Yu, Ruibin Yuan, Renliang Sun, Ming Yin, Boyuan Zheng, Zhenzhu Yang, Yibo Liu, Wenhao Huang,  
[Huan Sun\*](https://web.cse.ohio-state.edu/~sun.397/),   [Yu Su\*†](https://ysu1989.github.io/),   [Wenhu Chen\*†](https://wenhuchen.github.io/)

**MMMU Team**

\*Core Contributors  
†Corresponding to: [xiangyue.work@gmail.com](mailto:xiangyue.work@gmail.com), [su.809@osu.edu](mailto:su.809@osu.edu), [wenhuchen@uwaterloo.ca](mailto:wenhuchen@uwaterloo.ca)

[arXiv](https://arxiv.org/abs/2311.16502)     [🤗 MMMU-Pro](https://huggingface.co/datasets/MMMU/MMMU_Pro)     [🤗 MMMU](https://huggingface.co/datasets/MMMU/MMMU)     [Code](https://github.com/MMMU-Benchmark/MMMU)     [Leaderboard](https://mmmu-benchmark.github.io/#leaderboard)     [Twitter](https://twitter.com/xiangyue96/status/1729698316554801358)     [Examples](https://mmmu-benchmark.github.io/#examples)

![geometric reasoning](https://mmmu-benchmark.github.io/static/images/overview_mmlu.Jpeg)

Overview of the MMMU dataset. MMMU presents four challenges:
1\) **comprehensiveness**: 11.5K college-level problems across six broad disciplines and 30 college subjects;
2\) highly **heterogeneous** image types;
3\) **interleaved** text and images;
4\) **expert-level** perception and reasoning rooted in deep subject knowledge.

## 🔔News

**‼️\[2026-02-12] We have released the answers for the MMMU test set! You can now evaluate your models on the test set locally! 🎉**

**🔥\[2024-09-05] Introducing [MMMU-Pro](https://arxiv.org/abs/2409.02813), a robust version of MMMU benchmark for multimodal AI evaluation! 🚀**

**🚀\[2024-01-31]: We added Human Expert performance on the [Leaderboard](https://mmmu-benchmark.github.io/#leaderboard)!🌟**

**🔥\[2023-12-04]: ~~Our evaluation server for the test set is now available on [EvalAI](https://eval.ai/web/challenges/challenge-page/2179/overview).~~ We welcome all submissions and look forward to your participation! 😆**

## Introduction

We introduce MMMU: a new benchmark designed to evaluate multimodal models on massive multi-discipline tasks demanding college-level subject knowledge and deliberate reasoning. MMMU includes **11.5K** meticulously collected multimodal questions from college exams, quizzes, and textbooks, covering six core disciplines: Art & Design, Business, Science, Health & Medicine, Humanities & Social Science, and Tech & Engineering. These questions span **30** subjects and **183** subfields, comprising 30 highly heterogeneous image types, such as charts, diagrams, maps, tables, music sheets, and chemical structures. Unlike existing benchmarks, MMMU focuses on advanced perception and reasoning with domain-specific knowledge, challenging models to perform tasks akin to those faced by experts. Our evaluation of 14 open-source LMMs and the proprietary GPT-4V(ision) highlights the substantial challenges posed by MMMU. Even the advanced GPT-4V only achieves a 56% accuracy, indicating significant room for improvement. We believe MMMU will stimulate the community to build next-generation multimodal foundation models towards expert artificial general intelligence.

![algebraic reasoning](https://mmmu-benchmark.github.io/static/images/MMMU_Tracking_Figure.png "width=100%")

# Logo MMMU Benchmark

## Overview

We introduce the Massive Multi-discipline Multimodal Understanding and Reasoning (MMMU) benchmark, a novel benchmark meticulously curated to assess the expert-level multimodal understanding capability of foundation models across a broad scope of tasks. Covering subjects across disciplines, including Art, Business, Health & Medicine, Science, Humanities & Social Science, and Tech & Engineering, and over subfields. The detailed subject coverage and statistics are detailed in the figure. The questions in our benchmark were manually collected by a team of college students (including coauthors) from various disciplines and subjects, drawing from online sources, textbooks, and lecture materials.

![algebraic reasoning](https://mmmu-benchmark.github.io/static/images/mmlu_example.Jpeg)

MMMU is designed to measure three essential skills in LMMs: perception, knowledge, and reasoning. Our aim is to evaluate how well these models can not only perceive and understand information across different modalities but also apply reasoning with subject-specific knowledge to derive the solution.

Our MMMU benchmark introduces key challenges to multimodal foundation models, as detailed in a figure. Among these, we particularly highlight the challenge stemming from the requirement for both expert-level visual perceptual abilities and deliberate reasoning with subject-specific knowledge. This challenge is vividly illustrated through our tasks, which not only demand the processing of various heterogeneous image types but also necessitate a model's adeptness in using domain-specific knowledge to deeply understand both the text and images and to reason. This goes significantly beyond basic visual perception, calling for an advanced approach that integrates advanced multimodal analysis with domain-specific knowledge.

## Comparisons with Existing Benchmarks

To further distinguish the difference between *dataset* and other existing ones, we elaborate the benchmark details in Figure.
From the *breadth* perspective, the prior benchmarks are heavily focused on daily knowledge and common sense.
The covered image format is also limited. Our benchmark aims to cover college-level knowledge with 30 image formats including diagrams,
tables, charts, chemical structures, photos, paintings, geometric shapes, music sheets, medical images, etc.
In the *depth* aspect, the previous benchmarks normally require commonsense knowledge or simple physical or temporal reasoning.
In contrast, our benchmark requires deliberate reasoning with college-level subject knowledge.

![algebraic reasoning](https://mmmu-benchmark.github.io/static/images/compare.Jpeg)

Sampled MMMU examples from each discipline. The questions and images need expert-level knowledge to understand and reason.

## Statistics

![arithmetic reasoning](https://mmmu-benchmark.github.io/static/images/statistics.png "width=40%")

Key statistics of the MMMU benchmark

![arithmetic reasoning](https://mmmu-benchmark.github.io/static/images/image_type_count.png "width=80%")

Distribution of image types in the MMMU dataset

![algebraic reasoning](https://mmmu-benchmark.github.io/static/images/mmmu_subject_distribution.Jpeg "width=95%")

Sampled MMMU examples from each discipline. The questions and images need expert-level knowledge to understand and reason.

![arithmetic reasoning](https://mmmu-benchmark.github.io/static/images/statistics.png "width=40%")

Key statistics of the MMMU benchmark

![arithmetic reasoning](https://mmmu-benchmark.github.io/static/images/image_type_count.png "width=80%")

Distribution of image types in the MMMU dataset

![algebraic reasoning](https://mmmu-benchmark.github.io/static/images/mmmu_subject_distribution.Jpeg "width=95%")

Sampled MMMU examples from each discipline. The questions and images need expert-level knowledge to understand and reason.

![arithmetic reasoning](https://mmmu-benchmark.github.io/static/images/statistics.png "width=40%")

Key statistics of the MMMU benchmark

![arithmetic reasoning](https://mmmu-benchmark.github.io/static/images/image_type_count.png "width=80%")

Distribution of image types in the MMMU dataset

![algebraic reasoning](https://mmmu-benchmark.github.io/static/images/mmmu_subject_distribution.Jpeg "width=95%")

Sampled MMMU examples from each discipline. The questions and images need expert-level knowledge to understand and reason.

# Experiment Results

## Leaderboard

We evaluate various models including LLMs and LMMs.
In each type, we consider both closed- and open-source models.
Our evaluation is conducted under a zero-shot setting to assess the capability of models to generate accurate answers without fine-tuning or few-shot demonstrations on our benchmark.
For all models, we use the default prompt provided by each model for multi-choice or open QA, if available.
If models do not provide prompts for task types in MMMU, we conduct prompt engineering on the validation set and use the most effective prompt for the later zero-shot experiment.

Human Expert Open-Source Proprietary

Click on MMMU-Pro, MMMU (Val) or MMMU (Test) to expand detailed results.

Last updated: 11/10/2026

| Reset                |      |            | MMMU-Pro   | MMMU(Val) | MMMU(Test) |          |              |          |          |                   |                      |             |            |              |          |          |                   |                      |             |
| -------------------- | ---- | ---------- | ---------- | --------- | ---------- | -------- | ------------ | -------- | -------- | ----------------- | -------------------- | ----------- | ---------- | ------------ | -------- | -------- | ----------------- | -------------------- | ----------- |
| Name                 | Size | Date       | Overall    | Vision    | Standard   | Overall  | Art & Design | Business | Science  | Health & Medicine | Human. & Social Sci. | Tech & Eng. | Overall    | Art & Design | Business | Science  | Health & Medicine | Human. & Social Sci. | Tech & Eng. |
| [**Chance Vision 1.5**](https://www.chance.vision/) | \-   | 2026-07-01 | **86.9**\* | **86.1**  | **87.6**   | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| **Human Expert (High)** | \-   | 2024-01-31 | 85.4       | 85.4      | 85.4       | **88.6** | **89.2**     | **90.7** | **90.0** | **87.3**          | **89.2**             | **86.2**    | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-5.4 Thinking w/ tools**](https://openai.com/index/introducing-gpt-5-4/) | \-   | 2026-03-05 | 82.1\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-5.4 Thinking w/o tools**](https://openai.com/index/introducing-gpt-5-4/) | \-   | 2026-03-05 | 81.2\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 3.0 Pro**](https://blog.google/products/gemini/gemini-3/#gemini-3) | \-   | 2025-11-18 | 81.0\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| **Human Expert (Medium)** | \-   | 2024-01-31 | 80.8       | 80.8      | 80.8       | 82.6     | 84.2         | 86.0     | 84.7     | 78.8              | 85.0                 | 79.1        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 3.1 Pro Thinking (High)**](https://deepmind.google/models/gemini/pro/) | \-   | 2026-02-19 | 80.5\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Muse Spark Thinking**](https://ai.meta.com/blog/introducing-muse-spark-msl/) | \-   | 2026-04-08 | 80.4\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-5.2 Thinking w/o Python**](https://openai.com/index/introducing-gpt-5-2/) | \-   | 2025-12-11 | 80.4\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-5.2 Thinking w/o tools**](https://openai.com/index/introducing-gpt-5-2/) | \-   | 2025-12-11 | 79.5\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-5.1 Thinking**](https://openai.com/index/gpt-5-1-for-developers/) | \-   | 2025-11-13 | 79.0\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-5 w/ thinking**](https://openai.com/gpt-5/) | \-   | 2025-08-07 | 78.4\*     | \-        | \-         | 84.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Opus 4.6 w/ tools**](https://www.anthropic.com/news/claude-opus-4-6) | \-   | 2026-02-05 | 77.3\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemma 4 31B**](https://deepmind.google/models/gemma/gemma-4/) | 31B  | 2026-04-02 | 76.9\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**o3**](https://openai.com/index/introducing-o3-and-o4-mini/) | \-   | 2025-04-16 | 76.4\*     | \-        | \-         | 82.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-5.1**](https://openai.com/index/gpt-5-1-for-developers/) | \-   | 2025-11-13 | 76.0\*     | \-        | \-         | 85.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Sonnet 4.6 w/ tools**](https://www.anthropic.com/news/claude-sonnet-4-6) | \-   | 2026-02-17 | 75.6\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Sonnet 4.6 w/o tools**](https://www.anthropic.com/news/claude-sonnet-4-6) | \-   | 2026-02-17 | 74.5\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Opus 4.6 w/o tools**](https://www.anthropic.com/news/claude-opus-4-6) | \-   | 2026-02-05 | 73.9\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Opus 4.5**](https://www.anthropic.com/news/claude-opus-4-5) | \-   | 2025-11-24 | 73.9\*     | \-        | \-         | 80.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemma 4 26B A4B**](https://deepmind.google/models/gemma/gemma-4/) | 26B  | 2026-04-02 | 73.8\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| **Human Expert (Low)** | \-   | 2024-01-31 | 73.0       | 73.0      | 73.0       | 76.2     | 80.8         | 78.0     | 78.0     | 73.3              | 74.2                 | 74.3        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**dots.vlm1**](https://github.com/rednote-hilab/dots.vlm1) | 37B  | 2025-08-05 | 70.1\*     | \-        | \-         | 80.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Sonnet 4.5**](https://www.anthropic.com/news/claude-sonnet-4-5) | \-   | 2025-09-29 | 68.9\*     | \-        | \-         | 77.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Qwen3-VL 235B-A22B**](https://qwen.ai/blog?id=99f0335c4ad9ff6153e517418d48535ab6d8afef&from=research.latest-advancements-list) | 22B  | 2025-09-22 | 68.1\*     | \-        | \-         | 78.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 2.5 Pro 05-06**](https://deepmind.google/technologies/gemini/pro/) | \-   | 2025-05-06 | 68.0\*     | \-        | \-         | 79.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Seed 1.5-VL Thinking**](https://seed.bytedance.com/en/tech/seed1_5_vl) | 20B  | 2025-05-13 | 67.6\*     | \-        | \-         | 77.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Seed 1.6-Thinking**](https://seed.bytedance.com/en/seed1_6) | 20B  | 2025-06-25 | 66.4\*     | \-        | \-         | 74.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GLM-4.5V w/ Thinking**](https://docs.z.ai/guides/vlm/glm-4.5v) | 12B  | 2025-08-11 | 65.2\*     | \-        | \-         | 75.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Sonnet 4.5 w/o tools**](https://www.anthropic.com/news/claude-sonnet-4-5) | \-   | 2025-09-29 | 63.4\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-5 w/o thinking**](https://openai.com/gpt-5/) | \-   | 2025-08-07 | 62.7\*     | \-        | \-         | 74.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Seed 1.5-VL**](https://seed.bytedance.com/en/tech/seed1_5_vl) | 20B  | 2025-05-13 | 59.9\*     | \-        | \-         | 73.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GLM-4.1V w/ Thinking**](https://arxiv.org/abs/2507.01006) | 9B   | 2025-07-01 | 57.1\*     | \-        | \-         | 68.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Skywork-R1V3-38B**](https://huggingface.co/Skywork/Skywork-R1V3-38B) | 38B  | 2025-07-05 | 55.4\*     | \-        | \-         | 76.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemma 4 E4B**](https://deepmind.google/models/gemma/gemma-4/) | 4B   | 2026-04-02 | 52.6\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-4o (0513)**](https://openai.com/index/hello-gpt-4o/) | \-   | 2024-05-13 | 51.9       | 49.7      | 54.0       | 69.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude 3.5 Sonnet**](https://www.anthropic.com/news/claude-3-5-sonnet) | \-   | 2024-06-20 | 51.5       | 48.0      | 55.0       | 68.3     | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL2.5-78B**](https://huggingface.co/OpenGVLab/InternVL2_5-78B) | 78B  | 2024-12-05 | 48.6\*     | 45.9      | 51.4       | 70.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 61.8\*     | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 1.5 Pro (0801)**](https://deepmind.google/technologies/gemini/pro/) | \-   | 2024-08-01 | 46.9       | 44.4      | 49.4       | 65.8     | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Qwen2-VL-72B**](https://github.com/QwenLM/Qwen2-VL) | 72B  | 2024-08-29 | 46.2       | 43.3      | 49.2       | 64.5     | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Qwen2.5-VL 72B**](https://arxiv.org/pdf/2502.13923) | 72B  | 2025-02-19 | 46.2\*     | \-        | \-         | 64.5\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL2.5-38B**](https://huggingface.co/OpenGVLab/InternVL2_5-38B) | 38B  | 2024-12-05 | 46.0\*     | 44.0      | 48.0       | 63.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 57.6\*     | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemma 4 E2B**](https://deepmind.google/models/gemma/gemma-4/) | 2B   | 2026-04-02 | 44.2\*     | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**EVLM-KTO**](https://arxiv.org/abs/2412.10566) | 7B   | 2024-12-13 | 43.8\*     | \-        | \-         | 53.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 1.5 Pro (0523)**](https://storage.googleapis.com/deepmind-media/gemini/gemini_v1_5_report.pdf) | \-   | 2024-05-23 | 43.5       | 40.5      | 46.5       | 62.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**MiMo-VL 7B-RL**](https://github.com/XiaomiMiMo/MiMo-VL) | 7B   | 2025-06-04 | 43.3\*     | 40.3      | 46.2       | 66.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**MiMo-VL 7B-SFT**](https://github.com/XiaomiMiMo/MiMo-VL) | 7B   | 2025-06-04 | 42.3\*     | 39.4      | 45.2       | 64.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL2-Llama3-76B**](https://huggingface.co/OpenGVLab/InternVL2-Llama3-76B) | 76B  | 2024-07-04 | 40.0       | 38.0      | 41.9       | 58.3\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Llama 3.2 90B**](https://ai.meta.com/blog/llama-3-2-connect-2024-vision-edge-mobile-devices/) | 90B  | 2024-09-25 | 39.5\*     | 33.8      | 45.2       | 60.3\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Qwen2.5-VL 7B**](https://arxiv.org/pdf/2502.13923) | 7B   | 2025-02-19 | 38.3\*     | \-        | \-         | 58.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-4o mini**](https://openai.com/index/gpt-4o-mini-advancing-cost-efficient-intelligence/) | \-   | 2024-07-18 | 37.6       | 35.2      | 39.9       | 59.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL2.5-26B**](https://huggingface.co/OpenGVLab/InternVL2_5-26B) | 26B  | 2024-12-05 | 37.1\*     | 32.6      | 41.6       | 60.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 51.8\*     | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL2.5-8B**](https://huggingface.co/OpenGVLab/InternVL2_5-8B) | 8B   | 2024-12-05 | 34.3\*     | 30.4      | 38.2       | 56.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 48.9\*     | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL2-40B**](https://huggingface.co/OpenGVLab/InternVL2-40B) | 40B  | 2024-07-04 | 34.2       | 32.1      | 36.3       | 55.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**NVILA**](https://github.com/NVlabs/VILA) | 15B  | 2024-11-20 | 33.7\*     | 28.6      | 38.7       | 58.7\*   | 65.8         | 62.7     | 50.0     | 61.3              | 74.2                 | 47.1        | 51.8\*     | 63.2         | 54.6     | 42.9     | 57.0              | 73.7                 | 42.7        |
| [**Qwen2.5-VL 3B**](https://arxiv.org/pdf/2502.13923) | 3B   | 2025-02-19 | 31.6\*     | \-        | \-         | 53.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-OneVision-72B**](https://huggingface.co/llava-hf/llava-onevision-qwen2-72b-ov-hf) | 72B  | 2024-08-06 | 31.0       | 24.0      | 38.0       | 56.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL2-8B**](https://huggingface.co/OpenGVLab/InternVL2-8B) | 8B   | 2024-07-04 | 29.0       | 25.4      | 32.5       | 51.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Llama 3.2 11B**](https://ai.meta.com/blog/llama-3-2-connect-2024-vision-edge-mobile-devices/) | 11B  | 2024-09-25 | 28.4\*     | 23.7      | 33.0       | 50.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**MiniCPM-V 2.6**](https://huggingface.co/openbmb/MiniCPM-V-2_6) | 8B   | 2024-08-06 | 27.2       | 24.2      | 30.2       | 49.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**MAmmoTH-VL-8B**](https://mammoth-vl.github.io/) | 8B   | 2024-12-08 | 25.3\*     | \-        | \-         | 50.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LlaVA-NEXT-72B**](https://huggingface.co/llava-hf/llava-next-72b-hf) | 72B  | 2024-01-30 | 25.1       | 19.2      | 31.0       | 49.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-OneVision-7B**](https://huggingface.co/llava-hf/llava-onevision-qwen2-7b-ov-hf) | 7B   | 2024-08-06 | 24.1       | 18.7      | 29.5       | 48.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-NEXT-34B**](https://llava-vl.github.io/blog/2024-01-30-llava-1-6/) | 34B  | 2024-01-30 | 23.8       | 17.2      | 30.3       | 48.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 44.7\*     | 58.5         | 39.9     | 36.0     | 51.2              | 70.2                 | 36.3        |
| [**InternVL2.5-2B**](https://huggingface.co/OpenGVLab/InternVL2_5-2B) | 2B   | 2024-12-05 | 23.7\*     | 20.1      | 27.3       | 43.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 38.2\*     | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Idefics3-8B-Llama3**](https://huggingface.co/HuggingFaceM4/Idefics3-8B-Llama3) | 8B   | 2024-08-22 | 22.9       | 15.6      | 30.1       | 46.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Phi-3.5-Vision**](https://huggingface.co/microsoft/Phi-3-vision-128k-instruct) | \-   | 2024-05-21 | 19.7       | 13.1      | 26.3       | 43.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**MiniCPM-Llama3-V 2.5**](https://huggingface.co/openbmb/MiniCPM-Llama3-V-2_5) | 8.5B | 2024-05-20 | 19.6       | 14.5      | 24.6       | 45.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL2.5-1B**](https://huggingface.co/OpenGVLab/InternVL2_5-1B) | 1B   | 2024-12-05 | 19.4\*     | 15.5      | 23.3       | 40.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 35.8\*     | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-NeXT-13B**](https://huggingface.co/llava-hf/llava-v1.6-vicuna-13b-hf) | 13B  | 2024-01-30 | 17.2       | 14.5      | 19.8       | 36.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-NeXT-mistral-7B**](https://huggingface.co/llava-hf/llava-v1.6-mistral-7b-hf) | 7B   | 2024-01-30 | 17.0       | 14.6      | 19.4       | 35.3\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-NeXT-Vicuna-7B**](https://huggingface.co/llava-hf/llava-v1.6-vicuna-7b-hf) | 7B   | 2024-01-30 | 16.1       | 13.4      | 18.8       | 35.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| **Random Choice**    | \-   | 2023-11-27 | 12.6       | 12.4      | 12.8       | 22.1     | 29.2         | 24.7     | 18.0     | 20.7              | 20.0                 | 21.4        | 25.8       | 26.7         | 28.4     | 24.0     | 24.4              | 25.2                 | 26.5        |
| **Frequent Choice**  | \-   | 2023-11-27 | 12.1       | 12.1      | 12.1       | 26.8     | 23.3         | 29.3     | 27.3     | 30.0              | 25.8                 | 24.8        | 23.9       | 24.1         | 24.9     | 21.6     | 25.3              | 22.8                 | 24.8        |
| [**o4-mini**](https://openai.com/index/introducing-o3-and-o4-mini/) | \-   | 2025-04-16 | \-         | \-        | \-         | 81.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**o1**](https://openai.com/index/introducing-openai-o1-preview/) | \-   | 2024-09-12 | \-         | \-        | \-         | 78.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT‑4.5**](https://mmmu-benchmark.github.io/GPT4.5) | \-   | 2025-02-28 | \-         | \-        | \-         | 74.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-4o (1120)**](https://openai.com/index/hello-gpt-4o/) | \-   | 2024-11-20 | \-         | \-        | \-         | 70.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Opus 4.1**](https://www.anthropic.com/news/claude-opus-4-1) | \-   | 2025-08-05 | \-         | \-        | \-         | 77.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Sonnet 4**](https://www.anthropic.com/news/claude-4) | \-   | 2025-05-23 | \-         | \-        | \-         | 74.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude Opus 4**](https://www.anthropic.com/news/claude-4) | \-   | 2025-05-23 | \-         | \-        | \-         | 76.5\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude 3.7 Sonnet**](https://www.anthropic.com/claude/sonnet) | \-   | 2025-02-24 | \-         | \-        | \-         | 75.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Grok 3 Beta**](https://x.ai/news/grok-3) | \-   | 2025-02-19 | \-         | \-        | \-         | 78.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 2.0 Flash-Lite**](https://deepmind.google/technologies/gemini/) | \-   | 2025-02-05 | \-         | \-        | \-         | 68.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 2.0 Flash**](https://deepmind.google/technologies/gemini/) | \-   | 2025-02-05 | \-         | \-        | \-         | 71.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 2.0 Pro**](https://deepmind.google/technologies/gemini/) | \-   | 2025-02-05 | \-         | \-        | \-         | 72.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 2.5 Pro Deep-Think**](https://deepmind.google/technologies/gemini/pro/) | \-   | 2025-05-20 | \-         | \-        | \-         | 84.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 2.5 Flash 05-20**](https://deepmind.google/models/gemini/flash/) | \-   | 2025-05-20 | \-         | \-        | \-         | 79.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Qianfan-VL-3B**](https://baidubce.github.io/Qianfan-VL/index_en.html) | 3B   | 2025-09-16 | \-         | \-        | \-         | 46.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Qianfan-VL-8B**](https://baidubce.github.io/Qianfan-VL/index_en.html) | 8B   | 2025-09-16 | \-         | \-        | \-         | 47.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Qianfan-VL-70B**](https://baidubce.github.io/Qianfan-VL/index_en.html) | 70B  | 2025-09-16 | \-         | \-        | \-         | 58.3\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Intern-S1**](https://github.com/InternLM/Intern-S1/) | 22B  | 2025-08-04 | \-         | \-        | \-         | 77.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL2-Pro**](https://internvl.github.io/blog/2024-07-02-InternVL-2.0/) | \-   | 2024-07-04 | \-         | \-        | \-         | 62.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 55.7       | 67.4         | 52.4     | 48.3     | 63.2              | 78.0                 | 46.6        |
| [**Gemini 1.0 Ultra**](https://deepmind.google/technologies/gemini/#introduction) | \-   | 2023-12-06 | \-         | \-        | \-         | 59.4\*   | 70.0         | 56.7     | 48.0     | 67.3              | 78.3                 | 47.1        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude 3 Opus**](https://www.anthropic.com/news/claude-3-family) | \-   | 2024-03-05 | \-         | \-        | \-         | 59.4\*   | 67.5         | 67.2     | 48.9     | 61.1              | 70.0                 | 50.6        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**GPT-4V(ision) (Playground)**](https://openai.com/contributions/gpt-4v) | \-   | 2023-11-27 | \-         | \-        | \-         | 56.8     | 65.8         | 59.3     | 54.7     | 64.7              | 72.5                 | 36.7        | 56.1       | 65.5         | 65.5     | 49.2     | 63.3              | 76.3                 | 41.5        |
| [**KiQ-v0**](https://uark-cviu.github.io/projects/papers/BiMax.pdf) | \-   | 2025-08-31 | \-         | \-        | \-         | 72.6     | 75.8         | 81.3     | 64.0     | 74.0              | 80.8                 | 64.8        | 65.9       | 64.6         | **78.3** | 62.7     | 68.3              | 72.1                 | **59.3**    |
| [**iMed-6 Thoth**](https://arxiv.org/abs/2503.21836) | \-   | 2026-11-10 | \-         | \-        | \-         | 68.7\*   | 76.7         | 62.7     | 68.0     | 76.7              | 81.7                 | 55.7        | **66.2**\* | **72.6**     | 61.7     | **66.3** | **74.9**          | **86.3**             | 53.4        |
| [**iMed-6 Aegis**](https://arxiv.org/abs/2503.21836) | \-   | 2026-11-10 | \-         | \-        | \-         | 67.1\*   | 69.2         | 63.3     | 72.0     | 74.7              | 81.7                 | 51.4        | 62.3\*     | 70.9         | 57.4     | 61.5     | 71.1              | 83.6                 | 49.1        |
| [**Reka Core**](https://publications.reka.ai/reka-core-tech-report.pdf) | \-   | 2024-04-23 | \-         | \-        | \-         | 56.3\*   | 75.9         | 47.3     | 49.3     | 58.0              | 75.0                 | 44.2        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-Critic-R1**](https://arxiv.org/pdf/2509.00676) | 7B   | 2025-08-30 | \-         | \-        | \-         | 69.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-Critic-R1+**](https://arxiv.org/pdf/2509.00676) | 7B   | 2025-08-30 | \-         | \-        | \-         | 71.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 1.5 Flash**](https://storage.googleapis.com/deepmind-media/gemini/gemini_v1_5_report.pdf) | \-   | 2024-05-23 | \-         | \-        | \-         | 56.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**SenseChat-Vision-0423-Preview**](https://platform.sensenova.cn/doc?path=/model/mllm.md) | \-   | 2024-04-23 | \-         | \-        | \-         | 54.6\*   | 66.7         | 54.0     | 45.3     | 53.3              | 75.0                 | 43.8        | 50.3\*     | 62.8         | 44.1     | 42.3     | 55.7              | 74.7                 | 43.5        |
| [**Reka Flash**](https://reka.ai/reka-flash-an-efficient-and-capable-multimodal-language-model/) | \-   | 2024-04-23 | \-         | \-        | \-         | 53.3\*   | 61.7         | 42.7     | 47.3     | 59.3              | 74.2                 | 44.3        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Claude 3 Sonnet**](https://www.anthropic.com/news/claude-3-family) | \-   | 2024-03-05 | \-         | \-        | \-         | 53.1\*   | 61.7         | 58.2     | 37.1     | 57.1              | 68.7                 | 45.0        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**HPT Pro**](https://huggingface.co/HyperGAI) | \-   | 2024-03-16 | \-         | \-        | \-         | 52.0\*   | 66.7         | 43.3     | 42.7     | 50.7              | 72.5                 | 43.8        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL-Chat-V1.2**](https://github.com/OpenGVLab/InternVL/) | \-   | 2024-02-22 | \-         | \-        | \-         | 51.6\*   | 62.5         | 40.7     | 39.3     | 58.7              | 70.0                 | 46.2        | 46.2\*     | 62.4         | 37.6     | 37.9     | 49.7              | 70.1                 | 40.8        |
| [**Qwen-VL-MAX**](https://github.com/QwenLM/Qwen-VL/tree/master) | \-   | 2024-01-27 | \-         | \-        | \-         | 51.4\*   | 72.5         | 43.3     | 40.0     | 58.0              | 69.2                 | 38.6        | 46.8\*     | 64.1         | 39.8     | 36.3     | 52.5              | 70.3                 | 40.7        |
| [**Skywork-VL**](https://www.kunlun.com/en/) | \-   | 2024-05-30 | \-         | \-        | \-         | 51.4\*   | 66.7         | 41.3     | 38.7     | 55.3              | 68.3                 | 46.7        | 46.2\*     | 61.3         | 39.6     | 36.6     | 50.8              | 71.6                 | 40.2        |
| [**Claude 3 Haiku**](https://www.anthropic.com/news/claude-3-family) | \-   | 2024-03-05 | \-         | \-        | \-         | 50.2\*   | 60.8         | 52.5     | 37.1     | 52.3              | 66.0                 | 41.5        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Adept Fuyu-Heavy**](https://www.adept.ai/blog/adept-fuyu-heavy) | \-   | 2024-01-31 | \-         | \-        | \-         | 48.3\*   | 53.4         | 46.3     | 33.7     | 51.3              | 72.2                 | 44.0        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemini 1.0 Pro**](https://deepmind.google/technologies/gemini/#introduction) | \-   | 2023-12-06 | \-         | \-        | \-         | 47.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| **Marco-VL-Plus**    | \-   | 2024-03-09 | \-         | \-        | \-         | 46.2\*   | 60.8         | 37.3     | 35.3     | 48.7              | 69.2                 | 37.1        | 44.3\*     | 57.4         | 34.7     | 38.5     | 48.7              | 72.2                 | 36.7        |
| [**Yi-VL-34B**](https://huggingface.co/01-ai/Yi-VL-34B) | 34B  | 2023-12-31 | \-         | \-        | \-         | 45.9\*   | 59.2         | 36.0     | 33.3     | 51.3              | 62.5                 | 41.0        | 41.5\*     | 56.0         | 33.3     | 32.9     | 45.9              | 66.5                 | 36.0        |
| [**Qwen-VL-PLUS**](https://github.com/QwenLM/Qwen-VL?tab=readme-ov-file#qwen-vl-plus) | \-   | 2023-12-15 | \-         | \-        | \-         | 45.2\*   | 60.0         | 35.3     | 37.3     | 46.7              | 65.8                 | 36.7        | 40.8\*     | 59.8         | 34.5     | 32.8     | 43.7              | 65.4                 | 32.9        |
| [**HPT Air**](https://huggingface.co/HyperGAI) | \-   | 2024-03-16 | \-         | \-        | \-         | 44.0\*   | 63.3         | 31.3     | 34.7     | 45.3              | 59.2                 | 42.9        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Bunny-8B**](https://huggingface.co/BAAI/Bunny-v1_1-Llama-3-8B-V) | 8B   | 2024-06-25 | \-         | \-        | \-         | 43.3\*   | 62.5         | 32.7     | 30.7     | 43.3              | 60.8                 | 39.0        | 39.0\*     | 56.4         | 30.6     | 30.9     | 43.3              | 60.7                 | 33.2        |
| [**InternLM-XComposer2-VL**](https://github.com/InternLM/InternLM-XComposer) | \-   | 2024-01-22 | \-         | \-        | \-         | 43.0\*   | 60.0         | 34.0     | 34.7     | 46.0              | 62.5                 | 32.4        | 38.2\*     | 56.8         | 32.8     | 30.1     | 39.8              | 60.7                 | 31.8        |
| [**Reka Edge**](https://www.reka.ai/) | \-   | 2024-04-23 | \-         | \-        | \-         | 42.8\*   | 52.5         | 36.0     | 42.7     | 41.3              | 59.2                 | 33.8        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Bunny-4B**](https://huggingface.co/BAAI/Bunny-v1_1-4B) | 4B   | 2024-06-25 | \-         | \-        | \-         | 41.4\*   | 60.0         | 36.7     | 29.3     | 40.7              | 61.7                 | 31.9        | 38.4\*     | 54.2         | 31.9     | 32.4     | 40.4              | 60.2                 | 31.7        |
| **Weitu-VL-1.0-15B** | 15B  | 2024-04-01 | \-         | \-        | \-         | \-       | \-           | \-       | \-       | \-                | \-                   | \-          | 38.4\*     | 56.5         | 30.5     | 31.1     | 38.4              | 59.0                 | 34.2        |
| **Marco-VL**         | \-   | 2024-01-16 | \-         | \-        | \-         | 41.2\*   | 57.5         | 30.0     | 28.0     | 45.3              | 65.8                 | 32.4        | 40.4\*     | 56.4         | 31.0     | 31.0     | 46.9              | 66.5                 | 33.8        |
| [**OmniLMM-12B**](https://huggingface.co/openbmb/OmniLMM-12B) | 12B  | 2024-02-07 | \-         | \-        | \-         | 41.1\*   | 58.3         | 34.0     | 27.3     | 44.0              | 62.5                 | 31.9        | 37.8\*     | 55.0         | 30.7     | 28.0     | 40.4              | 57.6                 | 34.4        |
| [**InfiMM-Zephyr-7B**](https://huggingface.co/Infi-MM/infimm-zephyr) | 7B   | 2024-01-18 | \-         | \-        | \-         | 39.4\*   | 55.8         | 28.0     | 33.3     | 42.7              | 59.2                 | 29.0        | 35.5\*     | 50.0         | 29.6     | 28.2     | 37.5              | 54.6                 | 31.1        |
| [**Yi-VL-6B**](https://huggingface.co/01-ai/Yi-VL-6B) | 6B   | 2024-01-23 | \-         | \-        | \-         | 39.1\*   | 52.5         | 30.7     | 31.3     | 38.0              | 53.3                 | 35.7        | 37.8\*     | 53.3         | 30.3     | 30.0     | 39.3              | 58.4                 | 34.1        |
| [**InternVL-Chat-V1.1**](https://github.com/OpenGVLab/InternVL/) | \-   | 2024-01-24 | \-         | \-        | \-         | 39.1\*   | 56.7         | 34.7     | 31.3     | 39.3              | 57.5                 | 27.1        | 35.3\*     | 53.6         | 31.7     | 28.2     | 36.5              | 56.3                 | 28.0        |
| [**Math-LLaVA-13B**](https://arxiv.org/abs/2406.17294) | 13B  | 2024-06-25 | \-         | \-        | \-         | 38.3\*   | 53.3         | 24.7     | 30.7     | 38.7              | 58.3                 | 33.3        | 34.6\*     | 50.4         | 27.8     | 28.2     | 35.4              | 55.5                 | 29.3        |
| [**Bunny-3B**](https://github.com/BAAI-DCAI/Bunny) | 3B   | 2024-02-13 | \-         | \-        | \-         | 38.2\*   | 49.2         | 30.7     | 30.7     | 40.7              | 45.0                 | 37.1        | 33.0\*     | 44.2         | 29.5     | 26.8     | 34.5              | 50.6                 | 28.7        |
| [**SVIT**](https://arxiv.org/abs/2307.04087) | \-   | 2023-12-26 | \-         | \-        | \-         | 38.0\*   | 52.5         | 27.3     | 28.0     | 42.0              | 51.7                 | 33.8        | 34.1\*     | 48.8         | 28.0     | 26.8     | 35.5              | 50.9                 | 30.7        |
| [**MiniCPM-V**](https://huggingface.co/openbmb/MiniCPM-V) | \-   | 2024-02-01 | \-         | \-        | \-         | 37.2\*   | 55.8         | 33.3     | 28.0     | 32.7              | 58.3                 | 27.1        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**MiniCPM-V 2.0**](https://huggingface.co/openbmb/MiniCPM-V-2) | \-   | 2024-04-12 | \-         | \-        | \-         | 37.1\*   | 63.3         | 28.7     | 30.0     | 30.0              | 56.7                 | 27.1        | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-1.5-13B**](https://llava-vl.github.io/) | 13B  | 2023-11-27 | \-         | \-        | \-         | 36.4     | 51.7         | 22.7     | 29.3     | 38.7              | 53.3                 | 31.4        | 33.6       | 49.7         | 28.2     | 25.9     | 34.9              | 54.7                 | 28.3        |
| [**Emu2-Chat**](https://arxiv.org/abs/2312.13286) | \-   | 2023-12-24 | \-         | \-        | \-         | 36.3\*   | 55.0         | 30.0     | 28.7     | 28.7              | 46.7                 | 35.2        | 34.1\*     | 50.6         | 27.7     | 28.0     | 32.4              | 50.3                 | 31.3        |
| [**Qwen-VL-7B-Chat**](https://arxiv.org/abs/2308.12966) | \-   | 2023-11-27 | \-         | \-        | \-         | 35.9     | 51.7         | 29.3     | 29.3     | 33.3              | 45.0                 | 32.9        | 32.9       | 47.6         | 29.8     | 25.6     | 33.6              | 45.3                 | 30.2        |
| [**InstructBLIP-T5-XXL**](https://arxiv.org/abs/2305.06500) | \-   | 2023-11-27 | \-         | \-        | \-         | 35.7     | 44.2         | 24.0     | 30.7     | 35.3              | 49.2                 | 35.2        | 33.8       | 48.5         | 30.6     | 27.6     | 33.6              | 49.8                 | 29.4        |
| [**BLIP-2 FLAN-T5-XXL**](https://arxiv.org/abs/2301.12597) | \-   | 2023-11-27 | \-         | \-        | \-         | 35.4     | 41.7         | 30.0     | 34.7     | 32.0              | 50.8                 | 30.0        | 34.0       | 49.2         | 28.6     | 27.3     | 33.7              | 51.5                 | 30.3        |
| [**BLIP-2 FLAN-T5-XL**](https://arxiv.org/abs/2301.12597) | \-   | 2023-11-27 | \-         | \-        | \-         | 34.4     | 44.2         | 26.7     | 30.7     | 35.3              | 50.0                 | 27.6        | 31.0       | 43.0         | 25.6     | 25.1     | 31.8              | 48.0                 | 27.7        |
| [**InstructBLIP-T5-XL**](https://arxiv.org/abs/2305.06500) | \-   | 2023-11-27 | \-         | \-        | \-         | 32.9     | 40.0         | 28.0     | 32.7     | 28.7              | 47.5                 | 27.1        | 30.6       | 43.3         | 25.2     | 25.2     | 29.3              | 45.7                 | 28.5        |
| [**SPHINX**](https://arxiv.org/abs/2311.07575) | \-   | 2023-12-26 | \-         | \-        | \-         | 32.9\*   | 48.3         | 24.7     | 26.7     | 30.7              | 50.0                 | 26.2        | 32.9\*     | 50.8         | 27.2     | 25.3     | 34.1              | 51.2                 | 27.8        |
| [**mPLUG-OWL2**](https://arxiv.org/abs/2311.04257) | \-   | 2023-12-04 | \-         | \-        | \-         | 32.7\*   | 45.8         | 24.7     | 22.7     | 32.0              | 45.8                 | 31.0        | 32.1\*     | 48.5         | 25.6     | 24.9     | 32.8              | 46.7                 | 29.5        |
| [**Gemini Nano2**](https://deepmind.google/technologies/gemini/#introduction) | \-   | 2023-12-06 | \-         | \-        | \-         | 32.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Otter**](https://arxiv.org/abs/2305.03726) | \-   | 2023-11-27 | \-         | \-        | \-         | 32.2     | 37.5         | 24.0     | 34.7     | 30.7              | 41.7                 | 29.0        | 29.1       | 37.4         | 24.0     | 24.1     | 29.6              | 35.9                 | 30.1        |
| [**CogVLM**](https://arxiv.org/abs/2311.03079) | \-   | 2023-11-27 | \-         | \-        | \-         | 32.1     | 40.8         | 25.3     | 28.0     | 32.0              | 45.0                 | 27.6        | 30.1       | 37.9         | 25.6     | 25.1     | 31.2              | 41.5                 | 28.9        |
| [**LLaMA-Adapter2-7B**](https://arxiv.org/abs/2304.15010) | 7B   | 2023-11-27 | \-         | \-        | \-         | 29.8     | 29.2         | 25.3     | 30.7     | 30.7              | 33.3                 | 30.0        | 27.7       | 35.2         | 25.4     | 25.6     | 30.0              | 29.1                 | 25.7        |
| [**OpenFlamingo2-9B**](https://arxiv.org/abs/2308.01390) | 9B   | 2023-11-27 | \-         | \-        | \-         | 28.7     | 40.0         | 28.0     | 23.3     | 27.3              | 30.8                 | 26.2        | 26.3       | 31.6         | 23.5     | 26.3     | 26.3              | 27.9                 | 25.1        |
| [**Adept Fuyu-8B**](https://www.adept.ai/blog/fuyu-8b) | 8B   | 2023-11-27 | \-         | \-        | \-         | 27.9     | 36.7         | 32.0     | 22.0     | 28.0              | 32.5                 | 21.4        | 27.3       | 29.9         | 27.0     | 25.6     | 27.0              | 32.5                 | 26.4        |
| [**MiniGPT4-Vicuna-13B**](https://minigpt-4.github.io/) | 13B  | 2023-11-27 | \-         | \-        | \-         | 26.8     | 29.2         | 21.3     | 28.7     | 30.7              | 29.2                 | 23.8        | 27.6       | 30.2         | 27.0     | 26.2     | 26.9              | 30.9                 | 27.2        |
| [**Kosmos2**](https://arxiv.org/abs/2306.14824) | \-   | 2023-11-27 | \-         | \-        | \-         | 24.4     | 25.0         | 18.0     | 19.3     | 28.0              | 30.0                 | 26.7        | 26.6       | 28.8         | 23.7     | 26.6     | 27.2              | 26.3                 | 26.8        |
| [**RBDash V1.2**](https://github.com/RBDash-Team/RBDash) | 72B  | 2024-08-21 | \-         | \-        | \-         | 57.7\*   | 68.3         | 52.0     | 53.3     | 59.3              | 75.8                 | 47.1        | 51.2\*     | 64.2         | 47.3     | 44.5     | 57.0              | 74.9                 | 41.8        |
| [**360VL**](https://github.com/360CVGroup/360VL) | 70B  | 2024-05-21 | \-         | \-        | \-         | 50.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 44.3\*     | 59.1         | 36.4     | 36.6     | 49.2              | 70.4                 | 36.9        |
| [**Ovis-Clip-Llama3-8B**](https://github.com/AIDC-AI/Ovis) | 8B   | 2024-06-14 | \-         | \-        | \-         | 48.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 39.0\*     | 54.3         | 33.3     | 31.7     | 42.4              | 63.6                 | 31.4        |
| [**Ovis1.5-Gemma2-9B**](https://github.com/AIDC-AI/Ovis) | 9B   | 2024-06-14 | \-         | \-        | \-         | 49.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemma 3-4B**](https://storage.googleapis.com/deepmind-media/gemma/Gemma3Report.pdf) | 4B   | 2025-03-12 | \-         | \-        | \-         | 48.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemma 3-12B**](https://storage.googleapis.com/deepmind-media/gemma/Gemma3Report.pdf) | 12B  | 2025-03-12 | \-         | \-        | \-         | 59.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Gemma 3-27B**](https://storage.googleapis.com/deepmind-media/gemma/Gemma3Report.pdf) | 27B  | 2025-03-12 | \-         | \-        | \-         | 64.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Kimi-VL-A3B**](https://github.com/MoonshotAI/Kimi-VL) | 16B  | 2025-04-10 | \-         | \-        | \-         | 57.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**NVLM-D 1.0 78B**](https://nvlm-project.github.io/) | 78B  | 2024-09-17 | \-         | \-        | \-         | 59.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 54.6\*     | 66.0         | 49.4     | 47.3     | 60.5              | 77.8                 | 47.0        |
| [**NVLM-H 1.0 78B**](https://nvlm-project.github.io/) | 78B  | 2024-09-17 | \-         | \-        | \-         | 60.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | 53.0\*     | 64.8         | 48.9     | 46.4     | 58.7              | 73.9                 | 45.2        |
| [**Llama 4 Behemoth**](https://ai.meta.com/blog/llama-4-multimodal-intelligence/) | 288B | 2025-04-05 | \-         | \-        | \-         | 76.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Llama 4 Maverick**](https://ai.meta.com/blog/llama-4-multimodal-intelligence/) | 17B  | 2025-04-05 | \-         | \-        | \-         | 73.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Llama 4 Scout**](https://ai.meta.com/blog/llama-4-multimodal-intelligence/) | 17B  | 2025-04-05 | \-         | \-        | \-         | 69.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**TeleMM**](https://cloud.siliconflow.cn/playground/chat/17885302607) | \-   | 2024-11-18 | \-         | \-        | \-         | 61.4\*   | 68.3         | 62.7     | 52.0     | 65.3              | 77.6                 | 51.4        | 58.2\*     | 69.4         | 61.8     | 51.6     | 65.9              | 78.1                 | 45.9        |
| [**QVQ-72B-Preview**](https://qwenlm.github.io/blog/qvq-72b-preview/) | 72B  | 2024-12-25 | \-         | \-        | \-         | 70.3\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**HoVLE**](https://huggingface.co/OpenGVLab/HoVLE) | 2.6B | 2024-12-18 | \-         | \-        | \-         | 33.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**HoVLE (HD)**](https://huggingface.co/OpenGVLab/HoVLE-HD) | 2.6B | 2024-12-18 | \-         | \-        | \-         | 33.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**LLaVA-UHD v2**](https://arxiv.org/pdf/2412.13871) | \-   | 2024-12-21 | \-         | \-        | \-         | 38.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**MetaMorph**](https://tsb0601.github.io/metamorph/) | \-   | 2024-12-19 | \-         | \-        | \-         | 41.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**ILLUME**](https://arxiv.org/pdf/2412.06673) | \-   | 2024-12-09 | \-         | \-        | \-         | 38.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Emu3**](https://emu.baai.ac.cn/about) | 8B   | 2024-09-27 | \-         | \-        | \-         | 31.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**POINTS1.5**](https://github.com/WePOINTS/WePOINTS?tab=readme-ov-file) | 7B   | 2024-12-11 | \-         | \-        | \-         | 53.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**HyViLM**](https://arxiv.org/abs/2412.08378) | 8B   | 2024-12-11 | \-         | \-        | \-         | 41.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Olympus**](https://yuanze-lin.me/Olympus_page/) | 2.7B | 2024-12-12 | \-         | \-        | \-         | 32.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**SynerGen-VL**](https://arxiv.org/abs/2412.09604) | 2.4B | 2024-12-12 | \-         | \-        | \-         | 34.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Show-o**](https://showlab.github.io/Show-o/) | 1.3B | 2024-08-22 | \-         | \-        | \-         | 27.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**DreamPRM-1.5 (GPT-5-mini w/ thinking)**](https://github.com/coder-qicao/DreamPRM-1.5) | \-   | 2025-09-05 | \-         | \-        | \-         | 84.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**MiMo-VL 7B-RL-2508 w/ Thinking**](https://github.com/XiaomiMiMo/MiMo-VL) | 7B   | 2025-08-08 | \-         | \-        | \-         | 70.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**MiMo-VL 7B-RL-2508 w/o Thinking**](https://github.com/XiaomiMiMo/MiMo-VL) | 7B   | 2025-08-08 | \-         | \-        | \-         | 63.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**DeepSeek-VL2**](https://github.com/deepseek-ai/DeepSeek-VL2) | 4.5B | 2024-12-13 | \-         | \-        | \-         | 51.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**DeepSeek-VL2-Small**](https://github.com/deepseek-ai/DeepSeek-VL2) | 2.8B | 2024-12-13 | \-         | \-        | \-         | 48.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**DeepSeek-VL2-Tiny**](https://github.com/deepseek-ai/DeepSeek-VL2) | 1.0B | 2024-12-13 | \-         | \-        | \-         | 40.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Aria**](https://rhymes.ai/blog-details/aria-first-open-multimodal-native-moe-model) | 3.9B | 2024-10-10 | \-         | \-        | \-         | 54.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Spark4.0-Turbo**](https://xinghuo.xfyun.cn/spark) | \-   | 2025-01-22 | \-         | \-        | \-         | 70.4\*   | 71.7         | 76.0     | 62.7     | 78.0              | 85.0                 | 57.6        | 60.3\*     | 67.4         | 66.8     | 53.0     | 68.4              | 80.3                 | 48.6        |
| [**InternVL3-1B**](https://internvl.github.io/blog/2025-04-11-InternVL-3.0/) | 1B   | 2025-04-11 | \-         | \-        | \-         | 43.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL3-2B**](https://internvl.github.io/blog/2025-04-11-InternVL-3.0/) | 2B   | 2025-04-11 | \-         | \-        | \-         | 48.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL3-8B**](https://internvl.github.io/blog/2025-04-11-InternVL-3.0/) | 8B   | 2025-04-11 | \-         | \-        | \-         | 62.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL3-9B**](https://internvl.github.io/blog/2025-04-11-InternVL-3.0/) | 9B   | 2025-04-11 | \-         | \-        | \-         | 57.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL3-14B**](https://internvl.github.io/blog/2025-04-11-InternVL-3.0/) | 14B  | 2025-04-11 | \-         | \-        | \-         | 67.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL3-38B**](https://internvl.github.io/blog/2025-04-11-InternVL-3.0/) | 38B  | 2025-04-11 | \-         | \-        | \-         | 70.1\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**InternVL3-78B**](https://internvl.github.io/blog/2025-04-11-InternVL-3.0/) | 78B  | 2025-04-11 | \-         | \-        | \-         | 72.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Ovis2-1B**](https://github.com/AIDC-AI/Ovis) | 1B   | 2025-03-25 | \-         | \-        | \-         | 36.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Ovis2-2B**](https://github.com/AIDC-AI/Ovis) | 2B   | 2025-03-25 | \-         | \-        | \-         | 45.3\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Ovis2-4B**](https://github.com/AIDC-AI/Ovis) | 4B   | 2025-03-25 | \-         | \-        | \-         | 48.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Ovis2-8B**](https://github.com/AIDC-AI/Ovis) | 8B   | 2025-03-25 | \-         | \-        | \-         | 59.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Ovis2-16B**](https://github.com/AIDC-AI/Ovis) | 16B  | 2025-03-25 | \-         | \-        | \-         | 59.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Ovis2-34B**](https://github.com/AIDC-AI/Ovis) | 34B  | 2025-03-25 | \-         | \-        | \-         | 65.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Cambrian-1-8B**](https://cambrian-mllm.github.io/) | 8B   | 2024-06-27 | \-         | \-        | \-         | 42.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Cambrian-1-13B**](https://cambrian-mllm.github.io/) | 13B  | 2024-06-27 | \-         | \-        | \-         | 40.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Cambrian-1-34B**](https://cambrian-mllm.github.io/) | 34B  | 2024-06-27 | \-         | \-        | \-         | 49.7\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Aquila-VL-2B**](https://huggingface.co/BAAI/Aquila-VL-2B-llava-qwen) | 2B   | 2024-10-25 | \-         | \-        | \-         | 47.4\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Skywork-R1V2-38B**](https://huggingface.co/Skywork/Skywork-R1V2-38B-AWQ) | 38B  | 2025-04-28 | \-         | \-        | \-         | 73.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Skywork-R1V-38B**](https://huggingface.co/Skywork/Skywork-R1V-38B-AWQ) | 38B  | 2025-04-28 | \-         | \-        | \-         | 69.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Eagle2.5-8B**](https://nvlabs.github.io/EAGLE/) | 8B   | 2025-04-21 | \-         | \-        | \-         | 55.8\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**BLIP3-o4B**](https://github.com/JiuhaiChen/BLIP3o) | 4B   | 2025-05-16 | \-         | \-        | \-         | 46.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**BLIP3-o8B**](https://github.com/JiuhaiChen/BLIP3o) | 8B   | 2025-05-16 | \-         | \-        | \-         | 50.6\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Flash-VL-2B-Dynamic**](https://huggingface.co/FlashVL/FlashVL-2B-Dynamic) | 2B   | 2025-05-16 | \-         | \-        | \-         | 42.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Aya-Vision-8B**](https://huggingface.co/CohereLabs/aya-vision-8b) | 8B   | 2025-05-13 | \-         | \-        | \-         | 39.9\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Aya-Vision-32B**](https://huggingface.co/CohereLabs/aya-vision-32b) | 32B  | 2025-05-13 | \-         | \-        | \-         | 45.11\*  | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Mogao-7B**](https://arxiv.org/abs/2505.05472) | 8B   | 2025-05-08 | \-         | \-        | \-         | 44.2\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Nova Premier**](https://www.amazon.science/publications/amazon-nova-premier-technical-report-and-model-card) | \-   | 2025-04-30 | \-         | \-        | \-         | 68.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**Nova Pro**](https://www.amazon.science/publications/amazon-nova-premier-technical-report-and-model-card) | \-   | 2025-04-30 | \-         | \-        | \-         | 62.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**SpaRE-2B**](https://arxiv.org/abs/2504.20648) | 2B   | 2025-04-29 | \-         | \-        | \-         | 40.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |
| [**SpaRE-7B**](https://arxiv.org/abs/2504.20648) | 7B   | 2025-04-29 | \-         | \-        | \-         | 51.0\*   | \-           | \-       | \-       | \-                | \-                   | \-          | \-         | \-           | \-       | \-       | \-                | \-                   | \-          |

Overall results of different models on the MMMU leaderboard. The best-performing model in each category is **in-bold**, and the second best is underlined. \*: results provided by the authors.

## Different Image Types

We compare the performance of various models across top frequent image types.
Across all types, GPT-4V consistently outperforms the other models by a huge margin.
Open-source models demonstrate relatively strong performance in categories like Photos and Paintings, which are more frequently seen during training.
However, for less common image categories like Geometric shapes, Music sheets and Chemical structures, all models obtain very low scores (some are close to random guesses).
This indicates that the existing models are generalizing poorly towards these image types.

Adept Fuyu-8B Qwen-VL-7B-Chat LLaVA-1.5-13B InstructBLIP-T5-XXL BLIP-2 FLAN-T5-XXL Yi-VL-34B LLaVA-1.6-34B InternVL-Chat-V1.2 VILA1.5 GPT-4V

Diagrams (3184)

Tables (2267)

Plots and Charts (840)

Chemical Structures (573)

Photographs (770)

Paintings (453)

Geometric Shapes (336)

Sheet Music (335)

Medical Images (272)

Pathological Images (253)

Microscopic Images (226)

MRI, CT scans, and X-rays (198)

Sketches and Drafts (184)

Maps (170)

Technical Blueprints (162)

Trees and Graphs (146)

Mathematical Notations (133)

Comics and Cartoons (131)

Sculpture (117)

Portraits (91)

Screenshots (70)

Other(60)

Poster(57)

Icons and Symbols (42)

Historical Timelines (30)

3D Renderings (21)

DNA Sequences (20)

Landscapes (16)

Logos and Branding(14)

Advertisements (10)

Selected models' performance on 30 different image types. Note that a single image may have multiple image types.

## Different Difficulty Levels

we compares the performance of selected models across three difficulty levels.
GPT-4V demonstrates a significantly higher proficiency, with a success rate of 76.1%, compared to opensource models in the “Easy” category.
When it comes to the “Medium” category, while the gap narrows, GPT-4V still leads at 55.6%.
The further diminishing performance gap in the “Hard” category across models indicates that as the complexity of tasks increases, the advantage of more advanced models like GPT-4V almost disappears.
This might reflect a current limitation in handling expert-level challenging queries even for the most advanced models.

Click legend to switch the comparison chart.

Result decomposition across question difficulty levels.

## Single Image VS Multiple Image

Click legend to switch the comparison chart.

Result decomposition across single image and multiple image tasks.

## Error Analysis

We delve into the analysis of errors by GPT-4V, a pivotal aspect for understanding its operational capabilities and limitations.
This analysis serves not only to identify the model's current shortcomings but also to guide future enhancements in its design and training.
We meticulously examine 150 randomly sampled error instances from GPT-4V's predictions.
These instances are analyzed by expert annotators who identify the root causes of mispredictions based on their knowledge and the golden explanations if available.
The distribution of these errors is illustrated in Figure, and a selection of 100 notable cases, along with detailed analyses, is included in the Appendix.

![error distribution](https://mmmu-benchmark.github.io/static/images/error_distribution_1.Jpeg "width=25%")

Error distribution over 150 annotated GPT-4V errors.

## Error Examples

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/49.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/50.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/1.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/2.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/3.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/4.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/5.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/6.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/7.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/8.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/9.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/10.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/11.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/12.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/13.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/15.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/16.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/17.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/18.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/19.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/20.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/21.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/22.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/23.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/24.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/25.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/26.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/27.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/28.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/29.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/30.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/31.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/32.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/33.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/34.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/35.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/36.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/37.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/38.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/39.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/40.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/41.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/42.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/43.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/44.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/45.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/46.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/47.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/48.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/49.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/50.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/1.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/2.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/3.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/4.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/5.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/6.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/7.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/8.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/9.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/10.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/11.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/12.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/13.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/15.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/16.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/17.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/18.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/19.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/20.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/21.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/22.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/23.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/24.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/25.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/26.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/27.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/28.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/29.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/30.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/31.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/32.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/33.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/34.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/35.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/36.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/37.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/38.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/39.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/40.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/41.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/42.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/43.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/44.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/45.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/46.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/47.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/48.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/49.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/50.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/error/1.png "width=60%")

## Correct Examples

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/37.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/38.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/1.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/2.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/3.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/4.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/5.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/6.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/7.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/8.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/9.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/10.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/11.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/12.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/14.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/15.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/16.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/17.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/18.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/19.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/20.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/21.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/22.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/23.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/24.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/25.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/26.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/27.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/28.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/29.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/30.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/31.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/32.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/33.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/34.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/35.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/36.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/37.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/38.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/1.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/2.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/3.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/4.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/5.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/6.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/7.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/8.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/9.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/10.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/11.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/12.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/14.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/15.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/16.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/17.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/18.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/19.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/20.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/21.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/22.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/23.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/24.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/25.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/26.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/27.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/28.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/29.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/30.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/31.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/32.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/33.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/34.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/35.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/36.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/37.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/38.png "width=60%")

![grade-lv](https://mmmu-benchmark.github.io/static/images/correct/1.png "width=60%")

## BibTeX

```
@inproceedings{yue2023mmmu,
  title={MMMU: A Massive Multi-discipline Multimodal Understanding and Reasoning Benchmark for Expert AGI},
  author={Xiang Yue and Yuansheng Ni and Kai Zhang and Tianyu Zheng and Ruoqi Liu and Ge Zhang and Samuel Stevens and Dongfu Jiang and Weiming Ren and Yuxuan Sun and Cong Wei and Botao Yu and Ruibin Yuan and Renliang Sun and Ming Yin and Boyuan Zheng and Zhenzhu Yang and Yibo Liu and Wenhao Huang and Huan Sun and Yu Su and Wenhu Chen},
  booktitle={Proceedings of CVPR},
  year={2024},
}
```

This website is website adapted from [Nerfies](https://nerfies.github.io/) and [MathVista](https://mathvista.github.io/), licensed under a [Creative Commons Attribution-ShareAlike 4.0 International License](http://creativecommons.org/licenses/by-sa/4.0/).

