---
name: axiom-ota-fleet-management
title: OTA Fleet Management
description: >
  Runs a general over-the-air update lifecycle for device fleets outside the
  automotive stack: a signed manifest and component model, bootloader and
  slot strategy, image signing and key hierarchy, staged rollout waves with
  halt criteria, fleet reconciliation of desired versus reported versions,
  and a tested rollback path. Use when planning an OTA system, shipping a
  release to a fleet, or recovering devices from a bad update. Near-miss
  triggers: "bricked after update", "how do we roll this out", "only some
  devices updated", "can we roll back", "the update keeps retrying".
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu, soc]
axiom:
  dotted_name: axiom.platform.ota_fleet_management
  domain: all
  subdomain: all
  category: deployment
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/rollout-plan.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [architecture, design, implementation, verify, release]
  standards: []
  artifact_types: [update manifest, release notes, rollout plan, reconciliation report, rollback plan, fleet audit]
  mcp_tools: []
  risk_level: high
  review_required: true
  safety_critical: false
  inputs: [product and component inventory, bootloader capabilities, fleet inventory, signing policy, connectivity profile, health signals]
  outputs: [signed manifest, rollout wave plan, halt criteria, reconciliation report, rollback plan, fleet audit record]
  required_tools: []
  optional_tools: []
---
# OTA Fleet Management

## Purpose

Ship firmware and software updates to a fleet of connected devices without bricking them, without losing track of which device runs what, and without turning a bad release into a fleet-wide outage.

This is the general, non-automotive lifecycle: robots, sensors, gateways, industrial controllers, edge computers. It covers the manifest and component model, the bootloader and slot decision, image signing and key hierarchy, staged rollout waves with halt criteria, fleet reconciliation, and rollback.

Out of scope: a specific automotive update standard, the cloud vendor's transport, and the device application logic that a component contains.

## When to Use

- Designing or reviewing an OTA system for a connected product.
- Preparing a release that will reach more than a lab or a single device.
- A rollout is stuck, partially applied, or producing failures.
- Devices must be recovered after a bad update.
- Near-miss triggers: "bricked after update", "how do we roll this out", "only some devices updated", "can we roll back", "the update keeps retrying", "how do we know what is deployed".

## When Not to Use

- A one-off flash of a lab device with a programmer; use the bench bring-up procedure instead.
- As a replacement for a product security review of the update channel.
- When there is no fleet management backend and none is planned: this skill then produces requirements, not an operating procedure.

## Required Inputs

- Product and component inventory: every independently versioned component, its dependencies, and its install order.
- Bootloader capabilities: slots, verification, rollback, recovery mode, anti-rollback counter, power-loss behavior.
- Fleet inventory: device IDs, hardware revisions, current versions, connectivity classes, regions, decommissioned devices.
- Signing policy: key hierarchy, who may sign, key lifetime, revocation.
- Connectivity profile: bandwidth, cost, duty cycle, offline windows.
- Health signals available after update: boot success, watchdog resets, crash reports, heartbeat, functional self-test.

## Optional Inputs

- Historical rollout data from earlier releases.
- Bandwidth and storage budgets per device.
- Regulatory or contractual constraints on update timing and notification.
- Support ticket and RMA history for failure-rate baselines.
- Delta-update tooling.

## Prerequisites

- A build pipeline that produces reproducible artifacts and hashes.
- A signing service or HSM; private keys never on build agents.
- A fleet database with per-device state and history.
- A device-side updater that can verify, stage, and commit an image.
- A lab fleet that can be failed on purpose.

## Execution Workflow

1. Normalize the request: which product, which fleet, which components, which constraints.
2. Inventory the components and their dependencies; draw the install order graph and reject cycles.
3. Review the bootloader against the requirements matrix; choose the slot strategy.
4. Define the manifest schema and the compatibility filters evaluated on the device before download.
5. Define the signing chain and the anti-rollback policy.
6. Define device-side preconditions: battery, storage, connectivity, idle, user consent, thermal limits.
7. Define the health signals and the halt criteria for each wave.
8. Plan the waves: lab, canary, small percent, large percent, full.
9. Write the reconciliation policy: desired version per group, reported version per device, retry and quarantine rules.
10. Write the rollback plan and rehearse it, including a power cut during rollback.
11. Produce the release manifest, sign it, and verify it on a clean machine.
12. Simulate the rollout: wave math, expected device counts, failure thresholds, support load.
13. Execute wave by wave; pause on any halt criterion; record the decision.
14. Reconcile after each wave; classify stuck devices; do not proceed while a wave is unexplained.
15. Close the release: archive manifests, audit records, and the final fleet state.

## Tool Invocations

No MCP tool is required: the manifest, wave plan, and reconciliation reports are produced and checked locally, and signing is a controlled external step.

