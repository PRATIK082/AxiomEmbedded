---
name: axiom-sensor-calibration
title: Sensor Calibration
description: >
  Plans and executes sensor calibration: offset and gain, factory and field
  procedures, two-point calibration, temperature compensation, NVM storage,
  validation and drift tracking without fabricating constants. Use when sensor
  calibration tasks arise in generic-embedded projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [generic-embedded, iot, industrial, automotive, robotics]
platforms: [mcu, mpu, soc, mpsoc]

axiom:
  dotted_name: axiom.generic-embedded.sensor.calibration
  domain: generic-embedded
  subdomain: sensor
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [calibration, offset, gain, nvm, temperature-compensation]

  related_skills: [axiom-sensor-acquisition, axiom-digital-filtering, axiom-sensor-diagnostics, validation]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [calibration procedure, calibration record, nvm layout]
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
# Axiom Sensor Calibration

## Purpose
Defines calibration methodology for sensors: offset/gain correction, factory vs
field procedures, two-point calibration, temperature compensation, storage in
NVM, validation and drift tracking. Emphasizes evidence and forbids fabricating
constants.

Scope: sensor calibration (generic-embedded). Maturity: experimental. This skill
is original AxiomEmbedded content.

## When to Use
- Commissioning a new sensor or product line.
- Correcting offset, gain or nonlinearity.
- Implementing field recalibration.
- Tracking drift over lifetime.

## When Not to Use
- For acquisition architecture (use axiom-sensor-acquisition).
- For filtering (use axiom-digital-filtering).
- When no reference standard or golden unit is available (record the gap).

## Required Inputs
- Repository path and target file list.
- Sensor datasheet accuracy and temperature coefficient, with revision.
- Exact sensor part and revision, supply and reference.
- Reference standard or golden unit available for calibration, with its
  uncertainty and calibration date.
- NVM layout and write endurance budget.
- Operating temperature range.
- The measurement contract: quantity, range, acceptable error and environment.

## Optional Inputs
- Existing calibration records.
- Factory calibration data.
- Drift history.

## Prerequisites
- Stable measurement setup and reference.
- NVM driver with wear leveling if needed.
- Temperature chamber or controlled environment for temp comp.

## Execution Workflow
1. Normalize the request into objective, scope and constraints.
2. Inspect repo context and calibration artifacts.
3. Define calibration model and procedure.
4. Implement calibration capture and computation.
5. Implement NVM storage and validation.
6. Implement temperature compensation.
7. Validate and record evidence.
8. Run checks and record results.
9. Produce traceability and review evidence.
10. Summarize assumptions, risks and next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Never fabricate calibration constants; derive from measured reference.
- Store calibration with version, CRC and validity flag.
- Validate calibration on boot; fall back to factory or safe default if invalid.
- Track drift and trigger recalibration thresholds.
- Calibration cannot be better than the reference; the reference uncertainty
  is part of the residual error budget.
- Record the residual error at every calibration point, not just the fit.
- Calibrate only against a stable sensor: fix warm-up and drift first.
- One calibration belongs to one unit, one reference and one date; never
  apply it to another unit silently.
