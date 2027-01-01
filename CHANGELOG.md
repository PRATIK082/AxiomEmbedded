# Changelog

## Unreleased -- Embedded debugging MCP and agent (2027-01-01)
- Added original `packages/debugger` helpers and four read-only MCP tools:
  `debug_plan`, `debug_tool_matrix`, `debug_fault_decode` and
  `debug_session_preview` (MCP surface now 47 tools).
- Added matching `axiom debug plan|tools|decode-fault|session-preview` CLI
  commands with JSON output.
- Updated `agents/debugging` (v1.1.0) with the embedded debugging MCP
  workflow, approval gates and links to `debugging` and
  `axiom-debugging-wizard`.
- Added `docs/mcp-debug-tools.md` and tests in `tests/test_debugger.py` and
  `tests/test_debug_mcp.py` (routing, boundary refusal, fault evidence,
  tool discovery, dry-run previews and confirmation gates).

## Unreleased -- Embedded debugging standard (2026-12-31)

- Consolidated complete embedded debugging standard in existing `debugging` skill (v1.3.0): compiler/toolchain, probe/debugger, serial/trace/bus/network observation, request router, fault playbooks, fix/update/verification gates, validator and original reference matrices.
- Rewrote existing `axiom-debugging-wizard` as thin routing/orchestration workflow (v1.3.0) aligned to `debugging`, with intake, subgroup selection, evidence/fix plans, validation gates and tailored evals.
- No new skills added; catalogue remains 294 skills.

## Unreleased -- Vehicle and hardware security skills (2026-12-30)

- 2 new original security assessment skills (experimental, v1.2.0): axiom-automotive-vehicle-security, axiom-hardware-security, with HSM and secure-element readiness and future extension hooks.
- Catalogue now 294 skills (232 axiom-*, 62 legacy-compatible); maturity 69 production, 4 beta, 221 experimental.

## Unreleased -- Phase H skills (2026-12-15)

- 15 new embedded engineering skills (all experimental, v1.0.0): axiom-board-profiles-pin-planning, axiom-bom-mechanical-enclosure, axiom-cloud-device-management, axiom-edge-ml-inference-integration, axiom-evidence-loop-production-gate, axiom-framework-micropython, axiom-framework-pico-sdk, axiom-framework-stm32cube, axiom-handoff-bundle-verifier, axiom-ml-data-operations, axiom-modbus-register-map-lifecycle, axiom-ota-fleet-management, axiom-power-budget-rail-design, axiom-renode-model-fidelity, axiom-rpc-ipc-protocol-design.
- Catalogue now 292 skills (230 axiom-*, 62 legacy-compatible); maturity 69 production, 4 beta, 219 experimental.

## Unreleased -- 0.2.0 (2026-11-19)

- V&V framework: 5 new skills (axiom-validation-orchestrator, axiom-hw-interface-control, axiom-bus-protocol-validation, axiom-firmware-lifecycle, axiom-sil-hil-bridge) with Robot Framework templates, bench self-discovery, end-caps.
- Validation-test repair: pytest collection (duplicate basenames), stale counts updated to 277 skills / 215 axiom-* / 39 MCP tools.
- OpenClaw/Hermes manual MCP setup doc + compat audit + drift-proof tests.
- README, BUILD_MANIFEST, counts reconciled to current tree.
- Sweep follow-up: custom skill validators restored, registry resynced, 36 empty skill dirs removed; counts now 277 skills / 215 axiom-* / 39 MCP tools / 35 agents.
- Pipeline --check green (277 skills), pytest -q green (263 passed).

## Unreleased -- Axiom Skill Framework (2026-10-11)

Additive skill framework + 30 original `axiom-*` workflow skills:

- `skills/catalog.yaml` (88 skills) + `skills/registry.yaml`; dual
  frontmatter contract (legacy keys + `axiom:` block) keeps all packaging tests green.
- Framework core: `packages/skills/{registry,loader,validator,runner}.py`;
  CLI `axiom skills list|validate|search|run|report|create` (dry-run default);
  MCP `search_skills|validate_skill|run_skill|create_skill` (21 -> 25 tools).
