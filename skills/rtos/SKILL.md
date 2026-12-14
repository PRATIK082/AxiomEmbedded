---
name: rtos
description: >
  RTOS selection, scheduling/IPC rules, MPU partitioning, WCET verification. Use
  for FreeRTOS/Zephyr/ThreadX designs or timing analysis. Use when rtos tasks
  arise in all projects.
version: 1.3.1
domains: [all]
platforms: [mcu, mpu, rtos]

axiom:
  dotted_name: axiom.legacy.rtos
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-rtos-architecture]
  checklists: [checklists/rtos-checklist.md]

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
# rtos -- Real-time operating system capability (template replication 1)

Reusable AxiomEmbedded capability for RTOS selection, configuration,
scheduling analysis, and verification on MCU/MPU targets.

> Structure replicates the `mcu` template (see `docs/adr/0001-mcu-template.md`
> and `docs/adr/0002-rtos.md`). RTOS choice is safety-relevant: every
> scheduling decision must trace to a timing requirement.

## Objectives

- Select an RTOS (FreeRTOS 202604 LTS / Zephyr LTS / bare-metal) against
  determinism, footprint, safety, and ecosystem requirements.
- Configure tasks, priorities, IPC, timers, and memory protection (MPU regions).
- Prove schedulability (WCET budgets, priority assignment, stack sizing).
- Verify with host simulation, on-target timing tests, and fault injection.

## Prerequisites

- MCU capability delivered (`skills/mcu/`): clock tree, MPU, debug access.
- Timing requirements: periods, deadlines, jitter bounds per safety goal.
- Toolchain: `gcc-arm-none-eabi` or `clang`; CMake >= 3.20.
- Domain overlay loaded when applicable: `domains/automotive/`, `domains/aerospace/`, `domains/industrial/`.

## Outcomes

- `requirements/rtos-requirements.md` tracing SYS-xxx to RTOS-xxx (task sets, deadlines, ASIL/DAL).
- `architecture/rtos-architecture.md`: RTOS choice rationale, task/priority table, IPC map, MPU region plan.
- `src/` + `headers/` application tasks with Doxygen APIs, MISRA C:2025 clean.
- `test/` with host unit tests, timing tests, stack-overflow and deadline-miss injection.
- `build/` CMake project, zero warnings with `-Wall -Wextra -Werror` on gcc and clang.
- `evidence/` linking every claim to a standard clause and a test result.

## Time estimate

- Selection + architecture: 2-3 days. Configuration + integration: 3-5 days. Timing verification: 3-5 days.

## Resources

- FreeRTOS 202604 LTS (kernel 11.3.0, security hardening, expanded MPU support,
  MQTT v5.0, supported to 2028-04-30):
  `https://www.freertos.org/Community/Blogs/2026/freertos-202604-lts-now-available`
- FreeRTOS LTS libraries and changelog:
  `https://github.com/FreeRTOS/FreeRTOS-LTS/blob/202604-LTS/CHANGELOG.md`
- Zephyr documentation (v4.x, 3.7 LTS lineage, 1000+ boards, POSIX PSE51/PSE52 subsets,
  tickless scheduler, Kconfig/Devicetree):
  `https://docs.zephyrproject.org/latest/index.html`
- Zephyr 2025 overview (LTS 2+ year policy, West meta-tool, power management):
  `https://www.zephyrproject.org/wp-content/uploads/2025/06/Zephyr-Overview-20250626.pdf`
- MISRA C:2025: `https://misra.org.uk/misra-c`

## RTOS selection guide

| Option | Use when |
| --- | --- |
| Bare-metal | Timing analysis proves a super-loop/event core meets all deadlines; smallest footprint |
| FreeRTOS 202604 LTS | Preemptive scheduling, MPU task isolation, MQTT/IoT libraries, 2-year LTS stability to 2028-04-30 |
| Zephyr LTS | POSIX subsets ease porting, Devicetree + 1000+ board support, tickless low-power scheduler, native Linux emulation for host tests |