- Validate a rollout plan with `python scripts/validate.py <plan.md>`; with no argument the bundled template is checked.
- Sign only the canonical manifest bytes through the signing service; record the key id and audit entry in the release record.
- Use `references/wave-and-halt-playbook.md` for wave math and halt thresholds and `checklists/review.yaml` as the release gate.
- Reconciliation reads the fleet database as reported state. A future MCP binding may query it read-only, but it must never advance a wave or sign a manifest.

## Manifest and Component Model

```yaml
manifest_version: 2
release_id: REL-2026-03-1
product: sensor-node
compatibility:
  hardware: [rev-c, rev-d]
  bootloader_min: 3.2.0
  from_versions: ["2.0.0 - 2.3.9"]
  to_version: 3.0.0
components:
  - name: bootloader
    version: 3.2.1
    artifact: bootloader-3.2.1.bin
    sha256: "<64 lowercase hex>"
    size: 131072
    slot: boot
    install_order: 0
    reboot: required
  - name: app
    version: 3.0.0
    artifact: app-3.0.0.bin
    sha256: "<64 lowercase hex>"
    dependencies: [{bootloader: ">=3.2.0"}]
    install_order: 10
    reboot: deferred
anti_rollback:
  security_version: 7
expires: "2026-06-30T00:00:00Z"
signature:
  algorithm: ed25519
  key_id: prod-signing-2026
  value: "<base64>"
```

- One component is one independently versioned, installable unit.
- Components declare dependencies and an install order; the device rejects a manifest whose graph is cyclic or unsatisfied.
- The manifest is serialized canonically and the signature covers the exact bytes, not a parsed structure. Re-serialization is a verification bug.
- Each artifact has a size and a lowercase sha256; the whole manifest has a release hash used as the release identity.
- Compatibility constraints are hard filters evaluated on the device before download. A device that does not match does not download, and reports why.
- The manifest expires. An expired manifest is rejected even if signed.
- Every component's `reboot` policy is explicit: required, deferred, or none.

## Bootloader and Slot Strategy

| Requirement | Recommended |
|---|---|
| Survive power loss during update | A/B slots with rollback |
| Small flash, rare updates | Single slot plus an immutable recovery loader |
| Never leave the field un-bootable | Recovery slot and a serial or USB recovery path |
| Fast, low-bandwidth updates | Delta updates only after the full-image path is proven |
| Prevent downgrade attacks | Monotonic security counter in OTP or secure storage |

- The bootloader verifies the next image before jumping to it.
- A boot-attempt counter falls back to the previous slot after N failures.
- The recovery slot is never written by OTA.
- The updater never writes the running slot.
- Power-cut behavior at every erase and write boundary is specified: which state the device boots in, and how it recovers.
- The bootloader's own update is the most dangerous operation: require a stable power source, a recovery path, and a separately tested procedure.

## Signed Images and Key Hierarchy

- Root of trust lives in immutable boot ROM or OTP (public key hash).
- An offline root key authorizes online signing subkeys with short lifetimes; per-product keys are separated.
- Revocation is distributed with a higher security version; the device refuses images signed by a revoked key.
- The device verifies the chain: bootloader -> manifest signature -> artifact hashes -> version and anti-rollback policy.
- Sign the manifest, not only the artifacts. The artifact hashes inside are what binds the bytes.
- Private keys never reach devices or fleet-wide build agents. Use an HSM or signing service with per-release audit.
- Reproducible builds so a hash can be rebuilt from source; record the toolchain and build environment.
- Key rotation is rehearsed before it is needed, including a device that has an old root hash.

## Rollout Waves

- Wave 0: lab fleet, every failure mode observable, no production devices.
- Wave 1: canary, about 1%, diverse hardware revisions.
- Wave 2: 5-10%, after a full observation window.
- Wave 3: 50%.
- Wave 4: 100%, excluding decommissioned devices explicitly.
- Cohorts are defined by hardware revision, region, connectivity class, and build date. Do not mix cohorts inside a wave without recording it.
- Halt criteria, defined per wave before it starts: boot failure rate, rollback rate, crash rate, connectivity loss, support ticket rate, devices unreachable after the update window beyond a threshold.
- A wave pauses automatically when a criterion trips; a human resumes. A wave is a gate, not a timer.
- Metrics windows cover a full duty cycle: sleep, wake, power cycle, worst-case network.
- Bandwidth is staggered to protect infrastructure and respect device data costs.
- Device preconditions are enforced on the device, not only requested by the backend.

## Fleet Reconciliation

- Desired state per group: target version and configuration.
- Reported state per device: current version per component, active slot, last error, attempts, last seen, health.
- The reconciler computes the delta and is idempotent: running it twice changes nothing.
- Retry with backoff and a bounded attempt count; then quarantine.
- Stuck-device classes: offline, storage full, download failure, verification failure, install failure, boot failure, user deferral.
- "Campaign sent" is not "updated". Convergence is the metric.
- Decommissioned and retired devices are excluded explicitly, not by filter accidents.
- Per-device history is retained for audit: every attempt, result, and error code.

