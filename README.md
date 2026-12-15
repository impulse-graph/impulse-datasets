# Impulse Graph Datasets (`impulse-datasets`)

Reproducible build recipes, upstream license/provenance documentation, and CI-published precompiled **Impulse Graph Engine** (`.imps`) binary snapshots.

**Zero binary `.imps` files or raw upstream data are committed to Git.** Precompiled `.imps` snapshots are built exclusively in GitHub Actions via the official **`impulse-graph` CLI (`impulse-cli`)** with SLSA Level 3 provenance attestations (`actions/attest-build-provenance`) and published under format-versioned release tags (`fmt-v0.11`).

---

## Repository Structure

* **`published/`** (`redistributable: true`) — Datasets with verified permissive open-data licenses whose precompiled `.imps` files are hosted on [GitHub Releases (`fmt-v0.11`)](https://github.com/impulse-graph/impulse-datasets/releases/tag/fmt-v0.11).
* **`recipes/`** (`redistributable: false`) — Source-only local build recipes for datasets that either exceed GitHub's 2 GiB asset cap, require an interactive browser form, or carry upstream redistribution restrictions. **Never uploaded to GitHub Releases.**

### Published Precompiled Snapshots (`published/`, Release `fmt-v0.11`)

| Folder | Artifact | Scale & Domain | License & Provenance |
| :--- | :--- | :--- | :--- |
| **`published/hetio-hetionet`** | `hetionet.imps` | `47K` V / `2.25M` E — 11 bio domains, 24 rels | `CC0-1.0` ([`LICENSE.md`](published/hetio-hetionet/LICENSE.md)) |
| **`published/washu-omnicelltosg`** | `washu_omnicelltosg.imps` | `533K` V / `16.6M` E — Transcript $\to$ Protein + PPI | `MIT` ([`LICENSE.md`](published/washu-omnicelltosg/LICENSE.md)) |
| **`published/ogb-arxiv`** | `ogb_arxiv.imps` | `169K` V / `1.16M` E — Stanford OGB CS citations | `ODC-By-1.0` ([`LICENSE.md`](published/ogb-arxiv/LICENSE.md)) |
| **`published/pypsa-eur-grid`** | `pypsa_eur_grid.imps` | European HV transmission buses & corridors (OSM) | `ODbL-1.0` ([`LICENSE.md`](published/pypsa-eur-grid/LICENSE.md)) |
| **`published/mitre-attack-enterprise`** | `mitre_attack_enterprise.imps` | MITRE ATT&CK STIX threat KG | `Apache-2.0` ([`LICENSE.md`](published/mitre-attack-enterprise/LICENSE.md)) |
| **`published/impulse-coupled-grid`** | `coupled_grid.imps` | `4.5K` V synthetic coupled power/water/facility | `CC0-1.0` ([`LICENSE.md`](published/impulse-coupled-grid/LICENSE.md)) |
| **`published/impulse-provenance`** | `provenance.imps` | `8.5K` V synthetic OS audit provenance | `CC0-1.0` ([`LICENSE.md`](published/impulse-provenance/LICENSE.md)) |

### Source-Only Local Build Recipes (`recipes/`, Never Hosted)

| Folder | Scale & Domain | Download Mode | Provenance |
| :--- | :--- | :--- | :--- |
| **`recipes/harvard-primekg`** | `129K` V / `8.1M` E precision medicine KG | `direct_http` | [`LICENSE.md`](recipes/harvard-primekg/LICENSE.md) |
| **`recipes/snap-livejournal`** | `4.8M` V / `69M` E Stanford SNAP social graph | `direct_http` | [`LICENSE.md`](recipes/snap-livejournal/LICENSE.md) |
| **`recipes/dimacs-road-usa`** | `23.9M` V / `58.3M` E 9th DIMACS / GAPBS road | `direct_http` | [`LICENSE.md`](recipes/dimacs-road-usa/LICENSE.md) |
| **`recipes/law-twitter-2010`** | `41.65M` V / `1.47B` E GAPBS power-law benchmark | `direct_http` | [`LICENSE.md`](recipes/law-twitter-2010/LICENSE.md) |
| **`recipes/tamu-activsg2000`** | `2,000`-bus synthetic Texas power grid (zero CEII) | `manual_browser` | [`LICENSE.md`](recipes/tamu-activsg2000/LICENSE.md) |

Machine-readable registry: [`catalog.json`](catalog.json).

---

## CI Workflows & Invariants

1. **Repo Invariant Lint (`scripts/lint_repo.py`):** Enforces zero committed binary blobs, mandatory `LICENSE.md` (`> 150 B`), `published/*` $\iff$ `redistributable: true`, `recipes/*` $\iff$ `redistributable: false`, and `catalog.json` sync.
2. **Manual Build & Publish (`.github/workflows/build-dataset.yml`):** `workflow_dispatch` only; targets `published/*` exclusively, compiles with official `impulse-graph` CLI, validates `--strict-alignment`, runs `smoke_test.py`, attaches SLSA L3 provenance, and uploads `<artifact>.imps` + `.sha256` + `.LICENSE.md` to `fmt-v0.11`.
3. **Binary Compatibility Verification (`.github/workflows/verify-compat.yml`):** Downloads already-published `.imps` from `fmt-v0.11` and runs `smoke_test.py` against new engine versions **without rebuilding**.
4. **Periodic Source Health (`.github/workflows/source-health.yml`):** Monthly cron checking upstream URL liveness (`head_only` / `homepage_only`) and dry-run fast builds (`full_build`), automatically skipping form-gated manual downloads.

---

## Takedown / Asset Removal Procedure

Because zero binary snapshots or upstream data files live in Git history, removing a published dataset takes `< 30 seconds` with no history rewrite:

```bash
gh release delete-asset fmt-v0.11 <artifact>.imps --yes
gh release delete-asset fmt-v0.11 <artifact>.imps.sha256 --yes
gh release delete-asset fmt-v0.11 <artifact>.imps.LICENSE.md --yes
# Then move published/<name> -> recipes/<name> (or remove) and update catalog.json
```

---

## Running a Recipe Locally

```bash
python3 published/impulse-coupled-grid/prepare.py --work-dir /tmp/coupled-grid
impulse-graph build --manifest /tmp/coupled-grid/manifest.json -o /tmp/coupled_grid.imps
impulse-graph snapshot validate /tmp/coupled_grid.imps --strict-alignment
python3 published/impulse-coupled-grid/smoke_test.py --imps /tmp/coupled_grid.imps
```

## Citation

When using datasets from this repository in academic work, please cite **both** the original upstream dataset publication (see each dataset's `LICENSE.md` / `dataset.yaml`) and this collection ([`CITATION.cff`](CITATION.cff)):

```bibtex
@dataset{granden2026impulsedatasets,
  author  = {Granden, Jesse},
  title   = {{Impulse Graph Datasets (impulse-datasets)}},
  version = {fmt-v0.11},
  year    = {2026},
  license = {Apache-2.0},
  url     = {https://github.com/impulse-graph/impulse-datasets}
}
```

---

Build scripts and workflows in this repository are licensed under **[Apache 2.0](LICENSE)**.
