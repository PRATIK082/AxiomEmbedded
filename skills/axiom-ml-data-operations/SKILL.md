---
name: axiom-ml-data-operations
title: ML Data Operations for Embedded Pipelines
description: >
  Operates the data side of an embedded ML pipeline: dataset labeling with
  preview/apply staging, synthetic-data provenance, the DSP feature-server
  contract, training-container packaging, and dataset-layout reality checks.
  Use when curating, labeling, generating, validating, or packaging data that
  feeds an embedded model, or when a training run cannot reproduce its
  dataset. Not for firmware inference integration, and not for generic
  analytics on already-clean tabular data (near-miss: no device pipeline or
  dataset release involved).
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu, soc]
axiom:
  dotted_name: axiom.platform.ml.data_operations
  domain: all
  subdomain: all
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/dataset-card.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, implement, verify, evidence]
  standards: []
  artifact_types:
  - dataset card
  - label manifest
  - synthetic-data manifest
  - feature contract
  - training container spec
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs:
  - raw dataset snapshot
  - label schema
  - annotation exports
  - synthetic generator configuration
  - DSP feature configuration
  - training environment requirements
  outputs:
  - validated dataset release
  - label and synthetic manifests
  - feature-server contract
  - pinned training container
  required_tools: []
  optional_tools: []
---
# ML Data Operations for Embedded Pipelines

## Purpose

Embedded models fail for data reasons long before they fail for inference
reasons: a class folder misspelled so it is silently ignored, the same
recording in train and test, synthetic examples leaking into evaluation, a
feature server whose scaling differs from the firmware, or a training
container that cannot be rebuilt. This skill treats data as a versioned
engineering artifact: intake is immutable, labels move through preview and
apply staging, synthetic data carries provenance, features are governed by an
explicit contract, and containers are pinned by digest.

## When to Use

- A dataset is collected, labeled, cleaned, split, or released for training.
- A synthetic-data generator augments an embedded sensor dataset.
- Host-side DSP features must match firmware feature extraction.
- A training environment must be packaged, pinned, or reproduced.
- A training run's results cannot be traced back to exact data.
- Class counts, split contents, or label files are suspected to be wrong.

## When Not to Use

- Wiring an exported model into firmware - use the inference integration
  procedure.
- Generic analytics on clean tabular data with no device pipeline.
- Annotating a handful of examples for a demo where no release is produced.
- As a substitute for the dataset's license terms or privacy review.

## Required Inputs

- Raw data snapshot with source, acquisition conditions, license, and
  collection date.
- Label schema: classes, attributes, ignore regions, and version.
- Annotation exports from the labeling tool, with tool version.
- Synthetic generator configuration: version, seed, parameters, and source
  assets.
- DSP feature configuration: window, hop, filters, scaling, dtype, and
  channel order.
- Training environment requirements: base image, dependencies, hardware, and
  entrypoint.

## Optional Inputs

- Prior dataset releases and their cards.
- Inter-annotator agreement history.
- Known-bad file list and exclusion criteria.
- Expected class distribution from the deployment domain.
- Feature parity vectors captured from firmware.
- Storage and access-control constraints.

## Prerequisites

- Raw data is stored read-only and hashed.
- Privacy and license review is complete for the intended release.
- The label schema is agreed and frozen before the campaign starts.
- Sufficient storage exists for raw, staging, and released copies.

## Execution Workflow

1. Snapshot and hash the raw data. Hash every file, record counts and total
   size, capture the source and license, and make the snapshot read-only.
   Never label, rename, or delete inside the raw snapshot; all work happens on
   derived copies.
2. Run the dataset-layout reality check before anything else:
   - Enumerate the actual directories and files, not the documented layout.
   - Count per class, split, site, device, subject, and label file.
   - Check extensions, zero-byte files, unreadable files, and truncated
     records.
   - Detect exact duplicates by content hash and near-duplicates where
     relevant.
   - Check for leakage: the same recording, subject, or session across train,
     validation, and test.
   - Verify sample rate, channel count, dtype, duration, and timestamp
     consistency; watch timezones and clock drift.
   - Compare label files and manifest entries against files on disk in both
     directions.
   - Report every delta between the documented layout and reality. A mismatch
     blocks training until explained.
