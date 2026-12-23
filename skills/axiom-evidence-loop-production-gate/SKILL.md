---
name: axiom-evidence-loop-production-gate
title: Evidence Loop and Production Gate
description: >
  Runs a long engineering loop that survives context loss and refuses to
  promote unproven claims: durable loop state (goal, next todo, evidence
  folders, resume token), an append-only experiment log, a physical gate
  protocol that asks one evidence-bearing question at a time, claim-audit
  tooling, and a production release gate. Use when a bring-up, debug
  campaign, calibration or release qualification spans sessions and every
  claim must map to evidence. Near-miss triggers: "pick up where we left
  off", "what did we already try", "can we ship this", "prove that it works".
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu, soc]
axiom:
  dotted_name: axiom.platform.evidence_loop_production_gate
  domain: all
  subdomain: all
  category: assessment
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/evidence-loop-record.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [verify, evidence, release]
  standards: []
  artifact_types: [loop state, experiment log, claim audit report, production gate record, evidence package]
  mcp_tools: []
  risk_level: high
  review_required: true
  safety_critical: false
  inputs: [goal statement, scope boundaries, evidence root, release candidate identity, prior loop state]
  outputs: [updated loop state, append-only experiment log, claim audit report, gate decision record, sealed evidence package]
  required_tools: []
  optional_tools: []
---
# Evidence Loop and Production Gate

## Purpose

Keep a long-running engineering effort honest across sessions and people. Three mechanisms work together: durable loop state (goal, next todo, evidence folders, resume token), an append-only experiment log, and a physical gate protocol that asks one precise question at a time and accepts only a measurement, a log, a photo, or a blocked reason. Claim-audit tooling ties them together, and the production release gate refuses to pass while a required claim is unproven.

Scope: bring-up, debug campaigns, calibration, reliability runs, release qualification. Out of scope: domain-specific test design, safety certification, and decisions owned by an external authority.

## When to Use

- A campaign spans more than one session or agent context window.
- Experiments must be reproducible and the history never rewritten.
- Physical access is scarce, so each interaction with the target must count.
- A release decision needs a claim-to-evidence map a reviewer can check.
- A prior session ended without a clean handoff and state must be recovered.
- Near-miss triggers: "pick up where we left off", "what did we already try", "can we ship this", "prove that it works".

## When Not to Use

- Single-shot questions with no durable state or evidence obligations.
- When evidence is already a certified artifact and the gate belongs to an external authority; use this only to organize supporting material.
- As a substitute for a safety case, a regulatory approval, or a security assessment.
- When nobody can answer a physical gate: record the loop as blocked instead of fabricating evidence.

## Required Inputs

- Goal statement: one observable outcome plus explicit non-goals.
- Scope boundary: targets, firmware identity (name, version, hash), bench or device identifiers, configuration under test.
- Evidence root: a writable directory for measurements, logs, photos, traces, and diffs with stable naming.
- Release candidate identity (production gate only): artifacts, versions, configuration, content hashes.
- Current loop state when resuming; otherwise reconstruct it from the log.

## Optional Inputs

- Prior experiment log, claim audit, and gate records.
- Gate policy overrides: who may answer, which evidence types count for which claim class.
- Budgets: wall-clock time, gate rounds, bench hours, cost.
- Tooling inventory: probe, meter, console, camera, analyzer, relay.

## Prerequisites

- Evidence root exists, is backed up, and will not capture secrets.
- A monotonic clock and a scheme for unique IDs (loop, experiment, evidence, gate, claim).
- A human or operator reachable for physical gates, or an explicit blocked status.
- Version control or content-addressed storage for anything the loop changes.
- Single-writer access: one session owns the loop at a time.

## Execution Workflow

