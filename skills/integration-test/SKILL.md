---
name: integration-test
description: >
  Incremental integration strategy, HIL discipline, and timing integration. Use
  when bringing up combined HW/SW or planning integration stages.
version: 1.3.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.integration-test
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy, vv, integration]

  related_skills: [axiom-hil-test-planning, axiom-test-automation, axiom-validation-orchestrator]
  checklists: [checklists/integration-test-checklist.md]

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

# Integration-Test skill

Verification of unit interactions and HW/SW interfaces: module integration,
driver/hardware integration, and subsystem integration up to HIL -- the middle
levels of the V-model right arm.

## 1. Purpose and scope

**Purpose.** Prove that units which pass in isolation work together and against
real hardware peripherals, buses, and timing.

**In scope.** Integration strategy (big-bang never; incremental top-down /
bottom-up / sandwich), interface test harnesses, driver-on-target testing,
bus/protocol conformance (I2C/SPI/UART/CAN/Ethernet), timing integration, and
HIL rig design and qualification.

**Non-goals.** Single-unit verification (see `unit-test`), end-to-end system
behavior (see `system-test`).

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO 26262-6 Software level | 2018 | S10 software integration and testing, Table 10 methods per ASIL | `https://www.iso.org/standard/68389.html` |
| 2 | ISO 26262-4 System level | 2018 | S7 system integration, hardware-software interface verification | `https://www.iso.org/standard/68386.html` |
| 3 | ISTQB Certified Tester | CTFL v4.0 (2023); CT-ATLaS agile track | Integration test levels and entry/exit criteria | `https://www.istqb.org/certifications/certified-tester-foundation-level/` |

## 3. Integration strategy rules

1. **Incremental, interface-ordered.** `[CRITICAL]` Integrate in dependency
   order with stubs for not-yet-ready units; each increment adds one interface
   and its tests. Big-bang integration is a planning defect.
2. **Test the interface, not the units.** `[HIGH]` Integration cases target
   data flow, sequencing, error propagation, resource contention, and timing
   across the boundary -- re-running unit cases at this level wastes the rig.
3. **Hardware-in-the-loop early.** `[HIGH]` Driver and bus integration runs on
   target from the first increment (dev boards, then EVT hardware); host-only
   simulation of peripheral timing is not integration evidence.
4. **Fault injection at boundaries.** `[CRITICAL]` Every interface test plan
   includes corrupted data, timeouts, bus errors, and peer-reset cases -- the
   failure modes units never see in isolation (feeds `fault-injection`
   campaigns).
5. **Rig qualification.** `[HIGH]` HIL rigs are calibrated and versioned
   (hardware rev, fixture SW, scripts); a test failure must be attributable to
   product or rig unambiguously -- otherwise the rig, not the product, is
   debugged first.

## 4. Timing integration

Measure end-to-end latencies across integrated paths (sensor -> processing ->
actuator) under load; compare against budgets allocated in `architecture` S3
and WCET analysis in `rtos` S5. Budget overruns at integration trigger
re-allocation with an ADR, not silent margin consumption.

## 5. Advanced V&V patterns (P1)

### 5.1 Multi-DUT testing `[HIGH]`
Synchronize multiple DUTs with per-device options (identity, firmware hash,
channel map). Share one suite; parameterize per DUT. Required for gateway,
multi-node bus, and redundancy tests.

### 5.2 Labgrid architecture `[MEDIUM]`
Adopt coordinator/exporter/RemotePlace model: managed resources bound to
places, Strategy pattern for boot states (off/bootloader/application). Shared
rigs served via exporter with per-place locking. Generate Labgrid env files
from `board_config.yaml`.

### 5.3 RESD sensor replay `[MEDIUM]`
Deterministic HIL sensor-data replay using recorded sensor streams (RESD) so
integration cases reproduce field conditions. Replay must preserve timestamps
and sampling cadence; document replay fidelity limits.

### 5.4 Cloud emulation for hardware-free CI `[MEDIUM]`
Use Wokwi/esp-emu/QEMU for hardware-free integration smoke in CI; promote to
physical rig before release. Emulation covers logic only; timing claims need
hardware.

## 6. The five-layer test ladder

Every claim stops at the strongest layer actually executed. Layers are ordered
host < simulation < build < target < system: a pass at an earlier layer never
satisfies a later one, and every result is reported at the layer where it ran.

| Layer | Typical backend | Proves | Does not prove |
|---|---|---|---|
| Host | Native build of portable logic with doubles | Deterministic logic, protocol state machines, error paths, arithmetic | Pin voltage, wiring, interrupt timing, memory map, target compiler behavior |
| Simulation | Instruction-set or device model of the target | Target-code boot smoke, modeled driver state machines, IPC over modeled buses, scripted error paths | Electrical behavior, bus signal integrity, clock/oscillator tolerance, analog fidelity, DMA/cache effects the model omits, power |
| Build | Pinned cross-toolchain, pristine configure | Source and dependencies compile and link for the exact target and configuration | That the image runs, or that behavior matches requirements |
| Target | Real board, probe, instruments | Observed hardware behavior: boot, pinmux, interrupts, timing, reset, watchdog, brownout, bus faults | Field reliability, environmental margins, manufacturing variation |
| System | Integrated product in a representative environment | Requirement satisfied in an end-to-end scenario | Deployment safety, all operating conditions |

