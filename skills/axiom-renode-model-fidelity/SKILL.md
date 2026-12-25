---
name: axiom-renode-model-fidelity
title: Emulator Model Fidelity and Project File Ownership
description: >
  Owns the four project files of an emulated target (.repl platform, .resc
  script, .robot test, .elf image), pins each one by hash and revision,
  classifies every test claim as SUPPORTED, APPROXIMATE, MISSING or
  UNVERIFIED, defines a CI evidence recipe, and handles model bugs without
  silently patching the simulator. Use when bringing up firmware on an
  emulated target, writing or reviewing emulator tests, promoting a claim
  from virtual to bench evidence, upgrading the simulator, or investigating
  a test that passes only in the emulator. Not for hardware bench setup or
  for host-only unit tests.
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [platform]
platforms: [mcu, mpu]
axiom:
  activity: verification
  dotted_name: axiom.platform.renode.model.fidelity
  domain: platform
  subdomain: platform
  category: verification
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: [axiom-sil-hil-bridge, axiom-mil-sil-hil-testing, axiom-validation-levels, axiom-embedded-cicd]
  checklists: [checklists/review.yaml]
  templates: [templates/fidelity-matrix.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, implement, verify, evidence]
  standards: []
  artifact_types: [emulator project, fidelity matrix, CI evidence package, model-bug record]
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [firmware image, platform description, test claims, simulator version]
  outputs: [owned and pinned project files, per-claim fidelity matrix, CI evidence bundle, model-bug log]
  required_tools: []
  optional_tools: []
---
# Emulator Model Fidelity and Project File Ownership

## Purpose

An emulator result is only as trustworthy as the model behind each claim.
This skill makes the four project files explicit and owned, pins them so a
verdict can be reproduced, classifies every claim by what the model
actually represents, records the evidence CI produces, and handles model
bugs as tracked deviations instead of quiet local patches.

## When to Use

- Bringing up firmware on an emulated target before hardware exists.
- Writing, reviewing, or debugging emulator-based tests.
- Deciding whether a virtual result may support a claim.
- Upgrading the simulator or the platform description.
- A test passes in the emulator but fails on hardware, or the reverse.
- Building CI smoke coverage around an emulated board.

Near-miss triggers:
- Promoting a SIL campaign to HIL with a tolerance policy: the SIL/HIL
  bridge skill owns promotion; this skill owns model fidelity.
- Pure host unit tests with no emulated hardware: no emulator needed.
- Hardware bench or instrument setup: the bench hardware abstraction
  skill owns it.
- A different emulator with different project files: reuse the concepts
  but map the file ownership table to that tool.

## When Not to Use

- Claiming hardware behavior from a model that does not represent it.
- Electrical, power, RF, thermal, or EMC claims.
- A test suite with no platform description or firmware image to pin.
- Debugging the simulator's own source code as a product.

## Required Inputs

- Firmware image (.elf) built from the exact source revision and
  toolchain under test.
- Platform description (.repl) or a verified upstream board description
  to extend.
- Test claims in a list, each with an identifier and a mechanism.
- Installed simulator version and its file hash.
- Test suite (.robot) and the keyword libraries it uses.

## Optional Inputs

- Hardware register traces or logic-analyzer captures for cross-check.
- Prior fidelity logs and known model issues.
- Available peripheral models and their documentation.
- CI runner image and artifact retention policy.
- Renode script analyzers, UART logs, and execution traces.

## Prerequisites

- The ELF loads and the platform boots to a console or a known symbol.
- The test harness runs locally with the same command CI will use.
- Hash tooling is available for every input file.
- A reference manual or hardware trace exists for claims that need
  cross-checking.

## Project File Ownership

| File | Owns | Must be pinned | Common mistake |
|---|---|---|---|
| .repl | Emulated CPU, memories, peripherals, register sets, IRQ topology, board wiring | Model revision and SHA-256 | Treating it as the production device tree or an electrical schematic |
| .resc | Machine creation, platform load, image load, peripherals, analyzers, terminals, execution control | Script hash plus every included file | Copying an unrelated board script; loading the image twice or starting the machine twice |
| .robot | Executable checks, stimulus, assertions, setup and teardown | Suite hash and keyword library version | Asserting an initialization message instead of the outcome |
| .elf | Exact target-architecture firmware from the project revision and toolchain | SHA-256, source revision, toolchain | Loading a stale or locally patched image |

Rules:
- Resolve paths relative to the script location and use one path syntax
  throughout.
- Extend a verified board description rather than copying an unrelated
  one; check whether the script already loads the image or starts the
  machine before adding it.
- Take keyword signatures and object names from the installed simulator
  version and the loaded platform, not from snippets.
- A generated file is never hand-edited; change its source instead.
- The .repl describes modeled behavior, not the real board's electrical
  truth.

