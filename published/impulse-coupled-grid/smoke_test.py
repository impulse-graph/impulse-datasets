#!/usr/bin/env python3
"""Smoke test verifying coupled_grid.imps binary compatibility & multi-layer cascade queries."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot, compile_impscm


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        assert snap.domain_count() == 3
        assert snap.relation_count() == 3
        assert all(r["has_csr"] and r["has_csc"] for r in snap.relations())
        assert snap.metadata().get("dataset.name") == "impulse-coupled-grid"

        sub_dom = snap.domain("Substation")
        fac_dom = snap.domain("Facility")
        s14 = sub_dom.to_dense_id("SUB_014")
        hosp = fac_dom.to_dense_id("HOSPITAL_MAIN")

        fwd_prog = compile_impscm(
            """
            (query
              (param $sub (id "Substation"))
              (let ((f1 (walk :fwd "TRANSMITS" (seed "Substation" $sub) :transitive*))
                    (f2 (walk :fwd "POWERS" f1))
                    (f3 (walk :fwd "SUPPLIES" f2)))
                (collect :frontier-ids "impacted" f3)))
            """,
            snapshot=snap,
        )
        impacted = set(fwd_prog.execute(snap, params={"sub": s14})["impacted"])
        assert hosp in impacted

        rev_prog = compile_impscm(
            """
            (query
              (param $fac (id "Facility"))
              (let ((f1 (walk :rev "SUPPLIES" (seed "Facility" $fac)))
                    (f2 (walk :rev "POWERS" f1)))
                (collect :frontier-ids "subs" f2)))
            """,
            snapshot=snap,
        )
        upstream = set(rev_prog.execute(snap, params={"fac": hosp})["subs"])
        assert s14 in upstream

        extra = ""
        if hasattr(sub_dom, "multi_lane"):
            b = (
                sub_dom.multi_lane()
                .from_keys([f"SUB_{i:03d}" for i in range(64)])
                .repeat_until_stable("TRANSMITS")
                .must_hit_at_least(10)
                .to_key_set()
            )
            assert len(b) > 0
            extra = f", 64-lane_bottlenecks={len(b)}"
        print(f"PASS coupled_grid.imps (v{ver}): impacted={len(impacted)}, hospital_feeds={len(upstream)}{extra}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
