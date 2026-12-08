# Dataset Provenance & Licensing — Harvard PrimeKG (Recipe Only)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | PrimeKG — Precision Medicine Knowledge Graph (Zitnik Lab, Harvard Medical School) |
| **Official Homepage** | https://zitniklab.hms.harvard.edu/projects/PrimeKG/ |
| **Official Dataverse DOI** | https://doi.org/10.7910/DVN/IXA7BM |
| **Primary Publication** | Chandak, Huang & Zitnik (2023), *Scientific Data* 10:67 |
| **Upstream License** | Harvard Dataverse `CC0-1.0` wrapper + constituent biomedical database licenses |
| **Redistributable as Precompiled `.imps`?** | **NO — Recipe Only** (`redistributable: false`) |

---

## Why Recipe Only?

Although the PrimeKG Dataverse package carries a CC0-1.0 waiver, PrimeKG integrates ~20 primary biomedical repositories (including DrugBank, DisGeNET, MONDO, Reactome) whose individual licenses continue to apply to constituent records. To avoid any constituent-license ambiguity, **Impulse Graph does not host prebuilt `harvard_primekg.imps` binaries**. Users run `prepare.py` locally to fetch `kg.csv` directly from Harvard Dataverse and compile with `impulse-graph build`.
