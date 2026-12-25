---
name: embedded-cpp
description: >
  Bounded C++17 subset, no-exceptions/RTTI policy, RAII drivers. Use when
  writing C++ firmware or HALs.
version: 1.2.1
domains: [all]
platforms: [mcu, mpu, bare-metal, rtos]

axiom:
  dotted_name: axiom.legacy.embedded-cpp
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: []
  checklists: [checklists/embedded-cpp-checklist.md]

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
# Embedded-C++ skill

Idiomatic, safe C++ for embedded targets: modern subset (C++17), zero-cost
abstractions, deterministic resource management (RAII, no exceptions where
forbidden), template discipline, and MISRA C++:2023 conformance.

## 1. Purpose and scope

**Purpose.** Use C++ where its abstractions earn their keep -- type-safe
drivers, compile-time configuration, testable interfaces -- without paying in
unpredictability.

**In scope.** C++17 subset selection, RAII and deterministic lifetimes,
no-exception design, template/policy-based drivers, `constexpr` configuration,
static polymorphism (CRTP) vs virtuals policy, and C++-specific review checks.

**Non-goals.** Heap-heavy or RTTI/exception-based designs on constrained
targets; OS userspace C++ (follow `embedded-linux` plus standard practice).
Builds on `implementation` and `mcu`.

## 2. Normative sources (verified Phase 2, high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO C++17 | ISO/IEC 14882:2017 | Language baseline for safety-related embedded C++ | `https://www.iso.org/standard/68564.html` |
| 2 | MISRA C++ | MISRA C++:2023 (merged AUTOSAR C++14 rules, C++17) | Safety-related C++ subset | `https://misra.org.uk/` |
| 3 | AUTOSAR C++14 | R22-11 / R23-11 (superseded by MISRA C++:2023) | Historical basis; cite MISRA C++:2023 for new work | `https://www.autosar.org/standards/adaptive-platform/` |
| 4 | CERT C++ | Current | Secure-coding rules for C++ | `https://wiki.sei.cmu.edu/confluence/display/cplusplus/SEI+CERT+C%2B%2B+Coding+Standard` |

## 3. Subset rules

1. **C++17, bounded.** No exceptions on constrained targets (`-fno-exceptions`;
   error codes or `std::optional`/`expected`-style results); RTTI off
   (`-fno-rtti`) unless a documented use case survives review. Each relaxation
   is a project-level decision with a deviation record.
2. **RAII everywhere.** Resources (clocks, DMA channels, locks, handles) are
   owned by objects with deterministic destruction; manual acquire/release
   pairing outside constructors/destructors is a review finding.
3. **Templates with budgets.** Template drivers parameterized by policy;
   instantiation cost checked in the map file (code bloat is measured, not
   debated); recursive templates depth-bounded.
4. **Virtuals by policy.** Static polymorphism (CRTP/concepts-style) default on
   hot paths; virtual dispatch allowed where the vtable cost is budgeted and
   the hierarchy is closed (no unbounded external subclassing in safety paths).
5. **No heap after init** on constrained targets (same rule as C, `rtos` S5);
   containers are fixed-capacity (`std::array`, ring buffers) with
   bounds-checked access.

## 4. Construction patterns

1. **Drivers as policy classes.** Register access via typed register maps
   (`volatile` struct overlays reviewed once); bus behavior (I2C/SPI/UART) as
   policies so unit tests substitute loopback policies without hardware.
2. **`constexpr` configuration.** Clock trees, pin maps, and calibration tables
   computed at compile time where possible; `static_assert` guards invariants
   (buffer sizes, alignment, MPU granularity).
3. **Error taxonomy.** Project-wide `Status` enum (no bare `bool` for fallible
   ops); `[[nodiscard]]` on all status returns; error injection tested at the
   HAL seam.

## 5. Review checklist deltas

- Exception/RTTI flags present in every build configuration; no hidden
  `-fexceptions` pulled in by a library target.
- No implicit narrowing conversions; every `static_cast` has a justified type.
- No slicing: polymorphic objects passed by reference or pointer, owned by a
  smart pointer where ownership is dynamic.
- No virtual calls from constructors or destructors.
- Static-init order across translation units: no global object depends on
  another global's construction.
- Template instantiation growth checked against the map file; each new
  instantiation justified.
- Every `reinterpret_cast` has a layout justification and a `static_assert` on
  size and alignment.
- `constexpr`/`constinit` used where the value is known at compile time.
- Every fallible operation returns a `[[nodiscard]]` status type; no ignored
  return value.

## 6. ISR-safe data path in C++

**ISR side: capture only.** The ISR reads status, clears the source, records
the minimal event (timestamp, value, sequence number), and posts it with
ISR-safe APIs. Call only what the port documents as ISR-safe; the task-context
variants may block or assert. Use the correct yield-from-ISR idiom for that
port and pass the "higher priority task woken" flag through -- never assume one
macro works on every port.

**Task side: all decisions.** Parsing, filtering, classification or inference,
protocol handling, logging, and actuator updates run in task context. If a
classifier runs inside the ISR, the ISR is too big.

**Buffers passed across the boundary.**
- Static storage: queues, buffers, and control blocks are created at compile
  time or init; no heap in the ISR or after scheduler start.
- Lifetime: the ISR must not write a buffer the consumer is reading. Use
  ownership transfer (producer hands off, consumer returns it) or double
  buffering, and document who owns each buffer at each moment.
- DMA: alignment and size per the peripheral requirement, placement in
  DMA-capable memory, cache-line considerations (padding at both ends, clean
  before the device reads, invalidate after the device writes), a completion
  barrier, and an error path that returns the buffer.
- Linker placement: put DMA descriptors and buffers in named sections from the
  linker script and confirm address and attributes in the map file. Never
  assume an ordinary array landed in the right memory.
- `volatile` gives observable access for MMIO and ISR-visible flags only. It
  gives no atomicity, mutual exclusion, or ordering: use `std::atomic` with the
  required memory order, or the RTOS primitive, for shared state, and protect
  multi-word data with a critical section or a queue.

## 7. Static storage and bounded containers

- No heap after init: `std::array`, fixed-capacity ring buffers, object pools
  with placement new, and `std::span` for views.
- Construct objects in place in a static arena; destruction order is explicit
  and never depends on static-init order across translation units.
- `constexpr` tables for task configuration (periods, priorities, buffer
  sizes) so `static_assert` can check sizes and alignment.
- Scope lock guards to task context; never take a blocking mutex in an ISR.
  Interrupt masking gets its own scoped guard that restores the saved state,
  not a hard-coded unlock.
- Capacity is a design input: every container has a documented maximum and a
  behavior when it is full (reject, overwrite, or block with a bound).

## 8. Verification of this skill (Phase 4 gate)

- C++17 + MISRA C++:2023 cited with version + URL (S2); AUTOSAR C++14 cited
  only as superseded basis.
- Build flags (`-fno-exceptions`, `-fno-rtti` where applicable) recorded and
  enforced in CI.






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

