---
name: system-test
description: >
  Requirement-based system testing, stress/abuse campaigns, and triage. Use when
  validating a full product against its requirements.
version: 1.3.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.system-test
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy, vv, system]

  related_skills: [axiom-hil-test-planning, axiom-test-automation, axiom-validation-orchestrator]
  checklists: [checklists/system-test-checklist.md]

  lifecycle: [discover, plan, implement, verify, evidence]
  standards: []
  artifact_types: [report, manifest]
  mcp_tools: []

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [repository path, objective, constraints]
  outputs: [run report, run manifest]
  required_tools: []
  optional_tools: []
---

# System-Test skill

End-to-end verification of the integrated system against system requirements in
a representative environment -- the top of the V-model right arm before
acceptance and validation.

## 1. Purpose and scope

**Purpose.** Prove the complete system (hardware + software + mechanics +
operators + environment) satisfies its system requirements under nominal,
stressed, and abused conditions.

**In scope.** System test planning, environment fidelity (test tracks, chambers,
fleet pilots), requirement-based test design, stress/robustness campaigns,
regression strategy, defect triage with severity tied to requirements, and the
system-test report as a release artifact.

**Non-goals.** Unit/integration verification (see `unit-test`,
`integration-test`), stakeholder acceptance in the operational context (see
`validation`).

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO 26262-4 System level | 2018 | S8 system testing, S9 verification reviews per ASIL | `https://www.iso.org/standard/68386.html` |
| 2 | ISO/IEC/IEEE 29119 Software testing | 29119-1:2022 concepts, 29119-2:2021 processes | Test planning, design, execution, and reporting processes | `https://www.iso.org/standard/81291.html` |
| 3 | ISTQB Certified Tester | CTFL v4.0 (2023) | System test objectives, entry/exit criteria, defect lifecycle | `https://www.istqb.org/certifications/certified-tester-foundation-level/` |

## 3. Test design rules

1. **Requirement-based, risk-ordered.** `[CRITICAL]` Every system requirement
   has at least one test; safety/security requirements first, then timing, then
   functional breadth. Coverage of requirements (not code) is the system-test
   metric.
2. **Environment fidelity stated.** `[HIGH]` Each campaign records how the
   environment differs from production (chamber vs field, simulated vs real load)
   and why the difference does not invalidate the result. Unstated fidelity gaps
   are review findings.
3. **Stress to the limit, then beyond.** `[HIGH]` Thermal, voltage, vibration,
   EMI, load, and longevity campaigns establish margins -- passing at nominal
   only proves the demo works.
4. **Abuse cases.** `[CRITICAL]` Wrong inputs, failed sensors, power loss,
   operator error, hostile network traffic: the system must reach a safe state
   or degrade gracefully per the safety goals (`safety` S4), never undefined
   behavior.
5. **Regression is automatic.** `[HIGH]` The system regression suite runs on
   every release candidate; manual-only regression does not scale past prototype
   and blocks release.

## 4. Defect triage

Severity derives from requirement impact: safety-requirement violation or safe-
state failure = critical (blocks release unconditionally); timing violation =
major; cosmetic = minor. No critical or major defects open at release; waivers
require integrity-level-appropriate approval with compensating measures and
expiry.

## 5. Advanced V&V patterns (P1)

### 5.1 Multi-DUT testing `[HIGH]`
Synchronized multi-DUT logic with per-device options; required for gateway,
multi-node, and redundancy system scenarios.

### 5.2 Keyword layered architecture `[MEDIUM]`
Protocol-level Python driver libraries plus domain keywords (Robot Framework
shape): thin keywords over drivers, resource files per bench, variable files
per board. Same suite runs in SIL and HIL.

### 5.3 RF remote execution `[MEDIUM]`
Parallel execution with pabot, result merge with Rebot, remote servers for
distributed benches. Required for large system suites exceeding the feedback
budget.

### 5.4 Firmware provisioning in CI `[HIGH]`
Automated flash of attested firmware before system tests; hash recorded and
gated in pre-check. No system test runs on an unattested image.

### 5.5 Flash caching `[MEDIUM]`
Hash-based skip-reflash when the attested image is already present; reduces
bench time. Cache invalidates on hash mismatch or policy change.

### 5.6 Panic/core-dump decoding `[HIGH]`
Automated backtrace decode on failure (addr2line/elf tools); attach decoded
trace to the defect. Required for any crash during system campaign.

### 5.7 RESD sensor replay `[MEDIUM]`
Deterministic replay of recorded sensor streams for reproducible system-level
fault and abuse cases.

## 6. QA contract before task segmentation

Refine each test task into a contract before splitting work; a task without a
contract cannot be executed or verified consistently. Revisit only the
contracts affected by changed requirements or inputs.

