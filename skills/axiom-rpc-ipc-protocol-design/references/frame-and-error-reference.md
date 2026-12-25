# Frame and Error Reference

## Frame field constraints

- One endianness on the wire, stated once.
- Fixed header, then an optional TLV payload. Every field is fixed width.
- `magic` is constant and validated first; it catches endianness mistakes.
- `header_len` lets the header grow; a parser accepts a header it knows and
  skips extensions it does not.
- `payload_len` is validated against the maximum and against the received bytes
  before any allocation.
- Reserved bits are zero on send and ignored on receive.
- `sequence` is per sender and monotonic; a gap is a diagnostic, not an error by
  itself.
- `correlation` is echoed from request to response; a response never carries
  both a result and an error.

## Version negotiation

- Each side advertises a minimum and maximum supported version.
- Both use the highest common major and the lower minor.
- Within a major version: never remove a field, never change a meaning, never
  reuse an opcode, append optional TLVs only.
- Unknown opcode: error reply for a request, counted drop for a notification.
- Re-check the version on reconnect, not only at first connect.

## Error space

| Range | Layer | Meaning |
|---|---|---|
| 0x0000 | success | ok |
| 0x1000 | transport | link, framing, checksum, truncation |
| 0x2000 | protocol | version, opcode, routing, malformation |
| 0x3000 | application | arguments, state, busy, permission |
| 0x4000 | security | authentication, authorization, replay |

Classes: RETRYABLE, TRANSIENT, PERMANENT, THROTTLED, UNKNOWN.

Rules:
- Every code has one meaning and one owner.
- Mapping tables exist at each boundary: wire to host errno and back, wire to
  log severity.
- No code parses an error string; codes are the contract.
- A retry is allowed only for a retryable class on an idempotent or
  deduplicated operation.

## Conformance vector classes

- Valid: every message type, a normal payload.
- Boundary: maximum frame size, empty payload, maximum sequence, reserved bits
  zero.
- Malformed: truncated header, wrong magic, oversized length, bad header or
  payload checksum.
- Version mismatch: newer minor, unknown major, reserved bits set.

Each vector records the input bytes, the expected parse result, and the expected
error code. The suite runs under a memory checker.
