# Technology layer: MCU

Pointer layer per `Feature.md`. Canonical content lives in the skill and the
platform overlay -- this file only links them.

Facet metadata is owned by `skills/catalog.yaml` plus each skill's `SKILL.md`
frontmatter; `registries/skill-index.json` is the generated lookup view
(rebuild: `python scripts/sync_skill_index.py`). `registries/skill-facets.yaml`
is a separate facet table consumed by `scripts/add_frontmatter.py`; it is not
the canonical metadata store.

- Skill: `skills/mcu/` (v1.2.0) -- core selection, MPU/TrustZone, startup/linker, HAL, CMake, RTOS choice
- Framework skills: `skills/axiom-framework-stm32cube/`, `skills/axiom-framework-pico-sdk/`, `skills/axiom-framework-micropython/`
- Board/power skills: `skills/axiom-board-profiles-pin-planning/`, `skills/axiom-power-budget-rail-design/`
- Simulation skill: `skills/axiom-renode-model-fidelity/`
- Platform overlay: `platforms/mcu/`
- Facets key: `platforms: [mcu]`
- Engage: `python -m axiom_cli engage --platform mcu --domain <domain>`
- Gates: coverage per ASIL (`configs/skill-update.yaml`), zero-warnings build, traceability gap-free
