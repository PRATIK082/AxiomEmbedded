---
name: edge-ai
description: >
  Model quantization, runtime/delegate selection, memory/latency/power budgets.
  Use when deploying ML inference on constrained targets.
version: 1.2.1
domains: [generic-embedded, automotive, industrial, iot, robotics]
platforms: [mcu, mpu, soc, mpsoc]

axiom:
  dotted_name: axiom.legacy.edge-ai
  domain: generic-embedded
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: []
  checklists: [checklists/edge-ai-checklist.md]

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
# Edge-AI skill

Deploying machine-learning inference on resource-constrained targets: model
selection and compression, framework and accelerator integration, memory and
latency budgeting, on-device evaluation, and lifecycle monitoring -- with
safety-relevant deployments routed through `safety` and `ai-validation`.

## 1. Purpose and scope

**Purpose.** Ship ML features (classification, detection, keyword spotting,
anomaly detection, sensor fusion) that meet accuracy, latency, memory, and
power budgets on MCU/MPU/SoC targets with a documented evaluation story.

**In scope.** Model optimization (quantization, pruning, distillation),
embedded inference frameworks, NPU/DSP/GPU delegate integration, arena and
bandwidth budgeting, on-device accuracy/latency/power measurement, dataset and
drift management, OTA model update.

**Non-goals.** Cloud training pipelines and foundation-model development. This
skill starts at an exported model artifact and ends at verified on-device
inference. Safety assurance of ML-based functions belongs to `ai-validation`
with the `safety` lifecycle; this skill provides the deployment engineering.

## 2. Normative sources (verified Phase 2, high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | MLPerf Tiny | v1.x inference benchmark suite for ultra-low-power devices | Latency/energy measurement methodology (anomaly detection, image classification, keyword spotting, visual wake words) | `https://mlcommons.org/benchmarks/mlperf-tiny/` |
| 2 | ONNX | Open format, opset-versioned | Portable model interchange between training and embedded runtimes | `https://onnx.ai/` |
| 3 | TensorFlow Lite for Microcontrollers | Current (TFLM, incl. Ethos-U delegate path) | MCU-class inference runtime, arena-based allocation | `https://www.tensorflow.org/lite/microcontrollers` |
| 4 | ExecuTorch | Current (PyTorch-native on-device runtime) | MPU/SoC-class deployment with delegate backends | `https://pytorch.org/executorch/` |

## 3. Model optimization pipeline

1. **Start from accuracy headroom.** Train or select with a 2-5 point accuracy
   margin above the product requirement; quantization and pruning spend that
   margin. No margin, no compression without a requirement waiver.
2. **Quantize deliberately.** Post-training INT8 quantization first; fall back
   to quantization-aware training when PTQ accuracy loss exceeds budget.
   Record per-tensor dynamic range and the calibration dataset ID -- the
   calibration set is a controlled artifact under `ai-validation` dataset rules.
3. **Prune and distill when needed.** Structured pruning for NPU/DSP targets
   (unstructured sparsity rarely accelerates on embedded cores); distillation
   to shrink architecture families for MCU flash limits.
4. **Verify numerics on target.** Accuracy is measured with on-device fixed-point
   inference, never with host-float simulation alone. Report accuracy delta
   (host float vs on-device quantized) per release.

## 4. Runtime selection and accelerator integration

| Target class | First-choice runtime | Delegate / accelerator path |
|--------------|---------------------|------------------------------|
| Cortex-M / low-end (KBs of RAM) | TFLM, static arena | CMSIS-NN kernels; Ethos-U NPU via delegate |
| Cortex-A / MPU (MBs) | ONNX Runtime Mobile, ExecuTorch | GPU/DSP/NPU delegates, FP16 where supported |
| SoC/MPSoC with vendor NPU | Vendor SDK via ONNX import | Quantization spec of the NPU toolchain is binding |

**Rules.** The delegate's supported-op list gates model design: unsupported ops
fall back to CPU and silently destroy latency budgets, so the op audit (S6.1)
runs before any latency claim. Vendor toolchains are pinned like Yocto layers
(see `embedded-linux` S3).

### 4.1 Export matrix -- portable versus platform-accelerated

