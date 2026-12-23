# Repository structure (smart view)

The root holds only the platform's architectural anchors and project-level
configuration. Everything else is grouped by role so the tree reads from
"what the platform is" to "how it is verified".

## Root tree

```text
AxiomEmbedded/
├── Engineering content
│   ├── skills/            # 292 skill packages (catalog.yaml, groups.yaml, SKILL.md)
│   ├── agents/            # 35 specialist agent contracts
│   ├── domains/           # domain overlays
│   ├── platforms/         # compute/platform overlays
│   │   ├── technologies/  # technology layers (MCU, MPU, FPGA, GPU, ...)
│   │   └── os/            # OS layers (AUTOSAR-OS, FreeRTOS, ROS2, ...)
│   ├── profiles/          # project compositions
│   ├── standards/         # metadata/applicability only (no normative text)
│   ├── rules/             # machine-readable project controls
│   ├── workflows/         # lifecycle and change workflows
│   ├── artifacts/         # artifact conventions and evidence records
│   └── schemas/           # stable machine-readable contracts
├── Runtime, interfaces and tooling
│   ├── axiom_cli/         # CLI entry point
│   ├── axiom_mcp/         # MCP server (43 tools)
│   ├── packages/          # reusable runtime/core libraries
│   ├── bin/               # install helpers
│   ├── commands/          # slash-command definitions
│   ├── tools/             # developer tools
│   ├── scripts/           # pipeline, maintenance and validation scripts
│   │   └── archive/       # historical one-shot helpers (provenance only)
│   ├── integrations/      # MCP/A2A/LLM/IDE adapters
│   │   └── clients/       # client setup guides and client MCP config
│   └── configs/           # routing, facets and tool-pack configuration
├── Registries, references and history
│   ├── registries/        # generated indexes and taxonomies/
│   ├── examples/          # example compositions/
│   ├── hardware/          # hardware and board modelling, simulation/
│   ├── evaluation/        # AI and engineering regression suites
│   ├── tests/             # platform test suite
│   ├── docs/              # guides, ADRs, knowledge-base/, references/
│   └── .github/           # CI/CD workflows and issue templates
└── Project anchor files
    ├── README.md, AGENTS.md, GEMINI.md, CONTRIBUTING.md, GOVERNANCE.md,
    ├── SECURITY.md, CODE_OF_CONDUCT.md, CHANGELOG.md, LICENSE, NOTICE,
    ├── VERSION, BUILD_MANIFEST.json, mcp-registry.json, mkdocs.yml,
    ├── pyproject.toml, package.json, Makefile, Dockerfile, MANIFEST.in,
    ├── .gitignore, .mcp.json, .pre-commit-config.yaml,
    └── env.example, axiom.project.yaml.example
```

Local-only files (`docs/analysis/`, `_local_notes/`, `.opencode/`, `.claude/`,
`.claude-plugin/`, `build/`, `*.egg-info/`, `.pytest_cache/`) are ignored by
`.gitignore` and never committed.

## Old vs new layout

| Before (root) | After |
|---|---|
| `technologies/`, `os/` | `platforms/technologies/`, `platforms/os/` |
| `taxonomies/` | `registries/taxonomies/` |
| `compositions/` | `examples/compositions/` |
| `knowledge-base/`, `references/` | `docs/knowledge-base/`, `docs/references/` |
| `hooks/` | `scripts/hooks/` |
| `clients/` | `integrations/clients/` |
| `simulation/` | `hardware/simulation/` |
| `ADOPTION_PLAN.md`, `PENDING_FEATURES.md`, `REPOSITORY_INVENTORY.md`, `ROADMAP.md`, `UPGRADING.md`, `UPGRADE_APPLY.md` | `docs/` |
| 8 unreferenced one-shot scripts | removed |
| 6 historical one-shot helpers | `scripts/archive/` |
| `docs/adr/0005-universal-client-interfaces.md` | removed (duplicate of `docs/adr/0005-universal-interfaces.md`) |
| `docs/skill-development/master-production-plan.md` | moved out of tracked docs (local-only) |

## Navigation rules

- Adding a capability: `skills/`, `agents/`, `workflows/`, `rules/`, `schemas/`.
- Platform or domain knowledge: `platforms/`, `domains/`, `profiles/`, `standards/`.
- Running or integrating the platform: `axiom_cli/`, `axiom_mcp/`, `packages/`,
  `integrations/`, `configs/`, `scripts/`.
- Verifying changes: `tests/`, `evaluation/`, `artifacts/evidence/`, `.github/workflows/ci.yml`.
- Generated registries and client mirrors are rebuilt by
  `python scripts/skill_pipeline.py` / `python scripts/sync_clients.py`;
  never hand-edit them.

The root anchors `skills/`, `registries/`, `packages/`, `axiom_cli/`,
`axiom_mcp/`, `schemas/`, `profiles/`, `workflows/`, `agents/` and `AGENTS.md`
are required by runtime path detection, packaging and CI and must remain at root.
