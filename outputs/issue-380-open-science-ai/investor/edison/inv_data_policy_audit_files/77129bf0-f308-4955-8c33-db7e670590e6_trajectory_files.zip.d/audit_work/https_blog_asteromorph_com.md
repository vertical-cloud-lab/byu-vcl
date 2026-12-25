Asteromorph Tech Blog

# Blog.

[![Abstract illustration of pale blue and lavender ribbons twisting through space, with a bundle of thin parallel lines flowing out of them on the right.](https://blog.asteromorph.com/_astro/thumbnail.BHg-B9Pd_OCnao.webp "width=1672 | height=941") ## Talin: A Type-Safe Agent Runtime in Rust Jiho Park · 2026-11-23 A brief introduction to Talin, our type-safe agent runtime in Rust.](https://blog.asteromorph.com/talin/) 

---

[![Title card with the Asteromorph logo and the word AsteroRank over flowing gradients.](https://blog.asteromorph.com/_astro/thumbnail.UTjjPYBu_287n61.webp "width=2000 | height=1125")![Title card with the Asteromorph logo and the word AsteroRank over flowing gradients.](https://blog.asteromorph.com/_astro/thumbnail-dark.Ba7OkfOM_Z1TCwFy.webp "width=2000 | height=1125") ## AsteroRank: Context Reranking for Scientific Search Haneul Choi, Kyungmin Kim · 2026-11-06 We release AsteroRank-Lepton and present AsteroRank-Drachma and AsteroRank-Talent, rerankers built for scientific search. Talent leads BRIGHT, MAIR, BEIR-Science and RCP-nDCG, and we propose context reranking: letting search agents pass their full search intent to the reranker.](https://blog.asteromorph.com/asterorank/) 

---

[![Operon's splitter pipeline expands Good morning, Bonjour, and Buenos días from sentences into words and characters.](https://blog.asteromorph.com/_astro/thumbnail.Bcf9fGM__ZSCMah.webp "width=1600 | height=900")![Operon's splitter pipeline expands Good morning, Bonjour, and Buenos días from sentences into words and characters.](https://blog.asteromorph.com/_astro/thumbnail-dark.C_ZVoKgD_Z1q40KX.webp "width=1600 | height=900") ## Parallelizing Nested Iteration in Pipelines, Made Easy Sungbin Moon · 2026-10-19 We introduce Operon, a Rust-native workflow scheduler with durability and iteration safety. We discuss its design, use cases, and tradeoffs, and we make a case for flat functions to represent multidimensional arrays.](https://blog.asteromorph.com/operon/) 

---

[![Our team members seated behind a table holding the framed IPhO diploma awarded to the "Asteromorph AI Model" for a gold medal, next to the medal in its case.](https://blog.asteromorph.com/_astro/IPhO_Medal.UOY8E9H-_Z1CtdT6.webp "width=4092 | height=2476") ## Winning Gold at the IPhO Donghyun Koh, Eunho Choi, Kyungmin Kim · 2026-08-31 Our agentic system, built on open-weight models, sat the 56th IPhO theory exam live under the same conditions as every other contestant and scored 28.6 out of 30, a gold-medal performance.](https://blog.asteromorph.com/ipho/) 

---

[![Two white circles on a black background, separated by a thin vertical white line: a diffuse, blurred glow on the left and a crisp, sharply defined disc on the right.](https://blog.asteromorph.com/_astro/thumbnail.CvkQ_q73_Z20GB7j.webp "width=1536 | height=864") ## The Prior Suyoung Hwang · 2026-05-28 Everyone talks about models. This is about what we build around them to make AI a genuine participant in science, and why that scaffolding may matter more than any parameter count.](https://blog.asteromorph.com/the-prior/) 

---

[![Bar chart comparing FrontierScience-Research pass rates for tested models in descending order by pass@ep; Thyla 1.0 ranks second at 33.9%, closely trailing GPT-5.4 Pro, while open-weight base models lag further behind.](https://blog.asteromorph.com/_astro/fsr_plot.DLNWpwnh_Z138VYm.webp "width=3840 | height=2160") ## Rivaling Frontier Models with an Open-Weight System on FrontierScience-Research Seunghyun Moon, Johyun Park, Hojin Yoo, Suyoung Hwang · 2026-05-28 We built an open-weight multi-agent system that rivals frontier proprietary models on the most demanding scientific reasoning benchmark available — and the gap it closes has less to do with what the model knows than with how we put it in contact with what it needs to know.](https://blog.asteromorph.com/thyla-1-0-fsr/) 

---

[![Flowchart of a node cycle: a transcript feeds an LLM step, which either runs tool calls to produce the next transcript and loops back, or yields a final answer and terminates.](https://blog.asteromorph.com/_astro/thumbnail.C125YDIk_24rgmv.webp "width=1536 | height=864") ## A New Primitive for Agentic Workflows Jiho Park, Suyoung Hwang · 2026-05-26 The agent loop is a state machine. Our library exposes one step of it as a node: a single LLM call and the tool executions it triggers, with a typed output, a content-addressed cache, and callbacks at named points inside.](https://blog.asteromorph.com/agent-primitive/) 

---

[![The Mercedes-Benz logo beside two skeletal diagrams of "mercedesbenzene" — a fictitious molecule from an actual HLE question, drawn as a hexagonal ring with three bonds meeting at a central carbon to mimic the iconic three-pointed star.](https://blog.asteromorph.com/_astro/thumbnail.Dx0GAIsM_ZvSPg5.webp "width=1536 | height=864") ## Humanity's Last Exam is Significantly Flawed Hojin Yoo, Johyun Park · 2026-05-26 While the Humanity's Last Exam (HLE) has been widely accepted as the definitive standard for benchmarking scientific and reasoning capabilities of language models, a direct examination of its contents exposes a benchmark unworthy of the name.](https://blog.asteromorph.com/hle-is-flawed/) 

---

[![Flow diagram of the control flow of a Rust async future: spawning, queuing, executing while polled by the scheduler, then completing, waiting in a pending state for IO or a timer, or being dropped prematurely on cancellation.](https://blog.asteromorph.com/_astro/thumbnail.BwCrzENR_Z1LgWAF.webp "width=1672 | height=941") ## Cancel safety in Rust's Future Jeongyun Moon, Donghyun Koh · 2026-05-23 Rust futures can be cancelled mid-execution, which can leave async programs in an inconsistent state. This post covers where cancellation comes from and how to write cancel-safe code.](https://blog.asteromorph.com/future-cancel/) 

---

[![Illustration of the Rust mascot crab holding a shield with a checkmark, connected by lines to code blocks, servers, and databases.](https://blog.asteromorph.com/_astro/thumbnail.DbayzA1Y_2a9qUE.webp "width=1672 | height=941") ## Why We Use Rust Suyoung Hwang, Donghyun Koh · 2026-05-23 Why we standardized on Rust for the infrastructure around our ML systems — typed contracts, predictable concurrency, and build-verified schemas — and the tradeoffs that came with it.](https://blog.asteromorph.com/why-rust/) 

---

[![Autoref method resolution: Rust tries receiver types w, &w, and &mut w in order and picks &w, the first match with the fewest references.](https://blog.asteromorph.com/_astro/thumbnail.DAULnNs__ZJIMKh.webp "width=1672 | height=941") ## Faking Specialization on Stable Rust: Field Notes on Autoref Specialization Jiho Park, Suyoung Hwang · 2026-05-22 Field notes on autoref specialization, a technique for faking specialization on stable Rust](https://blog.asteromorph.com/autoref/) 

---

[![Title card for "Converting Markdown to PDF Inside a Binary" with a Litho code snippet and a benchmark table: Litho runs in 2.14 ms with a 47 MB binary, versus 2.27 s and 253 MB for Chromium and 1.06 s and 226 MB for pandoc + tectonic.](https://blog.asteromorph.com/_astro/thumbnail.CmfLHq4f_Zu4mut.webp "width=1526 | height=816") ## Converting Markdown to PDF Inside a Binary Suyoung Hwang · 2026-05-15 We built Litho, a Rust library that converts Markdown to PDF using the Typst compiler as an in-process dependency. This post covers the design decisions, challenges, and tradeoffs we encountered along the way.](https://blog.asteromorph.com/litho/) 

---

[![Line chart of end-to-end MoE layer throughput in TFLOP/s versus token count for DeepSeek V3 on a single B200 GPU; both AsteroMoE configurations outperform sonic-moe, DeepGEMM, and FlashInfer across all batch sizes.](https://blog.asteromorph.com/_astro/results.BUuAd4C2_Z10gqV8.webp "width=1357 | height=776") ## AsteroMoE: A Faster MoE Kernel for Blackwell Seungwon Kim · 2026-03-22 AsteroMoE is a new MoE kernel designed for Blackwell that achieves better performance than sonic-moe by using TMA gather4 instructions and a more efficient tile scheduler.](https://blog.asteromorph.com/astero-moe/)

© 2026 Asteromorph Inc. All rights reserved.

[Homepage](https://asteromorph.com)[Careers](https://careers.asteromorph.com)

