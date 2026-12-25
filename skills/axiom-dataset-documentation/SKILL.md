---
name: axiom-dataset-documentation
title: Dataset Documentation
description: >
  Documents robotics datasets: provenance, licensing, splits, labeling protocol,
  sensor calibration notes, and known biases. Use when dataset documentation
  tasks arise in robotics projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [robotics]
platforms: [mpu, soc]

axiom:
  dotted_name: axiom.robotics.dataset.documentation
  domain: robotics
  subdomain: ai-data
  category: documentation
  maturity: experimental
  owner: axiom-embedded
  tags: [ai-data, dataset]

  related_skills: [axiom-dataset-documentation-review]
  checklists: [checklists/review.yaml]
  templates: [templates/dataset-documentation.template.yaml]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: ["ISO/IEC 23894:2023", "ISO/IEC 23053:2022"]
  artifact_types: [dataset card, labeling protocol]
  mcp_tools: [run_skill, validate_skill]

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [dataset location, collection notes, license terms]
  outputs: [dataset card, labeling protocol]
  required_tools: [validate_skill]
  optional_tools: [run_skill]
---
# Axiom Dataset Documentation

## Purpose
Produces the dataset card for dataset documentation work. Documents robotics datasets: provenance, licensing, splits, labeling protocol, sensor calibration notes, and known biases.
This is the builder skill; its output is always passed to the checklist-reviewer partner before release use.

The card is an evidence artifact: every statement is either observed in the
data, reported by the collector, or explicitly marked unknown. It is not a
marketing summary and not a privacy audit.

## When to Use
- A dataset is acquired, merged, relabeled, or re-split and needs a card.
- A model consumes the dataset and the training team needs provenance,
  licensing, split policy, and known biases recorded.
- Data is uploaded to a platform and the ingestion shape must be documented.
- The project needs the dataset documentation build workflow.
- Inputs listed below are available.

## When Not to Use
- As a substitute for qualified safety/security certification review.
- As a privacy audit: the card records what is known, it does not authorize
  use of personal data.
- When the required inputs are absent (record the gap instead of inventing data).
- For model documentation (record as model-card work, not dataset-card work).

## Required Inputs
- dataset location (local path, bucket, or archive) with a content hash.
- collection notes: devices, sensors, environment, operators, dates.
- license terms and redistribution constraints.
- label definitions and the labeling tool or protocol, when labels exist.
- sensor calibration records or coefficients, when available.

## Execution Workflow

1. Normalize the request into objective, scope, and constraints.
2. Inventory the dataset: files, formats, counts, sizes, and a hash per
   top-level item. Record the command used.
3. Inspect the actual data before trusting the notes: load a sample of each
   format and print shape, dtype, units, channel order, and value range.
   State which shape was found.
4. Fill every template section and tag each field with an evidence label (see
   *Evidence Vocabulary*). Leave nothing silently blank: write `unknown` with
   a reason and what would close the gap.
5. Document the labeling protocol (label set, single vs structured
   multi-label, segment indexing rules, annotator classes, agreement checks).
6. Document the ingestion shape when the data is uploaded programmatically.
7. Validate structurally (template fields) and semantically (checklist gates).
8. Record traceability from each card statement to its source (file, command,
   or conversation).
9. Hand the artifact to the reviewer partner with open questions.

## Standard Basis
| Standard | Edition | Clauses considered | Project use |
|---|---|---|---|
| ISO/IEC 23894 | 2023 | AI risk-management guidance | AI data governance for perception datasets |
| ISO/IEC 23053 | 2022 | AI decision-making framework | AI data governance for perception datasets |

Cite number, title, edition/year, clause only. Summaries are original language; no normative text is reproduced.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Prefer explicit configuration over invented defaults; flag every assumption.
- Safety/security-relevant outputs require human review (review_required: true).
- When collection notes and observed data disagree, document both and state
  which was found in the data; never silently normalize.
- A split is documented only with its policy and the leakage checks that were
  run (same session, same subject, adjacent windows).
- A license statement quotes the identifier and summarizes the terms; it never
  paraphrases them into something more permissive.
- Personal data is described by category, never reproduced.

## Workflow
Follow the workflow above; record per-step evidence in the run manifest.

## Deliverables
- dataset card (template-complete).
- labeling protocol.
- run manifest with the dataset hash, the inventory command, and evidence labels.

