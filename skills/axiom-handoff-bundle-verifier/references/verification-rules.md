# Verification Rule Registry

Every rejection names exactly one rule id. Reports quote the id, the observed
value, and the expected value so a receiver can reproduce the decision without
trusting the verifier's prose.

| Rule | Check | Rejects when | Evidence recorded |
|---|---|---|---|
| HB-001 | Resource limits | file count, total bytes, or nesting depth above the configured limit | measured value and limit |
| HB-002 | Manifest parse | manifest over the size limit, duplicate keys, or alias/node expansion above limits | parser version and limits |
| HB-003 | Signature | missing, malformed, or not verifiable with the trusted key | key id and result |
| HB-004 | Schema | unknown version, missing field, wrong type, or an undeclared unknown field | field path |
| HB-005 | Role authentication | manifest role differs from the identity established by the retrieval channel | both identities |
| HB-006 | Role allowlist | file role not allowed for the producer/consumer pair, or an unknown role | pair and role |
| HB-007 | Path safety | absolute, traversal, link or special file, reserved name, control character, overlong, or duplicate after normalization | raw and normalized path |
| HB-008 | Collision | case-insensitive or Unicode-normalization collision between entries | both paths |
| HB-009 | Digest form | not exactly 64 lowercase hex characters, algorithm downgrade, or negative size | field value |
| HB-010 | Extractor | traversal, link, special file, encrypted entry, or compression ratio above the limit | entry name |
| HB-011 | Copy digest | retrieved copy differs from the manifest, or size differs | path and both digests |
| HB-012 | Inventory | extra file, missing file, or a file listed twice | path |
| HB-013 | TOCTOU | device, inode, size, mtime, or ctime changed while hashing | before and after metadata |
| HB-014 | Seal | report without manifest digest, verifier identity, timestamp, or a binary verdict | missing field |

## Severity policy

- Every rule is a rejection. No warning lowers a verdict.
- A rule that could not be evaluated is recorded as `fail` with the reason,
  never omitted.
- An unknown rule id in a report is itself a defect: the report was produced by
  an unregistered verifier version.

## Rule ownership

- HB-001 to HB-010 are evaluated before or during extraction.
- HB-011 to HB-013 are evaluated while hashing the retrieved copy.
- HB-014 seals the result and is evaluated last.

A report that reaches HB-014 with any earlier failure still records the full
trail; the verdict is the AND of all rules.