## Scheduling and IPC rules

- Fixed-priority preemptive by default; document every priority assignment against
  rate-monotonic or deadline-monotonic analysis.
- Priority inheritance (or ceiling) on every mutex shared across priorities -- no
  unbounded priority inversion.
- Prefer queues/message-passing over shared memory; guard shared state with
  explicit ownership (`rules/baseline.yaml`: no-implicit-state, explicit-error-handling).
- Bound every ISR and deferred handler (max complexity 15); ISRs signal, tasks work.
- Size every stack analytically plus guard regions; prove overflow detection
  (MPU guard or stack watermark checked in test).

## Memory protection

- FreeRTOS 202604 LTS claims fewer MPU regions -- reserve the remainder for
  application task isolation (kernel/flash, task stacks, peripheral guards).
- Unprivileged tasks by default; privilege escalation only via audited gates.
- Map claims to `rules/security.yaml` and the active domain overlay.

## Timing verification

- WCET budget per task; measured worst-case on target plus margin, recorded in `evidence/`.
- Deadline-miss injection (`skills/fault-injection/`): overload, ISR storm, clock drift.
- Watchdog strategy: task-aware (window/checkpoint) rather than a blind kick.
- Coverage targets from `configs/skill-update.yaml`: ASIL A/DAL D 100% statement+branch;
  ASIL B/DAL C adds recommended MC/DC; ASIL C-D/DAL A-B requires MC/DC.

## Build

- `cmake_minimum_required(VERSION 3.20)`; presets for `debug`, `release`, `hil`.
- Flags: `-Wall -Wextra -Werror` on gcc and clang.
- FreeRTOS: pin the `202604.01-LTS` tag; Zephyr: pin West manifest revision -- never float.
- Static analysis in CI: MISRA checker + `rules/c.yaml` + `rules/embedded-baseline.yaml`.

## Test strategy

- Host: unit tests with mocked kernel ports; Zephyr native-emulation runs for logic.
- Target: timing tests (logic-analyzer or cycle-counter traces), MPU-fault tests,
  stack-guard tests, tickless-sleep current measurement.
- HIL: full task set under injected faults; watchdog and brown-out recovery proven.

## Traceability

- `traceability-matrix.schema.json`: every SYS-xxx -> RTOS-xxx -> `src/` file -> `test/` case -> evidence id.
- No orphan task, no orphan test. `scripts/verify_skill.py --skill rtos` enforces presence.

## Compliance mapping (via domain overlays, not duplication)

- Automotive: ISO 26262-6 software level (ASIL A-D); scheduling freedom-from-interference
  argued in the overlay, not here.
- Aerospace/defense: DO-178C objectives per DAL; tool qualification via DO-330 where claimed.
- Industrial: IEC 61508 SIL via `domains/` overlays. Never claim certification from this
  heuristic skill -- produce audit-ready evidence only.

## Verification checklist (gate: all must pass)

1. `scripts/verify_skill.py --skill rtos` -> PASS.
2. CMake configure + build, gcc and clang, zero warnings.
3. Unit + timing tests green at the required coverage.
4. MISRA C:2025 scan: zero mandatory/required violations or deviated with rationale.
5. Traceability matrix complete; standards cited with number + version + clause + URL.
6. Scheduling/timing deltas flagged for human review before PR (safety-relevant).

Load task-specific domain/platform/rule overlays before execution.

## 7. RTOS task architecture rules

### 7.1 One task, one responsibility
Each task owns exactly one functional domain. Forbidden: monolithic super-task mixing sensor read, PID, OLED, UART, flash in one loop. Decompose into sensor_task, control_task, telemetry_task, logger_task.

