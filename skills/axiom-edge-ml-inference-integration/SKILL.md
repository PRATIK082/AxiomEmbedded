---
name: axiom-edge-ml-inference-integration
title: Edge ML Inference Integration
description: >
  Integrates a generated embedded model into a real-time firmware sample path:
  discovering the generated model header by command instead of guessing,
  honoring the signal callback contract, keeping classifier calls outside
  ISRs, using generated constants instead of literals, maintaining the export
  matrix, keeping exactly one porting layer, proving golden-window parity, and
  enforcing memory and concurrency rules for the sample path. Use when wiring
  an exported model into acquisition, DSP, or classification firmware. Not for
  model training or dataset curation, and not for pure DSP filter design
  (near-miss: no model artifact involved).
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu, soc]
axiom:
  dotted_name: axiom.platform.ml.edge_inference_integration
  domain: all
  subdomain: all
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/integration-record.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, implement, verify, evidence]
  standards: []
  artifact_types:
  - porting layer
  - generated model header
  - golden vectors
  - export matrix
  - latency report
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs:
  - model artifact and hash
  - export tool version and configuration
  - generated model header
  - target board and runtime
  - signal source and window definition
  - golden input windows and expected outputs
  outputs:
  - single porting layer
  - callback adapter
  - golden-window parity report
  - export matrix row
  - memory and latency report
  required_tools: []
  optional_tools: []
---
# Edge ML Inference Integration

## Purpose

A generated model header and an inference runtime are only half of an
integration. The other half is the contract between the signal source, the
feature window, the classifier, and the application: who allocates, who owns
the buffer, what runs in interrupt context, which constants are authoritative,
and how a result is proven equal to the host reference. This skill defines
that contract, keeps one porting layer between the runtime and the
application, and makes parity and resource use measurable.

## When to Use

- A model has been exported to C and must run on an embedded target.
- A sensor or DSP callback feeds a classifier.
- Inference results differ between host simulation and firmware.
- Memory, latency, or priority problems appear once the model is in the
  sample path.
- An export must be recorded, compared, or rolled back.

## When Not to Use

- Training, labeling, or dataset work - use the data operations procedure.
- Pure DSP filter design with no model artifact.
- Cloud inference, or host-only benchmarking without a firmware integration.
- As a substitute for the runtime's own API documentation and the model's
  accuracy validation report.

## Required Inputs

- Model artifact with hash, plus the training revision and dataset hash that
  produced it.
- Export tool name and version, export configuration, and generation command.
- Generated model header and any generated source, from the build tree.
- Target board, MCU class, runtime library version, and toolchain.
- Signal source: sensor, sample rate, channels, window length, hop, dtype,
  and scaling.
- Golden input windows and expected outputs from the host reference.
- Memory budget (flash, arena, stack) and latency budget.

## Optional Inputs

- Per-layer intermediate outputs for parity debugging.
- Recorded sensor streams for end-to-end replay.
- Existing export matrix and prior parity reports.
- Cache and MPU policy for DMA-fed input buffers.
- Power budget and duty-cycle constraints.

## Prerequisites

- The model runs correctly on the host reference with a fixed preprocessing
  pipeline.
- The export is reproducible from a pinned training revision and dataset.
- The target runtime builds and runs a trivial model before integration.
- The build system can compile generated sources without manual copying.

## Execution Workflow

1. Freeze provenance. Record the model hash, training revision, dataset hash,
   export tool version, export configuration, and generation command. No
   integration starts from an unlabeled model file.
2. Create the export matrix row. Each row records: model name and revision,
   dataset hash, converter version, target, quantization scheme, operator set,
   arena size, accuracy metrics, parity status, and date. The matrix is
   append-only; a new export adds a row and never overwrites history.
3. Discover the generated header by command. Search the configured build
   output and include paths, for example `find build -name '*model*.h'` or a
   content search for a known generated symbol such as `kTensorArenaSize`.
   Confirm the header's generation time or embedded hash against the model
   artifact. Never assume a path, and never hand-copy a header into the source
   tree.
4. Audit the generated API. Read the input and output tensor shapes, dtypes,
   quantization scale and zero point, class count, label table, arena size,
   version string, and error codes. Compare every one with the export report.
   A mismatch stops integration.
5. Build exactly one porting layer. A single translation unit wraps runtime
   initialization, invocation, tensor access, and error mapping. It exposes a
   small application header with domain types. No other file includes runtime
   internals or touches tensors directly. When an operator is missing, add a
   documented kernel inside the porting layer with tests; never edit generated
   code or the runtime vendored copy without a recorded deviation.
