---
name: axiom-debugging-wizard
title: Debugging Wizard
description: >
  Entry workflow that routes embedded debugging requests to the canonical
  debugging standard, selects compiler/toolchain, probe/debugger,
  observation/bus and fix/verify subgroups, and plans evidence-led execution.
  Use when a request asks to reproduce, build, flash, observe, diagnose, fix,
  update or verify an embedded project.
version: 1.3.0
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.all.debugging.wizard
  domain: all
  subdomain: all
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [debugging, wizard, router, embedded, toolchain, probe, verification]

  related_skills: [debugging]
  checklists: [checklists/review.yaml]
  templates: [templates/artifact.template.md]
  scripts: [scripts/validate.py]

  lifecycle: [discover, plan, implement, verify, evidence]
  standards: [IEEE 1044, Arm CoreSight]
  standard_ids: []
  artifact_types: [report, manifest]
  mcp_tools: []

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [repository path, objective, constraints, target and tool context]
  outputs: [run report, run manifest, routing plan]
  required_tools: []
  optional_tools: []
---
# Axiom Debugging Wizard

This skill is original AxiomEmbedded content. It is the thin entry and
orchestration workflow for embedded debugging. It normalizes a request, selects
subgroups and delegates detailed tool matrices, observation methods, fault
playbooks and validation to the canonical `debugging` skill.

## Purpose

Turn an unstructured embedded troubleshooting request into a safe, explicit
routing plan that a builder can execute and a reviewer can verify. This skill
does not duplicate the full standard: it selects the route, records required
context and evidence gates, then hands off to `debugging`.

Canonical method: `skills/debugging/SKILL.md`. Tool references live under
`skills/debugging/references/`, and artifacts use the debugging record template.

## When to Use

- A user requests debugging, observation, build repair, update, refactor or
  verification of embedded projects without naming the exact tools.
- Several possible toolchains, probes or buses could apply and the route must
  be normalized before action.
- A request needs a concise plan with missing-input questions, subgroup
  selection, evidence plan, fix/update plan and verification gates.

## When Not to Use

- As a replacement for the canonical `debugging` standard when executing deep
  tool workflows; delegate instead.
- For product cybersecurity authorization, functional-safety assessment,
  release baselines or safety approval; use the relevant governance skill and
  human approver.
- To guess a project, preset, board, probe or bus context that is ambiguous.

## Required Inputs

- Repository path or project files and the objective.
- Observed failure, reproduction condition or requested change/update.
- Target context: board, SoC/MCU, interface, probe/toolchain if known.
- Authorized scope, safety limits and acceptance criteria.

## Optional Inputs

- Existing build log, debug record, core/register dump, serial/trace/CAN
  capture, pcap or manifest.
- Known-good revision, baseline image hash and prior investigation notes.

## Prerequisites

- `debugging` skill available for canonical subgroup references, tool
  matrices, fault playbooks and the validator.
- Project/tool discovery commands are read-only until scope is confirmed.
- No destructive flash, erase or production-device action without explicit
  authorization.

## Request Intake

Normalize the request into one sentence containing: target, action, symptom
or desired change, evidence available and scope boundary.

| Field | Example | Missing-input action |
|---|---|---|
| objective | fix HardFault after watchdog reset | ask for observable failure |
| target | STM32H7 board, J-Link SWD | ask for board/interface when needed |
| project | CMake preset debug-gcc | discover or ask for exact preset |
| scope | authorized bench target only | require authorized scope before action |
| acceptance | original repro plus regression suite pass | ask or propose criteria |

Intake rules:
1. Ask one concise question for missing critical context; never invent it.
2. If multiple projects, presets, targets or probes match, list candidates
   and require an explicit selection.
3. Unsafe or unauthorized requests return a boundary notice and stop.
4. Preserve user constraints and existing user changes; no out-of-scope edits.

## Subgroup Selection

| Request category | Select subgroup | Delegate to `debugging` reference |
|---|---|---|
| reproduce | SG-OBSERVE, SG-PROBE | request-router, observation-and-bus-tools |
| diagnose | SG-PROBE, SG-OBSERVE, SG-FIX | fault-playbooks, probe-and-debugger-matrix |
| build | SG-BUILD, SG-FIX | toolchain-matrix |
| observe | SG-OBSERVE | observation-and-bus-tools |
| fix or update | SG-BUILD, SG-PROBE, SG-OBSERVE, SG-FIX | fault-playbooks, toolchain-matrix |
| verify | SG-OBSERVE, SG-FIX | request-router, fault-playbooks |
| report | SG-FIX | templates/artifact.template.md |

Selection rules:
- Build failure before probe attachment; valid image and symbols first.
- Unknown fault/reset cause requires register evidence before source changes.
- Bus or network symptom checks physical layer before protocol decode.
- Missing probe/tool context triggers discovery before any target contact.
- Any boundary trigger stops routing and requests authorized scope.

## Evidence Plan

Record before execution:

- Baseline: revision, build command, tool versions, image hash and known-good
  behavior.
- Observed evidence: fault/reset registers, serial/trace/CAN/Ethernet capture
  with timestamp source, filters and bounds.
- Discriminating experiment: one hypothesis, expected observation, stop
  conditions and safety checks.
- Evidence handling: raw files hashed, decoded views separate, secrets redacted
  and stored under the authorized run directory.

## Execution Workflow

1. **Intake.** Normalize request, identify request category and boundary.
2. **Route.** Select subgroups, playbooks, required inputs and next actions;
   use `debugging/scripts/route_debug_request.py` when helpful.
3. **Discover.** Verify project/toolchain/probe/interface and versions using
   read-only discovery; stop on ambiguity or missing prerequisite.
