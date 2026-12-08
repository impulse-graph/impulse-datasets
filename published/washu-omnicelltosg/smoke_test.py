#!/usr/bin/env python3
"""Smoke test verifying washu_omnicelltosg.imps (CSR + reverse CSC Transcript -> Protein -> PPI)."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot, compile_impscm


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain_count() == 2
        assert snap.relation_count() == 2
        assert all(r["has_csr"] and r["has_csc"] for r in snap.relations())
        prog = compile_impscm(
            """
            (query
              (param $seeds (frontier "Transcript"))
              (let ((p1 (walk :fwd "ENCODES" $seeds))
                    (p2 (walk :fwd "PPI" p1)))
                (collect :frontier-ids "proteins" p2)))
            """,
            snapshot=snap,
        )
        reached = prog.execute(snap, params={"seeds": [0, 1, 2, 3, 4]})["proteins"]
        print(f"PASS washu_omnicelltosg.imps (v{ver}): 5-transcript ENCODES->PPI reached={len(reached)} proteins")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
