# 03 — Watchdog, parity and memory monitoring

Scope: IOS XR, with NX-OS equivalents. The point is to catch the three field
failure modes in the corpus — watchdog reloads, kernel panics and memory leaks —
before they become outages, and to preserve evidence when they happen anyway.

**Operator control — not a vendor patch.**

## 1. What to collect, and how often

| Signal | IOS XR command | Cadence |
|---|---|---|
| Watchdog state and expiry history | `show watchdog` | Daily + on reload |
| Reset reason / last reload | `show version`, `show system reset-reason` (NX-OS) | On every restart |
| Per-process memory | `show processes memory` | Daily, same time |
| System memory summary | `show memory summary` | Daily |
| Environment / alarms | `show environment`, `show alarms` | Daily |
| Log (watchdog, panic, ECC) | `show logging` | Continuous (syslog) |
| Core dumps | `show context`, `show cores` where supported | On crash |

Store the raw text, not just a graph. When a card reloads at 03:00, the
pre-reload memory snapshot is the only evidence that the process was already
sick.

## 2. Watchdog reloads

IOS XR runs watchdog timers at more than one level: a process that stops
responding can be killed, a card can be reset, and the RP can reload. The log
usually shows a watchdog expiry and little else — the reason the process blocked
is in the process state, not the watchdog message.

Triage order:

1. **Do not reload again.** A second reload destroys the state you need.
2. Capture `show logging` from before the event (syslog server is better than
   local buffers, which roll).
3. Capture `show context` / core files if the platform kept them.
4. Record the exact time, the card or RP, and every session that dropped.
5. Compare with the change calendar: a policy commit, an SMU install or an
   image upgrade within the previous 24 hours is the first hypothesis.

Recurring watchdog reloads on the same card are a hardware or image defect
until proven otherwise. Recurring reloads across cards after a policy change
are a software path.

## 3. Parity and ECC

Corrected ECC errors are normal at low rates. A rising corrected rate, or any
uncorrected error, is a hardware escalation — and on a route processor it can
present as a kernel panic rather than a clean alarm.

```
show logging | include "ECC|Parity|parity|corrected|uncorrected"
show environment all
show alarms brief
```

Alert on: any uncorrected ECC, a corrected rate above the platform's baseline,
and any parity message that repeats on the same component. Open a hardware case
with the log lines; do not let a parity trend sit behind a "known issue" label.

## 4. Memory leaks

A leak is a slope, not a threshold. A process at 60% memory that has grown
monotonically for three weeks is more dangerous than one at 80% that has been
flat since reload.

Baseline every process after a reload, then compare daily:

- Flag any process whose held memory grows more than **5% week over week** with
  no corresponding traffic growth.
- Flag any process more than **20% above its post-reload baseline**.
- Flag any process that never returns to baseline after a known transient.
- Keep at least 30 days of snapshots; a 90-day leak is invisible in a 7-day
  window.

`scripts/mem-trend.py` parses `show processes memory` snapshots into a trend
and flags monotonic growth. It is deliberately conservative: it reports, it
does not decide.

## 5. NX-OS equivalents

```
show system reset-reason
show processes memory | include "PID|Name"
show logging logfile | include "Kernel panic|watchdog|ECC"
show environment
```

`show system reset-reason` is the single most useful command after an
unexplained reload: it distinguishes a reload, a panic, a watchdog and a power
event.

## 6. The rule

Instrument first, then upgrade. A device that panics twice a month without
telemetry will panic again after the patch, and you will not know whether the
patch helped. The telemetry is what turns "it rebooted" into "the BGP process
held memory growing 2% a day and the watchdog fired at 04:12".