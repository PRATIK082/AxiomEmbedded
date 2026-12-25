---
name: test-automation
description: >
  Host+target CI stages, farm discipline, flaky quarantine, feedback budgets.
  Use when building embedded CI pipelines or HIL farms.
version: 1.3.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.test-automation
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy, vv, automation]

  related_skills: [axiom-embedded-cicd, axiom-test-automation, axiom-validation-orchestrator]
  checklists: [checklists/test-automation-checklist.md]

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

# Test-Automation skill

Automated testing infrastructure for embedded targets: CI pipelines, on-target
execution farms, mocking seams, flaky-test discipline, and the metrics that
prove the automation is load-bearing rather than decorative.

## 1. Purpose and scope

**Purpose.** Every commit is tested the same way, on representative targets,
with results that block merges -- fast enough that engineers run the suite
instead of routing around it.

**In scope.** CI pipeline design (host + target stages), hardware-in-the-loop
farms (flashing, reset, console capture), test doubles (HAL mocks, simulator
backends per `simulation`), test selection and parallelization, flaky-test
quarantine policy, and quality metrics (pass rate, duration, coverage trends).

**Non-goals.** Test-case design per level (see `unit-test`,
`integration-test`, `system-test`). This skill owns the machinery; level
skills own the content.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO/IEC/IEEE 29119-2 Test processes | 2021 | Test planning, monitoring/control, completion criteria | `https://www.iso.org/standard/72540.html` |
| 2 | ISTQB Test Automation | Current syllabus (CT-TAE) | Architecture patterns, pilot-to-scale rollout | `https://www.istqb.org/certifications/test-automation-engineer` |

## 3. Pipeline rules

1. **Two stages minimum.** `[HIGH]` Host stage (unit tests, static analysis,
   coverage) runs per commit in minutes; target stage (on-hardware or
   cycle-accurate simulation) runs per merge-request with console logs
   archived. Target results block merging -- advisory-only hardware tests
   decay into noise.
2. **Farm discipline.** `[HIGH]` Each farm board is a managed resource:
   exclusive allocation per job, power-cycle between runs, serial console
   captured to the job log, unhealthy boards auto-quarantined with alerts.
   Shared boards without allocation produce cross-talk failures that erode
   trust.
3. **Hermetic and reproducible.** `[CRITICAL]` Test jobs pin containers,
   toolchains, and fixtures; rerunning a job reproduces its result except for
   quarantined flaky tests (which are tracked, not silently retried).
4. **Fast feedback budget.** `[MEDIUM]` Host stage under 10 minutes default;
   target stage under 60 minutes default. Suites exceeding budget are split,
   parallelized, or selected by change impact (see `change-impact`) -- never
   left slow, since slow suites get skipped.

## 4. Flaky-test policy (blocking)

A test failing intermittently without a code change is quarantined within 24h
with an owner and a root-cause issue (timing assumption, shared state, farm
health). Quarantined tests run informationally; unquarantined flakes fail the
pipeline's credibility gate. Retry-without-diagnosis is forbidden -- it
converts signal into superstition.

## 5. Advanced V&V patterns (P1)

### 5.1 Sanitizer gates `[HIGH]`
ASan/UBSan/LSan in the host stage; SARIF reports archived. Findings block
merge.

### 5.2 Cloud emulation for hardware-free CI `[MEDIUM]`
Wokwi/esp-emu/QEMU for host-stage smoke when benches unavailable; promotion
to physical rig remains mandatory for release.

### 5.3 Flash caching `[MEDIUM]`
Hash-based skip-reflash when the attested image is present; invalidate on
hash mismatch or policy change.

### 5.4 Panic/core-dump decoding `[HIGH]`
Automated backtrace decode on failure; attach decoded trace to the job log
and defect.

### 5.5 Labgrid architecture `[MEDIUM]`
Coordinator/exporter/RemotePlace for shared rigs; managed resources with
udev binding; Strategy pattern for boot states.

### 5.6 RF remote execution `[MEDIUM]`
pabot parallel runs, Rebot merge, remote servers for distributed benches.
Required when suites exceed the feedback budget.

### 5.7 Firmware provisioning in CI `[HIGH]`
Automated flash of attested firmware before target stage; hash gated in
pre-check.

### 5.8 Multi-DUT testing `[HIGH]`
Per-device parameterization in the same suite; required for multi-node
scenarios.

## 6. Evidence taxonomy (blocking)

Every check ends in exactly one of four verdicts. They are never merged,
coerced or inferred from each other:

| Verdict | Meaning | Required evidence |
|---|---|---|
| PASS | The check executed and its assertion held. | Result artifact plus the identity of the firmware, model and toolchain that produced it. |
| FAIL | The check executed and its assertion did not hold. | Failure log, shortest reproduction, decoded trace where available. |
| NOT_RUN | The check was selected but never executed. | Reason: blocked, skipped by selection, no bench, timeout before start. |
| INCOMPLETE | Execution started but did not finish, or the result cannot be attributed. | Partial log, last checkpoint, suspected cause. |