6. Define the signal callback contract in writing:
   - Input: one complete window plus metadata (timestamp, sequence number,
     channel count, sample rate, saturation or overflow flag).
   - Ownership: the producer owns the buffer until the callback returns; the
     callback copies into a preallocated slot or takes a slot from a pool.
   - Behavior: no allocation, no blocking, no logging, no inference. Validate
     length and metadata, copy or publish, signal the worker, return a status.
   - Backpressure: the callback never waits. If no slot is free, count a drop
     and return a documented code.
7. Move classification out of interrupt context. The ISR or DMA completion
   handler only fills the ring buffer, updates counters, and signals a worker
   task or flag. Feature extraction and inference run in a worker with a
   priority below acquisition, a bounded execution time, and watchdog
   coverage. No model call, no mutex held across inference, no dynamic
   allocation inside the ISR.
8. Use generated constants instead of literals. Shapes, dtypes, arena size,
   quantization parameters, class count, and labels come from the generated
   header through the porting layer. Application code contains no duplicated
   magic numbers. Add compile-time checks where the language allows, so a
   regenerated header breaks the build instead of silently changing behavior.
9. Enforce memory rules:
   - Arena is statically allocated or taken from a dedicated pool, sized from
     the generated constant, and checked against the map file.
   - No heap allocation on the sample path after initialization.
   - Input windows are double-buffered or pooled; buffers are aligned for the
     runtime and for DMA where shared.
   - Stack for the worker is measured, not assumed; record high-water marks.
   - Tensor lifetimes end before the next invocation; a non-reentrant model is
     never invoked twice concurrently.
10. Enforce concurrency rules: one inference instance per model, a bounded
    queue (depth one or small) with an explicit policy (drop-oldest or
    block-producer), the worker never starves acquisition, priorities and
    locks are documented, and reset semantics are defined for overflow. Feed
    the watchdog inside the worker loop only when progress is real.
11. Prove golden-window parity. Feed identical input windows to the host
    reference and the target. Compare outputs with an explicit tolerance:
    exact for integer requantized outputs unless the runtime documents
    otherwise; a small epsilon for floating point, justified by accumulated
    rounding. Record maximum absolute difference, class agreement, and the
    first divergent window. Use several operating points, not one.
12. Replay recorded signals end to end and compare classifications with the
    host pipeline, including preprocessing. Measure latency at p50 and p99,
    memory headroom, and drop counts. A parity pass with a latency miss is not
    a pass.
13. Integrate into the build and CI: generated sources compiled by the build
    system, warnings clean, size budget enforced, parity test runnable, and the
    export matrix row linked to the artifact hash.
14. Record evidence: header path and hash, export row, parity report,
    latency and memory report, and the map-file excerpt showing arena and
    stack placement.

## Tool Invocations

No MCP tool is required; `axiom.mcp_tools` is empty. The procedure runs with
local tools and this skill's companion validator.

- Build system compiles generated sources; file search discovers the
  generated header in the build tree; the parity harness compares host and
  target; the map file proves arena and stack placement.
- `python scripts/validate.py` (no arguments): self-check of this skill
  package (required sections, companion files, ASCII).
- `python scripts/validate.py <artifact>`: section and marker check for one
  integration record; run it before human review.
- `checklists/review.yaml`: gate list for the reviewer; each gate needs a
  recorded result.

## Decision Rules

- The generated header is found by command and never hand-copied.
- Exactly one porting layer. Application code never sees runtime internals.
- Classifier calls never run in ISR context.
- Generated constants are authoritative; literals in application code are
  defects unless they are domain constants unrelated to the model.
- Golden-window parity is a merge gate. A failed window is investigated, not
  averaged away.
- Quantization mismatch between the model and the runtime is a blocker.
- Arena size and placement come from the generated constant plus the map
  file, never from a guess.
- Queue policy and drop behavior are explicit and tested.
- The export matrix is append-only and every deployed binary maps to a row.

## Checklists

### Artifact and header

- [ ] Model hash, training revision, and dataset hash recorded.
- [ ] Export tool version and command recorded.
- [ ] Export matrix row created.
- [ ] Header discovered from the build output and hash-checked.
- [ ] Shapes, dtypes, quantization, labels, arena, and ops audited.

### Porting layer

- [ ] Exactly one wrapper translation unit.
- [ ] Public header exposes domain types only.
- [ ] Error mapping complete.
- [ ] Missing operators implemented and tested inside the layer.
- [ ] No generated code edited.

### Callback and ISR boundary

- [ ] Callback contract documented: input, ownership, behavior, backpressure.
- [ ] No allocation, blocking, logging, or inference in the callback.
- [ ] Worker performs feature extraction and inference outside the ISR.
- [ ] Drop counters and overflow status visible.
- [ ] Watchdog policy defined.

### Memory and concurrency

