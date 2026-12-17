# Pin plan -- <board or unit id>

Artifact type: pin-ownership plan
Date: <ISO8601>
Author: <name or role>

## Resolution Envelope

```yaml
resolution:
  status: resolved | needs-disambiguation | unsupported | profile-gap
  profile_id: <profile id>
  registry_version: <int>
  physical_status: unverified
  checked_on: <date, only after an on-unit check>
  questions: []
```

## Identity Evidence

```yaml
identity_evidence:
  part: {value: <part>, source: <marking|silkscreen|descriptor|eeprom|doc>, confidence: <high|medium|low>}
  board_revision: {value: <rev>, source: <...>, confidence: <...>}
  module_suffix: {value: <suffix>, source: <...>, confidence: <...>}
  memory_population: {value: <map>, source: <...>, confidence: <...>}
```

## Pin Ownership

```yaml
pins:
  - pin: <pin>
    owner: <peripheral or signal owner>
    function: <function>
    alternates: [<...>]
    voltage_domain: <rail>
    electrical: {direction: <...>, drive_ma: <num>,
                 current_budget_ma: <num>, external_load_ma: <num>}
```

## Voltage Domains

```yaml
ports:
  - {port: <P0>, domain: <rail>, sum_limit_ma: <num>, allocated_ma: <num>}
regulators:
  - {rail: <rail>, source: <regulator>, rated_ma: <num>,
     allocated_ma: <num>, derated_limit_ma: <num>, margin_ma: <num>}
```

## Current Budget

- allocated_rail = sum(port allocated) + sum(device quiescent)
- margin = derated_limit - allocated_rail
- pass when margin >= 0 and every port is under its own limit

## Open Questions

- <question, owner, blocking or not>
