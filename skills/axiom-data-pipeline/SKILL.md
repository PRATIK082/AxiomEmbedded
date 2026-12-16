---
name: axiom-data-pipeline
title: Data Pipeline
description: >
  Data Pipeline workflow for generic-embedded. Use when data pipeline tasks
  arise in generic-embedded projects.
version: 1.2.1
author: PRATIK082
license: Apache-2.0
domains: [generic-embedded]
platforms: [mcu]

axiom:
  dotted_name: axiom.generic-embedded.data.pipeline
  domain: generic-embedded
  maturity: experimental

  related_skills: []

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
# Axiom Data Pipeline

## Purpose
Data pipeline engineering for embedded and edge-AI products: raw sensor data
moves from capture through ingestion, validation, feature extraction, learning,
and deployment packaging, with a written contract at every hop. Covers the
platform-side block families, container invariants, and the ingestion envelope.

## When to Use
- Designing or reviewing the path from device capture to a deployable model.
- Authoring or modifying a custom block of any family.
- Uploading sensor data programmatically.
- A pipeline stage fails, hangs, or produces silently wrong data.

## When Not to Use
- For on-device inference integration (use edge-ai).
- For dataset card authoring (use axiom-dataset-documentation).
- For DSP filter design (use axiom-digital-filtering).
- As certification proof.

## Required Inputs
- Repository path, target files, objective, constraints.
- Data source: device, format, sampling rate, channels, units.
- Platform context: API endpoint, project ID, credentials through the
  environment (never in files).
- Downstream consumer: which block family or model expects the data.

## Optional Inputs
- Prior reports and manifests, captured samples, block scaffolding, the
  current parameter file, storage bucket names.

## Prerequisites
- Base skills loaded. Network access only for the push step, never at block
  runtime. A container build tool plus the platform's blocks CLI. Credentials
  in environment variables.

## Execution Workflow
1. Normalize the request and inspect context (blocks, parameters, samples, logs).
2. Map the pipeline (source -> ingestion -> processing -> learning ->
   deployment) and name the contract at each hop.
3. Route to the block family (S2), then draft with its contract; dry-run first
   and write only to the output directory.
4. Validate: local script run, container run, platform runner where supported.
5. Trace inputs, hashes, shapes, versions, and evidence; summarize assumptions,
   open questions, and the next action.

## Tool Invocations
- run_skill dry-run first; validate_skill gates release.

## Decision Rules
- Inspect the real data before trusting documentation; state which shape was found.
- Preview before apply; dry-run before upload.
- One parameter entry is one CLI argument, with the exact same spelling.
- Read paths from the metadata the platform passes; never hardcode them.
- A 200 response is not success; check the body and every per-file entry.
- Secrets arrive as environment variables; never log them.
- Fail loudly: non-zero exit on unrecoverable errors, never a silent pass.

## Workflow
As Execution Workflow above.

## Deliverables
- Run report + manifest under .axiom/runs/.
- Block source (Dockerfile, parameter file, entry script, pin file).
- Local test log: direct run, container run, platform runner result.
- Pipeline contract table with the shape found at each hop.

## Acceptance Criteria
- Checklist green, traceability complete.
- Every family contract for the touched block is satisfied.
- Container invariants checked (workdir, entrypoint, offline runtime, pins).
- Uploads verified per file, not only by HTTP status.

## Acceptance
- Same gates, machine-checkable.

## Validation Procedure
- validate_skills + checklist + human gate.

## Common Failure Modes
- Missing inputs invented -> require explicit inputs.
- Documentation shape trusted over data -> wrong tensor layout; inspect first.
- Secret printed in the job log -> rotate it and fix the logging.
- Runtime download in the image -> the block fails with no network; bake at build.
- Runner "passed" but nothing uploaded -> check the per-file success fields.

## Guardrails
- No secrets/shell/net; never claim compliance.
- Blocks run without network access; dependencies and weights are baked at
  build time.

## 1. Pipeline Map and Contracts

| Stage | Input | Output | Contract |
|---|---|---|---|
| Capture | sensor samples | timestamped window | channel order, units, interval |
| Ingestion | window or file | project sample | envelope + upload headers |
| Processing | raw window | features + labels | server request/response |
| Learning | features + labels | model artifact | CLI arguments + output artifact |
| Deployment | trained model | packaged artifact | metadata folders + one output |
| Validation | any stage artifact | evidence | golden window, counters |

Each hop records input shape, output shape, units, owner, and proof it was
exercised. A hop without a contract is where silent corruption lives.

## 2. Block Family Routing

| Family | Type marker | What it does | Required output |
|---|---|---|---|
| Learning | machine-learning | trains on processed features | at least one model artifact |
| Deployment | deploy | packages a trained model | exactly one deployable artifact |
| Processing | dsp | long-running feature server | features, labels, graphs, output config |
| Transformation | transform | pre-processes organization data | files in the output directory |
| AI labeling | ai-action | labels selected samples | staged or written changes |
| Synthetic data | synthetic-data | generates and uploads samples | uploaded samples |

