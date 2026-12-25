# implementation agent

Purpose: Implements scoped code changes under project rules.

## Operating contract

- Use the artifact graph before broad repository reads.
- Load only the profile, workflow, rules and evidence relevant to the task.
- Emit structured findings and evidence references.
- Preserve declared scope; do not silently modify unrelated artifacts.
- Required access class: `read-write`.
- Writes enabled: `true`.

## Domain-aware execution (Step 0 -- mandatory, agent-specific)
Core skill for THIS agent: `implementation`. Resolve context with `packages/agents/project_context.py::resolve_project_context(repo, prompt, agent_id="implementation")` (explicit axiom.project.yaml > repo signals + prompt keywords > fallback).
Trigger rule (project AND prompt): load project-domain slice, then UNION prompt-domain priority extras (dedup, core first) -- see trigger table. If `needs_clarification` is true (fallback or repo/prompt conflict), ASK the user the `clarification_question` at runtime and wait -- never guess silently.
Token efficiency: open at most 8 SKILL.md files up front (load_plan.primary); consult load_plan.deferred only on demand. Never bulk-load.
Production output: end every run with verdict block [verdict, domain_used, skills_loaded, skills_deferred, standards_applied, evidence_refs, approval_gate, followups] including domain_used, skills_loaded/deferred, standards_applied, evidence_refs and approval_gate. Standards are metadata identifiers only, never compliance claims.
### Trigger table for implementation (core + top domain overlays)
- core: `implementation`
- automotive: axiom-functional-safety, axiom-vehicle-cybersecurity, axiom-diagnostics-uds
- defense: axiom-aerospace-defense-safety-review, safety, security
- aerospace: axiom-aerospace-defense-safety-review, safety, security
- industrial: axiom-industrial-control-review, safety, security
- robotics: axiom-robotics-system-integration, safety, code-review
- energy: axiom-bms-design, axiom-bms-diagnostics, safety
- iot: security, embedded-linux, code-review
- generic-embedded: code-review, static-analysis, mcu
Full map: registries/agent-domain-matrix.json (agent=implementation). Guide: docs/agents/domain-aware-execution.md.

### Skill links (owner / reviewer / consumer)
- owner: `axiom-edge-ml-inference-integration`, `axiom-framework-micropython`, `axiom-framework-pico-sdk`, `axiom-framework-stm32cube`, `axiom-modbus-register-map-lifecycle`
- consumer: `axiom-board-profiles-pin-planning`, `axiom-cloud-device-management`, `axiom-ml-data-operations`, `axiom-power-budget-rail-design`, `axiom-rpc-ipc-protocol-design`
