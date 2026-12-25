---
name: axiom-bom-mechanical-enclosure
title: BOM Sourcing and Mechanical Enclosure Design
description: >
  Produces a sourced bill of materials with per-line verification fields and
  explicit verify gaps, derives the mechanical envelope from the PCB and
  component heights, sizes connector cutouts and standoffs from measured
  parts, generates a parametric enclosure (for example OpenSCAD), and keeps
  fit-test evidence strictly separate from design evidence. Use when
  preparing a prototype build, reviewing a BOM, designing or revising an
  enclosure, moving from bench hardware to a packaged unit, or diagnosing a
  connector, standoff or lid fit problem. Not for industrial design, IP
  certification, or purchasing automation.
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [generic-embedded]
platforms: [mcu, mpu]
axiom:
  dotted_name: axiom.generic-embedded.bom.mechanical.enclosure
  domain: generic-embedded
  subdomain: generic-embedded
  category: design
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: [axiom-board-profiles-pin-planning, axiom-power-budget-rail-design, axiom-hw-interface-control, axiom-hardware-aware-checks]
  checklists: [checklists/review.yaml]
  templates: [templates/build-package.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, design, implement, verify]
  standards: []
  artifact_types: [bill of materials, mechanical envelope, parametric enclosure model, fit-test evidence]
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [schematic or BOM export, PCB outline and connector placement, enclosure requirements, manufacturing process]
  outputs: [verified BOM with gap register, enclosure model, fit-test report]
  required_tools: []
  optional_tools: []
---
# BOM Sourcing and Mechanical Enclosure Design

## Purpose

A build is only as good as its least verified BOM line and its least fitting
cutout. This skill keeps two kinds of truth apart: the BOM and CAD model
describe intent, while the printed part and measured fit describe reality.
Every BOM line is either verified or carries an explicit gap, and every fit
claim is backed by a physical test record, never by a render.

## When to Use

- Preparing a prototype or pilot build from a schematic.
- Reviewing a BOM before ordering parts.
- Designing or revising an enclosure around a known PCB.
- A connector, lid, standoff, or screw no longer fits after a revision.
- Moving from bench hardware to a packaged unit.
- Checking a generated enclosure model for reproducibility.

Near-miss triggers:
- Pin ownership or voltage domains: use board profile resolution and pin planning.
- Thermal rise inside the box: the power budget skill owns the calculation; this skill supplies clearances.
- CE, UL, or IP certification: that is a conformity process, not this workflow.

## When Not to Use

- Industrial design, ergonomics, or user-facing aesthetics decisions.
- Ingress-protection or drop certification.
- Purchasing automation, ERP integration, or supplier negotiation.
- Any enclosure claim without a printed and fitted part.

## Required Inputs

- Schematic or BOM export with reference designators, quantities, values,
  and packages.
- PCB outline: dimensions, mounting holes, connector positions,
  orientation, and heights on both sides.
- Enclosure requirements: target size, material, environment, mounting,
  and cable routing.
- Manufacturing process and machine envelope (FDM, SLA, injection).
- Fastener inventory or permitted screw and insert types.

## Optional Inputs

- Component 3D models or measured heights.
- Datasheets for connectors and tall components.
- Prior enclosure revisions and their fit findings.
- Print settings and material data for the target process.
- Calipers, torque driver, and a printer for the fit iteration.

## Prerequisites

- The PCB layout is frozen enough to measure, or every measurement is
  marked provisional.
- Component heights are known from datasheets or measurement.
- Fasteners and inserts are chosen before bosses are drawn.
- A printer or service bureau is available for the fit iteration.
- Board identity is resolved so the envelope matches the real unit.

## BOM Line Contract

Every line carries the same fields; empty fields are visible, not assumed.

| Field | Meaning | Verification rule |
|---|---|---|
| line_id | Stable line key | Never reused after deletion |
| refdes | Reference designators | Must match the schematic export |
| qty | Quantity per assembly | Reconciled with the export |
| description | Human description | No ambiguous value-only text |
| manufacturer | Component maker | Blank only with a gap entry |
| mpn | Exact manufacturer part number | No family names |
| distributor_pn | Orderable distributor number | Snapshot with date |
| package | Footprint or mechanical package | Matched to the layout |
| tolerance | Electrical or mechanical tolerance | Stated where it matters |
| rating | Voltage, current, power, temperature | Worst-case check recorded |
| lifecycle | active, NRND, EOL, unknown | Checked at release, dated |
| unit_price | Price at the snapshot | Never treated as permanent |
| moq | Minimum order quantity | Recorded, not guessed |
| lead_time_weeks | Lead time at the snapshot | Recorded, not guessed |
| alternates | Equivalent substitutes | Only with equivalence evidence |
| datasheet_ref | Local document reference | No live URL required |
| verification | datasheet, stock, footprint, date, by | One entry per check |
| gaps | Explicit unverified items | Never silently empty |

