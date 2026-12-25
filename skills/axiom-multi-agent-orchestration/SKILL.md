---
name: axiom-multi-agent-orchestration
title: Multi-Agent Orchestration
description: >
  Multi-Agent Orchestration workflow for platform. Use when multi-agent
  orchestration tasks arise in platform projects.
version: 1.2.0
author: PRATIK082
license: Apache-2.0
domains: [platform]
platforms: [mcu]

axiom:
  dotted_name: axiom.platform.multi.agent.orchestration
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
# Axiom Multi-Agent Orchestration

## Purpose
Multi-Agent Orchestration workflow for platform.

## When to Use
- Concrete trigger conditions recorded per engagement.

## When Not to Use
- As certification proof.

## Required Inputs
- Repository path, target files, objective, constraints.

## Optional Inputs
- Prior reports and manifests.

## Prerequisites
- Base skills loaded.

## Execution Workflow
1. Normalize request. 2. Inspect context. 3. Select method. 4. Generate (dry-run first). 5. Validate. 6. Trace. 7. Summarize.

## Tool Invocations
- run_skill dry-run first; validate_skill gates release.

## Decision Rules
- Flag assumptions; require human review for safety/security output.

## Workflow
As Execution Workflow above.

## Deliverables
- Run report + manifest under .axiom/runs/.

## Acceptance Criteria
- Checklist green, traceability complete.

## Acceptance
- Same gates, machine-checkable.

## Validation Procedure
- validate_skills + checklist + human gate.

## Common Failure Modes
- Missing inputs invented -> require explicit inputs.

## Guardrails
- No secrets/shell/net; never claim compliance.

## When subagent delegation is appropriate

Use a subagent only when all hold: the design is settled and specifies exactly what the file contains; the work item has explicit requirements, owned files, and a validation command; and it shares no files or state with other in-flight work. Good candidates are new files, scaffolding, boilerplate, and pattern-following edits.

Do not delegate when tasks are tightly coupled (same files), when you need full system state across tasks, when failures are related (fixing one may fix others), or when the problem is exploratory and not yet defined.

## Dispatch modes

- **Sequential** (dependent tasks): one fresh subagent per task, in order. Fresh context avoids pollution from earlier tasks.
- **Parallel** (independent tasks): dispatch together only after the independence check - would fixing one affect another, and would they edit the same files? If either answer is yes, serialize.

Shared-tree parallel rules: assign each task an exclusive file list first; implementers never stage or commit; capture the full status including untracked files before and after; capture each task's path-scoped patch and reject changes outside its assigned paths; serialize tasks whose file ownership overlaps or cannot be isolated.

## Prompt requirements

- Focused: one task, one problem domain.
- Self-contained: paste all context and the complete work-item requirements - never make the subagent recover context.
- Specific about files: exact paths, not "the relevant files".
- Specific about output: say exactly what to return.
- Constrained: what not to touch, plus dependencies and assumptions.

Common mistakes: "fix all the tests" instead of "fix the 3 failures in file X"; no codebase context or conventions; no constraints; vague output expectations.

## Resolving conventions before dispatch

Walk from each touched path up to the repository root and collect instruction files, context documents, and ADRs; then resolve every skill those files point to against the touched paths to concrete reference paths, including every anti-pattern list. Paste the resulting files and skill names into the prompt under "read these before writing". Skip workflow-only skills (planning, process, commit, PR) - they govern process, not code. Do not leave "if relevant" for the subagent to judge.

Require implementers to report `files_read` (with ranges) and `rules_checked` (rule, where applied, held). Reject a report missing a listed reference or without `rules_checked`, and resend once with the gap named.

## Implementer template

Use this shape for an implementation dispatch:

    You are implementing {WORK_ITEM}.

    Requirements: {REQUIREMENTS}

    Context: {where this fits, what came before, constraints, patterns to follow}

    File ownership: owned {OWNED_FILES}; forbidden {FORBIDDEN_FILES}.
    Do not modify files outside the owned list; report immediately if the work requires one.

    Read these before writing: {CONVENTION_REFERENCES}. Read every file in full and
    follow each stated rule.

    Before you begin: ask now about anything unclear - requirements, approach,
    dependencies, assumptions.

    Your job: implement exactly what the task specifies; write tests first
    (failing test -> verify it fails for the right reason -> implement -> verify pass);
    verify; self-review; report back. Do not commit - the coordinator integrates
    and commits reviewed work.

    Self-review before reporting: completeness (every requirement, edge cases),
    quality (clear names, maintainable, no shallow modules or leakage),
    discipline (no overbuilding, only what was requested, existing patterns),
    testing (tests verify behavior through the interface, are comprehensive,
    followed TDD).

    Report: what was implemented, what was tested and results, files changed,
    self-review findings, concerns, files_read, rules_checked.

## Batch review

Run one combined review per completed batch, not one per task. Give a fresh read-only reviewer: the batch requirements, constraints, each task's path-scoped patch, the complete changed-file inventory including untracked files, the implementer reports and validation results, and the same convention references. The reviewer checks requirements compliance, constraints, absence of unrequested or out-of-scope work, meaningful tests at the right boundaries, pattern adherence without needless complexity, error and edge handling, and every rule in the references. A rule breach is Critical, never Minor. Send Critical or Important issues back to the implementer, refresh the patch, and review again; Minor issues may be noted and moved past.

## Integration and failure handling

After the batch: read each summary, capture the task patches, run the combined review, run the full suite, let the coordinator commit serially, and update progress tracking. Resolve conflicts between parallel results by hand - do not dispatch another subagent to merge.

If a subagent fails, do not fix it manually in the main thread. Dispatch a fix subagent with precise instructions, and if it fails twice, escalate to the human: the requirements or constraints may need revision.

## Parent context discipline

The main conversation holds the human's decisions and is the scarcest context. Send bulky output (wide search, test and build runs, log reading, implementation batches) to subagents and keep only summaries. Read only the ranges needed, do not re-read files, and do not paste large outputs back. Persist decisions and progress into plan or spec artifacts so a fresh session loses nothing. Compact deliberately at phase boundaries with a focus, not mid-task.

## Selecting the agent

Select the agent explicitly on every dispatch by matching the kind of work (read-only recon, routine analysis, high-stakes analysis, implementation) and the stakes. Never rely on the harness default. If the intended agent is not installed, choose the closest available by description and state the choice in the output.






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
