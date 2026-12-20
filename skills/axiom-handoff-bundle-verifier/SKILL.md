---
name: axiom-handoff-bundle-verifier
title: Handoff Bundle Verifier
description: >
  Verifies a handoff bundle before it is trusted: validates the manifest
  schema, enforces a role allowlist, requires lowercase sha256 digests,
  rejects unsafe paths, hardens verification against time-of-check to
  time-of-use races, and hashes the retrieved copy instead of trusting the
  producer workspace. Use when artifacts move between teams, agents, or
  machines and the receiver must prove that what arrived is what was sent.
  Near-miss triggers: "verify this bundle", "did the files transfer intact",
  "checksum mismatch", "is this path safe to extract".
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu, soc]
axiom:
  activity: verification
  dotted_name: axiom.platform.handoff_bundle_verifier
  domain: all
  subdomain: all
  category: verification
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/verification-report.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [verify, evidence]
  standards: []
  artifact_types: [verification report, handoff manifest, accepted artifact list, rejection record]
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [handoff bundle, manifest, retrieval record, role allowlist, trusted public key]
  outputs: [verification report, accepted file list with digests, rejected path list with rules, manifest hash]
  required_tools: []
  optional_tools: []
---
# Handoff Bundle Verifier

## Purpose

Decide, with evidence, whether a collection of files received from another party is safe to use. The verifier validates the handoff manifest against its schema, enforces a role allowlist for who may hand off what to whom, requires lowercase sha256 digests, rejects unsafe paths before extraction, hardens every check against time-of-check to time-of-use races, and hashes the retrieved copy rather than the producer's workspace.

The result is a binary verdict with a rule-level trail: accepted, or rejected with the exact path and rule that failed. There is no partial acceptance.

Out of scope: judging the content of the artifacts, malware scanning, and signature key management (the trusted key is an input).

## When to Use

- A build, test report, dataset, crash dump, or factory image moves between teams, agents, machines, or organizations.
- An archive arrives from an external supplier or a partner.
- A previous transfer failed a checksum and must be diagnosed.
- A pipeline consumes bundles automatically and needs a strict verifier.
- Near-miss triggers: "verify this bundle", "did the files transfer intact", "checksum mismatch", "is this path safe to extract", "the consumer got different bytes".

## When Not to Use

- A single local file with no manifest; use a plain digest check.
- When the transport already provides end-to-end authenticated delivery of exactly these bytes and the only question is trust in the sender; that is a different decision.
- As a malware scanner. Path and digest verification does not prove content is benign.

## Required Inputs

- Handoff bundle: an archive or a directory tree, already retrieved to local storage.
- Manifest file, signed, describing every file.
- Retrieval record: method, source record id, time, and the local path of the copy.
- Role allowlist: which producer roles may hand off which artifact roles, and which consumer roles may receive them.
- Trusted public key or key reference for manifest signature verification, obtained from a channel independent of the bundle.

## Optional Inputs

- Expected bundle id or release id from a ticket.
- Resource limits: maximum files, total bytes, compression ratio, nesting depth.
- Extras policy: whether unlisted files are allowed at all, and if so which.
- Symbol or build metadata used later by the consumer.

## Prerequisites

- Retrieval is complete and the local copy is immutable during verification (read-only or in a private directory).
- A fresh empty extraction directory under a private root exists.
- Signature verification tooling and the trusted key are available.
- Resource limits are configured; a bundle without limits is rejected.
- The verifier itself runs from a trusted, pinned installation.

## Execution Workflow

