---
name: axiom-context-engineering
title: Context Engineering (prompt budget)
description: >
  Context Engineering (prompt budget) workflow for platform. Use when context
  engineering (prompt budget) tasks arise in platform projects.
version: 1.2.1
author: PRATIK082
license: Apache-2.0
domains: [platform]
platforms: [mcu]

axiom:
  dotted_name: axiom.platform.context.engineering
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
# Axiom Context Engineering (prompt budget)

## Purpose
Keep the working context small, current, and load-bearing. The main conversation is the scarcest resource: every item in it should change the next action or point to where the truth lives. Durable artifacts carry what must survive compaction, a handoff, or a crash.

## When to Use
- A task will outlive one context window, or several sessions.
- Tool output, logs, or generated files are large enough to crowd out the task.
- Decisions, constraints, or rejected options must survive a summary.
- Work is delegated to subagents or continued by another agent.
- A phase just closed and the next one needs a clean starting state.

## When Not to Use
- A short single-step task that fits comfortably in context.
- As an excuse to drop detail the task still needs.
- As a substitute for reading the source of truth when it is small and authoritative.

## Required Inputs
- The task and its definition of done.
- The sources currently in context, and where each came from.
- Where artifacts may be persisted: run directory, docs tree, or handoff directory.
- Any budget limit: tokens, time, or cost.

## Optional Inputs
- Prior handoff documents and decision logs.
- Existing summaries that may be stale.
- The project profile and instruction files.

## Prerequisites
- A writable location for durable artifacts.
- Read access to the sources of truth.
- Agreement on what "done" looks like, so the context can be judged against it.

## Execution Workflow
1. Inventory: list what is in context, where it came from, and when it was last true.
2. Rank: contract and constraints, approved artifacts, project profile, the request, tool output, background knowledge.
3. Load the minimum: headings, ranges, and search hits before whole files.
4. Work, and persist each decision the moment it is made, with its reason and the option rejected.
5. Delegate bulky work: a subagent or command writes the raw output to a file; the main thread keeps the path and a short summary.
6. Checkpoint at the phase boundary: goal, done, next, decisions, open questions, evidence paths.
7. Compact with a focus, at the boundary, not in the middle of an open edit loop.
8. Hand off with a document that names the suggested next skills.

## Tool Invocations
- run_skill dry-run first; validate_skill gates release.

## Decision Rules
- If it must survive the session, it goes to a file, not to context.
- If it is bulky and disposable, it goes to a file and only the summary returns.
- If it is a decision, record it with the reason and the rejected alternative.
- If a summary and its source disagree, the source wins; re-read the range.
- Compact when a phase closes, never mid-task.
- Summarize tool output by what changed, not by replaying it.

## Workflow
As Execution Workflow above.

## Deliverables
- Durable decision record with reasons and rejected options.
- Handoff document with suggested next skills.
- Evidence pointers: file paths and commands, not pasted bulk.
- One compaction summary per phase boundary.

## Acceptance Criteria
- A fresh session can resume from the artifacts alone.
- No decision exists only in the conversation.
- The main context holds summaries and paths, not raw bulk.
- Every summary points to its source and states when it was written.

## Acceptance
Same gates, machine-checkable.

## Validation Procedure
- Replay: give the artifacts to a fresh reader and ask it to reconstruct the state; gaps are findings.
- Check that each summary has a source pointer and no secrets.
- Walk the review checklist.

## Common Failure Modes
- Context rot: a summary keeps being trusted after its source changed.
- Losing a decision because it was only spoken, never written.
- Dumping raw logs into the main thread instead of a file.
- Compacting in the middle of a task and losing the open loop.
- Re-reading everything after each compaction instead of the ranges needed.
- A handoff that lists files but not what is verified, unverified, or blocked.

## Guardrails
- Redact secrets, credentials, and personal data from summaries and handoffs.
- Never let a summary outrank its source.
- Never delete a source artifact to save context; move it and keep the path.

## Context sources and priority

Rank by authority first, freshness second:

1. The repository contract and instruction files: what the project requires.
2. Approved artifacts: requirements, plans, decisions, interfaces: what was agreed.
3. The project profile: target, toolchain, versions, constraints: what is true about the environment.
4. The current request and its acceptance criteria: what changed.
5. Tool output and logs: what was just observed, always cited with the command that produced it.
6. Background knowledge: the model's own priors, used last and marked when unchecked.

When two sources disagree, the higher-authority source wins and the conflict is recorded. Never silently average them.

## Persisting decisions

Write a decision as soon as it is stable enough to constrain later work. Each record keeps: the decision, the reason, the alternatives rejected and why, the date, and the evidence that would reopen it. Store decisions with the artifact they govern (a plan note, an ADR, a decision log under the run directory) rather than in a chat summary. A decision that exists only in the transcript is lost at the next compaction.

## Delegating bulky output

Subagents and commands are context valves: they can read widely and return narrowly.

- Give the delegate the exact question, the sources to read, and the output format.
- Require a written file for anything long: logs, generated code, full test output, search dumps.
- Require the reply to be a summary with the file path, the commands run, and the open questions.
- Never paste the delegate's raw output back into the main thread; reference the file.
- Verify the file exists and is non-empty before trusting the summary.

## Compaction at phase boundaries

Compact when a phase closes: a plan is approved, a batch is done, a review round ends, a handoff is written, or before re-planning. Do not compact in the middle of an open edit loop.

Before compacting, write the checkpoint:

- goal and definition of done;
- done and verified, with evidence paths;
- unverified and blocked, with reasons;
- decisions with reasons;
- open questions;
- the next action.

Then compact with a focus, for example "keep constraints, decisions, and open questions; drop raw logs and superseded drafts". Keep file paths, identifiers, and exact values; drop narration, repeated tool output, and abandoned drafts. After compaction, re-read only the ranges the next action needs.

## Handoff documents

Write a handoff document when a session ends mid-work or another agent will continue it. Save it under a project handoff directory (for example `.handoff/`) with a descriptive filename, unless the repository defines another location.

Contents: objective and current state; what is done, verified, and unverified; key decisions with reasons; open questions and blockers; next steps; files touched; and a "suggested skills" section naming the skills the next agent should invoke.

Give every item a status from one vocabulary: DONE, VERIFIED, UNVERIFIED, BLOCKED, or NOT RUN. A reader must be able to tell what was proven from what was merely attempted.

Do not duplicate content already captured in other artifacts (requirements, plans, ADRs, issues, commits, diffs) - reference them by path or URL. Redact secrets, credentials, and personal data. If the next session's focus is given, tailor the document to it.

The next agent reads in this order: the handoff, the resume token or loop state it points to, the plan, then only the sources those name. Suggested skills are recommendations with a reason each, not a substitute for that reading.

## Context budget discipline

Treat the main conversation as the scarcest context: delegate bulky output to subagents and keep summaries, read only the ranges needed, and persist decisions into artifacts so compaction or a fresh session loses nothing. Compact deliberately at phase boundaries (plan approved, batch done, before re-planning) with a focus rather than waiting for an automatic trigger mid-task.

Signals that the budget is under pressure: the same file is re-read for the third time, summaries grow faster than tasks complete, a tool output is longer than the task that produced it, or the same question is asked twice. Remedy in this order: delegate, persist, narrow the read, compact, split the task.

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
