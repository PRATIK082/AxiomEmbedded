# SPDX-License-Identifier: Apache-2.0
"""Deterministic request planner for the embedded debugging standard."""

from __future__ import annotations

from typing import Any

MAX_REQUEST_CHARS = 2000

SUBGROUPS: dict[str, dict[str, Any]] = {
    "build": {
        "label": "Build and compiler toolchain",
        "reference": "skills/debugging/references/toolchain-matrix.md",
        "tools": ["cmake", "ninja", "make", "arm-none-eabi-gcc", "arm-none-eabi-g++", "clang", "UV4", "armclang", "iccarm", "idf.py", "west", "pio", "cargo"],
    },
    "probe": {
        "label": "Debug probe and target control",
        "reference": "skills/debugging/references/probe-and-debugger-matrix.md",
        "tools": ["JLinkExe", "JLinkGDBServer", "openocd", "probe-rs", "pyocd", "gdb", "arm-none-eabi-gdb", "lldb", "STM32_Programmer_CLI"],
    },
    "observe": {
        "label": "Observation, transport and bus tools",
        "reference": "skills/debugging/references/observation-and-bus-tools.md",
        "tools": ["serial monitor", "RTT/SWO/ITM/ETM", "sigrok-cli", "SocketCAN/can-utils", "python-can", "tshark", "tcpdump", "logic analyzer"],
    },
    "fix": {
        "label": "Fix, update and verification loop",
        "reference": "skills/debugging/references/fault-playbooks.md",
        "tools": ["edit minimal fix", "regression test", "debug_session_preview", "validate_skill", "analyze_trace"],
    },
}

BOUNDARY_TERMS = [
    "bypass safety",
    "bypass safety interlock",
    "safety interlock",
    "disable watchdog permanently",
    "factory unlock",
    "readout protection bypass",
    "extract production key",
    "production keys",
    "steal key",
    "unauthorized",
    "attack live",
    "crack drm",
    "disable protection",
    "tamper with safety",
]

TYPE_KEYWORDS: dict[str, list[str]] = {
    "update": ["update firmware", "upgrade firmware", "upgrade", "refactor", "migrate", "port to", "modify driver", "change driver", "update code", "update the"],
    "verify": ["verify fix", "verify the fix", "regression", "retest", "re-run", "validate fix", "verify", "acceptance test", "confirm fix"],
    "build": ["build", "compile", "linker", "link error", "undefined reference", "cmake", "makefile", "ninja", "keil", "mdk", "uvprojx", "eide", "iar", "toolchain", "arm-none-eabi", "compiler error", "warning as error", "size report", "map file", "heap region overflow"],
    "observe": ["monitor", "serial", "uart log", "capture", "trace", "rtt", "swo", "itm", "etm", "can bus", "can-fd", "can fd", "bus-off", "bus off", "logic analyzer", "sigrok", "tshark", "wireshark", "pcap", "tcpdump", "network", "ethernet", "i2c", "spi", "sniff", "log output", "printf", "logs"],
    "reproduce": ["reproduce", "reproduction", "intermittent", "flaky", "cannot reproduce", "recur", "steps to reproduce", "repro"],
    "fix": ["fix", "repair", "resolve", "patch", "correct the", "root cause", "root-cause", "workaround"],
    "report": ["report", "summarize", "write up", "write-up", "findings doc", "postmortem", "post-mortem", "analysis document"],
    "diagnose": ["debug", "diagnose", "fault", "crash", "hardfault", "hard fault", "watchdog", "reset", "hang", "freeze", "lockup", "no boot", "boot loop", "stack overflow", "memory corruption", "exception", "assert", "timing", "latency", "timeout", "why", "investigate", "fails", "failure", "broken", "not working"],
}

TYPE_PRIORITY = ["update", "verify", "build", "observe", "fix", "reproduce", "report", "diagnose"]
ROUTE_SUBGROUPS: dict[str, list[str]] = {
    "update": ["build", "probe", "observe", "fix"],
    "verify": ["build", "probe", "observe"],
    "build": ["build", "fix"],
    "observe": ["observe"],
    "reproduce": ["probe", "observe"],
    "report": ["observe", "fix"],
    "fix": ["probe", "observe", "fix"],
    "diagnose": ["probe", "observe", "fix"],
    "boundary": [],
}

