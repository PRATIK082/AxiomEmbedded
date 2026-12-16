---
name: axiom-memory-and-performance-analysis
title: Memory and Performance Analysis
description: >
  Analyzes memory classification, stack/heap budgets and performance hotspots
  against project budgets. Use when memory and performance analysis tasks arise
  in all projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu]

axiom:
  dotted_name: axiom.platform.memory.and.performance.analysis
  domain: platform
  subdomain: performance
  category: verification
  maturity: experimental
  owner: axiom-embedded
  tags: [performance]

  related_skills: []

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [memory/perf report]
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
# Axiom Memory and Performance Analysis

## Purpose
Analyzes memory classification, stack/heap budgets and performance hotspots against project budgets.

Scope: performance (platform). Maturity: experimental. This skill is original AxiomEmbedded content.

## When to Use
- Memory is tight, an allocation fails, or a stack overflow is suspected.
- A timing requirement (period, latency, jitter, data age) must be shown met.
- A feature is about to land that adds a task, queue, buffer or flash image.
- An OTA, filesystem or bootloader layout must be budgeted.
- A performance claim needs a measurement instead of an estimate.

## When Not to Use
- As a substitute for qualified safety/security certification review.
- When the required inputs are absent (record the gap instead of inventing data).
- To tune an algorithm whose correctness is still unproven; fix correctness first.

## Required Inputs
- Repository path and target file list.
- User objective and constraints.
- Exact target part, board revision, toolchain and framework version.
- Declared memory map (flash, RAM regions, external memory, retention regions).
- The numeric budget or quality goal per category (memory, period, latency).
- The representative and worst-case workload that will be measured.

## Optional Inputs
- Existing reports, prior run manifests, tool availability notes.
- Map file and build-size output, allocator implementation, RTOS configuration.
- Trace captures, stack watermark output, queue statistics.

## Prerequisites
- `axiom doctor --skip-tests` green; relevant base skills loaded.
- A build that produces size output and a way to observe runtime counters.

## Execution Workflow
1. Normalize the request into objective, scope, and constraints.
2. Inspect repo context and existing performance artifacts.
3. Build the memory budget table and the timing definitions with the user.
4. Capture a baseline (size output, runtime counters, timing trace).
5. Classify the fault or the opportunity before changing anything.
6. Change one variable; re-measure the same workload.
7. Validate structurally and semantically (scripts/ + checklists/).
8. Record before/after evidence with uncertainty.
9. Produce traceability and review evidence.
10. Summarize assumptions, risks, next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Prefer explicit configuration over invented defaults; flag every assumption.
- Safety/security-relevant outputs require human review (review_required: true).
- No optimization starts without a measurement; no measurement is reported
  without its workload, instrument and uncertainty.
- Free heap total alone never proves that an allocation fits; report the
  largest free block as well.
- A datasheet figure is a budget, not a measurement.
- A speedup that removes a bound, a safety check or a recovery path is rejected.
- When model and measurement disagree, keep both and explain the difference
  before choosing one.
