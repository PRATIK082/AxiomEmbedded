# SPDX-License-Identifier: Apache-2.0
"""Decode Armv7-M fault status registers from an evidence snapshot.

The decoder reports bit facts and follow-up evidence suggestions. It never
claims a root cause: a register snapshot must be correlated with symbols,
stack frame, build image and recent code changes.
"""

from __future__ import annotations

import re
from typing import Any

MAX_WORD = 0xFFFFFFFF

# (bit, name, meaning, evidence_hint, severity_hint)
CFSR_BITS: list[tuple[int, str, str, str, str]] = [
    (0, "IACCVIOL", "Instruction access violation", "Check PC/LR and vector table entry for an unmapped or non-executable address.", "high"),
    (1, "DACCVIOL", "Data access violation", "Check the faulting data address and MPU region permissions.", "high"),
    (3, "MUNSTKERR", "MemManage fault while unstacking on exception return", "Inspect the exception frame and stack pointer restoration path.", "high"),
    (4, "MSTKERR", "MemManage fault while stacking on exception entry", "Check stack limits, PSP/MSP alignment and stack guard memory.", "high"),
    (5, "MLSPERR", "MemManage fault during lazy floating-point state save", "Check FP context stacking and stack headroom for extended frame.", "high"),
    (7, "MMARVALID", "MMFAR contains a valid fault address", "Capture MMFAR and map it to a symbol or memory region.", "info"),
    (8, "IBUSERR", "Instruction bus error", "Check instruction fetch address, flash wait states and image integrity.", "high"),
    (9, "PRECISERR", "Precise data bus error", "Read BFAR, identify the accessed peripheral or memory region, and check clocks/power.", "high"),
    (10, "IMPRECISERR", "Imprecise data bus error", "Treat BFAR as unreliable; use write buffers, DSB or bus trace to locate the store.", "medium"),
    (11, "UNSTKERR", "Bus fault while unstacking on exception return", "Inspect the stacked frame and stack pointer before exception return.", "high"),
    (12, "STKERR", "Bus fault while stacking on exception entry", "Check stack pointer validity and RAM availability before the exception.", "high"),
    (13, "LSPERR", "Bus fault during lazy floating-point state save", "Check extended stack frame placement and FP lazy stacking configuration.", "high"),
    (15, "BFARVALID", "BFAR contains a valid fault address", "Capture BFAR and compare against the memory map and peripheral base addresses.", "info"),
    (16, "UNDEFINSTR", "Undefined instruction", "Map the stacked PC to source/assembly and check for corrupted control flow or unsupported instruction.", "high"),
    (17, "INVSTATE", "Invalid processor state (for example cleared Thumb bit)", "Inspect stacked xPSR T-bit and function pointer call path.", "high"),
    (18, "INVPC", "Invalid PC load on exception return or branch", "Inspect stacked PC/LR and EXC_RETURN value.", "high"),
    (19, "NOCP", "Coprocessor access attempted when absent or disabled", "Check FPU/co-processor enable flags and compiler target options.", "medium"),
    (24, "UNALIGNED", "Unaligned memory access", "Check packed structures, pointer casts and compiler alignment options.", "medium"),
    (25, "DIVBYZERO", "Integer divide by zero", "Locate the divide operation and validate divisor guards.", "medium"),
]

HFSR_BITS: list[tuple[int, str, str, str, str]] = [
    (1, "VECTTBL", "Bus fault on a vector table read", "Check vector table address, alignment and memory accessibility.", "high"),
    (30, "FORCED", "Configurable fault escalated to HardFault", "Inspect CFSR/HFSR for the original fault and SHCSR enable state.", "high"),
    (31, "DEBUGEVT", "Debug event entered HardFault", "Inspect debug configuration and halt-on-event settings.", "medium"),
]

