# hardware-bringup agent

Purpose: Guides hardware/software bring-up and evidence capture.

## Operating contract

- Use the artifact graph before broad repository reads.
- Load only the profile, workflow, rules and evidence relevant to the task.
- Emit structured findings and evidence references.
- Preserve declared scope; do not silently modify unrelated artifacts.
- Required access class: `read-write`.
- Writes enabled: `true`.

## Domain-aware execution (Step 0 -- mandatory, agent-specific)
Core skill for THIS agent: `hardware-bringup`. Resolve context with `packages/agents/project_context.py::resolve_project_context(repo, prompt, agent_id="hardware-bringup")` (explicit axiom.project.yaml > repo signals + prompt keywords > fallback).
Trigger rule (project AND prompt): load project-domain slice, then UNION prompt-domain priority extras (dedup, core first) -- see trigger table. If `needs_clarification` is true (fallback or repo/prompt conflict), ASK the user the `clarification_question` at runtime and wait -- never guess silently.
Token efficiency: open at most 8 SKILL.md files up front (load_plan.primary); consult load_plan.deferred only on demand. Never bulk-load.
Production output: end every run with verdict block [verdict, domain_used, skills_loaded, skills_deferred, standards_applied, evidence_refs, approval_gate, followups] including domain_used, skills_loaded/deferred, standards_applied, evidence_refs and approval_gate. Standards are metadata identifiers only, never compliance claims.
### Trigger table for hardware-bringup (core + top domain overlays)
- core: `hardware-bringup`
- automotive: axiom-functional-safety, axiom-vehicle-cybersecurity, axiom-diagnostics-uds
- defense: axiom-aerospace-defense-safety-review, safety, security
- aerospace: axiom-aerospace-defense-safety-review, safety, security
- industrial: axiom-industrial-control-review, safety, security
- robotics: axiom-robotics-system-integration, safety, code-review
- energy: axiom-bms-design, axiom-bms-diagnostics, safety
- iot: security, embedded-linux, code-review
- generic-embedded: code-review, static-analysis, implementation
Full map: registries/agent-domain-matrix.json (agent=hardware-bringup). Guide: docs/agents/domain-aware-execution.md.

### Skill links (owner / reviewer / consumer)
- owner: `axiom-board-profiles-pin-planning`
- reviewer: `axiom-bom-mechanical-enclosure`, `axiom-power-budget-rail-design` (from `hardware-architecture`)
- reviewer: `axiom-framework-micropython`, `axiom-framework-stm32cube` (from `implementation`)
- reviewer: `axiom-renode-model-fidelity` (from `test-engineering`)
- consumer: `axiom-framework-pico-sdk`, `axiom-modbus-register-map-lifecycle`
