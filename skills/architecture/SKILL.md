---
name: architecture
description: >
  System/software architecture views, interface contracts, allocation, and
  evaluation. Use when structuring a system, defining ICDs/APIs, or reviewing
  layering.
version: 1.3.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.architecture
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-architecture-decision-records, axiom-interface-contract-design, axiom-platform-architecture-review]
  checklists: [checklists/architecture-checklist.md]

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
# Architecture skill

System and software architecture for embedded and cyber-physical systems:
views, interface contracts, allocation to hardware/software, and the
architecture evaluation that proves the design satisfies its requirements
before implementation commits cost.

## 1. Purpose and scope

**Purpose.** Define a coherent structure -- components, interfaces, behavior,
and allocation -- that satisfies functional, timing, safety, security, and
resource requirements with recorded rationale.

**In scope.** Architecture views (functional, logical, technical, deployment),
interface definition (APIs, protocols, ICDs), allocation to HW/SW, reference
architectures (AUTOSAR Classic layering, ROS 2 graphs, layered Linux BSP),
architecture evaluation (ATAM-style trade analysis, prototyping of risks), and
ADRs for significant decisions.

**Non-goals.** Detailed design of individual units (see `implementation`) and
project scheduling. Ends at an evaluated, baselined architecture with ADRs.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO/IEC/IEEE 42010 Architecture description | 2022 (3rd ed.) | Viewpoints, views, correspondence rules, ADRs as rationale records | `https://www.iso.org/standard/50508.html` |
| 2 | ISO/IEC/IEEE 15288 System life cycle | 2023 | Architecture definition process, allocation and interface management | `https://www.iso.org/standard/81702.html` |
| 3 | AUTOSAR Classic layered architecture | R24-11 verified baseline (Doc ID 53); R25-11 current | BSW/RTE/Application layering rules | `https://www.autosar.org/standards/classic-platform/` |
| 4 | ISO 26262-4 System level | 2018 | Technical safety concept, system architectural design, ASIL allocation | `https://www.iso.org/standard/68386.html` |

## 3. View discipline

Produce exactly the views the system needs -- no more, no fewer -- but never
fewer than these four for anything above QM:

1. **Functional/logical.** Components and data/control flow answering "what
   does what"; maps 1:1 to system requirements (`requirements` S4).
2. **Technical/software.** Tasks, processes, middleware, OS assignment (RTOS
   tasks per `rtos`, Linux services per `embedded-linux`, ROS nodes per
   `robotics`); timing budgets attached per path.
3. **Deployment/hardware.** Allocation to MCU/MPU/SoC, buses, memories, power
   domains; resource budgets (flash, RAM, CPU, bandwidth) with margin policy
   (>=20% at architecture freeze is the default bar).
4. **Interface view.** Every cross-component interface specified: signatures,
   protocols, timing contracts, error behavior, versioning. Unspecified
   interfaces are the top architecture defect class -- hunt them in review.

## 4. Architecture rules

1. **Layering enforced.** Application logic never touches registers, drivers
   never embed policy (HAL boundary per `mcu` S6, BSW/RTE per `autosar`).
2. **Freedom from interference by construction.** Mixed-criticality functions
   are partitioned in space (MPU/MMU) and time (schedule slots) at
   architecture level -- see `safety` S5, `rtos` S5.
3. **Error model explicit.** Each interface documents failure modes, detection,
   and handling (return codes, safe states, retries with bounds); "cannot
   fail" is not an error model.
4. **Decisions recorded as ADRs.** Any decision affecting safety, security,
   timing, portability, or cost gets an ADR with context, options, decision,
   and consequences -- stored with the architecture, not in chat history.
5. **Risks prototyped.** Top technical risks (new bus, new NPU, unproven RT
   path) are retired by spike prototypes with measured results before detailed
   design -- the prototype report is architecture evidence.

## 5. Review depth selection

Choose the depth before reading code, and record the choice and its reason in
the plan header. Depth depends on how much architecture is in play, not on how
large the diff is.

| Depth | Choose when | What runs |
|---|---|---|
| Full two-phase | New product or subsystem, cross-processor interface, uncertain OS/compute choice, or an explicitly requested architecture review | Every step of Section 6, ending in an explicit approval gate |
| Architecture delta | An existing architecture with a bounded interface, resource, concurrency, or lifecycle change | Only the affected boundaries and their neighbours: re-run the interfaces, budgets, and evaluation axes the change can move; no full re-plan |
| Fast path | An isolated fix with no architecture impact -- no interface, budget, or allocation change | No gate. State `no architecture gate: <reason>` and hand the change to implementation |