### 7.2 Task classification
- **Acquisition task** (imu_task, adc_task, encoder_task, gps_task): acquire raw data, publish via queue/event. Must not contain control algorithms, logging, or protocol processing.
- **Control task** (attitude_task, motor_control_task, balance_task): compute control outputs, enforce timing via `osDelayUntil`/`vTaskDelayUntil`. Must not contain SPI/I2C register access, display refresh, file I/O.
- **Communication task** (uart_task, can_task, usb_task, ethernet_task): protocol encoding/decoding, buffer management, forward data to queues. Must not contain control law or business logic.
- **Service task** (logger_task, storage_task, monitor_task, health_check_task): background housekeeping, health monitoring, logging. Must not contain real-time control or sensor acquisition.

### 7.3 Scheduling rules
Periodic tasks must use fixed-rate scheduling (`osDelayUntil`/`vTaskDelayUntil`), not `osDelay` (which drifts by execution time).

### 7.4 Priority rules
Assign priority by real-time criticality: Control Task (highest) -> Sensor Task -> Communication Task -> Service/Logging Task -> Idle. Control-related interrupts must have higher priority than communication interrupts.

### 7.5 Inter-task communication rules
Shared data between tasks must never use bare global variables. Use:
- Queue -- for data streams (`imu_task -> [queue] -> control_task`).
- Event flags -- for state notification (DMA complete, data ready, GPS lock).
- Mutex -- for shared resources (flash, SD card, shared buffer). Do not use mutex as message-passing.
ISR-to-task handoff via queue/event (`FromISR` APIs), not shared globals.

### 7.6 ISR cooperation rules
ISRs must be minimal. Allowed: set event flag, send to queue (ISR-safe API), release semaphore (ISR-safe), start DMA. Forbidden in ISR: `printf`, `malloc`/`free`, floating-point math, protocol parsing, control algorithm math, blocking calls. DMA post-processing runs in task context, not ISR.

### 7.7 Resource ownership rules
Every hardware resource has exactly one owning task. Multiple tasks must not write the same UART directly; route through a single owner via queue.

### 7.8 Watchdog rules
Every RTOS project must include a watchdog/health-monitor: task liveness heartbeats, queue depth checks, stack high-water marks. One owner feeds the watchdog only after collecting that evidence; feeding from an ISR or from every task masks a stuck system. See section 9 step 7.

### 7.9 Timing documentation
Document per periodic task: Task, Hz, Priority, Stack, WCET (worst-case execution time). The full task record template is in section 10.1; a task without a record is unverified.

### 7.10 RTOS validation checklist
- [ ] Each task has single, clearly defined responsibility
- [ ] No super-tasks mixing acquisition, control, communication
- [ ] Periodic tasks use `osDelayUntil`/`vTaskDelayUntil`
- [ ] Priorities assigned by real-time criticality
- [ ] ISRs contain no printf, malloc, float math, protocol parsing, control logic
- [ ] ISR-to-task handoff via queue or event
- [ ] Inter-task communication uses queues/events/mutexes, not bare extern globals
- [ ] Control loops not coupled to communication timing
- [ ] DMA post-processing in task context
- [ ] Each hardware resource has single owning task
- [ ] Watchdog/health monitor exists
- [ ] Timing parameters (period, priority, stack, WCET) documented

### 7.11 Auto-fix strategy
Identify task responsibility overlap or ISR overreach; split monolithic tasks; replace bare global sharing with queues/events/mutexes; move heavy ISR work into task context via deferred processing; introduce resource ownership model; reassign priorities; regenerate RTOS architecture and task documentation.

## 8. ISR design rules (Fast In, Fast Out)

### 8.1 Core principle
ISRs capture events; tasks process business logic. ISRs measured in microseconds.

### 8.2 Allowed in ISR (event capture only)
Read hardware status register, clear interrupt flag, capture timestamp, copy bounded data to buffer, set event flag, send to queue, give semaphore, start DMA, wake task, increment bounded counter.

### 8.3 Forbidden in ISR (business processing)
Protocol parsing, attitude estimation, PID/control law, Kalman filter, path planning/navigation, file system ops, flash write/erase, network processing, display refresh, logging, complex loops with non-constant bounds, blocking calls.

