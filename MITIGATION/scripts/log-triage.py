#!/usr/bin/env python3
"""log-triage.py — scan IOS XR / NX-OS log text for the failure signatures in
the Cisco IOS XR hardening series: watchdog reloads, kernel panics, parity/ECC
events and memory exhaustion.

Operator control; not a vendor patch.

Usage:
    ./log-triage.py show_logging.txt
    ssh netops@pe1 'show logging' | ./log-triage.py -
    ./log-triage.py --json logs/*.txt

Exit codes: 0 clean, 1 warnings only, 2 critical signature found, 3 input error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# (category, severity, compiled pattern, human note)
PATTERNS = [
    ("panic", "critical", re.compile(r"kernel\s+panic|\bpanic\b(?!\s+button)", re.I),
     "RP/kernel panic — capture core and reset reason before reloading"),
    ("watchdog", "critical", re.compile(r"watchdog", re.I),
     "watchdog expiry — card or RP reset; preserve pre-event logs"),
    ("oom", "critical", re.compile(r"out\s+of\s+memory|\bENOMEM\b|malloc\s*(?:failed|failure)|"
                                   r"memory\s+allocation\s+fail", re.I),
     "allocation failure — leak or genuine exhaustion"),
    ("parity", "warning", re.compile(r"uncorrect(?:ed|able)\s+(?:ECC|error)|"
                                     r"parity\s+error|\bECC\b", re.I),
     "parity/ECC event — hardware escalation if uncorrected or rising"),
    ("reset", "warning", re.compile(r"reset[-\s]?reason|\breload(?:ed|ing)?\b|"
                                    r"process\s+restart", re.I),
     "reset/reload — correlate with change calendar"),
    ("crash", "warning", re.compile(r"segmentation\s+fault|SIGSEGV|SIGABRT|core\s+dump", re.I),
     "process crash — core dump is the evidence"),
    ("bgp_down", "warning", re.compile(r"%ROUTING-BGP.*(?:DOWN|ADJCHANGE.*Down)|"
                                       r"neighbor.*(?:down|reset)", re.I),
     "BGP neighbour down — all-at-once implies a device event"),
]

SEV_ORDER = {"critical": 2, "warning": 1}


def scan_text(text: str, name: str) -> dict:
    findings: dict[str, dict] = {}
    lines = text.splitlines()
    for idx, line in enumerate(lines, 1):
        for cat, sev, pat, note in PATTERNS:
            if not pat.search(line):
                continue
            entry = findings.setdefault(cat, {
                "severity": sev, "note": note, "count": 0,
                "first": {"line": idx, "text": line.strip()[:300]},
                "last": {"line": idx, "text": line.strip()[:300]},
            })
            entry["count"] += 1
            entry["last"] = {"line": idx, "text": line.strip()[:300]}
    return {"source": name, "lines": len(lines), "findings": findings}


def main() -> int:
    ap = argparse.ArgumentParser(description="Triage IOS XR / NX-OS log text.")
    ap.add_argument("inputs", nargs="+", help="log files, or - for stdin")
    ap.add_argument("--json", action="store_true", help="emit JSON only")
    args = ap.parse_args()

    results = []
    for item in args.inputs:
        try:
            if item == "-":
                text = sys.stdin.read()
                name = "<stdin>"
            else:
                p = Path(item)
                text = p.read_text(encoding="utf-8", errors="replace")
                name = str(p)
        except OSError as exc:
            print(f"error: {item}: {exc}", file=sys.stderr)
            return 3
        results.append(scan_text(text, name))

    worst = 0
    for res in results:
        for entry in res["findings"].values():
            worst = max(worst, SEV_ORDER[entry["severity"]])

    if args.json:
        print(json.dumps({"results": results, "worst": worst}, indent=2))
    else:
        for res in results:
            print(f"== {res['source']} ({res['lines']} lines)")
            if not res["findings"]:
                print("   clean")
                continue
            for cat, entry in sorted(res["findings"].items(),
                                     key=lambda kv: (-SEV_ORDER[kv[1]["severity"]], kv[0])):
                print(f"   [{entry['severity']:8}] {cat:9} x{entry['count']:<4} "
                      f"line {entry['first']['line']}: {entry['first']['text'][:120]}")
                print(f"              {entry['note']}")

    if worst >= 2:
        return 2
    if worst == 1:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())