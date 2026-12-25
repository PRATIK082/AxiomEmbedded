---
name: axiom-architecture-decision-records
title: Architecture Decision Records
description: >
  Authors and reviews Architecture Decision Records (context, options, decision,
  consequences, compliance notes) with numbering, supersede chains, and review
  gates, so architectural choices stay traceable across the product lifecycle.
  Use when architecture decision records tasks arise in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu]

axiom:
  dotted_name: axiom.cross-domain.architecture.decision.records
  domain: cross-domain
  subdomain: architecture
  category: architecture
  maturity: production
  owner: axiom-embedded
  tags: [adr, architecture, traceability, review]

  related_skills: [axiom-platform-architecture-review, axiom-interface-contract-design, axiom-technical-debt-assessment]

  lifecycle: [requirements, architecture, design, implementation, release, operations]
  standards: []
  artifact_types: [ADR, ADR index]
  mcp_tools: [run_skill, validate_skill, generate_checklist, generate_report]

  risk_level: low
  review_required: true
  safety_critical: false
  inputs:
  - repository path
  - target files
  - objective
  - constraints
  outputs:
  - run report
  - run manifest
  required_tools:
  - validate_skill
  optional_tools:
  - run_skill
  - generate_report
---
# Axiom Architecture Decision Records

## Purpose
Capture each significant architectural choice as a small, reviewable record --
context, options considered, the decision, its consequences, and what would reopen
it -- kept under version control with an index and supersede chains, so future
engineers inherit reasoning instead of archaeology.

## When to Use
- A choice constrains future work (platform, partitioning, protocol, toolchain,
  safety/security mechanism).
- A past decision is being questioned and nobody can find why it was made.
- Reviews need an explicit list of open vs accepted vs superseded decisions.

## When Not to Use
- For trivial implementation details better left in code comments.
- As a backdated justification exercise; ADRs record decisions at decision time.

## Required Inputs
- Repository path and the decision under review (or the gap: undecided question).
- Objective: new ADR, review of a draft, or supersede of an existing ADR.
- Constraints: ADR location convention, numbering, required approvers.

## Optional Inputs
- Prior ADRs, related contracts, prior run manifests.

## Prerequisites
- `axiom doctor --skip-tests` green; existing ADR index read (if any).

## Execution Workflow
1. Frame the question in one sentence: the decision, the outcome it controls, the
   pressure behind it, and the owner. If a live record already covers the same
   question, review or supersede that record instead of writing a new one.
2. Read the index and the neighboring records. Note every earlier decision this one
   touches, agrees with, or would contradict.
3. Collect the forces: hard constraints (must hold), soft constraints (preferences),
   quality attributes at stake, and what breaks if nothing is decided.
4. Collect the evidence that exists now and label each item with its evidence level
   (see Evidence Vocabulary). Keep proposed architecture separate from demonstrated
   behavior.
5. Draft exactly one record from `templates/adr.template.md`: context, alternatives,
   decision, consequences, alternatives declined, compliance notes, reopen triggers,
   links.
6. Score the alternatives when more than one option is viable (see Evaluating
   Alternatives), then apply the Decision Policy to reach proceed, revise, or reject.
7. Run the Review Gate. A record that fails singularity, alternatives, consequences,
   evidence, linkage, or approval is not ready for acceptance.
8. Link the record: requirements, contracts, follow-up work items, and the code or
   configuration paths it governs.
9. Dry-run the filing (next number, index row, cross-links); apply it; re-run
   `validate_skill`. Never renumber existing records.

## Tool Invocations
- `run_skill` with structured context; dry-run before numbering/filing.
- `generate_checklist` for the ADR review gate.
- `validate_skill` must pass before an ADR is marked accepted.

## Decision Rules
- One decision per record. Splitting test: if half the record could be accepted
  while the other half is rejected, it is two records.
- Status vocabulary is fixed: proposed, accepted, rejected, superseded,
  deprecated. "Deferred" is not a status: a deferred question carries a revisit
  date and stays proposed.
- Only the status fields may change after acceptance (see Status and Supersede
  Model). The text of an accepted record is frozen.
- Safety or security records require a named human approver who is not the author,
  with the approval date recorded.
- An ADR records the choice and its forces, not the design. Implementation detail
  belongs in the design document the record links to.
- The index is the map: every record has exactly one row, every row points to an
  existing record, and the row shows the live status.
- A decision without a boundary ("always use X") needs a scope statement and a
  reopen trigger.

## ADR Anatomy

| Field | Content | Rule |
|---|---|---|
| Number and title | NNNN -- short decision phrase | Gap-free sequence; the title names the decision, not the topic |
| Date | Decision date | Not backdated; a reconstructive record says so |
| Status | proposed, accepted, rejected, superseded, deprecated | Fixed vocabulary; the only editable field after acceptance |
| Superseded by | Successor number | Required when superseded; the successor names the predecessor |
| Owner | One accountable person | Not a team alias |
| Approvers | Named people and dates | An outside approver for safety or security records |
| Context | The forces: problem, constraints, quality attributes, cost of deciding nothing | Names forces, not history |
| Decision | The chosen option in active voice ("We will ...") | States where it applies and where it does not |
| Consequences | Positive and negative, costs paid, capability given up, who is affected | Honest about the bad half |
| Alternatives declined | Each option and why it lost | At least one alternative a reasonable engineer would consider |
| Evidence | What was measured or inspected versus assumed | Each load-bearing claim carries an evidence level |
| Compliance notes | Safety or security touchpoints, or "none" | Claims stay at "reviewed against" |
| Reopen triggers | Testable conditions: metric, date, dependency event, standard revision | Testable, not aspirational |
| Links | Requirements, contracts, work items, code paths | Or "none apply" with a reason |

