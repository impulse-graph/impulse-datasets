#!/usr/bin/env python3
"""
Download PyPSA-Eur Prebuilt OpenStreetMap European HV Transmission Grid (ODbL-1.0)
from Zenodo record 14144752 and emit normalized CSVs + manifest.json for `impulse-graph build`.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.common import download_verified, load_imps_metadata  # noqa: E402

ZENODO_BASE = "https://zenodo.org/records/14144752/files"


def prepare_pypsa_eur(work_dir: Path) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    buses_raw = download_verified(f"{ZENODO_BASE}/buses.csv", work_dir / "buses_raw.csv")
    lines_raw = download_verified(f"{ZENODO_BASE}/lines.csv", work_dir / "lines_raw.csv")

    bus_ids: set[str] = set()
    bus_rows: list[tuple[str, float]] = []
    with buses_raw.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        id_col = "bus_id" if "bus_id" in (reader.fieldnames or []) else (reader.fieldnames or ["id"])[0]
        volt_col = "voltage" if "voltage" in (reader.fieldnames or []) else ("v_nom" if "v_nom" in (reader.fieldnames or []) else None)
        for row in reader:
            bid = row[id_col].strip()
            if not bid or bid in bus_ids:
                continue
            bus_ids.add(bid)
            try:
                v = float(row[volt_col]) if volt_col and row.get(volt_col) else 0.0
            except ValueError:
                v = 0.0
            bus_rows.append((bid, v))

    line_rows: list[tuple[str, str]] = []
    with lines_raw.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            b0 = row.get("bus0", "").strip()
            b1 = row.get("bus1", "").strip()
            if b0 in bus_ids and b1 in bus_ids and b0 != b1:
                line_rows.append((b0, b1))
                line_rows.append((b1, b0))  # undirected AC corridor

    with (work_dir / "buses.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "voltage_kv"])
        w.writerows(bus_rows)

    with (work_dir / "lines.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["src", "tgt"])
        w.writerows(line_rows)

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": [
            {
                "id": 0,
                "name": "Bus",
                "key_type": "string",
                "file": "buses.csv",
                "format": "csv",
                "id_column": "id",
                "attributes": [{"name": "voltage_kv", "column": "voltage_kv", "type": "float32"}],
            }
        ],
        "relations": [
            {
                "name": "TRANSMISSION_LINE",
                "src_domain": 0,
                "tgt_domain": 0,
                "file": "lines.csv",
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
    print(f"Prepared {manifest_path} ({len(bus_rows):,} buses, {len(line_rows):,} directed line edges)")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/pypsa-eur-grid"))
    args = p.parse_args()
    prepare_pypsa_eur(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
