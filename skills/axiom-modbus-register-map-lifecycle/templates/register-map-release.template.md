# Register Map Release

## Device

- name: valve-controller
- firmware_version: 2.4.0
- unit_id: 7
- transports: rtu, tcp
- rtu_settings: 19200 8E1
- tcp_port: 502

## Version

- map_version: 1.0.0
- version_register: 1
- release_date: 2026-01-10

## Allocation

| table | address_pdu | name | kind | data_type | words | access | default | min_max | safe_state | since_version |
|---|---|---|---|---|---|---|---|---|---|---|
| holding-register | 0 | device_mode | config | enum | 1 | RW | 0 | 0..3 | hold-last | 1.0.0 |
| holding-register | 1 | valve_command | actuator | u16 | 1 | RW | 0 | 0..1000 | 0 | 1.0.0 |
| holding-register | 2 | heater_duty | actuator | u16 | 1 | RW | 0 | 0..100 | 0 | 1.0.0 |
| holding-register | 3 | command_seq | command | u16 | 1 | RW | 0 | 0..65535 | 0 | 1.0.0 |
| input-register | 0 | temperature_c_x10 | measurement | s16 | 1 | R | - | - | - | 1.0.0 |
| input-register | 1 | map_version | status | u16 | 1 | R | - | - | - | 1.0.0 |
| coil | 0 | status_led | config | bool | 1 | RW | 0 | 0..1 | hold-last | 1.0.0 |

## Lint Report

- errors: 0
- warnings: 2, both dispositioned
- WARN unmarked_gap: holding register 4 left free for the next revision, owner controls
- WARN enum_incomplete: device_mode values 0..3 are the complete firmware set

## RTU Validation

- physical: RS-485 pair, termination both ends, fail-safe bias, shared reference
- framing: 19200 8E1, CRC16 low byte first, inter-frame timing recorded
- capture: rtu-suite-2026-01-10.pcapng
- exceptions: 01 unsupported function, 02 invalid address, 03 invalid value, 04 device fault
- broadcast write accepted with no response; wrong unit id silent
- response timing within the master timeout, including turnaround

## TCP Validation

- MBAP: transaction id echoed, protocol id 0, length matches the PDU, unit id mapped to the slave
- capture: tcp-suite-2026-01-10.pcapng
- split and coalesced segments reassembled; concurrent connections refused explicitly
- PDU responses identical to the RTU suite for the same requests

## Watchdog Fail-Safe

| register | device | safe_value | transition | timeout_s | recovery |
|---|---|---|---|---|---|
| 1 | valve output | 0 | linear ramp | 3 | command required |
| 2 | heater duty | 0 | immediate | 2 | manual reset |

- Hold-last is used only for configuration registers, never for actuators.
- Status exposes watchdog state, trip counter, and last valid request time.
- Hardware interlock remains independent of the fieldbus.

## Change Log

- 1.0.0 | 2026-01-10 | initial release | approver: controls-lead