The same trained model is exported in two families, and they are not
interchangeable:

| Export | Dependencies | Use when | Evidence it supports |
|---|---|---|---|
| Portable library | C/C++ toolchain and the C standard library only | Desktop validation, generic MCU integration, no vendor accelerator | Numerical parity, functional correctness |
| Platform-accelerated library | Vendor runtime plus optimized kernels/delegates | Production target with a supported accelerator and a latency budget the portable build cannot meet | Latency, memory and energy on that target |

- Pick the export from the target and the budget, not from convenience.
- Record which export produced each number. Accuracy and latency measured on
  one export do not transfer to the other.
- When the vendor ships a build harness (Make/CMake project, IDE pack,
  framework module), build through it instead of writing a hand-rolled build
  file. A hand-written file may silently omit optimized kernels, compiler
  flags, or link order that the harness encodes.
- Keep the portable export building as the numerical reference even when the
  product ships the accelerated one.

### 4.2 Porting layer -- exactly one per target

The runtime calls a thin platform abstraction. Compile exactly one porting
implementation per target; two implementations mean duplicate symbols at
best and a silently wrong selection at worst.

1. List the porting implementations the export ships and select the one that
   matches the target. Exclude every other one from the build explicitly.
2. When no implementation exists for the target, implement the small hooks in
   one file: formatted print, millisecond timer, microsecond timer, sleep, and
   allocate/calloc/free.
3. Document every hook in the run manifest: name, semantics, units,
   reentrancy, and the file that implements it. Timer hooks state their
   monotonicity and wrap behavior.
4. Allocator hooks must meet the runtime's expectations for alignment and
   zeroing; route them to a static pool when the inference path must not
   touch the heap.
5. Verify the link: no duplicate-symbol suppression, and a smoke test that
   exercises print, both timers, sleep, and allocation.

### 4.3 Inference integration contract

This is the sequence for wiring an exported model into firmware. Follow it in
order and record each step.

1. **Discover the generated header by command, never by guess.** Search the
   extracted export for the generated model header and record the command and
   its result. Project names and header names drift.
2. **Read every generated constant from that header.** Frame size, sampling
   interval, frequency, channel count, and label count are symbols. Use the
   symbols; never hardcode the numbers, because a retrained model changes them.
3. **Fill the feature buffer through a bounds-safe signal callback.** The
   callback receives an offset and a length and copies exactly that many
   values into the output pointer. Reject offset + length beyond the frame,
   return the runtime's error code on overflow, and keep the buffer layout in
   one place.
4. **Call the classifier only from task or main-loop context.** Never from an
   interrupt handler: the classifier may allocate, may block, and runs far
   longer than any interrupt deadline.
5. **Check the returned error enum on every call.** Log the code and the
   counters on failure, discard the window, and continue. A failed inference
   is not a zero score.
6. **Print per-label scores and every output family the generated macros
   declare.** Classification is not the only possibility: object detection
   and anomaly outputs have their own fields.

Decision rules:
- The header found by the search command is the truth; if the include fails,
  the search was wrong, not the library.
- A hardcoded frame size is a defect even when it currently matches.
- The callback is the only code that knows the buffer layout; the rest of the
  firmware treats features as an opaque array with a length.

## 5. Budgeting -- memory, latency, power

1. **Memory.** Static arena sized from the runtime's recording allocator plus
   headroom; model flash + arena + input buffers + working scratch must fit
   with margin documented against the linker map. No heap growth at inference
   time.
2. **Latency.** Worst-case measured on target at worst-case clock/thermal
   corner, under full system load. Report p99/p100, not the mean -- control
   loops consume the tail.
3. **Power.** Energy per inference at the target duty cycle; NPU offload that
   halves latency but triples energy needs a system-level trade decision with
   the power budget owner.
4. **Bandwidth.** Feature-extraction and I/O transfer costs (camera, microphone,
   DMA) are part of the latency budget, not overhead discovered at integration.

### 5.1 Memory and concurrency engineering

- **Static buffers.** Allocate the feature buffer, the arena, and the ring
  buffer statically. Record the size source (generated constant), the linker
  region, and the remaining headroom from the map file.
