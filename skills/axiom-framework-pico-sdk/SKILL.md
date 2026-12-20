---
name: axiom-framework-pico-sdk
title: Raspberry Pi Pico SDK Firmware Engineering
description: >
  Engineering procedure for native RP2040 and RP2350 firmware built with the
  Pico SDK. Covers PICO_BOARD and PICO_PLATFORM identity, out-of-source CMake
  builds, ELF verification before UF2 packaging, PIO program review, multicore
  ownership, and BOOTSEL/picotool flashing and recovery. Use when a project
  targets a Pico-class board or a custom RP2040/RP2350 design with the native
  SDK. Not for Arduino-core projects, and not for MicroPython or CircuitPython
  firmware (near-miss: those are language/runtime ports, not SDK builds).
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu]
axiom:
  dotted_name: axiom.platform.framework.pico_sdk
  domain: all
  subdomain: all
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/bring-up-record.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, implement, verify, evidence]
  standards: []
  artifact_types:
  - CMake project
  - board header
  - PIO program
  - multicore design note
  - UF2 image
  - bring-up report
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs:
  - exact chip and board identity
  - Pico SDK version
  - toolchain version
  - pin and peripheral plan
  - flash layout and boot requirements
  outputs:
  - build configuration record
  - verified ELF and UF2 image
  - PIO and multicore review notes
  - bring-up test report
  required_tools: []
  optional_tools: []
---
# Raspberry Pi Pico SDK Firmware Engineering

## Purpose

The Pico SDK builds firmware for RP2040 and RP2350 from CMake, with board
headers selecting pin defaults, clocks, flash size, and boot behavior. Most
field failures come from identity drift (wrong board or platform silently
selected by a cached build), packaging mistakes (a UF2 flashed without its
ELF ever being checked), resource contention (PIO state machines, DMA
channels, pins, or cores), and boot-path errors. This skill pins identity,
forces out-of-source builds, reviews PIO and multicore ownership, verifies the
ELF before packaging, and treats flashing as a recoverable, evidenced step.

## When to Use

- A project uses `pico_sdk_init()` and targets RP2040 or RP2350.
- A custom board header is needed, or PICO_BOARD defaults are suspected.
- PIO, DMA, or the second core is part of the design.
- A UF2 is built, flashed, or fails to boot.
- Flash, BOOTSEL, watchdog, or A/B partition behavior is involved.
- Bring-up needs a record tying a physical board to a firmware image.

## When Not to Use

- Arduino-core projects or PlatformIO Arduino environments for RP2040.
- MicroPython, CircuitPython, or other runtime ports - use the runtime port
  procedure instead.
- Host-side tooling only, with no firmware image.
- As a substitute for the chip datasheet and the board hardware design guide.

## Required Inputs

- Exact chip (RP2040 or RP2350, silicon revision) and board (official board
  name or custom board design).
- Pico SDK version: release tag or commit hash, plus `PICO_SDK_PATH`.
- Toolchain: `arm-none-eabi-gcc` version and CMake/Ninja versions.
- Pin, peripheral, PIO, DMA, and core assignment plan.
- Flash size, boot mode, and partition/OTA requirements.
- Crystal frequency and any clock constraints beyond SDK defaults.

## Optional Inputs

- Existing board header and prior build configuration records.
- Logic-analyzer captures or bus traces for the protocol under test.
- `picotool` version and any OTP/secure-boot configuration.
- Power measurement targets and watchdog policy.
- Prior UF2 images and their ELF provenance.

## Prerequisites

- The SDK is pinned and available locally; no floating `master` checkout.
- The exact board header exists, or a custom header is prepared.
- A clean source tree and a build directory outside the source tree.
- The chip datasheet, hardware design guide, and errata at hand.
- A known-good recovery image and BOOTSEL access on the physical board.

## Execution Workflow

1. Pin identity. Record chip, silicon revision, board, SDK version or commit,
   toolchain version, CMake and Ninja versions, flash size, and crystal
   frequency. Verify the board header defines the expected pins, LED, flash
   size, and boot stage. If the board is custom, keep the header in the
   repository and name it explicitly.
2. Configure an out-of-source build. Use
   `cmake -S . -B build -G Ninja -DPICO_BOARD=<board> -DPICO_PLATFORM=<rp2040|rp2350>`.
   Never configure or build inside the source tree. Record the exact configure
   command in the build record. Treat the build directory as disposable and
   untracked.
3. Verify the resolved configuration. Inspect the CMake cache and compile
   definitions for PICO_BOARD, PICO_PLATFORM, PICO_FLASH_SIZE_BYTES,
   PICO_DEFAULT_LED_PIN, `PICO_STDIO_*`, and `PICO_BINARY_TYPE`. A stale cache
   keeps the old board after a change; reconfigure from a fresh directory
   whenever board, platform, or toolchain changes.
