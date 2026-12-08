# Dataset Provenance & Licensing — Synthetic Coupled Grid (`coupled_grid.imps`)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | Impulse Graph Synthetic Coupled Infrastructure Benchmark (Original Synthetic Data) |
| **Official Homepage** | https://www.impulsegraph.org/research/powergrid/ |
| **Generator Script** | `datasets/coupled-grid/prepare.py` (deterministic `random.Random(42)`) |
| **License** | **CC0 1.0 Universal (Public Domain Dedication)** (`CC0-1.0`) |
| **Official License Statement** | https://creativecommons.org/publicdomain/zero/1.0/ |
| **External Data Downloaded** | None — 100% synthetically generated in-repo |
| **Redistributable as Precompiled `.imps`?** | **YES** (`redistributable: true`) |

---

## Redistribution Rationale & Permission Verification

1. **First-Party Synthetic Origin:** Every vertex (`Substation`, `WaterPump`, `Facility`) and directed edge (`TRANSMITS`, `POWERS`, `SUPPLIES`) is generated deterministically from `prepare.py` (`seed=42`) with **zero real-world critical infrastructure coordinates, utility records, or third-party proprietary data**.
2. **Public Domain Dedication:** The Impulse Graph Contributors dedicate the generated synthetic dataset to the public domain under **CC0 1.0 Universal**, permitting unrestricted commercial, academic, and classroom reuse and redistribution.

## Downstream Usage & Restrictions

* **Legal Restrictions:** None under CC0 1.0.
* **Safety / Accuracy Notice:** This dataset is a synthetic structural benchmark designed for testing multi-domain cascade reachability and 64-lane contingency sweeps—it does not represent any real electrical or municipal water utility topology.
