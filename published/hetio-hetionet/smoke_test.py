#!/usr/bin/env python3
"""Smoke test verifying Hetionet v1.0 .imps v0.11 (0x000B) binary compatibility & canonical queries."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11), f"Expected .imps version 10 (0x000A) or 11 (0x000B), got {ver}"
        assert snap.domain_count() == 11, f"Expected 11 domains, got {snap.domain_count()}"
        assert snap.relation_count() == 24, f"Expected 24 relations, got {snap.relation_count()}"
        assert all(r["has_csr"] and r["has_csc"] for r in snap.relations()), "Missing CSR or CSC"

        # 1. Canonical 4-hop Alzheimer's drug repurposing query
        candidates = (
            snap.domain("Disease")
            .from_key("DOID:10652")
            .out("DaG").out("GpPW").in_("GpPW").in_("CbG")
            .to_key_set()
        )
        assert len(candidates) > 500, f"Unexpectedly few repurposing hits: {len(candidates)}"

        # 2. Multi-lane oncology panel (8 drivers + 2 cardiac safety genes)
        drivers = ["BRCA1", "BRCA2", "EGFR", "MYC", "KRAS", "PIK3CA", "BRAF", "ERBB2"]
        safety = ["KCNH2", "SCN5A"]
        safe_hits = (
            snap.domain("Gene")
            .multi_lane()
            .from_keys(drivers + safety)
            .out("GiG")
            .in_("CbG")
            .must_hit_at_least(5, drivers)
            .must_avoid_all(safety)
            .to_key_set()
        )
        print(
            f"PASS hetionet.imps (v{ver}): 4-hop DOID:10652={len(candidates)} compounds, "
            f"oncology panel safe_hits={len(safe_hits)}"
        )


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
