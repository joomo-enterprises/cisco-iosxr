# 02 — BGP and IGP stability settings

Scope: IOS XR, with NX-OS notes. These settings do not fix the hardening
release; they bound what happens when a session, a process or a card fails.

**Operator control — not a vendor patch.** Replace AS numbers, neighbours,
prefix-set names and limits with your own.

## 1. BGP: bound what a peer can send

```
prefix-set PEER-PREFIXES
  203.0.113.0/24 le 24,
  198.51.100.0/24 le 24
end-set

route-policy PEER-IN
  if destination in PEER-PREFIXES then
    pass
  else
    drop
  endif
  if as-path-length 64 ge then
    drop
  endif
end-policy
!
router bgp 65000
 bgp graceful-restart
 bgp nsr
 bgp update-delay 300
 neighbor 192.0.2.1
  remote-as 65001
  ttl-security
  address-family ipv4 unicast
   route-policy PEER-IN in
   maximum-prefix 1000000 90 warning-only
  !
 !
!
```

- **`maximum-prefix`** caps what one peer can inject. Use `warning-only` at 90%
  until you know the legitimate count, then decide whether to shut the session.
- **`ttl-security`** (GTSM) stops off-path spoofing on directly connected
  peers. Confirm support on your release before committing.
- **`bgp nsr`** keeps sessions alive across an RP switchover without help from
  the peer. **`graceful-restart`** covers the peers that support it.
- **`update-delay`** prevents a reloaded router from dumping the full table on
  its neighbours all at once.

## 2. BGP: route-reflector specifics

```
router bgp 65000
 bgp cluster-id 192.0.2.254
 bgp graceful-restart restart-time 300
 bgp graceful-restart stalepath-time 360
 neighbor 192.0.2.10
  remote-as 65000
  update-source Loopback0
  address-family ipv4 unicast
   route-reflector-client
   maximum-prefix 2000000 95 warning-only
  !
 !
!
```

A route reflector is a shared dependency: if it panics, every client loses its
feed at once. Keep the client group small enough to reconverge, and monitor the
reflector's memory (Part 03) because it holds the largest table.

## 3. IGP: fast detection without churn

IS-IS example:

```
router isis CORE
 is-type level-2-only
 net 49.0001.0000.0000.0001.00
 log adjacency changes
 address-family ipv4 unicast
  metric-style wide
  fast-reroute per-prefix
  fast-reroute per-prefix tiebreaker srlg-disjoint
 !
 interface Loopback0
  passive
  address-family ipv4 unicast
   prefix-sid index 1
  !
 !
 interface GigabitEthernet0/0/0/0
  point-to-point
  bfd minimum-interval 300
  bfd multiplier 3
  address-family ipv4 unicast
  !
 !
!
```

OSPF equivalent: `bfd fast-detect`, `fast-reroute per-prefix`, and
`log adjacency changes detail`.

**Timer discipline.** BFD at 300 ms × 3 detects a dead link in under a second,
but it also turns a flapping optic into a routing event. Pair fast detection
with dampening at the interface level, and alert on adjacency flaps rather than
suppressing the log.

## 4. Do not enable BGP dampening by default

Route dampening punishes a peer for withdrawing and re-announcing prefixes. On
a core router, a transient upstream event can then keep a legitimate prefix
suppressed for far longer than the outage. If you need it, scope it narrowly
and measure the penalty half-life against your convergence targets.

## 5. Policy-change guardrails

```
route-policy DENY-DEFAULT
  drop
end-policy
!
router bgp 65000
 neighbor 192.0.2.1
  address-family ipv4 unicast
   route-policy DENY-DEFAULT in
  !
 !
!
```

An explicit inbound policy that drops by default is safer than an implicit
accept: a missing policy is then a visible outage rather than a silent leak.
Pair it with configuration integrity monitoring (Part 05) so the policy itself
cannot change unnoticed.

## 6. NX-OS notes

```
router bgp 65000
  graceful-restart
  neighbor 192.0.2.1
    remote-as 65001
    address-family ipv4 unicast
      maximum-prefix 1000000 threshold 90 warning-only
```

CoPP and management ACLs from Part 01 apply unchanged in intent; syntax
differs.

## 7. Verification

```
show bgp summary
show bgp neighbors 192.0.2.1
show bgp neighbor 192.0.2.1 | include "maximum|ttl|NSR|Graceful"
show isis adjacency detail
show bfd session
show route-policy PEER-IN
```

Watch the `maximum-prefix` counters after any peer change. A peer sitting at
90% is either growing legitimately or announcing more than it should.