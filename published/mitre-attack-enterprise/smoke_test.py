#!/usr/bin/env python3
"""Smoke test verifying mitre_attack_enterprise.imps (ThreatGroup -> Technique <- Mitigation)."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain_count() == 4
        assert all(r["has_csr"] and r["has_csc"] for r in snap.relations())
        # APT29 (G0016) -> techniques -> mitigations via reverse CSC
        mits = (
            snap.domain("ThreatGroup")
            .from_key("G0016")
            .out("GROUP_USES_TECHNIQUE")
            .in_("MITIGATES")
            .to_key_set()
        )
        assert len(mits) > 0, "Expected mitigations for APT29 (G0016)"
        print(f"PASS mitre_attack_enterprise.imps (v{ver}): APT29 (G0016) mitigations={len(mits)}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