1. Record the context: bundle path, manifest path, retrieval record, role allowlist version, trusted key id, verifier version.
2. Enforce resource limits on the raw bundle before parsing: file count, total size, nesting depth.
3. Open the manifest once and keep the handle. Parse it with a hardened parser: bounded size, alias and node limits.
4. Verify the manifest signature with the trusted key. Fail closed.
5. Validate the manifest schema: version supported, required fields present, types correct, unknown fields rejected or explicitly allowed.
6. Authenticate the roles: the producer and consumer roles in the manifest must match the identities established by the retrieval channel.
7. Check the role allowlist: every file role is permitted for that producer and consumer pair. Default deny.
8. Validate every path: normalize, reject unsafe forms, reject duplicates and case collisions, check length limits.
9. Validate every digest: exactly 64 lowercase hex characters, sha256 fixed by schema, size present and non-negative.
10. Extract into a fresh empty sandbox directory using a hardened extractor that refuses traversal, symlinks, links, special files, and bombs.
11. Verify the retrieved copy: hash each extracted file from an open handle, compare with the manifest, compare sizes, and reject extras or missing files.
12. Detect concurrent modification: compare device, inode, size, mtime, and ctime before and after hashing each file; abort if anything changed.
13. Seal the result: manifest digest, per-file digests, verifier identity, time, and verdict.
14. Emit the report: accepted list, rejected list with rule ids, and the next action (accept, re-retrieve, or reject the handoff).

## Tool Invocations

No MCP tool is required: verification is a local, deterministic procedure over files the caller already retrieved.

- Validate a produced report with `python scripts/validate.py <report.md>`; with no argument the bundled template is checked.
- Use `references/verification-rules.md` as the rule registry for the rule trail and `checklists/review.yaml` as the pre-verdict gate.
- Keep the manifest handle, the extraction sandbox, and the report under one run directory so the rule trail can be replayed.
- A future MCP wrapper may pass paths and policy in and return the sealed report out; it must not perform signature or digest checks itself, and it must never upgrade a verdict.

## Manifest Schema

```yaml
manifest_version: 1
bundle_id: HO-2026-0214-03
producer:
  role: firmware-builder
  identity: builder-3
consumer:
  role: release-reviewer
  identity: reviewer-2
created_at: "2026-02-14T11:02:00Z"
transport:
  method: https-download
  source_record: retrieval-log-8891
files:
  - path: artifacts/app.elf
    role: firmware
    size: 1048576
    sha256: "<64 lowercase hex>"
  - path: docs/test-report.md
    role: evidence
    size: 4096
    sha256: "<64 lowercase hex>"
excluded:
  - path: artifacts/app.elf.debug
    reason: debug symbols delivered separately
limits:
  max_files: 500
  max_total_bytes: 2147483648
signature:
  algorithm: ed25519
  key_id: handoff-key-2
  value: "<base64>"
```

- `manifest_version` is checked against the supported set; an unknown version is rejected, never guessed.
- The signature covers the canonical bytes of the manifest. The verifier checks the exact bytes it received and never re-serializes before verifying.
- `files` is the complete inventory. A file present in the bundle and absent from the manifest is an extra and is rejected by default.
- `excluded` documents intentional omissions with a reason; it never silently hides a file that is actually present.
- `limits` are enforced by the verifier and may be tightened by local policy, never loosened by the manifest.
- Unknown top-level fields are rejected unless the schema version defines them as extensions.

## Role Allowlist

```yaml
roles:
  firmware-builder:
    may_handoff: [firmware, build-log, map-file, sbom]
  release-reviewer:
    may_receive: [firmware, evidence, sbom, map-file]
  factory-operator:
    may_handoff: [factory-image, provisioning-record]
  support-engineer:
    may_receive: [crash-dump, support-bundle]
default: deny
```

- Role names are lowercase kebab-case and compared exactly after trimming.
- An unknown role is rejected. There are no wildcards and no implicit inheritance.
- The role in the manifest must equal the role of the authenticated identity from the retrieval channel. A producer cannot self-declare a stronger role.
- Every file role must appear in both the producer's `may_handoff` and the consumer's `may_receive`. A disallowed file role rejects the whole bundle, not just that file.
- Escalation attempts are logged as security events, not ordinary failures.

## Digest Rules

