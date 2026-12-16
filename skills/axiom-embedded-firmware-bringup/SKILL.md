---
name: axiom-embedded-firmware-bringup
title: Embedded Firmware Bring-up
description: >
  Brings up firmware on a new MCU/board (clock, memory, drivers, bootloader
  handoff) with a deterministic checklist. Use when embedded firmware bringup
  tasks arise in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, bare-metal]

axiom:
  dotted_name: axiom.platform.embedded.firmware.bringup
  domain: platform
  subdomain: bringup
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [bringup]

  related_skills: []

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [bring-up checklist, bring-up report]
  mcp_tools: [run_skill, validate_skill]

  risk_level: medium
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
---
# Axiom Embedded Firmware Bring-up

## Purpose
Brings up firmware on a new MCU/board (clock, memory, drivers, bootloader handoff) with a deterministic checklist.

Scope: bringup (platform). Maturity: experimental. This skill is original AxiomEmbedded content.

## When to Use
- The project needs the embedded firmware bring-up engineering workflow.
- Inputs listed below are available.

## When Not to Use
- As a substitute for qualified safety/security certification review.
- When the required inputs are absent (record the gap instead of inventing data).

## Required Inputs
- Repository path and target file list.
- User objective and constraints.
- Domain artifacts for bringup (see skill references/).

## Optional Inputs
- Existing reports, prior run manifests, tool availability notes.

## Prerequisites
- `axiom doctor --skip-tests` green; relevant base skills loaded.
- The exact target identity is known or explicitly unknown (never guessed from a similar board).

## Target Identity and Resolution Envelope

Resolve the exact target before writing code or quoting limits: exact part,
board revision, module suffix, flash/RAM population, core, framework, and
toolchain version.

```yaml
resolution_status: resolved | needs-disambiguation | unsupported | profile-gap
target:
  exact_part: <part or unknown>
  board_revision: <revision or unknown>
  module_suffix: <suffix or unknown>
  flash_ram: <population or unknown>
  core: <core or unknown>
  framework: <framework and version or unknown>
required_disambiguators: []
evidence:
  physical_status: unverified
```

- `resolved`: exactly one target matches every required field.
- `needs-disambiguation`: several candidates match, or a required field is
  missing; stop and ask.
- `unsupported`: no matching target; do not derive support from a similar
  board.
- `profile-gap`: the target is known but a required fact is undocumented;
  record the gap and keep dependent claims unknown.

The envelope is a routing record. `physical_status` stays `unverified` until a
measurement, photo, or log from the unit exists.

## Pin and Peripheral Contract

- One owner per pin. Table columns: logical id, GPIO, direction, bus, voltage
  domain, pull state, owner.
- Reserved, strapping, flash, USB, ADC2, and input-only pins are constraints,
  not suggestions. A strapping pin used as an output is a boot-failure
  candidate.
- Check level compatibility in both directions before connecting anything.
- Budget current per pin, per port group, per regulator, and for the board
  aggregate; the aggregate limit is smaller than the sum of pin limits.
- A pin declaration without an exact-board source is an assumption and is
  labeled as one.

## Execution Workflow

Follow the stages in order. Each stage records its evidence and blocks the next
until it passes or an explicit deviation is approved.

1. **Resolve the target.** Fill the resolution envelope. A marketing family, a
   clone, or a carrier board is not an exact match.
2. **Collect the pin and peripheral contract.** Pin-ownership table from the
   exact-board documentation; mark reserved and risky pins; record every
   unknown as an open question.
3. **Establish a minimal boot.** Power with a current limit, confirm rails,
   read the reset reason and boot identity from firmware over the debug or
   console path, and prove the programming path writes, verifies, and reads
   back the image hash.
4. **Bring up the core platform.** Clock tree (source, PLL, dividers, measured
   frequencies), tick and timebase, memory map (flash, RAM, stack, heap, linker
   regions), watchdog, and fault handlers.
5. **Bring up drivers one at a time.** GPIO, console UART, timer, then each bus
   with a datasheet-defined transaction before its driver, then DMA.
