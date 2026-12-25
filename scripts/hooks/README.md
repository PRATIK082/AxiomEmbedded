# Hooks

Safety gates and automation hooks: pre-commit checks, validation gates and
event-driven automation.

- Hook definitions and policy live here.
- Runtime implementations live in `packages/hooks/`.
- Hooks must fail closed and must never bypass a required approval gate.