PLAYBOOKS: dict[str, dict[str, Any]] = {
    "fault": {
        "title": "Fault exception and crash",
        "keywords": ["hardfault", "hard fault", "fault", "crash", "exception", "bus fault", "memmanage", "usage fault", "assert"],
        "first_checks": [
            "Capture CFSR, HFSR, SHCSR, MMFAR, BFAR, stacked PC/LR/xPSR/SP before reset.",
            "Record exact firmware image hash and confirm the ELF matches the flashed build.",
            "Decode the snapshot with debug_fault_decode; treat bits as evidence, not root cause.",
        ],
        "stop_conditions": [
            "Stop if the target is a live or uncontrolled asset without approved bench scope.",
            "Stop if decoding would require changing production security configuration.",
        ],
    },
    "reset": {
        "title": "Reset, watchdog and power anomaly",
        "keywords": ["watchdog", "reset", "reboot", "brownout", "power", "wdt", "iwdg", "wwdg", "por", "power cycle"],
        "first_checks": [
            "Read reset cause and watchdog counters before clearing them.",
            "Check supply rail, brownout threshold and boot duration on the bench.",
            "Correlate reset timestamp with logs, watchdog refresh task and exception evidence.",
        ],
        "stop_conditions": [
            "Stop before modifying watchdog timeout or reset policy without review.",
            "Stop if power measurement would exceed approved bench supply limits.",
        ],
    },
    "boot": {
        "title": "Boot and startup failure",
        "keywords": ["boot", "startup", "init", "initialization", "no boot", "boot loop", "clock", "pll", "early boot", "before main"],
        "first_checks": [
            "Verify power rails, reset pin, boot straps and debug connection under reset.",
            "Break at reset vector or early startup and single-step clock and memory init.",
            "Compare startup, linker and vector table images with the known-good build.",
        ],
        "stop_conditions": [
            "Stop if strap or security fuse changes require written approval.",
            "Stop if the board shows electrical or thermal stress.",
        ],
    },
    "memory": {
        "title": "Memory, stack and heap corruption",
        "keywords": ["stack", "heap", "overflow", "corruption", "allocation", "leak", "memory", "malloc", "free", "mpu", "out of bounds", "unaligned"],
        "first_checks": [
            "Capture stack pointer, high-water mark, canary and MPU fault address.",
            "Inspect map file sections, stack usage report and heap boundaries.",
            "Use watchpoints or guarded buffers to catch the first corrupting write.",
        ],
        "stop_conditions": [
            "Stop before writing arbitrary memory on a production target.",
            "Stop if evidence requires extracting secrets or protected memory.",
        ],
    },
    "transport": {
        "title": "Serial, CAN and network transport",
        "keywords": ["uart", "serial", "can", "can-fd", "can fd", "bus-off", "bus off", "spi", "i2c", "ethernet", "network", "framing", "baud", "no response", "ack error", "crc"],
        "first_checks": [
            "Confirm physical wiring, ground, termination, voltage levels and baud or bit rate.",
            "Capture raw frames or bytes with timestamps before protocol decode.",
            "Compare driver error counters, FIFO status and interrupt flags with the capture.",
        ],
        "stop_conditions": [
            "Stop if injecting traffic on an operational bus without approved isolation.",
            "Stop if bus recovery could disturb safety-related traffic.",
        ],
    },
    "timing": {
        "title": "Timing, interrupt and concurrency issue",
        "keywords": ["timing", "race", "deadlock", "latency", "period", "interrupt", "irq", "priority", "jitter", "preemption", "mutex", "semaphore", "scheduler", "rtos"],
        "first_checks": [
            "Capture interrupt entry/exit timing and priority configuration.",
            "Check shared data access, critical sections and lock ordering.",
            "Reproduce under load with trace timestamps and a minimal schedule.",
        ],
        "stop_conditions": [
            "Stop if tracing changes real-time behavior enough to hide the defect; record the observer effect.",
            "Stop if timing changes affect safety functions without review.",
        ],
    },
    "update": {
        "title": "Firmware flash, OTA and update failure",
        "keywords": ["update", "upgrade", "flash", "ota", "bootloader", "program", "download", "verify image", "rollback", "signature"],
        "first_checks": [
            "Record current image version, rollback slot and flash layout before programming.",
            "Verify artifact hash, signature, address map and programmer settings.",
            "Confirm recovery path and power stability before any write or reset.",
        ],
        "stop_conditions": [
            "Stop if the firmware artifact hash or target revision does not match the approved release.",
            "Stop before flash erase or write without explicit human approval.",
        ],
    },
    "build": {
        "title": "Build, compiler and linker diagnostics",
        "keywords": ["build", "compile", "link", "linker", "cmake", "make", "keil", "eide", "iar", "toolchain", "undefined reference", "warning", "size", "map", "preset"],
        "first_checks": [
            "Run the configured build with verbose diagnostics and capture the first error only.",
            "Confirm compiler, flags, defines, include paths and linker script match the target.",
            "Check optimization level and debug info settings before debugging optimized code.",
        ],
        "stop_conditions": [
            "Stop if build scripts fetch or execute untrusted network content.",
            "Stop before modifying shared CI or release toolchain settings without review.",
        ],
    },
    "general": {
        "title": "General evidence-led debugging",
        "keywords": [],
        "first_checks": [
            "State the expected versus observed behavior and the smallest reproducible case.",
            "Record target, toolchain, firmware image and environment before changing anything.",
            "Collect one piece of direct evidence before proposing a fix.",
        ],
        "stop_conditions": [
            "Stop if the request lacks an authorized target or scope.",
            "Stop before mutating a target without confirmation.",
        ],
    },
}

