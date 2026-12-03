---
title: "Thirty-Nine Million Devices, One Vendor"
slug: cisco-iosxr-part-02-thirty-nine-million-devices
topic: network-hardware
part: 2
status: draft
---

# Part 2 — Thirty-Nine Million Devices, One Vendor

![The installed base](images/part2-userbase.jpg)

*Cisco counts 39 million networking devices on its platform and a billion clients connecting every month. IOS XR is the slice of that estate that carries other networks' traffic.*

## The numbers, with their sources

The corpus records Cisco's own platform figures: **39 million networking devices** connected to its platform, and **1 billion clients** connecting monthly. For market position it cites **IDC at 28.7% of Ethernet switch revenue** and **Synergy at roughly 42% of service-provider routing**.

Those are vendor and analyst numbers, not audited counts, and they measure different things — devices, clients, revenue share. Read them as scale indicators, not as a census. The point they support is simple: Cisco is not a niche vendor, and IOS XR is not a niche product inside it.

## Who actually runs it

IOS XR lives in four places:

- **Tier-1 and tier-2 carriers.** Transit and peering edges, mobile backhaul, broadband network gateways. These routers hold the full Internet table — roughly a million IPv4 prefixes plus IPv6 — and the policy that decides which customer reaches which destination.
- **Internet exchanges and route-server operators.** A single XR device may peer with hundreds of networks.
- **Cloud and content networks.** Private WAN backbones and the edge that connects a content provider to carriers.
- **Large enterprises and public-sector networks.** Organisations big enough to run their own transit or a multi-country WAN.

NX-OS covers the other half of the estate: data-centre leaf-and-spine, campus cores, and storage fabrics. The failure modes differ — a Nexus switch is usually one tenant's problem — but the operating model is the same: closed images, version matrices, contract-gated defect visibility.

## Position is the risk

The important property is not the device count. It is where the device sits.

An IOS XR router at the edge of a service provider holds the **full Internet routing table** and the policy that decides which customers reach which destinations. Compromise is not "one device down". It is **attacker-writable routing policy at carrier scale**: the ability to steer, blackhole or intercept traffic for every prefix that router serves, and to inject routes into the IGP and BGP domains around it.

A single misconfigured route-policy on a route reflector can be worse than a compromised server. The reflector does not forward the traffic itself; it tells hundreds of other routers where the traffic should go.

## What a bad day looks like

Three scenarios, in ascending order of pain:

1. **One PE router reloads.** Every BGP session on it drops, peers reconverge, traffic shifts to whatever redundancy exists. Minutes of suboptimal routing, maybe a few prefixes blackholed.
2. **A route reflector panics.** Every client of that reflector loses its BGP session at once. The domain reconverges from scratch. If the trigger persists, the reflector flaps and the domain never stabilises.
3. **Policy is changed by someone who should not have been able to change it.** Nothing crashes. The network simply begins behaving as the attacker wishes — and because the change looks like a routing decision, it can survive for months.

## Why the estate is hard to see

Inventories lag. Devices are acquired, merged, lab-spared and re-racked. A router that was decommissioned in the spreadsheet can still be passing traffic. Licences and support contracts expire quietly, and with them access to the bug database that says whether a given image is affected.

That is the structural problem behind this series. The vulnerability is not exotic; the difficulty is knowing which of your devices runs which image, and what the vendor has fixed in it. Part 8 builds the matrix. Part 10 turns it into an operating routine.

**Next: Part 3 — what a core router actually does: the full table, the policy, and the services riding on top.**