```yaml
lines:
  - line_id: L014
    refdes: [C7, C8]
    qty: 2
    description: 100 nF X7R 50 V 0603 decoupling capacitor
    mpn: ""
    package: 0603
    rating: {voltage_v: 50, temp_c: [-55, 125]}
    lifecycle: unknown
    verification: {datasheet_checked: false, stock_checked: false,
                   footprint_checked: true, date: "", by: ""}
    gaps: [mpn_not_selected, no_current_datasheet, stock_unverified]
```

- DNP lines stay in the BOM with an explicit reason; deleting them hides
  intent.
- An alternate is listed only when voltage, tolerance, footprint, and
  temperature are equivalent, with evidence.
- Prices and stock are dated snapshots; a stale snapshot is a gap.
- A line with an open gap needs a named approver before ordering.

## Mechanical Envelope

Measure or cite every dimension; never scale from a screenshot.

| Element | Rule |
|---|---|
| PCB outline | Nominal plus tolerance from the fabrication drawing |
| Cavity | PCB plus clearance on all sides for assembly and airflow |
| Component keepout | Tallest component on each side plus clearance plus flex |
| Antenna keepout | Copper-free, material-aware zone; never covered by a battery |
| Connector overhang | Body, latch, and cable overmold included |
| Cable bend radius | Minimum radius of the cable under the lid |
| Lid interface | Lip, gasket groove, or snap feature with a defined gap |
| Wall thickness | Process minimum: 1.2 to 2.0 mm for typical FDM, more if structural |
| Boss clearance | Boss outer diameter plus wall, away from components |
| Thermal vents | Only where they do not defeat ingress requirements |

Worst-case stack, computed per interface:
```
gap = cavity - PCB_max - connector_max - print_max
    = 62.0 - 61.2 - 0.6 - 0.6
    = -0.4 mm  -> interference: redesign the cavity
```

## Connector Cutouts

- Measure the connector body, latch, cable overmold, and mating plug.
- Clearance: 0.3 to 0.5 mm per side for FDM as a starting point, justified
  by the printer's measured capability.
- Include alignment tolerance between the PCB and the enclosure.
- Keep cutouts off the parting line when a cable will pull on them.
- Provide strain relief: a zip-tie slot, a clamp, or a closely sized opening.
- Verify insertion and removal with the PCB installed and the cable attached.
- Panel-mount connectors need their own mechanical datum, not the PCB.

## Standoffs and Fasteners

- Choose the screw first: M2, M2.5, or M3, with head type and length.
- Heat-set insert: boss outer diameter at least insert diameter plus two
  wall thicknesses; hole depth slightly deeper than the insert.
- Self-tapping screw: pilot hole per material; engagement 0.5 to 1.0 times
  the screw diameter into the boss.
- Boss height clears the tallest component under the PCB plus clearance.
- Screw length = PCB thickness + boss engagement + washer; verify it does
  not bottom out or touch a component.
- Torque is limited to what the boss and insert survive; test and record it.

## Enclosure Generation

- One parametric source with a single parameter block (for example
  OpenSCAD with `pcb_w`, `pcb_h`, `wall`, `boss_d`, `screw_d`,
  `cutout_clearance`).
- Structure the model as modules: base, lid, bosses, cutouts, vents, strain
  relief, lid interface.
- Export STL or 3MF from the fixed parameters; record the parameter hash and
  the exported file hash.
- Print orientation is part of the design: state it, plus supports and
  bridging.
- Material: PLA for fast fit prototypes, PETG or ASA for functional parts,
  nylon or PC for toughness; state the choice and its temperature limit.
- At least three perimeters for functional parts; record infill and layer
  height with the print.
- Reproducibility: source plus parameters plus commit reference plus print
  settings must regenerate the same part.

## Fit-Test Evidence vs Design Evidence

| Kind | Produced by | Proves | Cannot prove |
|---|---|---|---|
| Design evidence | CAD, BOM, dimensions, render | Intent and dimensions | That anything fits |
| Fit-test evidence | Printed part, calipers, torque driver, assembly | The specific printed instance fits | Production tolerance across lots |
| Performance evidence | Drop, thermal, ingress tests | The tested behavior | Anything untested |

Minimum fit record:
- Date, operator, printer, material, settings, model hash.
- Measured critical dimensions with the instrument used.
- Connector results: each connector inserted and removed, with force felt.
- PCB seating, screw engagement, torque value, lid closure, cable routing.
- Pass or fail per requirement with margin, plus photo references.
- Findings feed the next parameter revision; a failed fit is evidence too.

- A render never closes a fit item.
- One successful print is one sample; multi-lot tolerance needs more.
- Do not tune the model to one printer without recording the printer.
- If a connector needs force, change the cutout or the datum, not the
  connector.

