#!/usr/bin/env python3
"""Smoke test verifying a locally compiled law_twitter_2010.imps snapshot."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain("User").node_count == 41_652_230
        rel = snap.relation("FOLLOWS")
        assert rel["has_csr"]
        hop1 = snap.domain("User").from_node(0).out("FOLLOWS").count()
        print(f"PASS law_twitter_2010.imps (v{ver}): edges={rel['edge_count']:,}, 1-hop(0)={hop1:,}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
