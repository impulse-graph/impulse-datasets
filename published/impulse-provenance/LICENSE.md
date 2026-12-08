# Dataset Provenance & Licensing — Synthetic OS Provenance (`provenance.imps`)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | Impulse Graph Synthetic OS Provenance & Attack Graph Benchmark (Original Synthetic Data) |
| **Official Homepage** | https://www.impulsegraph.org/research/cyber/ |
| **Generator Script** | `datasets/provenance/prepare.py` (deterministic `random.Random(42)`) |
| **License** | **CC0 1.0 Universal (Public Domain Dedication)** (`CC0-1.0`) |
| **Official License Statement** | https://creativecommons.org/publicdomain/zero/1.0/ |
| **External Data Downloaded** | None — 100% synthetically generated in-repo |
| **Redistributable as Precompiled `.imps`?** | **YES** (`redistributable: true`) |

---

## Redistribution Rationale & Permission Verification

1. **First-Party Synthetic Origin:** All `Process`, `File`, and `Socket` entities and `SPAWNED` / `WROTE_FILE` / `OPENED_NET` audit edges are generated deterministically from `prepare.py` (`seed=42`) using RFC 1918 private addresses (`10.0.x.x`) and synthetic paths—containing **zero real host telemetry, PII, or third-party log captures**.
2. **Public Domain Dedication:** Dedicated to the public domain under **CC0 1.0 Universal** for unrestricted academic, benchmark, and commercial reuse.

## Downstream Usage & Restrictions

* **Legal Restrictions:** None under CC0 1.0.
* **Scope Notice:** Intended strictly for benchmarking bidirectional CSR/CSC provenance traversals, cyclic fixpoint closure, and multi-lane IOC correlation.
