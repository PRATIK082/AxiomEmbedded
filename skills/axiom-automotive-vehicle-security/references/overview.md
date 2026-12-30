# Overview: Automotive and Vehicle Security Assessment

This skill covers authorized hands-on verification of vehicle and ECU security
controls. It sits after threat analysis and risk assessment and before release
or supplier assurance:

- Governance and TARA: `automotive-cybersecurity`, `axiom-vehicle-cybersecurity`.
- Diagnostic design and validation: `axiom-diagnostics-uds`,
  `axiom-diagnostics-doip`, `automotive-diagnostics`.
- Network design: `axiom-can-network-design`, `axiom-can-stack-integration`,
  `axiom-automotive-ethernet-someip`.
- Hardware extraction and side-channel work: `axiom-hardware-security`.
- Safety fault campaigns: `fault-injection` (different objective and method).

## Engagement principles

1. Authorization precedes tooling. A bench plan without a named signer and
   explicit rules of engagement is incomplete.
2. Isolation precedes stimulus. Baseline capture is passive and happens before
   any frame injection, diagnostic write, RF transmission or update attempt.
3. Every test maps to a threat, a detection expectation and a piece of
   evidence. Untestable claims stay open observations.
4. HSM and secure boot controls are design and evidence questions first, not
   only cryptographic primitives. Review lifecycle state, provisioning, key
   ownership, debug policy, update path and failure handling together.
5. Safety and legal boundaries are technical inputs. A test that requires a
   public road or unshielded transmitter is rejected and redesigned for the
   bench.

## Evidence model

Each case produces a small evidence bundle: tool version and command, target
identity, timestamps, raw capture or sanitized excerpt, hash, expected secure
result, observed result, detection outcome and reviewer note. Raw captures
that contain keys or personal data remain in the secure evidence store; the
report references their hashes and sanitized excerpts only.

## What completion means

A completed assessment has an authorized plan, a checker-validated matrix,
executed cases with evidence, a finding register with severity and retest
status, an HSM readiness review when in scope, detection coverage results and
independent reviewer sign-off. Negative results and limitations are part of
the package because they bound the confidence of the conclusion.
