#!/usr/bin/env python3
"""Smoke test verifying provenance.imps cyclic blast-radius & reverse CSC attribution."""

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
        assert snap.metadata().get("dataset.name") == "impulse-provenance"

        pdom = snap.domain("Process")
        fdom = snap.domain("File")
        p4812 = pdom.to_dense_id("pid:4812")
        shadow = fdom.to_dense_id("/etc/shadow.bak")

        fwd = compile_impscm(
            """
            (query
              (param $pid (id "Process"))
              (let ((p (walk :fwd "SPAWNED" (seed "Process" $pid) :transitive*))
                    (files (walk :fwd "WROTE_FILE" p)))
                (collect :frontier-ids "files" files)))
            """,
            snapshot=snap,
        )
        affected = set(fwd.execute(snap, params={"pid": p4812})["files"])
        assert shadow in affected

        rev = compile_impscm(
            """
            (query
              (param $fid (id "File"))
              (let ((w (walk :rev "WROTE_FILE" (seed "File" $fid)))
                    (anc (walk :rev "SPAWNED" w :transitive*)))
                (collect :frontier-ids "procs" anc)))
            """,
            snapshot=snap,
        )
        roots = set(rev.execute(snap, params={"fid": shadow})["procs"])
        assert p4812 in roots

        extra = ""
        if hasattr(pdom, "multi_lane"):
            alert_pids = [f"pid:{i}" for i in range(4900, 4905)]
            benign_pids = ["pid:4950", "pid:4951"]
            susp = (
                pdom.multi_lane()
                .from_keys(alert_pids + benign_pids)
                .out("WROTE_FILE")
                .must_hit_at_least(3, alert_pids)
                .must_avoid_all(benign_pids)
                .to_key_set()
            )
            assert "/tmp/.exfil_stage" in susp and "/var/log/scanner.tmp" not in susp
            extra = f", suspicious={sorted(susp)}"
        print(f"PASS provenance.imps (v{ver}): blast_radius={len(affected)}, root_procs={len(roots)}{extra}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
