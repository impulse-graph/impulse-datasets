#!/usr/bin/env python3
"""
Generate deterministic synthetic OS audit provenance CSVs + manifest.json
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


def prepare_provenance(work_dir: Path, n_procs: int = 5_000, n_files: int = 3_000, n_socks: int = 500) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)

    procs = [f"pid:{i}" for i in range(n_procs)]
    files = ["/etc/shadow.bak", "/tmp/.exfil_stage", "/var/log/scanner.tmp"] + [
        f"/var/data/file_{i:04d}.dat" for i in range(3, n_files)
    ]
    socks = [f"10.0.{i // 256}.{i % 256}:443" for i in range(n_socks)]

    spawn_edges: list[tuple[str, str]] = []
    for i in range(1, n_procs):
        parent = rng.randrange(max(0, i - 40), i)
        spawn_edges.append((procs[parent], procs[i]))
    spawn_edges += [
        ("pid:4812", "pid:4813"),
        ("pid:4813", "pid:4814"),
        ("pid:4814", "pid:4812"),  # intentional cycle
    ]

    file_write_edges: list[tuple[str, str]] = [
        (procs[i], files[rng.randrange(3, n_files)]) for i in range(n_procs)
    ]
    file_write_edges.append(("pid:4814", "/etc/shadow.bak"))
    for pid in range(4900, 4904):
        file_write_edges.append((f"pid:{pid}", "/tmp/.exfil_stage"))
        file_write_edges.append((f"pid:{pid}", "/var/log/scanner.tmp"))
    file_write_edges.append(("pid:4950", "/var/log/scanner.tmp"))

    net_edges: list[tuple[str, str]] = [
        (procs[rng.randrange(n_procs)], socks[rng.randrange(n_socks)]) for _ in range(2_000)
    ]
    net_edges.append(("pid:4814", socks[0]))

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

    write_nodes("processes.csv", procs)
    write_nodes("files.csv", files)
    write_nodes("sockets.csv", socks)
    write_edges("spawned.csv", spawn_edges)
    write_edges("wrote_file.csv", file_write_edges)
    write_edges("opened_net.csv", net_edges)

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": [
            {"id": 0, "name": "Process", "key_type": "string", "file": "processes.csv", "format": "csv", "id_column": "id"},
            {"id": 1, "name": "File",    "key_type": "string", "file": "files.csv",     "format": "csv", "id_column": "id"},
            {"id": 2, "name": "Socket",  "key_type": "string", "file": "sockets.csv",   "format": "csv", "id_column": "id"},
        ],
        "relations": [
            {"name": "SPAWNED",    "src_domain": 0, "tgt_domain": 0, "file": "spawned.csv",    "format": "csv", "src_column": "src", "tgt_column": "tgt", "include_csr": True, "include_csc": True},
            {"name": "WROTE_FILE", "src_domain": 0, "tgt_domain": 1, "file": "wrote_file.csv", "format": "csv", "src_column": "src", "tgt_column": "tgt", "include_csr": True, "include_csc": True},
            {"name": "OPENED_NET", "src_domain": 0, "tgt_domain": 2, "file": "opened_net.csv", "format": "csv", "src_column": "src", "tgt_column": "tgt", "include_csr": True, "include_csc": True},
        ],
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path}")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/provenance"))
    args = p.parse_args()
    prepare_provenance(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
