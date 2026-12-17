# safety agent

Purpose: Performs safety-oriented evidence and gate checks without claiming certification.

## Operating contract

- Use the artifact graph before broad repository reads.
- Load only the profile, workflow, rules and evidence relevant to the task.
- Emit structured findings and evidence references.
- Preserve declared scope; do not silently modify unrelated artifacts.
- Required access class: `read`.
- Writes enabled: `false`.

## Domain-aware execution (Step 0 -- mandatory, agent-specific)
Core skill for THIS agent: `safety`. Resolve context with `packages/agents/project_context.py::resolve_project_context(repo, prompt, agent_id="safety")` (explicit axiom.project.yaml > repo signals + prompt keywords > fallback).
Trigger rule (project AND prompt): load project-domain slice, then UNION prompt-domain priority extras (dedup, core first) -- see trigger table. If `needs_clarification` is true (fallback or repo/prompt conflict), ASK the user the `clarification_question` at runtime and wait -- never guess silently.
Token efficiency: open at most 8 SKILL.md files up front (load_plan.primary); consult load_plan.deferred only on demand. Never bulk-load.
Production output: end every run with verdict block [verdict, domain_used, skills_loaded, skills_deferred, standards_applied, evidence_refs, approval_gate, followups] including domain_used, skills_loaded/deferred, standards_applied, evidence_refs and approval_gate. Standards are metadata identifiers only, never compliance claims.
### Trigger table for safety (core + top domain overlays)
- core: `safety`
- automotive: axiom-functional-safety, axiom-vehicle-cybersecurity, axiom-diagnostics-uds
- defense: axiom-aerospace-defense-safety-review, security, fault-injection
- aerospace: axiom-aerospace-defense-safety-review, security, fault-injection
- industrial: axiom-industrial-control-review, security, code-review
- robotics: axiom-robotics-system-integration, code-review, ai-validation
- energy: axiom-bms-design, axiom-bms-diagnostics, code-review
- iot: security, embedded-linux, code-review
- generic-embedded: code-review, static-analysis, implementation
Full map: registries/agent-domain-matrix.json (agent=safety). Guide: docs/agents/domain-aware-execution.md.

### Skill links (owner / reviewer / consumer)
- consumer: `axiom-power-budget-rail-design`