### 8.4 Execution time budget
| ISR Type | Max recommended |
|----------|-----------------|
| GPIO | < 5 us |
| UART | < 10 us |
| SPI | < 10 us |
| DMA | < 10 us |
| I2C | < 15 us |
| CAN | < 20 us |
| Timer | < 20 us |
No unbounded loops in ISR.

### 8.5 Strict rules
- `printf` strictly forbidden in ISR (blocking, non-deterministic, not reentrant).
- `malloc`/`calloc`/`realloc`/`free` forbidden in ISR.
- Extensive floating-point math forbidden in ISR.
- HAL blocking operations (`HAL_UART_Transmit` with timeout, `HAL_Delay`) forbidden; dispatch calls (`HAL_UART_IRQHandler`) allowed.
- RTOS integration must use `FromISR` variants (`xQueueSendFromISR`, `vTaskNotifyGiveFromISR`, `xSemaphoreGiveFromISR`, `portYIELD_FROM_ISR`).
- Interrupt priority reflects real-time criticality: Timer Control (highest) -> DMA -> SPI/I2C -> UART -> EXTI (lowest). Control interrupts higher than communication.
- Shared data must use queue, double buffer, or event flag -- not unstructured shared globals. Ring buffer for UART RX.
- Timer ISR: only system tick, periodic event flags, input capture timestamps, counter increment. No PID, telemetry, sensor fusion.

### 8.6 ISR patterns
- Flag pattern (single binary event)
- Queue pattern (data streaming)
- Event pattern (task notification)
- Ring buffer pattern (buffered UART RX)

### 8.7 Flight controller special rules
Forbidden: running Mahony/PID inside IMU data-ready ISR (`IMU IRQ -> Mahony -> PID -> PWM` all in ISR). Required: `IMU IRQ -> [TaskNotify] -> Control Task (1 kHz) -> Mahony -> PID -> PWM`.

### 8.8 ISR validation checklist
- [ ] ISR has single, clearly defined responsibility
- [ ] ISR execution time bounded and predictable
- [ ] No complex loops with variable bounds
- [ ] No protocol parsing in ISR
- [ ] No control algorithm computation in ISR
- [ ] No printf or logging in ISR
- [ ] No malloc/free or heap operations in ISR
- [ ] No blocking calls in ISR
- [ ] RTOS FromISR APIs used where applicable
- [ ] Interrupt flag correctly cleared
- [ ] Event notification or queue used for ISR->task handoff
- [ ] ISR responsibilities separated from task responsibilities
- [ ] No business logic in ISR
- [ ] DMA ISR defers processing to task context
- [ ] if RTOS: portYIELD_FROM_ISR() called when task wake requested

### 8.9 Auto-fix strategy
Identify heavy operations in ISR; move into task context; replace direct shared-variable communication with queue/event/ring buffer; replace blocking APIs with non-blocking or FromISR variants; introduce ring buffer for serial data; recalculate worst-case interrupt latency; revalidate.

## 9. Non-blocking control procedure

A time-sensitive path must never wait inside a library call. Produce this record before writing the code, then update it with measurements.

1. **Task table first.** For every periodic or event-driven activity record: period or trigger, deadline, worst-case execution time (WCET), priority, blocking calls it can make, and the response to a miss. Unknown values are marked `unverified`, never guessed.
2. **Name every blocking call.** Bus transfers, flash/NVS writes, logging, socket sends, allocation, and mutex waits each get a maximum blocking time, or leave the time-sensitive path. A shorter delay is still a delay.
3. **Compare elapsed time wrap-safe.** Use unsigned subtraction on a monotonic counter:

   ```c
   if ((uint32_t)(now - last) >= period) {
       last += period;          /* keep phase; do not assign last = now */
       run_periodic_work();
   }
   ```

   Never compare raw timestamps with `<` or `>`. Test the boundary values (MAX-1, MAX, 0, 1).
