#!/usr/bin/env python3
"""Smoke test verifying a locally compiled snap_livejournal.imps snapshot."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot, compile_impscm


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        rel = snap.relation("FOLLOWS")
        assert rel["has_csr"] and rel["has_csc"]
        prog = compile_impscm(
            """
            (query
              (param $u (id "User"))
              (let ((f1 (walk :fwd "FOLLOWS" (seed "User" $u)))
                    (f2 (walk :fwd "FOLLOWS" f1)))
                (collect :frontier-ids "reached" f2)))
            """,
            snapshot=snap,
        )
        hop2 = len(prog.execute(snap, params={"u": 0})["reached"])
        print(f"PASS snap_livejournal.imps (v{ver}): edges={rel['edge_count']:,}, 2-hop(0)={hop2:,}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
