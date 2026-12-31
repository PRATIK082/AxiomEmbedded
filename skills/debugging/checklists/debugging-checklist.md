# Embedded Debugging Checklist

Use before delivery; every box needs an evidence reference or an explicit
not-applicable note.

## Intake and Scope

- [ ] Request routed to a request type and subgroup.
- [ ] Target, project, probe and tool versions discovered or requested.
- [ ] Authorized scope and safety constraints recorded.
- [ ] Missing inputs are listed rather than guessed.

## Evidence and Isolation

- [ ] Known-good baseline and image hashes recorded.
- [ ] Failure reproduced or absence justified.
- [ ] Bounded capture of fault/reset state, serial, trace or bus traffic.
- [ ] Hypotheses have discriminating observations.
- [ ] Physical layer, power, clock and probe faults checked.

## Fix, Update and Verification

- [ ] Minimal fix or controlled update with rollback path.
- [ ] Original reproduction rerun passes.
- [ ] Negative and regression tests pass.
- [ ] Size, timing, warnings and reset behavior checked.
- [ ] Prevention action recorded.

## Standards and Review

- [ ] Standards identifiers cited without normative text (IEEE 1044, Arm CoreSight).
- [ ] Debug record passes `scripts/validate.py`.
- [ ] Independent reviewer sign-off recorded.
- [ ] Evidence hashes match the run manifest and no secrets are exposed.
