# Detection and Anti-Tamper Review

This skill is original AxiomEmbedded content. Every executed test case maps
to a detection signal or an explicit gap so blue teams can tune monitoring.

## Detection Sources

- Debug unlock attempts and lifecycle state changes.
- Readout protection violations and memory access anomalies.
- Boot signature failures, rollback attempts and recovery events.
- HSM lifecycle errors, unauthorized commands and key access denials.
- Voltage, clock and reset anomalies; tamper switch and mesh events.
- Wireless pairing denials, replay indicators and rate-limit events.
- Update rejection events and unsigned manifest attempts.

## Mapping Table

| Test category | Expected signal | Tuning notes | Gap if absent |
|---|---|---|---|
| debug-interface | Unlock or denial event | Baseline provisioned denial rate | No lifecycle audit |
| memory-interface | Protection violation alert | Distinguish approved service reads | No memory tamper signal |
| firmware | Signature and version failure | Normal boot baseline | Silent rejection |
| hsm-secure-element | Lifecycle and command denial | HSM event export delay | No HSM audit trail |
| side-channel | Lab log only | Not a product detection claim | Note as limitation |
| fault-injection | Fault flag and safe reset | Voltage and clock monitor thresholds | No glitch visibility |
| rfid-nfc-wireless | Pairing and replay alert | Normal pairing scope | No pairing anomaly alert |
| ota-update | Update rejection event | Separate bad signature from rollback | No downgrade visibility |
| detection-anti-tamper | Alert delivery and integrity | Measure latency and post-reboot persistence | Logs lost on reset |

## Anti-Tamper Evaluation

1. Verify normal operation produces no false tamper alerts and heartbeats
   arrive.
2. Trigger mapped debug, protection, boot, HSM and glitch events.
3. Measure alert coverage, timing, event fields and log integrity.
4. Reboot the device and confirm events survive or forward reliably.
5. Confirm alerts cannot be cleared without authorization and that sensitive
   values are not logged.

## Remediation Guidance

Recommend persistent tamper counters, protected event journals, authenticated
telemetry export, alert rate limits, documented triage fields and retest
criteria. Record detection gaps as findings or limitations, not as passes.
