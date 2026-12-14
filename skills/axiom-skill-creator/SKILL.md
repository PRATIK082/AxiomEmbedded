---
name: axiom-skill-creator
title: Skill Creator (with eval loop and description optimization)
description: >
  Create or improve Axiom skills: find the right home in the catalog, shape the
  package for progressive disclosure, write trigger-rich descriptions, and run
  observable behavioral evals with paired baselines. Use when adding a skill,
  rewriting a skill body, tuning when a skill loads, merging external practices
  into existing skills, or wiring the skill tooling pipeline.
version: 1.3.0
author: PRATIK082
license: Apache-2.0
domains: [platform]
platforms: [mcu]

axiom:
  dotted_name: axiom.platform.skill.creator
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
# Axiom Skill Creator (with eval loop and description optimization)

## Purpose
Build and improve skills that change agent behavior. A skill is a procedure
package: a decision surface in SKILL.md, depth in references, determinism in
scripts. It is not a restatement of what the model already knows.

## When to Use
- Adding a capability that the catalog does not already own.
- Rewriting or merging practices into an existing skill (preferred over a new one).
- Tuning when a skill loads: too broad, too narrow, or never triggered.
- Setting up evaluation for a skill before trusting its output.
- Auditing skill quality: structure, references, tests, description.

## When Not to Use
- As certification proof.
- For a one-off prompt that will not be reused.
- To duplicate an existing skill: search the catalog and matcher first.

## Required Inputs
- Repository path, objective, and the target skill id (or "new").
- The concrete user tasks the skill must handle.
- Constraints: domains, platforms, standards identifiers, risk level.

## Optional Inputs
- Prior reports and manifests under `.axiom/runs/`.
- Reference material to study (kept read-only and outside the skill package).
- An agent command for behavioral evals.

## Prerequisites
- Repository checkout with `skills/catalog.yaml` present.
- `python scripts/skill_pipeline.py --check` runs (it regenerates and validates derived files).

## Workflow
1. Find the home. Search the catalog and the matcher before creating anything.
   Extend an existing skill when it owns the same decision; create a new one only
   when no skill owns it, and get owner approval first.
2. Scope from concrete use cases. Collect the requests the skill must answer,
   including the near-miss requests it must decline.
3. Choose the shape. SKILL.md holds the decision surface; references hold depth;
   scripts hold deterministic checks; templates hold output skeletons.
4. Write the body as a procedure: ordered steps, decision rules, boundaries
   ("Not this skill"), and the evidence each step produces.
5. Write the description last, from the scoped use cases and near-misses.
6. Bundle resources: scripts must be stdlib-only unless a dependency is declared,
   deterministic, and exit with explicit codes. Remove unused files.
7. Evaluate: run realistic prompts against the skill and a baseline, grade only
   observable criteria, and inspect the failures.
8. Optimize the description on a held-out query set; keep the wording that
   generalizes rather than memorizing the training queries.
9. Validate and ship: pipeline check, targeted tests, then a local commit.

## Package Layout
```
skills/<skill-id>/
  SKILL.md          decision surface (frontmatter + procedure)
  manifest.yaml     machine-readable contract
  references/       depth, one level deep
  scripts/          deterministic checks and generators
  templates/        output skeletons
  checklists/       review gates
  tests/evals.json  evaluation cases
```
No README, CHANGELOG or QUICK_REFERENCE inside a skill: the catalog is the
index and `docs/` owns project documentation.

## Frontmatter Contract
- `name` equals the directory name, kebab-case.
- `description` states what the skill does and when it loads, with trigger
  phrases and near-misses. Keep it under the schema limit.
- The `axiom` block declares domain, lifecycle stages, standards identifiers
  (identifiers and clause numbers only), artifact types, MCP tools, risk level,
  review flag and safety criticality.
- `review_required: true` whenever the skill produces artifacts a human must
  accept.
- `version` is strict semver; bump it when content changes with
  `python scripts/bump_skill_versions.py`.

## Writing Rules
- Explain why a rule exists; do not shout MUST in caps.
- Match freedom to fragility: prose for open judgment, parameterized scripts for
  preferred patterns, fixed scripts for fragile sequences.
- Keep SKILL.md under 500 lines and references one level deep; put a table of
  contents in long references.
- State the boundary: what this skill is not responsible for and who owns it.
- Use an evidence vocabulary that never lets unknown masquerade as pass
  (for example PASS / FAIL / NOT RUN / INCOMPLETE).
- Zero-trace originality when adapting external practices: rewrite in Axiom
  terms and drop source names, file names, examples and author references.
- ASCII only in skill files; the pipeline enforces it.

## Eval Loop
- Write cases as realistic task briefs, not placeholders: vary hardware,
  versions, constraints and failure states. Cover happy path, edge cases and
  refusals.
- Grade observable behavior only: minimum length, required phrases, forbidden
  phrases, grouped alternatives. Never match exact prose.
- Run each case twice: with the skill and against a baseline without it. A case
  that passes both is non-discriminating and must be strengthened.
- A missing agent command or auth failure is blocked, never a pass.
- Run with `packages/eval/behavioral.py` (criteria in `packages/eval/criteria.py`)
  and keep the JSON report next to the run manifest.
- Inspect failures for flaky cases, ambiguous prompts and assertions that reward
  verbosity instead of judgment.

## Description Optimization
- Build about 20 realistic queries: 8-10 that should trigger the skill and 8-10
  near-misses that should not.
- Split 60/40 into train and test; iterate on train wording and select by test
  score so the description generalizes.
- Prefer precise task nouns and verbs over keyword stuffing; one clear trigger
  beats five vague ones.

## Tooling
- `scripts/bump_skill_versions.py` - bump the owning skill once per change.
- `scripts/package_skill.py` - deterministic single-file `.skill` archive.
- `scripts/build_skill_matcher.py` - regenerate the keyword matcher index
  (`packages/skills/matcher.py` scores and ranks skills).
- `packages/eval/behavioral.py`, `packages/eval/criteria.py` - behavioral evals.
- `scripts/check_links.py` - external link-rot check for markdown.
- `scripts/audit_instructions.py` - instruction bloat, duplication and dangling links.
- `scripts/skill_pipeline.py --check` - regenerate, validate and ASCII-check everything.
- `scripts/create_skill.py`, `scripts/upgrade_skill.py` - scaffold and maturity upgrades.

## Deliverables
- Run report + manifest under `.axiom/runs/`.
- Created or updated skill files (SKILL.md, manifest, references, scripts, evals).
- Eval report JSON with per-case status and the baseline comparison.

## Acceptance Criteria
- The pipeline check passes and the skill tree is ASCII-clean.
- The skill's own `scripts/validate.py` passes for produced artifacts.
- The matcher ranks the skill for representative tasks and not for unrelated ones.
- Eval cases are observable, discriminating against the baseline, and free of
  non-deterministic assertions.

## Acceptance
- Same gates as above, machine-checkable.

## Validation Procedure
- `python scripts/skill_pipeline.py --check`
- `python -m pytest -q tests/test_skill_framework.py tests/test_skills_packaging.py`
- `python -m axiom_cli repo validate`

## Common Failure Modes
- Duplicating an existing skill instead of extending it.
- A description that never triggers, or triggers on everything.
- Assertions that reward exact wording or verbosity.
- Reference files that are promised but never added.
- Copying external text with source traces instead of writing the practice anew.
- Claiming a skill works from a build log instead of an eval run.

## Guardrails
- No secrets, no shell or network in bundled scripts by default.
- Never claim compliance or certification from a heuristic check.
- Owner approval is required before creating a new skill.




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
