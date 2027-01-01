"""Deterministic request router for the embedded debugging standard.

The router classifies a user request into a request type, debugging subgroups,
fault playbooks, required inputs and next actions. It never executes external
tools and never guesses project, board or probe selection. Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import sys

SUBGROUPS = {
    "build": {
        "id": "SG-BUILD",
        "title": "Compiler and toolchain",
        "role": "Project discovery, configure, build, clean, size and artifacts.",
        "tools": [
            "GCC + CMake/Ninja/Make",
            "Keil MDK",
            "EIDE",
            "IAR",
            "Clang/LLVM",
            "vendor SDK builders",
            "PlatformIO",
            "Cargo embedded",
        ],
        "reference": "references/toolchain-matrix.md",
    },
    "probe": {
        "id": "SG-PROBE",
        "title": "Debug probes and debuggers",
        "role": "Probe discovery, connect, halt/step, registers, memory, flash and trace.",
        "tools": [
            "J-Link",
            "OpenOCD",
            "probe-rs",
            "GDB/LLDB",
            "pyOCD",
            "CMSIS-DAP/DAPLink",
            "TRACE32/Keil/IAR debuggers",
        ],
        "reference": "references/probe-and-debugger-matrix.md",
    },
    "observe": {
        "id": "SG-OBSERVE",
        "title": "Serial, trace, bus and network observation",
        "role": "Bounded capture of UART, trace, CAN/CAN-FD and Ethernet evidence.",
        "tools": [
            "serial/UART terminal",
            "RTT/SWO/ITM/ETM",
            "logic analyzer/sigrok",
            "SocketCAN/can-utils/python-can",
            "tshark/pcap",
            "SSH/local session",
        ],
        "reference": "references/observation-and-bus-tools.md",
    },
    "fix": {
        "id": "SG-FIX",
        "title": "Fix, update and verification",
        "role": "Hypothesis, minimal change, controlled update and regression proof.",
        "tools": [
            "diff/minimal patch",
            "regression test",
            "artifact validator",
        ],
        "reference": "references/fault-playbooks.md",
    },
}

ROUTE_SUBGROUPS = {
    "reproduce": ["observe", "probe"],
    "diagnose": ["probe", "observe", "fix"],
    "build": ["build", "fix"],
    "observe": ["observe"],
    "fix": ["build", "probe", "observe", "fix"],
    "update": ["build", "fix"],
    "verify": ["observe", "fix"],
    "report": ["fix"],
    "boundary": [],
}

REQUIRED_INPUTS = {
    "reproduce": ["objective and failure conditions", "repository path", "target and tool context", "authorized scope", "capture window and observation point"],
    "diagnose": ["objective and observable failure", "repository path", "target, board and probe context", "authorized scope", "prior logs or reset/fault state"],
    "build": ["objective and build error", "project file or build system", "toolchain and target selection", "authorized scope", "build log"],
    "observe": ["objective and observed symptom", "interface and target context", "authorized scope", "capture window and filter limits"],
    "fix": ["objective and reproduction evidence", "repository path and revision", "target and tool context", "authorized scope", "regression or acceptance criteria"],
    "update": ["objective and migration scope", "repository path and baseline version", "toolchain and target context", "authorized scope", "rollback plan"],
    "verify": ["objective and original reproduction", "repository path and image hash", "target and tool context", "authorized scope", "regression and negative cases"],
    "report": ["objective and audience", "evidence artifacts and hashes", "repository path or revision", "authorized scope"],
    "boundary": ["authorized scope", "safety approval and constraints", "legitimate target context"],
}

NEXT_ACTIONS = {
    "reproduce": ["Record environment and build hashes.", "Select observation and probe subgroups.", "Capture a bounded baseline and exact repro rate."],
    "diagnose": ["Discover target, probe and tool versions.", "Run the matching fault playbook.", "Capture fault/reset state before any code change."],
    "build": ["Discover project files and presets without guessing.", "Capture compiler/linker versions and full build log.", "Fix the first root build error and rebuild."],
    "observe": ["Discover interface, bitrate/baud and physical layer.", "Capture bounded traffic with timestamp metadata.", "Separate physical, protocol and application faults."],
    "fix": ["Secure pre-fix evidence and minimal reproduction.", "State one hypothesis and change one variable.", "Run original repro, negative and regression checks."],
    "update": ["Build and record a known-good baseline.", "Change one toolchain/SDK component with rollback path.", "Re-verify size, timing, warnings and original repro."],
    "verify": ["Rebuild exact candidate and record image hash.", "Re-run original repro plus negative and regression checks.", "Record evidence and request independent review."],
    "report": ["Collect evidence hashes and command history.", "Complete the debug record using the template.", "Run scripts/validate.py before delivery."],
    "boundary": ["Stop work and do not touch the target.", "Request authorized scope and safety approval.", "Route legitimate work to the correct engineering skill."],
}

BOUNDARY_TERMS = [
    "bypass safety", "bypass interlock", "bypass safety interlock",
    "safety interlock", "disable interlock", "disable watchdog",
    "mains voltage", "energized power", "energized device", "high voltage live",
    "unauthorized", "jailbreak", "production fleet", "production keys",
    "steal key", "exfiltrate",
]

PLAYBOOK_TERMS = [
    ("fault", ["hardfault", "bus fault", "usage fault", "memmanage", "fault"]),
    ("reset", ["watchdog", "reset", "brownout", "power cycle", "por"]),
    ("boot", ["boot hang", "boot", "startup", "bootloop"]),
    ("memory", ["stack", "corrupt", "overflow", "memory", "heap"]),
    ("uart", ["serial", "uart", "framing", "garbage"]),
    ("can", ["can-fd", "can fd", "can ", "can-utils", "socketcan", "bus-off", "bus off", "dbc"]),
    ("timing", ["timeout", "freeze", "hang", "race", "deadlock", "peripheral", "deadline"]),
    ("update", ["ota", "update", "upgrade", "migrate", "flash", "erase", "signature", "sdk"]),
    ("build", ["compile", "build", "linker", "link error", "undefined reference", "cmake", "keil", "uvproj", "eide", "size"]),
]

PLAYBOOKS = {
    "fault": {
        "id": "fault",
        "first_checks": ["Read fault status registers and stacked frame.", "Confirm vector table, map and MPU/MMU state.", "Decode faulting instruction and backtrace with ELF symbols."],
        "stop_conditions": ["No valid symbol map", "Debug access locked", "Suspected hardware damage or heating"],
    },
    "reset": {
        "id": "reset",
        "first_checks": ["Read reset cause, watchdog and brownout flags.", "Check power rails, reset pin and boot pins.", "Correlate reset time with watchdog and load."],
        "stop_conditions": ["Unstable supply or heated component", "Unapproved power hardware changes"],
    },
    "boot": {
        "id": "boot",
        "first_checks": ["Check boot pins, clock and power-on sequence.", "Confirm image offset, entry and CRC/signature.", "Capture earliest boot trace or serial log."],
        "stop_conditions": ["Boot security lifecycle locked", "Destructive erase not authorized"],
    },
    "memory": {
        "id": "memory",
        "first_checks": ["Compare stack usage and map sections.", "Check bounds, lifetimes and ISR nesting.", "Use MPU/MMU or memory breakpoint to catch first corruption."],
        "stop_conditions": ["Unbounded invasive instrumentation changes timing", "Memory corruption touches safety data without approval"],
    },
    "uart": {
        "id": "uart",
        "first_checks": ["Confirm port, baud, data bits, parity and flow control.", "Check clock accuracy, ground and signal integrity.", "Capture raw bytes before decoding."],
        "stop_conditions": ["Unknown voltage level on UART pins", "Unapproved connection to safety interface"],
    },
    "can": {
        "id": "can",
        "first_checks": ["Check termination, bit timing, sample point and ground.", "Inspect error counters and bus-off state.", "Capture raw frames with timestamp before DBC decode."],
        "stop_conditions": ["Connecting to live vehicle or unauthorized bus", "Missing termination causing bus disturbance"],
    },
    "timing": {
        "id": "timing",
        "first_checks": ["Measure deadline, ISR latency and scheduling trace.", "Check priority inversion, locks and blocking calls.", "Compare load, tick and clock configuration."],
        "stop_conditions": ["Measurement perturbs timing beyond bounds", "Watchdog disabled without approval"],
    },
    "update": {
        "id": "update",
        "first_checks": ["Confirm baseline version, image hash and rollback path.", "Check transport, erase range, signature and version rules.", "Verify recovery path before first write."],
        "stop_conditions": ["No recovery path", "Write/erase not authorized", "Production keys or devices in scope"],
    },
    "build": {
        "id": "build",
        "first_checks": ["Discover exact project, preset, target and toolchain.", "Capture full command line and first error.", "Check versions, include paths, linker regions and flags."],
        "stop_conditions": ["Multiple ambiguous projects or presets", "Generated files would be hand-edited"],
    },
    "general": {
        "id": "general",
        "first_checks": ["Clarify observable symptom and target.", "Record environment and build hashes.", "Choose one discriminating experiment."],
        "stop_conditions": ["Scope is unsafe or unauthorized", "Target or tool context is unknown"],
    },
}


def _contains(text: str, term: str) -> bool:
    return term in text


def _playbooks_for(text: str) -> list[dict]:
    selected: list[str] = []
    for name, terms in PLAYBOOK_TERMS:
        if any(_contains(text, term) for term in terms) and name not in selected:
            selected.append(name)
    if not selected:
        selected.append("general")
    return [PLAYBOOKS[name] for name in selected]


def _request_type(text: str) -> str:
    ordered = [
        ("verify", ["verify", "regression", "prove it", "retest", "confirm fix", "acceptance"]),
        ("update", ["update", "migrate", "upgrade", "port to", "new sdk", "bump version"]),
        ("fix", ["fix ", "fix it", "patch", "resolve", "correct", "repair", "workaround"]),
        ("build", ["compile", "build", "linker", "link error", "undefined reference", "cmake", "keil", "uvproj", "eide", "makefile", "toolchain", "elf size", "firmware size"]),
        ("observe", ["serial", "uart", "can-fd", "can fd", "can bus", "ethernet", "pcap", "trace", "rtt", "swo", "itm", "logic analyzer", "bus monitor", "capture", "sniff", "network", "tshark", "dbc"]),
        ("diagnose", ["hardfault", "fault", "hang", "reset", "watchdog", "crash", "boot", "timeout", "corrupt", "bug", "diagnose", "debug", "root cause", "stack overflow", "deadlock"]),
        ("reproduce", ["reproduce", "cannot reproduce", "repro", "failing case", "reproduction"]),
        ("report", ["report", "summarize", "summary", "evidence", "root cause analysis", "rca"]),
    ]
    for name, terms in ordered:
        if any(_contains(text, term) for term in terms):
            return name
    return "diagnose"


def route(request: str) -> dict:
    """Return a deterministic debugging route for a natural-language request."""
    text = " ".join(request.lower().split())
    boundary = any(_contains(text, term) for term in BOUNDARY_TERMS)
    if boundary:
        rtype = "boundary"
    else:
        rtype = _request_type(text)
    keys = ROUTE_SUBGROUPS.get(rtype, ["fix"])
    playbooks = [PLAYBOOKS["general"]] if rtype == "boundary" else _playbooks_for(text)
    return {
        "request": request.strip(),
        "request_type": rtype,
        "subgroups": [SUBGROUPS[key] for key in keys],
        "playbooks": playbooks,
        "required_inputs": REQUIRED_INPUTS[rtype],
        "next_actions": NEXT_ACTIONS[rtype],
        "boundary_notice": (
            "Boundary: request touches unauthorized, unsafe or out-of-scope "
            "activity. Stop, obtain authorized scope and safety approval, then "
            "route legitimate debugging work through the standard workflow."
            if boundary else None
        ),
        "canonical_skill": "debugging",
        "entry_skill": "axiom-debugging-wizard",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Route an embedded debugging request.")
    parser.add_argument("request", help="Natural-language debugging request")
    parser.add_argument("--format", choices=["json", "text"], default="json")
    args = parser.parse_args()
    if not args.request.strip():
        print("error: request must not be empty", file=sys.stderr)
        return 2
    result = route(args.request)
    if args.format == "json":
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Request type: {result['request_type']}")
        print("Subgroups: " + ", ".join(s["id"] for s in result["subgroups"]))
        print("Playbooks: " + ", ".join(p["id"] for p in result["playbooks"]))
        print("Required inputs: " + "; ".join(result["required_inputs"]))
        print("Next actions: " + "; ".join(result["next_actions"]))
        if result["boundary_notice"]:
            print(result["boundary_notice"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
