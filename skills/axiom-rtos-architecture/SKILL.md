---
name: axiom-rtos-architecture
title: RTOS Architecture Review
description: >
  Reviews RTOS task, priority, IPC and timing architecture for determinism and
  stack safety. Use when rtos architecture tasks arise in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, rtos]

axiom:
  dotted_name: axiom.platform.rtos.architecture
  domain: platform
  subdomain: rtos
  category: architecture
  maturity: experimental
  owner: axiom-embedded
  tags: [rtos]

  related_skills: []

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [RTOS review]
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
# Axiom RTOS Architecture Review

## Purpose
Reviews an RTOS architecture for determinism, deadline safety, data ownership, stack safety, watchdog independence, and power behavior. The output is a findings table with severity, evidence, and required action - not a style opinion.

Scope: rtos (platform). Maturity: experimental. This skill is original AxiomEmbedded content.

## When to Use
- A task set, priority map, queue layout, ISR handoff, memory map, or watchdog design is proposed or changed.
- A deadline miss, jitter complaint, priority inversion, stack overflow, or queue overflow must be explained.
- Before tuning priorities or periods, adding a low-power mode, or moving buffers between memory regions.
- Inputs listed below are available.

## When Not to Use
- As a substitute for qualified safety/security certification review.
- When the required inputs are absent (record the gap instead of inventing data).
- When the question is register-level driver debugging or RTOS API syntax; use the platform, driver, or RTOS skill instead.

## Required Inputs
- Repository path and target file list (task creation, ISR handlers, queues, configuration).
- Timing requirements: period, deadline, and jitter bound per activity; safety response per miss.
- RTOS, version, port, tick rate, core count, and memory map (internal and external RAM, DMA-capable regions).
- Stack-size units for the port and how they are configured.
- User objective and constraints.
- Domain artifacts for rtos (see skill references/).

## Optional Inputs
- Trace captures, stack high-water reports, queue-depth telemetry, reset-cause logs, current measurements, and prior review findings.

## Prerequisites
- `axiom doctor --skip-tests` green; relevant base skills loaded.

