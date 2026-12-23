# Domains

Domain overlays provide context, applicability metadata and domain-specific hooks.
They do not own lifecycle orchestration.

## Domain Engineering Skill Architecture (DESA)

Each domain directory may contain:

| File | Purpose |
|------|---------|
| `manifest.json` | Domain overlay manifest (existing) |
| `README.md` | Domain overview and guidance |
| `domain-profile.yaml` | Domain profile: standards, platforms, languages, risk classes, skill families |
| `skill-family-map.yaml` | Maps engineering activities to skill IDs for this domain |

## Reference domains (profiled)

The 8 domains routed in `configs/domain-routing.yaml` carry a
`domain-profile.yaml` and a `skill-family-map.yaml`:

- `automotive/` — ISO 26262, ISO/SAE 21434, Automotive SPICE, AUTOSAR
- `aerospace/` — DO-178C, DO-254, ARP4754/4761
- `industrial/` — IEC 61508, IEC 62061, ISO 13849, IEC 62443
- `robotics/` — ISO 10218-1/2, IEC 61508, IEC 62061
- `defense/` — IEC 61508, DO-178C, MIL-STD-882E
- `energy/` — IEC 61508, IEC 62660, UL 1973
- `generic-embedded/` — MISRA C/C++, CERT C/C++, IEC 61508 (fallback domain)
- `iot/` — IEC 62443, CERT C, MISRA C

## Remaining domains (profile pending)

consumer, marine, medical, rail, semiconductor, space, telecom

## Taxonomies

- `registries/taxonomies/activities.yaml` — 30 engineering activities across 12 families
- `registries/taxonomies/skill-types.yaml` — 7 capability kinds
- `registries/taxonomies/relationship-semantics.yaml` — 16 relationship types

## Standards registry

- `standards/registry.yaml` — 24 standards with lifecycle state (published/draft/pre-release/proposed/withdrawn/superseded)
