# Hardware and Embedded Security Assessment Overview

This skill is original AxiomEmbedded content. It defines an authorized bench
assessment of hardware, firmware, secure-boot chains, secure elements and
their update paths. It complements product-level threat modeling and
functional safety fault campaigns with physical and low-level evidence.

## Relationship to Adjacent Skills

- `security` owns the product security baseline, secure boot policy, crypto
  requirements and standards mapping.
- `fault-injection` owns safety fault campaigns for ISO 26262 diagnostics. This
  skill covers security fault attacks such as glitch-induced authentication or
  boot bypass; it does not replace safety fault-injection evidence.
- `debugging` and `hardware-bringup` prepare probes, boards and test points.
- `bootloader` and `axiom-firmware-lifecycle` own update, recovery and image
  lifecycle requirements that this assessment verifies.
- `axiom-automotive-vehicle-security` covers vehicle-level bus, diagnostics and
  RF testing; this skill covers device and secure-element depth.
- `axiom-hardware-aware-checks` and `axiom-firmware-lifecycle` consume findings
  for design gates and release readiness.

## Assessment Philosophy

1. Establish a non-invasive baseline before touching a probe or fixture.
2. Treat every extracted artifact, credential and key as sensitive evidence.
3. Separate functional verification from attack or bypass attempts and record
   both a positive and a negative case for each attack surface category.
4. Prefer test points and documented interfaces; rework and destructive methods
   require separate written authorization and a spare target.
5. Record expected secure behavior, observed behavior, evidence hashes and
   detection mappings so blue teams can act on the results.
6. Report readiness and gaps; do not claim certification, FIPS validation or
   regulatory compliance from a bench review.

## Maturity and Extension Path

The skill is experimental and scoped to bench assessment. Future HSM skills
extend it through the hooks in `references/hsm-and-secure-element.md`: key
ceremony operations, certification evidence, lab side-channel programs, SecOC
key lifecycle and hardware-backed update verification. Add those skills as
separate composable artifacts and link them from this skill rather than
enlarging this contract.
