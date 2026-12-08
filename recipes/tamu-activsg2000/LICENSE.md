# Dataset Provenance & Licensing — Texas A&M `ACTIVSg2000` (Manual-Download Recipe Only)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | Texas A&M Electric Grid Test Case Repository — `ACTIVSg2000` (2,000-Bus Synthetic Texas Grid) |
| **Official Download Page** | https://electricgrids.engr.tamu.edu/electric-grid-test-cases/activsg2000/ |
| **Primary Publication** | Birchfield, Xu, Gegner, Shetye & Overbye (2017), *IEEE Trans. Power Systems* 32(4):3258–3265 |
| **CEII Status** | Completely synthetic — contains **zero** real utility / Critical Energy Infrastructure Information (CEII) |
| **Upstream Terms** | Free for commercial and non-commercial use; TAMU requests users fill out the download form and cite the publication |
| **Download Mode** | **Manual Browser Download** (`download_mode: manual_browser`) |
| **Redistributable as Precompiled `.imps`?** | **NO — Recipe Only** (`redistributable: false`) |

---

## How to Build Locally

1. Visit https://electricgrids.engr.tamu.edu/electric-grid-test-cases/activsg2000/ and download the `ACTIVSg2000` zip (which contains the MATPOWER `case_ACTIVSg2000.m` file) after submitting TAMU's usage-tracking form.
2. Run `prepare.py` pointing `--input` at your downloaded `.zip` or `case_ACTIVSg2000.m`:
   ```bash
   python3 recipes/tamu-activsg2000/prepare.py --input ~/Downloads/ACTIVSg2000.zip --work-dir /tmp/activsg2000
   impulse-graph build --manifest /tmp/activsg2000/manifest.json -o /tmp/tamu_activsg2000.imps
   python3 recipes/tamu-activsg2000/smoke_test.py --imps /tmp/tamu_activsg2000.imps
   ```
