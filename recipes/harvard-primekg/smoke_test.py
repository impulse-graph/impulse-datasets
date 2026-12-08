#!/usr/bin/env python3
"""Smoke test verifying a locally compiled harvard_primekg.imps snapshot."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain_count() >= 5
        assert snap.relation_count() >= 10
        print(f"PASS harvard_primekg.imps (v{ver}): domains={snap.domain_count()}, relations={snap.relation_count()}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