3. Freeze the label schema. Classes, IDs, attributes, and ignore semantics get
   a version. IDs are stable strings, never positional indexes.
4. Use preview/apply staging for labeling. First run the labeler in preview
   mode to produce a proposed diff: per-class counts, changed labels, new or
   removed classes, geometry changes, and rejected items. Review the diff
   against expectations and a sample. Then apply to a staging copy, validate
   the staging output with the same checks, and promote atomically to the
   release location. Never apply labels in one irreversible step.
5. Run label QA. Measure inter-annotator agreement on a stratified sample,
   spot-check every class, confirm ignored regions are excluded, and verify the
   file-to-label mapping. Publish a label report with disagreements and their
   resolution.
6. Handle synthetic data with full provenance. Record generator name and
   version, seeds, parameters, source assets and their licenses, the
   transformation chain, counts per class, and the output hash. Store the
   generation command. Every synthetic item carries a `synthetic` flag and a
   generator ID, and synthetic items never enter the test or validation
   splits. Review realism limits and the sim-to-real gap, and keep a rejection
   log for generated items that were discarded.
7. Define the DSP feature-server contract:
   - Request: sample rate, window length, hop, channels, dtype, endianness,
     and calibration state.
   - Processing: filter coefficients and version, normalization, windowing,
     scaling, and clip behavior.
   - Response: feature names in order, shape, dtype, units, and version.
   - Behavior: determinism, error codes, timeout, and batch semantics.
   - Versioning: the contract and the implementation image hash.
   The training feature path and the firmware feature path must produce the
   same vectors for the same input, or differ only within a documented
   tolerance with a written justification. Pin the server image digest.
8. Package the training container. Pin the base image by digest, lock
   dependencies with hashes, define the entrypoint, mount paths, environment
   variables, random seeds, and expected outputs. The container performs no
   network access at training time. Record the build command, digest, and
   dataset mount in the run manifest.
9. Produce the dataset card: provenance, license, schema version, counts per
   class and split, known gaps and biases, synthetic fraction, exclusion
   criteria, collection conditions, and the generation recipe.
10. Release with a version and content hash. Downstream training references
    the version and hash, never a mutable path. Freeze the release; changes
    produce a new version.

## Tool Invocations

No MCP tool is required: the dataset checks run as local, deterministic commands against the snapshot, the manifests, and the released copies.

- Validate a dataset card with `python scripts/validate.py <card.md>`; with no argument the bundled template is checked.
- Record every external command (labeler preview and apply, generator, container build) with its version and full arguments in the run manifest.
- Use `references/dataset-release-contract.md` for the release layers and `checklists/review.yaml` as the gate list.
- A future MCP binding may expose snapshot hashing and count reconciliation as read-only tools; release promotion stays a human gate and is never a tool side effect.

## Decision Rules

- Raw data is immutable. Labels live in a separate, versioned layer.
- Preview before apply; apply to staging; validate; promote atomically.
- The layout reality check runs before training and after every data move.
- Synthetic data is never evaluated as if it were real, and never enters the
  test or validation splits.
- A feature server is part of the model contract. Its version and image hash
  are pinned, and its outputs are parity-tested against firmware.
- Training containers are pinned by digest, not by tag.
- A dataset release is immutable and content-addressed.
- Any unexplained count, split, or schema delta blocks the release.

## Checklists

### Intake

- [ ] Raw snapshot hashed and read-only.
- [ ] Source, license, and collection conditions recorded.
- [ ] Privacy review complete.
- [ ] Storage and access controls in place.

### Layout reality check

- [ ] Actual tree enumerated and compared with the documented layout.
- [ ] Counts per class, split, site, and device reconciled.
- [ ] Corrupt, empty, and unreadable files listed.
- [ ] Exact and near duplicates detected.
- [ ] Leakage check across splits by recording, subject, and session.
- [ ] Sample rate, channels, dtype, and duration consistent.
- [ ] Manifest and label files match disk in both directions.