- [ ] Arena static, sized by the generated constant, visible in the map.
- [ ] No heap use on the sample path.
- [ ] Buffers aligned and pooled; DMA-cache rules applied if shared.
- [ ] Worker stack high-water measured.
- [ ] One inference instance; queue bounded; policy tested.
- [ ] Priorities and locks documented.

### Parity and evidence

- [ ] Golden vectors committed with expected outputs.
- [ ] Tolerance explicit and justified per dtype.
- [ ] Multiple operating points compared.
- [ ] Preprocessing identical between host and target.
- [ ] Latency p50/p99 and memory headroom reported.
- [ ] End-to-end replay matches host classifications.

## Deliverables

- Single porting layer with its application header.
- Signal callback adapter with a written contract.
- Golden vectors and parity report.
- Export matrix row linked to the artifact hash.
- Memory, latency, and drop report.
- Map-file evidence for arena and worker stack placement.

## Acceptance Criteria

- Golden-window parity passes at every recorded operating point within the
  documented tolerance.
- No classifier call executes in interrupt context.
- Application code contains no duplicated model constants.
- Arena and stack are statically accounted for in the map file.
- Latency and memory stay within budget under worst-case load.
- Every deployed binary traces to an export matrix row.

## Validation Procedure

1. Rebuild from clean, regenerate the model header, and confirm the discovered
   path and hash are unchanged.
2. Run the parity harness on all golden windows and attach the difference
   report.
3. Instrument the callback and worker to prove no inference runs in ISR
   context (counters or a deliberate assertion).
4. Run a stress test with input overrun, queue saturation, and watchdog
   pressure; verify drop policy and recovery.
5. Measure latency distribution and stack high-water under worst-case input.
6. Run a long soak and compare memory headroom before and after.
7. Replay a recorded stream and compare classification sequences with the
   host pipeline.

## Common Failure Modes

- A stale generated header from an earlier build, silently matching old
  tensor shapes.
- Hard-coded arena size or class count that drifts from the generated values.
- Feature extraction or inference called from the ISR, blowing the latency
  budget.
- Dynamic allocation inside the callback, producing heap fragmentation.
- Label table drift between model and application.
- Preprocessing mismatch: different scaling, window alignment, or channel
  order than the host reference.
- Integer versus float tensor confusion, or ignoring zero-point handling.
- Endianness or alignment assumptions on the input buffer.
- DMA writing into a cached buffer without maintenance, so the model reads
  stale samples.
- Worker stack overflow corrupting the arena.
- Priority inversion when the worker shares a lock with acquisition.
- Queue overflow without a drop policy, so the classifier lags forever.
- Missing operator resolved by changing generated code instead of extending
  the porting layer.
- Export matrix overwritten, losing the mapping from binary to model.

## Guardrails

- No secrets or dataset contents in the repository; only hashes and metadata.
- No unsafe shell; all generated paths validated.
- Never bypass an approval gate to make a build green.
- Never claim accuracy, safety, or certification from parity alone; parity
  proves implementation equivalence, not model quality.
- Keep model binaries and large artifacts in the designated artifact store.

## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified
  artifacts, evidence records, safety-critical code. An agent reads or writes
  here only inside a human-approved change request.
- **Gray zone** (AI assistant plus HITL): the agent plans and drafts; a human
  decides and approves each step. Architecture, requirements, and
  configuration that changes verification behavior belong here.
- **Non-critical zone** (AI unrestricted, subject to review): documentation,
  examples, generated scaffolding, low-risk refactors, tooling glue.

## Copyright-safe standards references

This skill declares no normative standard mappings. When mappings are added,
store only identifiers, clause numbers, applicability metadata, and
project-authored interpretations. Never reproduce normative text.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | MEDIUM |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety/security-critical; requires human approval and impact assessment |
| HIGH | Significant impact; requires review |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

### Rule impact assignments

Every rule in this skill is MEDIUM by default. A rule guarding ISR
boundaries, memory safety, model provenance, or parity correctness may be
escalated to HIGH or CRITICAL only with an explicit rationale in the rule map.

## Deviation management

Record every deviation as a first-class artifact with: Rule ID, reason, file
or location, approver, and date. A CRITICAL deviation requires safety-lead
approval and an impact assessment. Deviations never live as code comments
only.

## References

- `references/overview.md`: scope, companion map, and standards policy.
- `references/export-matrix.md`: matrix columns and parity tolerance policy.
- `scripts/validate.py`: package self-check and artifact validation.
- `checklists/review.yaml`: review gates.
- `templates/integration-record.template.md`: integration record template.
- `tests/evals.json`: evaluation scenarios.
- Standards: none declared; identifiers and project-authored interpretations
  only, never normative text.
