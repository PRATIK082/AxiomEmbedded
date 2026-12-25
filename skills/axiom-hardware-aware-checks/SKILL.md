---
name: axiom-hardware-aware-checks
title: Hardware-Aware Pre-Generation Checks for Firmware
description: >
  Performs pre-generation checks for firmware projects against a declared
  hardware profile: target MCU/MPU/SoC, board, architecture, peripherals, pin
  assignments, clock configuration, memory, OS, framework, toolchain, external
  components, electrical constraints, interfaces, timing, and debug interfaces.
  Detects pin, peripheral, DMA, and clock conflicts, resource exhaustion,
  unsupported peripherals, invalid framework combinations, voltage and timing
  incompatibility. Never invents missing hardware data; records assumptions and
  open questions. Produces a check report with evidence. Use when hardware aware
  checks tasks arise in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu, soc, mpsoc]

axiom:
  dotted_name: axiom.platform.hardware_aware_checks
  domain: platform
  subdomain: hardware-checks
  category: verification
  maturity: experimental
  owner: axiom-embedded
  tags: [hardware, checks, pre-generation]

  related_skills: [hardware-architecture, hardware-bringup, axiom-embedded-firmware-bringup]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [hardware profile, pre-generation check report, assumption log]
  mcp_tools: [run_skill, validate_skill]

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs:
  - repository path
  - target files
  - objective
  - constraints
  - hardware profile
  outputs:
  - run report
  - run manifest
  - check report
  required_tools:
  - validate_skill
  optional_tools:
  - run_skill
---
# Axiom Hardware-Aware Pre-Generation Checks

## Purpose
Run a deterministic, evidence-backed set of pre-generation checks before any firmware code or configuration is generated. The skill validates that the declared hardware, software, and toolchain context is internally consistent and sufficient, so generated artifacts do not silently assume pins, clocks, peripherals, memory, or interfaces that the target cannot provide. It never invents missing hardware data; gaps are recorded as assumptions or open questions and block generation until resolved or explicitly accepted.

Scope: pre-generation verification (platform). Maturity: experimental. This skill is original AxiomEmbedded content.

## When to Use
- Before generating firmware, drivers, board support, or configuration for a new or changed target.
- When a hardware profile (MCU/MPU/SoC, board, peripherals) has been provided or partially provided.
- When reviewing a generated artifact for hardware plausibility.
- When onboarding a brownfield project and the hardware context must be reconstructed.

## When Not to Use
- As a substitute for hardware validation, bring-up, or qualified safety/security review.
- When no hardware information exists at all and the user refuses to provide any; record the gap instead.
- As proof of electrical or timing compliance; checks are heuristic and require hardware evidence.

## Required Inputs
- Repository path and target file list.
- User objective and constraints.
- Hardware profile (see `templates/`): target part number and revision, board name/revision, architecture (core, ISA), package, peripherals in use, pin assignments, clock tree, memory map, OS/RTOS, framework, toolchain, external components, interfaces, timing requirements, debug interface.
- If any item is missing, it must be listed as an open question, not guessed.

## Optional Inputs
- Existing schematics, datasheets, errata, board support packages, prior check reports.
- Tool availability and version notes.
- Power and thermal budgets.

## Prerequisites
- `axiom doctor --skip-tests` green; relevant base skills (hardware-architecture, hardware-bringup) loaded.
- A declared hardware profile or an explicit statement that it is unknown.

## Execution Workflow
1. Normalize the request: objective, scope, constraints, and declared hardware profile.
2. Inspect repository context and existing hardware artifacts; collect the declared profile.
3. Build a hardware context table with an explicit status per item: provided, assumed, or unknown.
4. Run conflict checks: pin, peripheral, DMA, clock, resource exhaustion, unsupported peripheral, framework combination, voltage, timing.
5. Record every assumption and open question with owner and required evidence.
6. Generate or modify artifacts only after checks pass or gaps are explicitly accepted.
7. Validate structurally and semantically (scripts/ + checklists/).
8. Produce traceability: requirement -> hardware item -> check -> evidence.
9. Summarize assumptions, risks, next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Never invent missing hardware data; mark it unknown and block generation unless the user explicitly accepts the assumption.
- A check with status "unknown input" is a finding, not a pass.
- Conflicts are blocking until resolved or waived with rationale and owner.
- Voltage or timing incompatibility is always blocking.
- Unsupported peripheral on the declared target is blocking unless an alternative is declared.
- Framework combination validity is evaluated against the declared target and OS, not assumed.
- Silicon constants are valid only for the recorded part and revision; never
  generalize a clock limit, timing, memory size or pull-up from another part.
- A rail, clock, reset, boot-mode or DMA-coherency conflict is blocking even if
  the system currently appears to work.
