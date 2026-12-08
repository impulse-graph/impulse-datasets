#!/usr/bin/env python3
"""Smoke test verifying coupled_grid.imps v0.11 (0x000B) and powergrid.md queries."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11), f"Expected .imps version 10 (0x000A) or 11 (0x000B), got {ver}"
        assert snap.domain_count() == 3
        assert snap.relation_count() == 3
        assert all(r["has_csr"] and r["has_csc"] for r in snap.relations())

        # 1. Downstream multi-layer cascade from SUB_014 & SUB_029
        impacted = (
            snap.domain("Substation")
            .from_keys(["SUB_014", "SUB_029"])
            .repeat_until_stable("TRANSMITS")
            .out("POWERS")
            .out("SUPPLIES")
            .to_key_set()
        )
        assert "HOSPITAL_MAIN" in impacted

        # 2. Reverse CSC attribution from HOSPITAL_MAIN -> WaterPump -> Substation
        upstream_subs = (
            snap.domain("Facility")
            .from_key("HOSPITAL_MAIN")
            .in_("SUPPLIES")
            .in_("POWERS")
            .to_key_set()
        )
        assert "SUB_014" in upstream_subs

        # 3. 64-lane simultaneous fault sweep
        fault_panel_64 = [f"SUB_{i:03d}" for i in range(64)]
        bottlenecks = (
            snap.domain("Substation")
            .multi_lane()
            .from_keys(fault_panel_64)
            .repeat_until_stable("TRANSMITS")
            .must_hit_at_least(10)
            .to_key_set()
        )
        assert len(bottlenecks) > 0
        print(
            f"PASS coupled_grid.imps (v{ver}): impacted={len(impacted)}, "
            f"hospital_feeds={len(upstream_subs)}, 64-lane bottlenecks={len(bottlenecks)}"
        )


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