### Labeling

- [ ] Schema frozen and versioned with stable IDs.
- [ ] Preview diff reviewed before apply.
- [ ] Applied to staging, validated, then promoted atomically.
- [ ] Inter-annotator agreement measured.
- [ ] Label report published.

### Synthetic data

- [ ] Generator version, seeds, parameters, and command recorded.
- [ ] Output hash and per-class counts recorded.
- [ ] Every item flagged with generator ID.
- [ ] No synthetic item in test or validation.
- [ ] Realism limits and rejection log documented.

### Feature server

- [ ] Request/response schema versioned.
- [ ] Filter, scaling, dtype, endianness, and channel order defined.
- [ ] Determinism and error behavior specified.
- [ ] Server image digest pinned.
- [ ] Parity vectors against firmware pass.

### Training container

- [ ] Base image pinned by digest.
- [ ] Dependencies locked with hashes.
- [ ] Entrypoint, mounts, environment, and seeds defined.
- [ ] No network at training time.
- [ ] Build command and digest in the run manifest.

## Deliverables

- Dataset card for the release.
- Label manifest with schema version and diff history.
- Synthetic-data manifest with provenance.
- Feature-server contract and parity vectors.
- Pinned training container specification and digest.
- Layout reality-check report.

## Acceptance Criteria

- Every count and split in the card is reproducible from the released data.
- No leakage or synthetic contamination exists in evaluation splits.
- Labels were previewed, staged, and validated before promotion.
- Feature parity between host and firmware is demonstrated or deviation is
  documented.
- The training container rebuilds to the recorded digest.
- Downstream references use version plus hash.

## Validation Procedure

1. Re-hash the release and compare with the card.
2. Recount classes and splits independently and compare.
3. Re-run the leakage and duplicate checks on the release.
4. Regenerate synthetic data with the recorded seed and compare hashes.
5. Run the feature-server parity vectors and compare per-feature differences.
6. Rebuild the training container and compare the digest; run a short smoke
   training with fixed seeds.
7. Inspect the manifest-to-disk mapping in both directions.

## Common Failure Modes

- Labeling in place on the raw snapshot, destroying the only original.
- A misspelled class directory silently ignored by the loader.
- Duplicate recordings split across train and test, inflating accuracy.
- Synthetic data mixed into evaluation and reported as real performance.
- A non-deterministic feature server, so training and deployment disagree.
- Float32 training features versus int16 firmware features with no scaling
  contract.
- Channel order or endianness differing between host and firmware.
- Container tag drift: `latest` rebuilt with different dependencies.
- Stale manifest listing files that no longer exist, or missing new ones.
- Label schema changed mid-campaign without a version bump.
- Timestamps in mixed timezones, or sample-rate resampling done twice.
- Symlink loops or case-insensitive path collisions duplicating data.
- PII or licensed material shipped in a release.

## Guardrails

- No secrets, PII, or licensed data in the repository; only hashes and
  metadata.
- No unsafe shell; all dataset paths validated.
- Never bypass an approval gate to make training green.
- Never claim model quality from a dataset check; these checks prove data
  integrity, not accuracy or safety.
- Keep large datasets in the designated artifact store, not in version
  control.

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

Every rule in this skill is MEDIUM by default. A rule guarding data
immutability, privacy, split integrity, or feature parity may be escalated to
HIGH or CRITICAL only with an explicit rationale in the rule map.

## Deviation management

Record every deviation as a first-class artifact with: Rule ID, reason, file
or location, approver, and date. A CRITICAL deviation requires safety-lead
approval and an impact assessment. Deviations never live as code comments
only.

## References

Project-local:
- `references/dataset-release-contract.md`: release layers, card fields, split policy, synthetic provenance, feature parity.
- `checklists/review.yaml`: gates from intake to release.
- `templates/dataset-card.template.md`: card skeleton validated by `scripts/validate.py`.

No normative standard is mapped for this skill. Add identifiers, clause numbers, and applicability metadata only through an approved mapping, and never reproduce normative text.
