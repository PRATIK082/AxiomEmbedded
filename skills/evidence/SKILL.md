---
name: evidence
description: >
  Evidence taxonomy, integrity rules, and packaging for assessments. Use when
  assembling assurance cases or audit packs.
version: 1.2.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.evidence
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-automotive-release-readiness]
  checklists: [checklists/evidence-checklist.md]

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
# Evidence skill

Assembling audit-ready evidence: what counts as evidence, how it is captured,
stored, versioned, and presented for safety/security assessment and release
sign-off.

## 1. Purpose and scope

**Purpose.** Make every claim verifiable by an independent party months later --
no evidence, no claim, no release.

**In scope.** Evidence taxonomy (reviews, analyses, test reports, tool outputs,
approvals), capture automation, storage and retention, the repo's evidence
schema (`schemas/evidence.schema.json`, `compliance-evidence.schema.json`),
and evidence review before assessment.

**Non-goals.** Creating the engineering artifacts themselves (owned by each
lifecycle skill). This skill governs their packaging and integrity.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO 26262-8 | 2018 | Clause 10 documentation: work-product identification, versioning, approval records | `https://www.iso.org/standard/68390.html` |
| 2 | DO-178C | 2011 | S11 software life-cycle data: plans, standards, verification results, configuration index | `https://www.rtca.org/products/software-considerations-in-airborne-systems-and-equipment-certification-do-178/` |
| 3 | ISO/IEC/IEEE 15289 | 2019 | Content of life-cycle information items (reviews, reports, plans) | `https://www.iso.org/standard/73196.html` |

## 3. Evidence taxonomy

| Class | Examples | Captured by |
|-------|----------|-------------|
| Review records | Requirement/architecture/code review minutes with dispositions | Human sign-off + tool export |
| Analysis results | FMEDA, FTA, WCET, timing, static-analysis reports | Tool output, version-pinned tool |
| Test results | Unit/integration/system/validation reports with environment | CI artifacts + hardware records |
| Tool qualification | TCL/TQL reports, validation suites | `safety` S6 / DO-330 process |
| Approvals | Baselines, waivers, deviation approvals, assessment reports | Named approver + date, never anonymous |

## 4. Integrity rules

1. **Tool outputs are primary.** Hand-written summaries support but never
   replace the tool artifact (coverage XML, test logs, analyzer reports).
   Record tool name + version with every artifact.
2. **Immutable once approved.** Approved evidence is read-only; superseding
   requires a new version with a change reason -- silent edits to evidence are a
   process violation.
3. **Retention planned.** Retention periods defined per artifact class at
   project start (product lifetime + regulatory tail, typically 10-15 years
   automotive); storage format must remain readable (PDF/A or plain-text
   formats, no proprietary-only binaries).
4. **Schema-conformant.** Machine-readable evidence validates against
   `schemas/evidence.schema.json` and `compliance-evidence.schema.json`;
   non-validating evidence is incomplete work.

## 5. Release gates (blocking)

1. Evidence checklist complete per the integrity level (no missing classes).
2. All artifacts schema-valid with tool versions recorded.
3. Approvals named and dated; no self-approval of safety/security artifacts.
4. Retention locations assigned and verified readable.

## 6. Verification of this skill (Phase 4 gate)

- Spot-check: pick any claim, retrieve its evidence in under 5 minutes.
- Schema validation enforced in CI where evidence is machine-readable.

## 7. Evidence levels and honest boundaries

Every evidence record declares exactly one verdict per claim. The four levels are not a score; they state what happened during execution.

| Level | Means | Does not mean |
|---|---|---|
| PASS | The check executed and its assertion held | The requirement is safe, complete or accepted |
| FAIL | The check executed and its assertion did not hold | The work is worthless; the failure is still the finding |
| NOT_RUN | The check was planned but not executed | Anything about the result; never collapse to PASS |
| INCOMPLETE | Execution started but coverage is partial (skipped, aborted, cancelled) | Partial success that can be rounded up |

