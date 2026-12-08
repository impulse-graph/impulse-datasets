# Dataset Provenance & Licensing — Hetionet v1.0 (`hetionet.imps`)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | Hetionet v1.0 (Project Rephetio) |
| **Official Homepage** | https://het.io/ |
| **Official Repository** | https://github.com/hetio/hetionet |
| **Primary Publication** | Himmelstein et al., *eLife* 2017;6:e26726 — https://doi.org/10.7554/eLife.26726 |
| **Upstream License** | **CC0 1.0 Universal (Public Domain Dedication)** (`CC0-1.0`) |
| **Official License Statement** | https://github.com/hetio/hetionet/blob/main/README.md#license |
| **Source Files Downloaded** | `hetnet/tsv/hetionet-v1.0-nodes.tsv`, `hetnet/tsv/hetionet-v1.0-edges.sif.gz` |
| **Redistributable as Precompiled `.imps`?** | **YES** (`redistributable: true`) |

---

## Redistribution Rationale & Permission Verification

1. **Upstream Dedication:** The Hetionet v1.0 release is explicitly dedicated to the public domain under **CC0 1.0 Universal** (see [hetio/hetionet `README.md#license`](https://github.com/hetio/hetionet/blob/main/README.md#license) and the *eLife* publication data-availability section).
2. **Third-Party Source Vetting Already Performed Upstream:** As documented in Himmelstein et al. (2017), the Hetionet authors specifically excluded or filtered non-redistributable / restrictive proprietary fields from upstream biomedical databases (e.g., restricted DrugBank fields) before releasing Hetionet v1.0 under CC0 1.0 so downstream researchers and tools may freely redistribute derivative formats.
3. **Permitted Derivative Formats:** CC0 1.0 waives copyright and related rights worldwide, explicitly permitting commercial and non-commercial copying, modification, structural conversion into binary formats (`.imps`), and redistribution without further permission.

## Downstream Usage & Attribution Etiquette

* **Legal Restrictions:** None under CC0 1.0.
* **Academic Etiquette:** When using `hetionet.imps` in publications, please cite the original Hetionet paper:
  > Himmelstein DS et al. (2017). *Systematic integration of biomedical knowledge prioritizes drugs for repurposing.* eLife 6:e26726. https://doi.org/10.7554/eLife.26726

## Transformations Performed by Our Build Pipeline

`prepare.py` + `impulse-graph build` performs **structural layout conversion only**:
* Splits `hetionet-v1.0-nodes.tsv` into 11 domain CSVs (`Disease`, `Gene`, `Compound`, `Pathway`, etc.), assigning clean unique HGNC symbols for `Gene` nodes and preserving canonical CURIEs (`DOID:...`, `DB...`) for all other domains.
* Splits `hetionet-v1.0-edges.sif.gz` into 24 typed relation CSVs (symmetrizing undirected `GiG`, `CrC`, and `DrD` metaedges for CSR traversal) and compiles forward CSR + reverse CSC arrays into `.imps` (`0x000B`).
* No biological facts, edges, or entity memberships are added or altered.

## Corrections or Takedown Requests

If you represent an upstream rights holder and believe any attribution, license link, or redistribution determination here needs correction or removal, please open an issue at https://github.com/impulse-graph/impulse-datasets/issues for prompt action.
