#!/usr/bin/env python3
"""
Download Hetionet v1.0 (CC0-1.0) TSV/SIF files from the official hetio/hetionet
repository and emit normalized per-domain / per-relation CSVs + manifest.json
for compilation with `impulse-graph build --manifest <work_dir>/manifest.json`.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.common import download_verified, load_imps_metadata  # noqa: E402

NODES_URL = "https://raw.githubusercontent.com/hetio/hetionet/main/hetnet/tsv/hetionet-v1.0-nodes.tsv"
EDGES_URL = "https://media.githubusercontent.com/media/hetio/hetionet/main/hetnet/tsv/hetionet-v1.0-edges.sif.gz"


def prepare_hetionet(work_dir: Path) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    nodes_file = download_verified(NODES_URL, work_dir / "hetionet-v1.0-nodes.tsv")
    edges_file = download_verified(EDGES_URL, work_dir / "hetionet-v1.0-edges.sif.gz")

    raw_to_dom_key: dict[str, tuple[str, str]] = {}
    domain_rows: dict[str, list[tuple[str, str]]] = defaultdict(list)
    seen_dom_keys: dict[str, set[str]] = defaultdict(set)

    with nodes_file.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            raw_id = row["id"]
            kind = row["kind"]
            name = row["name"].strip()
            suffix = raw_id.split("::", 1)[1] if "::" in raw_id else raw_id
            if kind == "Gene" and name and name not in seen_dom_keys[kind]:
                key = name
            else:
                key = suffix
            seen_dom_keys[kind].add(key)
            raw_to_dom_key[raw_id] = (kind, key)
            domain_rows[kind].append((key, name or key))

    edges_by_triple: dict[tuple[str, str, str], list[tuple[str, str]]] = defaultdict(list)
    with gzip.open(edges_file, "rt", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            src_dom, src_key = raw_to_dom_key[row["source"]]
            tgt_dom, tgt_key = raw_to_dom_key[row["target"]]
            rel = row["metaedge"]
            edges_by_triple[(src_dom, rel, tgt_dom)].append((src_key, tgt_key))
            if src_dom == tgt_dom and rel in {"GiG", "CrC", "DrD"}:
                edges_by_triple[(src_dom, rel, tgt_dom)].append((tgt_key, src_key))

    dom_names = sorted(domain_rows.keys())
    dom_to_id = {d: i for i, d in enumerate(dom_names)}

    manifest_domains = []
    for dom in dom_names:
        did = dom_to_id[dom]
        csv_name = f"domain_{did}_{dom}.csv"
        with (work_dir / csv_name).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "label"])
            w.writerows(domain_rows[dom])
        manifest_domains.append({
            "id": did,
            "name": dom,
            "key_type": "string",
            "file": csv_name,
            "format": "csv",
            "id_column": "id",
        })

    manifest_relations = []
    for r_idx, (src_dom, rel, tgt_dom) in enumerate(sorted(edges_by_triple.keys())):
        csv_name = f"rel_{r_idx:02d}_{rel}.csv"
        with (work_dir / csv_name).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["src", "tgt"])
            w.writerows(edges_by_triple[(src_dom, rel, tgt_dom)])
        manifest_relations.append({
            "name": rel,
            "src_domain": dom_to_id[src_dom],
            "tgt_domain": dom_to_id[tgt_dom],
            "file": csv_name,
            "format": "csv",
            "src_column": "src",
            "tgt_column": "tgt",
            "include_csr": True,
            "include_csc": True,
        })

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": manifest_domains,
        "relations": manifest_relations,
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path} ({len(manifest_domains)} domains, {len(manifest_relations)} relations)")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser(description="Prepare Hetionet v1.0 CSVs + manifest.json for impulse-graph build")
    p.add_argument("--work-dir", type=Path, default=Path("work/hetionet"))
    args = p.parse_args()
    prepare_hetionet(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
