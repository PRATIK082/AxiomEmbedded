---
name: software-architecture
description: >
  Embedded software layering, concurrency design, and variability without forks.
  Use when structuring firmware/software tasks, partitions, or product lines.
version: 1.3.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.software-architecture
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-platform-architecture-review]
  checklists: [checklists/software-architecture-checklist.md]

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
# Software-Architecture skill

Software architecture for firmware and embedded applications: layered design,
concurrency architecture, resource budgets, variability management, and the
evaluation evidence that the structure satisfies timing, safety, and
maintainability requirements.

## 1. Purpose and scope

**Purpose.** Structure software so timing is analyzable, faults are contained,
features are variable without forks, and new engineers can reason about the
system from its views -- complementing the system-level `architecture` skill at
software depth.

**In scope.** Layering (HAL, OSAL, services, application), concurrency design
(task decomposition, priorities, IPC selection per `rtos`), state-machine
discipline, configuration and variability (build-time vs run-time),
error-handling architecture, update partitioning (A/B per `bootloader`), and
software architecture evaluation.

**Non-goals.** System allocation and hardware design (see `architecture`,
`hardware-architecture`). Starts at allocated software requirements, ends at
an evaluated software architecture with ADRs.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO/IEC/IEEE 42010 | 2022 | Views, viewpoints, correspondence, rationale | `https://www.iso.org/standard/50508.html` |
| 2 | ISO 26262-6 Software level | 2018 | Clause 7 software architectural design, freedom from interference | `https://www.iso.org/standard/68389.html` |
| 3 | AUTOSAR Classic BSW/RTE layering | R24-11 baseline (Doc ID 53) | Layer boundaries, RTE contracts | `https://www.autosar.org/standards/classic-platform/` |

## 3. Design rules

1. **Strict layering with dependency direction.** Application -> services ->
   OSAL -> HAL -> drivers; upward dependencies forbidden, layer-skipping
   forbidden. The dependency rule is enforced by build structure (separate
   libraries, private include paths), not by convention.
2. **Concurrency architecture first.** Task table (period, priority, WCET
   budget, core assignment) precedes task code; shared resources use ceiling
   protocols; ISR/task contracts follow `rtos` S4-S5.
3. **State machines explicit.** Control behavior modeled as hierarchical state
   machines with defined transitions, guards, and timeout handling --
   implemented via tables or qualified generators, never nested-switch
   folklore. Every state has an exit to a safe state.
4. **Variability without forks.** Product variants via configuration (Kconfig,
   devicetree, feature flags with documented lifecycle), never `#ifdef`
   forests or cloned codebases. Each variant builds and tests in CI.
5. **Errors architected.** Error taxonomy, propagation policy (who retries,
   who escalates, who logs), and persistence rules defined once per
   `implementation` S3.3 -- not invented per module.

## 4. Baselining gates (blocking)

1. Layer diagram with enforced dependency direction; task table with budgets.
2. State machines documented with safe-state exits.
3. Variant matrix with CI coverage of every shippable variant.
4. ADRs for layering, concurrency, and variability decisions.

## 5. Verification of this skill (Phase 4 gate)

- Standards cited with number + version + clause + URL (S2).
- Architecture-to-requirement trace maintained in the traceability matrix.



## 6. Software architecture workflow

### 6.1 Review depth

Choose the depth before reading code and record the reason:

| Depth | Choose when | What runs |
|---|---|---|
| Full | New software architecture, new product line, or a new concurrency model | All steps below, ending in an explicit approval gate |
| Delta | Bounded change to layering, a task, IPC, or a variant | Re-evaluate only the affected layers, tasks, and budgets |
| Fast path | Local fix with no contract, task, or budget change | No gate; state the reason and hand off to implementation |

When in doubt, choose delta. A fast-path task that touches a module contract or
a task budget stops and re-enters at delta or full depth.

### 6.2 Phase 1 -- structure and decision

1. **Context.** Allocated software requirements, exact target and toolchain,
   OS/RTOS and version, existing tasks and ISRs, timing and memory budgets,
   safety/security classification, and unknowns labeled as such.
2. **Structure.** Layer diagram with allowed dependency direction, task and
   ISR inventory, IPC map, boot and update sequence, persistent state, and
   error/recovery paths.
3. **Interface-first.** For each component define responsibility, provided and
   required interfaces, data ownership, error semantics, timing expectations,
   concurrency assumptions, and compatibility rule before writing code.
4. **Options and evaluation.** Compare credible structures (superloop,
   event-driven, RTOS tasks, processes, mixed) on the matrix in 6.3. Include
   "keep the current structure" as an option.
5. **Decision gate.** State Proceed, Revise, or Reject with named blockers,
   then ask for explicit approval of the plan revision. A generic "go ahead"
   does not authorize a different plan revision.

### 6.3 Five-axis evaluation

Gate hard constraints first (deadline, safety mechanism, memory ceiling,
certified toolchain). Then rate each option as **Good**, **Trade-off**,
**Problem**, or **Unknown** with one evidence sentence per axis:

