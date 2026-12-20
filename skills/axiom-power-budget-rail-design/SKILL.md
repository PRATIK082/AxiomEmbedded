---
name: axiom-power-budget-rail-design
title: Battery Power Budget and Rail Topology Design
description: >
  Builds a battery-runtime power budget measured at the battery, chooses a
  cell chemistry from the actual load shape, selects regulator topology
  (LDO, buck, boost, power mux), and verifies headroom at peak current,
  thermal dissipation, inrush, and fault behavior before bench closure. Use
  when sizing a battery, claiming runtime, designing or reviewing a power
  tree, chasing brownout or sleep-current problems, adding a load to an
  existing rail, or choosing between regulator topologies. Not for charger
  driver code, BMS design, or mains-supply certification.
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [generic-embedded]
platforms: [mcu, mpu]
axiom:
  dotted_name: axiom.generic-embedded.power.budget.rail.design
  domain: generic-embedded
  subdomain: generic-embedded
  category: design
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: [axiom-hw-interface-control, axiom-hardware-aware-checks, axiom-board-profiles-pin-planning, axiom-bms-design]
  checklists: [checklists/review.yaml]
  templates: [templates/bench-closure-report.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, design, implement, verify]
  standards: []
  artifact_types: [power budget, rail topology decision, thermal and inrush analysis, bench closure report]
  mcp_tools: []
  risk_level: high
  review_required: true
  safety_critical: false
  inputs: [load inventory, battery candidates, operating states and duty cycles, regulator candidates]
  outputs: [battery-referenced power budget, rail topology, headroom analysis, bench closure checklist]
  required_tools: []
  optional_tools: []
---
# Battery Power Budget and Rail Topology Design

## Purpose

A runtime claim is only honest when the budget is referred back to the
battery, every regulator's losses and quiescent current are included, and
the worst-case peak is checked against the battery's sag at end of
discharge. This skill produces that budget, justifies chemistry and
topology from the load shape, and closes the design with bench measurements
instead of datasheet optimism.

## When to Use

- Sizing a battery or justifying a runtime target, including chemistry
  comparison and the choice between LDO, buck, boost, buck-boost, and
  power mux.
- Reviewing a power tree before adding a peripheral or a motor.
- Investigating brownout at transmit or motor start, or sleep current far
  above the quiescent sum.

Near-miss triggers:
- Pin ownership and per-pin current: use board profile resolution and pin planning instead.
- Charger or fuel-gauge driver code: firmware lifecycle work; this skill owns the budget and topology.
- Pack-level protection electronics: BMS design owns it.

## When Not to Use

- Mains-powered supply certification, EMC, or safety approval.
- Detailed PCB layout and copper thermal sign-off.
- Cell or pack safety qualification (use BMS design and the safety
  process), or a runtime claim with no measurement plan; mark the latter
  provisional.

## Required Inputs

- Load inventory: rail, load, state, voltage, typical and maximum current,
  duty cycle, and the source of each number.
- Battery candidates: chemistry, nameplate capacity, voltage window,
  internal resistance, temperature range, discharge curve, cycle life, and
  pulse rating.
- Operating states and duty cycles (sleep, idle, receive, transmit,
  actuation, peak).
- Ambient temperature range, enclosure constraints, and regulator
  candidates with efficiency curves, dropout, and quiescent current.
- Runtime target and the end-of-life definition (voltage cutoff).

## Optional Inputs

- Measured current profiles and thermal resistance data for package, PCB,
  and enclosure.
- Field returns or prior designs with observed failures.
- Cost and availability constraints that narrow chemistry choices.

## Prerequisites

- Board identity resolved, rail names known, and load states defined in
  writing including which peaks coincide.
- A way to measure current at the battery terminals, and safety limits for
  every cell candidate (charge, discharge, temperature).

## Load Inventory

One row per load per state; a load that changes state gets several rows.

