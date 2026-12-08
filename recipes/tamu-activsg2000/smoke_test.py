#!/usr/bin/env python3
"""Smoke test verifying a locally compiled tamu_activsg2000.imps snapshot."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        n_buses = snap.domain("Bus").node_count
        assert n_buses == 2_000, f"Expected 2,000 buses, got {n_buses}"
        rel = snap.relation("BRANCH")
        assert rel["has_csr"] and rel["has_csc"]
        comp = snap.domain("Bus").from_node(0).repeat_until_stable("BRANCH").count()
        print(f"PASS tamu_activsg2000.imps (v{ver}): buses={n_buses}, edges={rel['edge_count']:,}, connected_from_0={comp}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
