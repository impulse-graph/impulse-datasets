#!/usr/bin/env python3
"""Smoke test verifying a locally compiled dimacs_road_usa.imps snapshot."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain("Intersection").node_count == 23_947_347
        rel = snap.relation("ROAD")
        assert rel["has_csr"] and rel["has_csc"]
        hop3 = snap.domain("Intersection").from_node(0).out("ROAD").out("ROAD").out("ROAD").count()
        print(f"PASS dimacs_road_usa.imps (v{ver}): edges={rel['edge_count']:,}, 3-hop(0)={hop3:,}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
