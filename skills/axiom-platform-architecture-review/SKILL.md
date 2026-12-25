---
name: axiom-platform-architecture-review
title: Platform Architecture Review
description: >
  Reviews embedded platform architecture (requirements-to-design traceability,
  interface contracts, ADRs, tech-debt) for any domain. Use when platform
  architecture review tasks arise in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu, soc]

axiom:
  dotted_name: axiom.cross-domain.platform.architecture.review
  domain: cross-domain
  subdomain: architecture
  category: architecture
  maturity: experimental
  owner: axiom-embedded
  tags: [architecture]

  related_skills: []

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [architecture review, ADR set]
  mcp_tools: [run_skill, validate_skill]

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs:
  - repository path
  - target files
  - objective
  - constraints
  outputs:
  - run report
  - run manifest
  required_tools:
  - validate_skill
  optional_tools:
  - run_skill
---
# Axiom Platform Architecture Review

## Purpose
Reviews embedded platform architecture (requirements-to-design traceability, interface contracts, ADRs, tech-debt) for any domain.

Scope: architecture (cross-domain). Maturity: experimental. This skill is original AxiomEmbedded content.

## When to Use
- A platform or subsystem architecture must be reviewed before implementation commits cost.
- An architecture change needs an independent evaluation against its existing baseline.
- Requirements-to-design traceability, interface contracts, or resource budgets are disputed or incomplete.
- An ADR set or technical-debt list needs a decision, not just more documents.
- A cross-processor boundary or an open OS/compute choice needs a recorded Proceed/Revise/Reject.

## When Not to Use
- As a substitute for qualified safety/security certification review.
- When the required inputs are absent (record the gap instead of inventing data).
- For line-level code review or style findings (use the code review workflow).
- When there is no authorizing question and no decision the review could support.

## Required Inputs
- Repository path and target file list.
- User objective and constraints.
- Domain artifacts for architecture (see skill references/).

## Optional Inputs
- Existing reports, prior run manifests, tool availability notes.

## Prerequisites
- `axiom doctor --skip-tests` green; relevant base skills loaded.

## Review Depth

Choose and record the depth before reading artifacts:

| Depth | Choose when | What runs |
|---|---|---|
| Full review | New platform or subsystem architecture, cross-processor boundary, or an OS/compute choice still open | Every step below, ending in an explicit decision gate |
| Delta review | An established architecture with a bounded change to an interface, resource, concurrency, or lifecycle concern | Steps 1-7 restricted to the changed boundary and its direct neighbours |
| Fast path | An isolated fix with no architecture impact | No gate; state the reason and return the change to implementation |

When in doubt, choose delta. A fast-path review that uncovers a boundary
change restarts at delta or full depth.

## Execution Workflow
1. Frame the review: authorizing question, scope, exact target and revision,
   hard constraints, review depth, and the decision the review must support.
2. Inventory evidence: requirements baseline, architecture views, interface
   definitions, ADRs, resource and timing budgets, build/test results, open
   risks. List missing artifacts as gaps; never fill them by inference.
3. Check traceability: requirement -> architecture element -> interface ->
   verification method. Name every orphan and every untraced requirement.
4. Check interfaces and allocation: every cross-boundary element has an owner,
   type, range, unit, error behavior, timing contract, and version;
   hardware/software allocation is explicit and budgeted.
5. Evaluate: rate each viable option, or the current architecture, on the five
   axes below as Good, Trade-off, Problem, or Unknown with one evidence
   sentence.
6. Gate hard constraints first; then decide Proceed, Revise, or Reject and
   name every blocker.
7. Write the review report: findings with severity, evidence location, and
   action; the decision and blockers; what was demonstrated versus proposed;
   and the ADRs that must follow.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Five-Axis Evaluation

Gate non-negotiable constraints (deadline, safety function, power ceiling, cost
cap, mandated platform) before preference scoring. No aggregate score may hide
a violated constraint.

| Axis | Review question | Evidence to accept |
|---|---|---|
| Hardware efficiency | Do CPU, DMA, memory, and bandwidth budgets close with margin? | Budget table, measured traces, datasheet limits |
| Complexity | Are stateful parts, coupling, boot order, and error paths counted and justified? | Component diagram, dependency graph |
| Maintainability | Are contracts, test seams, observability, and conventions present? | Interface set, test plan, repository structure |
| Real-time behavior | Are deadlines, jitter, blocking, and priority inversion analyzed per path? | Timing budget, scheduling analysis, trace plan |
| Safety/robustness | Are failsafe states, watchdog, recovery, and fault containment designed? | Failure-mode table, injection plan, recovery invariants |

Rate every axis on every evaluated option. Unknown is a finding: it is never
renamed Good, never omitted, and never averaged away. Add an axis (power,
security, cost, upgradeability) only when it is decisive for this architecture.

