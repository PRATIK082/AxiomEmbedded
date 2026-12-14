---
name: validation
description: >
  Needs-based validation scenarios, usability, and acceptance. Use when proving
  the right product was built for stakeholders.
version: 1.2.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.validation
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: []
  checklists: [checklists/validation-checklist.md]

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
# Validation skill

Confirmation that the right system was built: stakeholder acceptance in the
real operational context against needs and intended use -- beyond verification's
"built right" (see `system-test`).

## 1. Purpose and scope

**Purpose.** Demonstrate fitness for intended use with users, operators, and
the real environment, producing the acceptance decision with evidence.

**In scope.** Validation planning, operational scenarios and user workflows,
alpha/beta and field trials, usability and human-factors evaluation,
requirements-vs-needs gap analysis, and the validation report as a release
artifact.

**Non-goals.** Requirement-conformance testing (see `system-test`), unit-level
checks. Starts at an integrated system, ends at stakeholder acceptance.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO/IEC/IEEE 15288 | 2023 | Validation process: confirming stakeholder requirements achieved in operation | `https://www.iso.org/standard/81702.html` |
| 2 | ISO 26262-4 | 2018 | S9 vehicle integration and testing including validation at vehicle level | `https://www.iso.org/standard/68386.html` |
| 3 | IEC 62366-1 Medical usability | 2015 + AMD 2020 | Usability engineering for safety-related operator interaction (adopt pattern beyond medical) | `https://webstore.iec.ch/en/publication/6728` |

## 3. Validation rules

1. **Validate against needs, not requirements.** Scenarios derive from
   stakeholder workflows and the operational context (ODD-equivalent for the
   product); passing all system requirements is necessary but not sufficient.
2. **Real environment, real users.** Validation executes with production-
   equivalent hardware, representative operators (not the developers), and
   field conditions. Lab-only validation is a review finding.
3. **Usability is safety-relevant.** Operator error paths (wrong sequence,
   misread display, alarm fatigue) are validated scenarios wherever humans
   interact with safety functions -- IEC 62366 pattern: identify use errors,
   mitigate by design, verify mitigations.
4. **Gaps feed requirements.** Every validation finding that is "working as
   specified but wrong for the user" opens a requirements change (see
   `requirements` S5, `change-impact`), not a test waiver.
5. **Acceptance criteria pre-registered.** Pass/fail thresholds and the
   acceptance authority are recorded before the campaign -- never negotiated
   after results.

## 4. Exit gates (blocking)

1. Operational scenarios executed in a representative environment by
   representative users.
2. Acceptance criteria met as pre-registered; deviations approved by the
   acceptance authority with rationale.
3. Usability use-errors identified, mitigated, mitigations verified.
4. Needs-gaps converted to requirement changes or formally deferred with owner
   and date.
5. Validation report signed as release evidence.

## 5. Verification of this skill (Phase 4 gate)

- Acceptance criteria pre-date results (audit the timestamps).
- No lab-only validation accepted for operator-facing functions.


## 6. Operational acceptance procedure

1. **Pre-register the acceptance criteria**: criterion ID, scenario, pass threshold, environment, acceptance authority. Recorded before the campaign and versioned with the plan.
2. **Derive scenarios from stakeholder workflows** and the operational context, not from the test suite: normal use, misuse, degraded conditions, recovery, and handover between operators.
3. **Select representative participants** (real users or qualified surrogates, never the developers alone) and record their roles and prior experience.
4. **Establish environment equivalence**: production-equivalent hardware, configuration, network and field conditions; document every known difference from the field.
5. **Execute with observation and capture**: machine-readable logs plus notes on confusion, workarounds and near misses.
6. **Record one verdict per criterion** using the evidence vocabulary of `evidence`: PASS, FAIL, NOT_RUN or INCOMPLETE. A criterion that was not exercised is NOT_RUN; a partially executed campaign is INCOMPLETE.
7. **Decide**: accept, accept with an approved deviation, or reject. The acceptance authority signs; the builder does not.
8. **Convert gaps into requirement changes** or defer them formally with owner and date.

### Acceptance record fields
criterion ID, scenario ID, environment, participant sample, raw evidence reference and hash, verdict, deviation approval (rule ID, reason, approver, date), and the acceptance decision.

### Never downgrade a requirement
A release requirement is never converted into a caveat to obtain approval. If a required criterion failed or did not run, the release is blocked, or the acceptance authority approves an explicit deviation against the rule -- a "known limitation" note does not substitute for the requirement.

## 7. Validation-level boundary

Validation sits at the top of the level ladder: source review, build, static analysis, host tests, simulation (SIL), HIL, physical acceptance. Level selection per claim is owned by `axiom-validation-levels`; this skill owns the acceptance decision.

- What is attached to the signature is the physical-acceptance evidence; lower-level results are supporting attachments (boundary owned by `axiom-validation-levels`).
- Operational acceptance needs the production-equivalent environment and real users; a bench run is supporting evidence, not acceptance.
- Acceptance verdicts use the vocabulary defined in `evidence`; the validation report keeps the worst verdict visible.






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

