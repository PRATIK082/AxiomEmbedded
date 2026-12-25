# Service contract -- required fields per service

Every service row in the contract names:

| Field | Question it answers |
|---|---|
| direction | Who initiates: device to cloud, cloud to device, or both |
| transport | Broker topic, HTTP endpoint, or stream |
| delivery guarantee | At-most-once, at-least-once; exactly-once only with a dedupe key |
| ordering | Per-device sequence, version, or none |
| offline behavior | Buffer, drop, queue with TTL, or fail fast |
| size limit | Maximum payload or document size |

## Invariants

- Identity comes from the credential, never from the payload.
- At-least-once plus dedupe beats a promise of exactly-once.
- `reported` is device-owned; the cloud never fabricates it.
- Version decides state freshness; timestamps are advisory.
- Offline is a normal state; each service defines its behavior.
- A command is queued only when its offline policy is explicit.
- Unknown fields are rejected or preserved, never silently dropped.
- Every setting has a default, a range, and a validation message.
- Logs are data with retention and redaction, not a debugging afterthought.

## Recovery

A device recovers its credential without a factory reset in the normal case:
rotation keeps an overlap window, revocation is immediate server-side, and
reconnect after expiry is an explicit flow.