## Per-Claim Fidelity Classes

Classify every claim before running it.

| Class | Meaning | Allowed claim |
|---|---|---|
| SUPPORTED | The model implements the mechanism and the assertion exercises it | Strong pass for that behavior |
| APPROXIMATE | The model implements the mechanism with known idealizations | Pass only with the idealization stated; never a hardware claim |
| MISSING | No model for the mechanism | Blocked by model: do not run the claim here, escalate |
| UNVERIFIED | A model exists but its fidelity for this mechanism is not established | Provisional only; treat as not proven |

Rules:
- A passing test never upgrades a class. Only new evidence does.
- Record the evidence for each class: model source or documentation,
  register coverage, hardware cross-check where available.
- Track test coverage (checks that ran and passed) separately from model
  coverage (mechanisms the model represents). High test coverage over low
  model coverage means many tests inside a small world.
- A requirement that depends on an unmodeled mechanism stays uncovered
  even when every test passes.

```yaml
claims:
  - id: C-001
    claim: UART TX completes an interrupt-driven transfer
    mechanism: uart peripheral with IRQ
    class: SUPPORTED
    evidence: model implements uart and irq; test asserts received bytes
  - id: C-002
    claim: Watchdog resets the core after a 2 s timeout
    mechanism: watchdog timing
    class: APPROXIMATE
    idealization: virtual time, no oscillator drift or reset delay
  - id: C-003
    claim: Brownout detector trips below 2.9 V
    mechanism: analog supply comparator
    class: MISSING
    action: run on hardware only
```

## CI Evidence Recipe

The recipe must be reproducible from the bundle alone.

```yaml
ci_job:
  simulator:
    name: renode
    version: "1.x.y"
    sha256: "<simulator-archive-hash>"
  inputs:
    platform: {path: boards/target.repl, sha256: "<hash>"}
    script: {path: tests/boot.resc, sha256: "<hash>"}
    suite: {path: tests/boot.robot, sha256: "<hash>"}
    image: {path: build/firmware.elf, sha256: "<hash>", source_rev: "<git-rev>", toolchain: "<id>"}
  command: renode-test --variable PLATFORM:boards/target.repl --variable IMAGE:build/firmware.elf tests/boot.robot
  determinism:
    virtual_time: true
    network: disabled
    test_order: fixed
    seed: 0
  artifacts: [robot_output.xml, console.log, uart.log, run_manifest.json]
  fail_on: [nonzero_exit, any_fail, hash_mismatch, missing_artifact]
  timeout_s: 600
  retries: 0
```

Recipe rules:
- One command, recorded verbatim, with the working directory.
- Every input hash is verified before the run; a mismatch fails fast.
- No external network, no wall-clock dependency, fixed test order.
- Retries are zero by default; a flaky test is a defect to quarantine with
  a reason, not to retry silently.
- The run manifest records simulator version, hashes, commit, date, and
  exit code.
- Artifacts are retained per policy so an old verdict can be re-examined.

## Model-Bug Handling

1. Reproduce minimally and save the console log, script, platform, and
   image hashes.
2. Separate the causes: is it the model, the test, the script, or the
   firmware? Cross-check registers against the reference manual or a
   hardware trace.
3. Check the installed version's release notes; the issue may already be
   fixed.
4. File the issue upstream with the minimal reproduction and expected
   versus observed behavior.
5. Quarantine the affected test with a skip reason that references the
   issue id. Never convert a failure to a silent pass.
6. Workaround, if needed: record a deviation with Rule ID, reason,
   approver, removal condition, and expiry.
7. Pin the simulator version until the fix lands.
8. Never patch installed model files silently. If a local patch is
   unavoidable, keep it as a tracked patch file with a hash and re-apply
   instructions.
9. After an upgrade, re-run the fidelity matrix, reclassify claims, and
   diff the results against the old baseline.

Fidelity log entry:
```yaml
model_issue:
  claim: C-002
  class: APPROXIMATE
  symptom: watchdog fires at a different virtual time than hardware
  cause: model timer granularity
  issue_ref: upstream-1234
  workaround: assertion widened to a range, deviation DEV-07
  status: open
  removal_condition: fixed simulator version verified on hardware trace
```

## Execution Workflow

1. Restate the target, simulator version, claims, and CI environment.
2. Inventory the four project files and assign an owner to each.
3. Pin every file by hash and revision in the run manifest.
4. List the claims and map each to a modeled mechanism.
5. Inspect the platform model and classify each claim with evidence.
6. Write or adapt the script and the tests for the classified claims.
7. Run locally with the exact CI command; capture logs.
8. Run CI and archive the evidence bundle.
9. Handle divergences through the model-bug procedure and update the log.
10. Deliver the fidelity matrix, the pinned project, and the evidence.

## Tool Invocations