- A declared value that was not measured is "declared", not "verified".

## Workflow
Follow Execution Workflow. Each check produces a row: item, expected, observed/declared, status (pass/fail/unknown), severity, evidence, action. Record per-step evidence in the run manifest and the check report.

## Deliverables
- `hardware-context.md` (declared profile with provided/assumed/unknown status).
- `pre-generation-check-report.md` (all checks with severity, evidence, action).
- `assumption-log.md` (assumptions, owners, required evidence, expiry).
- Run manifest under `.axiom/runs/<timestamp>/axiom-hardware-aware-checks/`.

## Acceptance Criteria
- Every hardware context item is classified as provided, assumed, or unknown.
- All conflict checks are executed and recorded.
- No unknown item is silently treated as provided.
- Check report contains severity, evidence, and action for every finding.
- Human review completed for medium or higher risk output.

## Acceptance
- Machine gates: checklist green; validation script passes; no blocking finding unresolved.
- Human gate: reviewer sign-off on assumptions and waivers.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-hardware-aware-checks`.
2. Review checklist gates in `checklists/review.yaml`.
3. Human review for medium/high risk levels and any waiver.

## Common Failure Modes
- Missing pin map invented from a similar board -> record unknown and request schematic/HSI.
- Clock tree assumed from default config -> mark assumed and require measurement.
- DMA conflict missed because channel mapping not declared -> require DMA allocation table.
- Framework chosen without OS compatibility check -> add framework combination check.
- Voltage domain mismatch between MCU and peripheral ignored -> add voltage check row.
- Errata workaround applied to a revision that does not need it, or missing on
  one that does -> reconcile against the exact errata document.
- DMA buffer aligned to a word boundary but sharing a cache line with other
  data -> false coherency and corruption; align to the cache line.
- Cache invalidate issued after the CPU already consumed the buffer -> stale
  data; order the maintenance before the read.
- Clock configuration inherited from another board variant -> baud, timer and
  sampling rates are all quietly wrong; re-derive per variant.
- Boot strap pin reused as an ordinary GPIO -> the next reset boots into the
  wrong mode.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.
- Do not generate code or configuration while blocking findings remain unresolved.

## Hardware Context Items
The following items must be captured or explicitly marked unknown before generation:
- Target MCU/MPU/SoC: part number, revision, core, ISA, package.
- Board: name, revision, schematic reference.
- Architecture: memory map, bus matrix, clock tree, power domains.
- Peripherals: required peripherals and instances.
- Pin assignments: function, direction, alternate function, constraints.
- Clock configuration: sources, PLLs, dividers, peripheral clocks.
- Memory: Flash, RAM, EEPROM/OTP, external memory.
- OS/RTOS: name, version, scheduling model.
- Framework: name, version, supported targets.
- Toolchain: compiler, version, flags, linker script.
- External components: sensors, actuators, transceivers, memory.
- Electrical constraints: voltage domains, current budgets, level shifting.
- Interfaces: UART, SPI, I2C, CAN, Ethernet, USB, etc. with parameters.
- Timing: baud rates, sampling rates, deadlines, jitter.
- Debug interfaces: SWD/JTAG, trace, console UART.

## Check Catalog
- Pin conflicts: same pin assigned to multiple functions or reserved functions.
- Peripheral conflicts: same peripheral instance used by multiple drivers or features.
- DMA conflicts: overlapping channels or incompatible request mapping.
- Clock conflicts: peripheral clock not enabled or source incompatible.
- Resource exhaustion: timer, channel, or memory budget exceeded.
- Unsupported peripherals: peripheral not present on declared target.
- Invalid framework combinations: framework not supporting target/OS/toolchain.
- Voltage incompatibility: IO voltage mismatch between devices.
- Timing incompatibility: requested rate beyond peripheral or bus capability.

## Silicon Identity and Revision Discipline

Before any check runs, record the identity tuple. Every constant used later is
valid only for that tuple.

| Item | Record | Why it changes the answer |
|---|---|---|
| Part number | Exact ordering code, not a family name | Pins, memory and peripherals vary inside one family |
| Silicon revision | Revision read from the device or marked on the package | Errata apply per revision, not per family |
| Package | Package type and pin count | Some peripherals are not bonded out on every package |
| Board revision | Board name, revision and assembly variant | Straps, pull-ups and fitted parts change between revisions |
| Boot mode | Source selected by straps or fuses at reset | A wrong strap level silently selects another boot device |
| Toolchain | Compiler, linker and library versions | Startup files and code generation are version-specific |

Rules:
- Read the revision from the actual device when it exposes one; a label is a
  claim, not a measurement.
- Open the errata document for that exact revision and list every erratum that
  touches a peripheral in use.
- A constant copied from another part, board or family is a finding until it is
  re-derived from the exact datasheet revision.

## Rails, Clock, Reset and Boot Checks

Each row records expected, observed or declared, status, severity, evidence and
action.

Rails and voltage domains:
- [ ] Every rail is named with nominal voltage, tolerance and source.
- [ ] Sequencing order and power-good signals match the device requirements;
      a rail that rises early can forward-bias a domain.
- [ ] Peak current per rail is budgeted, not only average; radio and motor
      bursts are first-class load steps.
- [ ] Each IO domain compares driver VOH/VOL against receiver VIH/VIL; level
      shifting exists where needed and its direction is correct.
- [ ] The analog reference and its return are separated from switching return
      paths.
- [ ] Brown-out threshold sits below the lowest valid operating voltage and
      above the regulator dropout region.

Clock:
- [ ] Clock source (crystal, oscillator, internal) and tolerance are recorded.
- [ ] PLL multipliers, bus dividers and peripheral gates produce the intended
      frequency; the ready flag is waited on before the clock is used.
- [ ] Baud, timer and sampling formulas are evaluated with the configured
      clock, never with an example clock from another project.
- [ ] For each low-power mode: which clocks stop, which peripherals keep
      running, and what must be re-initialized after wake.

Reset and boot:
- [ ] The reset cause register is read and classified at startup (power-on,
      external, watchdog, brown-out, software).
- [ ] Strap levels are recorded at reset and are not driven by an application
      function at the same time.
- [ ] Recovery or bootloader entry remains reachable without bricking the
      board.
- [ ] Watchdog ownership at boot is explicit; a watchdog started by a
      bootloader is taken over or disabled deliberately.

## DMA, Cache and Memory Placement

DMA:
- [ ] Every buffer lives in memory the DMA engine can reach; some engines
      cannot reach external or cached memory.
- [ ] Buffer and descriptors meet the alignment, width and burst constraints
      of the exact peripheral instance.
- [ ] Ownership is explicit: who may touch the buffer during the transfer
      (CPU, DMA, ISR) and how the handoff is signalled.
- [ ] Completion and error paths are both handled; a cancelled transfer does
      not leave a half-written buffer.
- [ ] Channel and request mapping is recorded; two drivers sharing a channel
      is a blocking conflict.

Cache coherency:
- [ ] Cache line size is known and buffers shared with DMA are aligned to it.
- [ ] Direction is correct: clean before DMA reads CPU-written data;
      invalidate before the CPU reads DMA-written data.
- [ ] Maintenance happens at the right point with the right barrier; a clean
      issued after the transfer is too late.
- [ ] Where maintenance is impractical, the buffer is deliberately placed in
      non-cacheable memory and the choice is documented.

Memory placement:
- [ ] Linker sections for code, data, ISR state, stacks and DMA buffers are
      named and sized.
- [ ] Time-critical code and ISR state sit in fast internal memory when the
      part has several memory regions.
- [ ] Large buffers move to external memory only when every consumer can
      reach them.
- [ ] Retention across low-power modes is declared per region; data that must
      survive sleep is not left in a region that loses power.

## Peripheral Errata Against the Exact Revision

For each peripheral in use:
1. Search the errata document for the peripheral name and the recorded
   revision.
2. Record: errata ID, affected revisions, trigger condition, impact,
   workaround, and whether the workaround is already applied.
3. If applied, record how it was verified (code location and test).
4. If not applicable, record why (revision not affected, mode not used).
5. Never transplant a workaround from another part or family without
   confirming it applies here and does no harm on this revision.

## Evidence Vocabulary

Every check row carries exactly one status and one evidence grade.

Status:
- pass - expected equals observed, with evidence.
- fail - expected differs from observed; blocking until fixed.
- unknown - input missing or not measured; a finding, never a pass.
- waived - accepted with rationale, owner and expiry.

Evidence grade:
- declared - from a datasheet, schematic or configuration file.
- measured - captured from the actual hardware or a trace.
- derived - calculated from declared or measured values; the calculation is shown.
- assumed - a placeholder recorded for later confirmation.
- unknown - no source.

Rules:
- A pass needs at least declared evidence; a hardware claim needs measured.
- A waiver is an overlay, not a rewrite: the original status stays in the
  history.
- Contradictory grades for one item resolve to the weakest grade until the
  contradiction is explained.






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
- Hardware architecture HSI and bring-up skills in this repository.
- Vendor datasheets, reference manuals, and errata (identifiers + landing URLs only, no normative text).
- IEEE 1149.1 JTAG (landing: https://standards.ieee.org/ieee/1149-1/4244/).
- ARM CoreSight (landing: https://developer.arm.com/documentation/ihi0029/latest/).