1. Normalize the goal into one observable outcome plus non-goals. Reject vague goals; demand a quantity, a target, and a condition.
2. Allocate IDs: loop, evidence folders (E-0001...), experiments (X-0001...), gates (G-0001...), claims (C-01...).
3. Initialize durable state (schema below) in the evidence root and one backup location.
4. Write the resume token: last verified step, next todo, open questions, blocked-on, and a hash of the state file.
5. Pick the next experiment as the smallest action that can falsify the current hypothesis; prefer a measurement over a code change when both discriminate equally.
6. Pre-register it before executing: hypothesis, action, expected observable, evidence path, acceptance rule.
7. Execute and capture raw output into the evidence path unmodified. Annotate in a sidecar; never edit raw evidence.
8. Append exactly one experiment record with observation and verdict.
9. Update the claim ledger: promote, demote, add, or expire affected claims.
10. If the next discriminating step is physical, issue exactly one gate question and wait.
11. Classify the reply: measurement, log, or photo is attached and the loop continues; a blocked reason is recorded and an alternate todo chosen; anything else is re-asked once, then blocked.
12. Recompute the next todo from evidence, update state and resume token, and checkpoint.
13. Repeat until the goal is met, the budget is exhausted, or the loop is blocked. A blocked loop is a valid outcome; an idle loop is not.
14. Run the claim audit over the deliverable. Every claim is VERIFIED, OBSERVED, INFERRED (assumption stated), or UNVERIFIED.
15. Run the production gate checklist and record GO, NO-GO, or CONDITIONAL with named conditions and owners.
16. Archive: freeze the log, seal the evidence package with an index and hashes, and record superseded claims.

## Tool Invocations

No MCP tool is required; `axiom.mcp_tools` is empty. The procedure runs with
local tools and this skill's companion validator.

- File tools keep the evidence root append-only; gate files and the claim
  audit script are read-only over it; the audit script exits non-zero when a
  required claim is below VERIFIED.
- `python scripts/validate.py` (no arguments): self-check of this skill
  package (required sections, companion files, ASCII).
- `python scripts/validate.py <artifact>`: section and marker check for one
  loop or release record; run it before human review.
- `checklists/review.yaml`: gate list for the reviewer; each gate needs a
  recorded result.

## Durable Loop State

```yaml
loop_id: LOOP-0007
goal: "Cold-boot time under 800 ms on target T3 at 25 C"
non_goals: ["power consumption", "production flashing"]
scope:
  targets: [T3]
  firmware: {name: app, version: 2.4.1, sha256: "<64 hex>"}
  bench: BENCH-2
current_phase: measure
next_todo: "X-0013: measure cold boot with debug console disabled"
open_questions:
  - id: Q-3
    question: "Does the bootloader hand off before 300 ms?"
    blocked_on: "operator with oscilloscope"
blocked_on: null
evidence_root: evidence/LOOP-0007
counters: {next_experiment: 14, next_evidence: 31, gate_rounds_used: 5, gate_rounds_budget: 12}
resume_token:
  created_at: "2026-01-14T09:12:00Z"
  state_sha256: "<hash of this file with the token field omitted>"
  last_verified_step: 12
```

- One writer at a time; a second writer clones the loop under a new ID or waits.
- The resume hash covers the state file without the token field. A mismatch means an edit outside the protocol: stop, diff, reconcile, append a correction record.
- Keep the state one screen long. State is not evidence: anything a claim depends on must also exist as a raw artifact.

## Append-Only Experiment Log

One JSON object per line, never edited, reordered, or deleted. Corrections are new records that reference the old ID.

```json
{"id":"X-0012","ts":"2026-01-14T08:40:12Z","hypothesis":"console UART adds 120 ms","action":"disable console and measure boot","command":"make bench-boot CONSOLE=off","observation":"boot 742 ms; marker t_console=0","verdict":"supported","evidence":["E-0028","E-0029"],"next":"X-0013"}
```

- `id` is unique and monotonic; never reused, not even for a rerun.
- `ts` is UTC and states its source: device clock, host clock, or both.
- `observation` quotes raw data or points at evidence; no interpretation.
- `verdict` is supported, refuted, inconclusive, blocked, or invalid.
- An `invalid` record explains why (wrong firmware, bench fault, contamination) and is never deleted.
- Every record names the next action or the reason there is none.

## Physical Gate Protocol

One question per gate. Every question names the target, the action, the power state, and the evidence path, and is phrased as an expected observable result.

