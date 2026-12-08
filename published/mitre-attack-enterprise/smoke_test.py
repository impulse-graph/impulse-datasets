#!/usr/bin/env python3
"""Smoke test verifying mitre_attack_enterprise.imps (ThreatGroup -> Technique <- Mitigation)."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot, compile_impscm


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain_count() == 4
        assert all(r["has_csr"] and r["has_csc"] for r in snap.relations())
        assert snap.metadata().get("dataset.license") == "Apache-2.0"

        g0016 = snap.domain("ThreatGroup").to_dense_id("G0016")
        prog = compile_impscm(
            """
            (query
              (param $grp (id "ThreatGroup"))
              (let ((techs (walk :fwd "GROUP_USES_TECHNIQUE" (seed "ThreatGroup" $grp)))
                    (mits  (walk :rev "MITIGATES" techs)))
                (collect :frontier-ids "mits" mits)))
            """,
            snapshot=snap,
        )
        mits = prog.execute(snap, params={"grp": g0016})["mits"]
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
