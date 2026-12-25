# Fit-test record -- minimum fields

## Evidence kinds

| Kind | Produced by | Proves | Cannot prove |
|---|---|---|---|
| Design evidence | CAD, BOM, dimensions, render | Intent and dimensions | That anything fits |
| Fit-test evidence | Printed part, calipers, torque driver, assembly | The specific printed instance fits | Production tolerance across lots |
| Performance evidence | Drop, thermal, ingress tests | The tested behavior | Anything untested |

## Minimum fit record

- Date, operator, printer, material, settings, model hash.
- Measured critical dimensions with the instrument used.
- Connector results: each connector inserted and removed, with force felt.
- PCB seating, screw engagement, torque value, lid closure, cable routing.
- Pass or fail per requirement with margin, plus photo references.
- Findings feed the next parameter revision; a failed fit is evidence too.

## Rules

- A render never closes a fit item.
- One successful print is one sample; multi-lot tolerance needs more.
- Do not tune the model to one printer without recording the printer.
- If a connector needs force, change the cutout or the datum, not the
  connector.
- Worst-case tolerance stacks, not nominal, for any interface that can
  collide.
