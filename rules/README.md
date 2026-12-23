# Rules

Machine-readable engineering controls. Rules are scoped by applicability; normative standard text is not copied into this repository.

## Glob-scoped activation

Every rule group declares `applies_to`, a list of repo-relative globs
(`fnmatch` syntax; a leading `**/` also matches top-level files). Rule groups
load only when the file being changed matches one of their globs:

    from packages import rules
    rules.matching_groups("skills/demo/SKILL.md")

`packages/rules.py` loads and validates the groups; a group without
`applies_to` is rejected. `registries/rules.json` lists the group ids; keep it
in sync when adding a rule group.