4. **Plan.** Produce Evidence Plan, Fix or Update Plan and acceptance criteria.
5. **Execute via canonical skill.** Apply `debugging` toolchain, probe,
   observation, fault playbook and validation methods; capture evidence.
6. **Fix/update.** Minimal change or controlled update with rollback; one
   variable at a time; record deviations and safety review.
7. **Verify.** Re-run original reproduction, negative cases, regression suite,
   size/timing/reset checks and validator.
8. **Report.** Complete the artifact, run manifest, reviewer sign-off and hand
   off canonical validation.

## Tool Invocations

- `run_skill` dry-run first where MCP tools are available; `validate_skill`
  gates acceptance.
- `python skills/debugging/scripts/route_debug_request.py "<request>"`
  for deterministic routing; `python skills/debugging/scripts/validate.py
  <debug-record.md>` validates the final record.
- `python skills/axiom-debugging-wizard/scripts/validate.py <artifact.md>`
  validates the routing plan.
- Discovery commands only before authorization; destructive operations require
  explicit approval.

## Decision Rules

- Refuse unsafe, unauthorized or production-device actions immediately.
- Do not duplicate detailed tool procedures; delegate to `debugging`.
- If objective, target or scope is missing, ask before acting.
- If a requested change conflicts with evidence, report the conflict rather
  than forcing the fix.
- If a test cannot run, record why and the residual risk; never invent results.

## Workflow

Intake -> route -> discover -> evidence plan -> execute via `debugging` ->
fix/update -> verify -> report. Every step records inputs, outputs and gates.

## Deliverables

- Routing/execution artifact covering Request Intake, Subgroup Selection,
  Evidence Plan, Fix or Update Plan, Verification, Deliverables, Acceptance
  Criteria and Acceptance.
- Run manifest with target, tools, commands, hashes, evidence, reviewer and
  open risks.
- Reference to canonical `debugging` records and any patch/update artifacts.

## Acceptance Criteria

- Request normalized; missing inputs requested or resolved by discovery.
- Selected subgroups and canonical references recorded without ambiguity.
- Evidence plan and fix/update plan meet canonical `debugging` rules.
- Verification passed or residual risk explicitly recorded and reviewed.
- `scripts/validate.py` passes and independent review is documented.

## Acceptance

- Routing artifact passes validator and checklist, canonical debugging record
  passes its validator, and reviewer approves scope, evidence and verification.

## Validation Procedure

1. Run `python skills/axiom-debugging-wizard/scripts/validate.py <artifact>`.
2. Confirm canonical `debugging` record passes its `validate.py`.
3. Run `python scripts/validate_skills.py --skill axiom-debugging-wizard`.
4. Check `checklists/review.yaml`, evidence hashes and reviewer sign-off.

## Common Failure Modes

- Acting on an ambiguous project/preset/probe instead of asking.
- Skipping read-only tool discovery or version recording.
- Duplicating or diverging from the canonical `debugging` method.
- Jumping to a code fix before capturing fault/reset/bus evidence.
- Treating a boundary request as ordinary debugging.

## Guardrails

- Authorized scope only; no unsafe, destructive or production actions without
  explicit approval.
- No secrets or personal data in artifacts; redact before sharing.
- Do not bypass safety interlocks, security lifecycle locks or watchdogs.
- Do not claim certification or standards compliance from this workflow.

## References

- `skills/debugging/SKILL.md`: canonical embedded debugging standard.
- `skills/debugging/references/request-router.md` and
  `skills/debugging/references/fault-playbooks.md`.
- `references/overview.md`: wizard routing guide.
- `checklists/review.yaml`: review gates.

## Copyright-safe standards references

No normative text from any standard is reproduced. Only identifiers, clause
numbers, applicability metadata and project-authored interpretations are
stored; verify against the cited edition.

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| dbg-wiz-anomaly-taxonomy | IEEE 1044-2009 anomaly taxonomy identifiers | LOW |
| dbg-wiz-trace-identifiers | Arm CoreSight ETM/ITM architecture identifiers | LOW |
| dbg-wiz-delegate-canonical | AxiomEmbedded canonical debugging rule | HIGH |
| dbg-wiz-no-unsupported-claim | AxiomEmbedded verification rule | HIGH |

## Impact tiers

| Impact tier | Meaning | Typical handling |
|---|---|---|
| CRITICAL | Safety/security-critical; release blocker; core/evidence zone | Human approval required; no autonomous AI action |
| HIGH | Major correctness or compliance impact | Reviewed change; evidence required |
| MEDIUM | Moderate impact | Standard review |
| LOW | Minor or advisory | Batched review acceptable |

### Rule impact assignments

| Rule ID | Impact tier |
|---|---|
| dbg-wiz-anomaly-taxonomy | LOW |
| dbg-wiz-trace-identifiers | LOW |
| dbg-wiz-delegate-canonical | HIGH |
| dbg-wiz-no-unsupported-claim | HIGH |

## Deviation management

Any deviation from this workflow or the canonical `debugging` standard is
recorded with Rule ID, reason, file/location, approver and date as a
first-class artifact. Deviations never bypass safety/security gates.

## Builder + reviewer pairing

The builder routes and executes work; an independent reviewer checks scope,
subgroup selection, evidence, canonical delegation and verification before
acceptance.

## Three-zone autonomy

- Core / evidence zone: safety/security-critical code, release baselines and
  certified artifacts require human approval; AI does not act autonomously.
- Gray zone: architecture, safety-impacting fixes and verification config need
  human decision before acceptance.
- Non-critical zone: notes, helper docs and low-risk refactors may proceed
  autonomously with post-review.