## Execution Workflow

1. Restate the assembly, environment, process, and quantities.
2. Freeze the PCB interface drawing or mark every dimension provisional.
3. Extract the BOM and normalize lines against the schematic.
4. Verify each line: datasheet, stock, footprint, rating, lifecycle.
5. Build the gap register and get an approver for accepted gaps.
6. Derive the envelope with tolerances and worst-case stacks.
7. Size connector cutouts and standoffs from measured parts.
8. Write the parametric enclosure source and export the model.
9. Print with recorded settings and material.
10. Run the fit test and record measurements, torque, and photos.
11. Revise parameters or BOM from the findings.
12. Release the package: BOM, model, parameters, print settings, fit report.

## Tool Invocations

No MCP tool is required; `axiom.mcp_tools` is empty. The procedure runs with
local tools and this skill's companion validator.

- File and design tools read the BOM export and PCB outline; calipers and a
  printer are used for the fit iteration.
- `python scripts/validate.py` (no arguments): self-check of this skill
  package (required sections, companion files, ASCII).
- `python scripts/validate.py <artifact>`: section and marker check for one
  build package; run it before human review.
- `checklists/review.yaml`: gate list for the reviewer; each gate needs a
  recorded result.

## Decision Rules

- Measure the physical part or the official drawing, never a screenshot.
- Worst-case tolerance stack, not nominal, for any interface that can
  collide.
- An open verify gap is not a pass; it is a named risk.
- Design evidence cannot close a fit item.
- One parameter block; no hand-edited exported meshes.
- A BOM price or stock number is valid only with its snapshot date.
- When fit fails, prefer changing the mechanical part over stressing the
  electrical part.
- Print the prototype before claiming the enclosure works.

## Checklists

- BOM: every schematic line present, exact MPN and package, ratings worst-case checked, lifecycle and snapshots dated, alternates proven, gaps explicit.
- Envelope: outline sourced, keepouts both sides, antenna zone respected, bend radius and strain relief, worst-case stack per interface.
- Cutouts and standoffs: body, latch, and overmold measured, clearance justified, boss wall and insert depth correct, screw does not bottom out, torque tested.
- Model and print: one parameter block, exported hash recorded, orientation and material recorded, reproducible from source.
- Fit test: critical dimensions measured, every connector inserted and removed, PCB seated and torqued, lid closes, cable routes, verdict per requirement.

## Deliverables

- BOM with per-line verification fields and a gap register.
- Envelope table with tolerances and worst-case stacks.
- Cutout and standoff dimension table.
- Parametric enclosure source plus exported model and parameter hash.
- Print settings sheet.
- Fit-test report with measurements, torque, photos, and verdict.

## Acceptance Criteria

- Every BOM line is verified or has an explicitly accepted gap.
- Every critical interface has a non-negative worst-case stack or a
  documented design change.
- The enclosure model regenerates from source and parameters alone.
- Fit-test evidence covers every connector, the PCB mounting, the lid, and
  cable routing.
- Fit report and design evidence are separate documents with separate
  verdicts.

## Validation Procedure

1. Reconcile BOM lines against the schematic export; zero differences.
2. Recompute one tolerance stack by hand and compare with the table.
3. Re-render the model from parameters and compare hashes.
4. Re-measure three critical dimensions on the printed part.
5. Re-check torque and screw engagement.
6. Human review for any accepted gap, provisional dimension, or
   single-sample fit claim.

## Common Failure Modes

- A BOM with value-only lines and no MPN.
- Ignoring a connector latch or cable overmold in the cutout.
- Boss wall too thin for the heat-set insert, cracking on installation.
- Screw length touching a component or trace.
- Nominal tolerance stack that interferes in production.
- A CAD render presented as a fit test.
- Tuning the model to one printer and calling it production-ready.
- Antenna keepout covered by a battery or metal insert.
- Hand-editing the exported mesh and breaking reproducibility.

## Guardrails

- No secrets in BOMs or design files; placeholders for supplier data.
- No unsafe tooling or unsupervised high-temperature insert work.
- Do not delete prior revisions; supersede them with a reason.
- Never claim a fit, ingress, or thermal result that was not tested.
- Never claim certification or compliance from this workflow.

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
| BM-1 | (none declared) | MEDIUM |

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

- `references/overview.md`: scope, companion map, and standards policy.
- `references/fit-record.md`: evidence kinds and the minimum fit record.
- `scripts/validate.py`: package self-check and artifact validation.
- `checklists/review.yaml`: review gates.
- `templates/build-package.template.md`: BOM, envelope, model, and fit
  template.
- `tests/evals.json`: evaluation scenarios.
- Standards: none declared; identifiers and project-authored interpretations
  only, never normative text.