- Measurement with tracing enabled and disabled is two results, not one.

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Deliverables
- Run report under `.axiom/runs/<timestamp>/axiom-memory-and-performance-analysis/`.
- Skill-specific artifacts listed in catalog outputs.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-memory-and-performance-analysis`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Missing inputs invented instead of flagged -> require explicit inputs.
- Unreviewed safety/security output merged -> block at review gate.
- "The part has N KB, so memory is fine" -> separate usable heap, stacks,
  reserved regions and other-core use.
- It compiles -> inspect size output and exercise the runtime allocation paths.
- Stack high-water read in the wrong unit -> record whether the port reports
  words or bytes.
- Measurement taken with logging or a debugger attached -> re-measure without.
- OTA budget counts only the application image -> include staging slot,
  rollback slot, bootloader and metadata.
- Optimizing the loudest function instead of the measured hotspot -> profile
  first.
- Raising a priority or a heap size to hide a fault -> classify exhaustion,
  fragmentation, overwrite, starvation, blocking or measurement distortion
  first.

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

## 1. Memory Budget Model

A budget is a table, and every row has the same columns: allocated, measured
worst case, margin, and failure response.

Categories that must be budgeted separately:
- static data (initialized and zeroed), read-only data, and code/flash
- heap, and each capability heap separately if the allocator has several pools
- each task stack, and the interrupt/exception stack
- ISR state: nested interrupt frames and saved context
- RTOS objects: queues, semaphores, timers, event groups
- DMA descriptors and DMA buffers
- filesystem, when one exists
- bootloader and recovery image
- OTA staging slot, rollback slot, and update metadata

Rules:
- The board label is not a budget. Usable memory is smaller than the total:
  reserved regions, bootloader, other-core use and configuration are
  subtracted with evidence.
- Every category gets a margin and a failure response (fail closed, degrade,
  reject the allocation) before it gets a number.
- Static and dynamic usage are not interchangeable: moving a buffer from the
  heap to a section changes the failure mode, not just the total.

## 2. Fragmentation and DMA-Capable Memory Are Separate Constraints

- Free total is not largest free block. Track both, and track the minimum of
  the largest block over the run.
- An allocation that only succeeds after a reboot proves fragmentation, not
  capacity.
- Capability pools: some allocators serve only certain memory (internal,
  DMA-capable, executable, cached). External memory is not a substitute for
  DMA-capable internal memory.
- Alignment and cache-line restrictions can make a sufficient heap unusable
  for a DMA buffer; record the requirement with the buffer.
- Record the allocator policy: first fit or best fit, block sizes, coalescing,
  and whether free blocks merge.

## 3. Runtime Capture

Capture under representative load and under worst-case load:
- minimum free heap over the whole run
- minimum largest free block
- stack high-water mark per task, in the port's units
- queue depth, high-water mark and drop count
- allocation failures and their call sites
- reset cause and fault records

The sampling interval and instrumentation overhead are part of the record.
A single snapshot is not a measurement; keep the time series or the minimum.

## 4. Timing Model

Never report one number called "latency". Separate:
- period: interval between releases
- execution duration: CPU time the job needs
- blocking duration: time waiting on a lock, queue, bus or interrupt
- data age: from the physical sample to the consumer
- ISR latency: from interrupt request to first ISR instruction
- jitter: variation of each quantity above

Record the clock basis, resolution, wrap period and missed samples. With a
wrapping counter, use modular subtraction with a bounded interval.

## 5. Tracing Changes the Measurement

- Debugger stepping, synchronous logging and text printing change timing.
  Measure with instrumentation off and on, and report both.
- Prefer counters and timestamped events over log text in the hot path.
- State what was instrumented and the expected overhead before trusting a
  delta.
- A measured improvement smaller than the measurement uncertainty is not an
  improvement.

## 6. Measure Instead of Trusting the Model

- The map file, the datasheet and the static estimate are budgets; only the
  runtime capture is a measurement.
- Write a falsifiable hypothesis, for example: "the queue drops because the
  bus blocks longer than one period". Design a bounded before/after test.
- Change one variable at a time and re-run the same workload.
- When model and measurement disagree, the model is wrong until the
  measurement is shown to be invalid.

## 7. Classify the Fault Before Changing Anything

| Class | Typical signal | First response |
|---|---|---|
| Exhaustion | heap or stack monotonically shrinking | budget or bound the consumer |
| Fragmentation | total free OK, largest block small | fixed-size pools, long-lived allocation |
| Overwrite | canary or MPU fault, corrupted neighbors | bounds, canaries, MPU regions |
| Starvation | task never runs at its period | priority, period or work split |
| Blocking | long wait on lock, queue or bus | lock order, queue depth, bus schedule |
| Measurement distortion | timing changes with instrumentation | fix the instrument first |

Raising a priority or a heap size before classification hides the symptom.

## 8. Anti-Rationalization

| Shortcut | Why it is wrong | Instead |
|---|---|---|
| "Datasheet says N KB" | Total includes reserved and other users | Separate heap, stacks, reserved regions |
| "It compiled" | Size output and runtime paths are unexercised | Inspect size output, stress allocations |
| "Make the buffer bigger" | Unbounded growth moves the failure | Bound the protocol and prove the maximum |
| "Allocate on demand everywhere" | Fragmentation and lifetime faults | Fixed pools for long-lived objects |
| "The average current fits" | Peaks reset the device | Budget peak, not average |
| "OTA needs one slot" | Update, rollback and metadata all live somewhere | Budget every slot and the bootloader |

## 9. Evidence Vocabulary

- build-size output, naming toolchain and target
- runtime counters: heap minimum, largest block, stack high-water, queue drops
- timing trace: period, execution, blocking, ISR latency, data age
- before/after table with the one variable that changed
- budget table with margin and failure response per row

Grades per claim: declared (datasheet/config), measured (hardware/trace),
derived (calculation shown), assumed (placeholder), unknown (no source).
A claim without a grade is not evidence.
