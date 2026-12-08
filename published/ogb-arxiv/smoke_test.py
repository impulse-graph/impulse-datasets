#!/usr/bin/env python3
"""Smoke test verifying ogb_arxiv.imps (169,343 CS papers, 1.16M directed CITES edges, CSR + CSC)."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain("Paper").node_count == 169_343
        rel = snap.relation("CITES")
        assert rel["has_csr"] and rel["has_csc"]
        assert rel["edge_count"] == 1_166_243
        fwd = snap.domain("Paper").from_node(0).out("CITES").out("CITES").to_list()
        rev = snap.domain("Paper").from_node(0).in_("CITES").to_list()
        print(f"PASS ogb_arxiv.imps (v{ver}): 2-hop cites={len(fwd)}, 1-hop cited_by={len(rev)}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