## Execution Workflow
1. Normalize the request into objective, scope, and constraints.
2. Record the RTOS, version, port, tick rate, core count, and stack-size units from the build configuration - never assume them.
3. Build the task inventory: every task, ISR, work item, timer callback, and where each is created.
4. Fill one task record per activity: period or trigger, deadline, WCET evidence, priority, affinity, stack location and size, blocking calls, failure response. Mark missing values `unverified`.
5. Check the deadline argument: utilization and blocking bounds, priority assignment, priority inversion, critical-section duration.
6. Check the data path: producer and consumer per queue or channel, depth, overflow policy, latest-value versus lossless ordering, ISR-safe APIs and the yield idiom, DMA buffer ownership and cache handling.
7. Check memory: static allocation, heap use after init, stack sizing and high-water evidence, hot-data placement.
8. Check watchdog and recovery: owner, health evidence, output safe state, reset-cause persistence, recovery path.
9. Check power: idle and sleep entry, tickless behavior, wake sources, measured current.
10. Rate each finding with severity, evidence, and action; separate design values from measured values.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Prefer explicit configuration over invented defaults; flag every assumption.
- Safety/security-relevant outputs require human review (review_required: true).
- Task count follows independent scheduling needs, not "one task per feature"; extra tasks must justify their stack, latency, and deadline cost.
- Latest-value snapshot for state; lossless queue for events. A queue that mixes both is a finding.
- A queue without a stated overflow policy and a drop counter is a finding, not a default.
- Static allocation is the default. Runtime allocation after scheduler start needs a bounded pool, a measured worst case, and a failure response.
- Hot control data and stacks stay in fast DMA-capable internal memory; external RAM requires measured latency evidence.
- ISR-to-task handoff is the default beyond bounded event capture. Work stays in an ISR only when its worst-case duration is measured and the platform supports it safely.
- Every priority assignment traces to a rate-monotonic or deadline-monotonic argument, or a documented exception.
- A watchdog without health evidence is a finding: it can mask a stuck task.
- Fix blocking and unbounded paths before adjusting priorities or periods.

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Deliverables
- Run report under `.axiom/runs/<timestamp>/axiom-rtos-architecture/`.
- Task table: one record per task, ISR, or work item, with `unverified` fields marked.
- Findings table: ID, severity, rule, evidence (file:line, trace, measurement), required action, owner.
- Data-path table: queue or channel, producer, consumer, depth, overflow policy, ordering mode, drop counter.
- Memory table: task, stack location, unit, size, high-water mark, heap use.
- Timing evidence: utilization and blocking budget per priority level; measured latency and jitter where available.
- Skill-specific artifacts listed in catalog outputs.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.
- Every task has a record; every unverified field is marked, not guessed.
- Every queue has a depth rationale and an overflow policy.
- Every priority has an assignment argument.
- Watchdog owner, health evidence, and safe-state behavior are defined.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-rtos-architecture`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Task record filled with design values presented as measured WCET -> label the source of every number.
- Queue sized "large enough" with no drop accounting -> require the burst calculation and a drop counter.
- Latest-value overwrite used for command or event streams -> switch to a lossless path or document the loss.
- Highest priority given to the fastest task instead of the nearest deadline -> redo the assignment from deadlines.
- Watchdog fed from a timer ISR that keeps running while application tasks are stuck -> move ownership to a health monitor.
- Stack high-water reported in the wrong units (words versus bytes) or before the worst-case load -> re-measure on target.
- Hot buffers placed in external RAM for capacity reasons -> move them to internal memory or prove the latency budget.
- A blocking I2C, flash, or log call inside a control tick explained as "usually fast" -> bound it or move it out.
- Priority inversion hidden by raising priorities -> check inheritance or ceiling and lock hold times.
- ISR calling a non-ISR-safe API, or omitting the yield-from-ISR idiom -> fix the handoff.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.

## Review Checklist
- [ ] RTOS, version, port, tick rate, cores, and stack units recorded from configuration.
- [ ] Task inventory complete: tasks, ISRs, work items, timers, callbacks.
- [ ] Task records complete; every missing value marked `unverified`.
- [ ] Schedulability argument per priority level, including blocking time.
- [ ] Priority inversion handled (inheritance or ceiling) on every shared mutex.
- [ ] Critical sections bounded and measured.
- [ ] Each queue or channel has an owner, depth rationale, overflow policy, and drop counter.
- [ ] Latest-value versus lossless choice documented per data type.
- [ ] ISR uses only ISR-safe APIs with the correct yield idiom.
- [ ] DMA buffers: lifetime, alignment, cache clean/invalidate direction, ownership handoff.
- [ ] Static allocation; no unbounded heap after init.
- [ ] Stacks sized analytically with a guard and a measured high-water mark in port units.
- [ ] Hot data and stacks in internal memory; external RAM justified by measurement.
- [ ] Watchdog owner, health evidence, output safe state, and recovery path defined.
- [ ] Stale-sensor, deadline-miss, and lost-command behavior defined.
- [ ] Latency and jitter measured under representative load.
- [ ] Power-mode entry/exit and wake sources reviewed.

## Evidence Vocabulary
Label every finding so the review cannot overstate what was proven:

| Label | Meaning |
|---|---|
| Measured | Captured on target with stated workload, tool, and timebase |
| Traced | Observed in a trace capture; timing may be partial |
| Static | Read from source, configuration, or map file; no runtime proof |
| Calculated | Derived from documented values; assumptions listed |
| Design value | What the architecture intends, not what the implementation does |
| Unverified | Not yet checked; must appear as an open item, never as a pass |

A finding may cite several labels, but a claim is only as strong as its weakest label.

## Copyright-safe standards references

No normative text from any standard is reproduced here. Only rule identifiers,
clause numbers, applicability metadata, and project-authored interpretations
are stored; verification is against the cited edition.

### Rule ID -> clause map

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| realtime-deadline-guarantee | Schedulability analysis | HIGH |
| safety-stack-overflow-prevention | Stack overflow detection | MEDIUM |
| security-task-isolation | Task isolation | MEDIUM |
| misra-c-rtos-integration | RTOS integration rules | MEDIUM |

## Impact tiers

| Impact tier | Meaning | Typical handling |
|---|---|---|
| CRITICAL | Safety/security-critical; release blocker; core/evidence zone | Human approval required; no autonomous AI action |
| HIGH | Major correctness or compliance impact | Reviewed change; evidence required |
| MEDIUM | Moderate impact | Standard review |
| LOW | Minor or advisory | Batched review acceptable |

### Rule impact assignments

| Rule ID | Impact tier |
|---|---|
| realtime-deadline-guarantee | HIGH |
| safety-stack-overflow-prevention | MEDIUM |
| security-task-isolation | MEDIUM |
| misra-c-rtos-integration | MEDIUM |

## Deviation management

Any deviation from a rule or standard in this skill must be recorded as a
first-class artifact (not a code comment) with all of the following:

- Rule ID
- Reason
- File / location
- Approver
- Date

Deviations against CRITICAL rules require a safety/security lead approval and
an impact assessment. Store deviation records under the project evidence or
change-control location and link them in the traceability matrix.

## Builder + reviewer pairing

This skill produces reviewable artifacts. Its outputs must be
independently checked by a human reviewer or the domain review skill
before acceptance; solo use requires an explicit waiver recorded in
the deviation log.

## Three-zone autonomy

Autonomy is zoned by risk; the V&V boundary is the automation boundary.

- Core / evidence zone (AI no access, human accountable): certified or
  qualified artifacts, evidence records, safety/security-critical code, and
  release baselines. AI must not read or write here without an explicit
  human-approved change request.
- Gray zone (AI assistant + HITL): AI plans and drafts; a human decides and
  approves each step. Architecture, requirements, tests with safety impact,
  and verification-affecting configuration live here.
- Non-critical zone (AI unrestricted): documentation, examples, scaffolding,
  low-risk refactors, and tooling glue.

This skill's outputs are treated as gray-zone by default; AI may draft but
a human approves. AI must never act autonomously in the core/evidence zone.

## References
- Authoritative standard identifiers listed in catalog; landing URLs only, no normative text.
