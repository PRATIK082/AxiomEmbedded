# OTA Fleet Management -- references

Skill: `axiom-ota-fleet-management`. Domain: all.
Maturity: experimental.

## Companion artifacts

- `references/wave-and-halt-playbook.md`: wave ladder, observation windows,
  numeric halt criteria, and rollback decision points.
- `scripts/validate.py`: package self-check and artifact section/marker check.
- `checklists/review.yaml`: review gates for manifest, signing, rollout,
  reconciliation, and rollback.
- `templates/rollout-plan.template.md`: waves, halt criteria, owners, and
  reconciliation record.
- `tests/evals.json`: evaluation scenarios.

## Standards

No normative standards are declared. Only identifiers, applicability
metadata, and project-authored interpretations are stored; normative text is
never reproduced.

## Related skills

None declared. Image signing tooling and bootloader implementation are owned
by their own packages; this one owns the fleet rollout lifecycle.

No proprietary normative text is reproduced.
