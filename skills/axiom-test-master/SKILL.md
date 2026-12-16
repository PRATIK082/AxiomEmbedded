---
name: axiom-test-master
title: Test Master
description: >
  Test Master workflow for all. Use when test master tasks arise in all
  projects.
version: 1.2.1
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu]

axiom:
  dotted_name: axiom.all.test.master
  domain: all
  maturity: experimental

  related_skills: []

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
# Axiom Test Master

## Purpose
Own test execution as a bounded campaign: turn an objective and a frozen input set into a QA contract, segment it into checks with exactly one executor each, reduce raw test output to evidence levels, and hand durable evidence to the consumer. Test Master decides whether a check actually ran and what its result can support; it does not decide whether the product is safe.

## When to Use
- A test campaign must be split into executable checks across host, simulation, HIL or bench.
- Raw test output (Robot XML, ztest, twister, pytest, Unity, serial logs) must be reduced to PASS/FAIL/NOT_RUN/INCOMPLETE.
- Several executors or agents share one test matrix and need one owner per check.
- A test handoff must be reproducible by a consumer who was not present.

## When Not to Use
- As a substitute for planning the campaign or reviewing the oracle (use axiom-vnv-plan).
- As hardware acceptance evidence by itself (use axiom-validation-levels).
- When no frozen, source-complete input set exists: complete the handoff first.

## Required Inputs
- Objective with observable acceptance criteria.
- Frozen source revision plus the manifest of uncommitted/new files when applicable.
- Toolchain and configuration identity, and the existing test commands.
- Named checks, or the requirement set they are derived from.

## Optional Inputs
- Prior run IDs with input hashes (for reuse decisions).
- Bench configuration, probe allocation, simulator or model revision.
- Time/cost budget and stop conditions from the owner.

## Prerequisites
- The consumer can retrieve the inputs from the durable destination and match declared hashes.
- One executor is named per shared resource (bench, probe, serial port, simulator licence).
- run_skill dry-run reviewed; validate_skill available for the release gate.

## Execution Workflow
1. Normalize the request: objective, acceptance, non-goals, constraints, budget.
2. Freeze the inputs: revision, uncommitted manifest, toolchain, model and bench configuration; hash each artifact.
3. Write the QA contract (see below) and have the consumer acknowledge it.
4. Segment into checks: one observable assertion per check, stable CHECK-xxx IDs, one executor and one owner each.
5. Estimate bounds from the actual stages (build, flash, run, teardown), not from a universal call count.
6. Execute targeted checks first; isolate shared resources; capture raw machine-readable output and exit codes.
7. Summarize: map each raw result to an evidence level and a CI exit code; never upgrade a verdict.
8. Preserve partial progress at every checkpoint and on cancellation.
9. Hand off the durable bundle and the summary; stop on a confirmed blocker or an owner cost-stop.
10. Record assumptions, risks and next actions in the run manifest under .axiom/runs/<timestamp>/axiom-test-master/.

## QA Contract Before Segmentation
Segmentation starts only when every field is filled or explicitly marked unknown with an owner.

| Field | Required content | Reject when |
|---|---|---|
| Observable acceptance | A consumer-checkable statement per criterion (state, frame, file, measurement), not "works" | The criterion is unobservable or self-referential |
| Frozen inputs | Source revision, uncommitted/new-file manifest, toolchain, model and bench configuration, each hashed | An input can still change underneath the run |
| Source completeness | Committed revision plus every uncommitted/new source, config, dependency and licence file; no empty stubs to satisfy a list | An ELF, object or summary is offered instead of missing source |
| Deliverables | Every file the consumer receives, with role (source, config, firmware, evidence, summary) and lowercase sha256 | A deliverable has no hash or no role |
| Executors | Exactly one executor per check; shared resources (bench, probe, UART, licence) allocated to one owner | Two checks can drive the same resource concurrently |
| Bounds | Per-stage timeout, total wall clock, token/cost budget, checkpoint destination | Bounds are "as long as it takes" |
| Stop conditions | Missing source, confirmed blocker, exhausted budget, owner cancellation, safety trip | A retry would be automatic with no new evidence |
| Consumer and destination | Named downstream task, the exact artifact it consumes, and the durable location | Evidence lives only in the producer workspace |
| Verdict rule | Evidence level per check; PASS requires an executed assertion | Anything unexecuted could be reported as PASS |

