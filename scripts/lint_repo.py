#!/usr/bin/env python3
"""
Enforce structural, licensing, and double-lock redistribution invariants across
`published/` and `recipes/` in impulse-datasets.
"""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_YAML_KEYS = (
    "name",
    "artifact",
    "format_version",
    "redistributable",
    "download_mode",
    "health_check",
    "license",
    "license_url",
)
VALID_DOWNLOAD_MODES = {"direct_http", "hf_hub", "synthetic", "manual_browser"}
VALID_HEALTH_CHECKS = {"full_build", "head_only", "homepage_only", "skip"}
BANNED_EXTS = {".imps", ".bin", ".tsv", ".csv", ".parquet", ".zst", ".sif", ".mtx", ".npy"}


def _parse_simple_yaml(path: Path) -> dict[str, object]:
    """Minimal YAML parser fallback when PyYAML is not installed (uses PyYAML if available)."""
    try:
        import yaml  # type: ignore

        with path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except ImportError:
        out: dict[str, object] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#") or line[0].isspace():
                continue
            if ":" in line:
                k, v = line.split(":", 1)
                v = v.strip().strip('"').strip("'")
                if v == "true":
                    out[k.strip()] = True
                elif v == "false":
                    out[k.strip()] = False
                else:
                    out[k.strip()] = v
        return out


def main() -> int:
    errors: list[str] = []

    # 1. Zero data/binary blobs in repo
    for f in ROOT.rglob("*"):
        if ".git" in f.parts or not f.is_file():
            continue
        if f.suffix.lower() in BANNED_EXTS:
            errors.append(f"Banned data/binary blob committed in repo: {f.relative_to(ROOT)}")

    # 2. Check published/ vs recipes/ double-lock
    found_published: set[str] = set()
    found_recipes: set[str] = set()

    for bucket, expected_redist, tracker in [
        ("published", True, found_published),
        ("recipes", False, found_recipes),
    ]:
        bdir = ROOT / bucket
        if not bdir.is_dir():
            errors.append(f"Missing top-level directory: {bucket}/")
            continue
        for ds_dir in sorted(p for p in bdir.iterdir() if p.is_dir()):
            rel = ds_dir.relative_to(ROOT)
            tracker.add(ds_dir.name)
            for req_file in ("dataset.yaml", "LICENSE.md", "prepare.py", "smoke_test.py"):
                fp = ds_dir / req_file
                if not fp.is_file():
                    errors.append(f"{rel}: missing required file '{req_file}'")
            lic_md = ds_dir / "LICENSE.md"
            if lic_md.is_file() and lic_md.stat().st_size < 150:
                errors.append(f"{rel}/LICENSE.md is too short (< 150 bytes)")
            for pyf in (ds_dir / "prepare.py", ds_dir / "smoke_test.py"):
                if pyf.is_file():
                    try:
                        ast.parse(pyf.read_text(encoding="utf-8"), filename=str(pyf))
                    except SyntaxError as e:
                        errors.append(f"{pyf.relative_to(ROOT)}: syntax error: {e}")
            yml = ds_dir / "dataset.yaml"
            if yml.is_file():
                meta = _parse_simple_yaml(yml)
                for k in REQUIRED_YAML_KEYS:
                    if k not in meta or meta[k] in ("", None):
                        errors.append(f"{rel}/dataset.yaml: missing required field '{k}'")
                if meta.get("name") != ds_dir.name:
                    errors.append(f"{rel}/dataset.yaml: name='{meta.get('name')}' != folder '{ds_dir.name}'")
                if meta.get("redistributable") is not expected_redist:
                    errors.append(
                        f"{rel}/dataset.yaml: redistributable={meta.get('redistributable')!r} "
                        f"violates {bucket}/ invariant (must be {expected_redist!r})"
                    )
                if meta.get("download_mode") not in VALID_DOWNLOAD_MODES:
                    errors.append(f"{rel}/dataset.yaml: invalid download_mode={meta.get('download_mode')!r}")
                if meta.get("health_check") not in VALID_HEALTH_CHECKS:
                    errors.append(f"{rel}/dataset.yaml: invalid health_check={meta.get('health_check')!r}")

    # 3. Verify catalog.json matches folders
    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    if set(cat.get("published", {}).keys()) != found_published:
        errors.append(
            f"catalog.json published keys {sorted(cat.get('published', {}))} != folders {sorted(found_published)}"
        )
    if set(cat.get("recipes", {}).keys()) != found_recipes:
        errors.append(
            f"catalog.json recipes keys {sorted(cat.get('recipes', {}))} != folders {sorted(found_recipes)}"
        )

    if errors:
        print("LINT FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        f"PASS: lint_repo.py verified {len(found_published)} published/ + "
        f"{len(found_recipes)} recipes/ datasets (double-lock + LICENSE.md + syntax + catalog)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
