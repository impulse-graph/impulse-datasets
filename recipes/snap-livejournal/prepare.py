#!/usr/bin/env python3
"""
Download Stanford SNAP soc-LiveJournal1.txt.gz directly from snap.stanford.edu
and emit CSVs + manifest.json for local `impulse-graph build`.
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

SNAP_URL = "https://snap.stanford.edu/data/soc-LiveJournal1.txt.gz"


def prepare_snap_lj(work_dir: Path) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    gz_path = download_verified(SNAP_URL, work_dir / "soc-LiveJournal1.txt.gz")

    max_node = 0
    edge_count = 0
    with (
        gzip.open(gz_path, "rt", encoding="utf-8") as fin,
        (work_dir / "edges.csv").open("w", encoding="utf-8", newline="") as fout,
    ):
        w = csv.writer(fout)
        w.writerow(["src", "tgt"])
        for line in fin:
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) >= 2:
                u, v = int(parts[0]), int(parts[1])
                if u > max_node:
                    max_node = u
                if v > max_node:
                    max_node = v
                w.writerow([u, v])
                edge_count += 1

    with (work_dir / "nodes.csv").open("w", encoding="utf-8", newline="") as fn:
        w = csv.writer(fn)
        w.writerow(["id"])
        for i in range(max_node + 1):
            w.writerow([i])

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": [
            {"id": 0, "name": "User", "key_type": "uint32", "file": "nodes.csv", "format": "csv", "id_column": "id"}
        ],
        "relations": [
            {
                "name": "FOLLOWS",
                "src_domain": 0,
                "tgt_domain": 0,
                "file": "edges.csv",
                "format": "csv",
                "src_column": "src",
                "tgt_column": "tgt",
                "include_csr": True,
                "include_csc": True,
            }
        ],
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path} ({max_node + 1:,} nodes, {edge_count:,} edges)")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/snap-livejournal"))
    args = p.parse_args()
    prepare_snap_lj(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
