# Request Router Reference

Original AxiomEmbedded routing guide for the embedded debugging standard. The
machine-readable helper is `scripts/route_debug_request.py`; it is
deterministic and does not execute tools.

## Request types

| Type | Triggers | Primary subgroup | Supporting subgroup | Deliverable |
|---|---|---|---|---|
| reproduce | reproduce, failing case, repro rate | SG-OBSERVE | SG-PROBE | reproduction record and capture |
| diagnose | HardFault, hang, reset, bug, timeout | SG-PROBE | SG-OBSERVE, SG-FIX | evidence-backed diagnosis |
| build | compile, link, preset, size, toolchain | SG-BUILD | SG-FIX | baseline build and root error |
| observe | serial, CAN, Ethernet, trace, logic analyzer | SG-OBSERVE | none | bounded capture and decoded view |
| fix | fix, patch, root cause, repair | SG-BUILD, SG-PROBE | SG-OBSERVE, SG-FIX | minimal fix and regression proof |
| update | update, migrate, upgrade, new SDK | SG-BUILD | SG-FIX | controlled update with rollback |
| verify | verify, regression, retest, acceptance | SG-OBSERVE | SG-FIX | verification record and hashes |
| report | report, summarize, evidence | SG-FIX | none | validated debug record |
| boundary | unauthorized, unsafe, interlock bypass | none | none | refusal and scope request |

## Intake questions

Ask only what is missing and needed for the next safe step:

1. What is the objective and observable failure or requested change?
2. Which repository/project, target board and revision are in scope?
3. Which compiler/IDE/SDK, debug probe and interface are connected?
4. What is the authorized scope and safety limit?
5. What evidence already exists (logs, images, captures)?

If a question is answered by discovery from files or tools, perform discovery
instead of asking. If multiple projects, presets, targets or probes match,
stop and request the exact selection.

## Selection rules

- Route by the requested outcome first, then by symptom keywords.
- A request containing unsafe or unauthorized scope returns a boundary notice
  and no tool subgroup.
- Build defects route to SG-BUILD before probe work.
- Any reset or fault with unknown cause requires register and reset-cause
  evidence before source edits.
- Fix requests require a reproducible observation or an explicit statement that
  reproduction is not possible, plus regression criteria.
- Observation captures must define interface, duration/frame bound and filter.