Rules:

1. **Cheapest faithful backend per claim.** `[CRITICAL]` Start at host for
   portable logic. Use simulation only if the model represents what the claim
   needs; otherwise mark the claim BLOCKED_BY_MODEL and use hardware, improve
   the model, or narrow the claim. Electrical, power, timing and reset claims
   always need real hardware and instruments -- no model stands in for them.
2. **Label every result with its layer.** `[HIGH]` A summary that mixes layers
   into one pass percentage is invalid.
3. **No promotion by assumption.** `[CRITICAL]` Do not carry a host pass into a
   simulation or target report, and never convert a simulation pass into HIL
   evidence.
4. **Downgrade on model gaps.** `[HIGH]` If a needed peripheral, interrupt path
   or timing behavior is not modeled, the simulation result is at most
   APPROXIMATE for that claim (S7).

## 7. Emulator project files and model fidelity

An emulator-based integration setup is four artifacts with separate owners:

| Artifact | Owns | Does not own |
|---|---|---|
| Board topology file | CPU, memory map, peripherals, registers, interrupt wiring, board connections | The production device tree or an electrical schematic |
| Setup script | Machine setup, model load, firmware image, terminals, virtual connections, execution control | Assertions |
| Executable check suite | Stimulus, assertions, automatic setup/teardown | The model itself |
| Firmware image | Exact target-architecture ELF built from the project revision and toolchain; record its SHA-256 | Model behavior |

- `[HIGH]` Prefer a small script extending a verified existing board model over
  copying an unrelated board.
- `[HIGH]` Avoid double-loading the firmware or double-starting the machine;
  know which script loads the image and which starts execution.
- `[MEDIUM]` A monitor smoke test (the emulator responds) proves harness health
  only, not firmware correctness.
- `[HIGH]` Object names and keyword signatures come from the installed version
  and the loaded topology, never from memory or snippets.

Fidelity classification, per claim:

| Class | Meaning | Strongest allowed claim |
|---|---|---|
| SUPPORTED | The model implements the behavior the claim depends on, and it was exercised by an assertion. | PASS |
| APPROXIMATE | The model implements a simplification (timing, analog value, queue depth). | PASS WITH LIMITS -- state the deviation |
| MISSING | The model lacks the peripheral, register, interrupt or timing behavior. | BLOCKED_BY_MODEL -- never PASS |
| UNVERIFIED | Nobody checked whether the model represents it. | INCOMPLETE -- check before claiming |

A running emulator is not proof of all device semantics. Record the model
version, topology hash, firmware hash, setup-script hash and check-suite
revision with every result.

## 8. Exit gates (blocking)

1. All planned interfaces integrated in dependency order with evidence per link.
2. Interface fault-injection cases pass; error propagation matches the
   architecture error model.
3. Timing measurements within allocated budgets on target hardware.
4. Rig configuration recorded; failures attributable product-vs-rig.
5. Traceability updated: every software integration requirement has its test
   result in the matrix.
6. Every reported result carries its ladder layer and, for simulation, its
   fidelity class.

## 9. Standards rule map (copyright-safe: IDs + clauses only)

| Rule ID | Standard clause | Intent (paraphrased) |
|---|---|---|
| IT-R1 | ISO 26262-6 S10, Table 10 | Software integration test methods per ASIL |
| IT-R2 | ISO 26262-4 S7 | System integration and HW/SW interface verification |
| IT-R3 | ISO/IEC/IEEE 29119-2 | Test process and entry/exit criteria |

## 10. Verification of this skill (Phase 4 gate)

- No big-bang integration accepted as a strategy.
- Timing evidence measured on target, not simulated.
- Every claim names its ladder layer; no earlier layer counted as a later one.
- Simulation claims cite a fidelity class and the model identity.

## Workflow

1. Freeze the integration plan: interfaces, dependency order, target hardware.
2. For each requirement, state the claim and pick the cheapest faithful layer
   (S6).
3. Build the harness for that layer; record toolchain, model and image hashes.
4. Execute interface and fault-injection cases; classify simulation fidelity.
5. Measure timing on target against the allocated budget.
6. Attribute every failure to product or rig before debugging.
7. Update traceability and archive evidence under `.axiom/runs/`.

## Acceptance

All checklist gates pass; findings carry severity plus evidence plus action.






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

- `references/standard-map.md`
- `references/vv-patterns.md`
