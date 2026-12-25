---
name: coverage
description: >
  Structural coverage metrics per level, MC/DC practice, and exclusion
  discipline. Use when measuring or arguing test completeness.
version: 1.2.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.coverage
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-test-automation]
  checklists: [checklists/coverage-checklist.md]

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
# Coverage skill

Structural coverage measurement and closure across the V-model: what to measure
at each level, how to justify the uncovered, and the per-integrity targets that
gate releases.

## 1. Purpose and scope

**Purpose.** Quantify which code and requirements have actually been exercised,
and drive the uncovered remainder to tested-or-justified with zero silence.

**In scope.** Coverage types (statement, branch/decision, MC/DC, call, requirement
coverage), tooling (gcov/llvm-cov and target-capable equivalents), exclusion
discipline, MC/DC practice (masks, code patterns that defeat independence), and
coverage reporting as evidence.

**Non-goals.** Test design itself (see `unit-test`, `integration-test`,
`system-test`). This skill measures and closes; those skills execute.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO 26262-6 | 2018 | S9/Table 9 coverage criteria per ASIL; highly recommended MC/DC at ASIL D | `https://www.iso.org/standard/68389.html` |
| 2 | DO-178C + CAST position papers | 2011; FAA CAST-10 on MC/DC | MC/DC objective for DAL A/B, analysis of masked evaluations | `https://www.rtca.org/products/software-considerations-in-airborne-systems-and-equipment-certification-do-178/` |
| 3 | LLVM source-based code coverage | Current | Instrumentation methodology for C/C++ (gcov-compatible reporting) | `https://clang.llvm.org/docs/SourceBasedCodeCoverage.html` |

## 3. What to measure where

| Level | Primary metric | Supporting metric |
|-------|---------------|-------------------|
| Unit (`unit-test`) | Statement + branch 100% (S4 there) | MC/DC where required; function/call coverage |
| Integration | Interface coverage: every interface exercised incl. error paths | Requirement coverage of integration requirements |
| System (`system-test`) | Requirement coverage 100% | Code coverage informational (finds dead code, never a pass criterion) |

## 4. MC/DC practice

1. **Design for independence.** Short-circuit-heavy conditions with coupled
   inputs defeat MC/DC; refactor conditions so each input demonstrably and
   independently affects the outcome, or document the masking analysis.
2. **Masked evaluations need analysis.** Where short-circuiting masks inputs
   (per CAST guidance), show the masked cases cannot affect safety behavior or
   add tests that expose them.
3. **Generated-code caution.** Autocode and inlined defensive checks inflate
   condition counts; coverage is measured on the verified artifact (object
   code coverage where the integrity plan requires it, per DO-178C S6.4.4.3 /
   26262-6 Table 9 note).

## 5. Exclusion discipline (blocking)

Every excluded line/branch carries: location, category (defensive-unreachable
proven by analysis, hardware-dependent verified at integration, generated-code
artifact), reviewer, and date. Blanket directory exclusions and
"legacy, ignore" exclusions are defects. Exclusions expire at 12 months unless
re-reviewed.

## 6. Assertions before percentages

Coverage counts executed lines, not verified behavior. A line executed by a
test with no assertion is covered only in the weakest sense -- it inflates the
number without reducing risk.

- `[CRITICAL]` Pair every covered block with at least one assertion that can
  fail; prefer tests that would fail if the block's logic were wrong.
- `[HIGH]` Use mutation score (or a reviewed equivalent) as the quality
  counterweight where the integrity level justifies it: surviving mutants
  expose assertions that cover without checking.
- `[HIGH]` Treat a coverage increase without a new assertion as a review
  question, not an improvement.
- `[HIGH]` Report coverage together with pass/fail: high coverage of a failing
  suite is not progress.

## 7. Coverage kinds are not interchangeable

| Kind | Measures | Never proves |
|---|---|---|
| Code coverage (statement/branch/MC-DC) | Which code was executed by tests | That requirements were exercised |
| Requirement coverage | Which requirements were exercised by tests | That all code paths were executed |
| Model/simulation coverage | Which model behaviors exist and were exercised | That the firmware test covered the same path |

Keep the kinds in separate columns with separate targets. Never add them,
convert one into another, or cite a model capability as code coverage: a
peripheral modeled and exercised in simulation does not cover the driver line
unless the firmware actually executed it, and a code-covered branch does not
prove the requirement behind it.

## 8. Host-only evidence does not transfer

Sanitizer and instrumentation results from a host build describe the host
build: different ABI, memory layout, optimizer, C library and threading model.
Cross-compiled firmware cannot inherit them.

- `[CRITICAL]` Re-run sanitizers on the target build where the toolchain
  supports it; otherwise state explicitly that target sanitizer evidence is
  absent and why.
- `[HIGH]` Host ASan/UBSan/LSan findings are still defects to fix, but they do
  not mark target memory claims verified.
- `[HIGH]` Coverage instrumented on host is host coverage; target coverage
  needs target-capable instrumentation or a justified analysis mapping.
- `[MEDIUM]` Record tool, version, flags and target with every coverage and
  sanitizer report.

## 9. Exit gates (blocking)

1. Per-level targets met (S3) with tool-generated reports archived.
2. Zero unjustified gaps; exclusions conform to S5.
3. MC/DC at required levels with masking analysis where applicable.
4. Coverage deltas on every PR: no merge reduces coverage without a linked
   justification.
5. Coverage kinds reported separately (S7); no conversion or addition.
6. Host-only sanitizer or coverage results never cited for target claims (S8).

## 10. Verification of this skill (Phase 4 gate)

- Reports are tool artifacts with versions recorded, not hand-written tables.
- Exclusion registry audited for S5 conformance.
- Every reported percentage is paired with an assertion-quality argument (S6).
- Target claims cite target instrumentation, not host results (S8).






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

