---
title: "One Advisory, Many Trains: The Version Sprawl"
slug: cisco-iosxr-part-08-one-advisory-many-trains
topic: network-hardware
part: 8
status: draft
---

# Part 8 — One Advisory, Many Trains: The Version Sprawl

![The version matrix](images/part8-versions.jpg)

*The advisory is one document. The fix is a matrix: every release train, every platform, every SMU combination. There is no single version to upgrade to.*

## Why "just patch" is not a plan

IOS XR is released in trains — long-lived branches that receive fixes on their own schedule. A train exists because a carrier qualified it, built a change process around it, and cannot move every router in a maintenance window. Hardware support, feature parity and SMU compatibility differ between trains.

So when Cisco publishes a hardening release, the honest answer to "which version fixes this?" is: **it depends which train you are on, and the advisory's per-version table is the only authority.** The corpus states the patch state as **per-version**, and it could not retrieve the matrix because the Bug Search Tool is contract-gated.

## What the matrix has to contain

For every device, one row:

| Field | Where it comes from | Why it matters |
|---|---|---|
| Platform | Inventory | Not every fix ships for every chassis |
| Train | `show version` | Fixes are per-train |
| Exact image | `show version` | A train has many builds |
| Active packages | `show install active` | SMUs change the effective version |
| Committed packages | `show install committed` | Survives reload; active may not |
| Advisory status | Cisco advisory | Affected / not affected / fixed |
| First fixed release | Bug Search Tool | The only "upgrade to" answer |
| SMU available | Bug Search Tool | For trains that will not take a new image |
| Support state | Cisco EoL matrix | An unfixed train out of support is the real risk |
| Decision | Your change board | Upgrade, SMU, compensate, or accept |

The table is deliberately boring. That is the point: patch state on a closed-source platform is an inventory problem before it is a security problem.

## The three states a device can be in

1. **Fixed in a release you can install.** The clean case. Qualify the image, schedule the window, verify the package list after reload.
2. **Fixed only by SMU on your train.** Common on long-lived carrier trains. SMUs are targeted, stack in a defined order, and must be re-applied or folded into the next image. Record them; an unrecorded SMU is a future outage.
3. **Not fixed on your train, and no SMU.** The uncomfortable case. The options are: move train, compensate with the controls in Part 10, or accept the risk in writing. "Wait for the next release" is not a control.

## What the September 2026 release is, and is not

It is a **baseline**: an image that contains the hardening fixes for the versions Cisco built it from. It is not a universal fix. A device on an older train does not become fixed because the September image exists; it becomes fixed when that train gets its own build, SMU, or an upgrade.

The corpus records that it could not determine whether SMUs exist for versions outside the hardening image. That is an open question to take to the account team, not a gap to fill with optimism.

## The sprawl is the vulnerability

A network with forty routers on six trains and a dozen SMU combinations cannot answer "are we affected?" quickly. That latency — not the CWE — is what turns a vendor advisory into a month of exposure.

The fix is procedural: one inventory, one owner, one matrix, reviewed on every advisory. Part 10 ships the template. The next part walks what an attacker does with the window.

**Next: Part 9 — from a read-only account to a rewritten routing table: the chain, and why it is silent.**