4. Declare dependencies explicitly. Link only the SDK libraries the firmware
   uses (`hardware_gpio`, `hardware_pio`, `hardware_dma`, `hardware_clocks`,
   `pico_multicore`, `pico_stdlib`, `pico_sync`, `hardware_flash`, and so on).
   A broad aggregate target hides dependencies and inflates the image.
5. Verify clocks. Confirm the crystal frequency against the board, the
   system clock (RP2040 default 125 MHz, max 133 MHz; RP2350 default
   150 MHz), the peripheral clock, the USB 48 MHz source, the ADC clock, and
   the watchdog tick. Any overclock is a documented deviation with a voltage
   and temperature justification and a stress test.
6. Verify pins. Every pin has one owner and one function. Check function
   select, pull, drive strength, and input enable against the schematic. PIO
   pins need `pio_gpio_init()` before the state machine drives them. Search
   the whole project for each pin number; board headers and libraries also
   claim pins.
7. Review PIO programs. For each state machine record: program name and
   source, block and SM index, claimed GPIO range, clock divider and resulting
   timing, wrap target and wrap, side-set configuration and delays, FIFO join,
   autopush/autopull thresholds, shift direction, IRQ flags, and underrun
   behavior. Confirm the timing budget against the datasheet at the actual
   system clock. Prefer a hardware peripheral for standard protocols; use PIO
   only for timing the peripherals cannot produce. Never share a PIO
   instruction memory or GPIO range between programs without an explicit
   arbitration plan.
8. Review DMA. Every channel is claimed (`dma_claim_unused_channel`) and
   released. Record pacing source, DREQ, transfer size, address increments,
   ring/chaining, completion IRQ, and buffer lifetime. Buffers must outlive
   the transfer and be aligned for the configured width. Check for channel
   conflicts with PIO and other peripherals.
9. Define multicore ownership. Core 0 owns boot, stdio, USB, and the main
   scheduler unless documented otherwise. Core 1 starts through
   `multicore_launch_core1` with a reserved stack sized from the map file.
   Assign every peripheral, FIFO endpoint, mutex, and shared buffer to exactly
   one owner. Shared state uses `mutex_t`/`queue_t` or the hardware FIFO with a
   documented protocol. No stdio from both cores without a lock; no unbounded
   spin under a lock. Record the ownership table.
10. Review flash and boot behavior. Confirm the boot stage, flash size, and
    partition map. Code that erases or programs flash must run from RAM with
    the flash and interrupts safely disabled, on every core that could execute
    from flash. Use the SDK's safe-execute facility where available. Power loss
    during a write must not brick the board: keep a recovery path.
11. Build the ELF. Check compiler warnings, `arm-none-eabi-size`, the map file,
    section placement, stack/heap use, and the vector table. Treat the ELF as
    the artifact of record.
12. Package the UF2 only after ELF verification. Generate it with the SDK
    output targets or `picotool uf2 convert`, and record the ELF hash inside or
    beside the UF2 provenance record. Never flash a UF2 that cannot be traced
    to a verified ELF.
13. Flash and recover. Enter BOOTSEL (hold the button while resetting), confirm
    the mass-storage drive appears, and copy the UF2 or use
    `picotool load -f -x <image>`. Use `picotool info -a` to read part ID, flash
    size, boot type, and binary info. Verify the reboot, and keep the BOOTSEL
    recovery procedure in the report.
14. Run bring-up tests and record evidence: clock readback, pin toggles, PIO
    capture, DMA integrity, multicore stress, watchdog reset, flash write with
    power-cut simulation where possible, and `picotool info` output.

## Tool Invocations

No MCP tool is required; `axiom.mcp_tools` is empty. The procedure runs with
local tools and this skill's companion validator.

- `cmake` and `ninja` out of source; `arm-none-eabi-size` and the map file for
  ELF inspection; `picotool` for UF2 packaging, loading, and device info.
- `python scripts/validate.py` (no arguments): self-check of this skill
  package (required sections, companion files, ASCII).
- `python scripts/validate.py <artifact>`: section and marker check for one
  build or bring-up record; run it before human review.
- `checklists/review.yaml`: gate list for the reviewer; each gate needs a
  recorded result.

## Decision Rules

- PICO_BOARD and PICO_PLATFORM are always explicit. Relying on a default board
  is a defect, not a convenience.
- A build directory is never reused across board, platform, toolchain, or SDK
  changes. Reconfigure in a fresh directory.
- The ELF is the source of truth; the UF2 is packaging. Verification order is
  ELF, then UF2, then flash.
- PIO is used only when a hardware peripheral cannot meet the requirement, and
  every PIO program has a written timing review.
- One owner per pin, peripheral, DMA channel, and PIO state machine.
- Flash-resident code never erases flash. Multicore flash operations require a
  lockout of the other core.
- stdio is a debugging facility, not a real-time channel; it never runs in an
  ISR or unguarded on two cores.
- Any overclock is a deviation with voltage, thermal, and stress evidence.

## Checklists

### Identity and build

