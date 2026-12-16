---
name: unit-test
description: >
  Host/target unit testing with mocks, coverage per integrity level, and done
  criteria. Use when writing module tests or setting coverage targets.
version: 1.3.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.unit-test
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy, vv, unit]

  related_skills: [axiom-test-automation, axiom-validation-orchestrator]
  checklists: [checklists/unit-test-checklist.md]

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

# Unit-Test skill

Isolated verification of software units (functions, classes, modules) with
doubles for hardware and dependencies -- the lowest V-model verification level,
executed on host with coverage measured against the integrity target.

## 1. Purpose and scope

**Purpose.** Prove each unit satisfies its SwSR with repeatable host-executed
tests that run in milliseconds and gate every commit.

**In scope.** Test frameworks (Unity/Ceedling, CppUTest, GoogleTest, Rust
`cargo test`), doubles (stubs, fakes, mocks), host-vs-target strategy, coverage
measurement (statement/branch/MC-DC), and test-review discipline.

**Non-goals.** Integration of units (see `integration-test`), hardware
interaction (see `system-test`, `hardware-bringup`).

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO 26262-6 Software level | 2018 | S9 software unit verification, Table 7 methods per ASIL | `https://www.iso.org/standard/68389.html` |
| 2 | DO-178C | 2011 | S6.4 low-level testing, Annex A verification objectives | `https://www.rtca.org/products/software-considerations-in-airborne-systems-and-equipment-certification-do-178/` |
| 3 | ISTQB Certified Tester | CTFL v4.0 (2023) | Unit/component testing principles, coverage types | `https://www.istqb.org/certifications/certified-tester-foundation-level/` |

## 3. Test design rules

1. **One behavior per case.** `[HIGH]` Test name states input, action, expected
   outcome; a failing test identifies the broken behavior without debugging.
2. **Boundaries and faults first.** `[CRITICAL]` Equivalence partitions,
   boundary values, and every error path (null handles, timeouts, CRC failures,
   queue-full) before happy-path variations. Untested error paths are the top
   unit-test defect class.
3. **Doubles with contracts.** `[HIGH]` Each stub/fake documents what real
   behavior it reproduces and what it simplifies; a double that silently
   diverges from hardware behavior invalidates the test -- review doubles like
   code.
4. **Deterministic.** `[CRITICAL]` No sleeps-as-synchronization, no unseeded
   randomness, no order dependence. Same seed, same result, every run, every
   machine.
5. **Host-first, target-confirmed.** `[MEDIUM]` Units run on host CI for speed;
   coverage and timing-sensitive units re-run on target (or instruction-set
   simulator) to confirm compiler/architecture behavior.

## 4. Coverage targets (blocking, per integrity level per `configs/skill-update.yaml`)

| Level | Statement | Branch | MC/DC |
|-------|-----------|--------|-------|
| QM / ASIL A / SIL 1 / DAL D | 100% of new/changed code | 100% | -- |
| ASIL B / SIL 2 / DAL C | 100% | 100% | Recommended for safety-critical units |
| ASIL C-D / SIL 3-4 / DAL A-B | 100% | 100% | Required |

Uncovered lines need either a test or a documented justification (defensive
code proven unreachable by analysis, reviewed) -- never silence.

## 5. Definition of done (blocking)

1. All new/changed units have tests naming the SwSR they verify.
2. Suite green on host CI and target-confirmation where required.
3. Coverage targets met per S4 with the report archived as evidence.
4. Doubles reviewed; no time-dependent or order-dependent cases.
5. Failures link to defects; no test disabled without a tracked waiver.

## 6. Advanced V&V patterns (P1)

### 6.1 Sanitizer gates `[HIGH]`
Run ASan/UBSan/LSan on the host unit suite in CI; treat any finding as a
build failure. Emit SARIF for triage. Required for all C/C++ units; optional
for Rust (Miri for unsafe).

### 6.2 Fuzzing lifecycle `[HIGH]`
Coverage-guided fuzzer (libFuzzer/AFL++) harness per parser/state-machine
unit. Maintain a seed corpus in-repo; triage crashes into minimal reproducers
and regression tests. Run nightly or on PRs touching parsers.

### 6.3 Property-based testing `[HIGH]`
Use property tests (Hypothesis/QuickCheck style) for arithmetic, codecs, and
protocol parsers. Define invariants (round-trip, idempotence, monotonicity)
rather than example cases; shrink failures to minimal counterexamples.

### 6.4 Mutation testing `[MEDIUM]`
Run mutation testing (mutmut/pitest/cargo-mutants) on safety-critical units;
surviving mutants require either a new test or a documented justification.
Gate on mutation score per integrity level.