SHCSR_BITS: list[tuple[int, str, str, str, str]] = [
    (0, "MEMFAULTACT", "MemManage handler is active", "Inspect exception nesting and active handler state.", "info"),
    (1, "BUSFAULTACT", "BusFault handler is active", "Inspect exception nesting and active handler state.", "info"),
    (3, "USGFAULTACT", "UsageFault handler is active", "Inspect exception nesting and active handler state.", "info"),
    (7, "SVCALLACT", "SVCall handler is active", "Inspect supervisor call path and exception nesting.", "info"),
    (8, "MONITORACT", "DebugMonitor handler is active", "Inspect debug monitor configuration.", "info"),
    (10, "PENDSVACT", "PendSV handler is active", "Inspect RTOS context switch and exception nesting.", "info"),
    (11, "SYSTICKACT", "SysTick handler is active", "Inspect tick handler duration and exception nesting.", "info"),
    (16, "MEMFAULTENA", "MemManage fault handler enabled", "If clear, MemManage faults escalate to HardFault.", "info"),
    (17, "BUSFAULTENA", "BusFault fault handler enabled", "If clear, BusFault conditions escalate to HardFault.", "info"),
    (18, "USGFAULTENA", "UsageFault handler enabled", "If clear, UsageFault conditions escalate to HardFault.", "info"),
]

REGISTER_ALIASES = {
    "cfsr": "CFSR",
    "hfsr": "HFSR",
    "mmfar": "MMFAR",
    "bfar": "BFAR",
    "shcsr": "SHCSR",
    "pc": "PC",
    "sp": "SP",
    "lr": "LR",
    "exc_return": "EXC_RETURN",
    "exc-return": "EXC_RETURN",
    "cpuid": "CPUID",
}

REGISTER_KEYS = {value: value for value in REGISTER_ALIASES.values()}

WORD_RE = re.compile(r"^\s*(?:0x([0-9a-fA-F]+)|(\d+))\s*$")
LOG_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_-]*)\s*[:=]\s*(0x[0-9a-fA-F]+|\d+)\s*$")


def _parse_word(value: Any, name: str) -> tuple[int | None, str | None]:
    if isinstance(value, bool):
        return None, f"{name}: boolean is not a register value"
    if isinstance(value, int):
        word = value
    elif isinstance(value, str):
        match = WORD_RE.match(value)
        if not match:
            return None, f"{name}: expected integer or 0x-prefixed hex value, got {value!r}"
        word = int(match.group(1), 16) if match.group(1) is not None else int(match.group(2), 10)
    else:
        return None, f"{name}: unsupported value type {type(value).__name__}"
    if word < 0 or word > MAX_WORD:
        return None, f"{name}: value 0x{word:X} outside 32-bit register range"
    return word, None


def parse_snapshot(snapshot: Any) -> tuple[dict[str, int], list[str]]:
    """Parse a mapping or log text into recognized 32-bit register values."""
    registers: dict[str, int] = {}
    errors: list[str] = []
    if isinstance(snapshot, dict):
        for raw_key, raw_value in snapshot.items():
            if not isinstance(raw_key, str):
                errors.append(f"snapshot key must be a string, got {type(raw_key).__name__}")
                continue
            key = REGISTER_ALIASES.get(raw_key.strip().lower())
            if key is None:
                continue
            word, error = _parse_word(raw_value, raw_key)
            if error:
                errors.append(error)
            elif word is not None:
                registers[key] = word
    elif isinstance(snapshot, str):
        for line in snapshot.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or stripped.startswith("//"):
                continue
            match = LOG_RE.match(stripped)
            if not match:
                continue
            key = REGISTER_ALIASES.get(match.group(1).lower())
            if key is None:
                continue
            raw = match.group(2)
            word = int(raw, 16) if raw.lower().startswith("0x") else int(raw, 10)
            if word > MAX_WORD:
                errors.append(f"{key}: value 0x{word:X} outside 32-bit register range")
            else:
                registers[key] = word
    else:
        errors.append("snapshot must be an object or a log string")
    if not errors and not registers:
        errors.append("snapshot contains no recognized fault registers or core registers")
    return registers, errors


