# AxiomEmbedded roadmap

## Phase 3 Deep research (done)
- Planner -> searchers -> verifier -> synthesizer (`packages/research.py`) -- done.
- `axiom research` + `research` MCP tool with `auto|opencode|local` (+ key-gated
  web stubs) backends -- done.
- Remaining: live web search wiring once credentials exist; the closing
  OpenCode-vs-Claude-Code-vs-Codex-vs-Gemini comparison stays a manual
  official-docs-only task until then.

## Phase 2 OpenCode runtime layer (done)
- OpenCode docs/changelog survey -> `docs/OPENCODE_COMPAT.md` + `NOTICE` attribution -- done.
- `axiom oc tui|run|research` isolated-config launcher + doctor pin -- done.
- `/axiom-*` slash commands + `axiom-policy` hooks plugin + OpenCode-native subagents -- done.
- Provider/model passthrough + local-model recipes + headless CI -- done.
- Remaining: re-survey when moving off the tested v1 range; custom runtime stays
  deferred unless OpenCode proves insufficient.

## Phase 1 Distribution (done)

- Installable wheel (`pipx install .`, `axiom` entry point) -- done.
- `axiom_mcp/` stdio server with typed tools for every CLI command -- done.
- `skills/`/`agents/` as single source of truth + generated client files + CI check -- done.
- `axiom install --client` for opencode/claude/codex/gemini/copilot -- done.
- Remaining: PyPI publish, VERSION bump, release tag (Phase 4).

## 0.1 Foundation (done)

- Normalize AxiomEmbedded into the AxiomEmbedded product model. (done)
- Keep AxiomEmbedded migration support external; do not vendor legacy snapshots into the active tree. (done)
- Define artifact graph, context engine, evidence ledger and agent contracts. (done)
- Add AI-client onboarding files for Copilot/OpenCode/compatible agents. (done)
- Establish domain/platform/profile composition. (done)

## 0.2 Distribution (done)

- Installable wheel (pipx install ., axiom entry point) -- done.
- axiom_mcp/ stdio server with typed tools (43 tools) -- done.
- skills/agents as single source of truth + generated client files + CI check -- done.
- axiom install --client for 10 clients -- done.
- OpenCode runtime layer (launcher, slash commands, policy plugin, subagents) -- done.
- Deep research (axiom research + MCP tool) -- done.

## 0.3 Functional platform

- Persistent repository index and change graph. (done -- `axiom analyze` / `axiom graph build` write `.axiom/index.json`; `axiom impact` consumes it)
- C/C++ symbol/dependency extraction adapters. (partial -- file/include indexing, no symbol extraction)
- Real workflow state machine and evidence store. (partial -- workflow schema loader + evidence ledger)
- Schema-driven CLI/API. (partial -- artifact schemas exist, CLI is hand-written argparse)
- MCP server implementation behind a stable tool/resource registry. (partial -- 43 typed tools, no MCP resources)

## 0.4 Engineering automation

- Unit/integration/test generation adapters. (partial -- test-plan generation only)
- Static-analysis aggregation. (done -- `axiom static` over cppcheck/clang-tidy with SARIF-ish parsing)
- Coverage ingestion. (done -- `axiom coverage` via gcovr and threshold reporting)
- Requirement/code/test traceability automation. (done -- `axiom trace generate` + `packages/requirements/traceability.py`)
- Brownfield architecture recovery. (partial -- analyze/graph/context on existing trees)

## 0.5 Agent platform

- Agent registry and permission model. (done -- `registries/agents.json` + `packages/agents/permissions.py`)
- Specialist agent handoffs. (done -- `packages/agents/router.py`)
- MCP skill/resource packaging. (partial -- skill tools, no MCP resources)
- A2A agent cards and task exchange. (done -- `integrations/a2a/agent-card.json` + `/v1/a2a/tasks`)
- Agent evaluation and regression harness. (partial -- static grading via `axiom eval`; no live model grading)

## 0.6 Domain expansion

Automotive -> Embedded Linux -> Industrial -> Robotics -> Aerospace/Space -> Defense -> broader cyber-physical domains. (done for the current 15 domains under `domains/`)

## 1.0

Stable artifact model, plugin API, workflow contracts, evidence format and agent interoperability contracts suitable for an open-source ecosystem.
