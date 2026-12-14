---
name: axiom-sensor-diagnostics
title: Sensor Diagnostics
description: >
  Detects sensor faults (stuck-at, out-of-range, timeout, CRC error,
  communication loss), supports degraded mode and watchdogs, and provides
  fault-injection testing and evidence. Use when sensor diagnostics tasks arise
  in generic-embedded projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [generic-embedded, iot, industrial, automotive, robotics]
platforms: [mcu, mpu, soc, mpsoc]

axiom:
  dotted_name: axiom.generic-embedded.sensor.diagnostics
  domain: generic-embedded
  subdomain: sensor
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [diagnostics, fault-detection, degraded-mode, watchdog]

  related_skills: [axiom-sensor-acquisition, axiom-sensor-driver-integration, axiom-sampling-timestamping, axiom-sensor-calibration, axiom-digital-filtering, axiom-multi-sensor-synchronization, validation, fault-injection]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [diagnostics design, fault injection report]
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
# Axiom Sensor Diagnostics

## Purpose
Detects and manages sensor faults: stuck-at, out-of-range, timeout, CRC error
and communication loss. Defines degraded modes, watchdogs, reporting and
fault-injection testing with evidence.

Scope: sensor diagnostics (generic-embedded). Maturity: experimental. This skill
is original AxiomEmbedded content.

## When to Use
- Adding fault detection to a sensor path.
- Designing degraded operation for sensor failure.
- Building diagnostic reporting and logging.
- Planning fault-injection campaigns.

## When Not to Use
- For sensor integration (use axiom-sensor-driver-integration).
- For calibration (use axiom-sensor-calibration).
- For safety certification claims (record as safety work).

## Required Inputs
- Repository path and target file list.
- Sensor operating ranges and expected behavior.
- Fault definitions and severity levels.
- Degraded mode requirements.
- Reporting channel (logs, telemetry, DTC).

## Optional Inputs
- Existing diagnostic frameworks.
- Fault trees or FMEA.

## Prerequisites
- Acquisition and driver layers in place.
- Reporting/logging infrastructure.
- Fault injection harness.

## Execution Workflow
1. Normalize the request into objective, scope and constraints.
2. Inspect repo context and diagnostic artifacts.
3. Define fault types and detection rules.
4. Implement detection and degraded mode.
5. Implement reporting and watchdog.
6. Implement fault injection tests.
7. Validate and record evidence.
8. Run checks and record results.
9. Produce traceability and review evidence.
10. Summarize assumptions, risks and next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Every fault must have a defined detection rule and severity.
- Degraded mode must be safe and documented.
- Fault injection must be repeatable and evidenced.
- Never claim safety compliance from diagnostics alone.
- A single sample never trips a persistent fault; use persistence counts and
  hysteresis, and record the threshold.
- A watchdog that is fed by an activity that can continue while the data path
  is dead proves nothing; feed it only from proven progress.
