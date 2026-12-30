# Lab Safety and Evidence Handling

This skill is original AxiomEmbedded content. Hardware work creates electrical,
thermal, RF and data-handling hazards. The assessment plan and safety approval
must be complete before any bench action.

## Bench Safety Rules

- Use an ESD-safe workstation, grounded mat and wrist strap.
- Power targets from a current-limited supply with voltage and current
  monitoring and an accessible emergency stop.
- Verify probe and adapter voltage levels before connection; never hot-plug
  powered sensor or memory buses.
- Rework, chip-off and destructive actions require written authorization, a
  spare target and an approved tool and data handling plan.
- Glitch fixtures stay inside approved voltage and clock envelopes with abort
  criteria and a safety approver present.
- RF transmission occurs only inside an interlocked shielded enclosure with
  permitted bands and power levels recorded.
- Laser or ionizing or unusual equipment is outside scope unless separately
  approved and covered by the site safety plan.

## Stop Conditions

Stop and escalate when the supply exceeds limits, thermal limits are reached,
the fixture behaves unexpectedly, the protected target becomes unrecoverable
without authorization, or evidence may include real credentials or personal
data.

## Evidence Integrity

- Assign evidence IDs and store artifacts in access-controlled storage.
- Record SHA-256 hashes for firmware images, dumps, traces and logs.
- Keep an acquisition log with timestamps, operator, tool versions and target
  state.
- Redact secrets, credentials and key material from reports; retain raw data
  only under the approved retention policy.
- Verify that cleanup restores or safely retires the bench target and that
  test keys or credentials are destroyed.

## Legal and Responsible Boundaries

Work only on targets listed in the authorization. Do not test field, public,
third-party or production devices. Do not publish weaponized material or
copied standards text. Results are readiness evidence for the owner and do not
constitute certification or compliance approval.