When in doubt between delta and fast path, choose delta: an unbudgeted
interface change is how architecture erodes. A fast-path task that discovers a
boundary change stops and re-enters at delta or full depth.

## 6. Architecture workflow

### 6.1 Phase 1 -- plan and decision

1. **Context.** Exact target and revision (part, board, SoC variant), OS/SDK
   versions, existing modules, operating states, users, interfaces, hard
   constraints, resource and timing budgets, power, cost, reliability, and
   unknowns. Tag every statement as fact (with source), assumption, or
   measurement.
2. **Topology.** Draw the actual system: processors and boundaries, hardware
   ownership, ISR/task/process placement, major data and control flows,
   persistent state, boot and update path, reset and recovery. Do not draw a
   topology the silicon does not have.
3. **Interface-first.** Before proposing files, define each module's
   responsibility, inputs and outputs, failure semantics, schema or signature,
   timing expectation, concurrency model, and compatibility rule. An interface
   without an error model is incomplete.
4. **Options and evaluation.** List viable options, including keeping what
   exists. Decline an option only with a stated reason. Rate each option on the
   matrix in Section 7.1.
5. **Decision gate.** State Proceed, Revise, or Reject, name every blocker, and
   list modules in dependency order with the evidence each one needs.
6. **Approval.** Present the plan and ask for explicit approval of that plan
   revision. Silence, time pressure, or a generic "implement it" is not
   approval. A recorded approval for the same revision counts; a material
   change in requirements, hardware, or risk reopens the gate.

### 6.2 Phase 2 -- module oversight

Enter only after approval. Order modules from low to high dependency and run
one loop per module:

**interface -> implementation -> evidence -> checkpoint -> next module**

- **Interface.** Publish the module contract first -- header, schema, endpoint
  -- with lifetime, ownership, error behavior, timing, and versioning.
- **Implementation.** Confined to the approved module and its shared
  contracts.
- **Evidence.** The cheapest credible check the risk requires: build, unit,
  integration, simulation, or on-target. Never report a check as passed unless
  it ran.
- **Checkpoint.** Report with the template in Section 7.4 and stop for
  approval by default.
- **Next module.** Continue only under an explicit batch authorization that is
  bounded in scope and duration.

A material deviation -- an interface assumption broken, a timing budget
exceeded, a partitioning change -- stops the loop and reopens Phase 1. Do not
redesign silently inside implementation.

## 7. Evaluation, decision policy, and templates

### 7.1 Five-axis evaluation matrix

Gate hard constraints first: deadline, safety function, power ceiling, cost
cap, mandated platform, legal limits. An option that violates a non-negotiable
constraint is excluded before any preference rating -- no average or total
score may hide that violation.

| Axis | What a defensible rating answers | Typical evidence |
|---|---|---|
| Hardware efficiency | CPU and DMA load, RAM and flash, bus bandwidth, idle and wake cost | Datasheet limits, measured traces, resource estimates |
| Complexity | Count of stateful parts, coupling, boot order, communication paths, error paths | Component diagram, dependency count |
| Maintainability | Test seams, observability, replaceability, fit with conventions | Interface contracts, test plan, repository structure |
| Real-time behavior | Worst-case blocking, ISR budget, deadline and jitter, priority inversion | Timing budget, scheduling analysis, on-target measurement plan |
| Safety/robustness | Failsafe behavior, timeouts, watchdog, brownout and reboot recovery | Failure-mode table, fault-injection plan, recovery invariants |

Rate every option on every axis as **Good**, **Trade-off**, **Problem**, or
**Unknown**, each with one sentence that names the evidence or the missing
evidence. Add an axis (power, cost, security, upgradeability) only when a
product constraint makes it decisive. Unknown is never renamed Good and never
averaged away.

### 7.2 Decision policy

- **Proceed** -- every known hard constraint is satisfied and each remaining
  Unknown has a bounded validation plan: what will be checked, how, and by
  when.
- **Revise** -- a material concern is correctable, or the evidence needed to
  authorize implementation is missing.
- **Reject** -- no option satisfies a hard constraint, or the risks cannot be
  made acceptable inside the scope.

