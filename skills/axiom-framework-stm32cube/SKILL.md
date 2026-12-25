---
name: axiom-framework-stm32cube
title: STM32Cube Firmware Engineering
description: >
  Engineering procedure for STM32 projects generated with STM32CubeMX or
  STM32CubeIDE and built on the HAL or LL drivers. Covers .ioc ownership and
  regeneration discipline, USER CODE section hygiene, clock-tree verification,
  implemented NVIC priority bits, DMA and cache coherency, startup and linker
  file control, and exact-part verification. Use when a project ships a .ioc,
  regenerates Cube code, or debugs Cube-generated firmware. Not for non-ST
  targets, and not for STM32 projects that bypass the code generator entirely
  (near-miss: register-level or RTOS-based builds with no .ioc file).
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu]
axiom:
  dotted_name: axiom.platform.framework.stm32cube
  domain: all
  subdomain: all
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/ioc-change-record.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, implement, verify, evidence]
  standards: []
  artifact_types:
  - .ioc project
  - generated peripheral init
  - linker script
  - clock configuration record
  - bring-up report
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs:
  - exact MCU part number and package
  - .ioc project file
  - board schematic and oscillator values
  - pin and peripheral requirements
  - toolchain and firmware package versions
  outputs:
  - updated .ioc and regenerated project diff
  - clock and pin budget record
  - startup and linker configuration
  - bring-up test report
  required_tools: []
  optional_tools: []
---
# STM32Cube Firmware Engineering

## Purpose

STM32CubeMX and STM32CubeIDE generate peripheral initialization, clock setup,
interrupt wiring, startup code, and linker scripts for STM32 projects. The
generated tree looks like ordinary source, is regenerated on demand, and
silently reasserts generator defaults over local edits. This skill keeps the
.ioc file as the single source of truth, makes every regeneration a reviewable
change, and verifies the parts the generator cannot know: exact silicon
identity, clock feasibility, interrupt-priority semantics, DMA and cache
interaction, and memory placement.

## When to Use

- A repository contains a .ioc file or a CubeMX/CubeIDE-generated project.
- Pin muxing, peripheral initialization, clock tree, or NVIC setup must change.
- Behavior differs between a developer board and the production part.
- DMA transfers are corrupt, intermittent, or fail only with caches enabled.
- A bootloader offset, custom linker script, or second boot stage is involved.
- Bring-up needs evidence that the generated configuration matches the
  schematic and the exact device.

## When Not to Use

- Non-ST microcontrollers.
- STM32 projects that never use the code generator (no .ioc, hand-written
  register or driver layers) - use the generic firmware bring-up procedure.
- As a replacement for the exact device reference manual and datasheet.
- As certification evidence: a clean checklist does not prove functional
  safety or security.

## Required Inputs

- Exact MCU order code, package, flash/RAM size, and silicon revision.
- The .ioc file plus the STM32Cube firmware package version (for example
  FW_F4 V1.28.0) and the CubeMX/CubeIDE version that produced the tree.
- Board schematic with crystal/oscillator frequency, supply rails, and the
  pin-to-function map.
- Pin, peripheral, DMA, and interrupt requirements for the feature.
- Toolchain identity: compiler version, startup file, linker script origin.

## Optional Inputs

- Existing clock budget, pin budget, and priority budget records.
- Bootloader memory map and application offset.
- Cache and MPU policy for the target family.
- Errata sheet excerpts relevant to the peripherals in use.
- Prior bring-up logs and failure reports.

## Prerequisites

- A clean git tree; every generated change can be diffed.
- The exact device reference manual, datasheet, and errata at hand.
- The project builds and flashes unmodified before any change.
- The firmware package version is pinned in the repository, not resolved
  from whatever is installed locally.

## Execution Workflow

1. Freeze identity. Record the exact part (for example STM32F407VGT6), package,
   flash/RAM size, silicon revision, CubeMX version, firmware package version,
   and compiler version. Confirm the .ioc declares the same device: family,
   name, and package fields must map to the physical board. A project
   generated for a sibling part compiles and runs until a missing peripheral
   or smaller memory region is touched.
2. Take ownership of the .ioc. Treat it as source: commit it, review it, and
   never let a developer's local regeneration drift from the repository. If
   the .ioc is missing, stop and recover it from a known-good build before
   editing generated code.
3. Plan the .ioc change. Write the intent first (pins, modes, clock source,
   IRQ priorities, DMA requests). Change the .ioc through the GUI or a
   deliberate text edit, then inspect the raw diff before generating.
4. Regenerate into the working tree and review the full diff. Generated files
   must change only where the .ioc changed. Reject unrelated churn: renamed
   files, reordered includes, changed defaults, or dropped USER CODE.
5. Enforce USER CODE discipline. Hand-written logic lives only between
   matching USER CODE markers, or better, in separate application files that
   the generator never touches. Generated files are never edited outside
   those markers. Move durable logic out of main.c into owned modules.
