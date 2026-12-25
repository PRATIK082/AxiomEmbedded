---
name: axiom-framework-arduino
title: Arduino Framework Engineering
description: >
  Engineering guide for Arduino framework projects: core and library model,
  sketch structure, pin mapping, Serial, Wire/SPI, interrupts, timers, memory
  constraints on AVR, portability limits, build via arduino-cli, debugging, and
  safety/security notes. Hardware-aware: board selection and pin constraints.
  Does not assume Arduino is appropriate for all products. Use when framework
  arduino tasks arise in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu]

axiom:
  dotted_name: axiom.platform.framework.arduino
  domain: platform
  subdomain: arduino
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [framework, arduino, mcu]

  related_skills: [axiom-hardware-aware-checks, axiom-embedded-firmware-bringup]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [sketch, board profile, build script, debug notes]
  mcp_tools: [run_skill, validate_skill]

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs:
  - repository path
  - target files
  - objective
  - constraints
  - board profile
  outputs:
  - run report
  - run manifest
  required_tools:
  - validate_skill
  optional_tools:
  - run_skill
---
# Axiom Arduino Framework Engineering

## Purpose
Provide engineering guidance for projects built on the Arduino framework: how the core and library model works, how to structure sketches, map pins, use Serial/Wire/SPI, handle interrupts and timers, respect AVR memory constraints, and build and debug with arduino-cli. The skill is hardware-aware: board selection and pin constraints are checked before code generation. It explicitly does not assume Arduino is suitable for every product, especially safety-critical or resource-constrained applications.

Scope: framework engineering (platform). Maturity: experimental. This skill is original AxiomEmbedded content.

## When to Use
- An Arduino-based board or core has been selected and the project needs structured engineering guidance.
- Porting or reviewing an Arduino sketch for memory, timing, or portability issues.
- Setting up reproducible builds with arduino-cli.
- Evaluating whether Arduino is appropriate for a product.

## When Not to Use
- As a substitute for safety certification or qualified security review.
- For safety-critical products without an approved overlay and qualification plan.
- When the target is not supported by an Arduino core; use a native framework instead.
- When deterministic real-time behavior or certified OS features are required and Arduino cannot provide them.

## Required Inputs
- Repository path and target file list.
- User objective and constraints.
- Board profile: board name, core, MCU, pin capabilities, voltage, flash/RAM sizes.
- Intended peripherals and interfaces.

## Optional Inputs
- Existing sketches, libraries, and build scripts.
- Toolchain versions and board package versions.
- Performance and memory budgets.

## Prerequisites
- `axiom doctor --skip-tests` green.
- `arduino-cli` installed and board core installed for the target.
- Hardware profile declared (see axiom-hardware-aware-checks).

## Execution Workflow
1. Normalize request: objective, scope, constraints, board profile.
2. Inspect repository context and existing Arduino artifacts.
3. Validate board selection and pin constraints against the hardware profile.
4. Select sketch structure and library dependencies.
5. Implement with memory, timing, and portability rules.
6. Build with arduino-cli and capture output.
7. Debug using serial, LED, and available debug interfaces.
8. Validate structurally and semantically.
9. Produce traceability and review evidence.
10. Summarize assumptions, risks, next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Board selection must match the declared hardware profile; do not assume a generic board.
- Pin mapping must be verified against the core variant and board schematic.
- Interrupt service routines must be short and must not call blocking APIs.
- Dynamic memory allocation on AVR must be justified and bounded.
- Library dependencies must be pinned to versions.
- Arduino is not approved for safety-critical use without an overlay and review.
- Portability across cores must be tested, not assumed.
- Generated constants are read from the generated header; a literal frame size,
  interval, or label count is a defect even when it currently matches.
- The classifier runs in loop context only; an ISR that classifies is a
  watchdog and missed-interrupt bug.

## Workflow
Follow Execution Workflow. Record board, core, pin map, memory budget, build command, and debug method in the run manifest.