- Two beta exemplars with checker scripts + tests:
  `axiom-autosar-classic-bsw-integration`, `axiom-diagnostics-uds`;
  28 experimental scaffolds with workflows, checklists, templates.
- `scripts/{validate_skills,create_skill,scaffold_axiom_skills,extend_catalog,sync_skill_index}.py`;
  `tests/test_skill_framework.py`; `.github/workflows/skill-validation.yml`.
- Docs: `docs/SKILL_FRAMEWORK.md`, `docs/skills/{AUTHORING_GUIDE,CONTRIBUTING,CATALOG}.md`,
  `docs/{skill-authoring-guide,mcp-tool-development-guide,skill-quality-gates,mcp-tool-backlog,current-state-assessment}.md`,
  `docs/analysis/{CURRENT_STATE,GAP_ANALYSIS,INTEGRATION_PLAN,FINAL_IMPLEMENTATION_REPORT}.md`,
  `docs/migration/EXISTING_CAPABILITY_MAPPING.md`; README "Axiom Skill Framework".
- No existing capability removed/renamed; no reference-repo text used.
- Linking (single source): skill graph lives in `skills/catalog.yaml`
  (extends/related/sub_skills + overlays wire legacy bases to axiom-*
  specializations -- no duplicates); edits via `axiom skills link --set`
  with automatic back-links (`skills/links.yaml` + `link_related_skills.py`
  retired). Stored per-skill `manifest.json` deliberately rejected (second
  source of truth -> drift at 1000+ skills); manifest stays a derived
  on-demand export.
- Derived `manifest.json` export (`axiom skills manifest`, MCP
  `skill_manifest`; 26 tools): SKILL.md stays single source of truth.
- P1 generator wrappers (`packages/skill_tools.py`, SDK + MCP, 26 -> 33
  tools): `analyze_repository`, `generate_checklist`, `generate_test_plan`,
  `generate_traceability_matrix`, `generate_report`, `review_configuration`,
  `analyze_trace` -- deterministic, read-only except repo-confined
  `output_path` writes (dry-run default); skill-id allowlist, no `..`
  escape, secret scan reports line numbers only. Tests:
  `tests/test_skill_tools.py` (19 tests).
- One-command pipeline `scripts/skill_pipeline.py` (`axiom skills apply`,
  SDK `skill_pipeline()`, MCP `skill_pipeline`, 33 -> 34 tools): the old
  multi-script update procedure is now a single idempotent command with
  `--check` CI gate -- forgetting a step is impossible.
  `docs/skills/MULTI_AGENT_WORKFLOW.md` defines the parallel-agent protocol
  (one skill dir per agent, data-vs-generated ownership, merge gate).
- Domain-scoped install: `axiom install --client <c> --domains
  automotive,robotics` copies only matching skills (+ `domains=[all]`
  shared skills); MCP discovery filters the same way at runtime via
  `engage()`. No .py change needed as skills/domains grow.
- 5 cross-domain skills (93 total): `axiom-interface-contract-design`,
  `axiom-static-analysis-triage` (+ deterministic finding classifier),
  `axiom-embedded-cicd`, `axiom-architecture-decision-records`,
  `axiom-technical-debt-assessment`; catalog facet parity
  (`scripts/enrich_catalog_facets.py`); `docs/analysis/PROMPT_SYNTHESIS.md`.
- SDK now re-exports `get_status`/`plan_fix`/`plan_feature` (single
  implementation behind every interface).
- Single-solution linking (one source, one command -- no dual system):
  skill graph lives in `skills/catalog.yaml`; `axiom skills link --set`
  (+ SDK `link_skill()`, MCP `link_skill`, 34 -> 35 tools) edits it with
  automatic back-links; unknown references and related-asymmetry are hard
  validation errors. `skills/links.yaml` + `link_related_skills.py` retired
  and deleted. Pipeline is now enrich -> index -> clients -> validate.
- 10-client install matrix: Cursor, Cline, Aider, Kilo Code, OpenHands join
  opencode/claude/codex/gemini/copilot (`clients/MCP_CLIENTS.md`);
  `axiom uninstall` removes entries + generated files (user content kept),
  `axiom update` refreshes stale/force-refreshed files; same lifecycle over
  MCP (`install`/`uninstall`/`update`, 35 -> 37 tools).
