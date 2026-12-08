#!/usr/bin/env python3
"""
Download WashU OmniCellTOSG (MIT) topology arrays from Hugging Face Hub and emit
normalized CSVs + manifest.json for `impulse-graph build`.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.common import download_verified, load_imps_metadata  # noqa: E402

HF_BASE = "https://huggingface.co/datasets/FuhaiLiAiLab/OmniCellTOSG_Dataset/resolve/main"
N_TRANSCRIPTS = 412_039
N_TOTAL = 533_458
N_PROTEINS = N_TOTAL - N_TRANSCRIPTS


def prepare_omnicelltosg(work_dir: Path) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    enc_npy = download_verified(f"{HF_BASE}/internal_edge_index.npy", work_dir / "internal_edge_index.npy")
    ppi_npy = download_verified(f"{HF_BASE}/ppi_edge_index.npy", work_dir / "ppi_edge_index.npy")

    with (work_dir / "transcripts.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id"])
        for i in range(N_TRANSCRIPTS):
            w.writerow([f"BMGC_TS{i + 1:06d}"])

    with (work_dir / "proteins.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id"])
        for i in range(N_PROTEINS):
            w.writerow([f"BMGC_PT{i + 1:06d}"])

    enc = np.load(enc_npy)
    with (work_dir / "encodes.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["src", "tgt"])
        for s, t in zip(enc[0].tolist(), enc[1].tolist()):
            if 0 <= s < N_TRANSCRIPTS and N_TRANSCRIPTS <= t < N_TOTAL:
                w.writerow([f"BMGC_TS{s + 1:06d}", f"BMGC_PT{t - N_TRANSCRIPTS + 1:06d}"])

    ppi = np.load(ppi_npy)
    with (work_dir / "ppi.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["src", "tgt"])
        for s, t in zip(ppi[0].tolist(), ppi[1].tolist()):
            if N_TRANSCRIPTS <= s < N_TOTAL and N_TRANSCRIPTS <= t < N_TOTAL:
                w.writerow([f"BMGC_PT{s - N_TRANSCRIPTS + 1:06d}", f"BMGC_PT{t - N_TRANSCRIPTS + 1:06d}"])

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": [
            {"id": 0, "name": "Transcript", "key_type": "string", "file": "transcripts.csv", "format": "csv", "id_column": "id"},
            {"id": 1, "name": "Protein",    "key_type": "string", "file": "proteins.csv",    "format": "csv", "id_column": "id"},
        ],
        "relations": [
            {"name": "ENCODES", "src_domain": 0, "tgt_domain": 1, "file": "encodes.csv", "format": "csv", "src_column": "src", "tgt_column": "tgt", "include_csr": True, "include_csc": True},
            {"name": "PPI",     "src_domain": 1, "tgt_domain": 1, "file": "ppi.csv",     "format": "csv", "src_column": "src", "tgt_column": "tgt", "include_csr": True, "include_csc": True},
        ],
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path}")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/washu-omnicelltosg"))
    args = p.parse_args()
    prepare_omnicelltosg(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
