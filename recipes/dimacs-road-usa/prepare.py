#!/usr/bin/env python3
"""
Download 9th DIMACS USA-road-d.USA.gr.gz and emit normalized CSVs + manifest.json
(with int32 distance weights) for local `impulse-graph build`.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.common import download_verified, load_imps_metadata  # noqa: E402

DIMACS_URL = "https://www.diag.uniroma1.it/challenge9/data/USA-road-d/USA-road-d.USA.gr.gz"


def prepare_dimacs_road(work_dir: Path) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    gz_path = download_verified(DIMACS_URL, work_dir / "USA-road-d.USA.gr.gz")

    n_nodes = 0
    edge_count = 0
    with (
        gzip.open(gz_path, "rt", encoding="utf-8") as fin,
        (work_dir / "roads.csv").open("w", encoding="utf-8", newline="") as fout,
    ):
        w = csv.writer(fout)
        w.writerow(["src", "tgt", "distance"])
        for line in fin:
            if line.startswith("p "):
                parts = line.split()
                n_nodes = int(parts[2])
            elif line.startswith("a "):
                _, u, v, d = line.split()
                w.writerow([int(u) - 1, int(v) - 1, int(d)])
                edge_count += 1

    with (work_dir / "intersections.csv").open("w", encoding="utf-8", newline="") as fn:
        w = csv.writer(fn)
        w.writerow(["id"])
        for i in range(n_nodes):
            w.writerow([i])

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": [
            {"id": 0, "name": "Intersection", "key_type": "uint32", "file": "intersections.csv", "format": "csv", "id_column": "id"}
        ],
        "relations": [
            {
                "name": "ROAD",
                "src_domain": 0,
                "tgt_domain": 0,
                "file": "roads.csv",
                "format": "csv",
                "src_column": "src",
                "tgt_column": "tgt",
                "include_csr": True,
                "include_csc": True,
                "attributes": [{"name": "distance", "column": "distance", "type": "int32"}],
            }
        ],
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path} ({n_nodes:,} intersections, {edge_count:,} weighted arcs)")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/dimacs-road-usa"))
    args = p.parse_args()
    prepare_dimacs_road(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