- Exactly 64 characters, each in `[0-9a-f]`. No prefix, no whitespace, no separators.
- Uppercase or mixed case is rejected, not normalized. A case-insensitive compare is a defect.
- The algorithm is fixed to sha256 by the manifest schema version. A producer-supplied `algorithm` field is never trusted to downgrade to md5 or sha1.
- The digest covers the exact file bytes: no newline translation, no decompression, no text canonicalization.
- Size is verified together with the digest; equal hashes with different sizes indicate a verifier bug.
- For archives, the manifest digest covers the archive bytes; extracted members are verified individually or through the archive's authenticated index, never by re-hashing a decompressed stream against the archive hash.
- Comparison uses byte equality, not locale-dependent string operations.

## Unsafe Path Rejection

Reject a path, before extraction, when any of these hold:

- Absolute: leading `/` or `\`, a drive letter, or a UNC prefix.
- Traversal: `..` survives normalization, or the joined path escapes the extraction root.
- Symlink, hardlink, junction, reparse point, device file, FIFO, or socket.
- Reserved device names on the target OS (CON, PRN, AUX, NUL, COM1-9, LPT1-9), with or without an extension.
- Alternate data stream syntax: a colon in the name on Windows targets.
- Control characters, NUL, newline, tab inside a name, or bidirectional override characters.
- Empty segments, `//`, trailing dot or space on Windows targets.
- Overlong path beyond the target limit, or depth beyond the configured limit.
- Duplicate after normalization, or a case-insensitive collision between two entries.
- Unicode normalization changes the meaning: pick one form (NFC is typical), reject paths that differ from it, and compare collision keys in that form.
- Archive specifics: entries with absolute names, encrypted entries, nested archives beyond the depth limit, and compression ratios beyond the limit.

Extraction happens only into a freshly created empty directory under a private root, never over an existing tree.

## TOCTOU-Hardened Verification

The race: a file is checked, then opened again later, and changed in between.

- Retrieve into a private staging directory with restrictive permissions.
- Prefer verifying an immutable input: a downloaded archive or a read-only snapshot, not a live workspace.
- Open each file once with no-follow semantics, hash from that descriptor, and use the same descriptor for size and metadata checks. Never reopen by path.
- Before hashing: `fstat` the descriptor. After hashing: `fstat` again. Compare device, inode, size, mtime, and ctime. Any change aborts the verification.
- Do not verify by path and then consume by path. Move the verified handle, or re-verify immediately before use while holding a lock on the directory.
- Extract first, verify second. Verifying the archive and then extracting with a different parser reopens the race.
- Hold the extraction root with exclusive ownership for the duration; no other process writes there.
- The manifest is opened once and never reopened by path after signature verification.
- If the environment changed during the run (files, key, allowlist), the result is invalid and the run repeats.

## Verify the Retrieved Copy

- The only bytes that matter are the local retrieved copy.
- Record the retrieval method, source record, time, and destination.
- Hash the local copy and compare against the manifest.
- Never hash or stat the producer's workspace or the source path; it may be gone, different, or malicious.
- If the transport transformed the bytes (line endings, decompression, re-encoding), verify after the transformation and document it in the report.
- Keep the original archive and the extracted copy side by side until the verdict is sealed, so a failure can be diagnosed.

## Decision Rules

- Fail closed: a single violation rejects the whole bundle.
- No partial acceptance: "only the firmware is good" is not a verdict.
- Warnings never downgrade a rejection.
- Unknown manifest version, unknown role, or unknown file role: reject.
- Uppercase digest: reject, never normalize.
- Extra file: reject unless the extras policy explicitly allows and lists it.
- Missing file: reject.
- A changed file during verification: reject and retry from a clean copy.
- A verified bundle is verified only for the recorded manifest digest and verifier identity; a new manifest means a new verification.

## Checklists

Context: bundle, manifest, retrieval record, allowlist version, key id, verifier version recorded; resource limits set.

Manifest: opened once and parsed with limits; signature verified with an independent key; schema version supported and required fields present; roles authenticated and allowed; paths normalized and safe; digests lowercase sha256 with sizes.