## Decision Gate

- **Proceed** -- all known hard constraints are satisfied and each remaining
  Unknown has a bounded validation plan.
- **Revise** -- material concerns are correctable, or authorizing evidence is
  missing (an unmeasured timing path, an undefined interface, an unsigned
  contract).
- **Reject** -- no viable option satisfies a hard constraint, or risk cannot be
  made acceptable within scope.

Name blockers explicitly, for example `deadline unverified on control path`,
`no owner for sensor bus`, or `variant matrix unbuilt`. Approval is never
inferred from silence, from a generic "implement it", or from the existence of
a document.

## Proposed Architecture Versus Demonstrated Evidence

A review judges a claim surface. Keep the two apart in every finding:

- **Proposed** -- diagrams, budgets, contracts, and plans. They can be right or
  wrong, but they are not measurements.
- **Demonstrated** -- build logs, test results, traces, measurements, and
  signed evidence.

A diagram that does not match the source is a defect, not decoration: one
abstraction level per diagram, no invented transitions, names identical to the
source. A document is maintenance evidence only; it proves nothing about
behavior on the target.

## Review Report Template

```text
Platform architecture review: <scope> | revision: <id> | depth: full | delta | fast
Context: <authorizing question, target and revision, hard constraints, assumptions>
Evidence inventory: <artifacts found; artifacts missing>
Topology: <actual processors, boundaries, ownership, flows, boot/update, recovery>
Interfaces: <contract coverage, owners, error/timing/version semantics>
Traceability: <requirements covered; orphans; untraced requirements>
Evaluation: <Good | Trade-off | Problem | Unknown per axis, with evidence>
Decision: <Proceed | Revise | Reject>; blockers: <named>
Findings: <severity, evidence location, action>
Follow-up ADRs: <decisions that must be recorded>
Approval: requested | approved (<source>, revision) | superseded
```

## Decision Rules
- Gate hard constraints before preference scoring; a violated non-negotiable is a Revise or Reject, never a low score.
- Unknown is never reported as Good; it is either validated or carried as a named blocker.
- A rating requires an evidence sentence; a rating without evidence is Unknown.
- A finding needs severity, evidence location, and action; "looks fine" is not a finding.
- Review the architecture that exists, not the one the documents describe; a doc/code discrepancy is itself a finding.
- Prefer explicit configuration over invented defaults; flag every assumption.
- Safety/security-relevant conclusions require human review (review_required: true); this skill is not certification.
- A long-lived decision accepted by the review is recorded as a short ADR: context, options, decision, consequences, reopen trigger.
- Approval is explicit and tied to a revision; silence or a generic "implement it" never counts.

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Deliverables
- Review report (template above) under `.axiom/runs/<timestamp>/axiom-platform-architecture-review/`.
- Findings register: severity, evidence location, action, owner.
- Decision record with Proceed/Revise/Reject and named blockers.
- Follow-up ADR list for long-lived decisions.
- Run manifest with the artifacts inspected and the gaps found.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green.
- Every requirement in scope is traced, or listed as an orphan with a reason.
- Every evaluated axis has a rating with evidence, or is explicitly Unknown with a validation plan.
- The decision gate is stated with named blockers; no blocker is hidden behind an aggregate score.
- Proposed architecture and demonstrated evidence are separated in the report.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-platform-architecture-review`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Missing inputs invented instead of flagged -> require explicit inputs.
- Review with no authorizing question -> findings that cannot be acted on; restate the decision the review supports.
- Document reviewed instead of the implemented architecture -> stale design certified; diff doc against code and record both.
- Rating inflation: Unknown written as Good -> unsafe Proceed; force an evidence sentence per rating.
- Aggregate score hides a violated hard constraint -> gate constraints first.
- Approval inferred from silence or a generic instruction -> require explicit approval for a named revision.
- Review drifts into implementation -> stop after the gate and hand the change to the implementation workflow.
- Unreviewed safety/security output merged -> block at review gate.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.






## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code. AI must not modify without human approval.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.



## Copyright-safe standards references

Identifiers and clause numbers only -- no normative text reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | LOW |


## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety/security-critical; requires human approval and impact assessment |
| HIGH | Significant impact; requires review |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

### Rule impact assignments

All rules in this skill default to MEDIUM unless marked CRITICAL or HIGH
in the rule ID -> clause map above.

## Deviation management

Any deviation must be recorded with: Rule ID, reason, file/location,
approver, and date. CRITICAL-rule deviations require safety-lead approval
and an impact assessment. Deviations are first-class artifacts, not comments.


## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.


## References
- Authoritative standard identifiers listed in catalog; landing URLs only, no normative text.