## Deliverables
- Sketch structure and source files.
- `board-profile.md` (board, core, pins, capabilities).
- `build.md` (arduino-cli commands and versions).
- `memory-budget.md` (flash/RAM usage and margins).
- Run manifest under `.axiom/runs/<timestamp>/axiom-framework-arduino/`.

## Acceptance Criteria
- Board and core declared and match hardware profile.
- Pin map documented and conflict-free.
- Build succeeds with arduino-cli and warnings reviewed.
- Memory budget within limits with margin.
- Human review for any safety/security-relevant output.

## Acceptance
- Machine gates: checklist green; validation script passes.
- Human gate: reviewer sign-off for release use.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-framework-arduino`.
2. Review checklist gates in `checklists/review.yaml`.
3. Run `arduino-cli compile` for the target board.
4. Human review for high-risk levels.

## Common Failure Modes
- Wrong board selected -> pin map and timings wrong; verify board FQBN.
- Pin conflict with onboard LED/serial -> check variant and schematic.
- ISR too long causing missed interrupts -> move work to main loop.
- Heap fragmentation on AVR -> avoid dynamic allocation or bound it.
- Library version drift -> pin versions in manifest.
- Serial debug left enabled in production -> gate behind build flag.
- Classifier called from an ISR -> watchdog reset or missed interrupts; move it to loop().
- Hardcoded frame size or interval -> overrun or wrong timing after a retrain; read the header.
- Two porting implementations linked -> duplicate symbols or wrong selection; compile exactly one.
- Feature buffer too small for the window -> silent truncation; assert the generated size.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.
- Do not assume Arduino suitability for safety-critical products.

## Core and Library Model
- Arduino core provides main(), setup(), loop(), and hardware abstraction.
- Libraries extend functionality; prefer well-maintained, version-pinned libraries.
- Core variant defines pin mapping and available peripherals.
- Avoid direct register access unless documented and portable.

## Sketch Structure
- One primary sketch with setup() and loop().
- Separate modules into .cpp/.h files under src/ when using arduino-cli with a project layout.
- Keep global state explicit and initialized in setup().
- Use configuration headers for board-specific values.

## Pin Mapping
- Use symbolic pin names from the variant; avoid raw numbers where possible.
- Document direction, alternate function, and electrical constraints.
- Verify conflicts with onboard peripherals (LED, USB, serial).

## Serial, Wire, SPI
- Serial for debug and console; define baud rate and timeout.
- Wire (I2C) for sensors; check bus speed and pull-ups.
- SPI for high-speed peripherals; manage chip select and mode.
- Avoid blocking calls in time-critical paths.

## Interrupts and Timers
- Keep ISRs minimal: set flags, capture data, defer processing.
- Disable interrupts only for short critical sections.
- Timer usage must account for PWM and millis()/micros() side effects.
- Document interrupt priorities and nesting.

## Memory Constraints (AVR)
- Flash, SRAM, and EEPROM budgets must be tracked.
- Avoid large static buffers and unbounded recursion.
- Use PROGMEM for constant data where supported.
- Monitor stack usage under worst-case nesting.

## Portability Limits
- APIs differ across cores; test on each target.
- Timing assumptions vary by clock speed.
- Pin capabilities differ; validate per board.
- Avoid core-specific hacks without guards.

## Build via arduino-cli
- Use `arduino-cli core install` and `arduino-cli lib install` with versions.
- Compile with `arduino-cli compile --fqbn <board>`.
- Upload with `arduino-cli upload --fqbn <board> --port <port>`.
- Store commands in a build script for reproducibility.

## Debugging
- Use Serial logging with levels and compile-time gating.
- Use LED patterns for no-serial scenarios.
- Use available debug probes (OpenOCD, JTAG/SWD) where supported.
- Capture golden logs for regression comparison.

## Safety and Security Notes
- Arduino is not for safety-critical use without an approved overlay and qualification.
- Avoid test keys or debug backdoors in production builds.
- Validate inputs and handle faults explicitly.
- Keep watchdog enabled where appropriate.

## Hardware-Aware Notes
- Board selection: match MCU, voltage, pin count, and peripherals to requirements.
- Pin constraints: respect reserved pins and electrical limits.
- External components: verify voltage compatibility and bus loading.

## Inference Integration on Arduino Targets

The deployment package for a trained model is an Arduino library. The
integration below is the contract; every constant comes from the generated
header, never from this document.

### Discover the generated header by command

The main header name is derived from the project name, so it drifts. Search
the extracted library directory for the generated header -- the one that
declares the model constants and the classifier entry points -- and record the
command you used and its result in the run manifest. Include that header in
the sketch; it pulls in the generated constants and the classifier API. If the
include fails, the search was wrong: search again, never guess.

### Integration workflow

1. Declare the feature buffer statically and size it with the generated
   frame-size constant, never a literal number.
2. Read the sampling interval and label count from the generated header and use
   those symbols for timing and printing.
3. Fill the buffer through a bounds-safe callback: copy exactly the requested
   length from the requested offset; reject `offset + length` beyond the frame
   and return the runtime error code.
4. Sample the sensor at the generated interval with the board's Wire, SPI, or
   sensor library, in the training channel order and units.
5. Call the classifier from `loop()` only. Never from an ISR or a timer
   callback: it may allocate and it takes milliseconds.
6. Check the returned error enum; on failure print the code, drop the window,
   and continue.
7. Print every label's score, and the detection/anomaly fields when the
   generated macros declare them.

### Sketch skeleton

```cpp
#include <generated_header.h>        // the name found by the search above

