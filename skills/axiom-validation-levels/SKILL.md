---
name: axiom-validation-levels
title: Validation Levels and Evidence Framework
description: >
  Distinguishes source-level, build, static analysis, host-based, simulation,
  HIL and physical board acceptance validation; defines prerequisites,
  equipment, procedure, expected results, failure conditions, measurements,
  evidence format and limitations for each. Never reports compile success as
  hardware proof. Use when validation levels tasks arise in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu]

axiom:
  dotted_name: axiom.platform.validation.levels
  domain: platform
  subdomain: validation
  category: verification
  maturity: experimental
  owner: axiom-embedded
  tags: [validation, verification, hil, simulation, testing]

  related_skills: [validation, simulation, test-automation, integration-test, axiom-mil-sil-hil-testing]
  checklists: [checklists/review.yaml]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [validation plan, evidence package, acceptance report]
  mcp_tools: [run_skill, validate_skill]

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [repository path, target files, objective, constraints]
  outputs: [run report, run manifest]
  required_tools: [validate_skill]
  optional_tools: [run_skill]
---
# Axiom Validation Levels and Evidence Framework

## Purpose
Distinguishes validation levels from source edits through physical board acceptance, and defines the
prerequisites, equipment, procedure, expected results, failure conditions, measurements, evidence format,
and limitations for each. Compile success is never reported as hardware proof. This skill is original
AxiomEmbedded content.

Scope: validation (platform). Maturity: experimental.

## When to Use
- The project needs a validation plan, evidence structure, or acceptance criteria across levels.
- Inputs listed below are available.

## When Not to Use
- As a substitute for qualified safety/security certification review.
- When the required inputs are absent (record the gap instead of inventing data).

## Required Inputs
- Repository path and target file list.
- User objective and constraints.
- Requirements and acceptance criteria with traceability IDs.

## Optional Inputs
- Existing test plans, simulation models, HIL setups, prior evidence packages.

## Prerequisites
- `axiom doctor --skip-tests` green; relevant base skills loaded (`validation`, `simulation`, `test-automation`, `integration-test`, `axiom-mil-sil-hil-testing`).

## Execution Workflow
1. Normalize the request into objective, scope, and constraints.
2. Inspect repo context and existing validation artifacts.
3. Select validation levels per requirement criticality.
4. Generate or modify artifacts (dry-run first).
5. Validate structurally and semantically (scripts/ + checklists/).
6. Run applicable checks; record results.
7. Produce traceability and review evidence.
8. Summarize assumptions, risks, next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Prefer explicit configuration over invented defaults; flag every assumption.
- Safety/security-relevant outputs require human review (review_required: true).

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Validation levels

### 1. Source-level validation
- **Prerequisites**: requirements IDs, coding standard, review checklist.
- **Equipment**: none (editor/review).
- **Procedure**: review diff against requirements; check naming, contracts, traceability.
- **Expected result**: all review comments resolved or deferred with rationale.
- **Failure conditions**: missing traceability, undocumented assumptions, scope creep.
- **Measurement**: review coverage, number of findings by severity.
- **Evidence format**: review record with diff hash, reviewer, date, findings.
- **Limitations**: cannot prove runtime behavior or hardware interaction.

### 2. Build validation
- **Prerequisites**: toolchain, build scripts, dependency lock.
- **Equipment**: build host.
- **Procedure**: clean configure + compile + link for all targets/configs.
- **Expected result**: zero errors; warnings within agreed budget.
- **Failure conditions**: compile/link errors, missing symbols, config drift.
- **Measurement**: build time, warning count, binary size.
- **Evidence format**: build log, artifact hashes, config snapshot.
- **Limitations**: compile success is not functional or hardware proof.