| Axis | Software question | Typical evidence |
|---|---|---|
| Hardware efficiency | CPU load, stack and heap per task, ISR cost, flash footprint | Map file, measured idle time, stack high-water |
| Complexity | Task count, sync primitives, state machines, error paths | Task table, dependency graph |
| Maintainability | Test seams, layer purity, observability, variant clarity | Contract tests, include graph |
| Real-time behavior | WCET per task, priorities, blocking, jitter, priority inversion | Scheduling analysis, trace on target |
| Safety/robustness | Fault containment, watchdog, safe state, error propagation | Fault-injection plan, MPU/partition map |

Unknown is a finding, not a pass. No aggregate score may hide a missed
deadline or a violated isolation boundary.

### 6.4 Phase 2 -- module loop

After approval, for each module in dependency order:

**contract -> implementation -> build/test evidence -> checkpoint -> next module**

At the checkpoint report: module index/total, approved plan revision, public
interface, changed files, dependency status, observed evidence (command and
result), known gaps, and whether the next module needs approval. Batch
continuation requires explicit bounded authorization. A contract break or a
budget overrun reopens Phase 1.

### 6.5 Checkpoint template

```text
Module: <name> [index/total] | approved plan: <revision>
Interface: <public contracts and owners>
Changed files: <paths>
Dependency status: <blocking / non-blocking>
Observed evidence: <build, unit, integration; pass/fail; scope>
Known gaps: <unverified timing, hardware, variants>
Next module: <name> | approval: needed | batch-authorized (<bounds>)
```

### 6.6 Decisions, ADRs, and evidence

- Record layering, concurrency, and variability decisions as short ADRs
  (context, options, decision, consequences, reopen trigger), one decision per
  record.
- Separate the proposed architecture from demonstrated evidence: a task table
  or layer diagram is design evidence; a measured trace, stack high-water, or
  passing test is implementation evidence.
- A build log proves compilation, not timing or behavior. Never report a host
  or simulated result as on-target evidence.

### 6.7 Failure modes

- ISR and task share state without a documented contract -> torn data, rare crashes.
- Task priorities set by intuition -> priority inversion or missed deadline under load.
- Layer skipped "temporarily" -> permanent coupling at the next change.
- Variant handled by cloned code instead of configuration -> fixes diverge.
- Stack sized by guess -> overflow corrupts an unrelated task.
- Architecture approved by silence -> implementation churn later.

## 7. Firmware project structure and dependency rules

### 7.1 Mandatory project layout
Firmware projects must use:
```
project/
|-- app/
|-- module/
|-- interface/
|-- bsp/
|-- platform/
|-- middleware/
|-- docs/
|-- tools/
`-- tests/
```
- `app/` -- state machines, orchestration, startup, task creation. Must not contain register access, HAL calls, or peripheral drivers.
- `module/` -- business logic (motor, imu, control, telemetry, navigation, power). May depend only on `interface/`. Must not access HAL, CMSIS, GPIO/UART/SPI registers.
- `interface/` -- hardware abstraction contracts (gpio_if.h, uart_if.h, ...). Contracts only; no implementation.
- `bsp/` -- board-specific implementation (led, button, buzzer, oled, imu_board). Maps interfaces to hardware; may use platform.
- `platform/` -- vendor-specific code (platform/<target>/core, hal, cmsis, startup, linker). Contains CubeMX/HAL/CMSIS/startup/linker. Must never contain business logic.
- `middleware/` -- third-party (freertos, lwip, fatfs, usb). Isolated from application logic.

### 7.2 Dependency rules
Allowed direction (top-down only): `APP -> MODULE -> INTERFACE -> BSP -> PLATFORM`. Forbidden: `APP -> HAL`, `APP -> STM32_GPIO/UART`, `MODULE -> HAL`, `MODULE -> Register Access`, `MODULE -> CMSIS`, `MODULE -> FreeRTOS internals`, `PLATFORM -> MODULE`, `PLATFORM -> APP`, `BSP -> APP`. No circular dependencies.

### 7.3 Platform isolation rules
All MCU vendor files must reside inside `platform/<target>/` (e.g. `platform/stm32f407/`, `platform/esp32s3/`). Never place generated vendor code in project root. Forbidden at repo root: `/Core`, `/Drivers` -- move into platform directory.

### 7.4 Interface rules
Every hardware service must expose an interface (e.g. `uart_if_t` with function pointers). Modules interact only with interfaces; must not know UART instance, GPIO port, DMA channel, MCU family.

### 7.5 Module rules
Each module owns one responsibility. Good: motor, imu, control, telemetry, storage. Bad: system_manager, all_in_one, utility, misc. Avoid god-modules.

### 7.6 RTOS separation
RTOS task creation belongs to `app/`; business logic belongs to `module/`. Pattern: `TASK -> MODULE API -> INTERFACE -> DRIVER`.

### 7.7 Architecture validation checklist
- [ ] Project follows required directory layout
- [ ] No HAL usage in `app/`
- [ ] No HAL usage in `module/`
- [ ] No register access outside `platform/`
- [ ] No CubeMX code outside `platform/`
- [ ] All peripherals abstracted through interfaces
- [ ] No circular dependencies
- [ ] No business logic inside BSP
- [ ] No business logic inside platform
- [ ] Modules have single responsibility
- [ ] Interfaces contain declarations only
- [ ] Dependency direction is correct

If violations found: report, explain harm, suggest corrected architecture, refactor.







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