6. **Integrate the bootloader handoff.** Image slots, vector table, jump
   conditions, and the rollback/recovery path; verify the handoff on the
   target, not only in the debugger.
7. **Harden.** Fault injection (brownout, watchdog, corrupted image), power
   loss during flash write, stack high-water, and error paths.
8. **Validate and record.** Run `scripts/` and `checklists/`, attach logs and
   captures, and produce the bring-up report with assumptions, gaps, and
   deviations.

## Datasheet Facts and Register Hygiene

- Every register, address, reset value, limit, or timing is recorded with the
  document revision and page/section.
- Typical is not a limit; an absolute maximum is not an operating point; an
  application note is not a guaranteed condition.
- Do not guess register fields or APIs. If the document does not state it,
  mark it unknown and use a read-only experiment to observe it.
- Keep MCU electrical limits separate from regulator, connector, total-GPIO,
  radio peak, and external-load limits.

## Programming Path and Boot Identity

- The production programming method writes, verifies, and reads back the
  image hash; record programmer, option bytes/fuses, and protection state.
- Boot identity comes from firmware (name, version, build hash, reset reason).
  A heartbeat LED or a debugger stop is not identity.
- Serialization (unit id) is written once, read back, and stored outside the
  firmware source. A provisioning jig logs the unit id and result, never
  private key material.

## Bus and Peripheral Checkout

- Use the minimal transaction the datasheet defines; compare expected versus
  observed byte order, framing, and timeout.
- I2C order: power at the device pin -> pull-ups versus capacitance and clock
  -> address and strap pins -> wiring and ground -> bus recovery by clock
  pulses -> driver.
- A scanner that finds an address is not a working device; a library failure
  is not proof the device is dead.
- For DMA check buffer lifetime, alignment, cache coherency, completion/error
  handling, and concurrent ownership before adding delays.

## Evidence Vocabulary

- MEASURED: a number from the target or an instrument, with tool and date.
- DATASHEET: a number from a cited document, with page and revision.
- DESIGN: a planned value or calculation, not yet observed.
- NOT RUN: no attempt; state why.
- BLOCKED: attempted, but the prerequisite failed.
- UNVERIFIED: evidence is missing or contradictory.

Only MEASURED evidence can close a target gate. A build, a compile pass, or a
debugger session is not target behavior evidence.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Prefer explicit configuration over invented defaults; flag every assumption.
- Stop at the first unexplained measurement; do not build the next stage on it.
- A marketing family, a pin-compatible clone, or a carrier board is not an
  exact match; resolve the exact target first.
- Typical is not a limit; absolute maximum is not an operating point.
- One variable at a time; a change that fixes two symptoms at once hides one
  of them.
- Never record NOT RUN or BLOCKED as PASS.
- Safety/security-relevant outputs require human review (review_required: true).

## Workflow
Follow the Execution Workflow stages; record per-step evidence in the run
manifest.

## Deliverables
- Run report under `.axiom/runs/<timestamp>/axiom-embedded-firmware-bringup/`.
- Resolution envelope and pin/peripheral contract for the exact target.
- Stage evidence: reset reason, boot identity, image hash read-back, clock and
  memory results, per-driver transactions, and DMA checks where used.
- Open-question list with owner and blocking status.
- Skill-specific artifacts listed in catalog outputs.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.
- Every stage carries MEASURED evidence or an approved deviation.
- No claim borrows a limit or pin map from a similar board.
- Open questions are listed; none is silently closed by an assumption.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-embedded-firmware-bringup`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Missing inputs invented instead of flagged -> require explicit inputs.
- Unreviewed safety/security output merged -> block at review gate.
- "It compiles" treated as bring-up proof -> require target evidence.
- Limits or pin maps borrowed from a similar board -> resolve the exact target.
- Programming reported without a read-back hash -> verify and read back.
- Delays added around a DMA bug -> fix lifetime, alignment, coherency, and
  completion first.
- A scanner finding an address treated as a working device -> run a minimal
  datasheet transaction.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.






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
- Authoritative standard identifiers listed in catalog; landing URLs only, no normative text.