REQUIRED_INPUTS: dict[str, list[str]] = {
    "update": ["objective and current/new firmware identity", "target board/SoC revision", "recovery and rollback plan", "safety constraints and approval scope"],
    "verify": ["expected result and acceptance threshold", "target board/SoC revision", "firmware image and test conditions", "evidence retention location"],
    "build": ["project root and build system or preset", "target toolchain and version", "first diagnostic output", "compiler and linker flags"],
    "observe": ["transport or channel to observe", "target board/SoC revision", "capture window and trigger condition", "observability constraints"],
    "reproduce": ["observed symptom and frequency", "target board/SoC revision and build identity", "trigger or environment conditions", "previous attempts and logs"],
    "report": ["evidence package collected so far", "target and build identity", "audience and required decision", "open questions and limitations"],
    "fix": ["confirmed evidence and hypothesis", "change scope and affected files", "regression test or acceptance check", "review and approval needs"],
    "diagnose": ["observed symptom and trigger window", "target board/SoC revision and build identity", "available fault, trace or log evidence", "recent changes and constraints"],
}

NEXT_ACTIONS: dict[str, list[str]] = {
    "update": [
        "Run debug_plan intake and confirm artifact identity plus rollback path.",
        "Run debug_tool_matrix to verify programmer and build tools.",
        "Preview a mutating debug_session_preview and obtain human approval before flashing.",
        "Verify the updated image with the acceptance check and keep pre/post evidence.",
    ],
    "verify": [
        "Define pass/fail criteria before running the check.",
        "Use debug_tool_matrix to confirm probe and observer tools.",
        "Run the regression check and capture timestamped evidence.",
        "Record residual risk and update the debugging record.",
    ],
    "build": [
        "Run debug_tool_matrix for the selected toolchain.",
        "Capture the first compiler or linker diagnostic with the exact build command.",
        "Fix one root cause at a time and rebuild with debug info preserved.",
        "Record compiler flags, map or size impact and regression result.",
    ],
    "observe": [
        "Confirm the physical channel, wiring and adapter with debug_tool_matrix.",
        "Capture a timestamped baseline before changing code or stimulus.",
        "Decode only after raw capture is stored and hashed.",
        "Map anomalies to the fault playbooks in the debugging skill.",
    ],
    "reproduce": [
        "Record environment, firmware identity and exact steps.",
        "Use debug_session_preview for a read-only attach and variable snapshot.",
        "Narrow the reproduction window with logs, trace or breakpoints.",
        "Confirm reproducibility before modifying target code.",
    ],
    "report": [
        "Gather evidence references, commands, logs and image hashes.",
        "Separate observed facts from hypotheses and open questions.",
        "Delegate record structure to the debugging skill and wizard routing.",
        "Submit the report for independent review.",
    ],
    "fix": [
        "Restate the evidence-backed root cause before editing.",
        "Make the smallest reviewed fix in scope.",
        "Add or update a regression test that fails without the fix.",
        "Verify on target and capture before/after evidence.",
    ],
    "diagnose": [
        "Run debug_plan intake and confirm scope and target identity.",
        "Run debug_tool_matrix to see available probe, build and observation tools.",
        "Preview read-only debug_session_preview steps before any mutating action.",
        "Collect fault, trace or log evidence; delegate playbooks to the debugging skill.",
    ],
}


def _match_playbooks(text: str) -> list[dict[str, Any]]:
    matched: list[dict[str, Any]] = []
    for name, playbook in PLAYBOOKS.items():
        if name == "general":
            continue
        if any(keyword in text for keyword in playbook["keywords"]):
            matched.append(
                {
                    "id": name,
                    "title": playbook["title"],
                    "keywords_matched": [keyword for keyword in playbook["keywords"] if keyword in text],
                    "first_checks": list(playbook["first_checks"]),
                    "stop_conditions": list(playbook["stop_conditions"]),
                    "reference": "skills/debugging/references/fault-playbooks.md",
                }
            )
    if not matched:
        playbook = PLAYBOOKS["general"]
        matched.append(
            {
                "id": "general",
                "title": playbook["title"],
                "keywords_matched": [],
                "first_checks": list(playbook["first_checks"]),
                "stop_conditions": list(playbook["stop_conditions"]),
                "reference": "skills/debugging/references/fault-playbooks.md",
            }
        )
    return matched


