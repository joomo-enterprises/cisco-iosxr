---
title: "From a Read-Only Account to a Rewritten Routing Table"
slug: cisco-iosxr-part-09-from-a-read-only-account
topic: network-hardware
part: 9
status: draft
---

# Part 9 — From a Read-Only Account to a Rewritten Routing Table

![The chain](images/part9-chain.jpg)

*Two chains, one device: an access-control path that ends in policy change, and an availability path that ends in reconvergence. Neither requires a payload on the wire.*

## Chain one: the access-control class

This is the chain the CWE-284 mapping implies. It is **inferred** — the corpus does not publish a PoC — but every step is a control you can test today.

1. **Foothold.** The attacker obtains a low-privilege identity: a read-only account, a management-plane service with default credentials or an unpatched web stack, or a compromised jump host with a cached credential.
2. **Boundary crossing.** They exercise an operation the privilege model should have blocked — a CLI command above their level, an API endpoint without a role check, a file read that exposes a credential.
3. **Policy change.** With configuration access, they modify a route-policy, a prefix-set, a community match, or a BGP neighbour statement. Nothing crashes.
4. **Effect.** Traffic for a chosen prefix is steered, blackholed or intercepted. The change looks like a routing decision because it *is* one.

Step 3 is why this class is worse than its CVSS often suggests. On a router, the configuration language is a traffic-manipulation primitive. There is no shellcode, no heap spray, no payload for an IDS to match.

## Chain two: the availability class

This is the chain the CWE-664 and CWE-682 mappings and the CSC defects imply.

1. **Trigger.** A specific traffic shape, a resource exhaustion sequence, or a long uptime crosses a threshold — an arithmetic bound, a leak, a stale handle.
2. **Failure.** A process crashes, a line card watchdog fires, or the RP panics.
3. **Session loss.** Every BGP session on the device drops. Peers reconverge; a route reflector's clients all lose their feed at once.
4. **Repeat.** If the trigger persists, the device flaps. Each cycle is a fresh convergence event, and the network never settles.

## The silence

The detection section of the corpus makes the key point: a successful policy change by an authorised-looking account is **silent**. Nothing crashes. Counters look normal. The network simply begins behaving as the attacker wishes.

The signatures that do exist are indirect:

- A configuration change outside a change window.
- A read-only role issuing a configuration command.
- A prefix disappearing from a looking glass while the session stays up.
- A next-hop change that no ticket explains.

None of these is a packet signature. That is why flow telemetry and NDR — the purchased control for this item — are weak here. Control-plane and management-plane bugs leave no payload to match, and a policy change that blackholes one prefix looks exactly like a routing decision.

## What the attacker actually gets

- **Steering.** Send a customer's traffic through a path they control.
- **Blackholing.** Remove a prefix from the table, or point it at a discard next-hop.
- **Interception.** Terminate traffic on a device they control, then forward it onward.
- **Route injection.** Originate prefixes that are not yours, or advertise a more-specific that wins.

At carrier scale, any one of these is a business event, not an IT event. The chain is short because the primitive is the configuration, and the configuration is the product.

**Next: Part 10 — the way out: a patch matrix, a hardened management plane, and operators who watch.**