- [ ] Chip, revision, board, SDK version, and toolchain recorded.
- [ ] Build directory outside the source tree and untracked.
- [ ] PICO_BOARD and PICO_PLATFORM explicit in the configure command.
- [ ] CMake cache inspected; no stale board or platform.
- [ ] Linked SDK libraries match actual use.
- [ ] Configure command stored in the build record.

### Pins and clocks

- [ ] Every pin has one owner and a schematic reference.
- [ ] PIO pins initialized with `pio_gpio_init()`.
- [ ] Crystal frequency matches the board.
- [ ] System, peripheral, USB, ADC, and watchdog clocks verified.
- [ ] Overclock, if any, documented and stress tested.

### PIO and DMA

- [ ] Program, block, SM, GPIO range, and clock divider recorded.
- [ ] Wrap, side-set, FIFO join, and shift settings reviewed.
- [ ] Timing budget checked at the real system clock.
- [ ] DMA channels claimed and released; buffers aligned and alive.
- [ ] No channel or request conflicts.

### Multicore

- [ ] Ownership table complete for peripherals, FIFOs, locks, and buffers.
- [ ] Core 1 stack reserved and sized.
- [ ] Shared state guarded by documented primitives.
- [ ] No stdio or flash access from two cores without arbitration.
- [ ] Core 1 startup barrier and failure path defined.

### Boot and flash

- [ ] Boot stage, flash size, and partition map correct.
- [ ] Flash writes run from RAM with interrupts and XIP disabled.
- [ ] Power-loss recovery path exists and is documented.
- [ ] BOOTSEL recovery verified on the physical board.
- [ ] UF2 provenance traces to the verified ELF.

## Deliverables

- Build configuration record (identity, configure command, resolved cache).
- Custom board header when applicable.
- PIO review table and multicore ownership table.
- Verified ELF plus packaged UF2 with provenance.
- Bring-up test report including `picotool info` output and recovery steps.

## Acceptance Criteria

- A clean configure and build reproduces the image from the recorded command.
- The resolved board, platform, and flash size match the physical board.
- PIO and DMA resource tables are complete with no conflicts.
- Multicore ownership is documented and stress-tested.
- The flashed UF2 is the packaging of the verified ELF.
- BOOTSEL recovery is proven, not assumed.

## Validation Procedure

1. Delete the build directory, reconfigure with the recorded command, and
   rebuild; compare size and map findings with the prior record.
2. Inspect the ELF: `arm-none-eabi-size`, symbol table, section headers, stack
   symbols, and the vector table.
3. Run `picotool info -a` on the ELF and on the flashed device; compare part
   ID, flash size, and binary info.
4. Capture PIO and bus signals with a logic analyzer at the real clock and
   compare with the timing budget.
5. Run a DMA integrity loop with varying buffer alignments and lengths.
6. Soak the multicore path with contention and confirm no lockups or lost
   events.
7. Simulate a power cut during a flash write and recover through BOOTSEL.
8. Verify the watchdog resets and that scratch-register diagnostics survive.

## Common Failure Modes

- Building inside the source tree, so stale objects mask header changes.
- Reusing a build directory after changing PICO_BOARD, silently keeping the
  old board header and pin defaults.
- Flashing a UF2 from an earlier build while the ELF under review is newer.
- Claiming a PIO state machine without releasing it on reinitialization.
- Missing `pio_gpio_init()`, so the state machine toggles nothing.
- PIO timing computed at a nominal clock that differs from the configured one.
- DMA buffer on the stack or reused before the transfer completes.
- Core 1 stack overflow corrupting core 0 data.
- Calling flash functions while executing from flash, or while the other core
  still runs from flash.
- Blocking on USB stdio when no host is attached.
- Watchdog configured but never updated in the main loop, causing a reset
  loop.
- Wrong PICO_FLASH_SIZE_BYTES, so filesystem or partition code addresses
  nonexistent flash.

## Guardrails

- No secrets in source or build records; no unsafe shell; no unvalidated paths.
- Never bypass an approval gate to make a build green.
- Never claim certification or standards compliance from this procedure.
- Hardware claims require logic-analyzer or readback evidence.
- Keep generated build outputs out of version control.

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

Every rule in this skill is MEDIUM by default. A rule guarding board
identity, flash safety, multicore memory safety, or boot recovery may be
escalated to HIGH or CRITICAL only with an explicit rationale in the rule map.

## Deviation management

Record every deviation as a first-class artifact with: Rule ID, reason, file
or location, approver, and date. A CRITICAL deviation requires safety-lead
approval and an impact assessment. Deviations never live as code comments
only.

## References

- `references/overview.md`: scope, companion map, and standards policy.
- `references/resource-ownership.md`: PIO, DMA, and multicore ownership.
- `scripts/validate.py`: package self-check and artifact validation.
- `checklists/review.yaml`: review gates.
- `templates/bring-up-record.template.md`: build record and bring-up report.
- `tests/evals.json`: evaluation scenarios.
- Standards: none declared; identifiers and project-authored interpretations
  only, never normative text.
