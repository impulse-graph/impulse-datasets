#!/usr/bin/env python3
"""
Download Stanford OGB ogbn-arxiv (ODC-By-1.0) arxiv.zip and emit normalized CSVs
+ manifest.json for `impulse-graph build`.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.common import download_verified, load_imps_metadata  # noqa: E402

ARXIV_URL = "https://snap.stanford.edu/ogb/data/nodeproppred/arxiv.zip"


def prepare_ogb_arxiv(work_dir: Path) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    zpath = download_verified(ARXIV_URL, work_dir / "arxiv.zip")

    with zipfile.ZipFile(zpath, "r") as zf:
        with zf.open("arxiv/raw/node_year.csv.gz") as raw_gz, gzip.open(raw_gz, "rt", encoding="utf-8") as f:
            years = [int(line.strip()) for line in f if line.strip()]

        with (work_dir / "papers.csv").open("w", encoding="utf-8", newline="") as out_f:
            w = csv.writer(out_f)
            w.writerow(["id", "year"])
            for nid, yr in enumerate(years):
                w.writerow([nid, yr])

        with (
            zf.open("arxiv/raw/edge.csv.gz") as raw_gz,
            gzip.open(raw_gz, "rt", encoding="utf-8") as f,
            (work_dir / "cites.csv").open("w", encoding="utf-8", newline="") as out_f,
        ):
            w = csv.writer(out_f)
            w.writerow(["src", "tgt"])
            for line in f:
                line = line.strip()
                if not line:
                    continue
                s, t = line.split(",")
                w.writerow([int(s), int(t)])

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": [
            {
                "id": 0,
                "name": "Paper",
                "key_type": "uint32",
                "file": "papers.csv",
                "format": "csv",
                "id_column": "id",
                "attributes": [{"name": "year", "column": "year", "type": "int32"}],
            }
        ],
        "relations": [
            {
                "name": "CITES",
                "src_domain": 0,
                "tgt_domain": 0,
                "file": "cites.csv",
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
    print(f"Prepared {manifest_path} ({len(years):,} Paper nodes)")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/ogb-arxiv"))
    args = p.parse_args()
    prepare_ogb_arxiv(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
