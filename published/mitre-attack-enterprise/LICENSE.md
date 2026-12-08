# Dataset Provenance & Licensing — MITRE ATT&CK Enterprise (`mitre_attack_enterprise.imps`)

| Field | Value |
| :--- | :--- |
| **Upstream Project** | MITRE ATT&CK Enterprise CTI (STIX 2.0 Bundle) |
| **Official Homepage** | https://attack.mitre.org/ |
| **Official Repository** | https://github.com/mitre/cti |
| **Upstream License** | **Apache License 2.0** (`Apache-2.0`) |
| **Official License Statement** | https://github.com/mitre/cti/blob/master/LICENSE.txt |
| **Source File Downloaded** | `https://raw.githubusercontent.com/mitre/cti/master/enterprise-attack/enterprise-attack.json` |
| **Redistributable as Precompiled `.imps`?** | **YES** (`redistributable: true`) |

---

## Redistribution Rationale & Permission Verification

1. **Permissive Apache 2.0 License:** MITRE publishes the `mitre/cti` STIX JSON bundle under the **Apache License 2.0**, explicitly permitting commercial and non-commercial transformation and redistribution of derivative forms with copyright/license attribution preserved.

## Transformations Performed by Our Build Pipeline

`prepare.py` + `impulse-graph build` parses active (non-revoked, non-deprecated) STIX 2.0 entities and relationships into a multi-domain threat KG:
* Domains: `ThreatGroup` (`intrusion-set`), `Software` (`malware` + `tool`), `Technique` (`attack-pattern`), `Mitigation` (`course-of-action`) keyed by ATT&CK external IDs (e.g. `G0016`, `T1059`, `M1032`).
* Relations (CSR + reverse CSC): `GROUP_USES_TECHNIQUE`, `GROUP_USES_SOFTWARE`, `SOFTWARE_USES_TECHNIQUE`, `MITIGATES`.

## Corrections or Takedown Requests

Open an issue at https://github.com/impulse-graph/impulse-datasets/issues for prompt correction or removal.
