---
name: axiom-agents-md-generator
title: AGENTS.md Generator
description: >
  AGENTS.md Generator workflow for all. Use when agents.md generator tasks arise
  in all projects.
version: 1.2.1
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu]

axiom:
  dotted_name: axiom.all.agents.md.generator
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
# Axiom AGENTS.md Generator

## Purpose
Create and maintain the agent instruction surface of a repository: the root instruction file and the documents it points to. The output is small, non-duplicated, and approved before it is written. This skill configures guidance; it does not design the product or install tooling.

## When to Use
- A repository has no agent guidance, or an instruction file without an agent-skills block.
- Existing guidance needs the planning, subagent, issue-tracking, or domain-documentation pointers.
- A team has to choose between a single-context and a multi-context layout.
- An issue tracker has to be selected and recorded for agents.
- Instruction files disagree with or duplicate each other.

## When Not to Use
- Writing project documentation, READMEs, or API docs: use the documentation skill.
- Deciding the architecture or the domain model itself.
- Installing or initializing issue-tracker software.
- Creating empty directory scaffolding "for later".

## Required Inputs
- Repository path.
- Existing instruction files and context documents.
- Observed tracker conventions: remotes, issue links, local issue directories.
- Monorepo signals: workspace manifests, several independently deployable packages.

## Optional Inputs
- Existing ADR directories and agent documentation directories.
- Prior layout decisions or team preferences.
- Retrospective reports that describe what went wrong before.

## Prerequisites
- Read access to the repository.
- A human who can approve the exact contents before anything is written.

## Execution Workflow
1. Explore read-only: instruction files and whether they already carry an agent-skills section; context docs; ADR directories; agent documentation directories including tracker and domain notes; retrospective reports; tracker conventions; genuine monorepo signals.
2. Recommend a layout: single-context by default, multi-context only for genuinely separate bounded contexts.
3. Confirm the issue tracker: preserve an existing definition, otherwise recommend what repository practice suggests and ask.
4. Select the instruction file: if both exist, ask which owns agent guidance; never duplicate.
5. Draft the exact contents: the agent-skills block, the tracker document, the domain-document guide.
6. Show the exact contents and wait for approval.
7. Write only after approval; update in place and preserve user edits.
8. Report what changed, the tracker, the layout, and what stays lazy.

## Tool Invocations
- run_skill dry-run first; validate_skill gates release.

## Decision Rules
- One topic, one owner: a fact lives in one instruction file, and other files point to it.
- Single-context unless a real bounded context exists; a large file count alone is not a monorepo signal.
- Create documents lazily: context docs, ADRs, specs, and retros appear when a skill needs them.
- Preserve an existing tracker definition; never replace it silently.
- Update in place rather than rewriting a file that contains user edits.
- Show, then write: no file changes before explicit approval of the exact contents.

## Workflow
As Execution Workflow above.

## Deliverables
- The approved instruction file change (agent-skills block or its subsections).
- The tracker document recording the chosen workflow.
- The domain-document guide.
- A short report: files changed, tracker, layout.

## Acceptance Criteria
- Exactly one owner per topic, with no duplicated guidance across instruction files.
- No empty scaffolding: every created file has a consumer and real content.
- The exact contents were shown and approved before writing.
- User edits outside the block are preserved.
- Links resolve, and the layout is recorded as a convention until real content arrives.

## Acceptance
Same gates, machine-checkable.

## Validation Procedure
- Diff each instruction file against the others: no topic appears twice.
- Follow every link in the block; each target exists.
- Re-read the approved draft against the written file: identical outside the intended edits.
- Ask a fresh reader to name the planning entry point, the tracker, and where domain docs live.

## Common Failure Modes
- The same guidance pasted into both AGENTS.md and CLAUDE.md.
- Choosing multi-context because the repository has many files.
- Creating empty context or ADR directories.
- Installing or initializing tracker resources instead of recording a workflow.
- Overwriting user edits while "updating" a section.
- A block that names no entry point or points at dead paths.
- Writing before approval, then asking for forgiveness.

## Guardrails
- Never write before approval of the exact contents.
- No secrets, tokens, or private URLs in instruction files.
- No external installs or network calls while configuring guidance.

## Repository setup walk

Use this when a repository needs its agent guidance configured. Explore first, present every proposed edit exactly, and write only after explicit approval.

### 1. Explore (read-only)

Read and record:
- root instruction files (AGENTS.md, CLAUDE.md) and whether they already have an agent-skills section;
- context documents, ADR directories, agent documentation directories including existing issue-tracker and domain notes;
- retrospective reports;
- issue-tracker conventions: remotes, issue links, local issue directories;
- genuine monorepo signals: a workspace manifest, several independently deployable packages.

Do not decide anything yet, and do not create files during exploration.

### 2. Choose the layout

| Signal | Recommended layout |
|---|---|
| One product, one deployable unit | Single-context |
| Several independently deployable packages, each with its own domain language | Multi-context, with a root map pointing to each context |
| Workspace manifest but one deployable unit | Single-context |
| Unsure | Single-context; split later when a real boundary appears |

Single-context means domain language in one root context document and decisions in one ADR directory. Multi-context is reserved for genuinely separate bounded contexts. Context documents, ADRs, specs, and retros are created lazily by the skills that need them - never create empty scaffolding.

### 3. Select the issue tracker

| Situation | Action |
|---|---|
| A tracker is already defined | Preserve it |
| Repository practice suggests one | Recommend it and ask |
| Hosted tracker wanted | Record the workflow; do not install anything |
| Local Markdown convention | Record the convention |
| None | Accept none and say so in the document |

Accept a hosted tracker, a local Markdown convention, another described tracker, or none. Record the chosen workflow in the tracker document - do not install or initialize external tracker resources.

### 4. Select the instruction file

| Found | Action |
|---|---|
| AGENTS.md and CLAUDE.md | Ask which owns agent guidance; never duplicate |
| Only AGENTS.md | Use it |
| Only CLAUDE.md | Use it |
| Neither | Ask which to create |

### 5. Draft the exact contents

Draft the agent-skills block for the instruction file:

    ## Agent skills

    ### Planning and implementation
    <entry point for development work and how it selects a light or persisted plan>

    ### Subagents
    <how to delegate and where the dispatch guidance lives>

    ### Issue tracking
    <pointer to the tracker document; the plan artifact stays authoritative for task details>

    ### Domain documentation
    <pointer to the domain guide: how to find context documents and ADRs>

Also draft the tracker document and the domain-document guide. Show all three exactly as they would be written, and wait for approval.

### 6. Write after approval

If the section exists, update those subsections in place and preserve everything else, including user edits. Create only the approved files. No reformatting, no reordering, and no silent fixes outside the approved block.

### 7. Report

State which instruction file and documents changed, the selected tracker, and the chosen layout. Remind the owner that the layout is a convention - the first task with substantive content creates the real documents.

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