- pip packaging: `MANIFEST.in` ships content tree (skills/agents/registries/
  schemas/profiles/workflows/domains/platforms/configs/clients/docs);
  wheel-build + MANIFEST static tests.
- Self-handled freshness: `.pre-commit-config.yaml` (pipeline `--check` +
  fast skill tests), `nightly-drift.yml` (scheduled pipeline check + full
  pytest), CONTRIBUTING merge-gate section.
- Smart groups for 1000+ skills (`skills/groups.yaml`, 16 rule-based views,
  `docs/skills/GROUPS.md`): `by_group` index (matcher == index, tested),
  `engage --group/--limit` with `total`/`truncated` paging, `install
  --groups` (ANDs with `--domains`); CI enforces 100% group coverage, so no
  skill is ever orphaned. Tests: `tests/test_skill_groups.py` (9 tests).


## 0.2.0 (2026-10-09)

Distribution (pipx/`axiom` entry, typed MCP server, single-source client
generation, per-client installer), OpenCode runtime layer (surveyed compat,
isolated-config launcher, slash commands, policy plugin, native subagents,
headless CI), and deep research (`axiom research` + MCP tool with
OpenCode-subagent primary and keyless local fallback backends).

### Deep research (Phase 3)
- New `packages/research.py` pipeline: planner -> searchers -> verifier ->
  synthesizer with citations, confidence, paraphrase-only standards guard,
  and an injected safety notice on every report.
- `axiom research "q" [--backend auto|opencode|local|tavily|brave|searxng]
  [--max-subquestions N] [--format json|markdown] [--output FILE] [--model M]`;
  `auto` runs OpenCode `skill-researcher` subagents, falling back per question
  to the keyless local backend (ranked `skills/*/` manifest search, always
  available). Web backends are key-gated and honestly unavailable without
  credentials. The `research` MCP tool serves the same pipeline.

## OpenCode runtime layer (Phase 2)
- `docs/OPENCODE_COMPAT.md`: OpenCode docs/changelog survey (tested v1.18.31-1.18.35;
  v2 out of scope) + MIT attribution in `NOTICE`.
- New `axiom oc tui|run|research` launcher (isolated config under
  `~/.axiom/opencode`, `--model/--agent/--dir/--format` passthrough, `--dry-run`);
  `axiom doctor` now detects/pins the OpenCode binary.
- `scripts/sync_clients.py` generates 8 `/axiom-*` slash commands, the
  `axiom-policy` hooks plugin (blocks `.env` reads), and OpenCode-native
  `mode: subagent` frontmatter with permission allowlists; `axiom install`
  ships commands + plugin for opencode.
- MCP interop fixes verified against keyless `opencode mcp list`: OpenCode-shaped
  `{type: "local", command: [argv...]}` entries, `initialize` echoes the
  client's `protocolVersion` (+ `notifications/initialized` handler).
- Headless CI (`.github/workflows/opencode-headless.yml`) + `docs/OPENCODE_LAUNCHER.md`
  (verbs, isolation, model passthrough incl. local-model recipes, plugin).

## Distribution (Phase 1)
- `axiom --version` / `axiom version`; hardened `axiom doctor` (`--skip-tests`,
  installed-distribution aware, fixed wheel build via explicit package list).
- New `axiom_mcp/` stdio server: 19 typed tools with JSON schemas covering every
  CLI command; `axiom mcp` now serves it.
- `skills/` + `agents/` are the single source of truth: `scripts/sync_clients.py`
  generates 155 client files (`.opencode/`, `.claude/`, `opencode.json`,
  `.claude-plugin/plugin.json`, `.mcp.json`, `.github/copilot-instructions.md`,
  `GEMINI.md`) with a CI freshness gate.
- New `axiom install --client <opencode|claude|codex|gemini|copilot> [--global]`
  (merge-only, idempotent, tested per client in temp projects).
- `axiom research` surface reserved in Phase 1; implemented in Phase 3 below
  (deep-research pipeline).

## 0.1.0
- Initial starter.