### 6.5 Death tests `[MEDIUM]`
For error-handling paths, assert that the unit aborts/fails safely under
invalid input (GoogleTest death-test pattern). Required where defensive checks
are the safety mechanism.

## 7. Standards rule map (copyright-safe: IDs + clauses only)

| Rule ID | Standard clause | Intent (paraphrased) |
|---|---|---|
| UT-R1 | ISO 26262-6 S9, Table 7 | Unit verification methods per ASIL |
| UT-R2 | DO-178C S6.4, Annex A | Low-level test objectives |
| UT-R3 | ISTQB CTFL v4.0 | Component test principles |

## 8. Verification of this skill (Phase 4 gate)

- Coverage claims reference measured reports, not estimates.
- Disabled tests without waivers fail the gate.
- Sanitizer/fuzz/property/mutation evidence archived where applicable.

## 9. Test-first discipline (blocking for behavior changes)

For behavior-changing code, write the test before the implementation:

1. **Red, for the right reason.** `[CRITICAL]` Write one test for the changed
   contract and run it. Confirm it fails on the intended assertion -- not on a
   compile error, a missing fixture, or an unrelated setup failure. A test that
   fails for the wrong reason proves nothing about the behavior.
2. **Minimum green.** `[HIGH]` Implement the smallest change that makes the
   test pass. Production code written without a failing test behind it is
   unreviewed behavior; keep it out of the change.
3. **Refactor green.** `[HIGH]` Restructure with the suite passing at every
   step. Refactoring never changes observable behavior and never lands while a
   test is failing.
4. **No assertion weakening.** `[CRITICAL]` If the test is hard to pass, the
   disagreement is between the specification and the code -- resolve it by
   fixing one of them, never by loosening the assertion, deleting the case, or
   retrying until green.
5. **One behavior per cycle.** `[MEDIUM]` Do not batch several red tests and
   then one implementation; each cycle leaves a traceable link from
   requirement to test to change.

For documentation, configuration, migration, or verification-only work, use
the stated validation instead -- and record which check closed the change.

## 10. Independent oracle

Expected values come from the specification, requirement, data sheet, or a
reviewed test-vector set -- never from running the implementation and freezing
its output. A test whose expectation was generated by the code under test can
detect change, not correctness.

- Store golden vectors outside the implementation (separate data files or
  fixtures) and review them like code.
- A characterization test (records current behavior) is labelled as such and
  cannot close a requirement; it only protects behavior during refactoring.
- Parameterize vectors independently from the implementation so a wrong
  constant in the code cannot silently rewrite its own expected value.
- When the specification is ambiguous, record the ambiguity and ask -- the
  current output never becomes the specification by default.

## 11. Unit evidence boundary

Unit results are host-level evidence. They close unit behavior claims only.
A green unit suite never proves target timing, interrupt behavior, peripheral
interaction, reset behavior, memory layout, or system requirements; those need
their own evidence at their own level (the test ladder in `integration-test`).

- Report every case as PASS, FAIL, NOT_RUN, or INCOMPLETE; a skipped or
  never-executed case is never counted as passing (the verdict vocabulary is
  owned by `test-automation`).
- Record the exact toolchain, host platform, build flags and revision with the
  result so a target-confirmation run is comparable.
- When a unit passes on host but fails on target, the target result wins for
  target claims; investigate the difference (undefined behavior, width,
  alignment, optimization) instead of suppressing it.

## 12. Failure modes

| Symptom | Cause | Action |
|---|---|---|
| Test mirrors the implementation (same branches, same constants) | Test written from code, not spec | Rewrite from the requirement or vector set |
| Test passes immediately | No red phase | Break the code once or assert a wrong value to prove the test can fail |
| Sleep-based synchronization | Nondeterministic timing assumption | Use deterministic scheduling hooks or injected clock |
| Mock drifted from hardware | Double never contract-checked | Contract-test the double against the real interface or replay a recorded trace |
| High coverage, no assertions | Executed lines without checks | See `coverage` -- assertions before percentages |
| Disabled test without a waiver | Gate bypass | Restore or record a tracked waiver |

## Workflow

1. Identify the unit, its SwSR and the behavior to prove.
2. Write the failing test from the specification (S9, S10).
3. Confirm the failure reason, implement the minimum, refactor green.
4. Run the host suite with sanitizers; record verdicts and coverage.
5. Re-run target-confirmation cases where timing or architecture matters.
6. Archive results and coverage under `.axiom/runs/` and update traceability.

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
- `references/vv-patterns.md` (advanced V&V pattern detail)
