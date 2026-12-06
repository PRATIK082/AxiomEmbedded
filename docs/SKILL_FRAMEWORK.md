# Axiom Skill Framework

Extensible, agent-neutral skill framework for AxiomEmbedded. Skills are authored as independently reviewable packages and discovered through a canonical catalogue.

## Current inventory

- `skills/catalog.yaml` -- **277 skills** (215 `axiom-*` entries and 62 legacy-compatible entries).
- `skills/registry.yaml` -- derived lightweight index (name, path, domain, maturity).
- `skills/groups.yaml` -- rule-based views over the catalogue; groups are not physical folders.
- `skills/<id>/SKILL.md` -- agent-readable instructions and workflow.
- `skills/<id>/manifest.yaml` -- packaging and machine-readable facets.
- `skills/_templates/` -- skill, checklist, test-plan, traceability and script templates.
- `packages/skills/{registry,loader,validator,runner}.py` -- framework core.
- `scripts/{validate_skills,create_skill,scaffold_axiom_skills,extend_catalog,sync_skill_index}.py` -- authoring and index tooling.

The current registry records 69 production, 4 beta and 202 experimental skills. These labels describe package maturity only; they do not indicate product certification or compliance. Check the individual skill manifest and evaluation material before relying on a skill for a project.

## Commands and interfaces

- CLI: `axiom skills list|validate|search|run|report|create|apply`.
- MCP: `search_skills`, `validate_skill`, `run_skill`, `create_skill`, `skill_pipeline`, `link_skill` and related discovery tools.
- Run records are written under `.axiom/runs/<timestamp>/<skill-id>/` and can include skill version, inputs, tools, decisions, files, warnings and validation results.

Use `run` and `create` in dry-run mode first. Apply changes only when the intended inputs and output paths have been reviewed.

## Skill lifecycle

1. Discover the existing skill and related domain/platform capabilities.
2. Decide whether to update, extend, split or create a skill.
3. Author the workflow, decision rules, inputs, outputs and failure modes.
4. Add checklists, templates, scripts and evaluation cases as appropriate.
5. Register and link the skill in the canonical catalogue.
6. Run the skill pipeline and relevant tests.
7. Review the generated artifacts and human approval requirements.

## Validation commands

```bash
python scripts/validate_skills.py
python -m axiom_cli skills apply
python -m axiom_cli skills apply --check
python -m pytest -q
```

## Engineering and assurance rules

- Keep domain-specific processes separate when their assurance objectives or evidence requirements differ.
- Reuse common engineering mechanisms without flattening domain-specific decision logic.
- Record standards identifiers and applicability metadata; do not redistribute proprietary normative text.
- Do not claim certification or compliance from heuristic checks.
- Safety- or security-sensitive outputs require the review and approval defined by the adopting project.
- Keep maturity honest and add deterministic tests or evaluation cases for new capabilities.

See the [Authoring Guide](skills/AUTHORING_GUIDE.md), [Skill Groups](skills/GROUPS.md) and [Contributing Guide](https://github.com/PRATIK082/AxiomEmbedded/blob/main/CONTRIBUTING.md).