4. **Model multi-step work as an explicit state machine.** Each state has an entry action, bounded work, an exit condition, and a timeout. An enum alone is not a state machine: transitions must be timed and timeouts handled.
5. **Debounce on stable state.** Sample the input periodically, require N consecutive equal samples (or a stable interval), then emit one event. Never debounce with a blocking pause.
6. **Bound every wait.** Serial framing, retries, sensor conversion, and network connect each get an iteration cap or deadline check, plus a defined result when the bound is reached.
7. **Define watchdog ownership.** One component feeds the watchdog, and only after collecting health evidence from the tasks that must make progress. On timeout: outputs go to their safe state, the reason is persisted, and the recovery path (reset, degraded mode, controlled restart) is defined and tested.
8. **Measure under real load.** Report loop latency and task jitter with radio, storage, logging, and actuators active. A quiet-bench measurement is not evidence for the deadline.

## 10. RTOS task record and data-path decisions

### 10.1 Task record (one per task, ISR or work item)

| Field | What to record |
|---|---|
| Period / trigger | Fixed period in ticks or milliseconds, or the event that releases it |
| Deadline | Release-to-completion limit, kept separate from the period |
| WCET | Measured worst case on target plus margin, with the load conditions |
| Priority | Rate-monotonic, deadline-monotonic, or a documented exception |
| Affinity | Core restriction or none, and why |
| Stack | Location (internal SRAM, external RAM) and size in the port's units; high-water mark after the worst-case test |
| Blocking calls | Every call that can wait, with its bound |
| Failure response | Behavior on timeout, overflow, or stale input |

### 10.2 Queue depth and overflow are deliberate decisions

- Size from the burst rate times the worst-case consumer latency, plus a margin; record the calculation.
- Choose and document one overflow policy: drop newest, drop oldest, overwrite, or block. Each implies different product behavior; "it never fills" is not a policy.
- Count and report drops. A silent drop is a defect. Expose depth and high-water mark as telemetry.

### 10.3 Latest value versus lossless order

- State-like data (setpoint, status, latest sample) uses a single-slot snapshot or overwrite: the consumer always reads the newest value and never lags.
- Events (commands, edges, transactions) need lossless ordering: a queue with documented depth and overflow response.
- Mixing both in one queue produces either stale events or hidden drops. Decide per data type.

### 10.4 Memory placement and allocation

- Static allocation: create tasks, queues, timers, and semaphores at build time or during init. No heap allocation after the scheduler starts unless through a bounded pool with a measured worst case and a failure response.
- Hot control data (stacks, control blocks, DMA descriptors, current buffers) stays in internal fast DMA-capable memory. External RAM is for cold or bulk data, and only with measured latency.
- Stack sizing: analytic estimate plus guard plus measured high-water after the worst case; state the unit (bytes or words) for that port.

## 11. Deadline discipline

- **Data age is not execution time.** Measure when the sample was taken and when the task ran. A fast task consuming an old sample still misses the control deadline.
- Keep out of a time-sensitive tick unless measured and budgeted: I2C/SPI waits, synchronous logging, socket sends, flash/NVS erase or write, unbounded allocation, and mutexes held by a slow task.
- Reserve headroom for interrupts, radio, idle and watchdog work, and contention. Utilization near 100% is not a design.
- Define these before tuning: stale sensor (hold, degrade, or safe state), deadline miss (log, skip, degrade, or reset), lost command (retry, timeout, or safe state).
- Tuning order: fix blocking and unbounded paths, measure, then adjust periods or priorities. Raising priority to hide a blocking call is not a fix.

## 12. Kernel services for modular firmware

