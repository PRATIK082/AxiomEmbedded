# Fidelity Classification Guide

A claim is classified before it runs, from what the model actually
represents. The class bounds what the result may be used for.

## Classes

| Class | Meaning | Evidence required | Allowed claim |
|---|---|---|---|
| SUPPORTED | Model implements the mechanism and the assertion exercises it | Model source or documentation plus a test that asserts the outcome | Strong pass for that behavior |
| APPROXIMATE | Model implements the mechanism with known idealizations | The idealization written down, ideally with a hardware cross-check | Pass with the limitation stated; never a hardware claim |
| MISSING | No model for the mechanism | Confirmation that the platform description lacks it | None; route to hardware |
| UNVERIFIED | A model exists but its fidelity is not established | Note that it exists and what would establish fidelity | Provisional only; treated as not proven |

## Rules

- A passing test never upgrades a class. Only new evidence does.
- Test coverage (checks that ran and passed) is reported separately from model
  coverage (mechanisms the model represents).
- A requirement that depends on an unmodeled mechanism stays uncovered even
  when every test passes.
- APPROXIMATE is the normal class for timing, analog, and RF-adjacent behavior;
  state the idealization in the same sentence as the result.
- MISSING blocks the claim in the emulator; do not run it there and call the
  result a pass.

## Evidence sources

- Platform description revision and the peripherals it declares.
- Simulator documentation for the installed version.
- Register traces or logic-analyzer captures from hardware.
- Console logs and execution traces from the emulator.

## Promotion

A claim moves up only with new evidence: a hardware cross-check for
APPROXIMATE, a new model revision for MISSING, a documented fidelity study for
UNVERIFIED. Record the evidence and the date in the matrix.