- Do not calibrate while the sensor is saturated, disconnected or in a fault
  state; diagnose first.

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Deliverables
- Run report under `.axiom/runs/<timestamp>/axiom-sensor-calibration/`.
- Calibration procedure and records.
- NVM layout documentation.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.
- Calibration validated against reference within declared tolerance.
- Drift tracking demonstrated.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-sensor-calibration`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Fabricated constants -> invalid measurements; always derive from reference.
- Missing CRC -> corrupted calibration applied silently.
- No temperature comp -> drift across operating range.
- Excessive NVM writes -> wear-out.
- Calibrated against a drifting or unknown reference -> coefficients that fit
  one moment and fail the next.
- Single-point calibration used for a gain error -> residual grows with range;
  add a second point.
- Coefficients stored without schema version -> a firmware update reads the
  old layout as the new one.
- Temperature compensation taken from datasheet typical values instead of
  measured data -> optimistic residual error.
- Calibration performed before warm-up -> a cold sensor's offset is baked in.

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
| safety-calibration-traceability | Calibration traceability | MEDIUM |
| security-calibration-integrity | Calibration data integrity | MEDIUM |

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
| safety-calibration-traceability | MEDIUM |
| security-calibration-integrity | MEDIUM |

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

## 1. Calibration Models
- Offset: corrected = raw - offset.
- Gain: corrected = raw * gain.
- Two-point: solve offset and gain from two reference points.
- Polynomial or piecewise for nonlinear sensors; justify order.
- Keep the model minimal; prefer two-point over high-order fits.

## 2. Factory vs Field Calibration
- Factory: controlled environment, reference standard, full temperature range,
  stored as golden calibration.
- Field: user-triggered or scheduled, limited points, updates field overlay
  without overwriting factory baseline.
- Always preserve factory calibration; field calibration is a delta or
  replacement with audit trail.

## 3. Two-Point Procedure
1. Expose sensor to reference low point; record raw.
2. Expose sensor to reference high point; record raw.
3. Compute offset and gain.
4. Validate at a mid point.
5. Store with CRC and validity flag.
6. Reject if residual error exceeds tolerance.

## 4. Temperature Compensation
- Characterize offset/gain vs temperature in a chamber.
- Store a temperature coefficient or lookup table.
- Apply compensation using the sensor's own temperature if available.
- Validate across the operating range; record worst-case residual.

## 5. NVM Storage
- Store calibration struct with version, CRC32 and validity flag.
- Use wear leveling or update counters for frequent writes.
- Provide read/write APIs with typed errors.
- Never write on every sample; write only on calibration events.
- Document memory layout and migration path for version changes.

## 6. Validation
- On boot, read and validate CRC; mark invalid if mismatch.
- Apply factory fallback when field calibration invalid.
- Cross-check against a secondary reference periodically.
- Record calibration date, operator and reference ID.

## 7. Drift Tracking
- Periodically compare sensor output to a reference or redundancy.
- Track trend and set recalibration threshold.
- Log drift events for fleet analysis.
- Do not auto-correct without evidence and review.

## 8. Evidence
- Calibration procedure document.
- Reference standard certificates and IDs.
- Raw and corrected data sets.
- Temperature characterization data.
- NVM read-back verification.

## 9. Measurement Contract

Before calibrating, write down:
- the quantity and unit being measured
- the expected range
- the acceptable error (absolute or relative, over what conditions)
- the operating environment (temperature, humidity, vibration, EMI)
- the reference instrument and its uncertainty

If those items cannot be stated, the calibration target is not defined yet.
An "acceptable error" that is smaller than the reference uncertainty cannot
be demonstrated; say so and propose a better reference or a wider target.

## 10. Warm-Up and Stability

- Record the warm-up time the datasheet requires and wait for it; a cold
  reading is a different sensor.
- Check whether readings still drift over time and whether noise is random or
  systematic.
- Calibrate only after stability; otherwise the coefficients encode a
  transient.
- Note the power source used during calibration; field power may differ.

## 11. Reference Hierarchy and Uncertainty

- Primary reference (calibrator, known physical state) > working standard >
  golden unit > field check. Each level has its own uncertainty.
- Record the reference ID, certificate, calibration date and uncertainty.
- Never tune against an unknown or drifting baseline.
- The combined uncertainty of the reference and the read noise bounds what
  the calibration can prove; the residual error is reported against that
  bound.

## 12. Procedure and Residual Error

1. Expose the sensor to the low reference point; record raw samples with
   timestamps and stability.
2. Expose it to the high reference point; record the same way.
3. Fit the minimal model (offset, two-point, or a justified non-linear form).
4. Validate at one or more independent points not used in the fit.
5. Record residual error at every point: fit residual and validation
   residual separately.
6. Reject the calibration when the residual exceeds the tolerance; do not
   ship a fit with a hidden outlier.
7. Store only after acceptance.

## 13. Coefficient Lifecycle

- The stored record contains: schema version, model type, coefficients,
  reference ID, ambient conditions, date/operator, CRC and validity flag.
- Coefficients are versioned with the firmware that knows how to read them;
  a migration path exists for every schema change.
- On boot: read, check CRC and version, range-check coefficients, then apply.
  Invalid coefficients fall back to factory or a safe default and raise a
  diagnostic.
- Never write on every sample; write only on calibration events, with wear
  leveling where the medium is limited.
- Keep the factory baseline separate from field overlays; a field calibration
  is a delta or an audited replacement.

## 14. Drift Tracking and Revalidation Triggers

- Periodically compare against a reference or a redundant channel.
- Track the trend and set a recalibration threshold with a rationale.
- Revalidate after any firmware, sensor, supply or mechanical change.
- Log drift events for fleet analysis; do not auto-correct without evidence and
  review.
- A calibration is evidence for one unit, one reference and one date.

## 15. Calibration Evidence Vocabulary

- declared: datasheet accuracy, typical temperature coefficient.
- measured: raw and corrected samples, residual per point.
- derived: uncertainty combination and residual calculation shown.
- assumed: an unverified reference or environment.
- unknown: no reference available; the calibration is not claimed.
A calibration record without its reference and residual is a number, not
evidence.
