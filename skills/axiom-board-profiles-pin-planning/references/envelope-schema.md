# Resolution envelope and pin plan -- field notes

## Status semantics

| Status | Meaning | Next action |
|---|---|---|
| resolved | One exact profile matched | Proceed; physical status stays unverified |
| needs-disambiguation | Several profiles survive | Ask one question per difference; allocate nothing |
| unsupported | Part unknown, unsupported, or retired | Stop and escalate |
| profile-gap | Known family, no profile | Draft a profile with unknowns marked; request review |

## Identity tuple

Every member is mandatory: part, board_revision, module_suffix,
memory_population. Additional disambiguators extend the tuple; they never
replace a member. A missing member makes the identity incomplete, not
"probably fine".

## Budget formulas

- allocated_rail = sum(port allocated) + sum(device quiescent)
- margin = derated_limit - allocated_rail
- pass when margin >= 0 and every port is under its own limit
- Keep at least 20 percent headroom at maximum load; use efficiency at the
  actual load current, and keep the sleep budget separate.

## Ownership rules

- Every pin has exactly one owner; a shared bus belongs to the bus owner.
- Reserved pins (debug, boot and strapping, reset, watchdog, oscillator) are
  declared before allocation.
- A pin may not appear in two entries, even with different owners.
- 5 V tolerance applies only when the profile records it for that exact pin.