No MCP tool is required: the project files, the fidelity matrix, and the CI evidence bundle are local artifacts.

- Validate a fidelity matrix with `python scripts/validate.py <matrix.md>`; with no argument the bundled template is checked.
- Use `references/fidelity-classification.md` when assigning a class and `checklists/review.yaml` as the pre-verdict gate.
- Run the exact CI command recorded in the recipe, never a hand-typed variant.
- A future MCP binding may fetch simulator versions and run the suite read-only; classification of a claim stays a reviewed decision.

## Decision Rules

- The .repl is a model, not a schematic or a device tree.
- Classify before running; never claim first and classify later.
- A pass does not promote a class; MISSING blocks, UNVERIFIED is not a pass.
- One file, one owner, one pin per run.
- Virtual-time results are always stated with that idealization.
- Assert outcomes (registers, state, received bytes), not log strings,
  whenever the outcome is observable.
- A model bug is a tracked deviation, never a silent local patch.
- If the test needs an unmodeled mechanism, move the claim to hardware.

## Checklists

- Project files: .repl pinned with revision and hash, .resc with every include, .robot with keyword library version, .elf with source revision and toolchain, one owner per file.
- Fidelity: every claim has an id and mechanism and is classified, evidence recorded per class, APPROXIMATE idealizations stated, MISSING routed to hardware, UNVERIFIED marked provisional.
- CI: command verbatim, all input hashes verified, determinism recorded, artifacts retained, fail criteria explicit, retries justified or zero.
- Model bugs: minimal reproduction saved, cause separated from test and firmware, upstream issue referenced, quarantine with reason and issue id, workaround with removal condition, version pinned until fixed.

## Deliverables

- Owned and pinned emulator project (four files plus manifest).
- Fidelity matrix per claim with class and evidence.
- CI evidence bundle with run manifest and artifacts.
- Model-bug log with status and workarounds.

## Acceptance Criteria

- Every claim has a class, and no claim is reported above its class.
- The run manifest reproduces the exact verdict from the pinned inputs.
- CI fails on any hash mismatch, failure, or missing artifact.
- Model issues are tracked, quarantined with reasons, and pinned.
- A reader can tell which mechanisms are modeled and which are not.

## Validation Procedure

1. Recompute every input hash and compare with the run manifest.
2. Re-run the CI command locally and compare results.
3. Walk the fidelity matrix against the platform description; spot-check
   one SUPPORTED, one APPROXIMATE, and one MISSING claim.
4. Inspect the robot output for assertions that check outcomes rather than
   log strings.
5. Confirm the quarantine list matches the open model issues.
6. Human review for any APPROXIMATE claim used as a release input.

## Common Failure Modes

- A copied board script that loads the image or starts the machine twice.
- A stale ELF that does not match the source revision.
- Asserting a boot log line and calling it behavior.
- Marking a claim SUPPORTED because the test passed.
- Treating UNVERIFIED as a pass.
- Patching an installed model file locally and losing the change on upgrade.
- Retrying a flaky emulator test until it passes.
- Reporting virtual-time timing as hardware timing.
- A .repl edited as if it were the production device tree.

## Guardrails

- No secrets in project files or logs.
- No silent edits to simulator installations; patches are tracked.
- No claim above the assigned fidelity class.
- Do not delete a failing test; quarantine it with a reason.
- Keep old evidence bundles for comparison.
- Never claim certification or compliance from emulator results.

## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified
  artifacts, evidence records, safety-critical code. AI must not modify
  these without an explicit human-approved change request.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; a human decides
  and approves each step. Includes architecture, requirements, and
  configuration that affects verification.
- **Non-critical zone** (AI unrestricted): documentation, examples,
  generated scaffolding, and low-risk refactors, subject to review.

## Copyright-safe standards references

Only standard identifiers, clause numbers, applicability metadata, and
project-authored interpretations are stored. Normative text is never
reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| RM-1 | (none declared) | MEDIUM |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety or security critical; human approval and impact assessment required |
| HIGH | Significant impact; review required |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

All rules in this skill default to MEDIUM unless the rule map marks them
HIGH or CRITICAL.

## Deviation management

Record every deviation as a first-class artifact with: Rule ID, reason,
file or location, approver, and date. CRITICAL-rule deviations require
safety-lead approval and an impact assessment. A deviation is never
recorded only as a code comment.

## References

Project-local:
- `references/fidelity-classification.md`: class definitions, evidence, promotion rules.
- `checklists/review.yaml`: project-file, claim, CI, model-bug, and verdict gates.
- `templates/fidelity-matrix.template.md`: matrix skeleton validated by `scripts/validate.py`.

No normative standard is mapped for this skill. Add identifiers, clause numbers, and applicability metadata only through an approved mapping, and never reproduce normative text.
