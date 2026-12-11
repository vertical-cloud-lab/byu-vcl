LocalLaws/LOCUS-v1 · Datasets at Hugging Face 

[![Hugging Face's logo](https://huggingface.co/front/assets/huggingface_logo-noborder.svg) Hugging Face](https://huggingface.co/)

* 
* 
* 
* 
* 
* 
* [Pricing](https://huggingface.co/pricing)
* + Website

      - [Tasks](https://huggingface.co/tasks)
      - [HuggingChat](https://huggingface.co/chat)
      - [Collections](https://huggingface.co/collections)
      - [Languages](https://huggingface.co/languages)
      - [Organizations](https://huggingface.co/organizations)
  + Community

      - [Blog](https://huggingface.co/blog)
      - [Posts](https://huggingface.co/posts)
      - [Daily Papers](https://huggingface.co/papers)
      - [Hardware](https://huggingface.co/hardware)
      - [Learn](https://huggingface.co/learn)
      - [Discord](https://huggingface.co/join/discord)
      - [Forum](https://discuss.huggingface.co/)
      - [GitHub](https://github.com/huggingface)
  + Solutions

      - [Team & Enterprise](https://huggingface.co/enterprise)
      - [Hugging Face PRO](https://huggingface.co/pro)
      - [Enterprise Support](https://huggingface.co/support)
      - [Inference Providers](https://huggingface.co/inference/models)
      - [Inference Endpoints](https://huggingface.co/inference-endpoints)
      - [Storage Buckets](https://huggingface.co/storage)
* ---
* [Log In](https://huggingface.co/login)
* [Sign Up](https://huggingface.co/join)

# [Datasets:](https://huggingface.co/datasets)

---

[LocalLaws](https://huggingface.co/LocalLaws) /[LOCUS-v1](https://huggingface.co/datasets/LocalLaws/LOCUS-v1)

Tasks:  [Text Classification](https://huggingface.co/datasets?task_categories=task_categories%3Atext-classification)

Modalities:  [Tabular](https://huggingface.co/datasets?modality=modality%3Atabular)  [Text](https://huggingface.co/datasets?modality=modality%3Atext)

Formats:  [parquet](https://huggingface.co/datasets?format=format%3Aparquet)

Languages:  [English](https://huggingface.co/datasets?language=language%3Aen)

Size:  [1M - 10M](https://huggingface.co/datasets?size_categories=size_categories%3A1M%3Cn%3C10M)

ArXiv:

Tags:  [law](https://huggingface.co/datasets?other=law)  [municipal-law](https://huggingface.co/datasets?other=municipal-law)  [model-annotations](https://huggingface.co/datasets?other=model-annotations)

Libraries:  [Datasets](https://huggingface.co/datasets?library=library%3Adatasets)  [Dask](https://huggingface.co/datasets?library=library%3Adask)  [Polars](https://huggingface.co/datasets?library=library%3Apolars)

License:

[Files Files and versions xet](https://huggingface.co/datasets/LocalLaws/LOCUS-v1/tree/main)  [4](https://huggingface.co/datasets/LocalLaws/LOCUS-v1/discussions)

Dataset Viewer

[Auto-converted to Parquet](https://huggingface.co/datasets/LocalLaws/LOCUS-v1/tree/refs%2Fconvert%2Fparquet/sections) [Duplicate](https://huggingface.co/datasets/LocalLaws/LOCUS-v1?duplicate=true)

**The dataset viewer is not available for this split.**

Parquet error: Scan size limit exceeded: attempted to read 798567530 bytes, limit is 300000000 bytes

Make sure that

1\. the Parquet files contain a page index to enable random access without loading entire row groups2. otherwise use smaller row-group sizes when serializing the Parquet files

```
Error code:   TooBigContentError
```

Need help to make the dataset viewer work? Make sure to review [how to configure the dataset viewer](https://huggingface.co/docs/hub/datasets-data-files-configuration), and [open a discussion](https://huggingface.co/datasets/LocalLaws/LOCUS-v1/discussions/new?title=Dataset+Viewer+issue%3A+TooBigContentError&description=The+dataset+viewer+is+not+working.%0A%0AError+details%3A%0A%0A%60%60%60%0AError+code%3A+++TooBigContentError%0A%0A%60%60%60%0A%0A%0Acc+%40lhoestq+%40cfahlgren1.) for direct support.

* [Subsets and coverage](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#subsets-and-coverage "Subsets and coverage")
* [Loading](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#loading "Loading")
* [Column glossary](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#column-glossary "Column glossary")
    + [sections](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#sections "sections")
    + [labels](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#labels "labels")
    + [human\_audit](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#human_audit "human_audit")
    + [counties](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#counties "counties")
* [Labels, consensus, and missing values](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#labels-consensus-and-missing-values "Labels, consensus, and missing values")
* [Human-audit agreement](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#human-audit-agreement "Human-audit agreement")
* [Collection and limitations](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#collection-and-limitations "Collection and limitations")
* [Provenance](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#provenance "Provenance")
* [License](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#license "License")
* [Citation](https://huggingface.co/datasets/LocalLaws/LOCUS-v1#citation "Citation")

# LOCUS v1.1

LOCUS (Local Ordinance Corpus for the United States) contains municipal and county legal text harmonized to county geography. This release includes three models' annotations and a human audit for primary function, regulated topic where applicable, and rubric confidence.

[Paper](https://arxiv.org/abs/2606.19334) · [Code](https://github.com/transpAIrency/LOCUS)

Annotations use Gemini (`gemini-3.8-flash`), OpenAI (`gpt-6-luna`, low reasoning), and Jev (`jev-1.14.0`).

## Subsets and coverage

| Subset        | Rows      | Contents             |
| ------------- | --------- | -------------------- |
| `sections`    | 2,707,090 | Default: identifiers, jurisdiction, text, consensus, all model labels, and dimension scores (29 columns). |
| `labels`      | 2,707,090 | The section identifiers and label columns, without jurisdiction or legal text (17 columns). |
| `human_audit` | 250       | Human consensus, independent eligibility flags, and the three models' labels. |
| `counties`    | 3,144     | The county harmonization universe, including counties without a selected document. |

The sections contain **2,360 distinct documents**. The county table contains **3,144 counties**: **2,410 represented** (76.7%) and **734 without a selected document**. These are counts of the released county selection, not a claim that every ordinance in a represented county is included.

The `sections` and `labels` rows share the same order, sorted by state, document\_id, and section\_index. Both exclude the 352,325 sections whose `function_majority` is `Structural`, and 14,355 further sections whose `content` exactly repeats an earlier (lower `section_index`) section of the same document; duplicate text across different documents is retained. Dimension scores were standardized before this filtering and are unchanged. The composite key `(document_id, section_index)` is unique. Parquet files use Zstandard compression.

## Loading

```
from datasets import load_dataset

repo_id = "LocalLaws/LOCUS-v1"
sections = load_dataset(repo_id, "sections", split="train", streaming=True)
labels = load_dataset(repo_id, "labels", split="train", streaming=True)
human_audit = load_dataset(repo_id, "human_audit", split="train")
counties = load_dataset(repo_id, "counties", split="train")
```

Streaming avoids downloading and materializing the entire sections table before iteration.

## Column glossary

### sections

| Column               | Type              | Nullable | Meaning              |
| -------------------- | ----------------- | -------- | -------------------- |
| `document_id`        | `string`          | no       | Stable source document identifier; join key with section\_index. |
| `section_index`      | `int64`           | no       | Original index within its document; gaps and an initial zero are allowed. |
| `state`              | `string`          | no       | Uppercase two-letter jurisdiction state abbreviation. |
| `jurisdiction_name`  | `string`          | no       | Selected jurisdiction name from county harmonization. |
| `jurisdiction_type`  | `string`          | no       | city, county, city-county, or other; city-county combines municipal/county governments or functions, and other is Washington, DC. |
| `jurisdiction_geoid` | `string`          | yes      | Single 5-digit county, 7-digit place, or 10-digit county-subdivision GEOID; null when several apply. Leading zeros are retained. |
| `represented_county_fips` | `list<string>`    | no       | Nonempty list of represented county FIPS codes sorted by FIPS. |
| `represented_county_name` | `list<string>`    | no       | County names aligned with represented\_county\_fips. |
| `header`             | `string`          | yes      | Source header with leading Markdown # marks and surrounding whitespace removed. |
| `content`            | `string`          | no       | Unchanged source section content. |
| `function_majority`  | `string`          | yes      | Function receiving at least two matching model votes; otherwise null. |
| `function_votes`     | `int8`            | no       | Largest number of matching function votes, from 0 to 3. |
| `topic_majority`     | `string`          | yes      | Topic receiving at least two matching votes; null also represents a not-applicable majority. |
| `topic_votes`        | `int8`            | no       | Largest number of matching topic votes, including not applicable, from 0 to 3. |
| `gemini_function`    | `string`          | yes      | Gemini primary function; null for an unavailable answer. |
| `gemini_topic`       | `string`          | yes      | Gemini topic (the codebook subcategory); null when inapplicable or unavailable. |
| `gemini_confidence`  | `string`          | yes      | Gemini rubric confidence: Low, Medium, or High; null when unavailable. |
| `openai_function`    | `string`          | yes      | OpenAI primary function; null for an unavailable answer. |
| `openai_topic`       | `string`          | yes      | OpenAI topic (the codebook subcategory); null when inapplicable or unavailable. |
| `openai_confidence`  | `string`          | yes      | OpenAI rubric confidence: Low, Medium, or High; null when unavailable. |
| `jev_function`       | `string`          | yes      | Jev primary function; null for an unavailable answer. |
| `jev_topic`          | `string`          | yes      | Jev topic (the codebook subcategory); null when inapplicable or unavailable. |
| `jev_confidence`     | `string`          | yes      | Jev rubric confidence: Low, Medium, or High; null when unavailable. |
| `jev_function_probs` | `struct<float32>` | yes      | Jev scores keyed by Context, Rules, Process, Enforcement, Structural; null iff jev\_function is null. |
| `jev_topic_probs`    | `struct<float32>` | yes      | Jev scores keyed by Buildings, Business, Zoning, Nuisance, Other; null iff jev\_topic is null. |
| `enforcement_discretion` | `float64`         | yes      | Enforcement discretion score, standardized over non-Structural sections; null iff function\_majority is Structural. |
| `opacity`            | `float64`         | yes      | Opacity score, standardized over non-Structural sections; null iff function\_majority is Structural. |
| `paternalism`        | `float64`         | yes      | Paternalism score, standardized over non-Structural sections; null iff function\_majority is Structural. |
| `problem_salience`   | `float64`         | yes      | Problem salience score, standardized over non-Structural sections; null iff function\_majority is Structural. |

### labels

`document_id`, `section_index`, the four consensus columns, the nine per-model label columns, and the two Jev probability columns have the same definitions and types as `sections`.

### human\_audit

| Column               | Type            | Meaning              |
| -------------------- | --------------- | -------------------- |
| `audit_id`           | string          | Stable audit excerpt identifier. |
| `text`               | string          | Original human-audit excerpt text. |
| `human_function`, `human_topic`, `human_confidence` | nullable string | Human majority consensus, recased to the release vocabularies. |
| `human_function_eligible`, `human_topic_eligible`, `human_confidence_eligible` | bool            | Independent flags identifying fields eligible for evaluation. |
| `human_annotations`  | int64           | Number of human annotations for the excerpt. |
| `gemini_*`, `openai_*`, `jev_*`, `jev_*_probs` | as in sections  | Model labels and scores joined by audit\_id. |

### counties

| Column               | Type            | Meaning              |
| -------------------- | --------------- | -------------------- |
| `county_fips`        | string          | Five-digit county FIPS code, preserving leading zeros. |
| `county_name`, `state` | string          | County name and uppercase state abbreviation from harmonization. |
| `document_id`        | nullable string | Selected representative document; null for an uncovered county. |
| `jurisdiction_name`, `jurisdiction_type` | nullable string | The selected jurisdiction, with the same definitions as sections. |
| `selection_reason`   | string          | Recorded harmonization selection reason. |
| `section_count`      | nullable int64  | Released sections in the selected document; null when none is selected. |

Pre-cleaning page counts are excluded because they do not describe the released text.

## Labels, consensus, and missing values

`topic` is the annotation codebook's `subcategory`. Function values are `Context`, `Rules`, `Process`, `Enforcement`, and `Structural`. Topic values are `Buildings`, `Business`, `Zoning`, `Nuisance`, and `Other`. Confidence values are `Low`, `Medium`, and `High`.

Unavailable or unsuccessful model answers use real null values for all of that model's labels. A null topic with a non-null function means topic does not apply (`Context`, `Process`, or `Structural`). Topic is non-null exactly for answering models whose function is `Rules` or `Enforcement`. No ERROR strings or inferred labels are inserted. Per-model missing counts are in `manifest.json`.

Section rows without a model answer: Gemini **60**; OpenAI **1**; Jev **0**.

Consensus counts only models with valid answers. An answering model's inapplicable topic counts as a vote for not applicable; a missing model contributes no vote. A majority requires at least two matching votes. `topic_majority` null with `topic_votes` at least 2 means a majority for not applicable; at most 1 means no majority. All three agree when both vote counts equal 3. Confidence is reported separately for each model.

## Human-audit agreement

The released audit contains **250 excerpts**. Each excerpt has three human annotations.

The following table reports excerpts with human majority consensus for each field. These are consensus eligibility rates, not pairwise or chance-corrected inter-annotator agreement statistics.

| Human field | Eligible consensus / audit excerpts |
| ----------- | -------------------- |
| function    | 226/250 (90.4%)      |
| topic       | 216/250 (86.4%)      |
| confidence  | 244/250 (97.6%)      |

Human function, topic, and confidence have separate eligibility flags and must be evaluated independently. An eligible blank human topic is a valid null; an ineligible blank is unscored. Joint evaluations require all relevant eligibility flags. Shared `audit_id` values should remain together when splitting related human-label data.

The next table reports exact model agreement with eligible human consensus. A row is scored only when that field is human-eligible and the model returned a valid function. Null topics from answering models are valid not-applicable answers and are compared as such. Missing model answers reduce scored coverage, and do not enter the agreement denominator.

| Model  | Field      | Exact matches / scored | Scored / eligible |
| ------ | ---------- | -------------------- | ----------------- |
| Gemini | function   | 193/226 (85.4%)      | 226/226 (100.0%)  |
| Gemini | topic      | 185/216 (85.6%)      | 216/216 (100.0%)  |
| Gemini | confidence | 141/244 (57.8%)      | 244/244 (100.0%)  |
| OpenAI | function   | 177/226 (78.3%)      | 226/226 (100.0%)  |
| OpenAI | topic      | 172/216 (79.6%)      | 216/216 (100.0%)  |
| OpenAI | confidence | 108/244 (44.3%)      | 244/244 (100.0%)  |
| Jev    | function   | 183/226 (81.0%)      | 226/226 (100.0%)  |
| Jev    | topic      | 164/216 (75.9%)      | 216/216 (100.0%)  |
| Jev    | confidence | 113/244 (46.3%)      | 244/244 (100.0%)  |

## Collection and limitations

The providers use the shared codebook and identical header-plus-content input, capped at 16,000 characters. Truncation counts are measured during the build and recorded in `manifest.json`.

Only Jev supplies probability scores. They are preserved as float32 without normalization; provider rounding means sums may differ from 1. They are provider scores, not verified calibrated probabilities. Evaluate calibration on the human audit before interpreting them as calibrated probabilities.

Confidence follows a rubric with Low precedence. Compare confidence within each source; the rubric can produce more Low responses than the human audit. Confidence agreement measures rubric-label matching, not calibration.

The shared Tennessee Mayor-Aldermanic model charter has several place GEOIDs and therefore a null `jurisdiction_geoid`. Represented counties come exclusively from county harmonization. Washington, DC has `jurisdiction_type` `other`. Uncovered counties retain null document and jurisdiction fields.

## Provenance

`manifest.json` records input hashes, exact model and prompt metadata, measured counts, missing answers, source-code hashes, and deterministic checks against run ledgers. Unavailable actual run dates remain null with an explanation; annotation collection timestamps are not substituted for run dates.

## License

Declared dataset license: `cc-by-nc-4.0`.

## Citation

```
@article{peskoff2026freeing,
  title={Freeing the Law with LOCUS: A Local Ordinance Corpus for the United States},
  author={Peskoff, Denis and Barrow, Joe and Vu, Christopher and Davenport, Diag},
  journal={arXiv preprint arXiv:2606.19334},
  year={2026}
}
```

Downloads last month
:   2,981

Number of rows: 5,417,574   Total file size: 3.08 GB

## LocalLaws/LOCUS-v1

[![](https://www.gravatar.com/avatar/786dc907070f73651b156dd7793fb799?d=retro&size=100) #### LocalLaws/LOCUS-Function Text Classification • • Updated May 6 •](https://huggingface.co/LocalLaws/LOCUS-Function)

[![](https://www.gravatar.com/avatar/786dc907070f73651b156dd7793fb799?d=retro&size=100) #### LocalLaws/LOCUS-Substantive Text Classification • • Updated May 6 •](https://huggingface.co/LocalLaws/LOCUS-Substantive)

[![](https://www.gravatar.com/avatar/786dc907070f73651b156dd7793fb799?d=retro&size=100) #### LocalLaws/LOCUS-Topic Text Classification • • Updated May 6 • •](https://huggingface.co/LocalLaws/LOCUS-Topic)

[![](https://www.gravatar.com/avatar/786dc907070f73651b156dd7793fb799?d=retro&size=100) #### LocalLaws/LOCUS-Problem-Salience Text Classification • • Updated May 6 •](https://huggingface.co/LocalLaws/LOCUS-Problem-Salience)

[![](https://www.gravatar.com/avatar/786dc907070f73651b156dd7793fb799?d=retro&size=100) #### LocalLaws/LOCUS-Enforcement-Discretion Text Classification • • Updated May 6 • •](https://huggingface.co/LocalLaws/LOCUS-Enforcement-Discretion)

[![](https://www.gravatar.com/avatar/786dc907070f73651b156dd7793fb799?d=retro&size=100) #### LocalLaws/LOCUS-Opacity Text Classification • • Updated May 6 •](https://huggingface.co/LocalLaws/LOCUS-Opacity)

[Browse 7 models trained on this dataset](https://huggingface.co/models?dataset=dataset:LocalLaws/LOCUS-v1)

## LocalLaws/LOCUS-v1

[#### Freeing the Law with LOCUS: A Local Ordinance Corpus for the United States • 2606.19334 • Published Jun 17 •](https://huggingface.co/papers/2606.19334)

Company

[TOS](https://huggingface.co/terms-of-service) [Privacy](https://huggingface.co/privacy) [About](https://huggingface.co/huggingface) [Careers](https://apply.workable.com/huggingface/) 

Website

[Models](https://huggingface.co/models) [Datasets](https://huggingface.co/datasets) [Spaces](https://huggingface.co/spaces) [Pricing](https://huggingface.co/pricing) [Docs](https://huggingface.co/docs)

