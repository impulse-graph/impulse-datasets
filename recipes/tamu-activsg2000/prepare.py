#!/usr/bin/env python3
"""
Parse a user-downloaded Texas A&M ACTIVSg2000 MATPOWER (.m or .zip containing .m)
into normalized Bus/Branch CSVs + manifest.json for local `impulse-graph build`.

Download ACTIVSg2000 first via TAMU's official form:
  https://electricgrids.engr.tamu.edu/electric-grid-test-cases/activsg2000/
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import zipfile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.common import load_imps_metadata  # noqa: E402


def _read_matpower_text(input_path: Path) -> str:
    if input_path.suffix.lower() == ".zip":
        with zipfile.ZipFile(input_path, "r") as zf:
            m_files = [n for n in zf.namelist() if n.lower().endswith(".m")]
            if not m_files:
                raise RuntimeError(f"No MATPOWER .m file found inside {input_path}")
            return zf.read(m_files[0]).decode("utf-8", errors="replace")
    return input_path.read_text(encoding="utf-8", errors="replace")


def _extract_matrix_block(text: str, name: str) -> list[list[str]]:
    m = re.search(rf"mpc\.{name}\s*=\s*\[(.*?)\];", text, flags=re.S)
    if not m:
        raise RuntimeError(f"Could not find mpc.{name} = [ ... ]; block in MATPOWER file")
    rows: list[list[str]] = []
    for raw_line in m.group(1).splitlines():
        line = raw_line.split("%", 1)[0].strip().rstrip(";").strip()
        if not line:
            continue
        rows.append(line.split())
    return rows


def prepare_activsg2000(input_path: Path, work_dir: Path) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    text = _read_matpower_text(input_path)
    bus_rows = _extract_matrix_block(text, "bus")
    branch_rows = _extract_matrix_block(text, "branch")

    bus_ids: set[str] = set()
    with (work_dir / "buses.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "base_kv"])
        for cols in bus_rows:
            bid = f"BUS_{int(float(cols[0]))}"
            base_kv = float(cols[9]) if len(cols) > 9 else 0.0
            if bid not in bus_ids:
                bus_ids.add(bid)
                w.writerow([bid, base_kv])

    edge_count = 0
    with (work_dir / "branches.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["src", "tgt", "reactance_x", "rate_a_mva"])
        for cols in branch_rows:
            fbus = f"BUS_{int(float(cols[0]))}"
            tbus = f"BUS_{int(float(cols[1]))}"
            x_pu = float(cols[3]) if len(cols) > 3 else 0.0
            rate_a = float(cols[5]) if len(cols) > 5 else 0.0
            if fbus in bus_ids and tbus in bus_ids:
                w.writerow([fbus, tbus, x_pu, rate_a])
                w.writerow([tbus, fbus, x_pu, rate_a])
                edge_count += 2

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
                "attributes": [{"name": "base_kv", "column": "base_kv", "type": "float32"}],
            }
        ],
        "relations": [
            {
                "name": "BRANCH",
                "src_domain": 0,
                "tgt_domain": 0,
                "file": "branches.csv",
                "format": "csv",
                "src_column": "src",
                "tgt_column": "tgt",
                "include_csr": True,
                "include_csc": True,
                "attributes": [
                    {"name": "reactance_x", "column": "reactance_x", "type": "float32"},
                    {"name": "rate_a_mva", "column": "rate_a_mva", "type": "float32"},
                ],
            }
        ],
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path} ({len(bus_ids):,} buses, {edge_count:,} directed branch edges)")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser(description="Prepare user-downloaded ACTIVSg2000 zip or .m file")
    p.add_argument("--input", type=Path, required=True, help="Path to ACTIVSg2000.zip or case_ACTIVSg2000.m")
    p.add_argument("--work-dir", type=Path, default=Path("work/tamu-activsg2000"))
    args = p.parse_args()
    prepare_activsg2000(args.input, args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
