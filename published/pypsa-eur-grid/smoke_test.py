#!/usr/bin/env python3
"""Smoke test verifying pypsa_eur_grid.imps (European HV transmission topology, CSR + CSC)."""

from __future__ import annotations

import argparse
from pathlib import Path

from impulse_graph import Snapshot


def verify(imps_path: Path) -> None:
    with Snapshot(str(imps_path)) as snap:
        ver = snap.header()["version"]
        assert ver in (10, 11)
        n_buses = snap.domain("Bus").node_count
        rel = snap.relation("TRANSMISSION_LINE")
        assert n_buses > 1_000, f"Unexpectedly few EU buses: {n_buses}"
        assert rel["has_csr"] and rel["has_csc"]
        comp = snap.domain("Bus").from_node(0).repeat_until_stable("TRANSMISSION_LINE").to_list()
        print(f"PASS pypsa_eur_grid.imps (v{ver}): buses={n_buses:,}, edges={rel['edge_count']:,}, component_from_0={len(comp):,}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--imps", type=Path, required=True)
    args = p.parse_args()
    verify(args.imps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
