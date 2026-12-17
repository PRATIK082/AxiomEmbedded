# Handoff Verification Report

- verifier: axiom-handoff-bundle-verifier 1.0.0
- verifier_identity: verifier-run-0001
- bundle: HO-2026-0214-03
- allowlist_version: 3
- trusted_key_id: handoff-key-2
- started_at: 2026-02-14T11:05:00Z

Verdict: REJECT

## Context

- bundle_path: staging/handoff-0214-03/bundle.tar
- manifest_path: staging/handoff-0214-03/manifest.yaml
- extraction_root: sandbox/run-0001
- limits: max_files 500, max_total_bytes 2147483648, max_depth 8
- verifier_install: pinned package handoff-verifier 1.0.0

## Manifest

- manifest_version: 1
- signature: verified with trusted key handoff-key-2 from an independent channel
- producer_role: firmware-builder
- consumer_role: release-reviewer
- manifest_sha256: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## File Results

| path | role | size | sha256 | result |
|---|---|---|---|---|
| artifacts/app.elf | firmware | 1048576 | 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef | accept |
| docs/test-report.md | evidence | 4096 | 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef | accept |
| artifacts/app.elf.debug | debug | 8192 | 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef | reject: HB-012 extra file |

## Rule Trail

- HB-001 resource limits: pass
- HB-002 manifest parse: pass
- HB-003 signature: pass
- HB-004 schema: pass
- HB-005 role authentication: pass
- HB-006 role allowlist: pass
- HB-007 path safety: pass
- HB-008 collision: pass
- HB-009 digest form: pass
- HB-010 extractor: pass
- HB-011 copy digest: pass
- HB-012 inventory: fail
- HB-013 toctou: pass
- HB-014 seal: pass

## Retrieval Record

- method: https-download
- source_record: retrieval-log-8891
- retrieved_at: 2026-02-14T11:02:00Z
- local_copy: staging/handoff-0214-03

Next action: re-retrieve without the unlisted debug artifact, then verify
again. A rejected bundle is never partially accepted.