### 3. Static analysis
- **Prerequisites**: static analyzer config, rule set (MISRA/CERT), baseline.
- **Equipment**: analysis host/CI.
- **Procedure**: run analyzer; triage findings; document deviations.
- **Expected result**: zero mandatory/required violations or approved deviations.
- **Failure conditions**: new high-severity findings, suppressed rules without rationale.
- **Measurement**: finding counts by severity/rule, suppression count.
- **Evidence format**: analyzer report, triage log, deviation records.
- **Limitations**: heuristic; cannot detect all runtime faults or timing issues.

### 4. Host-based testing
- **Prerequisites**: unit/integration test framework, mocks/stubs for hardware.
- **Equipment**: host machine.
- **Procedure**: run tests on host with emulated hardware boundaries.
- **Expected result**: all tests pass; coverage meets target.
- **Failure conditions**: failures, flaky tests, coverage shortfalls.
- **Measurement**: pass/fail counts, coverage percentages, execution time.
- **Evidence format**: test report, coverage report, seed/config.
- **Limitations**: host timing and hardware behavior differ from target.

### 5. Simulation
- **Prerequisites**: plant/model, simulation environment, interfaces.
- **Equipment**: simulator host, models.
- **Procedure**: run MIL/SIL scenarios including faults and boundaries.
- **Expected result**: requirements met within tolerances; no unhandled faults.
- **Failure conditions**: requirement violations, model divergence, crashes.
- **Measurement**: KPIs, error metrics, scenario coverage.
- **Evidence format**: simulation report, scenario list, model version.
- **Limitations**: model fidelity limits; not a substitute for hardware.

### 6. Hardware-in-the-loop (HIL)
- **Prerequisites**: HIL rig, I/O mapping, plant model, test scripts.
- **Equipment**: HIL bench, real ECU/target, measurement devices.
- **Procedure**: execute automated tests with real hardware in closed loop.
- **Expected result**: all scenarios pass within tolerances and timing.
- **Failure conditions**: timing violations, I/O mismatches, safety trips.
- **Measurement**: latency, jitter, error rates, resource usage.
- **Evidence format**: HIL log, trace captures, pass/fail summary.
- **Limitations**: rig approximates real environment; calibration drift possible.

### 7. Physical board acceptance
- **Prerequisites**: acceptance plan, calibrated equipment, environmental conditions.
- **Equipment**: board under test, probes, power supply, environmental chamber (as needed).
- **Procedure**: execute acceptance tests on the physical board in target conditions.
- **Expected result**: all acceptance criteria met; no critical defects.
- **Failure conditions**: any acceptance criterion failure or safety issue.
- **Measurement**: electrical parameters, timing, environmental margins.
- **Evidence format**: signed acceptance report, raw measurements, photos/captures.
- **Limitations**: costly and late; findings may require redesign.

## Cross-level rules
- Never report build success as hardware proof.
- Hardware acceptance is separate from software results: a software PASS at any simulated or HIL level does not close a physical acceptance criterion.
- Each level's evidence must cite requirement IDs and level.
- Failures at a lower level block higher-level claims.
- Record environment, versions, and configuration for reproducibility.
- Keep acceptance criteria measurable and unambiguous.

## Claim-to-backend selection

Choose the backend per claim, not per project. A level is admissible only when it exercises every mechanism the claim depends on.

| Claim (what must be shown) | Minimum faithful level | Why | Not proven even then |
|---|---|---|---|
| The source implements the design and follows coding rules | Source-level validation + static analysis | Reading and rules act on the source | Runtime behavior |
| The unit logic handles inputs, boundaries and errors | Host-based testing | Deterministic logic with faked hardware boundaries | Target timing, real peripherals |
| The protocol or state machine behaves under modeled peripherals | Simulation (SIL) | The model supplies deterministic stimuli and observability | Electrical behavior, model omissions |
| The software runs on the real target with the real toolchain and plant interaction | HIL | Real execution, real timing under the rig, modeled plant | Field conditions, power, EMC, RF |
| The hardware meets its electrical, power, timing and environmental requirements | Physical board acceptance with calibrated instruments | Only measurement on the physical board can show these | Production variation across units |
| Every unit of a build behaves like the accepted sample | Physical acceptance plus production test coverage | Acceptance of one board is not a production capability | Field reliability |