- **Linker placement.** Large buffers go in a named section with explicit
  placement (fast internal RAM, external RAM, no-cache region). Update the
  linker script deliberately and check the map output; a buffer that lands in
  the wrong region is a latency bug, not a build error.
- **DMA buffers.** State the owner of every buffer at every moment: CPU, DMA,
  or ISR. A buffer is owned by DMA from transfer start until the completion
  ISR. Align DMA buffers to the cache line and pad them to a whole number of
  lines; clean before a transmit and invalidate after a receive when the core
  has a data cache. A cache-incoherent read returns stale or torn samples.
- **Producer/consumer between ISR and inference.** The ISR writes samples into
  a ring buffer and publishes a write index with release semantics (atomic or
  volatile plus a barrier); the inference task snapshots a complete window
  with acquire semantics and never reads the region the ISR is writing.
- **Stack high-water.** Measure the worst case on the deepest path (classifier
  plus feature extraction plus logging) and keep a documented margin.
  Painting the stack and reading the high-water mark is the minimum.
- **Counters.** Missed samples, overruns, dropped windows, inference errors,
  and maximum inference time are first-class outputs. A silent drop is a
  wrong result with no witness.
- **Evidence.** A long run at the worst-case sample rate with zero overruns,
  stable counters, and a flat heap is the acceptance record.

## 6. Release gates (blocking)

1. Op audit: every model op supported on the chosen delegate path, or CPU
   fallback latency measured and budgeted.
2. On-device accuracy within the requirement with the quantized artifact;
   accuracy delta vs host float recorded.
3. p100 latency within budget at worst-case corner under full system load.
4. Static memory fit proven against the linker map; no dynamic allocation in
   the inference path.
5. Energy per inference within the power budget at the product duty cycle.
6. Calibration and evaluation dataset IDs recorded; drift-monitoring hooks (see
   `ai-validation`) wired for field data.
7. Inference integration contract satisfied: header discovered by command, no
   hardcoded generated constants, bounds-safe callback, classifier in task
   context only, error enum handled, per-label scores printed.
8. Exactly one porting implementation linked; every hook documented.
9. Golden-window parity passes on the release build and export.

## 7. Verification of this skill (Phase 4 gate)

- Benchmark claims reference MLPerf Tiny methodology or a documented
  equivalent (S2.1), never ad-hoc host timings.
- Safety-relevant ML routes to `ai-validation` + `safety`; this skill alone
  never substantiates a safety claim.

### 7.1 Golden-window parity

Before debugging live capture, prove the model integration with one
known-good window:

1. Take one window from the evaluation set together with its expected output
   from the training-side reference.
2. Feed exactly that window through the exact release build, using the same
   preprocessing, layout, and units as the reference.
3. Compare the full output vector, not only the top label, within a stated
   tolerance (quantization-aware, in LSBs or a relative bound).

Interpretation:
- **Match** -> the model, quantization, layout, scaling, and inference contract
  are correct; a live-capture defect is in acquisition, not in the model.
- **Mismatch** -> suspect, in order: layout (axis/channel order), units (raw
  counts versus engineering units), scaling (normalization, int8 scale and
  zero point), and preprocessing. Do not start by suspecting the sensor.

Record the window ID, expected vector, observed vector, tolerance, and the
export/build used. Parity on one export says nothing about another.

## Copyright-safe standards references

No normative text from any standard is reproduced here. Only rule identifiers,
clause numbers, applicability metadata, and project-authored interpretations
are stored; verification is against the cited edition.

### Rule ID -> clause map

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| nist-ai-rmf-governance | NIST AI RMF 1.0 (govern/map/measure/manage) | MEDIUM |
| safety-ml-safety-case | Safety case for ML components | HIGH |
| security-model-integrity | Model integrity / secure update | MEDIUM |
| realtime-inference-latency | Inference latency budget | MEDIUM |
| data-privacy-pii-handling | GDPR / data minimization | LOW |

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
| nist-ai-rmf-governance | MEDIUM |
| safety-ml-safety-case | HIGH |
| security-model-integrity | MEDIUM |
| realtime-inference-latency | MEDIUM |
| data-privacy-pii-handling | LOW |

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

