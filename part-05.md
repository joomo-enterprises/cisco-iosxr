---
title: "Inside IOS XR: Two Planes, One Defect Number"
slug: cisco-iosxr-part-05-inside-ios-xr
topic: network-hardware
part: 5
status: draft
---

# Part 5 — Inside IOS XR: Two Planes, One Defect Number

![Inside the router](images/part5-engine.jpg)

*IOS XR is a distributed operating system disguised as a router. Understanding where a bug lives means understanding the route processor, the line card, and the database between them.*

## The architecture

Three pieces matter.

**The route processor (RP).** It runs the control plane: BGP, OSPF, IS-IS, MPLS signalling, and the configuration database. On high-end chassis there are two RPs, one active and one standby, so a failure can switch over without dropping sessions — if the software supports it.

**The line cards.** Each has its own CPU and forwarding ASIC. Line cards hold the forwarding table, the queues and the local counters. They are not dumb: a line card runs an image, has processes, and can reload independently.

**The middle.** IOS XR keeps a system database — the configuration and operational state that both planes read — and a two-stage forwarding model where the RP computes routes and the line card installs them. The configuration model is commit-based: changes are staged, validated, and applied as a transaction. That is why a bad policy can be rejected before it takes effect, and why a bug in the validation path is more interesting than a syntax error.

NX-OS is architecturally different: a Linux kernel with user-space processes, a supervisor, and line cards joined by a fabric. It has its own high-availability model (ISSU, vPC) and its own defect history. The comparison is useful because the same vendor, the same release discipline and the same closed-source model produce both.

## The CSC defect process

Cisco tracks defects under identifiers like **CSCwd53591**, **CSCvr57551** and **CSCvx38752**. The format is CSC, two letters, five digits — an artefact of the internal bug tool, not a severity code. Each record carries a severity, an affected release list, a first-fixed release, and sometimes a SMU (Software Maintenance Upgrade) for a specific train.

The process is the problem:

- **Visibility is gated.** The Bug Search Tool requires a service contract. Without one, you cannot read the record, confirm the affected versions, or see whether a fix exists.
- **Fixes are per-train.** A defect fixed in one release train is not automatically fixed in another. The "first fixed" field is a matrix, not a version number.
- **SMUs are targeted.** A SMU patches one defect on one train. It is not a general upgrade, and stacking SMUs has its own compatibility rules.
- **Severity is vendor-assigned.** A watchdog reload on a core router can be severity 3 in the database and severity 1 in your network.

This is why the corpus could not verify patch status, and why it scored the uncertainty rather than the exploitability. The gap is structural: the vendor's disclosure model is contract-gated, not the researcher's diligence.

## What the architecture means for a bug

A defect in the RP's access-control layer reaches the configuration database. A defect in a line card's resource handling reaches the forwarding path. A defect in the commit engine reaches everything, because everything is configured through it.

That is also why "reboot it and see" is such a bad diagnostic on a core router: a reload clears the symptom, switches to the standby RP, and destroys the evidence — the core dumps, the process state, the memory trend that would have told you which plane was failing.

## The one useful habit

Record the exact image name, the SMU list and the package inventory of every device, and keep it current. `show version`, `show install active`, `show install committed` on IOS XR; `show version`, `show install all status` on NX-OS. Without that inventory, every advisory conversation starts with "it depends" and ends with a maintenance window you cannot justify.

**Next: Part 6 — the smaller failures first: watchdog reloads, kernel panics and the memory leak that takes ninety days.**