6. Verify the clock tree against the reference manual, not the GUI defaults:
   - Oscillator source and HSE_VALUE match the physical crystal.
   - PLL input, VCO, and output ranges are legal for the part.
   - Every bus (AHB, APB1, APB2) is at or below its maximum.
   - Flash wait states match HCLK and voltage scaling.
   - Timer kernel clocks account for the APB prescaler doubling rule.
   - USB, RNG, SDMMC, and ADC kernel clocks meet their exact requirements.
   - RTC and watchdog clock sources are intentionally chosen.
   Record a clock budget table with source, nominal, maximum, margin, and
   measurement method.
7. Verify NVIC priority. Read the implemented priority bits from the device
   header (`__NVIC_PRIO_BITS`) and confirm against the reference manual; never
   assume four. Decide the priority grouping once, assign every ISR a
   priority, and record a priority budget. If an RTOS is present, ISRs that
   call kernel APIs must be at or below the max-syscall priority; ISRs above
   it must never call the kernel. Handler names must match the vector table.
8. Verify DMA and cache interaction. For every stream/channel: request
   mapping, direction, width, alignment, buffer lifetime, and IRQ priority.
   With a data cache, DMA buffers are cache-line aligned and either placed in
   a non-cacheable MPU region or maintained explicitly: clean before transmit,
   invalidate before receive, and never invalidate a line that holds unrelated
   variables. Check whether the DMA can even reach the chosen memory (for
   example DTCM on some parts).
9. Verify startup and linker files. Check vector table placement and VTOR,
   application offset for bootloaders, stack and heap sizes, section
   placement (fast RAM, CCM, no-init), MPU regions, and the reset handler
   chain. Confirm the linker script matches the .ioc memory map and the
   physical part.
10. Build with the pinned toolchain, inspect the map file for unexpected
    placement, flash on the exact part, and run bring-up tests: clock
    readback, one interrupt per priority group, DMA loopback with cache on,
    and a fault-handler smoke test.
11. Record evidence: .ioc hash, generated diff summary, clock/pin/priority
    budgets, map-file findings, test output, and the part identity read back
    from the device.

## Tool Invocations

No MCP tool is required; `axiom.mcp_tools` is empty. The procedure runs with
local tools and this skill's companion validator.

- CubeMX or CubeIDE regenerates from the .ioc; `git diff` reviews every
  generated change; the debugger reads back clocks, priorities, DMA state,
  and device identity.
- `python scripts/validate.py` (no arguments): self-check of this skill
  package (required sections, companion files, ASCII).
- `python scripts/validate.py <artifact>`: section and marker check for one
  Cube change record; run it before human review.
- `checklists/review.yaml`: gate list for the reviewer; each gate needs a
  recorded result.

## Decision Rules

- The .ioc is authoritative for pin, clock, and peripheral initialization.
  A change that cannot be expressed there is isolated in a non-generated
  module and recorded as a deviation with rationale.
- Generated files are never hand-edited outside USER CODE markers. If the
  generator cannot express the change, add a patch module instead of editing.
- Regeneration is a reviewable commit, never an invisible side effect.
- A clock tree that is merely accepted by the GUI is not verified. It is
  verified when every node is checked against the reference manual limits and
  measured where measurement is possible.
- Priority numbers are architectural, not cosmetic. When in doubt, assign a
  stricter (numerically higher) priority to the slower handler.
- Cache coherency is designed, not debugged: choose non-cacheable DMA regions
  where possible and document every maintenance operation.
- Prefer LL for hot paths only with a written justification; mixing HAL and
  LL for the same peripheral init requires a single owner.
- Exact-part verification is mandatory before any hardware claim.

## Checklists

### Project and regeneration

- [ ] .ioc device family, name, and package match the physical part.
- [ ] .ioc and generated tree are committed and the tree was clean before.
- [ ] CubeMX and firmware package versions recorded.
- [ ] Generated diff contains only intended changes.
- [ ] USER CODE blocks preserved; durable logic lives in owned modules.
- [ ] No generated file edited outside markers.

### Clock tree

- [ ] HSE_VALUE equals the crystal on the board.
- [ ] PLL input, VCO, and output within datasheet ranges.
- [ ] HCLK, PCLK1, PCLK2 within limits at the chosen voltage scale.
- [ ] Flash latency matches HCLK and voltage.
- [ ] Timer, USB, ADC, RTC, and watchdog kernel clocks verified.
- [ ] Clock failure path (HSE timeout, Error_Handler) reviewed.
- [ ] Clock budget record updated with measurements.

### NVIC

- [ ] `__NVIC_PRIO_BITS` read from the device header, confirmed in the manual.
- [ ] Priority grouping decided and documented.
- [ ] Every enabled IRQ has an assigned priority in the budget.
- [ ] RTOS max-syscall boundary respected by every kernel-calling ISR.
- [ ] Vector table and handler names match.
- [ ] Shared IRQs demux correctly.

