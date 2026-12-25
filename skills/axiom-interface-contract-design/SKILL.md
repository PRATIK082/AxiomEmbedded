---
name: axiom-interface-contract-design
title: Interface Contract Design
description: >
  Designs versioned interface contracts between software components and
  subsystems (signals, services, APIs, diagnostic ports), with compatibility
  checks and traceability from requirements to integration tests. Use when
  interface contract design tasks arise in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu]

axiom:
  dotted_name: axiom.cross-domain.interface.contract.design
  domain: cross-domain
  subdomain: architecture
  category: design
  maturity: production
  owner: axiom-embedded
  tags: [interface, contract, architecture, traceability]

  related_skills: [axiom-platform-architecture-review, axiom-architecture-decision-records]

  lifecycle: [requirements, architecture, design, integration, verification]
  standards: []
  artifact_types: [interface contract, compatibility report]
  mcp_tools: [run_skill, validate_skill, generate_checklist, generate_traceability_matrix]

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
  - generate_traceability_matrix
---
# Axiom Interface Contract Design

## Purpose
Define exact, versioned contracts for every interface a component exposes or consumes --
function signatures, message/signal layouts, service operations, timing and error
semantics -- so integration failures become contract violations caught at review time,
not debug sessions. Produces an interface contract plus a compatibility report against
the actual implementation.

## When to Use
- Two teams or components integrate across a defined boundary (SWC-to-SWC, app-to-BSW,
  node-to-node, ECU-to-tester).
- An interface changes and consumers must be assessed for breakage.
- Recurring integration defects trace back to undocumented assumptions.

## When Not to Use
- As certification evidence on its own; contracts support, but never replace,
  qualified safety/security review.
- When no consumer or producer can be named -- a contract with one side is fiction.

## Required Inputs
- Repository path and the target interface files (headers, IDLs, DBC/ARXML extracts,
  service manifests).
- Objective: which boundary is contracted and which version baseline applies.
- Constraints: compatibility policy (strict semver, backward-compatible-only, freeze).

## Optional Inputs
- Prior run manifests, existing ICD documents, integration test plans.

## Prerequisites
- `axiom doctor --skip-tests` green; `axiom-platform-architecture-review` loaded for
  system context.

## Review Depth

| Depth | Choose when | What runs |
|---|---|---|
| Full contract | A new boundary, a new producer/consumer pair, or a safety-related interface | Every workflow step, plus option evaluation and the acceptance gate |
| Contract delta | A version change, a new element, or a changed error/timing behavior on an existing contract | Inventory and compatibility steps restricted to the changed elements and their consumers |
| Fast path | Editorial corrections with no semantic change (typo, comment, formatting) | Correct and re-validate; no gate |

A fast-path change that alters a type, range, unit, default, timing value, or
error behavior is not editorial -- it re-enters at delta.

## Interface-First Definition

Before implementation, every contract states for each element:

- **Responsibility** -- what the producer guarantees and what the consumer may assume.
- **Inputs/outputs** -- name, kind (signal, operation, API, diagnostic port), type, range, unit, default, endianness where applicable.
- **Failure semantics** -- invalid value, timeout, stale data, init-order violation, overflow, and the specified response to each; "undefined behavior" is not a response.
- **Schema/signature** -- exact layout, field order, alignment, and version.
- **Timing** -- period, deadline, latency budget, stale threshold, and how each is measured.
- **Concurrency** -- who may call, from which context (ISR, task, process), reentrancy, locking, and buffer ownership.
- **Compatibility** -- versioning policy, allowed changes, and what forces a major bump.

An interface without failure semantics is incomplete, not "to be documented later".

## Execution Workflow
1. Normalize the request into boundary, direction (provided/required), version baseline, and review depth.
2. Inventory the boundary: enumerate every operation, signal, error code, timing assumption, and owner from both code and docs; record every discrepancy between them.
3. Draft the contract from `templates/interface-contract.template.yaml`: identity, version, compatibility policy, and each element with the fields of the Interface-First Definition.
4. Evaluate mechanism options where the boundary allows a choice (synchronous call, message queue, shared memory, bus protocol, RPC) with the matrix below.
5. Check compatibility: compare the draft against actual producers and consumers; every mismatch becomes a finding with severity, evidence location, and action.
6. Generate traceability rows (requirement -> contract element -> test) for every element, and completely for safety-related elements.
7. Review with both-side owners; apply the contract; re-run `validate_skill`; record the decision.

## Tool Invocations
- `run_skill` with structured context; dry-run before writing contracts into the repo.
- `generate_traceability_matrix` for requirement -> element -> test rows.
- `validate_skill` must pass before the contract is declared binding.

