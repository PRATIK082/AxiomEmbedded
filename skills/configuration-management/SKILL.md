---
name: configuration-management
description: >
  Version-everything, immutable baselines, and CI identification. Use when
  setting up version control, baselines, or audits.
version: 1.2.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.configuration-management
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: []
  checklists: [checklists/configuration-management-checklist.md]

  lifecycle: [discover, plan, implement, verify, evidence]
  standards: []
  artifact_types: [report, manifest]
  mcp_tools: []

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [repository path, objective, constraints]
  outputs: [run report, run manifest]
  required_tools: []
  optional_tools: []
---
# Configuration-Management skill

Version control, baselines, branching, and configuration identification for
embedded products -- so any shipped binary maps to an exact, reproducible
source configuration.

## 1. Purpose and scope

**Purpose.** Guarantee that every artifact (code, config, toolchains, docs) is
identified, versioned, and retrievable, and that baselines are immutable points
the project can build, test, and ship from.

**In scope.** Repository structure (mono vs multi-repo with manifest pinning),
branching strategy, baseline and tag discipline, configuration identification
(CIs), status accounting, and configuration audits.

**Non-goals.** Day-to-day editing workflows and release ceremonies (see
`release`). Ends at an auditable configuration system.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO 10007 Configuration management | 2017 | Identification, control, status accounting, audit | `https://www.iso.org/standard/70400.html` |
| 2 | EIA-649 Configuration Management | Rev C (2019) | Principles, CIs, change control, audits | `https://www.sae.org/standards/content/eia649c/` |
| 3 | ISO 26262-8 Supporting processes | 2018 | Clause 10 documentation; change/configuration management for safety | `https://www.iso.org/standard/68390.html` |

## 3. Rules

1. **Everything versioned.** Source, build scripts, toolchain files, configs,
   device trees, test data, and docs live in version control. Binary blobs
   (vendor SDKs, toolchains) are versioned by reference: URL + hash + license
   recorded, never an unexplained zip.
2. **Baselines immutable.** Release baselines are tags on exact revisions
   including submodule/manifest pins; history after a baseline never rewrites
   it. Rebuild-from-tag is demonstrated, not assumed (see `build-system` S4).
3. **Branching with purpose.** `main` always builds and passes host tests;
   feature branches short-lived; release branches frozen except for
   safety/security fixes with impact analysis (see `change-impact`).
4. **Configuration identification.** Each CI (firmware image, BSP, calibration
   set, compliance pack) has an ID, version, and status; the shipped product's
   CI list is part of the release record (see `release`) and the safety case
   where applicable (`safety` S7).
5. **Status accounting.** Dashboards answer at any time: what changed since
   baseline X, which change requests are open, which CIs are affected. Audits
   (functional + physical configuration audits) run per release.
6. **Pins are identified, not merely present.** Every dependency pin carries a
   tag or a hash with a reason, the manifest that produced it, and the
   toolchain versions it was verified with. A pin nobody can explain is an
   audit finding.

## 4. Manifest and version-matrix discipline

- **Manifest as configuration identification.** A manifest (for example
  `west.yml` in a Zephyr workspace) identifies the exact dependency set of a
  build. Resolve it before use (`west manifest --resolve`) and freeze it for a
  baseline (`west manifest --freeze`). The frozen file is baseline evidence;
  the working manifest stays on human-readable tags.
- **Scope the dependency set.** Clone only what the build uses. An allow-list
  under an imported project (`name-allowlist`) limits checkouts; derive it
  from actual build output (module directories produced by a build), prune,
  and rebuild. The allow-list is part of the CI record because it defines what
  was actually built and audited.
- **Dependency-owner manifests.** When a dependency imports its own manifest
  (`import: true`), the dependency owner defines the compatible downstream
  revision. Never pin the same dependency twice; if two pins exist, record a
  deviation with the reason and the owner.
- **Tags versus commit hashes.** Tags are documented, comparable, and
  supportable. Hashes are opaque but exact. Pin tags in the working manifest;
  use hashes only inside a frozen baseline or when upstream has no tag, and
  record why plus who owns the pin.
- **Two-axis version matrix.** Platform SDK and RTOS/framework versions form a
  matrix: both axes matter, and a release is identified by the pair. Record
  the pair for every baseline. Upgrade both axes in tandem -- a single-axis
  upgrade is a deviation that needs impact analysis and full re-verification.
- **Upgrade procedure.** Record the current pair; read migration notes for the
  whole span; upgrade both axes; rebuild the baseline from tag; compare
  generated configuration, devicetree, and memory outcome; rerun tests; tag a
  new baseline.

## 5. Baseline and artifact identification

- A baseline is immutable: a tag plus the frozen manifest, toolchain versions,
  and build metadata. Rebuild-from-tag is demonstrated, not assumed.
- Artifact identity ties a binary to its inputs: ELF hash, map file, resolved
  configuration and devicetree, and the source revision. A binary without this
  record is not shippable.
- The shipped product's CI list (firmware image, BSP, calibration set,
  compliance pack) is part of the release record and, where applicable, the
  safety case.
- Status accounting answers at any time: what changed since baseline X, which
  change requests are open, which CIs are affected.
- Functional and physical configuration audits run per release; findings are
  closed or waived with an expiry date.

## 6. Release gates (blocking)

1. Baseline tag complete with pins; rebuild-from-tag demonstrated.
2. CI list accurate; no untracked blobs in the shipped configuration.
3. Configuration audit findings closed or waived with expiry.
4. Two-axis version pair recorded; no single-axis upgrade without an approved
   deviation.
5. Every artifact carries its revision and input identity.

## 7. Verification of this skill (Phase 4 gate)

- Standards carry number + version + clause + URL (S2).

## 8. Failure modes

- Unexplained commit-hash pin -> replace with a tag, or record owner and
  reason.
- Same dependency pinned twice -> one owner; record the deviation if both
  stay.
- Manifest drifted from the baseline -> re-freeze and compare; never rebuild
  a baseline from a moving manifest.
- Artifact without a revision -> unidentifiable; rebuild and record identity.
- Allow-list stale after a dependency was added -> the build silently loses a
  module; rebuild and re-derive.
- Version matrix upgraded on one axis -> treat as a deviation and re-verify
  both axes.






## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code. AI must not modify without human approval.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.



## Copyright-safe standards references

Identifiers and clause numbers only -- no normative text reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | LOW |


## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety/security-critical; requires human approval and impact assessment |
| HIGH | Significant impact; requires review |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

### Rule impact assignments

All rules in this skill default to MEDIUM unless marked CRITICAL or HIGH
in the rule ID -> clause map above.

## Deviation management

Any deviation must be recorded with: Rule ID, reason, file/location,
approver, and date. CRITICAL-rule deviations require safety-lead approval
and an impact assessment. Deviations are first-class artifacts, not comments.


## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.