| Field | Content |
|---|---|
| Outcome | Observable behavior to deliver, and explicit non-goals. |
| Inputs | Frozen source revision, uncommitted/new-file manifest, toolchain and configuration, approved interfaces, missing prerequisites. |
| Owner/scope | Writable files, interfaces, shared resources (bench, probe, fixture, power equipment), collaborators. |
| Deliverables | Source changes, new files, dependency and licence changes, built image, hashes and evidence locations. |
| Checks | Exact commands, fixtures, assertions, and one executor per check -- no two owners run the same check. |
| Reuse | Prior result IDs with their input/configuration identity, and what invalidates them. |
| Bounds | Executable stages, per-command timeouts, checkpoint destination, at most one bounded correction attempt. |
| Stop | Missing source, confirmed blocker, exhausted time/cost budget, owner cancellation. A retry needs new evidence or a materially changed plan. |
| Verdict | PASS/FAIL/NOT_RUN/INCOMPLETE per evidence level; physical acceptance reported separately from software completion. |
| Consumer | Downstream task and the exact artifact it consumes. |

**Entry gate -- source-complete, frozen and recoverable.** `[CRITICAL]` The
consumer can extract the bundle from its durable location and match declared
hashes. An ELF, an object file or a summary cannot replace missing source, and
an empty stub never satisfies a file list or registry check.

**Execute once, review independently.** `[HIGH]` The builder runs the affected
checks and preserves machine-readable results. QA verifies the agreed claims at
the cheapest faithful evidence level with an independently defined oracle. The
reviewer consumes the same-input evidence and examines code, interfaces and
safety. Repeat a test only for changed inputs, disputed results or uncovered
risk -- and state why. Independence does not require duplicating every matrix.

**Stop the retry loop.** `[HIGH]` Preserve a done/remaining checkpoint after the
first useful stage, before long commands, and on cancellation. Inspect logs and
artifacts before deciding a retry is justified; a generic exit code is not a
diagnosis. Do not raise a time or iteration budget speculatively.

## 7. Claim audit

Write the claims down and let a machine check the boundary; a claim no
artifact can check is an opinion.

| Claim | Required machine-checkable artifact |
|---|---|
| Builds for the target | Build log with toolchain identity and artifact hash |
| Passes unit behavior | Unit result file with case-level verdicts |
| Runs under simulation | Simulation report with model version and fidelity class |
| Boots on target | Boot log with board identity, firmware hash, reset reason |
| Meets a timing requirement | Instrumented measurement (trace, logic analyzer, cycle counter) within tolerance |
| Meets a system requirement | Requirement-linked system test result in a representative environment |
| Is electrically correct | Meter/scope measurement with setup and limits -- never a photo alone |
| Is production-capable | Repeated results across units and fixtures -- one unit is not a capability |

Rules:

- `[HIGH]` Each claim names its evidence level and the artifact path under
  `.axiom/runs/`.
- `[CRITICAL]` A blocked claim states why (missing bench, missing model,
  pending physical timing) and stays blocked -- it is never downgraded to a
  caveat to obtain approval.
- `[HIGH]` The audit fails on claims whose artifact is missing, stale (firmware
  hash mismatch), or from a lower level than the claim requires.
- `[HIGH]` A review verdict is not a sign-off: completing a review can mean
  REVISE, and only the named acceptance authority accepts.

## 8. Exit gates (blocking)

1. 100% of system requirements executed with pass results; failures triaged
   per S4 with zero critical/major open.
2. Stress and abuse campaigns complete with margin results recorded.
3. Environment fidelity statement reviewed and accepted.
4. Regression suite automated and green on the release candidate.
5. System-test report signed as release evidence (`evidence` skill).
6. Every claim in the claim audit (S7) has a current artifact.

## 9. Standards rule map (copyright-safe: IDs + clauses only)

| Rule ID | Standard clause | Intent (paraphrased) |
|---|---|---|
| ST-R1 | ISO 26262-4 S8 | System testing per ASIL |
| ST-R2 | ISO/IEC/IEEE 29119-1/2 | Test planning and reporting |
| ST-R3 | ISTQB CTFL v4.0 | System test objectives and defect lifecycle |

## 10. Verification of this skill (Phase 4 gate)

- Requirement coverage measured and complete -- code coverage is not a
  substitute at this level.
- Open critical/major defects block the gate unconditionally.
- Every contract has a verdict per evidence level; no NOT_RUN reported as PASS.

## Workflow

1. Extract observable acceptance criteria from the requirements and the user.
2. Refine each task into a QA contract (S6); freeze inputs and declare bounds.
3. Design requirement-based cases, risk-ordered (S3).
4. Execute under the recorded environment; classify each verdict per level.
5. Triage defects by requirement impact (S4).
6. Run the claim audit (S7) against artifacts under `.axiom/runs/`.
7. Sign the system-test report as release evidence.

## Acceptance

All checklist gates pass; findings carry severity plus evidence plus action.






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

- `references/standard-map.md`
- `references/vv-patterns.md`
