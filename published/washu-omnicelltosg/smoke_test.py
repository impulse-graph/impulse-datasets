#!/usr/bin/env python3
"""Smoke test verifying washu_omnicelltosg.imps (CSR + reverse CSC Transcript -> Protein -> PPI)."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain_count() == 2
        assert snap.relation_count() == 2
        assert all(r["has_csr"] and r["has_csc"] for r in snap.relations())
        reached = (
            snap.domain("Transcript")
            .from_nodes([0, 1, 2, 3, 4])
            .out("ENCODES")
            .out("PPI")
            .to_list()
        )
        print(f"PASS washu_omnicelltosg.imps (v{ver}): 5-transcript ENCODES->PPI reached={len(reached)} proteins")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
