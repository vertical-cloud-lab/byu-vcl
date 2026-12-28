jupyter-agent/jupyter-agent-dataset · Datasets at Hugging Face 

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

[jupyter-agent](https://huggingface.co/jupyter-agent) /[jupyter-agent-dataset](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset)

Tasks:  [Question Answering](https://huggingface.co/datasets?task_categories=task_categories%3Aquestion-answering)  [Text Generation](https://huggingface.co/datasets?task_categories=task_categories%3Atext-generation)

Modalities:  [Text](https://huggingface.co/datasets?modality=modality%3Atext)

Formats:  [parquet](https://huggingface.co/datasets?format=format%3Aparquet)

Languages:  [code](https://huggingface.co/datasets?language=language%3Acode)

Size:  [100K - 1M](https://huggingface.co/datasets?size_categories=size_categories%3A100K%3Cn%3C1M)

Tags:  [Synthetic](https://huggingface.co/datasets?other=synthetic)  [jupyter](https://huggingface.co/datasets?other=jupyter)  [kaggle](https://huggingface.co/datasets?other=kaggle)  [agents](https://huggingface.co/datasets?other=agents)  [code](https://huggingface.co/datasets?other=code)

Libraries:  [Datasets](https://huggingface.co/datasets?library=library%3Adatasets)  [Dask](https://huggingface.co/datasets?library=library%3Adask)  [Polars](https://huggingface.co/datasets?library=library%3Apolars)

License:

[Files Files and versions xet](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset/tree/main)  [4](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset/discussions)

Dataset Viewer

[Auto-converted to Parquet](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset/tree/refs%2Fconvert%2Fparquet/default) [Duplicate](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset?duplicate=true)

**The dataset viewer is not available for this split.**

Parquet error: Scan size limit exceeded: attempted to read 395239900 bytes, limit is 300000000 bytes

Make sure that

1\. the Parquet files contain a page index to enable random access without loading entire row groups2. otherwise use smaller row-group sizes when serializing the Parquet files

```
Error code:   TooBigContentError
```

Need help to make the dataset viewer work? Make sure to review [how to configure the dataset viewer](https://huggingface.co/docs/hub/datasets-data-files-configuration), and [open a discussion](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset/discussions/new?title=Dataset+Viewer+issue%3A+TooBigContentError&description=The+dataset+viewer+is+not+working.%0A%0AError+details%3A%0A%0A%60%60%60%0AError+code%3A+++TooBigContentError%0A%0A%60%60%60%0A%0A%0Acc+%40lhoestq+%40cfahlgren1.) for direct support.

* [Dataset Details](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#dataset-details "Dataset Details")
    + [Dataset Description](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#dataset-description "Dataset Description")
    + [Updates](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#updates "Updates")
* [Uses](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#uses "Uses")
* [Dataset Structure](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#dataset-structure "Dataset Structure")
* [Dataset Creation](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#dataset-creation "Dataset Creation")
    + [Data Sourcing and Preparation](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#data-sourcing-and-preparation "Data Sourcing and Preparation")
    + [Synthetic Notebook Generation](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#synthetic-notebook-generation "Synthetic Notebook Generation")
    + [Summary](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#summary "Summary")
    + [Recommendations](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#recommendations "Recommendations")
* [Additional Information](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#additional-information "Additional Information")
    + [Dataset Creators](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#dataset-creators "Dataset Creators")
    + [Licensing Information](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#licensing-information "Licensing Information")
    + [Citation Information](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset#citation-information "Citation Information")

# Jupyter Agent Dataset

[![image/png](https://cdn-uploads.huggingface.co/production/uploads/650ed7adf141bc34f91a12ae/ZyF9foqe5SLECwkq0dOpT.png)](https://cdn-uploads.huggingface.co/production/uploads/650ed7adf141bc34f91a12ae/ZyF9foqe5SLECwkq0dOpT.png)

## Dataset Details

### Dataset Description

The dataset uses real Kaggle notebooks processed through a multi-stage pipeline to de-duplicate, fetch referenced datasets, score educational quality, filter to data-analysis–relevant content, generate dataset-grounded question–answer (QA) pairs, and produce executable reasoning traces by running notebooks. The resulting examples include natural questions about a dataset/notebook, verified answers, and step-by-step execution traces suitable for agent training.

You can load the dataset using the following code:

```
from datasets import load_dataset
# To load the train split of a specific subset, such as non-thinking, you can do
ds = load_dataset("jupyter-agent/jupyter-agent-dataset", split="non-thinking")
# apply chat template
tokenizer.apply_chat_template(ds[0]["text"])
```

The dataset contains in total 51389 synthetic notebooks, which amounts to ~200M training tokens. The dataset is provided in two subsets - `thinking` and `non-thinking`, where the code generation thinking commentary is wrapped with or without thinkinng tags, depending on base model type. We provide both subsets for convenince and ability to use the dataset for fine-tuning out-of-the-box.

* Created by: [Hugging Face Jupyter-Agent Team](https://huggingface.co/jupyter-agent) ([Baptiste Colle](https://huggingface.co/baptistecolle), [Hanna Yukhymenko](https://huggingface.co/hannayukhymenko), [Leandro von Werra](https://huggingface.co/lvwerra))
* Source Code: [github link](https://github.com/huggingface/jupyter-agent)
* Blog: [blog link](https://huggingface.co/blog/jupyter-agent-2)
* Demo: [Jupyter Agent 2 Demo](https://huggingface.co/spaces/lvwerra/jupyter-agent-2)
* License: Apache-2.0

### Updates

**04/09/2025**: We have added original tool calls used in the notebook generation and renamed `text` column to `messages` to enable straightforward out-of-the-box training with [TRL](https://github.com/huggingface/trl)! Now you just need `messages` and `tools` columns in your training dataset which you can directly pass to [SFTTrainer](https://huggingface.co/docs/trl/en/dataset_formats#tool-calling).

## Uses

Jupyter Agent Dataset allows users to train code agents that are able to:

* Read notebook and dataset context
* Execute Python code (e.g., pandas, numpy, matplotlib) to answer dataset-grounded questions
* Produce step-by-step solutions with intermediate computations

We trained [Qwen-3-4b-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) and [Qwen-3-4b-Thinking-2507](https://huggingface.co/Qwen/Qwen3-4B-Thinking-2507) on Jupyter Agent Dataset using [TRL](https://github.com/huggingface/trl) and evaluated the agent efficiency on DABstep benchmarks, which evaluates models on their ability to generate code which answers questions about provided datasets.

The dataset helps both models to achieve significant gains **up to 20%** on the DABstep easy score: [![image/png](https://cdn-uploads.huggingface.co/production/uploads/650ed7adf141bc34f91a12ae/WAgyjhdh-ObZ_bmT-9R59.png)](https://cdn-uploads.huggingface.co/production/uploads/650ed7adf141bc34f91a12ae/WAgyjhdh-ObZ_bmT-9R59.png)

We also observed the ability of the dataset to enhance model's EDA and coding skills which improve the hard score: [![image/png](https://cdn-uploads.huggingface.co/production/uploads/650ed7adf141bc34f91a12ae/8FHBTNSpfbCtHY3Ti0G4e.png)](https://cdn-uploads.huggingface.co/production/uploads/650ed7adf141bc34f91a12ae/8FHBTNSpfbCtHY3Ti0G4e.png)

## Dataset Structure

Each example contains the LLM-generated notebook and its respective QA pair, derived from the linked Kaggle notebook using real Kaggle datasets with the following keys:

* `id`: Unique identifier for the notebook and question pair number.
* `messages`: Synthetic notebook in ChatML format which enables out-of-the-box training.
* `question`: Natural-language question grounded in the notebook/dataset.
* `answer`: Verified final answer in short form.
* `edu_score`: Educational quality score used for filtering (LLM-assigned).
* `files_used`: Files used in the original referenced Kaggle notebook for which the analysis was done.
* `packages_used`: Packages used in the original referenced Kaggle notebook whic were used for the analysis.
* `kaggle_dataset_name`: Full Kaggle source dataset name, suited for Kaggle Hub download.
* `executor_type`: Code executor, used for generating execution traces (either E2B or LLM/Qwen-Coder).
* `original_notebook`: Original Kaggle source notebook, used for QA and code generation.
* `tools`: Tool calls used for the notebook generation.

Notes:

* The dataset contains derived synthetic QA pairs and traces; it does not redistribute original Kaggle datasets or full notebook contents.

## Dataset Creation

[![image/png](https://cdn-uploads.huggingface.co/production/uploads/650ed7adf141bc34f91a12ae/Qbu-WR9wcbWVquy7bZlYg.png)](https://cdn-uploads.huggingface.co/production/uploads/650ed7adf141bc34f91a12ae/Qbu-WR9wcbWVquy7bZlYg.png)

### Data Sourcing and Preparation

1. Large-scale deduplication of Kaggle notebooks — Derived from public Kaggle notebooks ([Meta Kaggle Code](https://www.kaggle.com/datasets/kaggle/meta-kaggle-code)) and linked datasets metadata using [Datatrove](https://github.com/huggingface/datatrove/).
2. Downloading linked datasets — Auto-fetched via Kaggle metadata ([Meta Kaggle](https://www.kaggle.com/datasets/kaggle/meta-kaggle)); ensured notebooks are end-to-end runnable for trace execution and agent training.
3. Educational scoring — Used [Qwen-32B](https://huggingface.co/Qwen/Qwen3-32B) scoring notebooks for their educational quality; selected high-quality sections (not whole notebooks) to avoid trivial/broken code - better notebook sources allowed us to yield better synthetic data.
4. Filtering irrelevant notebooks — Excluded LLM-training and non–data analysis notebooks; removed notebooks that didn’t use datasets via an LLM-assisted filter.

You can use sourced Kaggle datasets directly with E2B code execution using the following code:

```
import kagglehub
import e2b_code_interpreter as e2b
from datasets import load_dataset

# load the Jupyter Agent Dataset
ds = load_dataset("jupyter-agent/jupyter-agent-dataset", split="thinking")
# get the kaggle dataset name
dataset_name = ds[0]["kaggle_dataset_name"]
# load the dataset locally from Kaggle Hub
path = kagglehub.dataset_download(dataset_name)
print(path) # this is the folder path where the dataset is downloaded
# initialize sandbox
sandbox_init = e2b.Sandbox(timeout=240)
# write used file to E2B sandbox
file_name = ds[0]["files_used"][0]
file_name = file_name.split('/')[-1] if '/' in file_name else file_name
with open(f"{path}/{file_name}", "rb") as file:
    sandbox_init.files.write(f"/home/user/input/{file_name}", file)
# execute code with E2B
execution = sandbox_init.run_code("<some code>")
```

### Synthetic Notebook Generation

1. QA generation — Produced dataset-grounded QA pairs from cleaned notebooks using a two-step process: (a) [Qwen-32B](https://huggingface.co/Qwen/Qwen3-32B) generates question and candidate answer, (b) another LLM validates with notebook context to reduce hallucinations.
2. Traces generation — Used [Qwen-Coder-480B](https://huggingface.co/Qwen/Qwen3-Coder-480B-A35B-Instruct) for code/thinking; executed with [E2B](https://e2b.dev/) when Kaggle datasets were locally available, otherwise simulated an LLM sandbox with Qwen-Coder.

### Summary

* [Datatrove](https://github.com/huggingface/datatrove/) for large-scale processing of real Kaggle notebooks and their linked Kaggle datasets.
* [Qwen-32B](https://huggingface.co/Qwen/Qwen3-32B) for scoring and QA generation; [Qwen-Coder-480B](https://huggingface.co/Qwen/Qwen3-Coder-480B-A35B-Instruct) for notebook and code execution traces generation.
* [E2B](https://e2b.dev/) for secure, sandboxed execution with authetntic code execution traces.

### Recommendations

Users should be made aware of the risks, biases and limitations of the dataset:

* Licensing and terms: upstream Kaggle notebooks and datasets have their own licenses/ToS. This dataset provides derived artifacts and references; users are responsible for complying with Kaggle ToS and any upstream licenses when accessing original content.
* Data quality: notebooks may contain errors, non-deterministic outputs, or environment-specific behavior. Traces may not be perfectly reproducible across environments.
* LLM-generated artifacts: QA pairs and validations are machine-generated and may contain mistakes. Verify results before use in critical settings.
* Bias: source notebooks and datasets may reflect author/domain biases; generated QAs may inherit those biases.
* Safety: executable traces may include environment-specific code. Run code in secure E2B sandboxes and review before execution.

## Additional Information

### Dataset Creators

1. Baptiste Colle, Hugging Face, [baptiste.colle@huggingface.co](mailto:baptiste.colle@huggingface.co)
2. Hanna Yukhymenko, Hugging Face, [hanna.yukhymenko@huggingface.co](mailto:hanna.yukhymenko@huggingface.co)
3. Leandro von Werra, Hugging Face, [leandro@huggingface.co](mailto:leandro@huggingface.co)

### Licensing Information

This dataset is released under the Apache License 2.0.

* SPDX identifier: Apache-2.0
* License text: <https://www.apache.org/licenses/LICENSE-2.0>

Note: While this dataset is Apache-2.0 licensed, any use of referenced Kaggle notebooks or datasets must comply with Kaggle’s Terms of Service and the original authors’ licenses. This dataset aims to include only derived artifacts (e.g., QA pairs, execution traces, metadata references) and not redistribute upstream data.

### Citation Information

```
@misc{jupyteragentdataset,
      title={Jupyter Agent Dataset},
      author={Baptiste Colle and Hanna Yukhymenko and Leandro von Werra},
      year={2025}
}
```

Downloads last month
:   18,976

Number of rows: 102,778   Total file size: 71.8 GB

## jupyter-agent/jupyter-agent-dataset

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/65bb837dbfb878f46c77de4c/23gZ_lBEwyoqjexFy9QLD.jpeg) #### prithivMLmods/jupyter-agent-qwen3-4b-AIO-GGUF Text Generation • • Updated Sep 11, 2025 • •](https://huggingface.co/prithivMLmods/jupyter-agent-qwen3-4b-AIO-GGUF)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/638721f85c68cf2713b6e1a7/daNRsxludYAL9zZOkZEUK.jpeg) #### gabriellarson/jupyter-agent-qwen3-4b-thinking-GGUF Text Generation • • Updated Sep 15, 2025 • •](https://huggingface.co/gabriellarson/jupyter-agent-qwen3-4b-thinking-GGUF)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/699e9fe28b61edffa615c0c1/j5-0k4dMYJ9Um6VaNUhF0.png) #### rlaope/Qwen3.5-9B-opencode-grpo-lora Text Generation • Updated 11 days ago • •](https://huggingface.co/rlaope/Qwen3.5-9B-opencode-grpo-lora)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/650ed7adf141bc34f91a12ae/IJtr0iyMD3eqODePzo5SH.png) #### jupyter-agent/jupyter-agent-qwen3-4b-thinking Text Generation • • Updated Sep 10, 2025 • •](https://huggingface.co/jupyter-agent/jupyter-agent-qwen3-4b-thinking)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/699e9fe28b61edffa615c0c1/j5-0k4dMYJ9Um6VaNUhF0.png) #### rlaope/Qwen3.5-9B-hermes-grpo-lora Text Generation • Updated 12 days ago • •](https://huggingface.co/rlaope/Qwen3.5-9B-hermes-grpo-lora)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/650ed7adf141bc34f91a12ae/IJtr0iyMD3eqODePzo5SH.png) #### jupyter-agent/jupyter-agent-qwen3-4b-instruct Text Generation • • Updated Sep 10, 2025 • •](https://huggingface.co/jupyter-agent/jupyter-agent-qwen3-4b-instruct)

[Browse 18 models trained on this dataset](https://huggingface.co/models?dataset=dataset:jupyter-agent/jupyter-agent-dataset)

## jupyter-agent/jupyter-agent-dataset 1

[🍳 trl-lib/trl-recipes](https://huggingface.co/spaces/trl-lib/trl-recipes)

## jupyter-agent/jupyter-agent-dataset

[#### Jupyter Agent Blog: https://huggingface.co/blog/jupyter-agent-2 • 4 items • Updated Sep 12, 2025 •](https://huggingface.co/collections/jupyter-agent/jupyter-agent)

Company

[TOS](https://huggingface.co/terms-of-service) [Privacy](https://huggingface.co/privacy) [About](https://huggingface.co/huggingface) [Careers](https://apply.workable.com/huggingface/) 

Website

[Models](https://huggingface.co/models) [Datasets](https://huggingface.co/datasets) [Spaces](https://huggingface.co/spaces) [Pricing](https://huggingface.co/pricing) [Docs](https://huggingface.co/docs)