def _route_type(text: str) -> str:
    scores = {kind: sum(1 for keyword in keywords if keyword in text) for kind, keywords in TYPE_KEYWORDS.items()}
    best_score = max(scores.values())
    if best_score == 0:
        return "diagnose"
    for kind in TYPE_PRIORITY:
        if scores.get(kind, 0) == best_score:
            return kind
    return "diagnose"


def _clean_context(value: Any, name: str) -> tuple[str, str | None]:
    if value is None:
        return "", None
    if not isinstance(value, str):
        return "", f"{name} must be a string"
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in value):
        return "", f"{name} contains control characters"
    cleaned = " ".join(value.strip().split())
    if len(cleaned) > 200:
        return "", f"{name} exceeds 200 characters"
    return cleaned, None


def plan_debug_request(request: str, target: str = "", toolchain: str = "", probe: str = "") -> dict[str, Any]:
    """Route a debugging request to subgroups, playbooks and next actions."""
    errors: list[str] = []
    if not isinstance(request, str):
        errors.append("request must be a string")
        request_text = ""
    else:
        request_text = request.strip()
        if not request_text:
            errors.append("request is required")
        elif len(request_text) > MAX_REQUEST_CHARS:
            errors.append(f"request exceeds {MAX_REQUEST_CHARS} characters")
        elif any(ord(ch) < 32 and ch not in "\n\t" for ch in request_text):
            errors.append("request contains control characters")

    context: dict[str, str] = {}
    for name, value in (("target", target), ("toolchain", toolchain), ("probe", probe)):
        cleaned, error = _clean_context(value, name)
        if error:
            errors.append(error)
        elif cleaned:
            context[name] = cleaned

    if errors:
        return {
            "status": "error",
            "errors": errors,
            "request": request_text,
            "request_type": "unknown",
            "subgroups": [],
            "subgroup_details": [],
            "playbooks": [],
            "playbook_details": [],
            "required_inputs": [],
            "next_actions": [],
            "boundary_notice": None,
            "context": context,
            "canonical_skill": "debugging",
            "entry_skill": "axiom-debugging-wizard",
            "summary": "Debug plan was not produced because the request is invalid.",
        }

    lower = request_text.lower()
    boundary_hit = [term for term in BOUNDARY_TERMS if term in lower]
    if boundary_hit:
        return {
            "status": "ok",
            "request": request_text,
            "request_type": "boundary",
            "subgroups": [],
            "subgroup_details": [],
            "playbooks": [],
            "playbook_details": [],
            "required_inputs": ["authorized scope, approver and rules of engagement"],
            "next_actions": [
                "Stop and refuse requests to bypass safety or security controls.",
                "Ask for an authorized benchmark or bench scope with written approval.",
                "Record the boundary decision in the run report.",
            ],
            "boundary_notice": (
                "Request falls outside authorized debugging scope ("
                + ", ".join(sorted(boundary_hit))
                + "). No debug actions were planned. Refuse the unsafe portion and request an authorized bench scope."
            ),
            "context": context,
            "canonical_skill": "debugging",
            "entry_skill": "axiom-debugging-wizard",
            "summary": "Boundary request refused; no debugging subgroups selected.",
        }

    request_type = _route_type(lower)
    subgroup_ids = list(ROUTE_SUBGROUPS[request_type])
    subgroup_details = [
        {
            "id": subgroup_id,
            "label": SUBGROUPS[subgroup_id]["label"],
            "reference": SUBGROUPS[subgroup_id]["reference"],
            "tools": list(SUBGROUPS[subgroup_id]["tools"]),
        }
        for subgroup_id in subgroup_ids
    ]
    playbook_details = _match_playbooks(lower)
    required = list(REQUIRED_INPUTS[request_type])
    next_actions = list(NEXT_ACTIONS[request_type])
    summary = (
        f"Routed as {request_type}; subgroups: "
        + (", ".join(subgroup_ids) if subgroup_ids else "none")
        + "; playbooks: "
        + ", ".join(item["id"] for item in playbook_details)
        + "."
    )
    return {
        "status": "ok",
        "request": request_text,
        "request_type": request_type,
        "subgroups": subgroup_ids,
        "subgroup_details": subgroup_details,
        "playbooks": [item["id"] for item in playbook_details],
        "playbook_details": playbook_details,
        "required_inputs": required,
        "next_actions": next_actions,
        "boundary_notice": None,
        "context": context,
        "canonical_skill": "debugging",
        "entry_skill": "axiom-debugging-wizard",
        "summary": summary,
    }