```text
GATE G-<n> (loop <id>, experiment <id>)
Target: <board/device id, serial, physical location>
Power state: <off | standby | on; supply voltage and current limit>
Action: <one physical action: connect, press, flip, flash, probe at point>
Expected observable: <what will be seen if the hypothesis holds>
Evidence path: <exact path or upload slot>
Acceptable replies:
  1. Measurement: <quantity, unit, instrument, where taken>
  2. Log: <file path and which lines>
  3. Photo: <path, and what must be visible>
  4. BLOCKED: <reason and what is needed>
```

- One action per gate. Two actions mean two gates.
- State power state and limits before asking for an action; never ask for wiring changes blind.
- The observable is specific and falsifiable: "LED D2 is on", "current is 42 mA +/- 2 mA", "marker t_boot appears before 300 ms". Not "check if it works".
- Never accept "it works" or a verbal summary. Ask for the measurement, log, or photo.
- Attach the reply verbatim at the evidence path; annotate in the gate file.
- A contradicting reply is a refutation, not a reason to re-ask the same gate.
- A gate may not ask for an action outside the approved bench envelope. If it would, mark it BLOCKED and escalate.

| Reply | Accepted as | Follow-up |
|---|---|---|
| Measurement with instrument and unit | Primary evidence | Attach, update claim |
| Log excerpt with timestamps | Primary evidence for software behavior | Attach, correlate |
| Photo showing the required state | Primary evidence for physical state | Attach, label |
| BLOCKED with reason | Not evidence | Alternate todo or stop |
| "Looks fine" | Not evidence | Sharpen once, then block |

## Decision Rules

- Evidence first: a claim moves up the ledger only on a new evidence record, never on confidence or repetition.
- The smallest falsifying experiment beats a broad test plan; broaden only after it passes.
- Two consecutive inconclusive experiments on one hypothesis force a hypothesis rewrite or a diagnostic experiment.
- Spend a physical gate only when its answer changes the next action.
- Blocked for two sessions: reduce the goal or escalate. No silent idling.
- Never overwrite state or log; supersede with a new record.
- A resumed session verifies the resume hash before acting.
- Release rule: NO-GO while any required claim is UNVERIFIED or INFERRED without an approved assumption.

## Claim Audit

| Class | Meaning | Release evidence |
|---|---|---|
| VERIFIED | Reproduced from raw evidence by an independent run or audit | Yes |
| OBSERVED | One raw observation, not reproduced | Only with review sign-off |
| INFERRED | Follows from evidence plus a stated assumption | No, unless approved |
| UNVERIFIED | No evidence record linked | No |

```csv
claim_id,claim,class,evidence_refs,basis,owner,expires
C-01,"Cold boot is under 800 ms",VERIFIED,E-0031;E-0032,"runs 742/761/779 ms",bench-lead,
```

Audit procedure:

1. Extract claim sentences (assertive verbs: is, meets, passes, supports, guarantees, never).
2. Normalize each claim to one testable statement; split compounds.
3. Match each claim to ledger rows and evidence IDs.
4. Re-open the raw evidence for every VERIFIED claim and check it supports the exact claim, not a nearby one.
5. Flag expired evidence (firmware or configuration changed), class too high, unstated assumption, missing path, or evidence from another run.
6. Emit the report with counts per class and a blocking list.

An audit script is read-only over the evidence root, deterministic, exits non-zero if a required claim is below VERIFIED, and prints the evidence path checked for each claim.

## Production Release Gate

| Claim type | Minimum evidence |
|---|---|
| Functional behavior | VERIFIED on the release artifact |
| Resource limits | VERIFIED with worst-case measurement |
| Reliability | VERIFIED with sample size and duration |
| Security controls | VERIFIED plus independent review |
| Safety behavior | VERIFIED plus safety review sign-off |
| Compatibility | VERIFIED against the supported matrix |

- [ ] Release candidate identity recorded: hashes, version, configuration.
- [ ] Every required claim VERIFIED with linked raw evidence.
- [ ] Known limitations listed and accepted by a named owner.
- [ ] Rollback path exercised, or documented with risk.
- [ ] Evidence package sealed: hashes, index, retention.
- [ ] Independent reviewer signed the claim audit.
- [ ] Decision recorded: GO, NO-GO, or CONDITIONAL with conditions and owners.

