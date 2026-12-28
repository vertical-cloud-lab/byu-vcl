Docling — Turn complex documents into structured data your AI can use 

Managed Docling SaaS announced by IBM — [try Docling for IBM watsonx for free](https://www.ibm.com/account/reg/us-en/signup?formid=urx-54322&utm_source=docling.ai&utm_medium=banner&utm_campaign=free_trial&utm_content=site_banner)

[![](https://docling.ai/img/logo.svg "width=20 | height=20") Docling](https://docling.ai/) 

[Overview](https://docling.ai/#overview)  [Use cases](https://docling.ai/use-cases/)  [Deployments](https://docling.ai/deployments/)  [Ecosystem](https://docling.ai/ecosystem/)  [Benchmarks](https://docling.ai/benchmarks/)  [Blog](https://docling.ai/blog/)  [Docs](https://docling-project.github.io/docling)   [Get started](https://docling.ai/#quickstart)

[Overview](https://docling.ai/#overview)  [Use cases](https://docling.ai/use-cases/)  [Deployments](https://docling.ai/deployments/)  [Ecosystem](https://docling.ai/ecosystem/)  [Benchmarks](https://docling.ai/benchmarks/)  [Blog](https://docling.ai/blog/)  [Docs](https://docling-project.github.io/docling)  [GitHub](https://github.com/docling-project/docling)  [Get started](https://docling.ai/#quickstart)

[New Granite Docling V2 — our open VLM, now in Docling →](https://docling.ai/#granite-tour) 

Open-source document intelligence

# Your documents  are more than text.

Docling converts messy documents — PDFs, Office files, HTML, images and audio — into structured data, detecting tables, formulas, reading order, OCR and much more.

$  `pip install docling`

[Run Docling locally](https://docling.ai/#quickstart)  [See real output](https://docling.ai/#proof)

## Meet Granite Docling V2.

Two compact, open vision-language models — 2B for accuracy, 500M for speed — that read a whole page in one pass and return the same DoclingDocument. Also runs with Transformers, vLLM and MLX.

[Try the models](https://huggingface.co/spaces/ibm-granite/granite-docling-v2-playground)  [Benchmarks](https://docling.ai/benchmarks/)  [Technical report](https://arxiv.org/abs/2611.37727)

01 / 05New in Docling

![Three Docling ducks carving a granite statue of a duck that holds a DocLang scroll](https://docling.ai/previews/granite-docling-v2/assets/6a51bd0fd0b8f7184143d978c07c4870.png "width=1024 | height=1024")

Granite Docling V2

Lean on compute, rich in structure.

* 2B
* 500M
* Open weights

What it brings to your Docling pipeline →

02 / 05Meet DocLang.

One open markup for the whole page. **Granite Docling V2** writes it; Docling understands it natively.

NaH2PO4

heading

text

table

picture

caption

text

DocLang

```
<doclang><heading level="1">2 Experimental Setup</heading><text>Slices were kept in 1.25 mM <formula>NaH_{2}PO_{4}</formula> at 37 °C …</text><table>Condition · Rate · n …</table><picture><caption>Figure 3: Recording setup.</caption></picture><text> … </text></doclang>
```

Open standard · doclang.ai · founded by

* ![IBM](https://docling.ai/previews/granite-docling-v2/assets/7469dddc7dbe887c5ca5c12bdbf9bde4.svg)
* ![](https://docling.ai/previews/granite-docling-v2/assets/b33616b36c5a03e770f71f3fee401d84.svg)NVIDIA
* ![](https://docling.ai/previews/granite-docling-v2/assets/04c8a4edc0a365a84d4bee0e951fd105.svg)Red Hat
* ![ABBYY](https://docling.ai/previews/granite-docling-v2/assets/edb83a5fe8897cb31cab6c554a067768.svg)
* ![HumanSignal](https://docling.ai/previews/granite-docling-v2/assets/9a4a2fb73a3a43be5a4eb43c2d71a93d.svg)
* ![](https://docling.ai/previews/granite-docling-v2/assets/6a9482a3142c4765b7b6c60324360ad7.svg)LF AI & Data

03 / 05Layout and reading order, in one pass

![Two-column research paper page with its detected layout regions and reading order](https://docling.ai/previews/granite-docling-v2/assets/07a05353bc6c683118899dbf03b2c6f5.png)

* Text
* Heading
* Formula
* Picture
* Caption

04 / 05Tables keep their merged cells

![Price table from an Indonesian exam, with a header cell spanning three year columns](https://docling.ai/previews/granite-docling-v2/assets/08e286923c1c721e9961d807649faad5.png)

↓ Written as DocLang, rebuilt in Docling

| No | Jenis barang | Harga Barang (rupiah per satuan) |           |           |
| -- | ------------ | -------------------- | --------- | --------- |
|    |              | 2013                 | 2014      | 2015      |
| 1  | Gula         | 7.500,00             | 8.000,00  | 11.000,00 |
| 2  | Telur        | 15.000,00            | 18.500,00 | 21.250,00 |
| 3  | Terigu       | 5.000,00             | 6.500,00  | 8.000,00  |

doc.export\_to\_html()

```
<tr><th rowspan="2">No</th>    <th rowspan="2">Jenis barang</th>    <th colspan="3">Harga Barang …</th></tr>
```

**DocLang** describes every merged cell compactly, so the spans survive into HTML, Markdown or a DataFrame.

05 / 05Pictures, inside and out.

![Network diagram from a Japanese IBM manual, with the picture, the labels inside it and its caption detected](https://docling.ai/previews/granite-docling-v2/assets/c1c2c91e8ca47830a65ecac2e6c3985c.png)

Class
:   electrical diagram

Text inside
:   TN Server Configuration, Host, … 13 more

Caption
:   図 11. TN サーバー

Description
:   A central server with a host and a TN3270 client, linked to an SNA node running TN Server over a TCP/IP network.

1. Granite Docling V2, new in Docling
2. Meet DocLang
3. Layout and reading order
4. Tables keep their merged cells
5. Pictures, inside and out.

Granite Docling V2 in Docling · [watch the full 50s tour](https://docling.ai/previews/granite-docling-v2/index.html)

*What’s new in Docling · 50 sec*

The animated tour demonstrates DocLang output, selective extraction prompts, picture understanding, nested lists, merged table cells, reading order, adaptive resolution, and multilingual recognition.

Quickstart 

## Start in under a minute

[Full documentation](https://docling-project.github.io/docling)

No account, no upload, no proprietary SDK. Install the package and convert a document on the machine in front of you.

$  `pip install docling`

Requires Python 3.10 or newer. Models are downloaded once and cached, after which conversion runs fully offline.

convert.py

```
from docling.document_converter import DocumentConverter

converter = DocumentConverter()
result = converter.convert("report.pdf")

print(result.document.export_to_markdown())
```

pip install docling  [Python API reference](https://docling-project.github.io/docling/reference/document_converter/)

See for yourself 

## Structure, carried through conversion

[All supported formats](https://docling.ai/formats/)

One page of a real academic paper: two columns, a complex table, a figure with its caption, and a running page header. Switch layers to see what Docling recovers — and what it would cost you to lose.

### Reading order, not page order

A two-column page does not read top-to-bottom. Docling resolves the sequence a human would follow and stores components in that order, so text never interleaves across columns.

Markdown

```
## 5 EXPERIMENTS

The primary goal of DocLayNet is to obtain high-quality ML models
capable of accurate document-layout analysis on a wide variety of
challenging layouts. [...]

## Baselines for Object Detection

In Table 2, we present baseline experiments (given in mAP) on Mask
R-CNN, Faster R-CNN, and YOLOv5. [...]
```

[Documentation](https://docling-project.github.io/docling/concepts/docling_document/)

Source
:   [DocLayNet: A Large Human-Annotated Dataset for Document-Layout Segmentation](https://arxiv.org/pdf/2206.01062)

Regenerate
:   `docling https://arxiv.org/pdf/2206.01062 --to md --to json`

Formats & portability 

## Convert once, reuse forever

[All formats](https://docling.ai/formats/)

PDFs run the world. They also lock away your knowledge in a printer language. Layout, tables, reading order and scanned pages — Docling gets those right where most tools give up and hand back a wall of text.

It also reads websites, Office files, images and audio the same way. Everything lands in DocLang, one open, high-fidelity document format, and the detail that lives in each original file — a Word file's section structure or review comments, a diagram in your Excel spreadsheet — comes across intact instead of being flattened or dropped.

### Any format in

PDFs, websites, Office formats, scanned images and audio — including all the hard parts, not just the easy ones.

* PDF
* DOCX
* PPTX
* XLSX
* HTML
* Images
* Audio

[### DocLang One open, standardized form for every document. Everything the conversion found — structure, tables, reading order and each format's own detail — kept together in one place. doclang.ai →](https://doclang.ai) 

### Any format out, anytime

Turn a document into Markdown, HTML, JSON or context-informed chunks whenever a later step needs it — produced from DocLang, without converting the original file again.

* Markdown
* HTML
* JSON
* Text

Why Docling 

## Built for structure, not just text

### Structure, not a text dump

Hierarchy, layout, reading order, tables, formulas, pictures and provenance all survive conversion. What the page meant is still recoverable after parsing.

[See what survives](https://docling.ai/#proof)

### One document model

Many input formats converge on the same expressive DoclingDocument, serializable to Markdown, JSON, HTML and DocLang. One shape to write your application against.

[DoclingDocument](https://docling-project.github.io/docling/concepts/docling_document/)

### Private by design

Everything runs on your machine by default. No account, no upload, no outbound call — then the same pipeline moves to a private environment or managed infrastructure on your terms.

[Deployment options](https://docling.ai/deployments/)

### Ready for AI applications

Structure-aware chunking, exports and an MCP server connect Docling to RAG, agents, extraction and automation without a bespoke adapter.

[Real workflows](https://docling.ai/use-cases/)

Different jobs, familiar API 

## One document or a million, in the shape you need

Whether it's one document right now or all of them at once, a standard format or fields extracted into your own schema — Docling is ready for it.

Conversion for search

Extraction for databases

One at a time  instant result

### Interactive conversion

A user uploads a document and expects structured Markdown back while they wait. Content-preserving, single-document, latency-bound.

`converter.convert(source)`

### On-demand extraction

Pull a defined set of fields out of one PDF or image against a schema, in time to answer a request or drive an agent step.

`extractor.extract(source, template=Invoice)`

In bulk  high throughput

### Corpus ingestion

Convert an archive once, chunk it, embed it, and keep provenance so retrieved passages trace back to the exact region on the page.

`converter.convert_all(sources)`

### Batch structuring

Run a fixed schema across a population of PDFs or images and land typed rows in a warehouse rather than blobs of text.

`for r in extractor.extract_all(sources, template=Invoice): ...`

Local to production 

## From laptop to production, without a rewrite

[Compare deployments](https://docling.ai/deployments/)

Prove the pipeline locally, keep the same document model and configuration, then change where the processing runs.

1. 01

    ### Local library

    Prove extraction quality and learn the document model.

    Python package, CLI, examples and notebooks with reproducible output.

    [Install locally](https://docling.ai/#quickstart)

    ```
    converter = DocumentConverter()
    result = converter.convert(source)
    ```

2. 02

    ### Docling Serve

    Wrap the pipeline in a service and test team workflows.

    Containers, an HTTP API and an optional UI, running inside your network.

    [Deploy a local service](https://github.com/docling-project/docling-serve)

    ```
    client = DoclingServiceClient(url='http://docling.internal:5001')
    result = client.convert(source)
    ```

3. 03

    ### Managed & private — commercial

    Add managed capacity or run privately, operated for you.

    IBM's commercial offering: managed SaaS or private / on-prem deployment, with the same document model and API.

    [Docling for IBM watsonx](https://www.ibm.com/products/docling)

    ```
    client = DoclingServiceClient(url=MANAGED_ENDPOINT, api_key=KEY)
    result = client.convert(source)
    ```

Real workflows 

## What people build with it

[More use cases](https://docling.ai/use-cases/)

01 

### RAG and enterprise search

RAG with visual grounding

#### The problem

Flat text extraction destroys the two things retrieval depends on: where a passage sits in the document, and where it came from on the page. Chunks split mid-table and answers cannot be traced.

#### Why Docling

Every element and chunk keeps its page and bounding-box coordinates, so a retrieved passage points at the exact region on the page. You can highlight where an answer came from, not just cite a page number.

#### What it uses

* Reading order
* Structure-aware chunks
* Tables
* Figures
* Provenance

#### Path to production

* Batch processing
* Concurrency
* Managed queues
* Private deployment

recipe.py

```
from docling.document_converter import DocumentConverter
from docling.chunking import HybridChunker

doc = DocumentConverter().convert("report.pdf").document

for chunk in (chunker := HybridChunker()).chunk(doc):
    embed(
        text=chunker.contextualize(chunk),
        metadata={"doc_id": chunk.meta.origin.binary_hash},
        # for resolving chunk.meta.doc_items page/bbox info
    )
```

[RAG examples](https://docling-project.github.io/docling/examples/)

02 

### Agents and automation

Give an agent a document it can actually read

#### The problem

An agent handed raw PDF bytes or a wall of stripped text has to guess at structure on every step. Tool calls become unreliable exactly where the document is hardest.

#### Why Docling

Docling exposes documents to agents through MCP, so reading, converting and extracting are typed tool calls against a stable document model instead of prompt-level parsing.

#### What it uses

* MCP server
* Schema-based extraction
* Machine-readable output

#### Path to production

* API reliability
* Job orchestration
* Governance

recipe.json

```
{
  "mcpServers": {
    "docling": {
      "command": "uvx",
      "args": ["--from", "docling-mcp", "docling-mcp-server"]
    }
  }
}
```

[Docling MCP](https://github.com/docling-project/docling-mcp)

Deployment 

## Choose how you run it

[Deployment detail](https://docling.ai/deployments/)

### Python library

Local development and custom pipelines

[Install Docling](https://docling.ai/#quickstart)

### CLI

Batch conversion and scripts

[View CLI](https://docling-project.github.io/docling/reference/cli/)

### Docling Serve

Internal APIs and production services

[Deploy Serve](https://github.com/docling-project/docling-serve)

### Managed SaaS

Elastic capacity and managed operations

[Scale with Docling](https://docling.ai/deployments/#saas)

### On-prem / private cloud

Security, residency, private infrastructure

[Deploy privately](https://docling.ai/deployments/#on-prem)

Ecosystem 

## It already fits your stack

[All integrations](https://docling.ai/ecosystem/)

Docling is a library, not a platform you have to move into. It plugs into the frameworks, agents, pipelines and infrastructure you are already running.

### Frameworks

Drop Docling in as the document loader for an existing AI stack.

* [LangChain](https://docling-project.github.io/docling/integrations/langchain/)
* [LlamaIndex](https://docling-project.github.io/docling/integrations/llamaindex/)
* [Haystack](https://docling-project.github.io/docling/integrations/haystack/)
* [Langflow](https://docling-project.github.io/docling/integrations/langflow/)
* [txtai](https://docling-project.github.io/docling/integrations/txtai/)
* [spaCy](https://docling-project.github.io/docling/integrations/spacy/)

### Agents and MCP

Expose document reading to agents as typed tool calls.

* [Docling MCP](https://github.com/docling-project/docling-mcp)
* [Crew AI](https://docling-project.github.io/docling/integrations/crewai/)
* [Bee Agent Framework](https://docling-project.github.io/docling/integrations/bee/)
* [Open WebUI](https://docling-project.github.io/docling/integrations/openwebui/)
* [Kotaemon](https://docling-project.github.io/docling/integrations/kotaemon/)

### Data and pipelines

Prepare, label and transform document corpora at volume.

* [Data Prep Kit](https://docling-project.github.io/docling/integrations/data_prep_kit/)
* [DocETL](https://docling-project.github.io/docling/integrations/docetl/)
* [Apify](https://docling-project.github.io/docling/integrations/apify/)
* [Label Studio](https://www.labelstud.io/blog/docling-labelstudio)
* [Prodigy](https://docling-project.github.io/docling/integrations/prodigy/)
* [InstructLab](https://docling-project.github.io/docling/integrations/instructlab/)

### Platforms and infrastructure

Run the same pipeline as a service, on a cluster, or on the edge.

* [Docling Serve](https://github.com/docling-project/docling-serve)
* [NVIDIA](https://docling-project.github.io/docling/integrations/nvidia/)
* [RHEL AI](https://docling-project.github.io/docling/integrations/rhel_ai/)
* [Cloudera](https://docling-project.github.io/docling/integrations/cloudera/)

### Language clients

Call the same pipeline from a JVM or JavaScript codebase.

* [Docling Java](https://docling-project.github.io/docling-java/)
* [Quarkus](https://docling-project.github.io/docling/integrations/quarkus/)
* [Arconia (Spring Boot)](https://docling-project.github.io/docling/integrations/arconia/)
* [Docling TS](https://github.com/docling-project/docling-ts)

### Search and retrieval

Land structured chunks where your application reads them.

* [Vectara](https://docling-project.github.io/docling/integrations/vectara/)
* [OpenContracts](https://docling-project.github.io/docling/integrations/opencontracts/)
* [Hector](https://docling-project.github.io/docling/integrations/hector/)
* [Semantica](https://docling-project.github.io/docling/integrations/semantica/)
* [Metaxy](https://docling-project.github.io/docling/integrations/metaxy/)

Momentum 

## Latest activities

[All posts](https://docling.ai/blog/)

[Announcement Oct 16, 2026 ### Docling on NVIDIA RTX Spark — Day-0 Support for On-Device AI NVIDIA RTX Spark brings the full CUDA AI stack to a pocket-sized device. Docling ships day-0 support so you can run local document understanding and agentic pipelines from the moment it lands. →](https://docling.ai/blog/20261016_00_docling-on-nvidia-rtx-spark/)   [Event Oct 13, 2026 ### Docling at IBM TechXchange 2026 Meet the Docling team in Atlanta October 26–29 — four hands-on labs and three talks on agentic RAG, event-driven ingestion, DocLang, and Docling for IBM watsonx. →](https://docling.ai/blog/20261013_00_docling-at-ibm-techxchange-2026/)   [Paper arXiv ### Moving Beyond Sparse Grounding with Complete Screen Parsing Supervision Modern computer-use agents (CUA) must perceive a screen as a structured state, what elements are visible, where they are, and what text they contain, before they can reliably groun →](https://scholar.google.com/citations?view_op=view_citation&hl=en&user=sPuvIfgAAAAJ&cstart=20&pagesize=80&citation_for_view=sPuvIfgAAAAJ:9vf0nzSNQJEC)

## Give your AI the document structure it is missing.

Start on your laptop with one command. Nothing to sign up for, nothing to upload, no proprietary SDK to adopt before you can judge the output.

$  `pip install docling`

[Run Docling locally](https://docling.ai/#quickstart)  [Deployment options](https://docling.ai/deployments/)

[![](https://docling.ai/img/logo.svg "width=20 | height=20") Docling](https://docling.ai/) 

Open-source document intelligence. Turn complex documents into structured data your AI can use.

[![](https://docling.ai/img/community/github.svg "width=20 | height=20")](https://github.com/docling-project/docling)   [![](https://docling.ai/img/community/huggingface.svg "width=20 | height=20")](https://huggingface.co/docling-project)   [![](https://docling.ai/img/community/slack.svg "width=20 | height=20")](https://docling.ai/community/#slack)   [![](https://docling.ai/img/community/linkedin.svg "width=20 | height=20")](https://linkedin.com/company/docling)   [![](https://docling.ai/img/community/youtube.svg "width=20 | height=20")](https://www.youtube.com/@Docling-AI)

## Overview

* [Quickstart](https://docling.ai/#quickstart)
* [Capabilities](https://docling.ai/#overview)
* [Supported formats](https://docling.ai/formats/)
* [Use cases](https://docling.ai/use-cases/)
* [Deployments](https://docling.ai/deployments/)
* [Benchmarks](https://docling.ai/benchmarks/)

## Develop

* [Documentation](https://docling-project.github.io/docling)
* [Docling on PyPI](https://pypi.org/project/docling)
* [Docling Serve](https://github.com/docling-project/docling-serve)
* [Docling MCP](https://github.com/docling-project/docling-mcp)
* [Ecosystem](https://docling.ai/ecosystem/)
* [GitHub](https://github.com/docling-project/docling)

## Community

* [Blog](https://docling.ai/blog/)
* [Papers](https://docling.ai/papers/)
* [Slack](https://docling.ai/community/#slack)
* [Hugging Face](https://huggingface.co/docling-project)
* [LinkedIn](https://linkedin.com/company/docling)
* [YouTube](https://www.youtube.com/@Docling-AI)

![Linux Foundation](https://docling.ai/img/lf.svg) Copyright © Docling, a Series of LF Projects, LLC.

[Terms of use](https://lfprojects.org/policies/terms-of-use)  [Trademark policy](https://lfprojects.org/policies/trademark-policy)  [General policies](https://lfprojects.org/policies/general-rules-of-operation-policy)

