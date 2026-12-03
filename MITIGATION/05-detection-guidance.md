# 05 — Detection guidance

Four things are worth alerting on, in descending order of consequence:

1. A **policy change** you did not authorise — silent, and the actual attack.
2. A **reload or switchover** you did not schedule.
3. A **kernel panic** — loud, but often only in a log nobody reads.
4. A **memory leak** — quiet until it is an outage.

**Operator control — not a vendor patch.**

## 1. Silent policy change (the primary control)

The access-control class needs a configuration change to become traffic
steering. Detect the change, not the packet.

| Signal | Source | Threshold / rule |
|---|---|---|
| Running-config hash differs from baseline | `scripts/config-integrity.sh` | Any change outside a window |
| Config change by a read-only role | TACACS+ command accounting | Any config-mode command |
| Commit by an account outside the change ticket | AAA + syslog | Correlate account, time, ticket |
| Prefix withdrawn with session still up | Looking glass / BMP / route monitor | Any unexplained disappearance |
| Next-hop or local-pref change | Route monitor / config diff | Any change with no ticket |

**Why it works:** a policy change is a file edit. The file can be hashed, the
editor can be logged, and the commit can be tied to a ticket. None of that
requires inspecting packets.

**False positives:** automation that rewrites policy on a schedule, drift
remediation tools, and emergency changes made without tickets. Fix the process,
not the alert — an alert everyone ignores is worse than no alert.

## 2. Reloads and switchovers

| Signal | Where | Notes |
|---|---|---|
| Uptime reset | SNMP `sysUpTime`, `show version` | Any reset not in the change calendar |
| `watchdog` in syslog | `show logging`, remote syslog | Include the card/RP identifier |
| `%PKT_INFRA-…RELOAD` style messages | Syslog | Platform-specific; match on `reload`, `reset`, `restart` |
| RP switchover | `show redundancy`, syslog | NSR should keep sessions; verify it did |
| BGP session drop on all peers at once | BGP syslog / monitoring | Device event, not a routing event |

Alert on **absence** as well as events: a router that stops exporting telemetry
is a router that may be down. The same lesson appears in the Cumulus series —
the silence is the signal.

## 3. Kernel panics

| Signal | Where |
|---|---|
| `Kernel panic` / `panic` string | Syslog, crashinfo, `show logging` |
| Reset reason `panic` | NX-OS `show system reset-reason` |
| Core dump produced | `show cores`, crash directory |
| All sessions lost simultaneously + uptime reset | Monitoring correlation |

A panic that repeats with the same trigger is a software defect; one that
happens once after a power event is hardware. Record the trigger traffic shape
if you can — that is what the vendor needs, and what tells you whether a
compensating control will hold.

## 4. Memory leaks

| Signal | Where | Rule |
|---|---|---|
| Process held memory slope | `show processes memory` daily | > 5% week over week, monotonic |
| Process above baseline | Same | > 20% above post-reload baseline |
| Allocation failures | Syslog | Any `malloc`, `out of memory`, `ENOMEM` |
| Process restart without a reload | Syslog / `show processes` | Restart resets the slope — record it |

`scripts/mem-trend.py` implements the first two rules over saved snapshots.
Run it from cron on the jump host, write CSV, and graph the series.

## 5. What is silent, and cannot be alerted on

- A policy change made by an authorised account with a valid ticket and a
  plausible reason.
- A route leak that looks like a business decision.
- A slow leak below the noise floor of a process that legitimately grows.

For the first two, the control is **review**, not detection: a second pair of
eyes on policy commits, and a route monitor that a human reads. For the third,
lengthen the baseline window until the slope is visible.

## 6. Minimum viable alert set

If you can only do five things:

1. Hash the running config hourly; alert on change.
2. Alert on any uptime reset.
3. Alert on `panic` or `watchdog` in syslog.
4. Alert when a BGP session count drops by more than one at once.
5. Alert when a process exceeds 20% of its post-reload memory baseline.

Everything else is refinement.