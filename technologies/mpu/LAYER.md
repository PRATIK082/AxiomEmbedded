# Technology layer: MPU

Pointer layer per `Feature.md`. Canonical content lives in the skill and the
platform overlay -- this file only links them.

Facet metadata is owned by `skills/catalog.yaml` plus each skill's `SKILL.md`
frontmatter; `registries/skill-index.json` is the generated lookup view
(rebuild: `python scripts/sync_skill_index.py`). `registries/skill-facets.yaml`
is a separate facet table consumed by `scripts/add_frontmatter.py`; it is not
the canonical metadata store.

- Skill: `skills/mpu/` (v1.2.0) -- selection from measured load, ECC/DDR, power sequencing, debug-by-design
- Runtime: `skills/axiom-framework-micropython/`
- Edge data/ML: `skills/axiom-edge-ml-inference-integration/`, `skills/axiom-ml-data-operations/`
- Fleet/cloud: `skills/axiom-cloud-device-management/`, `skills/axiom-ota-fleet-management/`
- IPC: `skills/axiom-rpc-ipc-protocol-design/`
- Platform overlay: `platforms/mpu/`
- Facets key: `platforms: [mpu]`
- Engage: `python -m axiom_cli engage --platform mpu --domain <domain>`
- Gates: DDR high-speed discipline, Handoff gates, maintenance per LTS policy
