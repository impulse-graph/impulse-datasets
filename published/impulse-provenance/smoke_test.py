#!/usr/bin/env python3
"""Smoke test verifying provenance.imps v0.11 (0x000B) and cyber.md queries."""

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

        # 1. Forward CSR blast radius (cyclic process tree — bounded memory)
        affected_files = (
            snap.domain("Process")
            .from_key("pid:4812")
            .repeat_until_stable("SPAWNED")
            .out("WROTE_FILE")
            .to_key_set()
        )
        assert "/etc/shadow.bak" in affected_files

        # 2. Reverse CSC root-cause attribution
        root_procs = (
            snap.domain("File")
            .from_key("/etc/shadow.bak")
            .in_("WROTE_FILE")
            .repeat_until_stable("SPAWNED", direction="rev")
            .to_key_set()
        )
        assert "pid:4812" in root_procs

        # 3. Multi-lane IOC correlation excluding benign scanners
        alert_pids = [f"pid:{i}" for i in range(4900, 4905)]
        benign_pids = ["pid:4950", "pid:4951"]
        suspicious = (
            snap.domain("Process")
            .multi_lane()
            .from_keys(alert_pids + benign_pids)
            .out("WROTE_FILE")
            .must_hit_at_least(3, alert_pids)
            .must_avoid_all(benign_pids)
            .to_key_set()
        )
        assert "/tmp/.exfil_stage" in suspicious
        assert "/var/log/scanner.tmp" not in suspicious
        print(
            f"PASS provenance.imps (v{ver}): blast_radius={len(affected_files)}, "
            f"root_procs={len(root_procs)}, suspicious={sorted(suspicious)}"
        )


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
