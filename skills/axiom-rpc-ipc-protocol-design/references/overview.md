# RPC and IPC Protocol Design -- references

Skill: `axiom-rpc-ipc-protocol-design`. Domain: platform.
Maturity: experimental.

## Companion artifacts

- `references/frame-and-error-reference.md`: frame field constraints,
  versioning rules, and the canonical error space.
- `scripts/validate.py`: package self-check and artifact section/marker check.
- `checklists/review.yaml`: review gates for framing, semantics, routing,
  backpressure, timeouts, error mapping, and the bridge contract.
- `templates/protocol-spec.template.md`: frame schema, message catalog, error
  registry, and conformance vectors.
- `tests/evals.json`: evaluation scenarios.

## Standards

No normative standards are declared. Only identifiers, applicability
metadata, and project-authored interpretations are stored; normative text is
never reproduced.

## Related skills

None declared. Transport drivers and RTOS primitives belong to their own
packages; this one owns the wire contract and the bridge semantics.

No proprietary normative text is reproduced.
