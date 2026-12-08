#!/usr/bin/env python3
"""Smoke test verifying Hetionet v1.0 .imps binary compatibility & canonical 4-hop query."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot, compile_impscm


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11), f"Expected .imps version 10 or 11, got {ver}"
        assert snap.domain_count() == 11, f"Expected 11 domains, got {snap.domain_count()}"
        assert snap.relation_count() == 24, f"Expected 24 relations, got {snap.relation_count()}"
        assert all(r["has_csr"] and r["has_csc"] for r in snap.relations()), "Missing CSR or CSC"
        assert snap.metadata().get("dataset.license") == "CC0-1.0"

        dis = snap.domain("Disease")
        seed = dis.to_dense_id("DOID:10652")
        prog = compile_impscm(
            """
            (query
              (param $seed (id "Disease"))
              (let ((f1 (walk :fwd "DaG" (seed "Disease" $seed)))
                    (f2 (walk :fwd "GpPW" f1))
                    (f3 (walk :rev "GpPW" f2))
                    (f4 (walk :rev "CbG" f3)))
                (collect :frontier-ids "compounds" f4)))
            """,
            snapshot=snap,
        )
        compounds = prog.execute(snap, params={"seed": seed})["compounds"]
        assert len(compounds) > 500, f"Unexpectedly few repurposing hits: {len(compounds)}"

        extra = ""
        if hasattr(snap.domain("Gene"), "multi_lane"):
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
            extra = f", oncology_safe_hits={len(safe_hits)}"
        print(f"PASS hetionet.imps (v{ver}): 4-hop DOID:10652={len(compounds)} compounds{extra}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
