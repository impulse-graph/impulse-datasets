#!/usr/bin/env python3
"""
Download Harvard PrimeKG kg.csv directly from Harvard Dataverse and emit
per-domain / per-relation CSVs + manifest.json for local `impulse-graph build`.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.common import download_verified, load_imps_metadata  # noqa: E402

PRIMEKG_URL = "https://dataverse.harvard.edu/api/access/datafile/6180620"


def prepare_primekg(work_dir: Path) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    kg_csv = download_verified(PRIMEKG_URL, work_dir / "kg.csv")

    domain_keys: dict[str, set[str]] = defaultdict(set)
    rel_writers: dict[tuple[str, str, str], tuple[object, csv.writer]] = {}
    rel_files: dict[tuple[str, str, str], str] = {}

    try:
        with kg_csv.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                x_type = row["x_type"].strip()
                y_type = row["y_type"].strip()
                x_id = row["x_id"].strip()
                y_id = row["y_id"].strip()
                rel = row["relation"].strip()
                domain_keys[x_type].add(x_id)
                domain_keys[y_type].add(y_id)
                triple = (x_type, rel, y_type)
                if triple not in rel_writers:
                    fname = f"rel_{len(rel_writers):02d}_{x_type}_{rel}_{y_type}.csv".replace("/", "_")
                    fh = (work_dir / fname).open("w", encoding="utf-8", newline="")
                    w = csv.writer(fh)
                    w.writerow(["src", "tgt"])
                    rel_writers[triple] = (fh, w)
                    rel_files[triple] = fname
                rel_writers[triple][1].writerow([x_id, y_id])
    finally:
        for fh, _ in rel_writers.values():
            fh.close()

    dom_names = sorted(domain_keys.keys())
    dom_to_id = {d: i for i, d in enumerate(dom_names)}
    manifest_domains = []
    for d in dom_names:
        did = dom_to_id[d]
        fname = f"dom_{did}_{d}.csv".replace("/", "_")
        with (work_dir / fname).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id"])
            for k in sorted(domain_keys[d]):
                w.writerow([k])
        manifest_domains.append({
            "id": did,
            "name": d,
            "key_type": "string",
            "file": fname,
            "format": "csv",
            "id_column": "id",
        })

    manifest_rels = [
        {
            "name": f"{rel}__{x_type}_to_{y_type}",
            "src_domain": dom_to_id[x_type],
            "tgt_domain": dom_to_id[y_type],
            "file": fname,
            "format": "csv",
            "src_column": "src",
            "tgt_column": "tgt",
            "include_csr": True,
            "include_csc": True,
        }
        for (x_type, rel, y_type), fname in sorted(rel_files.items())
    ]

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": manifest_domains,
        "relations": manifest_rels,
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path} ({len(manifest_domains)} domains, {len(manifest_rels)} relations)")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/harvard-primekg"))
    args = p.parse_args()
    prepare_primekg(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
