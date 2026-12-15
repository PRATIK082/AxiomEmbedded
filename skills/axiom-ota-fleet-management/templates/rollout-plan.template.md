# OTA Rollout Plan

- product: sensor-node
- prepared_by: release-engineering
- date: 2026-03-02

## Release

- release_id: REL-2026-03-1
- manifest_sha256: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
- signing_key_id: prod-signing-2026
- expires: 2026-06-30T00:00:00Z
- components: bootloader 3.2.1, app 3.0.0
- compatibility: hardware rev-c and rev-d, bootloader >= 3.2.0

## Waves

| wave | audience | size_percent | observation_window_h | halt_owner |
|---|---|---|---|---|
| 0 | lab fleet | 0 | 24 | release-lead |
| 1 | canary, all hardware revisions | 1 | 48 | release-lead |
| 2 | early adopters | 5 | 72 | release-lead |
| 3 | half of the fleet | 50 | 72 | release-lead |
| 4 | full fleet, decommissioned excluded | 100 | 168 | release-lead |

- Cohorts are defined by hardware revision, region, connectivity class, and build date.
- Device preconditions (power, storage, connectivity, idle, thermal) are enforced on the device.

## Halt Criteria

- boot_failure_rate: threshold 2 percent, owner release-lead
- rollback_rate: threshold 1 percent, owner release-lead
- crash_rate: threshold 0.5 percent, owner firmware-lead
- unreachable_after_window: threshold 3 percent, owner fleet-ops
- support_ticket_rate: threshold 2x baseline, owner support-lead

A tripped criterion pauses the wave automatically; a human resumes it with a recorded decision.

## Reconciliation

- desired_state: target version and configuration per device group
- reported_state: per-device component versions, active slot, last error, attempts, last seen
- stuck_classes: offline, storage full, download failure, verification failure, install failure, boot failure, user deferral
- retry_policy: exponential backoff, maximum 5 attempts, then quarantine with an owner

- "Campaign sent" is not "updated"; convergence is per-device reported state.

## Rollback

- trigger: boot-failure counter, health-check failure, watchdog resets, or a manual decision
- rehearsal: lab fleet, including a power cut during rollback, evidence in rollback-rehearsal.md
- data_compatibility: two-phase migration; the old version still reads data during the observation window
- anti_rollback: signed rollback authorization prepared before the incident; security_version unchanged for a patch rollback
- rollback keeps N-1 in the inactive slot until the release is proven

## Closure

- fleet_state_archived: yes, snapshot and per-device history stored
- known_issues: published with release notes and owner per item
- quarantined_devices: listed with owner and next action