| Field | Meaning | Bad practice |
|---|---|---|
| id | Unique load name | Merging a radio and its PA |
| rail | Rail the load sits on | Budgeting at MCU voltage |
| state | sleep, idle, rx, tx, actuation | One "active" row |
| voltage | Rail voltage in that state | Nominal only |
| current_typ_ma | Typical current | Using max for everything |
| current_max_ma | Worst-case current | Ignoring peak |
| duty | Fraction of time in the state | Assuming 100 percent |
| source | datasheet, measured, estimated | Unlabeled numbers |
| notes | Conditions, temperature | Hidden assumptions |

Estimated numbers are allowed, but they are listed as risks, not silently
summed.

## Battery-Referenced Budget

Convert every rail load into battery current, including regulator losses
and quiescent current:

```
P_rail      = V_rail * I_rail
I_batt_rail = P_rail / (V_batt * efficiency) + Iq_batt
I_batt_avg  = sum over states of (I_batt_state * duty_state)
runtime_h   = usable_capacity_mAh / I_batt_avg_mA
usable_mAh  = nameplate_mAh * derate_temp * derate_age * derate_cutoff
```

Rules:
- V_batt is the terminal voltage under that load, not the nominal cell
  voltage.
- Efficiency comes from the curve at the actual current and temperature;
  peak efficiency is never used for a light load.
- Iq is added per regulator, including feedback divider current and any
  always-on LDO; nameplate capacity is derated for temperature, age,
  cutoff, and discharge rate, with each factor stated.

```yaml
states: [{name: sleep, duty: 0.95, battery_ma: 0.018},
         {name: rx, duty: 0.04, battery_ma: 12.0},
         {name: tx, duty: 0.01, battery_ma: 95.0}]
summary: {average_battery_ma: 1.45, runtime_h_at_target_capacity: 1385,
          peak_battery_ma: 118, peak_margin_ma: 32}
```

The peak row uses simultaneous worst-case peaks, not the sum of averages.

## Chemistry Chosen by Load

Choose from the load shape first, then from capacity.

| Load shape | Suitable chemistry | Reason | Avoid when |
|---|---|---|---|
| uA-level continuous, long shelf, wide temperature | Lithium thionyl chloride primary | High energy, very low self-discharge | High pulse current; passivation and impedance bite |
| Bursty radio or motor peaks, moderate energy | Lithium-ion or lithium polymer | Low impedance, strong pulses | Cold extremes or abuse without protection |
| Many cycles, thermal stability, high power | Lithium iron phosphate | Flat voltage, safer chemistry | Energy density is the priority |
| Low cost, consumer, room temperature | Alkaline | Cheap and ubiquitous | Cold temperature or high pulse; leakage |
| Rechargeable, cold, tolerant of self-discharge | Nickel metal hydride | Cold capable, robust | Shelf-life dominated products |
| uA loads, tiny volume, high temperature | Thin-film or coin cell | Small, wide temperature | Radio transmits; coin cells sag hard |

- Match pulse capability at the lowest temperature and the voltage window
  to the regulator minimum across the discharge curve.
- Capacity is worthless if internal resistance collapses the voltage under
  the peak; confirm cell count before comparing.
- A protection board changes fault behavior; record it.

## Regulator Topology

| Condition | Topology | Notes |
|---|---|---|
| Vin above Vout, small drop, low current, low noise | LDO | Dissipates (Vin-Vout)*Iout; check thermal first |
| Vin above Vout, moderate to high current | Buck | Efficiency at actual load; Iq matters in sleep |
| Vin below Vout | Boost | Input current is higher: check battery peak and sag |
| Battery spans the rail | Buck-boost | More loss and complexity; justify it |
| Two sources (battery plus adapter) | Power mux | Priority, cross-conduction, reverse-current blocking |
| Rail must be off in sleep | Load switch | Leakage and enable-pin state are part of the budget |

