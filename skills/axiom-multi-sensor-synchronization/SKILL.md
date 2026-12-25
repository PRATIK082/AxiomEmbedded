---
name: axiom-multi-sensor-synchronization
title: Multi-Sensor Synchronization
description: >
  Synchronizes multiple sensors across shared triggers, aligned timestamps,
  clock domains and fusion timing with deterministic sampling and resource
  arbitration. Use when multi sensor synchronization tasks arise in
  generic-embedded projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [generic-embedded, iot, industrial, automotive, robotics]
platforms: [mcu, mpu, soc, mpsoc]

axiom:
  dotted_name: axiom.generic-embedded.sensor.multi.sensor.synchronization
  domain: generic-embedded
  subdomain: sensor
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [synchronization, multi-sensor, fusion, trigger, clock-domain]

  related_skills: [axiom-sensor-acquisition, axiom-sampling-timestamping, axiom-sensor-diagnostics, axiom-digital-filtering]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [sync design, timing alignment evidence]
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
# Axiom Multi-Sensor Synchronization

## Purpose
Synchronizes multiple sensors for coherent data: shared triggers, timestamp
alignment, clock domains, fusion timing, ordering and resource arbitration with
deterministic sampling and evidence.

Scope: multi-sensor synchronization (generic-embedded). Maturity: experimental.
This skill is original AxiomEmbedded content.

## When to Use
- Integrating two or more sensors that must be temporally aligned.
- Designing sensor fusion pipelines.
- Resolving timestamp skew or ordering issues.
- Arbitrating shared buses or triggers.

## When Not to Use
- For single-sensor acquisition (use axiom-sensor-acquisition).
- For sampling details (use axiom-sampling-timestamping).
- For fusion algorithms (record as application work).

## Required Inputs
- Repository path and target file list.
- List of sensors and their rates and latencies.
- Available triggers, timers and clock sources.
- Fusion timing requirements and skew tolerance.

## Optional Inputs
- Timing captures and skew measurements.
- Existing sync design.

## Prerequisites
- Individual sensor drivers and sampling in place.
- Common time base or synchronization mechanism.
- Measurement equipment for skew verification.

## Execution Workflow
1. Normalize the request into objective, scope and constraints.
2. Inspect repo context and timing artifacts.
3. Define sync architecture (trigger, timestamp alignment).
4. Implement shared trigger and timestamp capture.
5. Implement ordering and arbitration.
6. Validate skew and timing.
7. Run checks and record results.
8. Produce traceability and review evidence.
9. Summarize assumptions, risks and next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Prefer hardware triggers over software sync when available.
- Use one time base across all sensors.
- Document skew and its bound as evidence.
- Never assume sensors are synchronized without measurement.
- Alignment error is a bound, not a number: timestamp error plus latency
  uncertainty plus clock drift over the interval.
- Every sample carries its timestamp and its clock domain; a timestamp added
  later is an estimate.
- A late sample policy is defined before the first test: drop, interpolate or
  degrade, and why.
