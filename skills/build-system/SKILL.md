---
name: build-system
description: >
  Warnings-as-errors builds, pinning, toolchain separation, SLSA provenance. Use
  when setting up CMake builds or reproducible toolchains.
version: 1.2.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.build-system
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-embedded-cicd]
  checklists: [checklists/build-system-checklist.md]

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
# Build-System skill

Reproducible, hermetic, warning-free builds for firmware and embedded Linux:
CMake discipline, toolchain management, dependency pinning, CI integration,
and artifact provenance from source to flashable image.

## 1. Purpose and scope

**Purpose.** Any engineer, on any machine, reproduces the identical binary
from the same source revision -- with zero warnings, pinned tools, and traced
artifacts.

**In scope.** CMake project structure (3.20+ floor), presets and toolchains,
cross-compilation files, compiler flag policy, dependency management
(FetchContent/submodules with pins), ccache/sccache acceleration, CI build
matrices (gcc + clang, all target arches), SBOM/provenance generation, and
build-performance budgets.

**Non-goals.** Yocto distribution builds (see `embedded-linux` S3) and release
signing ceremonies (see `release`). Ends at verified build artifacts with
provenance.

## 2. Normative sources (verified Phase 2, high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | CMake | 3.20 minimum floor (project policy) | Presets, toolchain files, cross-compilation model | `https://cmake.org/cmake/help/latest/` |
| 2 | LLVM/Clang | Current stable | Second compiler for warnings parity and static analysis | `https://clang.llvm.org/` |
| 3 | SLSA provenance | v1.0 (2023) | Build provenance levels for supply-chain integrity | `https://slsa.dev/spec/v1.0/levels` |
| 4 | SPDX SBOM | ISO/IEC 5962:2021 | Artifact inventory format | `https://spdx.dev/` |

## 3. Build rules

1. **Warnings are errors.** `-Wall -Wextra -Werror` on gcc and clang for all
   targets including tests and examples (per `configs/skill-update.yaml`); a
   warning introduced is a build failure, not a message.
2. **Pinned everything.** CMake minimum, compiler versions, FetchContent
   tags/SHAs, and container images pinned; floating `main` dependencies are
   blocking findings. `cmake --preset` configures from clean state without
   manual steps.
3. **Target separation.** One toolchain file per target triple; host tools and
   target firmware never share a build directory. Cross-compiling silently
   with the host compiler is the classic build defect -- the toolchain file
   asserts the compiler on configure.
4. **Artifact provenance.** Every release artifact records source revision,
   toolchain versions, build flags, and SBOM; SLSA-style provenance attached
   where the release process (see `release`) requires it.
5. **Build performance budgeted.** Full clean build and incremental
   null-build times tracked in CI with tripwires; ccache configured but never
   required for correctness.
6. **Build directories are disposable and single-purpose.** Out-of-source
   builds only; one directory per target (board/chip, overlay set, toolchain,
   configuration). Never repopulate a directory configured for a different
   target -- CMake caches compiler, board, and feature values and silently
   reuses them. When the target changes, configure pristine in a new directory.
7. **Generated configuration is ground truth.** Validate the final generated
   configuration (`CMakeCache.txt`, `compile_commands.json`, generated
   `.config`/headers) rather than only the source fragments. An option that
   was silently dropped is a failure, not a default.
8. **Artifacts are identified, not just produced.** Retain ELF, map file,
   resolved configuration and devicetree, toolchain versions, and the first
   failing compiler/linker command with the exact source revision.
9. **A build is not an operation.** Compiling never proves upload, flashing,
   or physical behavior; those stages stay unverified until separately
   evidenced.

## 4. Release gates (blocking)

1. Clean-configure build passes on gcc + clang with zero warnings.
2. All target architectures build from the same source revision.
3. Dependency pins verified (no floating refs); SBOM generated.
4. Reproducibility spot-check: two builders, bit-identical artifacts (or
   documented nondeterminism with cause).
5. Artifact set retained and identified by source revision; no unlabelled
   binary.
6. Generated configuration inspected; no silently dropped options.

## 5. Verification of this skill (Phase 4 gate)

- Standards carry number + version + clause + URL (S2).

## 6. Build directory and artifact discipline

- Out-of-source only; the build tree is disposable and single-purpose.
- One directory per target: board/chip, shield/overlay set, toolchain, and
  configuration. A directory that once built another target is not reusable.
- Configure pristine when the target, toolchain, or feature set changes; keep
  an incremental directory only for one stable target during local iteration.
- Retain with the exact revision: ELF, map, resolved configuration, resolved
  devicetree where applicable, toolchain versions, and for failures the first
  failing compiler/linker command.
- A build directory is not a release artifact; the identified artifact set is.
  Record input and artifact hashes so the evidence can be reproduced.
- Never share a build directory between host tools and target firmware.

## 7. Verification ladder

Every claim stops at the strongest stage actually performed:

1. Static inspection -- project files, generated configuration, compile
   commands, warnings. Proves intent and consistency only.
2. Build -- a pristine compile and link with the pinned toolchain. Proves the
   code compiles for the target; it does not prove it runs.
3. Memory outcome -- section sizes against the budget, stated as one of
   fits-with-margin, at-budget, over-budget, unresolved. Never a bare "fits".
4. Upload/physical/runtime -- separately evidenced by a log, measurement,
   photo, or trace. Remains `unverified` until then.

Record the stage next to every claim. A compile fixture is not a physical
operation, and flashing or debugging can alter hardware.

## 8. Failure modes

- Stale build directory -> "works after clean" is a symptom of directory
  reuse, not a fix.
- Host compiler used for target -> assert compiler identity at configure.
- Floating dependency resolved differently on two machines -> pin and verify.
- Warning suppressed instead of fixed -> remove the suppression; keep -Werror.
- Source fragments differ from generated config -> inspect the generated
  config and fix the input.
- Artifact without a revision -> unidentifiable binary; rebuild and record.
- "Fits" claimed from one number -> use the four memory outcomes.

## 9. Evidence vocabulary

- `verified`: the stage ran and its evidence is retained.
- `unverified`: not yet evidenced; the default for upload, physical, runtime.
- `unresolved`: conflicting or missing inputs prevent a conclusion.
- `not-applicable`: outside the target's scope.
- `blocked`: a gate failed; do not proceed.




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

