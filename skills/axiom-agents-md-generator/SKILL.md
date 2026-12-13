---
name: axiom-agents-md-generator
title: AGENTS.md Generator
description: >
  AGENTS.md Generator workflow for all. Use when agents.md generator tasks arise
  in all projects.
version: 1.2.0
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
AGENTS.md Generator workflow for all.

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

## Repository setup walk

Use this when a repository needs its agent guidance configured. Explore first, present every proposed edit exactly, and write only after explicit approval.

**1. Explore (read-only).** Root instruction files (AGENTS.md, CLAUDE.md) and whether they already have an agent-skills section; context documents; ADR directories; agent documentation directories including existing issue-tracker and domain notes; retrospective reports; issue-tracker conventions (remotes, issue links, local issue directories); and genuine monorepo signals (workspace manifest, several independently deployable packages).

**2. Present findings.** Recommend single-context (default: domain language in one root context document, decisions in one ADR directory) or multi-context (only for genuinely separate bounded contexts, with a root map pointing to each context's documents). Explain that context documents, ADRs, specs and retros are created lazily by the skills that need them - do not create empty scaffolding.

Select or confirm the issue tracker: preserve an existing definition; otherwise recommend what repository practice suggests and ask; accept a hosted tracker, a local Markdown convention, another described tracker, or none. Record the chosen workflow in the tracker document - do not install or initialize external tracker resources.

Select the instruction file: if both exist, ask which owns agent guidance and never duplicate; otherwise prefer AGENTS.md, then CLAUDE.md; if neither exists, ask which to create.

**3. Show exact contents and wait for approval:** the agent-skills block for the instruction file, the tracker document, and the domain-document guide.

**4. Write after approval.** Add the block:

    ## Agent skills

    ### Planning and implementation
    <entry point for development work and how it selects a light or persisted plan>

    ### Subagents
    <how to delegate and where the dispatch guidance lives>

    ### Issue tracking
    <pointer to the tracker document; the plan artifact stays authoritative for task details>

    ### Domain documentation
    <pointer to the domain guide: how to find context documents and ADRs>

If the section exists, update those subsections in place and preserve everything else, including user edits. Create only the approved files.

**5. Report** which instruction file and documents changed, the selected tracker, and the chosen layout. Remind the owner that the layout is a convention - the first task with substantive content creates the real documents.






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
