"""Shared utilities for impulse-datasets prepare, lint, and source-health scripts."""

from __future__ import annotations

import hashlib
import urllib.error
import urllib.request
from pathlib import Path

USER_AGENT = "impulse-datasets/0.11 (+https://github.com/impulse-graph/impulse-datasets)"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_verified(url: str, dest: Path, expected_sha256: str | None = None) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        print(f"Downloading {url} -> {dest}")
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as out:
            while True:
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)
    digest = sha256_file(dest)
    if expected_sha256 and digest.lower() != expected_sha256.lower():
        raise RuntimeError(
            f"SHA-256 mismatch for {dest.name}: expected {expected_sha256}, got {digest}"
        )
    print(f"Verified {dest.name} (sha256={digest[:16]}...)")
    return dest


def check_url_alive(url: str, timeout: int = 30) -> tuple[bool, int, str]:
    """Check whether a remote dataset URL resolves (HTTP HEAD with 1-byte GET Range fallback)."""
    for method, headers in [
        ("HEAD", {"User-Agent": USER_AGENT}),
        ("GET", {"User-Agent": USER_AGENT, "Range": "bytes=0-0"}),
    ]:
        req = urllib.request.Request(url, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                code = int(getattr(resp, "status", 200))
                if code in (200, 206):
                    return True, code, f"{method} OK ({code})"
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return False, int(e.code), f"{method} HTTP {e.code}: {e.reason}"
        except Exception as e:
            return False, 0, f"{method} error: {e}"
    return False, 0, "Unreachable"


def load_imps_metadata(dataset_dir: Path) -> dict[str, str]:
    """
    Build standardized Section 2 / footer custom metadata dict from dataset.yaml
    so `impulse-graph snapshot inspect` and `snap.metadata()` display full dataset
    provenance, license, homepage, and citation directly from the .imps binary.
    """
    yml = dataset_dir / "dataset.yaml"
    flat: dict[str, str] = {}
    section = ""
    for raw in yml.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        line = raw.strip()
        if line.startswith("- "):
            continue
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if indent == 0:
            if v == "":
                section = k
            else:
                section = ""
                flat[k] = v
        elif section:
            flat[f"{section}.{k}"] = v

    bucket = dataset_dir.parent.name
    name = flat.get("name", dataset_dir.name)
    meta = {
        "dataset.name": name,
        "dataset.project": flat.get("upstream.project", name),
        "dataset.license": flat.get("license", ""),
        "dataset.license_url": flat.get("license_url", ""),
        "dataset.homepage": flat.get("upstream.homepage", ""),
        "dataset.citation": flat.get("upstream.citation", ""),
        "dataset.redistributable": flat.get("redistributable", "false"),
        "dataset.source_repo": "https://github.com/impulse-graph/impulse-datasets",
        "dataset.license_doc": f"https://github.com/impulse-graph/impulse-datasets/blob/main/{bucket}/{name}/LICENSE.md",
    }
    return {k: v for k, v in meta.items() if v}
