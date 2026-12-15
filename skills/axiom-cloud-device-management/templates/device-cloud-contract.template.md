# Device-cloud contract -- <product or fleet>

Artifact type: service contract
Date: <ISO8601>
Author: <name or role>

## Service Contract

| Service | Direction | Transport | Delivery guarantee | Ordering | Offline behavior | Size limit |
|---|---|---|---|---|---|---|
| Provisioning | device to cloud | <...> | <...> | <...> | <...> | <...> |
| Telemetry | device to cloud | <...> | at-least-once | per-device sequence | buffer, bounded ring | <bytes> |
| Desired/reported | both | <...> | <...> | version-based | converge on reconnect | <bytes> |
| Settings | both | <...> | <...> | version-based | last effective value | <bytes> |
| RPC | both | <...> | idempotency key | per method | policy per method | <bytes> |
| Remote logging | both | <...> | <...> | <...> | bounded ring | <bytes> |

## Identity and Provisioning

- Immutable hardware-rooted identity: <serial or public-key hash>
- Tenant resolution: derived from authenticated credential, never payload
- Factory secret storage: <secure element, TPM, OTP, protected flash>
- Bootstrap credential scope and lifetime: <...>
- Claim flow: <claim code, QR, pre-claim>
- Rotation, revocation, recovery: <...>
- Clock policy at first boot: <bounded skew or long-lived bootstrap>

## Telemetry

- Message fields: device id, schema version, monotonic sequence, device
  timestamp with clock-valid flag, payload
- Dedupe key: <device id plus sequence, or message id>
- Retention per data class: <...>
- Redaction before upload: <fields>
- Buffer bound and eviction policy: <...>
- Dropped counts reported: <metric>
- Backpressure response: <quota and wait hint>

## Desired and Reported State

```json
{
  "device_id": "<id>",
  "state_version": 0,
  "desired": {},
  "reported": {"applied_version": 0},
  "delta": {}
}
```

- Patch semantics: <JSON merge patch or JSON Patch>
- Freshness rule: state_version, not timestamps
- Reconciliation: on connect, after reconnect, periodically
- Desired TTL or owner: <...>

## Settings

| Key | Type, unit, range | Default | Layers | Sensitive |
|---|---|---|---|---|
| <key> | <type> | <value> | factory, product, fleet, group, device | <yes/no> |

- Validation on device and cloud: <...>
- Effective value and source reported: <...>
- Rollout waves and revert: <...>

## RPC Catalog

| Method | Direction | Idempotency | Timeout | Offline policy | Authorization | Audit |
|---|---|---|---|---|---|---|
| <name> | <...> | <key> | <s> | <fail fast or queue with TTL and depth> | <per device and method> | <who, what, when, result> |

## Remote Logging

- Remote level TTL and auto-revert: <...>
- Ring buffer size and upload triggers: <command, crash, threshold, window>
- Redaction: <before buffer and before upload>
- Quotas per device and fleet: <...>
- Crash dump build id to symbols pipeline: <...>

## Open Decisions

| Decision | Owner | Needed by | Status |
|---|---|---|---|
| <...> | <...> | <date> | open |
