---
name: axiom-digital-filtering
title: Digital Filtering for Sensor Data
description: >
  Applies digital filters to sensor data: moving average, IIR low-pass, FIR,
  median, outlier rejection and saturation, with fixed-point and latency
  considerations and verification on known signals. Use when digital filtering
  tasks arise in generic-embedded projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [generic-embedded, iot, industrial, automotive, robotics]
platforms: [mcu, mpu, soc, mpsoc]

axiom:
  dotted_name: axiom.generic-embedded.sensor.digital.filtering
  domain: generic-embedded
  subdomain: sensor
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [filtering, iir, fir, median, fixed-point]

  related_skills: [axiom-sensor-acquisition, axiom-sensor-calibration, axiom-sensor-diagnostics, unit-test]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [filter design note, filter test vectors]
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
# Axiom Digital Filtering for Sensor Data

## Purpose
Provides digital filtering techniques for embedded sensor streams: moving
average, IIR, FIR, median, outlier rejection and saturation, with attention to
fixed-point arithmetic, latency vs noise tradeoffs and deterministic execution.

Scope: digital filtering (generic-embedded). Maturity: experimental. This skill
is original AxiomEmbedded content.

## When to Use
- Reducing noise in sensor measurements.
- Rejecting spikes or outliers.
- Implementing anti-aliasing before downsampling.
- Meeting a latency vs noise tradeoff.

## When Not to Use
- For acquisition architecture (use axiom-sensor-acquisition).
- For calibration (use axiom-sensor-calibration).
- For application-specific control tuning (record as application work).

## Required Inputs
- Repository path and target file list.
- Signal characteristics: bandwidth, noise, sample rate.
- Latency budget and acceptable group delay.
- Numeric format (float, fixed-point Q) and CPU budget.

## Optional Inputs
- Recorded signal captures for verification.
- Reference filter specifications.

## Prerequisites
- Sampling and timestamping in place.
- Fixed-point or float math library available.
- Test vectors for verification.

## Execution Workflow
1. Normalize the request into objective, scope and constraints.
2. Inspect repo context and signal artifacts.
3. Select filter type and parameters.
4. Implement filter with deterministic execution time.
5. Verify with known signals.
6. Run checks and record results.
7. Produce traceability and review evidence.
8. Summarize assumptions, risks and next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Justify filter order and cutoff from signal bandwidth and noise.
- Keep execution time bounded and measured.
- Prefer fixed-point on MCU when deterministic timing matters.
- Never claim optimal filtering without measured evidence.
- When documentation and measured data disagree, record both, inspect the
  actual data, and state which value or shape was found.
- A filter claim without a golden-window comparison is unverified.

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Deliverables
- Run report under `.axiom/runs/<timestamp>/axiom-digital-filtering/`.
- Filter design note and test vectors.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.
- Filter verified on known signals within tolerance.
- Worst-case execution time measured.

