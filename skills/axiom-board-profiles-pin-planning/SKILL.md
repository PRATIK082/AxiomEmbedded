---
name: axiom-board-profiles-pin-planning
title: Board Profile Resolution and Pin Planning
description: >
  Resolves an exact board identity (part, board revision, module suffix,
  memory population) against a board profile registry before any pin is
  assigned, disambiguates variants with recorded evidence, and emits a
  machine-readable resolution envelope plus a pin-ownership plan with
  voltage-domain and current budgets per pin, port and regulator. Use when
  starting firmware bring-up, porting a driver to a new board variant,
  reviewing a pin map, or when two boards share a part number but differ in
  revision, module suffix or fitted memory. Not for schematic capture or
  PCB layout sign-off.
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [generic-embedded]
platforms: [mcu, mpu]
axiom:
  activity: architecture
  dotted_name: axiom.generic-embedded.board.profiles.pin.planning
  domain: generic-embedded
  subdomain: generic-embedded
  category: design
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: [axiom-hw-interface-control, axiom-embedded-firmware-bringup, axiom-peripheral-timers, axiom-hardware-aware-checks]
  checklists: [checklists/review.yaml]
  templates: [templates/pin-plan.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, design, implement, verify]
  standards: []
  artifact_types: [board profile registry, resolution envelope, pin-ownership plan]
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [board identity evidence, board profile registry, peripheral requirements]
  outputs: [resolution envelope, pin-ownership plan, voltage and current budget]
  required_tools: []
  optional_tools: []
---
# Board Profile Resolution and Pin Planning

## Purpose

A pin assignment is only meaningful for one exact board identity. Two units
that share a part number can differ in board revision, module suffix, or
fitted memory, and each difference can move, remove, or claim pins. This
skill resolves identity first, records the result in a machine-readable
envelope, and only then produces a pin-ownership plan with voltage-domain
and current budgets.

## When to Use

- Starting firmware bring-up on a board or a new variant of it.
- Porting a driver or pin map between board revisions.
- Reviewing a pin map before adding a peripheral or a load.
- A silkscreen, boot banner, or report suggests the unit may not match the
  profile the firmware assumes.
- Two candidate boards share a part number and one profile must be chosen.

Near-miss triggers:
- Only bench instrument addressing: use the bench hardware abstraction skill.
- Pins are known and the question is timer channel math: use the peripheral timer skill.
- Schematic correctness without firmware pin use: electrical design review owns it.

## When Not to Use

- Schematic capture, PCB layout, or electrical sign-off.
- MCU or module selection for a new design; that is an architecture decision.
- Any case where identity evidence cannot be observed and no profile exists:
  report a profile gap and stop; never invent a pin map.

## Required Inputs

- Identity evidence from the unit or its documentation: part marking, board
  revision, module suffix, fitted memory devices.
- A board profile registry, or explicit permission to extend one.
- Peripheral requirements: intended functions, buses, and external loads.

## Optional Inputs

- Schematic page references and connector tables.
- Prior pin maps, errata notes, and scope or logic-analyzer captures.
- Existing firmware pin definitions to compare against the plan.
- Ambient and junction temperature assumptions for derating.

## Prerequisites

- The registry is versioned and readable, and its revision is recorded.
- Every identity field has a stated source (silkscreen, marking, descriptor,
  EEPROM dump, documentation).
- The task states whether the plan is for bring-up, review, or budget
  analysis, because that changes the required evidence depth.
- A human reviewer is available for ambiguous or gap resolutions.

## Board Identity Contract

Resolution is exact-match over the identity tuple. Every member is
mandatory; a missing member makes the identity incomplete, not "probably
fine".

| Field | Meaning | Example | Wrong behavior |
|---|---|---|---|
| part | Exact orderable MCU or module part, not the family | ABC1234-QFAA | Matching only the family prefix |
| board_revision | Assembly revision, including rework letters | B2 | Assuming rev A |
| module_suffix | Module variant suffix that changes pins or antenna | -A1 | Treating the suffix as cosmetic |
| memory_population | Fitted external memory type and size, or none | {psram_mb: 8, flash_mb: 16} | Ignoring a fitted device that claims pins |

A profile may declare additional disambiguators (USB descriptor,
identification EEPROM layout, bootloader banner). They extend the tuple;
they never replace a mandatory member.

## Registry and Index Shape

The registry stores one profile per exact identity. The index is derived
from the registry, never hand-maintained, so an index entry cannot drift
from the profile it points to.

```yaml
registry_version: 3
board_profiles:
  - profile_id: sensor-node-b2-a1-8m
    identity: {part: ABC1234-QFAA, board_revision: B2, module_suffix: -A1,
               memory_population: {psram_mb: 8, flash_mb: 16}}
    disambiguators: {usb_vid_pid: "1a2b:0007", silkscreen: "SENSOR-NODE-B2",
                     id_eeprom: {address: 0x50, magic: "SN-B2"}}
    pin_disclaimers: [{pins: [P0.10, P0.11], claimed_by: external_psram_cs}]
    source: {kind: schematic_and_unit_marking, revision: "2026-11-02"}
```

