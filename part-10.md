---
title: "The Way Out: Patch Matrix, Hardened Plane, Watchful Ops"
slug: cisco-iosxr-part-10-the-way-out
topic: network-hardware
part: 10
status: draft
---

# Part 10 — The Way Out: Patch Matrix, Hardened Plane, Watchful Ops

![The way out](images/part10-fix.jpg)

*There is no OwlMan patch for a closed image. The remediation is an operating model: know your versions, shrink the management plane, make policy changes visible, and watch the boxes that cannot tell you they are sick.*

## The ladder

| Rung | Action | What it buys |
|---|---|---|
| 1 | **Build the per-train patch matrix** | Turns "are we affected?" into a lookup |
| 2 | **Harden the management plane** | Removes the foothold the access-control class needs |
| 3 | **AAA least privilege + command accounting** | Makes a read-only account unable to configure, and records it if it tries |
| 4 | **Configuration integrity monitoring** | Detects the policy change that is the attack |
| 5 | **Control-plane stability settings** | Bounds the blast radius of a session reset |
| 6 | **Redundancy and graceful recovery** | Converts a reload into a switchover |
| 7 | **Reload, panic and leak detection** | Shortens the time to notice |

Rungs 1 and 4 are the ones specific to this item. The rest are the baseline a carrier router should already have — which is exactly why the corpus calls the effective controls "free".

## Rung 1: the matrix

One row per device, per the template in Part 8: platform, train, exact image, active and committed packages, advisory status, first fixed release, SMU availability, support state, decision. Review it on every advisory, not once a year.

Where the Bug Search Tool is contract-gated, a column you cannot fill is the budget argument for the contract.

## Rung 2: shrink the management plane

Two controls, both in the bundle:

- **A management ACL** that permits only the operations network's source addresses and denies everything else, applied to the management interface and to any in-band interface that terminates management traffic.
- **Control-plane policing** that rate-limits BGP, SSH, SNMP and ICMP to the RP, so protocol floods cannot starve the control plane.

Management access belongs out-of-band where the platform allows it.

## Rung 3: AAA

Least privilege, no shared accounts, MFA on administrative access, TACACS+ command accounting. The accounting is the detection: a read-only role issuing a configuration command is the CWE-284 signature.

## Rung 4: configuration integrity

Hash the running configuration on a schedule, store the hash and the config, and alert on any change outside a change window. This is the primary control for the access-control class, because **policy change is the attack**. It also catches undocumented tweaks and long-standing drift.

## Rungs 5 to 7: stability and sight

- **BGP:** `maximum-prefix` per neighbour, GTSM/TTL security on directly connected peers, graceful restart and NSR, an update-delay that prevents a reload from causing a storm.
- **IGP:** BFD with sane timers, fast reroute, and adjacency-change logging.
- **Redundancy:** dual RPs with NSR, NSF for the protocols that support it, and a tested switchover.
- **Detection:** watchdog and parity events, kernel panics, process restarts, and per-process memory trends. A leak is a slope, not a threshold.

## The bundle

The accompanying `MITIGATION/` folder is the operator half of this series: management-plane hardening, BGP/IGP stability settings, watchdog and parity monitoring, a patch-tracking matrix, and detection guidance with scripts. It is **explicitly not an OwlMan code patch** — IOS XR and NX-OS are closed source, there is no diff to ship, and anyone offering you one is selling something. These are operator controls, labelled as such, to be reviewed against your own platform and release before use.

## The bottom line

The September 2026 hardening release is not a scandal. It is a mature vendor auditing a large codebase. The risk is not the CWE list; it is the gap between the advisory and your inventory — the trains you cannot confirm, the contract you did not renew, the policy change nobody hashed.

Close that gap and the residual risk is normal for a core router. Leave it open and the most consequential unmanaged risk in the estate is the device carrying everyone else's traffic.

**Next: the corpus queue continues — the next disclosure in the OwlMan programme.**