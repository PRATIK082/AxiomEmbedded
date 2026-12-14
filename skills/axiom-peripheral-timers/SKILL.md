---
name: axiom-peripheral-timers
title: Peripheral Timers, PWM and RTC Engineering
description: >
  Engineers MCU timers, counters, PWM, capture/compare and RTC subsystems:
  modes, prescalers, deterministic intervals, overflow handling, watchdog
  interaction, interrupt latency, calibration, and platform differences
  (AVR/ESP32/Zephyr), verified on hardware. Use when peripheral timers tasks
  arise in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, bare-metal, rtos]

axiom:
  dotted_name: axiom.platform.peripheral.timers
  domain: platform
  subdomain: timers
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [timers, pwm, rtc, counters]

  related_skills: [drivers, mcu, performance]
  checklists: [checklists/review.yaml]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [timer configuration record, timing verification report]
  mcp_tools: [run_skill, validate_skill]

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [repository path, target files, objective, constraints]
  outputs: [run report, run manifest]
  required_tools: [validate_skill]
  optional_tools: [run_skill]
---
# Axiom Peripheral Timers, PWM and RTC Engineering

## Purpose
Engineers timer, counter, PWM and RTC subsystems with deterministic intervals, bounded interrupt latency,
safe overflow handling, and hardware-verified timing. This skill is original AxiomEmbedded content.

Scope: timers (platform). Maturity: experimental.

## When to Use
- The project needs timer/counter/PWM/RTC design, configuration, or timing verification.
- Inputs listed below are available.

## When Not to Use
- As a substitute for qualified safety/security certification review.
- When the required inputs are absent (record the gap instead of inventing data).

## Required Inputs
- Repository path and target file list.
- User objective and constraints.
- MCU/board clock tree, timer peripheral documentation, and required timing budgets.

## Optional Inputs
- Existing timer drivers, oscilloscope/logic-analyzer captures, prior run manifests.

## Prerequisites
- `axiom doctor --skip-tests` green; relevant base skills loaded (`mcu`, `drivers`, `performance`).

## Execution Workflow
1. Normalize the request into objective, scope, and constraints.
2. Inspect repo context and existing timer artifacts.
3. Select timer mode and clock source per requirement.
4. Generate or modify artifacts (dry-run first).
5. Validate structurally and semantically (scripts/ + checklists/).
6. Run applicable checks; record results.
7. Produce traceability and review evidence.
8. Summarize assumptions, risks, next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Prefer explicit configuration over invented defaults; flag every assumption.
- Safety/security-relevant outputs require human review (review_required: true).
- Hardware timer for time-critical intervals; the RTOS tick is for scheduling, not for precise delays.
- 32-bit (or extended) counter when the interval is a significant fraction of the 16-bit range; 16-bit only with explicit overflow handling.
- Hardware PWM for motor and LED control when available; software PWM only with a proven jitter bound.
- RTC for wall-clock time, a separate monotonic timer for intervals; never mix the two.
- A timer ISR captures events and defers work; it never runs a control law, parsing, or logging.

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Timer modes and selection
- **One-shot**: single delayed event; ensure re-arming is explicit and race-free.
- **Periodic**: fixed cadence; use compare-match or auto-reload with overflow handling.
- **Input capture**: timestamp edges for frequency/pulse-width measurement; guard against missed edges at high rate.
- **Output compare**: schedule future actions; account for compare-register update latency.
- **PWM**: edge- or center-aligned; choose frequency vs duty resolution tradeoff.
- **Quadrature/encoder**: use hardware encoder interface when available; software decoding only with proven jitter bounds.
- **RTC/calendar**: use dedicated low-power timer; keep application timers separate from wall-clock time.

## Prescalers and clocking
- Derive timer clock from a known, stable source; document the clock tree and any bus dividers.
- Compute prescaler as `timer_clock / (desired_tick_rate)` and verify integer divisibility; flag non-integer ratios.
- Prefer 32-bit (or chained 16-bit) counters for long intervals; use 16-bit only with explicit overflow handling.
- Recompute all timing constants when the system clock changes (e.g., low-power modes, clock switching).
- Avoid changing prescaler at runtime unless the timer is stopped and re-synchronized.

## Capture/compare and PWM
- For PWM, document frequency, duty resolution (bits), alignment, and update policy (immediate vs next period).
- Use shadow/buffered compare registers to avoid glitches; update only at period boundary.
- Add dead-time insertion for complementary outputs driving H-bridges; verify no shoot-through.
- For capture, filter input glitches in hardware when available; otherwise validate pulse width plausibility.
- Measure actual PWM frequency/duty with a logic analyzer; do not trust configured values alone.

## Watchdog interaction
- One owner feeds the watchdog, after collecting health evidence (task heartbeats, queue progress, stack margin). Never feed from an ISR or timer that can keep running while the application is stuck.
- For windowed watchdogs, document minimum and maximum feed intervals and verify the feed lands inside the window.
- Keep the watchdog clock independent of the timer under test where possible; persist the reset reason before restarting.
- On timeout: outputs enter their safe state, the reason is stored, and the recovery path (restart, degraded mode, bootloader) is defined and tested.
- Verify watchdog pause behavior in low-power modes; a paused watchdog in deep sleep is a decision, not a default.

