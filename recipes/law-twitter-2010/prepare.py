#!/usr/bin/env python3
"""
Download twitter-2010.txt.gz (41.65M nodes, 1.47B edges) and emit a manifest.json
for local out-of-core `impulse-graph build`. Requires ~40 GB free disk space.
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

TWITTER_URL = "https://snap.stanford.edu/data/twitter-2010.txt.gz"
N_NODES = 41_652_230


def prepare_twitter_2010(work_dir: Path, include_csc: bool = False) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    gz_path = download_verified(TWITTER_URL, work_dir / "twitter-2010.txt.gz")

    edges_csv = work_dir / "follows.csv"
    if not edges_csv.exists():
        with gzip.open(gz_path, "rt", encoding="utf-8") as fin, edges_csv.open("w", encoding="utf-8", newline="") as fout:
            fout.write("src,tgt\n")
            for line in fin:
                if not line or line.startswith("#"):
                    continue
                parts = line.split()
                if len(parts) >= 2:
                    fout.write(f"{parts[0]},{parts[1]}\n")

    nodes_csv = work_dir / "users.csv"
    if not nodes_csv.exists():
        with nodes_csv.open("w", encoding="utf-8", newline="") as fn:
            w = csv.writer(fn)
            w.writerow(["id"])
            for i in range(N_NODES):
                w.writerow([i])

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": [
            {"id": 0, "name": "User", "key_type": "uint32", "file": "users.csv", "format": "csv", "id_column": "id"}
        ],
        "relations": [
            {
                "name": "FOLLOWS",
                "src_domain": 0,
                "tgt_domain": 0,
                "file": "follows.csv",
                "format": "csv",
                "src_column": "src",
                "tgt_column": "tgt",
                "include_csr": True,
                "include_csc": include_csc,
            }
        ],
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path}")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/law-twitter-2010"))
    p.add_argument("--include-csc", action="store_true", help="Also build reverse CSC (doubles snapshot size)")
    args = p.parse_args()
    prepare_twitter_2010(args.work_dir, include_csc=args.include_csc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