- Detection latency is a requirement, not an observation; measure it.
- Distinguish transient, persistent and latent faults in the report.
- A stuck sensor that keeps reporting a valid-looking value is the hard case;
  cross-check rate of change or a second source.

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Deliverables
- Run report under `.axiom/runs/<timestamp>/axiom-sensor-diagnostics/`.
- Diagnostics design and fault injection report.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.
- Fault injection tests cover all defined faults.
- Degraded mode verified.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-sensor-diagnostics`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Missing fault coverage -> latent failures.
- No degraded mode -> unsafe shutdown.
- Unrepeatable injection -> unverified diagnostics.
- Alert fatigue -> ignored faults.
- Watchdog fed from an idle or timer ISR -> a blocked application task is
  masked; feed from the progress that actually matters.
- Stuck sensor reports a plausible constant -> out-of-range checks never fire;
  add rate-of-change or redundancy.
- Detection rule copied from another sensor with a different noise floor ->
  false trips or no trips; derive thresholds from measured data.
- Degraded mode designed but never exercised -> it fails on the first real
  fault; test the transition and recovery.
- Fault logged without severity or timestamp -> the report cannot be acted on.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.
- Do not silently alter user code outside the declared change scope.

## Copyright-safe standards references

No normative text from any standard is reproduced here. Only rule identifiers,
clause numbers, applicability metadata, and project-authored interpretations
are stored; verification is against the cited edition.

### Rule ID -> clause map

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| safety-fault-detection | Fault detection / diagnostics | MEDIUM |
| iec-62443-secure-deployment | IEC 62443-4-2 | LOW |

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
| safety-fault-detection | MEDIUM |
| iec-62443-secure-deployment | LOW |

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
- Authoritative standard identifiers listed in catalog; landing URLs only, no
  normative text.

## 1. Fault Detection
- Stuck-at: detect constant value over N samples.
- Out-of-range: compare against min/max physical limits.
- Timeout: no new sample within expected interval.
- CRC error: checksum mismatch on read.
- Communication loss: bus transaction failures or device not present.
- Implausibility: rate-of-change or cross-sensor inconsistency.

## 2. Watchdog for Sensor
- Arm a watchdog per sensor with timeout = expected period + margin.
- Kick on valid sample; expire triggers fault handling.
- Distinguish soft (retry) vs hard (degrade) expiry.

## 3. Degraded Mode
- Define safe behavior when a sensor fails: hold last valid, use redundant,
  reduce functionality, or safe shutdown.
- Document transition criteria and recovery.
- Ensure degraded mode is tested, not just designed.

## 4. Reporting
- Log faults with timestamp, sensor id, fault type, severity.
- Expose status to telemetry/health endpoint.
- Map to DTCs where applicable.
- Avoid flooding; rate-limit repeated faults.

## 5. Fault Injection Testing
- Inject faults via mock bus: NACK, timeout, short read, CRC fail, stuck value.
- Verify detection latency and correct classification.
- Verify degraded mode activation and recovery.
- Record injection scripts and results as evidence.

## 6. Evidence
- Fault definitions and detection rules.
- Fault injection test results.
- Degraded mode verification.
- Timing of detection vs requirement.
- Review of diagnostic coverage.

## 7. Fault Taxonomy

| Fault | Detection idea | Typical latency target | Usual response |
|---|---|---|---|
| Stuck-at | constant value over N samples, unchanged despite stimulus | seconds | degrade, flag |
| Out-of-range | below physical minimum or above maximum | one sample | clamp, flag |
| Saturation | pinned at ADC or register limit | one sample | flag, reject calibration |
| Timeout / no data | no new sample within period + margin | one period | retry, then degrade |
| CRC / checksum | bus or frame check fails | one transaction | retry, then degrade |
| Communication loss | repeated NACK, bus error, device absent | bounded retries | degrade, reset bus |
| Implausible rate | change faster than physics allows | few samples | flag, hold last |
| Cross-channel mismatch | redundant sensors disagree | few samples | vote, degrade |
| Stale timestamp | timestamp not advancing | one period | treat as no data |
| Sequence gap | missing sequence numbers | one period | count loss, flag |

Severity is assigned per fault and per application, not copied from the table.

## 8. Detection Design

- Thresholds come from measured noise and physics, not from round numbers.
- Persistence: a fault becomes active after M of N samples; a transient is
  counted but not raised at full severity.
- Hysteresis on recovery: a fault clears after K consecutive good samples.
- State the detection latency for each rule and compare it with the requirement.
- A detection rule that can never fire (dead code) is a finding.

## 9. Per-Sensor Watchdog

- Timeout = expected period + margin, with the margin justified.
- Soft expiry: retry or reinitialize, bounded.
- Hard expiry: raise the fault and enter degraded mode.
- Kick only from valid sample completion, not from an unrelated timer.
- Record the timeout, the kick source and the recovery path.

## 10. Degraded Mode State Machine

States (adapt names to the product): normal -> suspect -> degraded -> safe.
- Transition criteria are explicit for each edge.
- Recovery is explicit: what condition returns to normal and how it is
  verified.
- The output in each state is defined (hold last valid, redundant source,
  reduced function, safe shutdown).
- The state is visible in diagnostics and in the health report.
- Every transition is tested by injection, not only designed.

## 11. Fault Injection

- One fault per test, repeatable with a scripted mock bus or a hardware
  switch.
- For each fault verify: detection (did it fire), classification (correct
  type), latency (within target), degraded mode (correct state) and recovery
  (returns when the fault clears).
- Keep the injection script and its output as evidence.
- Include the hard case: a sensor that answers but returns plausible wrong
  data.

## 12. Reporting

- Every fault record has: timestamp, sensor ID, fault code, severity, state,
  and a rate limit.
- Repeated faults are aggregated, not flooded; keep the first and the count.
- Map to the product's diagnostic trouble codes or telemetry schema when one
  exists.
- Health summary: per sensor, current state plus counters of faults by type.

## 13. Diagnostics Evidence Vocabulary

- declared: thresholds from datasheet or requirements.
- measured: noise floor, detection latency, injection results.
- derived: thresholds computed from measured noise with the formula shown.
- assumed: a threshold without measurement.
- unknown: a fault with no test.
Coverage is reported as faults defined / faults injected / faults verified.
