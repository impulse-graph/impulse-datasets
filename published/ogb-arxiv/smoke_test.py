#!/usr/bin/env python3
"""Smoke test verifying ogb_arxiv.imps (169,343 CS papers, 1.16M directed CITES edges, CSR + CSC)."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot, compile_impscm


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain("Paper").node_count == 169_343
        rel = snap.relation("CITES")
        assert rel["has_csr"] and rel["has_csc"]
        assert rel["edge_count"] == 1_166_243

        fwd = compile_impscm(
            """
            (query
              (param $p (id "Paper"))
              (let ((f1 (walk :fwd "CITES" (seed "Paper" $p)))
                    (f2 (walk :fwd "CITES" f1)))
                (collect :frontier-ids "reached" f2)))
            """,
            snapshot=snap,
        )
        rev = compile_impscm(
            """
            (query
              (param $p (id "Paper"))
              (let ((f1 (walk :rev "CITES" (seed "Paper" $p))))
                (collect :frontier-ids "cited_by" f1)))
            """,
            snapshot=snap,
        )
        f_out = fwd.execute(snap, params={"p": 0})["reached"]
        r_out = rev.execute(snap, params={"p": 0})["cited_by"]
        print(f"PASS ogb_arxiv.imps (v{ver}): 2-hop cites={len(f_out)}, 1-hop cited_by={len(r_out)}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
