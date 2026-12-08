#!/usr/bin/env python3
"""
Generate deterministic synthetic coupled power-water-facility CSVs + manifest.json
for compilation with `impulse-graph build --manifest <work_dir>/manifest.json`.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.common import load_imps_metadata  # noqa: E402


def prepare_coupled_grid(work_dir: Path, n_subs: int = 2_000, n_pumps: int = 1_000, n_facs: int = 1_500) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)

    subs = [f"SUB_{i:03d}" for i in range(n_subs)]
    pumps = [f"PUMP_{i:04d}" for i in range(n_pumps)]
    facs = ["HOSPITAL_MAIN"] + [f"FAC_{i:04d}" for i in range(1, n_facs)]

    tx_edges: list[tuple[str, str]] = []
    for i in range(n_subs):
        if (i + 1) % 25 != 0 and i + 1 < n_subs:
            tx_edges.append((subs[i], subs[i + 1]))
        island_base = (i // 25) * 25
        for _ in range(2):
            tgt = island_base + rng.randrange(min(25, n_subs - island_base))
            if tgt != i:
                tx_edges.append((subs[i], subs[tgt]))
    tx_edges.append(("SUB_014", "SUB_015"))
    tx_edges.append(("SUB_029", "SUB_030"))

    powers_edges: list[tuple[str, str]] = []
    for p_idx, pump in enumerate(pumps):
        powers_edges.append((subs[(p_idx * 2) % n_subs], pump))
        powers_edges.append((subs[(p_idx * 2 + 1) % n_subs], pump))
    powers_edges.append(("SUB_014", "PUMP_0000"))
    powers_edges.append(("SUB_015", "PUMP_0000"))

    supplies_edges: list[tuple[str, str]] = [
        ("PUMP_0000", "HOSPITAL_MAIN"),
        ("PUMP_0001", "HOSPITAL_MAIN"),
    ]
    for f_idx in range(1, n_facs):
        supplies_edges.append((pumps[f_idx % n_pumps], facs[f_idx]))
        supplies_edges.append((pumps[(f_idx * 7 + 3) % n_pumps], facs[f_idx]))

    def write_nodes(fname: str, ids: list[str]) -> None:
        with (work_dir / fname).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id"])
            for k in ids:
                w.writerow([k])

    def write_edges(fname: str, rows: list[tuple[str, str]]) -> None:
        with (work_dir / fname).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["src", "tgt"])
            w.writerows(rows)

    write_nodes("substations.csv", subs)
    write_nodes("water_pumps.csv", pumps)
    write_nodes("facilities.csv", facs)
    write_edges("transmits.csv", tx_edges)
    write_edges("powers.csv", powers_edges)
    write_edges("supplies.csv", supplies_edges)

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": [
            {"id": 0, "name": "Substation", "key_type": "string", "file": "substations.csv", "format": "csv", "id_column": "id"},
            {"id": 1, "name": "WaterPump",  "key_type": "string", "file": "water_pumps.csv", "format": "csv", "id_column": "id"},
            {"id": 2, "name": "Facility",   "key_type": "string", "file": "facilities.csv",  "format": "csv", "id_column": "id"},
        ],
        "relations": [
            {"name": "TRANSMITS", "src_domain": 0, "tgt_domain": 0, "file": "transmits.csv", "format": "csv", "src_column": "src", "tgt_column": "tgt", "include_csr": True, "include_csc": True},
            {"name": "POWERS",    "src_domain": 0, "tgt_domain": 1, "file": "powers.csv",    "format": "csv", "src_column": "src", "tgt_column": "tgt", "include_csr": True, "include_csc": True},
            {"name": "SUPPLIES",  "src_domain": 1, "tgt_domain": 2, "file": "supplies.csv",  "format": "csv", "src_column": "src", "tgt_column": "tgt", "include_csr": True, "include_csc": True},
        ],
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path}")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/coupled-grid"))
    args = p.parse_args()
    prepare_coupled_grid(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