## Status and Supersede Model

State machine:

- proposed -> accepted | rejected
- accepted -> superseded | deprecated
- rejected -> superseded (a later record reverses it)
- superseded and deprecated are terminal for content.

Rules:
- After acceptance, only status, superseded-by, and the status date may change.
  Everything else, including substantive typos, is corrected by a new record.
- A superseding record restates the context that changed and names its
  predecessor; the predecessor names its successor. Both stay in the index.
- A deprecated record has no successor and states why the decision no longer
  applies.
- No cycles and no self-reference in supersede chains; index validation enforces it.
- Deletion is never allowed. A record that was never accepted is rejected, not removed.

## Evaluating Alternatives

When more than one option is viable, build a rated matrix:

- Rows are criteria that matter for this decision. Default criteria: hardware cost
  and efficiency, complexity, maintainability, real-time behavior, safety and
  robustness. Add power, lifecycle cost, security, or certification when the
  product demands it.
- Columns are the options, including the status quo ("do nothing").
- Each cell gets Good, Trade-off, Problem, or Unknown, plus one sentence of
  evidence-based justification.
- Reject options that violate a hard constraint before scoring. A matrix never
  overrides a non-negotiable timing, power, safety, or security gate.
- Never hide Unknown as Good. An Unknown is acceptable only with a bounded
  validation plan.
- Avoid aggregate scores when one criterion can disqualify: show the gate, not
  the average.

The matrix is a reasoning aid, not acceptance evidence. Acceptance comes from the
measurable criteria in the record's links.

## Decision Policy

- **Proceed**: an option satisfies every known hard constraint and the remaining
  Unknowns have a bounded validation plan.
- **Revise**: material concerns are correctable, or the evidence needed to
  authorize the choice is missing.
- **Reject**: no viable option satisfies a hard constraint, or the risks cannot
  be made acceptable within scope.

Record the outcome and the reasoning. A rejected decision is still a record.

## Review Gate

- Singularity: one decision; title names it; status in the fixed vocabulary.
- Alternatives: at least one credible alternative with trade-offs recorded.
- Consequences: positive and negative; costs named; reopen triggers testable.
- Evidence: load-bearing claims labeled; proposed versus demonstrated separated.
- Linkage: requirements, contracts, work items linked, or "none apply" stated.
- Approval: approver recorded; an outside approver for safety or security decisions.
- Index: gap-free numbering; no orphan rows; no supersede cycles or self-links.

## Workflow
Follow Execution Workflow; record index state before/after and approval evidence
in the run manifest.

## Deliverables
- ADR file(s) plus updated index under the agreed docs location.
- Review verdict for drafts under review.
- Run report + manifest under `.axiom/runs/<timestamp>/axiom-architecture-decision-records/`.

## Acceptance Criteria
- Numbering gap-free; every ADR links requirements/contracts/work items or states
  explicitly that none apply; no duplicate live decisions on the same question.

## Acceptance
- All checklist gates pass; approver recorded for accepted safety/security ADRs.

## Validation Procedure
- `validate_skill` passes; index cross-check (no orphans, no cycles in supersede
  chains); checklist gates green.

## Evidence Vocabulary

| Level | Meaning | Example |
|---|---|---|
| Measured | Numbers from an executed build, trace, scope, or benchmark, with conditions stated | Worst-case ISR latency measured on target |
| Demonstrated | A prototype or test result with a reproducible setup | Field-trial log from a two-week run |
| Analyzed | A calculation or model with its assumptions written down | Stack budget derived from the call graph |
| Cited | External datum with an identifier | Datasheet figure, standard clause number |
| Judged | Expert opinion, labeled as such, with the reason | "Team expects X because Y" |

A claim with none of these is an assumption: keep it in the context section, never
in the consequences as if it were proven.

## Common Failure Modes
- Decoration record: written after the fact to justify shipped code. Require
  decision date <= first governing implementation date, or mark the record
  reconstructive explicitly and cite what it was rebuilt from.
- Strawman alternatives: no reasonable engineer would pick any listed option.
  Reject the draft.
- Decision by description: the record narrates what the code does instead of
  choosing. Rewrite as "We will ... because ...".
- Zombie decisions: a superseded record still cited as current. Check links
  against the index's live status.
- Index rot: files without rows, rows without files, duplicate numbers.
  Regenerate the index and compare in CI.
- Silent edits to an accepted record: diff accepted records; only status fields
  may differ.
- Unknown laundered as Good in the alternatives matrix: reject the matrix cell.
- Unbounded decisions: "always, everywhere" with no scope statement or reopen trigger.
- Safety or security decision accepted without an independent approver.

## Guardrails
- No secrets in ADRs; no network calls; no compliance claims beyond "reviewed against".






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
- Project ADR directory and index (project-local, e.g. `docs/adr/`).
- The record template in `templates/adr.template.md` and the review gates in
  `checklists/review.yaml`.
- Widely used lightweight ADR format (public concept; all wording here is original).