Boundaries:
- One claim, one level. A summary may aggregate levels but must keep the worst level visible.
- A verdict is never upgraded between levels: a host PASS is not a SIL PASS and a SIL PASS is not a HIL PASS (level selection and the hardware boundary: `axiom-validation-levels`).
- An ELF, object file or summary cannot replace missing source. If the source is absent, the record is incomplete regardless of what binary exists.
- A skipped test is INCOMPLETE, not PASS; zero executed tests is INCOMPLETE.
- An unknown or missing result field is FAIL for gating purposes (honesty default).

## 8. Evidence records

An evidence record is the smallest immutable unit that lets an independent party re-check a claim. A transcript is not a record.

Minimum identity fields:
- Artifact identity: path, lowercase sha256, size, role.
- Toolchain: tool name, exact version, configuration or flags.
- Revision: source revision plus model, rig or bench revision that produced the result.
- Conditions: environment, voltage, temperature, load, timebase, fixture or rig ID.
- Raw output: machine-readable logs, traces or measurements, or an immutable reference to them with a hash.
- Tolerances: the acceptance limit and the measurement uncertainty, so a margin can be judged.
- Verdict: PASS, FAIL, NOT_RUN or INCOMPLETE, with the reason for anything not PASS.

Rules:
- Machine-readable logs, not transcripts. Store JSON, XML, JUnit, CSV or binary traces; a pasted chat or console narrative is commentary, not evidence. Full logs live as artifacts under the run record (`.axiom/runs/<timestamp>/<skill-id>/`), not in the model context.
- The raw artifact is primary. A hand-written summary may support it but never replaces it.
- Partial progress is preserved on cancellation or budget stop: write the done/remaining checkpoint before the long command and at every stop, so the next consumer resumes instead of repeating.
- A budget is a limit, not progress. Spending the whole budget does not mean the work is complete; report progress by executed checks, not by elapsed time or number of calls.
- A generic exit code is not a diagnosis: attach the log excerpt that explains it.
- Records are immutable once approved; a correction creates a new version with a change reason.

## 9. Handoff bundle discipline

A handoff bundle is the durable, consumer-readable set of files a downstream task receives. Verify it on the copy the consumer retrieved, never on the producer workspace: the producer tree may hold uncommitted work the consumer will never see.

Manifest (exact schema, no extra keys):

```json
{
  "schema_version": 1,
  "required_paths": ["src/session.c", "config/storage.h"],
  "artifacts": [
    {"path": "src/session.c", "sha256": "<64 lowercase hex>", "role": "source"},
    {"path": "config/storage.h", "sha256": "<64 lowercase hex>", "role": "config"}
  ]
}
```

Rules:
- Roles come from a fixed allowlist (source, config, license, evidence, firmware); at least one source artifact is required. A new role is a schema change, not ad hoc text.
- Paths are relative with forward slashes: no drive, no absolute prefix, no `.` or `..` segment, no empty segment, no trailing space or dot, no reserved device name, and no symlink anywhere in the path.
- Hashes are lowercase 64-hex sha256 of the file bytes; duplicate paths (case-insensitive) are rejected.
- required_paths must be a subset of the declared artifacts.
- TOCTOU hardening: stat the path, open it, fstat the descriptor and compare identity (device, inode, mode, size, mtime) before reading; hash by streaming the descriptor; fstat again and stat the path again after reading; reject on any identity change. Hash the stream you verified, not the path you looked up.
- Verify the retrieved copy: extract the bundle from its durable destination and run the check there. A check on the producer workspace proves nothing about what was delivered.
- Unsafe paths are rejected, not normalized: a manifest with traversal, absolute paths or symlinks is invalid even if the target file exists.

What the verifier proves: the declared files exist on the retrieved copy, match their declared hashes, and the manifest is well formed. What it does not prove: dependency completeness (a self-consistent manifest can omit a required file), license correctness, that the bundle builds, that a test verdict is right, or that integration happened. Those require a comparison against the authoritative build/feature inventory and separate review.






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