def _decode_register(value: int, table: list[tuple[int, str, str, str, str]], register_name: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for bit, name, meaning, hint, severity in table:
        if value & (1 << bit):
            findings.append(
                {
                    "register": register_name,
                    "bit": bit,
                    "name": name,
                    "meaning": meaning,
                    "evidence_hint": hint,
                    "severity_hint": severity,
                }
            )
    return findings


def decode_fault_snapshot(snapshot: Any) -> dict[str, Any]:
    """Decode Armv7-M SCB fault registers into structured evidence."""
    registers, errors = parse_snapshot(snapshot)
    if errors:
        return {
            "status": "error",
            "errors": errors,
            "registers": {},
            "decoded": {"cfsr": [], "hfsr": [], "shcsr": []},
            "findings": [],
            "warnings": [],
            "evidence_next": [],
            "root_cause_claimed": False,
            "summary": "Fault snapshot was not decoded.",
        }

    cfsr = registers.get("CFSR", 0)
    hfsr = registers.get("HFSR", 0)
    shcsr = registers.get("SHCSR", 0)
    findings: list[dict[str, Any]] = []
    findings.extend(_decode_register(cfsr, CFSR_BITS, "CFSR"))
    findings.extend(_decode_register(hfsr, HFSR_BITS, "HFSR"))
    findings.extend(_decode_register(shcsr, SHCSR_BITS, "SHCSR"))
    names = {item["name"] for item in findings}

    warnings: list[str] = []
    if "MMARVALID" in names and registers.get("MMFAR", 0) == 0:
        warnings.append("MMARVALID is set but MMFAR is zero or absent; confirm the captured address.")
    if "BFARVALID" in names and registers.get("BFAR", 0) == 0:
        warnings.append("BFARVALID is set but BFAR is zero or absent; confirm the captured address.")
    if "PRECISERR" in names and "BFARVALID" not in names:
        warnings.append("PRECISERR is set without BFARVALID; BFAR may not hold the faulting address.")
    if "IMPRECISERR" in names and "BFARVALID" in names:
        warnings.append("IMPRECISERR is set; BFAR is not reliable for an imprecise bus fault.")
    if "FORCED" in names and not (cfsr or shcsr):
        warnings.append("HFSR.FORCED is set but CFSR/SHCSR are absent; capture configurable fault status and enable state.")
    if "MSTKERR" in names or "STKERR" in names or "UNSTKERR" in names or "MUNSTKERR" in names:
        warnings.append("Stacking/unstacking fault observed; verify SP, stack bounds, and PSP/MSP selection before exception entry.")
    if "UNDEFINSTR" in names or "INVSTATE" in names or "INVPC" in names:
        warnings.append("Control-flow/instruction fault observed; map stacked PC and LR to symbols with the matching ELF image.")
    if not findings:
        warnings.append("No known fault status bits are set; confirm the snapshot was captured before reset and from the same core.")
    if cfsr and any(name in names for name in ("DACCVIOL", "IACCVIOL", "PRECISERR", "STKERR", "UNDEFINSTR")) and "SHCSR" not in registers:
        warnings.append("SHCSR not provided; enable bits are unknown, so escalation behavior cannot be assessed.")

    evidence_next: list[str] = []
    if "PC" not in registers or "LR" not in registers:
        evidence_next.append("Capture stacked PC, LR, xPSR and SP from the fault frame.")
    if "MMARVALID" in names:
        evidence_next.append("Resolve MMFAR against the memory map, MPU regions and nearest symbols.")
    if "BFARVALID" in names:
        evidence_next.append("Resolve BFAR against peripheral base addresses, clocks and board memory map.")
    if "PRECISERR" in names:
        evidence_next.append("Inspect the instruction at stacked PC and the store/load using the faulting address.")
    if "IMPRECISERR" in names:
        evidence_next.append("Enable bus tracing or add barriers to narrow the imprecise write window.")
    if "IMPRECISERR" not in names and "PRECISERR" not in names and "IACCVIOL" not in names and "DACCVIOL" not in names:
        evidence_next.append("Correlate the stacked PC and LR with the matching ELF and source revision.")
    evidence_next.append("Capture the exact firmware build identity and confirm the snapshot matches that image.")
    evidence_next.append("Record whether a watchdog, reset or debugger halt occurred after the fault.")
    # Deduplicate while preserving order.
    evidence_next = list(dict.fromkeys(evidence_next))

    decoded = {
        "cfsr": [item["name"] for item in findings if item["register"] == "CFSR"],
        "hfsr": [item["name"] for item in findings if item["register"] == "HFSR"],
        "shcsr": [item["name"] for item in findings if item["register"] == "SHCSR"],
    }
    register_hex = {name: f"0x{value:08X}" for name, value in sorted(registers.items())}
    if findings:
        summary = f"Decoded {len(findings)} fault status bit(s) from the provided snapshot; evidence only, root cause requires code and trace correlation."
    else:
        summary = "Snapshot parsed with no known fault status bits set; collect a fresh snapshot and stack frame."
    return {
        "status": "ok",
        "registers": register_hex,
        "decoded": decoded,
        "findings": findings,
        "warnings": warnings,
        "evidence_next": evidence_next,
        "root_cause_claimed": False,
        "summary": summary,
    }