Copy: extraction into a fresh sandbox with a hardened extractor; every file hashed from a handle with before/after metadata; no extras and no missing files; verdict sealed with manifest digest and time.

## Deliverables

- `verification-report.md`: context, verdict, rule trail.
- `accepted-files.csv`: path, role, size, sha256.
- `rejected-paths.txt`: path and rule id for each rejection.
- `manifest.sha256`: digest of the manifest bytes as received.
- Retrieval record reference and verifier identity.

## Acceptance Criteria

- The report states a binary verdict and the exact manifest digest verified.
- Every file in the bundle appears in accepted or rejected, never both and never neither.
- Every rejection names a rule.
- The digests in the report were computed from the retrieved copy.
- No extraction happened outside the sandbox.
- Resource limits were enforced and recorded.

## Validation Procedure

Run the verifier against a fixture matrix: a known-good bundle (accept); one tampered byte (reject that path); an uppercase digest (reject); a truncated or md5 digest (reject); `..`, absolute, and drive-letter paths (reject); a symlink entry (reject); a case-collision pair (reject); an extra unlisted file (reject); a missing file (reject); a wrong or unknown role (reject); a signature from an untrusted key (reject); a concurrent writer during hashing (abort); an archive bomb beyond limits (reject before extraction); an unknown manifest version (reject).

Then verify a real bundle and reconcile the report with the manifest.

## Common Failure Modes

- Verifying the producer's workspace instead of the retrieved copy: the consumer proves nothing about what it received.
- Case-insensitive digest comparison: an uppercase or mixed digest is accepted. Compare bytes.
- Path check on the raw string, extraction on the normalized one: traversal slips through. Normalize once and use the normalized path for both.
- Symlink swapped between check and use: TOCTOU. Hash from a no-follow handle and keep it open.
- Verifying before copying: the copy can differ. Verify after retrieval.
- Trusting the manifest's `algorithm` field: downgrade to md5. Fix the algorithm by schema version.
- Accepting extra files: an attacker adds a payload next to valid ones. Inventory completeness is part of the check.
- No size limits: a zip bomb exhausts the verifier. Enforce before parsing.
- Hashing the compressed stream and comparing to an extracted-file digest: always a mismatch, or worse, a false pass with a different artifact.
- Reopening the manifest by path after verification: it may have changed. Keep the handle.
- Taking the public key from the bundle: the signature proves nothing. Independent channel only.

## Guardrails

- Extract only inside the sandbox; never execute bundle content.
- Enforce file count, total size, compression ratio, and nesting depth.
- No network access during verification beyond the retrieval already done.
- No secrets from the bundle copied into the report.
- A verification result is never upgraded by a later manual check without a new report.

## Three-zone autonomy

- **Core / evidence zone** (no AI access, a human is accountable): qualified artifacts, evidence records, safety-critical code. Changes need an approved human change request.
- **Gray zone** (AI assists, human decides): the AI plans and drafts; a human approves every step.
- **Non-critical zone** (AI acts freely): documentation, examples, generated scaffolding, low-risk refactors, still subject to review.

## Copyright-safe standards references

Only identifiers, clause numbers, and applicability metadata are stored; normative text is never reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | LOW |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety- or security-critical: human approval plus an impact assessment |
| HIGH | Significant impact: review required |
| MEDIUM | Moderate impact: standard review |
| LOW | Minor impact: routine review |

Rules default to MEDIUM unless marked CRITICAL or HIGH in the rule map.

## Deviation management

Every deviation is filed with rule ID, justification, location, approver, and date. A CRITICAL-rule deviation also needs safety-lead approval and an impact assessment. Deviations are tracked artifacts, not comments.

## References

Project-local:
- `references/verification-rules.md`: the HB rule registry quoted by every report.
- `checklists/review.yaml`: gates that must hold before a verdict is sealed.
- `templates/verification-report.template.md`: report skeleton validated by `scripts/validate.py`.

No normative standard is mapped for this skill. Add identifiers, clause numbers, and applicability metadata only through an approved mapping, and never reproduce normative text.

