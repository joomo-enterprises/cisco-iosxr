#!/usr/bin/env python3
"""mem-trend.py — turn a series of IOS XR `show processes memory` snapshots into
a per-process memory trend, and flag monotonic growth (the leak signature).

Operator control; not a vendor patch.

Usage:
    ./mem-trend.py snapshots/*.txt
    ./mem-trend.py --threshold 15 --min-days 7 snaps/day-*.txt
    ./mem-trend.py --csv trend.csv snapshots/*.txt

Input format: the output of `show processes memory` saved to a file, one
snapshot per file. IOS XR columns are expected:
    JID  PID  Pri  Name  MaxUsed  Held  Alloc  Freed
NX-OS numeric tables are accepted on a best-effort basis (keyed by PID).

Exit codes: 0 no flags, 2 growth flagged, 3 input error.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from datetime import datetime
from pathlib import Path

MEM_RE = re.compile(r"^(\d+[KMG]?)$", re.I)
# JID PID Pri Name MaxUsed Held Alloc Freed
ROW_XR = re.compile(
    r"^(\d+)\s+(\d+)\s+(\d+)\s+(.+?)\s+(\d+[KMGT]?)\s+(\d+[KMGT]?)\s+(\d+[KMGT]?)\s+(\d+[KMGT]?)\s*$",
    re.I,
)
# PID + four numeric columns (NX-OS style, no name)
ROW_NUM = re.compile(
    r"^(\d+)\s+(\d+[KMGT]?)\s+(\d+[KMGT]?)\s+(\d+[KMGT]?)(?:\s+(\d+[KMGT]?))?\s*$",
    re.I,
)

UNITS = {"": 1, "K": 1024, "M": 1024 ** 2, "G": 1024 ** 3, "T": 1024 ** 4}


def to_bytes(token: str) -> int | None:
    token = token.strip().rstrip(",")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([KMGT]?)", token, re.I)
    if not m:
        return None
    return int(float(m.group(1)) * UNITS[m.group(2).upper()])


def parse_snapshot(path: Path) -> dict[str, dict]:
    procs: dict[str, dict] = {}
    in_table = False
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        low = line.lower()
        if "name" in low and ("held" in low or "maxused" in low or "max used" in low):
            in_table = True
            continue
        if not in_table:
            continue
        m = ROW_XR.match(line.strip())
        if m and m.group(4).lower() not in {"name", "process"}:
            name = m.group(4).strip()
            held = to_bytes(m.group(6))  # Held is the second memory column
            if held is not None:
                key = name or f"pid-{m.group(2)}"
                procs[key] = {"pid": m.group(2), "held": held}
            continue
        if line.strip().startswith(("JID", "PID", "-")):
            continue
        m = ROW_NUM.match(line.strip())
        if m:
            held = to_bytes(m.group(3))
            if held is not None:
                procs[f"pid-{m.group(1)}"] = {"pid": m.group(1), "held": held}
    return procs


def snapshot_time(path: Path) -> datetime:
    return datetime.fromtimestamp(path.stat().st_mtime)


def main() -> int:
    ap = argparse.ArgumentParser(description="Flag monotonic memory growth in IOS XR snapshots.")
    ap.add_argument("snapshots", nargs="+", help="snapshot files, oldest first (or sorted by mtime)")
    ap.add_argument("--threshold", type=float, default=20.0,
                    help="percent growth over the window to flag (default 20)")
    ap.add_argument("--min-days", type=float, default=3.0,
                    help="minimum window length in days to judge (default 3)")
    ap.add_argument("--csv", help="write per-process trend to this CSV")
    args = ap.parse_args()

    paths = [Path(p) for p in args.snapshots]
    for p in paths:
        if not p.is_file():
            print(f"error: no such file: {p}", file=sys.stderr)
            return 3

    snaps = []
    for p in paths:
        procs = parse_snapshot(p)
        if not procs:
            print(f"warning: no process rows parsed from {p}", file=sys.stderr)
        snaps.append((snapshot_time(p), p, procs))

    if len(snaps) < 2:
        print("error: need at least two snapshots", file=sys.stderr)
        return 3

    snaps.sort(key=lambda s: s[0])
    first_t, last_t = snaps[0][0], snaps[-1][0]
    days = max((last_t - first_t).total_seconds() / 86400.0, 0.0)
    if days < args.min_days:
        print(f"note: window is {days:.1f} days (< {args.min_days}); "
              "growth rates are noisy", file=sys.stderr)

    keys = set(snaps[0][2])
    for _, _, procs in snaps[1:]:
        keys &= set(procs)

    rows = []
    flagged = 0
    for key in sorted(keys):
        series = [procs[key]["held"] for _, _, procs in snaps]
        base, last = series[0], series[-1]
        if base <= 0:
            continue
        growth = (last - base) / base * 100.0
        increases = sum(1 for a, b in zip(series, series[1:]) if b > a)
        intervals = len(series) - 1
        monotonic = intervals > 0 and increases / intervals >= 0.8
        per_day = growth / days if days > 0 else 0.0
        flag = monotonic and growth >= args.threshold
        if flag:
            flagged += 1
        rows.append({
            "process": key,
            "pid": snaps[-1][2][key].get("pid", ""),
            "first_bytes": base,
            "last_bytes": last,
            "growth_pct": round(growth, 2),
            "growth_pct_per_day": round(per_day, 3),
            "increases": increases,
            "intervals": intervals,
            "monotonic": monotonic,
            "flag": "LEAK?" if flag else "",
        })

    rows.sort(key=lambda r: r["growth_pct"], reverse=True)

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else
                               ["process", "pid", "first_bytes", "last_bytes",
                                "growth_pct", "growth_pct_per_day", "increases",
                                "intervals", "monotonic", "flag"])
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {args.csv} ({len(rows)} processes)")

    print(f"window: {snaps[0][1].name} -> {snaps[-1][1].name}  "
          f"({days:.1f} days, {len(snaps)} snapshots)")
    print(f"{'process':32} {'first':>10} {'last':>10} {'growth':>8} {'/day':>7}  flag")
    for r in rows[:20]:
        print(f"{r['process'][:32]:32} {r['first_bytes']:>10} {r['last_bytes']:>10} "
              f"{r['growth_pct']:>7.1f}% {r['growth_pct_per_day']:>6.2f}%  {r['flag']}")

    if flagged:
        print(f"\nFLAGGED {flagged} process(es): monotonic growth >= {args.threshold}% "
              f"across {days:.1f} days. Correlate with the post-reload baseline, "
              "not just the first snapshot.")
        return 2

    print(f"\nNo monotonic growth >= {args.threshold}% in processes present in every snapshot.")
    return 0


if __name__ == "__main__":
    sys.exit(main())