legacy-datasets/wikipedia · Datasets at Hugging Face 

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

[legacy-datasets](https://huggingface.co/legacy-datasets) /[wikipedia](https://huggingface.co/datasets/legacy-datasets/wikipedia)

Tasks:  [Text Generation](https://huggingface.co/datasets?task_categories=task_categories%3Atext-generation)  [Fill-Mask](https://huggingface.co/datasets?task_categories=task_categories%3Afill-mask)

Sub-tasks:  [language-modeling](https://huggingface.co/datasets?task_ids=task_ids%3Alanguage-modeling)  [masked-language-modeling](https://huggingface.co/datasets?task_ids=task_ids%3Amasked-language-modeling)

Languages:  [Afar](https://huggingface.co/datasets?language=language%3Aaa)  [Abkhaz](https://huggingface.co/datasets?language=language%3Aab)  [Achinese](https://huggingface.co/datasets?language=language%3Aace)

Size:  [n<1K](https://huggingface.co/datasets?size_categories=size_categories%3An%3C1K)

License:

[Files Files and versions xet](https://huggingface.co/datasets/legacy-datasets/wikipedia/tree/main)  [23](https://huggingface.co/datasets/legacy-datasets/wikipedia/discussions)

The Dataset Viewer has been disabled on this dataset.

* [Dataset Structure](https://huggingface.co/datasets/legacy-datasets/wikipedia#dataset-structure "Dataset Structure")
    + [Data Instances](https://huggingface.co/datasets/legacy-datasets/wikipedia#data-instances "Data Instances")
    + [Data Fields](https://huggingface.co/datasets/legacy-datasets/wikipedia#data-fields "Data Fields")
    + [Data Splits](https://huggingface.co/datasets/legacy-datasets/wikipedia#data-splits "Data Splits")
* [Dataset Creation](https://huggingface.co/datasets/legacy-datasets/wikipedia#dataset-creation "Dataset Creation")
    + [Curation Rationale](https://huggingface.co/datasets/legacy-datasets/wikipedia#curation-rationale "Curation Rationale")
    + [Source Data](https://huggingface.co/datasets/legacy-datasets/wikipedia#source-data "Source Data")
    + [Annotations](https://huggingface.co/datasets/legacy-datasets/wikipedia#annotations "Annotations")
    + [Personal and Sensitive Information](https://huggingface.co/datasets/legacy-datasets/wikipedia#personal-and-sensitive-information "Personal and Sensitive Information")
* [Considerations for Using the Data](https://huggingface.co/datasets/legacy-datasets/wikipedia#considerations-for-using-the-data "Considerations for Using the Data")
    + [Social Impact of Dataset](https://huggingface.co/datasets/legacy-datasets/wikipedia#social-impact-of-dataset "Social Impact of Dataset")
    + [Discussion of Biases](https://huggingface.co/datasets/legacy-datasets/wikipedia#discussion-of-biases "Discussion of Biases")
    + [Other Known Limitations](https://huggingface.co/datasets/legacy-datasets/wikipedia#other-known-limitations "Other Known Limitations")
* [Additional Information](https://huggingface.co/datasets/legacy-datasets/wikipedia#additional-information "Additional Information")
    + [Dataset Curators](https://huggingface.co/datasets/legacy-datasets/wikipedia#dataset-curators "Dataset Curators")
    + [Licensing Information](https://huggingface.co/datasets/legacy-datasets/wikipedia#licensing-information "Licensing Information")
    + [Citation Information](https://huggingface.co/datasets/legacy-datasets/wikipedia#citation-information "Citation Information")
    + [Contributions](https://huggingface.co/datasets/legacy-datasets/wikipedia#contributions "Contributions")

# Dataset Card for Wikipedia

### Dataset Summary

Wikipedia dataset containing cleaned articles of all languages.
The datasets are built from the Wikipedia dump
(<https://dumps.wikimedia.org/>) with one split per language. Each example
contains the content of one full Wikipedia article with cleaning to strip
markdown and unwanted sections (references, etc.).

The articles are parsed using the `mwparserfromhell` tool, which can be installed with:

```
pip install mwparserfromhell
```

Then, you can load any subset of Wikipedia per language and per date this way:

```
from datasets import load_dataset

load_dataset("wikipedia", language="sw", date="20220120")
```

> You can specify `num_proc=` in `load_dataset` to generate the dataset in parallel.

You can find the full list of languages and dates [here](https://dumps.wikimedia.org/backup-index.html).

Some subsets of Wikipedia have already been processed by HuggingFace, and you can load them just with:

```
from datasets import load_dataset

load_dataset("wikipedia", "20220301.en")
```

The list of pre-processed subsets is:

* "20220301.de"
* "20220301.en"
* "20220301.fr"
* "20220301.frr"
* "20220301.it"
* "20220301.simple"

### Supported Tasks and Leaderboards

The dataset is generally used for Language Modeling.

### Languages

You can find the list of languages [here](https://meta.wikimedia.org/wiki/List_of_Wikipedias).

## Dataset Structure

### Data Instances

An example looks as follows:

```
{'id': '1',
 'url': 'https://simple.wikipedia.org/wiki/April',
 'title': 'April',
 'text': 'April is the fourth month...'
}
```

Some subsets of Wikipedia have already been processed by HuggingFace, as you can see below:

#### 20220301.de

* **Size of downloaded dataset files:** 5.34 GB
* **Size of the generated dataset:** 8.91 GB
* **Total amount of disk used:** 14.25 GB

#### 20220301.en

* **Size of downloaded dataset files:** 11.69 GB
* **Size of the generated dataset:** 20.28 GB
* **Total amount of disk used:** 31.96 GB

#### 20220301.fr

* **Size of downloaded dataset files:** 4.22 GB
* **Size of the generated dataset:** 7.38 GB
* **Total amount of disk used:** 11.60 GB

#### 20220301.frr

* **Size of downloaded dataset files:** 4.53 MB
* **Size of the generated dataset:** 9.13 MB
* **Total amount of disk used:** 13.66 MB

#### 20220301.it

* **Size of downloaded dataset files:** 2.71 GB
* **Size of the generated dataset:** 4.54 GB
* **Total amount of disk used:** 7.25 GB

#### 20220301.simple

* **Size of downloaded dataset files:** 133.89 MB
* **Size of the generated dataset:** 235.07 MB
* **Total amount of disk used:** 368.96 MB

### Data Fields

The data fields are the same among all configurations:

* `id` (`str`): ID of the article.
* `url` (`str`): URL of the article.
* `title` (`str`): Title of the article.
* `text` (`str`): Text content of the article.

### Data Splits

Here are the number of examples for several configurations:

| name            | train   |
| --------------- | ------- |
| 20220301.de     | 2665357 |
| 20220301.en     | 6458670 |
| 20220301.fr     | 2402095 |
| 20220301.frr    | 15199   |
| 20220301.it     | 1743035 |
| 20220301.simple | 205328  |

## Dataset Creation

### Curation Rationale

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

### Source Data

#### Initial Data Collection and Normalization

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

#### Who are the source language producers?

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

### Annotations

#### Annotation process

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

#### Who are the annotators?

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

### Personal and Sensitive Information

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

## Considerations for Using the Data

### Social Impact of Dataset

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

### Discussion of Biases

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

### Other Known Limitations

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

## Additional Information

### Dataset Curators

[More Information Needed](https://github.com/huggingface/datasets/blob/master/CONTRIBUTING.md#how-to-contribute-to-the-dataset-cards)

### Licensing Information

Most of Wikipedia's text and many of its images are co-licensed under the [Creative Commons Attribution-ShareAlike 3.0 Unported License](https://en.wikipedia.org/wiki/Wikipedia:Text_of_Creative_Commons_Attribution-ShareAlike_3.0_Unported_License) (CC BY-SA) and the [GNU Free Documentation License](https://en.wikipedia.org/wiki/Wikipedia:Text_of_the_GNU_Free_Documentation_License) (GFDL) (unversioned, with no invariant sections, front-cover texts, or back-cover texts).

Some text has been imported only under CC BY-SA and CC BY-SA-compatible license and cannot be reused under GFDL; such
text will be identified on the page footer, in the page history, or on the discussion page of the article that utilizes
the text.

### Citation Information

```
@ONLINE{wikidump,
    author = "Wikimedia Foundation",
    title  = "Wikimedia Downloads",
    url    = "https://dumps.wikimedia.org"
}
```

### Contributions

Thanks to [@lewtun](https://github.com/lewtun), [@mariamabarham](https://github.com/mariamabarham), [@thomwolf](https://github.com/thomwolf), [@lhoestq](https://github.com/lhoestq), [@patrickvonplaten](https://github.com/patrickvonplaten) for adding this dataset.

Downloads last month
:   41,859

[Homepage: dumps.wikimedia.org](https://dumps.wikimedia.org)   Total file size: 24.1 GB

## legacy-datasets/wikipedia

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/5dd96eb166059660ed1ee413/TmmBAiyUIfm_mM3OtySkw.png) #### google-bert/bert-base-uncased Fill-Mask • • Updated Feb 19, 2024 • • •](https://huggingface.co/google-bert/bert-base-uncased)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/5dd96eb166059660ed1ee413/Kdjz9yPqcoWdSO-GygEfC.png) #### FacebookAI/roberta-base Fill-Mask • • Updated Feb 19, 2024 • • •](https://huggingface.co/FacebookAI/roberta-base)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/5dd96eb166059660ed1ee413/XniwDjCjqOX6V4X4s5bIE.png) #### distilbert/distilbert-base-uncased Fill-Mask • • Updated May 6, 2024 • • •](https://huggingface.co/distilbert/distilbert-base-uncased)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/5dd96eb166059660ed1ee413/Kdjz9yPqcoWdSO-GygEfC.png) #### FacebookAI/roberta-large Fill-Mask • • Updated Feb 19, 2024 • • •](https://huggingface.co/FacebookAI/roberta-large)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/5dd96eb166059660ed1ee413/TmmBAiyUIfm_mM3OtySkw.png) #### google-bert/bert-base-cased Fill-Mask • • Updated Feb 19, 2024 • • •](https://huggingface.co/google-bert/bert-base-cased)

[![](https://cdn-avatars.huggingface.co/v1/production/uploads/5dd96eb166059660ed1ee413/TmmBAiyUIfm_mM3OtySkw.png) #### google-bert/bert-base-multilingual-uncased Fill-Mask • • Updated Feb 19, 2024 • • •](https://huggingface.co/google-bert/bert-base-multilingual-uncased)

[Browse 1950 models trained on this dataset](https://huggingface.co/models?dataset=dataset:legacy-datasets/wikipedia)

## legacy-datasets/wikipedia 24

[🚀 zjunlp/EasyEdit](https://huggingface.co/spaces/zjunlp/EasyEdit)  [✍🏼 WordLift/entity-linking](https://huggingface.co/spaces/WordLift/entity-linking)  [🏆 MaksPun/rag-ukraine-history](https://huggingface.co/spaces/MaksPun/rag-ukraine-history)  [🎵 wilooper/lyrica](https://huggingface.co/spaces/wilooper/lyrica)  [🔥 eduardofv/multilang\_semantic\_search\_wikisimple](https://huggingface.co/spaces/eduardofv/multilang_semantic_search_wikisimple)  [🏆 smhavens/AnalogyArcade](https://huggingface.co/spaces/smhavens/AnalogyArcade)  [📱 nishparadox/tiktokify](https://huggingface.co/spaces/nishparadox/tiktokify)  [📚 fizban/simiandb](https://huggingface.co/spaces/fizban/simiandb)

Company

[TOS](https://huggingface.co/terms-of-service) [Privacy](https://huggingface.co/privacy) [About](https://huggingface.co/huggingface) [Careers](https://apply.workable.com/huggingface/) 

Website

[Models](https://huggingface.co/models) [Datasets](https://huggingface.co/datasets) [Spaces](https://huggingface.co/spaces) [Pricing](https://huggingface.co/pricing) [Docs](https://huggingface.co/docs)

