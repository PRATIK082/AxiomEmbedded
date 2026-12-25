# Build package -- <assembly id>

Artifact type: bill of materials and fit-test evidence
Date: <ISO8601>
Author: <name or role>

## BOM Lines

```yaml
lines:
  - line_id: <stable id>
    refdes: [<...>]
    qty: <int>
    description: <value and function>
    manufacturer: <maker or blank with a gap>
    mpn: <exact part number or blank with a gap>
    distributor_pn: <orderable number>
    snapshot: {date: <ISO date>, unit_price: <num>, moq: <int>, lead_time_weeks: <int>}
    package: <footprint>
    tolerance: <where it matters>
    rating: {voltage_v: <num>, current_ma: <num>, temp_c: [<min>, <max>]}
    lifecycle: <active|NRND|EOL|unknown>
    alternates: [<proven equivalent>]
    verification: {datasheet_checked: <bool>, stock_checked: <bool>,
                   footprint_checked: <bool>, date: <ISO date>, by: <name>}
    gaps: [<explicit unverified item>]
```

## Gap Register

| Line | Gap | Risk | Approver | Accepted on |
|---|---|---|---|---|
| <line_id> | <missing verification> | <impact> | <name> | <date> |

## Mechanical Envelope

| Element | Value with tolerance | Source |
|---|---|---|
| PCB outline | <mm> | <fabrication drawing> |
| Tallest component, top | <mm> | <datasheet or measured> |
| Tallest component, bottom | <mm> | <...> |
| Cavity | <mm> | <derived> |
| Antenna keepout | <mm> | <profile> |
| Wall thickness | <mm> | <process minimum> |

Worst-case stack per interface:

```text
gap = cavity - PCB_max - connector_max - print_max
```

## Cutouts and Standoffs

| Feature | Measured part | Clearance | Justification |
|---|---|---|---|
| <connector> | <body, latch, overmold> | <mm per side> | <printer capability> |
| <standoff> | <screw, insert> | <boss outer diameter> | <wall rule> |

## Enclosure Model

- Parametric source: <path>
- Parameter block: <keys and values>
- Parameter hash: <hash>
- Exported file and hash: <path, hash>
- Print orientation, supports, bridging: <...>
- Material, infill, layer height, perimeters: <...>

## Fit-Test Evidence

- Date, operator, printer, material, settings, model hash: <...>
- Measured critical dimensions and instrument: <...>
- Connector results (insert, remove, force felt): <...>
- PCB seating, screw engagement, torque, lid closure, cable routing: <...>
- Pass or fail per requirement with margin and photo references: <...>

## Verdict

- verdict: <open|pass|fail>
- Open items: <...>
