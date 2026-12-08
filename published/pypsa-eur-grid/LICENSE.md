# Dataset Provenance & Licensing — PyPSA-Eur European Transmission Grid (`pypsa_eur_grid.imps`)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | Prebuilt Electricity Network for PyPSA-Eur (based on OpenStreetMap Data, v0.6) |
| **Official Documentation** | https://pypsa-eur.readthedocs.io/ |
| **Official Zenodo Record** | https://zenodo.org/records/14144752 (`DOI: 10.5281/zenodo.14144752`) |
| **Upstream License** | **Open Data Commons Open Database License v1.0** (`ODbL-1.0`) |
| **Official License Statement** | https://opendatacommons.org/licenses/odbl/1-0/ (and Zenodo record `14144752`) |
| **Source Files Downloaded** | `buses.csv`, `lines.csv` |
| **Redistributable as Precompiled `.imps`?** | **YES** (`redistributable: true`) |

---

## Redistribution Rationale & Permission Verification

1. **Explicit Open Database License (`ODbL-1.0`):** Derived from OpenStreetMap and published on Zenodo under ODbL v1.0, which explicitly permits sharing, structural conversion into derivative database formats (`.imps`), and commercial/non-commercial redistribution provided:
    * **Attribution** is given to OpenStreetMap Contributors and PyPSA-Eur Contributors (preserved in this `LICENSE.md` and `.imps` metadata).
    * **Share-Alike & Keep Open:** The compiled `.imps` derivative remains under ODbL-1.0, and the complete transformation recipe (`prepare.py`) is publicly open in this repository.

## Downstream Usage & Restrictions

* Users redistributing derivatives of `pypsa_eur_grid.imps` must maintain ODbL-1.0 terms and attribution to OpenStreetMap & PyPSA-Eur Contributors.

## Transformations Performed by Our Build Pipeline

`prepare.py` + `impulse-graph build` extracts `bus_id` (and nominal voltage `voltage`) from `buses.csv` and directed/symmetric `bus0` $\leftrightarrow$ `bus1` transmission corridors from `lines.csv` into:
* Domain `0` (`Bus`, string keys, `voltage` float32 attribute)
* Relation `0` (`TRANSMISSION_LINE`: `Bus -> Bus`, symmetric CSR + reverse CSC)

## Corrections or Takedown Requests

Open an issue at https://github.com/impulse-graph/impulse-datasets/issues for prompt correction or removal.
