# Current-State Assessment

Snapshot: 2026-12-05.

- 277 skills (215 `axiom-*`, 62 legacy), 35 agents, 13 workflows, 9 profiles,
  27 platforms, 39 MCP tools.
- Skill tree is flat: `skills/<id>/SKILL.md` plus `manifest.yaml`, indexed by
  `skills/catalog.yaml` and `skills/registry.yaml`.
- Skill frontmatter carries the `axiom:` block: domain facets, lifecycle,
  standards, artifact types, MCP tools, risk level and review requirement.
- Framework code: `packages/skills` (registry/loader/validator/runner),
  `axiom_cli`, `axiom_mcp`.
- Open gaps and future work are tracked in `PENDING_FEATURES.md` and
  `ROADMAP.md`. Machine-readable counts should be refreshed from
  `skills/catalog.yaml`.
