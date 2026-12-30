# Lab Toolchain and Bench Setup

Record exact tool, adapter and firmware versions in the assessment plan. The
commands below are common interface examples; adapt names and options to the
lab equipment and verify behavior on a virtual bus first.

## Virtual CAN laboratory

```sh
ip link add dev vcan0 type vcan
ip link set vcan0 mtu 72
candump -L vcan0
cansend vcan0 123#1122334455667788
```

Use a virtual bus for rehearsing scripts, parser logic and evidence capture.
Move to physical CAN only after the bench wiring, termination and power are
checked.

## Real CAN and CAN FD capture

- Sniffing replay: `candump -L can0 > baseline.log`,
  `canplayer -I stimulus.log` (authorized bus only).
- Interactive inspection: `cansniffer -f can0`, `candump -d can0` for DBC
  decoding when a DBC is available.
- Statistics and errors: `ip -details -statistics link show can0`.
- Python tooling: `python-can` `Bus`, `Message` and listeners; `cantools`
  for DBC encode/decode and signal range validation.

Confirm bitrate, sample point and CAN FD data phase timing against the target
specification. An incorrect timing setup produces misleading errors and can
disturb the bench.

## Diagnostic tooling

- ISO-TP transport with `can-isotp` or an equivalent stack.
- UDS request scripts with strict request/response matching and positive
  response suppression handling where applicable.
- Scapy Automotive layers for controlled packet construction and parsing when
  installed; always pin the version and review generated packets.
- Capture the entire request, response, timing and negative response code for
  each case. Save a machine-readable trace alongside the report excerpt.

## Boot, firmware and debug interfaces

- Boot mode entry, flash readback and recovery through the ECU vendor flow.
- Logic analyzer captures for boot pins, reset, UART and debug traces.
- When physical extraction, JTAG/SWD or glitching is required, hand the scope
  to `axiom-hardware-security` and reference its authorization and device
  plan.

## RF, GNSS and EV charging benches

- RF entry: shielded enclosure, calibrated attenuator, SDR or signal generator,
  spectrum monitor and interlock. Verify leakage before intentional emission.
- GNSS: simulator inside a shield, monitor antenna output and confirm no
  external radiation. Record simulated truth, receiver output and timing.
- EV charging: isolated charger simulator or EVSE test rig, PLC tap, TLS
  inspection with bench-only certificates, and a clear high-voltage boundary.

## Safety and evidence hygiene

- Use a current-limited supply and a physical emergency stop.
- Label every cable and capture timestamp against a single clock source.
- Store raw evidence in the secure evidence store; hash before analysis.
- Redact credentials, tokens, keys and customer identifiers from report
  excerpts. Destroy temporary secret copies during cleanup.