Index rules:
- The index key is the full identity tuple serialized canonically.
- Every disambiguator value maps to the profile ids that declare it.
- Aliases require written proof of equivalence stored next to the alias.
- A profile with no source reference is rejected at review.

## Variant Disambiguation

Run the algorithm in order and never skip to a guess:

1. Normalize evidence: trim, unify case, one memory unit, source per field.
2. Apply hard filters on the mandatory identity members.
3. Apply soft disambiguators only to survivors; record matches and conflicts.
4. Exactly one survivor: status resolved.
5. Zero survivors in a known family: status profile-gap.
6. More than one survivor: status needs-disambiguation with one concrete
   question per remaining difference.
7. Unknown, unsupported, or retired part: status unsupported.

Ties are never broken by "most likely", by recency, or by registry order.

## Resolution Envelope

Emit the envelope before any pin work. It is the contract the rest of the
task depends on.

```yaml
resolution:
  status: resolved | needs-disambiguation | unsupported | profile-gap
  profile_id: sensor-node-b2-a1-8m
  registry_version: 3
  identity_evidence:
    part: {value: ABC1234-QFAA, source: marking, confidence: high}
    board_revision: {value: B2, source: silkscreen, confidence: medium}
    module_suffix: {value: "-A1", source: unit_label, confidence: medium}
    memory_population: {value: {psram_mb: 8, flash_mb: 16},
                        source: chip_marks, confidence: high}
  candidates: []
  questions: []
  physical_status: unverified
```

Status semantics:
- resolved: one exact profile matched. Proceed, but keep physical_status
  unverified until the actual unit is checked.
- needs-disambiguation: stop. Ask the questions; do not allocate pins.
- unsupported: stop and escalate; the board is outside the registry scope.
- profile-gap: stop. Draft a profile from observed evidence, mark unknown
  fields explicitly, and request review before use.

physical_status is unverified by construction: registry resolution is a
documentary conclusion, not a measurement of the board in hand. It changes
only after an on-unit check (silkscreen, identification EEPROM, descriptor
read) is recorded with date and observer.

## Pin-Ownership Plan

Every pin has exactly one owner. A shared bus belongs to the bus owner, not
to each device on it.

```yaml
pins:
  - pin: P0.05
    owner: i2c0
    function: i2c0_sda
    alternates: [gpio, spi0_mosi]
    voltage_domain: VDDIO_3V3
    electrical: {direction: bidirectional, drive_ma: 2,
                 pull: {kind: external, ohm: 4700}, absolute_max_mv: [-300, 3600],
                 current_budget_ma: 1.2, external_load_ma: 0.8}
ports:
  - {port: P0, domain: VDDIO_3V3, sum_limit_ma: 60, allocated_ma: 18.4}
regulators:
  - {rail: VDDIO_3V3, source: buck1, rated_ma: 300, allocated_ma: 142,
     derated_limit_ma: 240}
```

Rules:
- Reserved pins are declared before allocation: debug, boot and strapping,
  reset, watchdog, oscillator, and anything the profile marks reserved.
- Exclusive functions have one owner across the whole plan.
- A pin may not appear in two entries, even with different owners.
- Every entry names its voltage domain and its current contributors.

## Voltage-Domain and Current Budgets

Domains:
- One row per rail: nominal, min, max, source regulator, total limit, and
  allocated current.
- A pin is never driven above its own domain maximum, whatever another rail
  on the board can tolerate.
- 5 V tolerance applies only when the profile records it for that exact
  pin; a family datasheet is not evidence.
- Level shifters are loads on both rails and appear in both budgets.

Current:
- Per pin: drive current plus external load plus leakage.
- Per port: the sum of pin currents stays under the port limit.
- Per regulator: port sums plus device quiescent currents stay under the
  temperature-derated limit.
- Keep at least 20 percent headroom at maximum load; use efficiency at the
  actual load current, and keep the sleep budget separate.

Check formulas:
- allocated_rail = sum(port allocated) + sum(device quiescent)
- margin = derated_limit - allocated_rail
- pass when margin >= 0 and every port is under its own limit

## Execution Workflow

1. Restate the task: board, unit count, peripherals, and evidence depth.
2. Collect identity evidence with a source and confidence per field.
3. Normalize evidence into the canonical identity tuple.
4. Query the registry index; apply hard filters, then soft disambiguators.
5. Emit the resolution envelope; stop and ask if the status is not resolved.
6. Load the profile: reserved pins, disclaimers, and voltage domains.
7. Allocate pins function by function with one owner and recorded alternates.
8. Detect conflicts: double ownership, alternate clash, timer clash,
   reserved pin use, domain mismatch.