## Rollback

- Keep N-1 in the inactive slot until the new release is proven, and N-2 when a data migration needs it.
- Rollback triggers: boot failure counter, health-check failure, watchdog resets, or a manual decision.
- Rollback verifies signatures exactly as an update does. Design the anti-rollback interaction explicitly: a signed rollback authorization, or an unchanged security version for a patch rollback.
- Data and schema compatibility: the update must not migrate data irreversibly before a commit point. Use a two-phase migration so the old version can still read the data during the observation window.
- Rollback is not a fix: pin the fleet, file the defect, and schedule a forward fix. Record the trade when rollback loses user data.
- Rehearse rollback in the lab, including a power cut during rollback.

## Decision Rules

- Never OTA a device that cannot recover from a power loss at any point.
- Never start a rollout without halt criteria and a named owner.
- Never sign a manifest that includes an unverified artifact.
- Prefer a forward fix when rollback loses user data; state the trade.
- A/B only if the flash budget allows; otherwise a recovery loader is mandatory.
- The security version increments for security fixes; rolling one back needs explicit approval.
- Delta updates come after the full-image path is proven.
- If two waves cannot be explained, stop the rollout.
- If reconciliation shows more than the planned stuck-device rate, treat it as a halt condition, not noise.

## Checklists

Release preparation: component graph acyclic and install order defined; manifest schema valid and signature verified on a clean machine; compatibility filters tested against every supported variant; anti-rollback decision recorded; rollback plan written and rehearsed; halt criteria and owners assigned.

Device-side: preconditions enforced (power, storage, connectivity, idle); verification before staging and staging before commit; boot-attempt counter and fallback configured; reported state includes slot, version, error, attempts.

Rollout: wave sizes and cohorts recorded; metrics dashboards live before the wave starts; support briefed with the device-side error codes; pause and resume procedure tested; reconciliation report reviewed between waves.

Closure: fleet state archived; stuck and quarantined devices listed with owners; release notes and known issues published.

## Deliverables

- Signed `manifest.yaml` and release notes.
- `rollout-plan.md`: waves, cohorts, halt criteria, owners.
- `reconciliation-report.md`: desired versus reported, stuck classes.
- `rollback-plan.md` with rehearsal evidence.
- Fleet audit record: per-device attempts and final state.
- Key-use record for the release signature.

## Acceptance Criteria

- Every fleet device has a reported version or an explicit exception.
- No wave advanced while a halt criterion was tripped or unexplained.
- Rollback was rehearsed and its data-compatibility limits are documented.
- Manifest signature verifies from a clean machine with the published key.
- Stuck-device rate is within the plan or the rollout is stopped.
- The final fleet state matches the intended target groups.

## Validation Procedure

1. Lint the manifest against the schema and the component graph.
2. Verify the signature in a clean environment with the public key from the trusted channel.
3. Test compatibility filters against a matrix of hardware and versions.
4. Run the power-cut matrix on the lab fleet: cut at every write boundary.
5. Simulate wave math and halt thresholds offline.
6. Rehearse rollback, including the power cut and the data downgrade case.
7. Audit per-device history for the first canary wave.

## Common Failure Modes

- Manifest re-serialized before verification: signature mismatch or, worse, a bypass. Verify the exact bytes.
- Uppercase or truncated hash accepted by a case-insensitive compare: reject anything but 64 lowercase hex.
- Component dependency ignored: the app installs before its bootloader. The device must reject it.
- Wave advanced on a timer: failures appear later. Use halt criteria and a full duty-cycle window.
- Rollback impossible because the slot was overwritten: keep N-1 until proven.
- Anti-rollback blocks the emergency rollback: design the signed authorization before the incident.
- Data migrated irreversibly: the old version crashes on new data. Two-phase migration.
- Reconciliation counts "sent" as "done": convergence is per-device reported state.
- Delta update on an unproven base: corruption is silent. Prove the full path first.
- Key on a build agent: one compromise signs for the whole fleet.

## Guardrails

- Never disable verification to make a rollout pass.
- Never ship private keys to devices, agents, or logs.
- Power-loss safety is a hard gate for any device that cannot be recovered in the field.
- Security-version changes require explicit approval and an audit record.
- A halted wave stays halted until the owner records the reason and decision.
- Report failures per device, never as an aggregate that hides outliers.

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
- `references/wave-and-halt-playbook.md`: wave ladder, halt criteria, stuck classes, rollback triggers.
- `checklists/review.yaml`: release, wave, reconciliation, rollback, and closure gates.
- `templates/rollout-plan.template.md`: plan skeleton validated by `scripts/validate.py`.

No normative standard is mapped for this skill. Add identifiers, clause numbers, and applicability metadata only through an approved mapping, and never reproduce normative text.
