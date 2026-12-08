# Dataset Provenance & Licensing — Stanford SNAP `soc-LiveJournal1` (Recipe Only)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | Stanford Network Analysis Project (SNAP) — `soc-LiveJournal1` |
| **Official Page** | https://snap.stanford.edu/data/soc-LiveJournal1.html |
| **Source File** | `https://snap.stanford.edu/data/soc-LiveJournal1.txt.gz` (`4,847,571` nodes, `68,993,773` directed edges) |
| **Upstream License** | No explicit open-content redistribution license on the SNAP data archive |
| **Redistributable as Precompiled `.imps`?** | **NO — Recipe Only** (`redistributable: false`) |

---

## Why Recipe Only?

While Stanford SNAP's C++/Python library is BSD-licensed, the underlying crawled social-network datasets on `snap.stanford.edu/data/` do not carry an explicit third-party redistribution license. **Impulse Graph does not host or mirror precompiled SNAP `.imps` files.** Researchers download directly from Stanford via `prepare.py` and compile locally with `impulse-graph build`.