9. Build the current budget per pin, port, and regulator with margins.
10. Validate structurally and against the profile, then deliver envelope,
    plan, and open questions.

## Tool Invocations

No MCP tool is required; `axiom.mcp_tools` is empty. The procedure runs with
local tools and this skill's companion validator.

- File tools read the board profile registry and identity evidence from the
  repository; never edit another board profile to make a board fit.
- `python scripts/validate.py` (no arguments): self-check of this skill
  package (required sections, companion files, ASCII).
- `python scripts/validate.py <artifact>`: section and marker check for one
  envelope or pin plan; run it before human review.
- `checklists/review.yaml`: gate list for the reviewer; each gate needs a
  recorded result.

## Decision Rules

- Identity before pins; an unresolved identity blocks all pin work.
- Exact match only; a family prefix is never a match.
- Missing evidence is a question, not an assumption.
- A profile gap is a deliverable (draft profile plus review request), not a
  reason to improvise.
- Reserved pins stay reserved unless a written, reviewed exception exists.
- Budget failures are fixed by reducing load or changing hardware, never by
  editing the limit.
- Physical status stays unverified until an on-unit check is recorded.

## Checklists

- Identity: exact orderable part, revision with rework, module suffix, memory population, source per field.
- Registry: version recorded, profile source present, index derived, aliases proven.
- Resolution: valid status, one candidate when resolved, concrete questions when ambiguous, physical status unverified or dated.
- Pin plan: one owner per pin, reserved pins excepted in writing, alternates and domain recorded.
- Budget: external loads counted, port sums under limits, regulator derated, sleep budget separate.

## Deliverables

- Resolution envelope (YAML) with status and evidence sources.
- Pin-ownership plan (YAML) with per-pin electrical data.
- Voltage-domain and current-budget tables with margins.
- Open-questions list, plus a draft profile with unknown fields marked when
  the status is profile-gap.

## Acceptance Criteria

- Envelope status is resolved and every pin is owned exactly once.
- No pin exceeds its domain maximum and no port or regulator is over
  budget, with the margin shown.
- Every profile field used has a source; assumptions are listed as questions.
- A reviewer can reproduce the resolution from the recorded evidence alone.

## Validation Procedure

1. Structural: required envelope keys exist and the status enum is valid.
2. Identity: re-derive the tuple and confirm it selects exactly one profile.
3. Pin plan: assert one owner per pin, no reserved pin use, no duplicate
   function owners.
4. Budget: recompute each sum and margin; assert non-negative margins and
   port limits.
5. Cross-check: every assigned function exists in the selected profile.
6. Physical: record the on-unit check before bench use; until then the plan
   is documentary only.
7. Human review for ambiguity, gaps, or any exception.

## Common Failure Modes

- Matching the MCU family prefix and ignoring board revision.
- Treating the module suffix as cosmetic when it changes pin exposure.
- Ignoring fitted external memory that claims GPIOs.
- Copying a sibling board profile without re-running disambiguation.
- Assigning one pin to two peripherals through alternate functions.
- Forgetting pull-ups, LEDs, or level shifters in the port sum.
- Using the regulator 25 deg C rating as the budget.
- Reporting a registry match as a physical verification.

## Guardrails

- No secrets in profiles or plans; use placeholders for identifiers.
- No invented pin data: unknown stays unknown and is listed as a question.
- No edits to another board profile to make this board fit.
- No physical claim without a recorded on-unit check.
- Never claim certification or compliance from this heuristic plan.

## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts, evidence records, safety-critical code. AI must not modify these without an explicit human-approved change request.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; a human decides and approves each step. Includes architecture, requirements, and configuration that affects verification.
- **Non-critical zone** (AI unrestricted): documentation, examples, generated scaffolding, and low-risk refactors, subject to review.

## Copyright-safe standards references

Only standard identifiers, clause numbers, applicability metadata, and
project-authored interpretations are stored. Normative text is never
reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| BP-1 | (none declared) | MEDIUM |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety or security critical; human approval and impact assessment required |
| HIGH | Significant impact; review required |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

All rules in this skill default to MEDIUM unless the rule map marks them
HIGH or CRITICAL.

## Deviation management

Record every deviation as a first-class artifact with: Rule ID, reason,
file or location, approver, and date. CRITICAL-rule deviations require
safety-lead approval and an impact assessment. A deviation is never
recorded only as a code comment.

## References

- `references/overview.md`: scope, companion map, and standards policy.
- `references/envelope-schema.md`: status semantics, identity tuple, budget
  formulas, ownership rules.
- `scripts/validate.py`: package self-check and artifact validation.
- `checklists/review.yaml`: review gates.
- `templates/pin-plan.template.md`: envelope and pin-plan template.
- `tests/evals.json`: evaluation scenarios.
- Standards: none declared; identifiers and project-authored interpretations
  only, never normative text.
