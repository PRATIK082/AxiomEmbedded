# Claim classes and release evidence

## Classes

| Class | Meaning | Release evidence |
|---|---|---|
| VERIFIED | Reproduced from raw evidence by an independent run or audit | Yes |
| OBSERVED | One raw observation, not reproduced | Only with review sign-off |
| INFERRED | Follows from evidence plus a stated assumption | No, unless approved |
| UNVERIFIED | No evidence record linked | No |

## Audit procedure

1. Extract claim sentences (assertive verbs: is, meets, passes, supports,
   guarantees, never).
2. Normalize each claim to one testable statement; split compounds.
3. Match each claim to ledger rows and evidence IDs.
4. Re-open the raw evidence for every VERIFIED claim and check it supports
   the exact claim, not a nearby one.
5. Flag expired evidence (firmware or configuration changed), class too high,
   unstated assumption, missing path, or evidence from another run.
6. Emit the report with counts per class and a blocking list.

An audit script is read-only over the evidence root, deterministic, exits
non-zero if a required claim is below VERIFIED, and prints the evidence path
checked for each claim.

## Release rule

NO-GO while any required claim is UNVERIFIED or INFERRED without an approved
assumption. The gate decision exists and matches claim classes; a human signs
it, the loop never self-approves.