## Interrupt latency and deterministic intervals
- Bound ISR execution time (target < 10 us for high-rate timers unless justified).
- Set priorities to protect time-critical timers from lower-priority ISRs and task preemption.
- Measure jitter with a scope/logic analyzer over >= 10^5 cycles; report min/max/mean, the timebase, and the sample count.
- Measure under real load (radio, flash writes, logging, DMA, other interrupts active), and compare with instrumentation off.
- Avoid dynamic allocation and unbounded loops in timer ISRs.
- Use deferred processing (task, work item) for heavy work triggered by timer events.
- Distinguish release jitter (when the ISR starts), execution jitter (how long it runs), and data age (how old the captured value is).

## Overflow and timebase handling
- Detect and count overflows; expose a 64-bit (or extended) monotonic timebase to consumers.
- Handle wrap-around in comparisons using unsigned arithmetic or explicit epoch counters.
- Timestamp events with the extended counter, not raw 16/32-bit values.
- Test overflow boundaries (MAX-1, MAX, 0, 1) in unit tests.

### Elapsed-time and timeout discipline
- Use one monotonic timebase for every timeout and elapsed check; expose it through one function, not scattered raw counters.
- Compare with unsigned modular subtraction and a bounded interval:

  ```c
  uint32_t elapsed = (uint32_t)(now - start);
  if (elapsed >= timeout) { handle_timeout(); }
  ```

  Never compare a wrapping counter with `>` against an absolute deadline.
- Keep intervals well under half the counter range so one subtraction is unambiguous.
- Convert ticks to microseconds or milliseconds in exactly one place; document rounding and never compare a converted value with an unconverted deadline.
- Run timeouts on a clock that keeps running during the wait: account for tickless sleep, a stopped tick, a scheduler that has not started, and low-power timer pauses.
- Bound every wait (ADC or sensor conversion, capture edge, bus transaction, RTC update). A timeout without a defined failure action is not a timeout.

### Debounce and event filtering
- Debounce on stable state: sample periodically, require N consecutive equal samples or a stable interval, then emit one event.
- Never debounce with a blocking delay inside the input path.
- Tie the debounce window to the physical input (bounce duration), not to loop speed; document the value.
- For edges that must not be lost, latch in hardware (capture/compare or GPIO edge interrupt) and decide in a task.

## RTC timekeeping and calibration
- Keep RTC on a dedicated backup domain with independent power; validate retention across reset/power cycle.
- Store epoch and handle leap years/days; document timezone/UTC policy.
- Calibrate against a reference (GPS PPS, TCXO, or network time) and record drift (ppm).
- Apply temperature compensation if the oscillator requires it; document calibration intervals.
- Verify RTC accuracy over the required temperature and voltage range.

## Platform differences
- **AVR**: 8-bit timers with limited prescalers; use CTC mode for precise intervals; watch for 16-bit register access atomicity.
- **ESP32**: use LEDC for PWM, MCPWM for motor control, RMT for precise pulses; APB clock changes with CPU frequency.
- **Zephyr**: use counter API and PWM driver; configure via devicetree; verify board-specific clock sources.
- Abstract platform details behind a driver interface; keep timing math platform-neutral.

## Verification
- Measure timer/PWM frequency and duty with an oscilloscope or logic analyzer; compare against the configured constants.
- Capture a jitter histogram under real load and compare against the budget; report timebase and sample count.
- Run long-duration drift tests for the RTC; record ppm error over the required temperature and voltage range.
- Inject missed-edge, overflow, and timeout scenarios and confirm safe handling at the boundary values.
- Verify behavior across reset, low-power entry/exit, and clock-switch transitions.
- Prove watchdog recovery: force a hang, confirm safe outputs, reset-reason persistence, and the restart path.

## Deliverables
- Timer configuration record (mode, clock, prescaler, period, duty, ISR budget).
- Timing verification report with measurements and pass/fail against budget.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-peripheral-timers`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Prescaler computed for one clock and left unchanged after a clock switch -> recompute and assert the register value at runtime.
- 16-bit counter compared with `>` instead of modular subtraction -> wrap bug at the boundary.
- PWM duty updated mid-period -> glitch; use shadow registers and update at the period boundary.
- Watchdog fed inside the timer ISR that keeps running while the main loop is stuck -> move the feed to a health monitor.
- Jitter measured with logging enabled and reported as the real number -> measure with and without instrumentation.
- RTC retention assumed across a power cycle without a backup-domain test -> test with the main supply removed.
- Capture edge missed at a high input rate -> enable hardware filtering or use a higher-resolution timer.
- Timer ISR doing heavy work (control law, parsing, logging) -> defer to a task.
- Timeout checked against an absolute tick value -> wrap failure; use modular subtraction.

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
- Cross-references: `drivers`, `mcu`, `performance`.