- Shared bus arbitration is part of the timing budget, not an implementation
  detail.

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Deliverables
- Run report under `.axiom/runs/<timestamp>/axiom-multi-sensor-synchronization/`.
- Sync design and timing alignment evidence.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.
- Measured skew within declared tolerance.
- Resource arbitration tested.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-multi-sensor-synchronization`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Software-only sync -> unbounded skew.
- Multiple time bases -> misalignment.
- Unarbitrated bus access -> corruption.
- Ignored sensor latency -> fusion errors.
- Timestamp taken in the consumer instead of at capture -> data age hidden
  inside the alignment error.
- Clock drift ignored over a long window -> alignment that was good at start
  is wrong at the end.
- Trigger assumed to arrive simultaneously at every sensor -> measure the
  fan-out delay.
- Fusion window sized for the average case -> late samples silently dropped.
- Bus utilization computed from average traffic -> worst-case blocking is
  missed.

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
| safety-timestamp-integrity | Timestamp integrity | MEDIUM |
| realtime-deterministic-sampling | Deterministic sampling | MEDIUM |
| comm-bus-arbitration | Bus arbitration | LOW |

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
| safety-timestamp-integrity | MEDIUM |
| realtime-deterministic-sampling | MEDIUM |
| comm-bus-arbitration | LOW |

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

## 1. Shared Trigger
- Use a single hardware trigger (timer, GPIO, PWM) to start conversions.
- Distribute trigger with matched delays; account for trace length.
- Verify trigger arrival at each sensor.

## 2. Timestamp Alignment
- Capture timestamps in a common time base at each sensor.
- Compensate for known per-sensor latency (conversion + read time).
- Record skew and apply correction in fusion.

## 3. Clock Domains
- Identify all clock domains (MCU, sensor internal, bus).
- Use a common reference (PPS, GPS, or MCU master clock) when possible.
- Document drift between domains and resync strategy.

## 4. Fusion Timing
- Define the fusion window and maximum allowable skew.
- Buffer samples until all channels for a window are available.
- Handle late or missing samples with defined policy (drop, interpolate, degrade).

## 5. Ordering
- Preserve capture order; timestamp primary sort key.
- Use sequence numbers to detect drops and reordering.
- Document channel ordering in the fusion interface.

## 6. Resource Arbitration
- Arbitrate shared buses (I2C/SPI) with a scheduler or mutex at the bus layer.
- Avoid priority inversion; use bounded waits.
- Document bus utilization and worst-case latency.

## 7. Deterministic Sampling
- Fixed schedule; no dynamic reallocation in runtime path.
- Measure worst-case end-to-end latency.
- Verify under load (all sensors active).

## 8. Evidence
- Trigger and timestamp captures.
- Skew measurements across temperature and load.
- Bus utilization analysis.
- Fusion timing test results.

## 9. Time Alignment Model

For each sensor record:
- timestamp source and clock domain
- the point in the chain where the timestamp is captured (sample, conversion
  end, read completion, publication)
- known latency from physical event to timestamp, with uncertainty
- clock frequency, resolution and wrap period

The alignment error bound for a pair of samples is:
timestamp error (both) + latency uncertainty (both) + drift x time since sync.

State the bound; do not state a single skew number without it.

## 10. Trigger Architecture

- Hardware trigger fan-out from one timer or GPIO is preferred; measure the
  arrival delay at each sensor.
- Software sync is acceptable only when the resulting skew is inside the
  requirement and measured.
- A trigger that starts conversion does not mean the data is ready at the
  same time; capture ready signals.
- Trigger trace length and buffering are part of the skew budget.
- Verify trigger arrival per sensor, not just that the trigger fired once.

## 11. Clock Domains and Drift

- List every domain: MCU core, bus, sensor internal oscillator, external
  reference.
- Use one reference where possible; document drift and resynchronization for
  the rest.
- Convert timestamps explicitly between domains; never subtract timestamps
  from different clocks.
- Over a long window, ppm drift becomes significant: compute it before
  declaring alignment.
- Handle wrap with modular arithmetic and a bounded interval.

## 12. Rate Budget and Scheduling

- Per sensor: bus time + conversion + processing must fit its period.
- Several sensors on one bus share a schedule; check worst-case blocking and
  priority inversion, not just average utilization.
- Choose a schedule (fixed tick, least common multiple of periods, or
  priority-driven) and record which samples are late.
- Reserve margin for retries and diagnostics; a budget at 100 percent has no
  room for an error path.

## 13. Fusion Window and Late Samples

- Define the window, the maximum allowed skew, and the grouping rule.
- Buffer until all channels of a window are present or the window expires.
- Late or missing samples get the declared policy: drop the window,
  interpolate with a stated method, or degrade with a flag.
- Preserve ordering by timestamp, with sequence numbers for ties and gaps.
- The fusion output carries the provenance of every input sample.

## 14. Measuring Skew

- Skew is measured, not assumed: a shared stimulus or a known trigger edge
  captured at each sensor's timestamp is the evidence.
- Measure at multiple points across temperature and load; report the worst.
- Record the capture setup (instrument, probe points, resolution).
- Compare measured skew with the alignment bound; if they disagree, one of
  them is wrong.

## 15. Synchronization Evidence Vocabulary

- declared: nominal periods, clock frequencies.
- measured: trigger arrival delays, timestamp skew, bus occupancy.
- derived: alignment bound with the drift calculation shown.
- assumed: a latency that was never measured.
- unknown: a clock domain with no reference.
A fusion timing test passes only for the workload, temperature and time window
it actually covered.