The last two are standalone transformation blocks with their own type: no
input file or directory, acting through the API or ingestion endpoint. Do not
scaffold them as file-mode blocks.

## 3. Shared Block Anatomy

Every family ships the same skeleton:
- `Dockerfile` -- builds the container; the entrypoint runs the script.
- `parameters.json` -- block metadata plus the user-facing parameter list.
- Entry script -- any language; the contract is arguments and files.
- Dependency pin file and a `.dockerignore` excluding data and output.
- A block binding file written by the CLI on `init`; it ties the directory to
  one account/organization and block ID. Commit it in a private team repo,
  ignore it in public or shared repos.

Rules for all families: parse arguments leniently (known args only); create
the output directory if missing; never write outside it; log one flushed line
per item and never log secrets; exit 0 on success and non-zero on failure,
because a script that swallows errors leaves jobs running forever.

## 4. Block Family Contracts

Full per-family contracts live in `references/block-contracts.md`. This is the
decision surface: pick the family, open its contract, then write or review.

| Family | Use for | One-line contract |
|---|---|---|
| Learning | Training a model on processed features | CLI arguments in; at least one model artifact out |
| Deployment | Packaging a trained model | Metadata-named folders in; exactly one packaged artifact out |
| Processing | Turning raw windows into features | Long-running HTTP server; features, labels, graphs, output config |
| Transformation | Pre-processing organization data | File/directory/standalone modes; results in the output directory |
| AI labeling | Labeling selected samples | Preview stages changes; apply writes them |
| Synthetic data | Generating and uploading samples | Job ID header on every upload; verify each file |

Rules that hold across all six families:
- Inspect the real data directory before trusting the docs; state the shape
  found.
- Parse arguments leniently and create the output directory yourself.
- One parameter entry is one CLI argument, with the exact spelling.
- Secrets arrive as environment variables, never as arguments or logs.
- A 200 response is not success: check the body and every per-file entry.
- Exit non-zero on unrecoverable errors; never leave a job hanging.

Read the reference before writing a block, and again before reviewing one.

## 5. Ingestion Envelope

Structured sensor data is uploaded as JSON or CBOR with exactly three
top-level members:

```
{
  "protected": {"ver": "v1", "alg": "HS256", "iat": 1234567890},
  "signature": "<HMAC-SHA256 hex, or all zeros when unsigned>",
  "payload": {
    "device_name": "...", "device_type": "...", "interval_ms": 16,
    "sensors": [{"name": "accX", "units": "m/s2"}],
    "values": [[0.01, -9.81, 0.03]]
  }
}
```

- `protected`: format version, algorithm, issued-at.
- `signature`: HMAC-SHA256 over the protected and payload encoding; an
  all-zero string of the same length when unsigned.
- `payload`: device identity, interval in milliseconds, sensor descriptors,
  and value rows aligned with the sensor order.
- Check: row width equals sensor count; interval matches the device rate; units
  match what the processing stage expects; values are numbers, not strings.
- Upload headers: API key and content type required; label, no-label,
  duplicate rejection, and date-based ID optional.
- Limits: files per request and maximum file size are project settings.
- Response: check the body; a 200 can still carry a per-file error.

### Structured multi-label samples
A sample may carry time-segmented labels instead of one label:

```
{"structuredLabels": [
  {"startIndex": 0, "endIndex": 99, "label": "idle"},
  {"startIndex": 100, "endIndex": 299, "label": "walk"}
]}
```

- The end index is **inclusive**.
- Segments must cover the whole sample; use the sample's value count as the
  upper bound. Gapped or partial arrays are rejected.
- Convert index to time with the fixed interval: `time = index * interval_ms`.
- Treat a sample as multi-label when it has two or more segments.
- When structured labels exist, the single label field is ignored.

## 6. Container Invariants for Blocks

- Work directory `/app`; never `/home` or `/data` -- the platform mounts over
  both and your files are overwritten.
- `ENTRYPOINT` is the last instruction and starts the process; not `RUN`, not
  `CMD`. Use an unbuffered interpreter so logs stream.
- No network at runtime: install every dependency and bake every asset or
  model weight at build time.
- Pin dependency versions; copy the pin file and install before copying the
  whole source tree (layer caching).
- One process per container; servers listen on the exposed port and on all
  interfaces.
- Write only to the designated output directory; clean scratch data.

## 7. Docs-vs-Reality Tolerance

When documentation and observed data disagree:

1. Accept both documented and observed shapes as possible.
2. Inspect the real data (shape, dtype, value range, key names).
3. State which shape was found and where.
4. Branch on what was observed, log the branch, and record it in the run report.

Common cases: label arrays as one-hot versus structured columns versus JSON
text; ID files as object versus bare array; parameter files as object versus
bare array; metadata actions that merge versus replace; environment values
documented as optional but always present. Never coerce silently and never
trust a doc over a printed shape.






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
- Standard identifiers + landing URLs only.
