#!/usr/bin/env python3
"""
Download MITRE ATT&CK Enterprise STIX 2.0 bundle (Apache-2.0) and emit normalized
multi-domain CSVs + manifest.json for `impulse-graph build`.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.common import download_verified, load_imps_metadata  # noqa: E402

ATTACK_URL = "https://raw.githubusercontent.com/mitre/cti/master/enterprise-attack/enterprise-attack.json"

STIX_TO_DOMAIN = {
    "intrusion-set": "ThreatGroup",
    "malware": "Software",
    "tool": "Software",
    "attack-pattern": "Technique",
    "course-of-action": "Mitigation",
}


def _attack_ext_id(obj: dict) -> str:
    for ref in obj.get("external_references", []):
        if ref.get("source_name") == "mitre-attack" and ref.get("external_id"):
            return str(ref["external_id"])
    return str(obj["id"])


def prepare_mitre_attack(work_dir: Path) -> Path:
    work_dir.mkdir(parents=True, exist_ok=True)
    bundle_path = download_verified(ATTACK_URL, work_dir / "enterprise-attack.json")
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))

    stix_to_dom_key: dict[str, tuple[str, str]] = {}
    domain_keys: dict[str, list[str]] = defaultdict(list)
    seen_keys: dict[str, set[str]] = defaultdict(set)

    for obj in bundle.get("objects", []):
        if obj.get("revoked") or obj.get("x_mitre_deprecated"):
            continue
        dom = STIX_TO_DOMAIN.get(obj.get("type", ""))
        if not dom:
            continue
        key = _attack_ext_id(obj)
        if key in seen_keys[dom]:
            key = str(obj["id"])
        seen_keys[dom].add(key)
        stix_to_dom_key[obj["id"]] = (dom, key)
        domain_keys[dom].append(key)

    rel_map: dict[tuple[str, str, str], list[tuple[str, str]]] = defaultdict(list)
    for obj in bundle.get("objects", []):
        if obj.get("type") != "relationship" or obj.get("revoked") or obj.get("x_mitre_deprecated"):
            continue
        src = stix_to_dom_key.get(obj.get("source_ref", ""))
        tgt = stix_to_dom_key.get(obj.get("target_ref", ""))
        rtype = obj.get("relationship_type", "")
        if not src or not tgt:
            continue
        sdom, skey = src
        tdom, tkey = tgt
        if rtype == "uses" and sdom == "ThreatGroup" and tdom == "Technique":
            rel_map[("ThreatGroup", "GROUP_USES_TECHNIQUE", "Technique")].append((skey, tkey))
        elif rtype == "uses" and sdom == "ThreatGroup" and tdom == "Software":
            rel_map[("ThreatGroup", "GROUP_USES_SOFTWARE", "Software")].append((skey, tkey))
        elif rtype == "uses" and sdom == "Software" and tdom == "Technique":
            rel_map[("Software", "SOFTWARE_USES_TECHNIQUE", "Technique")].append((skey, tkey))
        elif rtype == "mitigates" and sdom == "Mitigation" and tdom == "Technique":
            rel_map[("Mitigation", "MITIGATES", "Technique")].append((skey, tkey))

    dom_order = ["ThreatGroup", "Software", "Technique", "Mitigation"]
    dom_to_id = {d: i for i, d in enumerate(dom_order)}
    manifest_domains = []
    for dom in dom_order:
        did = dom_to_id[dom]
        fname = f"dom_{dom.lower()}.csv"
        with (work_dir / fname).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id"])
            for k in sorted(domain_keys[dom]):
                w.writerow([k])
        manifest_domains.append({
            "id": did,
            "name": dom,
            "key_type": "string",
            "file": fname,
            "format": "csv",
            "id_column": "id",
        })

    manifest_rels = []
    for (sdom, rname, tdom), rows in sorted(rel_map.items()):
        fname = f"rel_{rname.lower()}.csv"
        with (work_dir / fname).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["src", "tgt"])
            w.writerows(rows)
        manifest_rels.append({
            "name": rname,
            "src_domain": dom_to_id[sdom],
            "tgt_domain": dom_to_id[tdom],
            "file": fname,
            "format": "csv",
            "src_column": "src",
            "tgt_column": "tgt",
            "include_csr": True,
            "include_csc": True,
        })

    manifest = {
        "version": "0.11.0",
        "metadata": load_imps_metadata(Path(__file__).resolve().parent),
        "domains": manifest_domains,
        "relations": manifest_rels,
    }
    manifest_path = work_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {manifest_path} ({len(manifest_domains)} domains, {len(manifest_rels)} relations)")
    return manifest_path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", type=Path, default=Path("work/mitre-attack-enterprise"))
    args = p.parse_args()
    prepare_mitre_attack(args.work_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
