# Dataset Provenance & Licensing — `twitter-2010` (Recipe Only)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | Kwak et al. (WWW 2010) / LAW Milan / SNAP `twitter-2010` (GAPBS `twitter` benchmark) |
| **Official Page** | https://law.di.unimi.it/webdata/twitter-2010/ |
| **Scale** | `41,652,230` nodes, `1,468,365,182` directed edges (`~6.04 GB` `.imps` CSR) |
| **Redistributable as Precompiled `.imps`?** | **NO — Recipe Only** (`redistributable: false`) |

---

## Why Recipe Only?

1. **Exceeds GitHub Releases 2 GiB Per-Asset Cap:** Compiled `.imps` is `~6.04 GB` (CSR) / `~12 GB` (CSR+CSC).
2. **Upstream Crawl Terms:** Collected social-network crawl for academic research without an explicit third-party redistribution license.

Researchers run `prepare.py` on a workstation or cluster with `>= 40 GB` free disk space and compile locally via `impulse-graph build`.
