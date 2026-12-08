#!/usr/bin/env python3
"""Smoke test verifying a locally compiled dimacs_road_usa.imps snapshot."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot, compile_impscm


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain("Intersection").node_count == 23_947_347
        rel = snap.relation("ROAD")
        assert rel["has_csr"] and rel["has_csc"]
        prog = compile_impscm(
            """
            (query
              (param $n (id "Intersection"))
              (let ((f1 (walk :fwd "ROAD" (seed "Intersection" $n)))
                    (f2 (walk :fwd "ROAD" f1))
                    (f3 (walk :fwd "ROAD" f2)))
                (collect :frontier-ids "reached" f3)))
            """,
            snapshot=snap,
        )
        hop3 = len(prog.execute(snap, params={"n": 0})["reached"])
        print(f"PASS dimacs_road_usa.imps (v{ver}): edges={rel['edge_count']:,}, 3-hop(0)={hop3:,}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
