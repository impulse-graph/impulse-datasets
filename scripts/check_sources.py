#!/usr/bin/env python3
"""
Periodic upstream source liveness checker used by `.github/workflows/source-health.yml`.
Respects each dataset's `health_check` policy (`full_build`, `head_only`, `homepage_only`, `skip`).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
import yaml  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.common import check_url_alive  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["urls", "list-full-build"], default="urls")
    args = p.parse_args()

    full_build_targets: list[str] = []
    failures: list[str] = []

    for bucket in ("published", "recipes"):
        for ds_dir in sorted((ROOT / bucket).iterdir()):
            if not ds_dir.is_dir():
                continue
            meta = yaml.safe_load((ds_dir / "dataset.yaml").read_text(encoding="utf-8"))
            hc = meta.get("health_check", "skip")
            name = meta["name"]

            if args.mode == "list-full-build":
                if hc == "full_build":
                    full_build_targets.append(f"{bucket}/{name}")
                continue

            if hc == "skip" or meta.get("download_mode") == "synthetic":
                # Still verify license_url on synthetic datasets
                lic_url = meta.get("license_url")
                if lic_url:
                    ok, code, msg = check_url_alive(lic_url)
                    tag = "OK" if ok else "FAIL"
                    print(f"[{tag}] {bucket}/{name} (license_url): {lic_url} -> {msg}")
                    if not ok:
                        failures.append(f"{bucket}/{name} (license_url): {lic_url} ({msg})")
                else:
                    print(f"[SKIP] {bucket}/{name} (download_mode={meta.get('download_mode')}, health_check={hc})")
                continue

            upstream = meta.get("upstream") or {}
            urls = []
            if meta.get("license_url"):
                urls.append(meta["license_url"])
            if hc == "homepage_only":
                if upstream.get("homepage"):
                    urls.append(upstream["homepage"])
            else:
                urls.extend(upstream.get("source_urls") or [])

            for url in urls:
                ok, code, msg = check_url_alive(url)
                tag = "OK" if ok else "FAIL"
                print(f"[{tag}] {bucket}/{name}: {url} -> {msg}")
                if not ok:
                    failures.append(f"{bucket}/{name}: {url} ({msg})")

    if args.mode == "list-full-build":
        print("\n".join(full_build_targets))
        return 0

    if failures:
        print(f"\nSource health check found {len(failures)} broken URL(s):", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1

    print("\nPASS: all checked upstream dataset URLs are reachable.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