Rules:

1. **No PASS without an executed assertion.** `[CRITICAL]` A build, a flash, an
   upload, a green job with zero tests, or a "test passed" summary without a
   result artifact is at best NOT_RUN for the behavior claim.
2. **A skip is incomplete coverage, never PASS.** `[CRITICAL]` A skipped case,
   a quarantined test or a platform-excluded test does not count toward
   coverage of the requirement.
3. **Unknown is a verdict, not a pass.** `[HIGH]` If the evidence cannot be
   found, the verdict is NOT_RUN -- or INCOMPLETE if a run may have happened.
   Never default to PASS.
4. **Stage ordering: host < simulation < build < target < system.**
   `[CRITICAL]` Stages differ in cost and scope; a passing earlier stage never
   proves a later one. Report each stage separately and never average them
   into one score.

## 7. Test metadata and machine-readable results

Each automated case carries metadata that lets the runner select, bound and
place it:

| Field | Purpose | Failure mode if missing |
|---|---|---|
| Tags | Selection by area, driver, level | Whole suite runs for a one-line change |
| Timeout | Per-case bound | A hung test blocks the farm |
| Platform allow-list | Where the case may run | Case runs on a board that cannot support it and fails for the wrong reason |
| Integration platform list | Where the case runs in the integration stage | Integration coverage silently absent |
| Required fixture | Bench capability needed | Case scheduled on a rig without the wiring |
| Ordering/dependencies | Setup prerequisites | Cross-test interference and flakes |

Machine-readable artifacts are the only accepted result form:

- A JSON summary of the whole run: per-case verdict, duration, platform,
  firmware hash, seed.
- Per-suite XML with case-level status. The summarizer must:
  - require a real executed count greater than zero;
  - map SKIP to INCOMPLETE, not PASS;
  - map missing or errored cases to NOT_RUN or INCOMPLETE;
  - print FAIL cases with a log excerpt.
- A human-readable transcript is a convenience, not evidence. Archive full
  logs as artifacts and keep only the summary in the run report under
  `.axiom/runs/`.

## 8. Host-simulation CI checklist

- [ ] The host-simulation build is part of pull-request checks, not nightly
      only.
- [ ] At least one smoke target boots and prints its expected startup marker.
- [ ] Crash signatures (assert, panic, segfault, stack overflow) are scanned in
      the log and fail the job when found.
- [ ] Logs and result artifacts are archived together with the image hash.
- [ ] Debugger and memory-checker tooling runs in a separate nightly job, not
      in the fast stage.
- [ ] No test-count drop without a recorded reason.

## 9. Pinned CI evidence recipe

For any job whose result becomes evidence:

1. Pin the job image by digest, the toolchain by version, and every model or
   fixture file by hash or revision.
2. Record the source revision, firmware ELF SHA-256, model versions and test
   script hashes in the run manifest.
3. Run targeted checks first, then the wider regression, with a job timeout.
4. Capture the process exit code and the machine-readable result; a zero exit
   code without results is NOT_RUN.
5. Archive result files, hashes, selected console/trace excerpts and the exact
   command line.
6. Separate the simulation gate from the hardware gate in the report; never
   let one stand in for the other.
7. For a model deviation, file a targeted model bug and temporarily rely on
   host or HIL evidence -- never modify production firmware to hide the
   mismatch.

## 10. Release gates (blocking)

1. Host + target stages green on the merge commit; logs archived.
2. Zero unquarantined flakes; quarantine list reviewed weekly with burn-down.
3. Coverage and duration trends published; regressions investigated.
4. Every reported verdict uses the S6 taxonomy; no skip counted as PASS.

## 11. Standards rule map (copyright-safe: IDs + clauses only)

| Rule ID | Standard clause | Intent (paraphrased) |
|---|---|---|
| TA-R1 | ISO/IEC/IEEE 29119-2 | Test process and completion criteria |
| TA-R2 | ISTQB CT-TAE | Automation architecture and rollout |

## 12. Verification of this skill (Phase 4 gate)

- Standards cited with number + version + clause + URL (S2).
- No merged change without target-stage results or a recorded waiver.
- Result artifacts are machine-readable and archived; no verdict without one.

## Workflow

1. Inventory the existing suites, benches and tools; reuse before introducing.
2. Define the stages and the claim each stage can support (S6 ordering).
3. Add per-case metadata (S7) and wire the machine-readable result path.
4. Establish the farm and flashing discipline (S3), then the pinned evidence
   recipe (S9).
5. Add the host-simulation job and the target stage; enforce the flaky policy
   (S4).
6. Publish results and trends; archive artifacts under `.axiom/runs/`.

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
