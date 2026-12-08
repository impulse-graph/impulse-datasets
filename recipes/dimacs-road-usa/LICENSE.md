# Dataset Provenance & Licensing — 9th DIMACS USA Road Network (Recipe Only)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | 9th DIMACS Implementation Challenge (`USA-road-d.USA`, GAPBS `road` benchmark) |
| **Official Page** | https://www.diag.uniroma1.it/challenge9/download.shtml |
| **Source File** | `https://www.diag.uniroma1.it/challenge9/data/USA-road-d/USA-road-d.USA.gr.gz` (`23,947,347` nodes, `58,333,344` weighted arcs) |
| **Upstream Origin** | U.S. Census Bureau TIGER/Line files processed for the 9th DIMACS Challenge |
| **Redistributable as Precompiled `.imps`?** | **NO — Recipe Only** (`redistributable: false`) |

---

## Why Recipe Only?

Kept as a local build recipe to avoid mirroring large (~1 GB) DIMACS challenge archives on GitHub Releases. `prepare.py` fetches directly from the official DIMACS server and compiles with `impulse-graph build` (preserving `distance` int32 arc weights).