- LDO only when Vin_min minus Vout exceeds dropout at peak plus margin.
- Boost input current is I_in = (Vout * Iout) / (Vin * efficiency); the
  battery peak grows as battery voltage falls.
- A power mux must never allow two sources to drive one rail; verify
  priority and reverse current in both directions.
- A charger is not a source regulator for the budget; analyze its charge
  path and thermal cost separately, and count every quiescent path
  (enable pull-ups, dividers, TVS leakage, always-on sensors).

## Headroom at Peak Current

```
V_batt_min = V_oc_min - I_peak * R_internal - V_connector - V_protection
V_in_min   = V_batt_min - I_peak * R_series
required   = V_out + V_dropout(I_peak, T_max) + margin
pass       = V_in_min >= required
```

- Evaluate at end of discharge, at the cold corner, with aged resistance.
- A 100 to 200 mV margin is a starting point; justify the value.
- Check startup separately (inrush plus a weak battery is often the real
  brownout case), and repeat for a boost rail on input current and cell
  pulse rating.

## Thermal Dissipation

```
LDO:   P = (V_in - V_out) * I_out + V_in * Iq
Buck:  P = P_out * (1 / efficiency - 1)
Boost: P = P_out * (1 / efficiency - 1) + switching and gate losses
T_j    = T_a + P * R_th_total
```

- R_th_total includes junction-to-case, copper, and enclosure-to-ambient;
  keep T_j at least 20 percent below the datasheet maximum.
- Check at maximum sustained load and maximum ambient; average a peak
  instant only with the thermal time constant justified.
- LDO dissipation is the common surprise: 12 V to 3.3 V at 200 mA is
  1.7 W in a tiny package.

## Inrush

- First-instant estimate: I_inrush ~ (V_source - V_cap) / ESR plus load.
- Check the battery pulse rating, connector rating, fuse trip, and adapter
  current limit; watch the startup sag that can reset the MCU.
- Mitigations: soft-start, precharge, load-switch slew, smaller bulk
  capacitance, or a series NTC where loss is acceptable; capture inrush
  with a scope before calling it solved.

## Fault Behavior

- Reverse polarity and overvoltage: protection diode or ideal diode, TVS
  at the connector, clamp level checked against every rail absolute maximum.
- Brownout and backfeed: reset threshold above the regulator minimum, and
  pin absolute maximums checked with rails off; test both.
- Short circuit: current limit and fuse coordination; the source survives.
- Single-point failures: regulator shorted input-to-output, mux stuck on
  one source, charger failure; state the consequence of each.
- Fail-safe states: actuators off, radio off, outputs defined; never hold
  an actuator command through a watchdog reset.

## Checklists

Bench-closure gates (the full review gates live in `checklists/review.yaml`):

- [ ] Current measured at the battery in every state, including sleep after boot and after shutdown.
- [ ] Peak and inrush captured on a scope at the cold corner and low battery.
- [ ] Thermal measured at maximum sustained load inside the enclosure.
- [ ] Runtime extrapolated from measured state currents, not nameplate.
- [ ] Corners (min/max voltage, hot/cold) and fault injection (short, reverse, unplug, mux) covered.
- [ ] Modeled versus measured table; deviations over 20 percent explained or open.
- [ ] Cell safety limits respected in every test.

## Execution Workflow

1. Restate the product, runtime target, temperature range, and end of life.
2. Build the load inventory with a source per number, and define states and
   duty cycles with coincident peaks.
3. Convert every rail to battery current, compute the average, derate
   capacity, and state every runtime factor.
4. Choose chemistry from load shape and temperature, then capacity.
5. Select topology per rail and record rejected alternatives.
6. Check headroom at peak, thermal, and inrush, then walk the fault table
   and define fail-safe states.
7. Run the bench-closure checklist or mark unmeasured items open.
8. Deliver the budget, topology, analyses, and closure report.

## Tool Invocations

No MCP tool is required: the budget is a worksheet over sourced numbers, and the closure evidence comes from bench instruments.