- **Publish/subscribe channels as the inter-module backbone.** Modules depend on channel definitions, not on each other. Use a channel protected for coherent multi-field data, and a queue-backed subscriber when order matters. Keep listeners short: a listener runs in the publisher's context.
- **Explicit lifecycle state machines.** Per module: uninitialized, initializing, ready, active, degraded, error, recovering. Entry and exit actions own resources; transitions are event-driven, not scattered polling flags.
- **Deferrable work items.** Push non-critical work from an ISR or high-priority context to a work queue; use delayable items for timeouts and debounce. Keep each handler bounded and monitor its queue depth.
- **Batched transmission when idle.** Accumulate samples or updates, reschedule a delayable work item on every new sample, and transmit only after the idle timeout expires. Compose it with the module lifecycle state machine (collecting, sending, idle) and with system power management so the radio stays off while waiting. The timeout is a data-freshness decision: the pattern trades latency for radio on-time and must not be used for lossless event streams.
- **Settings persistence.** Store configuration behind a settings or key-value layer over non-volatile storage, not raw flash writes. Version the schema, validate on load, fall back to defaults on corruption, and never persist on every sample.

## 13. Anti-rationalization

| Shortcut | Why it fails | Required reasoning |
|---|---|---|
| "A shorter delay is fine." | Any blocking wait breaks the deadline argument. | Show the deadline and the blocking bound, or replace the wait with a state machine. |
| "It is fast on USB power." | Bench conditions hide radio, storage, and actuator load. | Measure with the real load and the real power mode. |
| "The enum makes it a state machine." | An enum without timed transitions, entry/exit actions, and timeouts is a variable. | Define transitions, guards, timeouts, and failure states. |
| "Feed the watchdog everywhere." | Feeding from any context hides a stuck task. | One owner, health evidence, safe output state, recovery path. |
| "The tick counter never wraps." | It does, at a boundary the test will eventually hit. | Use unsigned subtraction and test the boundary. |
| "Give it the highest priority." | Priority creates neither a deadline nor headroom. | Show the timing budget, WCET, and headroom; justify the assignment. |
| "The queue is big enough." | Uncalculated depth is a guess. | Size from burst rate and consumer latency; count drops. |
| "Optimize later." | Unbounded paths and heap churn invalidate every timing claim. | Bound now, measure now, tune after. |

## Copyright-safe standards references

No normative text from any standard is reproduced here. Only rule identifiers,
clause numbers, applicability metadata, and project-authored interpretations
are stored; verification is against the cited edition.

### Rule ID -> clause map

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| realtime-deadline-guarantee | Schedulability analysis | HIGH |
| safety-stack-overflow-prevention | Stack overflow detection | MEDIUM |
| security-task-isolation | Task isolation / MPU | MEDIUM |
| misra-c-rtos-api-usage | RTOS API usage rules | MEDIUM |
| determinism-jitter-budget | Jitter / determinism | MEDIUM |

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
| realtime-deadline-guarantee | HIGH |
| safety-stack-overflow-prevention | MEDIUM |
| security-task-isolation | MEDIUM |
| misra-c-rtos-api-usage | MEDIUM |
| determinism-jitter-budget | MEDIUM |

## Deviation management

Any deviation from a rule or standard in this skill must be recorded as a
first-class artifact (not a code comment) with all of the following:

- Rule ID
- Reason
- File / location
- Approver
- Date

Deviations against CRITICAL rules require a safety/security lead approval and
an impact assessment. Store deviation records under the project evidence or
change-control location and link them in the traceability matrix.

## Builder + reviewer pairing

This skill produces reviewable artifacts. Its outputs must be
independently checked by a human reviewer or the domain review skill
before acceptance; solo use requires an explicit waiver recorded in
the deviation log.

## Three-zone autonomy

Autonomy is zoned by risk; the V&V boundary is the automation boundary.

- Core / evidence zone (AI no access, human accountable): certified or
  qualified artifacts, evidence records, safety/security-critical code, and
  release baselines. AI must not read or write here without an explicit
  human-approved change request.
- Gray zone (AI assistant + HITL): AI plans and drafts; a human decides and
  approves each step. Architecture, requirements, tests with safety impact,
  and verification-affecting configuration live here.
- Non-critical zone (AI unrestricted): documentation, examples, scaffolding,
  low-risk refactors, and tooling glue.

This skill's outputs are treated as gray-zone by default; AI may draft but
a human approves. AI must never act autonomously in the core/evidence zone.

