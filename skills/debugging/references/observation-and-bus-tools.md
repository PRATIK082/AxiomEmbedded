# Observation and Bus Tools

Original AxiomEmbedded guidance for subgroup SG-OBSERVE. Capture bounded,
timestamped evidence and separate physical-layer problems from protocol and
application behavior before drawing conclusions.

## Serial and terminal

| Tool family | Actions | Checks | Evidence |
|---|---|---|---|
| Serial terminal / pyserial | scan ports, monitor, send, hex view, log, multiplex session | baud, data bits, parity, stop bits, flow control, voltage | raw or hex log with timestamps |
| SSH / local session | execute, stream, attach, capture session | host identity, user, working directory | command transcript and exit codes |
| Logic analyzer / sigrok | trigger and sample pins | probe voltage, sampling rate, thresholds | capture file with channel map |

Serial garbage triage: confirm voltage level and ground before connecting; check
baud rate and UART clock accuracy; check parity/framing and inversion; check
flow control and buffer overrun; capture raw bytes before decoding text.

## Trace and instrumentation

- Use RTT, SWO, ITM, ETM or semihosting only after configuring pins, clocks,
  DMA/buffers and identifying buffer overflow behavior.
- Record trace buffer size, timestamp resolution, overflow flags and whether
  instrumentation perturbs timing.
- Prefer event timestamps and sequence counters over verbose printf in timing
  sensitive paths.
- For logic analyzer captures record probe attenuation, sample rate, trigger
  condition and physical channel mapping.

## CAN and CAN-FD

| Step | Commands or tools | What to record |
|---|---|---|
| Discover interface | SocketCAN interface list, adapter tool, python-can config | adapter, bitrate, sample point, CAN-FD data timing |
| Check physical layer | termination (120 ohm at ends), wiring, scope, ground | termination resistance, signal shape, error frames |
| Monitor | candump / can-utils, python-can listener, analyzer tool | raw frames, timestamps, interface state |
| Send/test | cansend or bounded python-can frame generator | payload, ID, DLC, rate and exact command |
| Log and decode | ASC/BLF logging, DBC decode tools | raw log hash, DBC version/hash, decoded output |
| Analyze | error counters, bus-off/error-passive transitions | error count delta and time correlation |

Never connect to an authorized bench bus without confirming termination and
that test traffic cannot affect unrelated nodes. For live/vehicle bus access
stop and require authorized scope.

## Ethernet and IP

- Discover interface, link speed and IP configuration before capture.
- Capture with tshark/tcpdump using a bounded filter and duration; record
  interface, filter, snaplen and timestamp source.
- Use ping/traceroute for reachability path, then inspect TCP/UDP/ICMP or
  industrial protocol exchanges (Modbus TCP, EtherNet/IP) with a protocol
  decoder when applicable.
- Compare capture time with device log time; record clock offset.
- Keep pcap/pcapng hash and packet count in the evidence index.

## I2C, SPI and other buses

- Confirm voltage levels, pull-ups, chip select, clock polarity/phase and
  sampling rate before decoding.
- Correlate logic capture with device timestamps and protocol decoder output.
- Record bus errors, ACK/NACK and timing margins; do not decode before
  validating electrical levels.

## Evidence discipline

- Bound every capture by duration, frame count or buffer size.
- Hash raw captures before analysis; keep raw and decoded artifacts separate.
- Redact credentials, identifiers and personal data before sharing.
