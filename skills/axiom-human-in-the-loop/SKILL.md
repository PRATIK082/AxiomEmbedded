---
name: axiom-human-in-the-loop
title: Human-in-the-Loop Orchestration
description: >
  Human-in-the-Loop Orchestration workflow for platform. Use when
  human-in-the-loop orchestration tasks arise in platform projects.
version: 1.2.1
author: PRATIK082
license: Apache-2.0
domains: [platform]
platforms: [mcu]

axiom:
  dotted_name: axiom.platform.human.in.the.loop
  domain: platform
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
# Axiom Human-in-the-Loop Orchestration

## Purpose
Orchestrate work that a human steers. The skill decides what an agent may do alone, what needs an explicit authorization, when it has to stop and ask, and how a gate closes on evidence instead of a yes. It keeps one durable loop state across sessions and turns every human answer into a recorded decision a reviewer can audit.

## When to Use
- A run touches hardware, production systems, credentials, releases, or anything hard to undo.
- Work spans sessions and has to resume from recorded state instead of memory.
- One authorization has to cover many actions, or an approval has to be bounded and auditable.
- An agent is blocked on a decision only a human may make.
- A question can be answered by a read-only arbiter instead of interrupting the human.

## When Not to Use
- Routine work inside the non-critical zone with no human decision to make.
- As certification proof, or as a substitute for a formal safety case.
- To obtain approval for a shortcut the agent chose after hitting a problem.

## Required Inputs
- The objective and the definition of done.
- Target identity: project, board or system, revision, environment.
- The planned actions with their cost, duration, and reversibility.
- The evidence directory and the commands or checks that produce evidence.

## Optional Inputs
- Loop state, experiment log, and decision log from earlier sessions.
- The project profile: toolchain, dependency versions, constraints.
- Budget, deadline, and named exclusions.

## Prerequisites
- The request is classified into a zone: core/evidence, gray, or non-critical.
- The target profile is resolved; unknown values are listed as questions, never guessed.
- The evidence directory exists and is writable.

## Execution Workflow
1. Classify the request and its zone; state the classification and the reason.
2. Load the durable loop state, or initialize it.
3. Draft the start authorization: every planned action, the four bounds, the budget, the exclusions.
4. Get the authorization, then stop asking about anything it covers.
5. Iterate with exactly one causal change per iteration; record hypothesis, command, result, gate, decision, and next candidate.
6. Before a physical or irreversible action, ask the gate question and wait for evidence.
7. Route in-bounds questions to a fresh read-only arbiter; record answer, reason, and source.
8. Checkpoint what is done and what remains before long commands and on cancellation.
9. Close with an evidence summary that separates verified, unverified, and blocked results.

## Tool Invocations
- run_skill dry-run first; validate_skill gates release.

## Decision Rules
- Authorized and in bounds: proceed without asking.
- Out of bounds: stop the run and ask, even when the answer looks obvious.
- The agent that hit a problem never approves its own workaround.
- A yes without evidence is not evidence; accept a measurement, a log, a photo, or `blocked: <reason>`.
- One authorization covers only what it names; a new dependency, a destructive action, or a contract change needs a new one.
- A decision is adopted only when it is in bounds, and it is recorded with its reason.

## Workflow
As Execution Workflow above.

## Deliverables
- Run report and manifest under .axiom/runs/.
- Durable loop state: goal, next todo, project profile, evidence by stage, append-only experiment log, resume token.
- Decision log: question, answer, reason, source, and bounds check for every arbiter answer.
- Gate records: question, expected observable, evidence received, verdict.

## Acceptance Criteria
- Every action is covered by the authorization or by a recorded in-bounds decision.
- Every physical or irreversible action has a gate record with evidence.
- The loop state validates, and a fresh session can resume from it without re-asking.
- Verified, unverified, and blocked results are reported separately.

## Acceptance
Same gates, machine-checkable.

## Validation Procedure
- Run the skill's validate.py against the produced artifact.
- Walk the review checklist.
- Human gate: the authorization and every out-of-bounds stop are signed by the human.