static float features[GENERATED_FRAME_SIZE];   // generated symbol

static int fill_features(size_t offset, size_t length, float *out) {
    if (offset + length > GENERATED_FRAME_SIZE) return -1;   // bounds
    memcpy(out, features + offset, length * sizeof(float));
    return 0;
}

void loop() {
    // 1. read one window at GENERATED_INTERVAL_MS
    // 2. build the signal over fill_features
    // 3. classify here -- loop context only
    // 4. check the error enum, print scores
}
```

### Export matrix for Arduino targets

| Export | Use when | Notes |
|---|---|---|
| Arduino library | The target is a supported Arduino board | Build with arduino-cli; the library carries its own Arduino porting implementation |
| Portable C++ library | The sketch is a shell around a larger C++ application, or the core lacks vendor acceleration | No hardware acceleration; keep it as the numerical reference |
| Platform-accelerated library | The core supports the optimized kernels and the latency budget needs them | Record that this export produced the latency numbers |

- The library ships its own Arduino porting implementation. Do not add a
  second one; two implementations mean duplicate symbols or a wrong selection.
- When porting to a non-Arduino environment, implement exactly one set of
  hooks -- print, millisecond timer, microsecond timer, sleep, allocate/free --
  and document each hook: semantics, units, and file.
- Build through arduino-cli rather than a hand-written compile line; it encodes
  the core variant, flags, and library resolution.

### Memory and concurrency on AVR and small MCUs

- Static buffers only in the inference path. On AVR every byte of SRAM is
  budgeted: frame buffer + stack + serial buffers + library state.
- Keep constant tables in flash (PROGMEM) where the core supports it.
- ISR writes samples into a ring buffer and publishes an index with
  volatile/atomic release semantics; `loop()` consumes a complete snapshot.
  Never read a buffer an ISR is writing.
- Keep ISRs short: no Serial printing, no allocation, no classification.
- Measure stack high-water and free SRAM. A sketch that "works" with 100 bytes
  left fails at a different call depth.
- Count missed samples and dropped windows and print them next to the scores.

### Golden-window parity

- Feed one known-good window -- recorded sample values plus the expected output
  vector from the training pipeline -- through the exact sketch before
  debugging live capture.
- Match: the model, layout, units, and scaling are correct; the bug is in
  acquisition.
- Mismatch: suspect layout (axis order), units, scaling, and preprocessing --
  not the sensor.
- Record window ID, expected and observed vectors, tolerance, board FQBN, and
  library version.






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
- Arduino documentation (landing: https://www.arduino.cc/reference/en/).
- arduino-cli documentation (landing: https://arduino.github.io/arduino-cli/latest/).
- AVR libc reference (landing: https://www.nongnu.org/avr-libc/).