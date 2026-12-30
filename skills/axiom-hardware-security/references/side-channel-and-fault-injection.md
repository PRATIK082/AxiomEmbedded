# Side-Channel and Fault-Injection Evaluation

This skill is original AxiomEmbedded content. Side-channel and fault-injection
testing is limited to approved laboratory targets, fixtures and test budgets.
Flag every setup hazard and stop condition with the safety approver before
energizing a fixture.

## When This Scope Applies

Include this work when the protection claim mentions constant-time crypto,
masking, side-channel resistance, glitch detection, secure boot fault response
or debug-authentication fault resistance. Otherwise record the scope as not
requested and avoid speculative claims.

## Side-Channel Baseline

1. Define the target operation, secret or key type and allowed test budget.
2. Record voltage, clock, temperature, probe position and acquisition settings.
3. Capture baseline power or EM traces for a known-good operation.
4. Confirm repeatability and signal quality before analysis.
5. Run bounded leakage analysis appropriate to the claimed countermeasure and
   stop at the approved budget.
6. Record both negative and positive outcomes: no practical recovery within
   budget, or an observed leakage indicator with trace evidence.

Do not publish recovered keys in reports. Redact material and keep raw traces
in access-controlled storage with hashes.

## Fault-Injection Program

- Characterize the fixture with a sacrificial or approved target first.
- Define the allowed voltage, clock and pulse envelope, abort criteria and
  maximum iteration count in the test plan.
- Establish a normal-run baseline with no fault flags or anomalies.
- Apply bounded glitches to boot, debug authentication, signature verification
  and key handling while monitoring current, reset and tamper signals.
- Confirm safe reset and recoverability after each trial.
- Record the glitch matrix, reset logs, tamper flags and any observed bypass.
- Stop immediately if the supply exceeds limits, thermal limits are reached or
  the fixture behaves unexpectedly.

## Decision Rules

| Observation | Classification | Next action |
|---|---|---|
| No bypass and flags logged | Expected secure result | Retain evidence |
| Bypass or key recovery within budget | Security finding | Severity review and remediation |
| Device unrecoverable or unsafe | Safety stop | Escalate, do not repeat |
| Inconclusive due to fixture limits | Limitation | Record gap, do not claim pass |

## Findings and Remediation

Recommend countermeasures aligned to the observed gap: fault detectors,
redundant checks, safe reset, key diversification, masking or hiding where
claimed, rate limits, hardened debug authentication and improved telemetry.
State clearly that a bounded lab test is not a certification result.