## Segmentation Rules
- One check, one assertion, one executor. A check that needs two people is two checks.
- A check ID is stable across reruns; changed inputs create a new run ID, not a new verdict on the old one.
- Parallelize only disjoint outputs; shared integration files and fixtures keep one owner.
- Each segment declares what it reuses: previous result ID plus input identity, and which changes invalidate it.
- Reuse same-input evidence instead of repeating another verifier's matrix. Repeat only for changed inputs, disputed results or uncovered risk, and state the reason.
- A retry requires new evidence or a materially changed plan.

## Robot XML Summarizer Semantics
When a Robot Framework output.xml is the raw result, reduce it with fixed rules. The summary is a verdict about executed tests, never about hardware.

| Condition | Verdict | Reason |
|---|---|---|
| XML unreadable or wrong root element | FAIL | No trustworthy result exists |
| A test with missing or unknown status | FAIL | Unknown is never PASS |
| Any test FAIL | FAIL | Failures dominate |
| Zero tests | INCOMPLETE | Nothing was executed |
| Any test SKIP, no FAIL | INCOMPLETE | Skipped coverage is not pass |
| All executed tests PASS | PASS | Every test ran and passed |

- Report counts (PASS/FAIL/SKIP) and executed = total - SKIP; never only a percentage.
- CI exit codes: 0 PASS, 1 FAIL, 2 INCOMPLETE. A gate that treats 2 as success is a defect.
- Malformed XML is FAIL with the parse error, never INCOMPLETE.
- Archive the XML, the firmware hash and the model/script hashes with the summary; the summary never replaces the raw artifact.

## Tool Invocations
- run_skill with structured context; dry-run before writes.
- validate_skill gates release; it does not replace executed checks.

## Decision Rules
- Unknown or missing result is FAIL or NOT_RUN, never PASS.
- SKIP is INCOMPLETE, never PASS.
- A simulation result speaks only for the behaviors its model represents (see axiom-sil-hil-bridge).
- Physical acceptance is separate from software completion; a missing probe is a bench gap, not a PASS.
- Budget is a limit, not progress; exhaustion triggers diagnosis, not an identical retry.
- Flag assumptions; require human review for safety/security output.

## Workflow
As Execution Workflow above.

## Deliverables
- QA contract, check list with executors, raw machine-readable results, verdict summary and run manifest under .axiom/runs/.

## Acceptance Criteria
- Every check has a verdict from executed evidence or an explicit NOT_RUN/INCOMPLETE reason.
- Summary counts reconcile with the raw artifact.
- Checklist green, traceability complete, and the consumer can reproduce the run from the handoff.

## Acceptance
- Same gates, machine-checkable: hash-verified handoff, reconciled counts, no PASS without execution.

## Validation Procedure
- validate_skill plus checklist plus human gate.
- Spot-check: re-derive one verdict from the raw artifact.

## Common Failure Modes
- Missing inputs invented -> require explicit inputs.
- Green summary from a skipped suite -> INCOMPLETE, block the gate.
- Retry loop on a generic exit code 1 -> inspect the log before retrying.
- Evidence only in the producer workspace -> hand off a durable copy and verify it there.
- Verdict upgraded between levels (SIL pass sold as hardware pass) -> forbidden.

## Guardrails
- No secrets/shell/net; never claim compliance.
- Do not flash, erase or drive actuators without explicit authorization.
- Do not modify production firmware to hide a model mismatch.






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
- Standard identifiers + landing URLs only.