## Interface Option Evaluation

When the mechanism is not fixed, gate hard constraints first (deadline, memory
ceiling, safety mechanism, bus capability), then rate each option:

| Axis | Question | Evidence |
|---|---|---|
| Hardware efficiency | Copy cost, buffer memory, bus utilization | Budget estimate, measured trace |
| Complexity | Number of stateful paths, handshakes, retries | Sequence/state diagram |
| Maintainability | Testability, observability, version clarity | Contract test plan |
| Real-time behavior | Worst-case blocking, jitter, priority inversion | Timing analysis |
| Safety/robustness | Error detection, stale data, overload behavior | Failure-mode table |

Rate **Good**, **Trade-off**, **Problem**, or **Unknown** with one evidence
sentence. Unknown is a finding; never average it away. No aggregate score may
hide a violated hard constraint.

## Contract Acceptance Gate

- **Proceed** -- every element is complete, owners are named, no un-triaged
  mismatch remains, and each remaining Unknown has a bounded validation plan.
- **Revise** -- missing fields, an unsigned version, an unresolved mismatch, or
  absent safety analysis.
- **Reject** -- the boundary cannot be contracted (no named producer or
  consumer, or incompatible hard constraints with no viable mechanism).

Name blockers explicitly. Approval is tied to a contract version and recorded
by both-side owners; silence or a generic "looks fine" is not sign-off.

## Contract Decisions and Evidence

- Long-lived choices (versioning policy, sync versus async, ownership of a
  shared buffer) get a short ADR: context, options, decision, consequences,
  reopen trigger.
- The contract is a claim; only integration tests, traces, and measurements
  demonstrate the behavior. Keep "contract says" and "measured" separate in
  the report.

## Decision Rules
- Synchronous call only when the caller can tolerate the worst-case blocking time;
  otherwise async with explicit queue-depth and overflow policy.
- Every contract carries a version and a changelog; breaking changes bump major and
  require consumer sign-off -- no silent widening of ranges or reordering of fields.
- Error behavior is part of the contract: timeouts, invalid values, and init-order
  violations each map to a specified response, never to undefined behavior.
- Safety-related signals additionally require range plausibility and stale-data
  detection; flag them for human review.
- One owner per element; an element with two owners has no owner.
- Units, endianness, and range are mandatory on every field; a unit-less contract is rejected.
- Voltage and logic-level domains are part of the contract when the boundary crosses them; a shared ground does not fix a level mismatch.
- Timing values are budgets, not hopes: each has a deadline, a stale threshold, and a measurement method.
- Contract status is explicit: draft, proposed, binding, or superseded; a superseded contract is frozen and linked to its successor.

## Workflow
Follow Execution Workflow; record per-step evidence (files inspected, decisions taken,
mismatches found) in the run manifest.

## Deliverables
- `interface-contract.yaml` (from template) under the agreed output directory.
- Compatibility report with findings ranked by severity.
- Run report + manifest under `.axiom/runs/<timestamp>/axiom-interface-contract-design/`.

## Acceptance Criteria
- Every boundary element has type, range, unit, default, and error behavior.
- Failure semantics (timeout, invalid, stale, init-order) are specified for every element.
- Zero un-triaged mismatches between contract and implementation.
- Traceability rows complete for safety-related elements.
- The acceptance gate is stated with named blockers; both-side owners signed the same contract version.

## Acceptance
- All checklist gates pass; owners of both sides have signed the contract version.

## Validation Procedure
- `validate_skill` passes; checklist gates green; contract parses against its template
  schema; consumer-owner review recorded.

## Common Failure Modes
- Undocumented units or byte order -> require unit/endianness on every field; reject
  unit-less contracts.
- "Temporary" backdoor access bypassing the contract -> list as a finding with removal date.
- Version drift between doc and code -> single-source rule: code annotations generate
  the doc, or the doc is checked against code in CI.
- Two owners for one element -> nobody updates it; assign one owner.
- Contract describes intent while code does something else -> compatibility-check against the real producer and consumer, not the docs.
- Timing assumption undocumented -> the consumer treats stale data as fresh; require stale detection.
- Logic-level or voltage-domain mismatch across the boundary -> damage or unreliable reads; check compatibility in both directions.
- Approval assumed from silence -> require an explicit sign-off per contract version.
- Contract review drifts into implementation -> stop after the gate and hand the code change to the implementation workflow.

## Guardrails
- No secrets in contracts or logs; no shell execution; no network calls.
- Never claim standards compliance from a contract review.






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
- AUTOSAR Classic and Adaptive interface concepts (public specification landing pages).
- Project ICD and requirements baseline (project-local).
