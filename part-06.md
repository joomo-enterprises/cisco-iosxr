---
title: "The Smaller Failures: Watchdogs, Panics, Leaks"
slug: cisco-iosxr-part-06-the-smaller-failures
topic: network-hardware
part: 6
status: draft
---

# Part 6 — The Smaller Failures: Watchdogs, Panics, Leaks

![The field failures](images/part6-failures.jpg)

*Before the CVE set, there is the ordinary defect backlog: a watchdog that reloads a card, a kernel that panics, and a leak that only ends in an OOM ninety days later.*

## The five records

The corpus names five field-reported defects alongside the CVE set:

- **CSCwd53591 — watchdog reload.** The supervisor reboots a line card, or the route processor, when a heartbeat is missed. On a core router that is a multi-minute forwarding outage and a full BGP reconvergence.
- **CSCvz65993.** Recorded, but the corpus does not describe a mechanism. Treat it as an identifier with no public detail rather than inventing one.
- **CSCvr57551 — kernel panic.** The whole RP restarts. On a standalone router, that is the device.
- **CSCvo86286.** Recorded without a described mechanism, same caveat.
- **CSCvx38752 — memory leak.** Progressive, invisible and terminal: the process eventually runs out of memory, and because the leak is slow it is usually diagnosed long after the first occurrence.

## Why a watchdog is not a safety feature

A watchdog is a dead-man's switch: a process must check in, and if it does not, the supervisor assumes it is stuck and resets it. That is the right design for an embedded system. It is a terrible user experience on a router, because the reset is not graceful.

The sequence looks like this:

1. A line card process blocks — on a lock, a queue, or a resource it never got.
2. The heartbeat misses its deadline.
3. The supervisor reloads the card. Traffic through it drops.
4. BGP sessions on that card's interfaces reset; peers reconverge.
5. If the trigger recurs, the card reloads again, and the network flaps.

The logs show a watchdog expiry, not the reason the process blocked. That reason is in the core dump, if it was captured, and in the process state, if the card did not reset.

## Why a kernel panic is worse

A watchdog can be scoped to a card. A kernel panic in the RP is the whole control plane. Every BGP session on the device drops at once; every peer reconverges; every route reflector client loses its feed.

If the router is a route reflector, the event is domain-wide. If it is a PE, every customer behind it sees the outage. If the trigger is a traffic shape rather than a one-off, the panic repeats — the classic core-router flapping scenario that redundancy is supposed to prevent and often only masks.

## Why a leak is the quietest

A memory leak does not announce itself. RSS climbs slowly, the process survives weeks, and the first symptom is an allocation failure at an inconvenient hour. On a device with 90-day uptime, the leak is invisible in a one-week lab test — which is exactly why the corpus lists it as a field defect rather than a lab finding.

The operational control is a trend line, not a threshold. Plot per-process memory daily, alert on monotonic growth, and treat a process that never returns to its post-reload baseline as a candidate.

## The common thread

All five defects are the operational face of the same codebase the CVE set was found in. A hardening release that fixes access control, resource lifetime and arithmetic does not prove these five are fixed; they are separate records with separate first-fixed releases.

That is the point of listing them before the CVE. The dramatic bug is not the one that takes your network down most often. The watchdog reload and the leak are.

**Next: Part 7 — the first and most fundamental flaw: CVE-2026-20274 and the three weakness families.**