## Acceptance Criteria
- `validate_skill` passes; checklist gates all green; traceability complete.
- Every card field carries an evidence label; no silent blanks.
- Dataset hash and inventory command recorded.
- Split policy and leakage checks documented.
- License and privacy notes reviewed by a human.

## Acceptance
- All checklist gates pass; findings carry severity, evidence, and action.

Partner skill: axiom-dataset-documentation-review.

_Generated by scripts/scaffold_robotics_suite.py; all prose is original AxiomEmbedded content._

## Dataset Card Content Model

| Field group | Must record | Evidence source |
|---|---|---|
| Identity | name, version, date, hash, size, file count | inventory command |
| Provenance | collector, device(s), sensors, environment, dates, operators | collection notes |
| Contents | modalities, channels, units, sampling rate, shapes as found, value ranges | inspection of the data |
| Labels | label set, single vs structured multi-label, annotator classes, agreement | labeling tool export |
| Splits | train/validation/test counts, policy, leakage checks | split script output |
| Calibration | sensor coefficients, reference instrument, date, unit | calibration record |
| Biases | coverage gaps, class imbalance, environment skew | analysis and report |
| License | identifier, redistribution, restrictions | license text |
| Privacy | personal-data categories, redaction state | privacy review |
| Ingestion | envelope fields, interval, sensor names and units, formats | upload configuration |
| Limitations | what the dataset cannot support | author judgement, marked as such |

## Labeling Protocol

- Define each label with a positive and a negative example in words.
- State single-label or multi-label. For time-segmented labels:
  - segments carry a start index, an end index, and a label;
  - the end index is inclusive;
  - segments must cover the whole sample, with the sample's value count as
    the upper bound; gapped or partial arrays are rejected;
  - convert indices to milliseconds with the fixed sampling interval
    (time = index * interval), never with a per-sample timestamp guess.
- Treat a sample as multi-label when it has two or more segments.
- Record annotator classes (expert, trained, model-assisted) and the agreement
  method; a disagreement rate without a resolution policy is not a protocol.
- Keep raw labels next to any adjudicated revision.

## Ingestion Shape

When samples are uploaded programmatically, the card records the envelope:

- JSON or CBOR body with three top-level members: `protected` (format
  version, algorithm, issued-at), `signature` (HMAC-SHA256 hex, or all zeros
  when unsigned), `payload`.
- `payload`: device name and type, interval in milliseconds, sensors as
  name/units pairs, and values as rows aligned with the sensor order.
- Values rows match the sensor count; units match what the processing stage
  expects; the interval matches the device sampling rate.
- Optional upload headers (label, no-label, duplicate rejection, date-based
  ID) are recorded when used.
- Limits: files per request and maximum file size are project settings; the
  card records what was actually used.

## Docs-vs-Reality Tolerance

Documentation and observed data disagree routinely. The rule:

1. Accept both documented and observed shapes as possible.
2. Inspect the real data (shape, dtype, value range, units, channel order).
3. State which shape was found and in which file.
4. Document the discrepancy and the branch the tooling took.

Typical cases: label arrays as one-hot versus structured integer columns
versus JSON text; ID files as an object with a key versus a bare array;
parameter files as an object with metadata versus a bare array; metadata
actions that merge versus replace. Never coerce silently.

## Evidence Vocabulary

Tag every field of the card with one of:

| Tag | Meaning |
|---|---|
| observed | Read directly from the data or a command output. |
| reported | Given by a person or a document, not independently checked. |
| verified | Checked against a second source or a reference measurement. |
| inferred | Derived by analysis; the derivation is recorded. |
| assumed | A working assumption with a reason and a review date. |
| unknown | Not available; the gap and what would close it are recorded. |

## Common Failure Modes

- Card copied from collection notes without inspecting the data -> wrong
  shapes and units documented.
- Split documented without a leakage check -> test score inflated.
- License summarized from memory -> redistribution risk.
- Multi-label segments with an exclusive end index -> last sample unlabeled
  and rejected on upload.
- Calibration coefficients without provenance -> irreproducible preprocessing.
- Personal data left in the card or in file names -> privacy incident.






## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code. AI must not modify without human approval.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.



## Copyright-safe standards references

Identifiers and clause numbers only -- no normative text reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | ISO/IEC 23894:2023 | MEDIUM |
| R2 | ISO/IEC 23053:2022 | MEDIUM |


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