The matrix is a reasoning aid, not proof. Measurable acceptance criteria still
govern.

### 7.3 Plan template

```text
Architecture plan: <feature> | revision: <id> | depth: full | delta | fast
Context: <requirements, hard constraints, exact target and revision, facts vs assumptions>
Topology: <processors, boundaries, flows, ownership, boot/update, recovery>
Interfaces: <inputs, outputs, owners, error and timing contracts, versions>
Options: <viable options; declined options with reason>
Evaluation: <Good | Trade-off | Problem | Unknown per axis, with justification>
Decision: <Proceed | Revise | Reject>; blockers: <named>
Module order: M1 -> M2 -> M3 (dependency order)
Evidence: <checks required; what is unavailable>
Approval: requested | approved (<source>, revision) | superseded
```

### 7.4 Checkpoint template

```text
Module: <name> [index/total] | approved plan: <revision>
Interface: <published contracts and owners>
Changed files: <paths>
Dependency status: <blocking / non-blocking>
Observed evidence: <command, pass/fail, scope>
Known gaps: <unverified timing, hardware, risks>
Next module: <name> | approval: needed | batch-authorized (<bounds>)
```

### 7.5 Proposed architecture versus demonstrated evidence

Keep two columns in every report: what the design proposes, and what has been
measured. A pin map, timing diagram, or wiring plan is design evidence; only a
measurement or a target log is hardware evidence. State explicitly what has not
been implemented, built, or tested, and never let a proposed interface read as
a verified one.

### 7.6 Architecture decision records

A long-lived decision -- partitioning, OS choice, bus, versioning policy,
safety mechanism -- gets a short ADR: status, context, options, decision,
consequences (good and bad), and the trigger that would reopen it. One decision
per record; supersede instead of rewriting. Store ADRs with the architecture,
not in chat history. Use the dedicated ADR skill for the full format.

### 7.7 Failure modes this workflow catches

- Undocumented interface between two modules -> integration defect after the fact.
- Hardware topology assumed rather than confirmed -> design against silicon that does not exist.
- Proposed design reported as measured -> false confidence before bring-up.
- Aggregate score hides a violated deadline or safety constraint.
- Approval inferred from silence -> implementation proceeds on an unapproved plan.
- Scope grows during implementation without reopening Phase 1.
- Variant or board revision assumed from a similar target -> wrong pins, wrong limits.

## 8. Baselining gates (blocking)

1. All four views present and mutually consistent (correspondence per 42010).
2. Every interface specified with error model and versioning.
3. Resource budgets close with margin; timing budgets allocated per path.
4. Safety/security allocations trace to `safety`/`security` requirements.
5. ADRs recorded for all significant decisions; top risks retired by prototype.

## 9. Verification of this skill (Phase 4 gate)

- Architecture claims trace to requirements via the traceability matrix.
- No implementation starts on an unevaluated architecture (S8).



## 10. Firmware project structure and dependency rules

### 10.1 Mandatory project layout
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

### 10.2 Dependency rules
Allowed direction (top-down only): `APP -> MODULE -> INTERFACE -> BSP -> PLATFORM`. Forbidden: `APP -> HAL`, `APP -> STM32_GPIO/UART`, `MODULE -> HAL`, `MODULE -> Register Access`, `MODULE -> CMSIS`, `MODULE -> FreeRTOS internals`, `PLATFORM -> MODULE`, `PLATFORM -> APP`, `BSP -> APP`. No circular dependencies.

### 10.3 Platform isolation rules
All MCU vendor files must reside inside `platform/<target>/` (e.g. `platform/stm32f407/`, `platform/esp32s3/`). Never place generated vendor code in project root. Forbidden at repo root: `/Core`, `/Drivers` -- move into platform directory.

### 10.4 Interface rules
Every hardware service must expose an interface (e.g. `uart_if_t` with function pointers). Modules interact only with interfaces; must not know UART instance, GPIO port, DMA channel, MCU family.

### 10.5 Module rules
Each module owns one responsibility. Good: motor, imu, control, telemetry, storage. Bad: system_manager, all_in_one, utility, misc. Avoid god-modules.

### 10.6 RTOS separation
RTOS task creation belongs to `app/`; business logic belongs to `module/`. Pattern: `TASK -> MODULE API -> INTERFACE -> DRIVER`.

### 10.7 Architecture validation checklist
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

