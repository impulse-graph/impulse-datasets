# Dataset Provenance & Licensing — 9th DIMACS USA Road Network (Recipe Only)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | 9th DIMACS Implementation Challenge (`USA-road-d.USA`, GAPBS `road` benchmark) |
| **Official Page** | https://sparse.tamu.edu/GAP/GAP-road (SuiteSparse mirror of 9th DIMACS Challenge) |
| **Source File** | `https://sparse.tamu.edu/MM/GAP/GAP-road.tar.gz` (`23,947,347` nodes, `57,708,624` symmetrized weighted arcs) |
| **Upstream Origin** | U.S. Census Bureau TIGER/Line files processed for the 9th DIMACS Challenge |
| **Redistributable as Precompiled `.imps`?** | **NO — Recipe Only** (`redistributable: false`) |

---

## Why Recipe Only?

Kept as a local build recipe to avoid mirroring large (~1 GB) DIMACS challenge archives on GitHub Releases. `prepare.py` fetches directly from the official DIMACS server and compiles with `impulse-graph build` (preserving `distance` int32 arc weights).
