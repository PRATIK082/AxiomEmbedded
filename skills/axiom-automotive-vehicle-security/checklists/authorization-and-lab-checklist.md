# Authorization and Lab Checklist (Automotive Vehicle Security)

Complete before the first stimulus. Keep the signed record with the plan.

## Authorization

- [ ] Owner and signer named; authorization document linked.
- [ ] Target vehicles, ECUs, bench rigs, components and firmware versions listed.
- [ ] Rules of engagement state permitted and prohibited actions.
- [ ] Dates, time window and named stop contact recorded.
- [ ] Destructive work has separate written approval and a spare target.
- [ ] Evidence handling, privacy, disclosure and redaction rules agreed.

## Scope and safety

- [ ] All work is on a bench, isolated rig or shielded enclosure.
- [ ] No live vehicle, public road, third-party property or unlicensed RF.
- [ ] Wheels raised, drive loads clamped or shafts isolated where relevant.
- [ ] High-voltage EV equipment isolated under the site safety plan.
- [ ] Emergency stop or current-limited supply available for every rig.
- [ ] Recovery firmware, known-good spare and rollback steps available.

## Bench readiness

- [ ] Adapter, firmware, software and tool versions recorded.
- [ ] Bus termination, voltage levels and ground isolated and verified.
- [ ] RF tests scheduled inside a shielded enclosure with a monitor.
- [ ] GNSS tests use a simulator in a shield with no external radiation.
- [ ] EV charging tests use a simulator isolated from the grid and vehicle.
- [ ] HSM and secure boot fixtures follow vendor key ceremony and lock rules.
- [ ] Baseline capture and evidence hashes created before active testing.

## Stop and cleanup

- [ ] Stop conditions known: smoke, heat, unexpected actuation, bus fault,
  interference outside shield or safety-critical symptom.
- [ ] Incident escalation path posted in the lab.
- [ ] Temporary secrets, keys and dumps schedule destroyed after reporting.
- [ ] Final cleanup verification recorded in the run manifest.