### Cheapest faithful level
- Start at the lowest level that can observe the claim, and check the model inventory first: if a needed peripheral, mechanism or fault is MISSING or UNVERIFIED, that level is not faithful for this claim.
- Escalate one level at a time; record why the cheaper level was rejected (missing model, no observability, wrong timing domain).
- Do not escalate "for safety": if a low level is faithful, run it there and keep the higher level for claims it alone can show.
- Do not stay low "because it is cheap": a cheaper level that cannot exercise the mechanism produces an optimistic verdict, not evidence.

### Escalation rules
Escalate when any of the following holds:
- The claim depends on a mechanism the current model does not represent.
- A lower-level result disagrees with a higher-level result; the higher level wins for its own claims and the gap is analyzed, not averaged.
- The requirement is safety- or security-critical and the lower level cannot inject the relevant fault.
- The model, simulator, toolchain or bench configuration changed; the affected verdicts are re-baselined.
- The environment (voltage, temperature, load, timing) is part of the requirement.

### Record the model version and its omissions
Every level result carries: backend name and version, model revision, firmware image hash, toolchain, configuration, environmental conditions, and an explicit omissions list (what the model or test does not represent). The omissions list is part of the verdict, not an appendix: a PASS report without it overstates what was shown.

## Deliverables
- Validation plan mapping requirements to levels.
- Evidence package per level with measurements and limitations.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-validation-levels`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Missing inputs invented instead of flagged -> require explicit inputs.
- Unreviewed safety/security output merged -> block at review gate.
- Reporting compile success as hardware proof -> explicitly forbidden.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.

## Advanced V&V patterns (P1)

### Co-simulation for SIL `[MEDIUM]`
Use Verilator/SystemC/FPGA co-simulation as the simulation level for hardware-
adjacent logic; promote sampled cases to HIL. Record simulator and model
versions in the evidence package.

### RESD sensor replay `[MEDIUM]`
Deterministic replay of recorded sensor streams at the simulation/HIL
boundary; preserve timestamps and sampling cadence; document fidelity limits.

### Cloud emulation for hardware-free CI `[MEDIUM]`
Wokwi/esp-emu/QEMU for early acceptance smoke; promotion to physical board
remains mandatory for release claims.

### Panic/core-dump decoding `[HIGH]`
Automated backtrace decode on failure at any level; attach decoded trace to
the evidence package.

## Impact tiers (cross-level rules)

- Never report build success as hardware proof. `[CRITICAL]`
- Each level's evidence must cite requirement IDs and level. `[HIGH]`
- Failures at a lower level block higher-level claims. `[CRITICAL]`
- Record environment, versions, and configuration for reproducibility. `[HIGH]`
- Keep acceptance criteria measurable and unambiguous. `[MEDIUM]`

## Standards rule map (copyright-safe: IDs + clauses only)

| Rule ID | Standard clause | Intent (paraphrased) |
|---|---|---|
| VL-R1 | ISO 26262-6 S9 | Software unit verification methods |
| VL-R2 | ISO 26262-4 S7-S9 | System integration and testing |
| VL-R3 | ISO/IEC/IEEE 29119 | Test planning and reporting processes |


## Deviation management

Any deviation from a rule or standard must be recorded with: Rule ID, reason,
file/location, approver, and date. Deviations are tracked as first-class
artifacts, not comments. (Straion pattern.)


## Builder + reviewer

This skill follows the builder + reviewer pattern: the builder produces the
artifact, the reviewer independently verifies it before acceptance. No
artifact is accepted without reviewer sign-off.


## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code. AI must not modify without human approval.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.


## References
- Authoritative standard identifiers listed in catalog; landing URLs only, no normative text.
- Cross-references: `validation`, `simulation`, `test-automation`, `integration-test`, `axiom-mil-sil-hil-testing`.
- `references/vv-patterns.md`