## Checklists

Loop start: goal is one observable outcome with non-goals; evidence root exists and is backed up; IDs and counters initialized without reuse; resume token written and hash verified; budgets set for time, gates, and bench hours.

Per iteration: experiment pre-registered; raw evidence unmodified; log record appended with observation and verdict; claim ledger updated; next todo chosen from evidence.

Per gate: one action and one question; target, power state, and evidence path named; observable specific and falsifiable; reply in an allowed form and attached.

Release: claim audit clean for all required claims; gate record signed by an accountable human; evidence package reproducible from the log.

## Deliverables

- `loop-state.yaml` and `loop-state.backup.yaml`.
- `experiments.jsonl` (append-only).
- `claims.csv` and `claim-audit-report.md`.
- `gates/G-0001.md` and following, one per gate with question and reply.
- `production-gate-record.md` with decision and sign-offs.
- `evidence-package/` with an index and hashes.

## Acceptance Criteria

- Every log record has an ID, observation, verdict, and evidence reference.
- No evidence file changed after capture; hashes prove it.
- Every claim in the deliverable has a ledger class and evidence reference.
- The gate decision exists and matches claim classes.
- Resuming from the token alone reproduces the next todo.
- Gate files contain one question each and an allowed reply form.

## Validation Procedure

1. Parse loop state as YAML and recompute the resume hash.
2. Check experiment IDs are unique, monotonic, and consistently referenced.
3. Verify every evidence path exists and its stored hash matches.
4. Re-run the claim audit and compare counts with the report.
5. Walk the production gate checklist with the record open.
6. Spot-check three random VERIFIED claims against raw evidence.
7. Confirm text artifacts are ASCII-only and the package has no secrets.

## Common Failure Modes

- State hand-edited without updating the token: hash mismatch. Reconcile and append a correction record.
- Evidence overwritten by a later run: affected claims drop to OBSERVED at best; re-run if required.
- Gate bundles several actions: the answer is ambiguous. Split it.
- "It works" accepted as a reply: reject and re-ask with a measurable observable.
- Claim promoted to VERIFIED without a new record: the audit must fail.
- Log rewritten "for clarity": forbidden; append a summary record.
- Loop without a budget: blocked loops consume attention silently.
- Resume token stored apart from the state: they drift. Keep one file.

## Guardrails

- No secrets in state, log, or evidence. Redact before capture and record the redaction.
- No gate action outside the approved bench safety envelope; block and escalate when in doubt.
- No claim of certification or compliance from this process. It organizes evidence; it does not certify.
- Append-only means append-only: no deletion, reordering, or in-place edits.
- Human accountability stays with the signer of the gate; the loop never self-approves.

## Three-zone autonomy

- **Core / evidence zone** (no AI access, a human is accountable): qualified artifacts, evidence records, safety-critical code. Changes need an approved human change request.
- **Gray zone** (AI assists, human decides): the AI plans and drafts; a human approves every step.
- **Non-critical zone** (AI acts freely): documentation, examples, generated scaffolding, low-risk refactors, still subject to review.

## Copyright-safe standards references

Only identifiers, clause numbers, and applicability metadata are stored; normative text is never reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | LOW |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety- or security-critical: human approval plus an impact assessment |
| HIGH | Significant impact: review required |
| MEDIUM | Moderate impact: standard review |
| LOW | Minor impact: routine review |

Rules default to MEDIUM unless marked CRITICAL or HIGH in the rule map.

## Deviation management

Every deviation is filed with rule ID, justification, location, approver, and date. A CRITICAL-rule deviation also needs safety-lead approval and an impact assessment. Deviations are tracked artifacts, not comments.

## References

- `references/overview.md`: scope, companion map, and standards policy.
- `references/claim-classes.md`: classes, audit procedure, release rule.
- `scripts/validate.py`: package self-check and artifact validation.
- `checklists/review.yaml`: review gates.
- `templates/evidence-loop-record.template.md`: loop, gate, claim, and
  release template.
- `tests/evals.json`: evaluation scenarios.
- Standards: none declared; identifiers and project-authored interpretations
  only, never normative text.