## Acceptance
- All checklist gates pass; findings carry severity + evidence + action.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-digital-filtering`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes
- Wrong cutoff -> attenuates signal or leaves noise.
- Fixed-point overflow -> clipped or wrong output.
- Unbounded execution time -> jitter in control loop.
- Phase lag ignored -> instability in feedback.
- Documented sample rate differs from measured data -> tune to the measured rate, record both.
- ISR and task share a buffer without a barrier -> torn windows.
- DMA buffer not cache-aligned -> stale samples that look like sensor noise.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.
- Do not silently alter user code outside the declared change scope.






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
- Authoritative standard identifiers listed in catalog; landing URLs only, no
  normative text.

## 1. Moving Average
- Simplest smoothing; cutoff ~ fs / (2*N).
- Use circular buffer of last N samples.
- O(N) per sample unless optimized; consider exponential smoothing for O(1).
- Phase lag = (N-1)/2 samples.

## 2. IIR Low-Pass
- First-order: y = alpha*x + (1-alpha)*y_prev.
- Choose alpha from cutoff: alpha = 1 - exp(-2*pi*fc/fs).
- Low memory and O(1) cost; nonlinear phase.
- Watch for coefficient precision in fixed-point.

## 3. FIR
- Linear phase possible with symmetric coefficients.
- Higher cost (O(N)) but stable and predictable.
- Design with windowed sinc or Parks-McClellan; store coefficients as const.
- Use CMSIS-DSP or hand-rolled; verify numerical precision.

## 4. Median Filter
- Effective against impulse (salt-and-pepper) noise.
- Sort small window (3, 5, 7); O(N log N) or insertion sort.
- Preserves edges better than averaging.
- Not suitable for all signal types; validate.

## 5. Outlier Rejection
- Reject samples outside expected range or beyond N sigma from recent mean.
- Use Hampel identifier or threshold on derivative.
- Mark rejected samples; do not silently interpolate without policy.
- Combine with a smoothing filter after rejection.

## 6. Saturation and Clamping
- Clamp outputs to physical range to prevent downstream damage.
- Apply before and after filtering as appropriate.
- Log saturation events for diagnostics.

## 7. Fixed-Point Considerations
- Choose Q format (e.g. Q15, Q31) with headroom for accumulation.
- Use saturating arithmetic; check overflow.
- Document scaling of coefficients and signals.
- Verify against float reference in tests.

## 8. Latency vs Noise Tradeoff
- More filtering -> less noise but more delay and phase lag.
- Match group delay to control loop timing budget.
- Measure and document step response and settling time.

## 9. Deterministic Execution Time
- Fixed iteration counts; no data-dependent loops where possible.
- Measure worst-case execution time on target.
- Avoid dynamic allocation in filter path.

## 10. Verification
- Test with known signals: step, impulse, sine, noise.
- Compare output to reference (float or golden).
- Measure frequency response if needed.
- Include overflow and boundary tests.

## 11. Golden-Window Parity

Before debugging live capture, prove the filter chain with one known-good
window:

1. Take one recorded input window and its expected output from the reference
   implementation (float model or golden vector).
2. Run exactly that window through the target build with the same fixed-point
   format, saturation policy, and window length as production.
3. Compare the full output, sample by sample, against the expected vector with
   a stated tolerance (LSB count for fixed point, relative error for float).

Interpretation:
- Match -> the filter model, coefficients, scaling, and state handling are
  correct; a live defect is in acquisition, timestamping, or units.
- Mismatch -> suspect, in order: layout (channel interleaving), units (counts
  versus engineering units), scaling (Q format, coefficient scale), state
  initialization, then saturation policy. The sensor is the last suspect.

Record window ID, Q formats, expected and observed vectors, tolerance, and the
commit of the target build.

## 12. Memory and Concurrency in the Sample Path

- Static storage for filter state, history, and the output ring. No allocation
  in the filter path; size everything from window length and channel count.
- ISR and task split: the ISR only moves samples into a ring buffer and
  publishes a write index (release semantics); the filter task consumes a
  complete window (acquire semantics) and never touches the region the ISR is
  writing. Keep a dropped-sample counter.
- DMA: a buffer belongs to DMA from transfer start to the completion ISR.
  Align to the cache line, pad to whole lines, clean before transmit and
  invalidate after receive on cores with a data cache. A cache-incoherent read
  looks exactly like a noisy sensor.
- Stack high-water: measure the deepest filter call path and keep a margin.
- Counters to expose: samples in, samples dropped, saturations, rejected
  outliers, maximum filter time. A silent drop is a wrong result.

## 13. Reference-to-Target Parity

When the same filter exists twice -- a float reference and a fixed-point
target, or a host model and a device extractor -- parity is a gate, not an
opinion:

- Run identical input vectors through both.
- Compare value by value: same length, same order, tolerance in LSBs.
- A mismatch is a defect in one of: coefficient quantization, accumulator
  width, rounding mode, saturation, or state initialization.
- Keep the reference implementation and the comparison script next to the
  target code so the gate can be rerun.