- Validate a bench closure report with `python scripts/validate.py <report.md>`; with no argument the bundled template is checked.
- Use `references/fault-matrix.md` for the fault injection rows and `checklists/review.yaml` as the closure gate.
- Record instrument, range, shunt, and calibration per measurement so every current number traces to a capture.
- A future MCP binding may read power-analyzer traces; it must not fill unmeasured cells or mark open items closed.

## Decision Rules

- Measure at the battery, never at the USB input or regulator output; use
  worst case, not typical, for headroom and thermal, and count quiescent
  current even in "off" states.
- Chemistry follows load shape; capacity follows chemistry.
- An LDO without a thermal calculation is an unfinished design; boost
  raises battery peak, so re-check sag after choosing it.
- A measured deviation over 20 percent invalidates the model until
  explained, and a runtime number without measurement is provisional.

## Deliverables

- Load inventory and battery-referenced state budget with sources,
  average, peak, and runtime.
- Chemistry selection and rail topology with rejected alternatives.
- Headroom, thermal, inrush, and fault analyses with a bench-closure
  checklist of measured or open status per item.

## Acceptance Criteria

- Every current number is sourced or flagged as an estimate.
- Peak headroom passes at end of discharge, cold, aged, with margin shown.
- Junction temperature passes with the stated derating, and inrush stays
  under the source, fuse, and connector limits.
- Every fault row has a consequence and fail-safe state, and closure items
  are measured or explicitly open; none silently assumed.

## Validation Procedure

1. Recompute the state table from the inventory, headroom at the worst
   corner, and thermal for the worst regulator and ambient.
2. Walk the fault table against the schematic rail by rail, and compare
   measured bench data with the model; list deviations.
3. Human review for any provisional runtime claim or open closure item.

## Common Failure Modes

- Budgeting at 3.3 V and calling it a battery budget.
- Forgetting regulator Iq, feedback dividers, or pull-ups in sleep.
- Using peak efficiency at a light load, or runtime from nameplate
  capacity without derating.
- Ignoring battery sag at cold or end of discharge, or underestimating
  boost input current.
- Inrush tripping a fuse or collapsing a weak cell.
- An LDO in a sealed enclosure that runs far over temperature.
- Measuring at the bench supply instead of the battery.

## Guardrails

- Never bypass cell protection or charge outside the cell limits; no
  unattended charging or abuse testing without a safety plan.
- No runtime or safety claim without measurement; keep test setups fused
  and current-limited.
- Never claim certification or compliance from this heuristic analysis.

## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts, evidence records, safety-critical code. AI must not modify these without an explicit human-approved change request.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; a human decides and approves each step. Includes architecture, requirements, and configuration that affects verification.
- **Non-critical zone** (AI unrestricted): documentation, examples, generated scaffolding, and low-risk refactors, subject to review.

## Copyright-safe standards references

Only standard identifiers, clause numbers, applicability metadata, and
project-authored interpretations are stored. Normative text is never
reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| PB-1 | (none declared) | MEDIUM |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety or security critical; human approval and impact assessment required |
| HIGH | Significant impact; review required |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

All rules in this skill default to MEDIUM unless the rule map marks them
HIGH or CRITICAL.

## Deviation management

Record every deviation as a first-class artifact with: Rule ID, reason,
file or location, approver, and date. CRITICAL-rule deviations require
safety-lead approval and an impact assessment. A deviation is never
recorded only as a code comment.

## References

Project-local:
- `references/fault-matrix.md`: fault injection rows, method, and reporting rules.
- `checklists/review.yaml`: inventory, budget, headroom, thermal, inrush, fault, and closure gates.
- `templates/bench-closure-report.template.md`: report skeleton validated by `scripts/validate.py`.

No normative standard is mapped for this skill. Add identifiers, clause numbers, and applicability metadata only through an approved mapping, and never reproduce normative text.