### DMA and cache

- [ ] Stream/channel conflicts checked across all peripherals.
- [ ] Request mapping and transfer width verified.
- [ ] Buffers aligned and lifetime covers the transfer.
- [ ] Cache maintenance or non-cacheable mapping chosen and documented.
- [ ] DMA cannot access forbidden memory regions.
- [ ] Error and half-transfer callbacks handled.

### Startup, linker, and part identity

- [ ] Vector table at the correct address; VTOR set for bootloaders.
- [ ] Stack and heap sized from measured worst case.
- [ ] Sections placed as intended; map file reviewed.
- [ ] Device ID and revision read back at runtime and logged.
- [ ] Option bytes/boot configuration recorded.
- [ ] Errata relevant to the enabled peripherals reviewed.

## Deliverables

- Updated .ioc and regenerated project diff.
- Clock, pin, and interrupt-priority budget records.
- Startup/linker configuration notes and map-file review.
- Bring-up test report with part identity evidence.
- Deviation records for anything the generator cannot express.

## Acceptance Criteria

- The project builds with the pinned toolchain and flashes on the exact part.
- Every generated change traces to an .ioc change or an approved deviation.
- Clock, pin, priority, and DMA budgets are complete and within limits.
- Bring-up tests pass with caches enabled and disabled where applicable.
- No logic exists only inside a generated file.

## Validation Procedure

1. Re-read the .ioc device fields and compare with the board and the
   compiler's device define.
2. Rebuild from a clean tree and diff the resulting generated output against
   the committed tree; unexpected churn is a finding.
3. Read back `SystemCoreClock`, peripheral clocks, and the vector table at
   runtime; compare with the budget record.
4. Exercise each interrupt at its assigned priority and confirm preemption
   behavior matches the budget.
5. Run a DMA transfer with the data cache enabled and verify payload
   integrity over many iterations.
6. Trigger a HardFault deliberately and confirm the handler and stack
   analysis path work.
7. Log the device ID, revision, and unique ID from the target and attach them
   to the report.

## Common Failure Modes

- Editing generated files outside USER CODE, then losing the change on the
  next regeneration.
- Stale .ioc: the board or part changed but the project still targets the old
  device.
- HSE_VALUE left at the default while the board fits a different crystal.
- Missing flash wait states or voltage scaling, causing marginal failures at
  temperature.
- Assuming four NVIC priority bits on a part that implements fewer; low
  bits are silently dropped.
- An RTOS API called from an ISR above the max-syscall priority, corrupting
  kernel state intermittently.
- DMA buffer on the stack or freed before completion.
- Cache maintenance performed on the wrong address range, or a line
  invalidated while it holds unrelated data.
- Bootloader offset ignored in the linker script, so the image runs only
  when flashed at the bootloader's idea of the start address.
- Heap too small for the middleware, surfacing later as a random fault.
- Trusting the map file of a debug build for a release image.

## Guardrails

- No secrets in project files; no unsafe shell; no unvalidated paths.
- Never bypass an approval gate to make a build green.
- Never claim certification or standards compliance from this procedure.
- Hardware claims require measurements or readback evidence, not inspection.

## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified
  artifacts, evidence records, safety-critical code. An agent reads or writes
  here only inside a human-approved change request.
- **Gray zone** (AI assistant plus HITL): the agent plans and drafts; a human
  decides and approves each step. Architecture, requirements, and
  configuration that changes verification behavior belong here.
- **Non-critical zone** (AI unrestricted, subject to review): documentation,
  examples, generated scaffolding, low-risk refactors, tooling glue.

## Copyright-safe standards references

This skill declares no normative standard mappings. When mappings are added,
store only identifiers, clause numbers, applicability metadata, and
project-authored interpretations. Never reproduce normative text.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | MEDIUM |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety/security-critical; requires human approval and impact assessment |
| HIGH | Significant impact; requires review |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

### Rule impact assignments

Every rule in this skill is MEDIUM by default. A rule guarding silicon
identity, clock limits, interrupt priority, or memory safety may be escalated
to HIGH or CRITICAL only with an explicit rationale recorded in the rule map.

## Deviation management

Record every deviation as a first-class artifact with: Rule ID, reason, file
or location, approver, and date. A CRITICAL deviation requires safety-lead
approval and an impact assessment. Deviations never live as code comments
only.

## References

- `references/overview.md`: scope, companion map, and standards policy.
- `references/regeneration-review.md`: .ioc ownership, clock, priority, and
  cache checks.
- `scripts/validate.py`: package self-check and artifact validation.
- `checklists/review.yaml`: review gates.
- `templates/ioc-change-record.template.md`: .ioc change and bring-up record.
- `tests/evals.json`: evaluation scenarios.
- Standards: none declared; identifiers and project-authored interpretations
  only, never normative text.
