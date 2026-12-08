# Dataset Provenance & Licensing — WashU OmniCellTOSG (`washu_omnicelltosg.imps`)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | OmniCellTOSG — Fuhai Li AI Lab, Washington University in St. Louis |
| **Official Repository** | https://github.com/FuhaiLiAiLab/OmniCellTOSG |
| **Official Dataset Hub** | https://huggingface.co/datasets/FuhaiLiAiLab/OmniCellTOSG_Dataset |
| **Upstream License** | **MIT License** (`MIT`) |
| **Official License Statement** | https://github.com/FuhaiLiAiLab/OmniCellTOSG/blob/main/README.md#-license-and-contributions |
| **Source Files Downloaded** | `internal_edge_index.npy` (Transcript $\to$ Protein), `ppi_edge_index.npy` (Protein $\to$ Protein) |
| **Redistributable as Precompiled `.imps`?** | **YES** (`redistributable: true`) |

---

## Redistribution Rationale & Permission Verification

1. **Upstream License:** The OmniCellTOSG project and dataset repository are released under the **MIT License**, which explicitly grants permission to use, copy, modify, merge, publish, and distribute derivative forms provided the copyright and license notice are preserved.
2. **Notice Preservation:** This `LICENSE.md` and the embedded `.imps` header metadata retain attribution to the Fuhai Li AI Lab (WashU) and the MIT License notice.

## Transformations Performed by Our Build Pipeline

`prepare.py` + `impulse-graph build` converts the NumPy COO edge index arrays into a two-domain `.imps` snapshot:
* Domain `0` (`Transcript`, `412,039` nodes, keys `BMGC_TS000001..BMGC_TS412039`)
* Domain `1` (`Protein`, `121,419` nodes, keys `BMGC_PT000001..BMGC_PT121419`)
* Relation `0` (`ENCODES`: `Transcript -> Protein`, CSR + reverse CSC)
* Relation `1` (`PPI`: `Protein -> Protein`, CSR + reverse CSC)

## Corrections or Takedown Requests

Open an issue at https://github.com/impulse-graph/impulse-datasets/issues for prompt correction or removal.
