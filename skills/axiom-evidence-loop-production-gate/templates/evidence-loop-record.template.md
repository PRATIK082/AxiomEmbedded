# Evidence loop record -- <loop id>

Artifact type: loop state
Date: <ISO8601>
Author: <name or role>

## Loop State

```yaml
loop_id: <LOOP-id>
goal: "<one observable outcome>"
non_goals: ["<...>"]
scope:
  targets: [<...>]
  firmware: {name: <...>, version: <...>, sha256: <...>}
  bench: <...>
current_phase: <plan|measure|decide|release>
next_todo: "<experiment id and action>"
open_questions: []
blocked_on: null
evidence_root: evidence/<LOOP-id>
counters: {next_experiment: 0, next_evidence: 0, gate_rounds_used: 0, gate_rounds_budget: 0}
resume_token:
  created_at: "<ISO8601>"
  state_sha256: "<hash with the token field omitted>"
  last_verified_step: 0
```

## Experiment Log

```json
{"id":"X-0001","ts":"<ISO8601>","hypothesis":"<...>","action":"<...>","command":"<...>","observation":"<raw data or evidence id>","verdict":"<supported|refuted|inconclusive|blocked|invalid>","evidence":["E-0001"],"next":"X-0002"}
```

Append-only: one JSON object per line, never edited, reordered, or deleted.

## Gate Record

```text
GATE G-<n> (loop <id>, experiment <id>)
Target: <board/device id, serial, location>
Power state: <off | standby | on; supply voltage and current limit>
Action: <one physical action>
Expected observable: <what will be seen if the hypothesis holds>
Evidence path: <exact path>
Acceptable replies:
  1. Measurement: <quantity, unit, instrument>
  2. Log: <path and lines>
  3. Photo: <path and what must be visible>
  4. BLOCKED: <reason and what is needed>
```

## Claim Audit

| Claim id | Claim | Class | Evidence refs | Basis | Owner | Expires |
|---|---|---|---|---|---|---|
| C-01 | <one testable statement> | <VERIFIED | OBSERVED | INFERRED | UNVERIFIED> | <E-ids> | <assumption or run> | <name> | <date> |

Counts per class: <VERIFIED n, OBSERVED n, INFERRED n, UNVERIFIED n>

## Release Decision

- Candidate identity: <artifacts, versions, configuration, hashes>
- Required claims: <list>
- Known limitations and owners: <...>
- Rollback path: <exercised or documented with risk>
- decision: <GO | NO-GO | CONDITIONAL>
- Conditions and owners: <...>
- Sign-off: <name, role, date>

## Evidence Index

| Evidence id | Path | Kind | Hash | Captured at |
|---|---|---|---|---|
| E-0001 | <path> | <measurement|log|photo> | <hash> | <ISO8601> |
