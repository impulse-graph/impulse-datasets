#!/usr/bin/env python3
"""Smoke test verifying a locally compiled snap_livejournal.imps snapshot."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        rel = snap.relation("FOLLOWS")
        assert rel["has_csr"] and rel["has_csc"]
        hop2 = snap.domain("User").from_node(0).out("FOLLOWS").out("FOLLOWS").count()
        print(f"PASS snap_livejournal.imps (v{ver}): edges={rel['edge_count']:,}, 2-hop(0)={hop2:,}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
