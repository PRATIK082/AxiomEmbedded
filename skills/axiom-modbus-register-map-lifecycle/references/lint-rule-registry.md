# Register Map Lint Rule Registry

Lint runs on the machine-readable sheet and blocks a release on any ERROR.
Every WARN is dispositioned in writing: accepted with a reason and an owner, or
fixed. A rule id is quoted in the lint report so a finding survives review.

| Rule id | Rule | Severity | Condition | Remediation |
|---|---|---|---|---|
| MB-01 | duplicate_address | ERROR | same table and address declared twice | merge or renumber |
| MB-02 | overlap | ERROR | multi-word span intersects another span | move the block or shrink words |
| MB-03 | range_overflow | ERROR | address + words - 1 exceeds 65535 | relocate inside the table |
| MB-04 | table_type | ERROR | item type is not valid for the table | move to the correct table |
| MB-05 | function_mismatch | ERROR | access is not reachable by the table's function codes | fix access or table |
| MB-06 | unaligned_32bit | WARN | 32-bit item starts at an odd address | align to an even address |
| MB-07 | bitfield_overlap | ERROR | two bitfields claim the same bit | reassign one bit |
| MB-08 | bitfield_range | ERROR | bit index outside 0 to 15 | split into another register |
| MB-09 | missing_unit | WARN | physical quantity without unit or scale | add unit and scale |
| MB-10 | scale_zero | ERROR | scale is zero | use a non-zero scale |
| MB-11 | writable_no_range | ERROR | writable item without min, max, or default | declare the full range |
| MB-12 | writable_no_safe_state | ERROR | actuator output without a safe state | define safe state and timeout |
| MB-13 | enum_incomplete | WARN | enum misses values the firmware can emit | complete the enum or mark partial |
| MB-14 | duplicate_name | ERROR | two items share a name | rename one item |
| MB-15 | reserved_collision | ERROR | item inside a reserved range | move it or release the reservation |
| MB-16 | unmarked_gap | WARN | gap over the threshold without a reserved entry | reserve with intent and owner |
| MB-17 | missing_version_register | ERROR | released map without a readable version | allocate one |
| MB-18 | deprecated_in_use | WARN | deprecated item still in the master poll list | migrate the master |

## Severity policy

- ERROR blocks the release. There is no override by editing the sheet; fix the
  map or file an approved deviation naming the rule.
- WARN needs a disposition line in the lint report: reason, owner, and expiry
  when it is temporary.
- A rule that cannot be evaluated because a field is empty is an ERROR, not a
  silent pass.

## Allocation discipline

- One block per subsystem, aligned to 16 or 32 registers, with reserved gaps.
- A 32-bit value starts at an even address and its word order is declared.
- A register has one meaning for the life of the map; mode-dependent reuse is
  replaced by a mode register plus dedicated fields.
- Command registers pair a command with an argument, an echo or sequence
  counter, and a key where an accidental write is dangerous.
- Every writable actuator has a safe state, a transition, a timeout, and a
  watchdog entry before it becomes writable.

## Versioning

- Major: address, meaning, type, scale, unit, or enum change.
- Minor: addition an old master can ignore.
- Patch: documentation only.
- Deprecation keeps behavior for at least one major cycle.
