# Standards Map (identifiers only)

No proprietary normative text is reproduced. Store identifiers, clause/topic
references, applicability metadata and project-authored interpretations only.

| Standard / architecture | Reference | Use in this skill | Original interpretation |
|---|---|---|---|
| IEEE Std 1044-2009 | IEEE 1044 | Anomaly classification taxonomy | Use anomaly categories as identifiers when logging findings; no normative text is copied |
| Arm CoreSight architecture | Arm CoreSight | ETM/ITM trace infrastructure | Optionally record trace architecture and configuration identifiers for evidence |

## Rule ID to clause map

| Rule ID | Reference | Impact tier |
|---|---|---|
| dbg-anomaly-taxonomy | IEEE 1044-2009 (anomaly taxonomy identifiers) | LOW |
| dbg-trace-identifiers | Arm CoreSight ETM/ITM architecture identifiers | LOW |
| dbg-evidence-first | IEEE 1044-2009 (investigation evidence concepts) | HIGH |
| dbg-no-unsupported-claim | AxiomEmbedded verification discipline | HIGH |

## Applicability notes

- IEEE 1044 is listed in `manifest.yaml` standards_refs as a taxonomy
  identifier; consult the published edition for normative content.
- Arm CoreSight is an architecture family; record the specific component and
  configuration only when it is actually used for trace capture.
- Neither reference proves functional safety, cybersecurity or certification.