## Common Failure Modes
- Re-asking after start for something the authorization covers.
- Treating an unverified yes as evidence, so the gate closes without proof.
- The agent approving its own shortcut.
- Inventing a pin, voltage, current, memory size, version, or command instead of asking.
- Continuing after an out-of-bounds answer.
- No checkpoint before a long command, so cancellation loses what was done.
- A batch authorization so vague that it silently covers a destructive action.

## Guardrails
- No secrets or unredacted personal data in loop state, logs, or evidence.
- Never claim compliance or certification from a heuristic check.
- Never perform an irreversible action on an implied approval.

## Unattended authorization

When a human wants a long run without questions, get one start authorization that names every action (commits, pushes, draft PR, flashing, power cycles, budget, exclusions). After it, do not ask: look facts up, proceed on what was authorized, and route anything else to a fresh read-only decision arbiter. Only in-bounds answers may be adopted, and each is recorded with its reason; an out-of-bounds answer stops the run. Never let the agent that hit a problem approve its own shortcut.

### Four bounds

Every authorization is bounded on four axes. The run stops when it would cross one, even if the action is otherwise plausible.

| Bound | The question it answers | Stop when |
|---|---|---|
| Time | How long may the run last? | The deadline or maximum duration is reached |
| Cost | What may it spend? | The budget in money, tokens, or device cycles is exhausted |
| Scope | Which files, systems, and actions does it cover? | The action is outside the named set |
| Reversibility | What may be done versus what must stay undoable? | The action cannot be undone and was not named |

An authorization that does not name a bound is narrowed or refused; the agent never widens it on its own.

### Decision arbiter

A fresh, read-only agent that grills the contradiction against the goal, plan, prior decisions, and code, then recommends one answer with evidence. It may not edit files or perform the action it decides about. In bounds: adopt the answer and record the answer, reason, and source. Out of bounds: stop and ask the human. A read-only arbiter keeps the question honest because it has no investment in the shortcut.

## Approval boundaries

Permission to evaluate is not permission to act. Evaluating, planning, or reviewing never authorizes:
- flashing or programming a device;
- changing fuses, OTP, option bytes, or secure-boot state;
- publishing artifacts, releases, or packages;
- editing production, cloud, or shared resources;
- irreversible actions such as deleting data, rewriting history, or revoking keys.

Each needs its own explicit authorization. Batch authorization is allowed only when it is explicit and bounded: name the action families, their targets, and their limits. "Do what is needed" is not an authorization.

## Physical gate protocol

When the next step needs a human at the hardware - wiring, soldering, flashing, powering, measuring, or a photo - stop and ask exactly one specific question that names:
- the target and revision;
- the action;
- the power state;
- the evidence path.

Phrase it as `Expected: <observable result>`. Accept a measurement, a log, a photo, or `blocked: <reason>`. An unverified yes is never evidence, and neither is a heartbeat, a compile log, or a plan.

```text
Target: <project> / <board> rev <revision>   Action: <what to do>   Power: <state>
Expected: <observable result>
Reply with a measurement, a log, a photo, or `blocked: <reason>`.
```

## Durable loop state

Keep the state in a directory (`.axiom/loop/` unless the project defines another):

```text
.axiom/loop/
  goal.md               approved goal and definition of done
  next-todo.md          the single next action and the open queue
  project-profile.md    target, toolchain, versions, constraints
  evidence/             one folder per stage: plan, build, test, hardware, deployment
  experiment-log.jsonl  append-only record of every iteration
  resume-token.md       what a fresh session reads first
```

Rules:
- Validate the state mechanically (a script or schema check) before resuming; a corrupt state is rebuilt from the log, never guessed.
- Exactly one causal change per iteration; two changes at once make the result unreadable.
- The experiment log is append-only: hypothesis, command, result, gate, decision, revert evidence, lesson, next candidate.
- Checkpoint done and remaining before a long command and on cancellation.
- Keep secrets and personal data out of the state, the log, and the evidence.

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
