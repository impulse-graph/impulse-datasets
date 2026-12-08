# Dataset Provenance & Licensing — Stanford OGB `ogbn-arxiv` (`ogb_arxiv.imps`)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | Open Graph Benchmark (OGB) — `ogbn-arxiv` (Stanford SNAP Group) |
| **Official Documentation** | https://ogb.stanford.edu/docs/nodeprop/#ogbn-arxiv |
| **Official Repository** | https://github.com/snap-stanford/ogb |
| **Primary Publication** | Hu et al. (NeurIPS 2020), *Open Graph Benchmark: Datasets for Machine Learning on Graphs* |
| **Upstream License** | **Open Data Commons Attribution License v1.0** (`ODC-By-1.0`) |
| **Official License Statement** | https://opendatacommons.org/licenses/by/1-0/ (per OGB documentation for `ogbn-arxiv`) |
| **Source File Downloaded** | `https://snap.stanford.edu/ogb/data/nodeproppred/arxiv.zip` |
| **Redistributable as Precompiled `.imps`?** | **YES** (`redistributable: true`) |

---

## Redistribution Rationale & Permission Verification

1. **Explicit Open Data License:** `ogbn-arxiv` is published under the **ODC-By-1.0** (Open Data Commons Attribution) license, which explicitly permits sharing, creating derivative databases, and redistributing in alternate binary formats provided attribution is preserved.
2. **Attribution Preserved:** Attribution to the Open Graph Benchmark (Stanford SNAP), Microsoft Academic Graph (ODC-By), and arXiv is preserved in this `LICENSE.md` and embedded in the `.imps` header metadata.

## Transformations Performed by Our Build Pipeline

`prepare.py` + `impulse-graph build` extracts `arxiv/raw/edge.csv.gz`, `node_year.csv.gz`, and `node-feat.csv.gz` into:
* Domain `0` (`Paper`, `169,343` nodes, integer IDs `0..169342`, `year` int32 attribute, optional `128-dim` float32 embedding attachment)
* Relation `0` (`CITES`: `Paper -> Paper`, `1,166,243` directed citation edges, CSR + reverse CSC)

## Corrections or Takedown Requests

Open an issue at https://github.com/impulse-graph/impulse-datasets/issues for prompt correction or removal.
