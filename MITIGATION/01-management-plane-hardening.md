# 01 — Management-plane hardening

Scope: IOS XR (ASR 9000 / NCS / CRS) with NX-OS equivalents noted. The goal is
to make the control plane reachable only from the operations network, and to
make every administrative action attributable.

**Operator control — not a vendor patch.** Review every address and rate.

## 1. Out-of-band management

Put management on `MgmtEth` (IOS XR) or `mgmt0` (NX-OS) in a dedicated VRF, and
do not terminate SSH, SNMP or NETCONF on transit interfaces.

```
vrf MANAGEMENT
 address-family ipv4 unicast
!
interface MgmtEth0/RP0/CPU0/0
 vrf MANAGEMENT
 ipv4 address 192.0.2.10 255.255.255.0
 no shutdown
!
```

NX-OS:

```
vrf context MANAGEMENT
interface mgmt0
  vrf member MANAGEMENT
  ip address 192.0.2.10/24
```

## 2. Management ACL

Permit only the operations network; deny and log everything else. Apply it
ingress on the management interface.

```
ipv4 access-list MGMT-ACL
 10 permit tcp host 203.0.113.10 any eq ssh
 20 permit tcp host 203.0.113.11 any eq 830
 30 permit udp host 203.0.113.10 any eq snmp
 40 deny ipv4 any any log
!
interface MgmtEth0/RP0/CPU0/0
 ipv4 access-group MGMT-ACL ingress
!
```

NX-OS:

```
ip access-list MGMT-ACL
  10 permit tcp 203.0.113.10/32 any eq 22
  20 permit tcp 203.0.113.11/32 any eq 830
  30 deny ip any any log
interface mgmt0
  ip access-group MGMT-ACL in
```

Check the counter after applying: `show access-lists MGMT-ACL` (IOS XR) or
`show ip access-lists MGMT-ACL` (NX-OS). A deny counter climbing during
business hours is a finding, not noise.

## 3. Control-plane policing

Rate-limit what reaches the route processor. IOS XR uses `pcontrol` policy
maps applied under `control-plane`:

```
class-map type pcontrol match-any COPP-BGP
 match access-group ipv4 COPP-BGP-ACL
!
class-map type pcontrol match-any COPP-MGMT
 match access-group ipv4 COPP-MGMT-ACL
!
policy-map type pcontrol COPP-POLICY
 class COPP-BGP
  police rate 30000 pps
   conform-action transmit
   exceed-action drop
 !
 class COPP-MGMT
  police rate 2000 pps
   conform-action transmit
   exceed-action drop
 !
 class class-default
  police rate 4000 pps
   conform-action transmit
   exceed-action drop
 !
!
control-plane
 service-policy input COPP-POLICY
!
```

ACLs referenced above should match the protocol ports you actually need:

```
ipv4 access-list COPP-BGP-ACL
 10 permit tcp any eq bgp any
!
ipv4 access-list COPP-MGMT-ACL
 10 permit tcp any any eq ssh
 20 permit udp any any eq snmp
!
```

NX-OS ships a default control-plane profile; `copp profile strict` is the
common starting point. Confirm with `show copp status` and `show policy-map
interface control-plane`.

**Sizing note.** Rates are platform- and role-specific. A route reflector with
hundreds of sessions needs more BGP police than an edge PE. Start from measured
pps (`show control-plane`) and set headroom; do not copy the numbers above.

## 4. Disable what you do not use

```
no http server
ssh server v2
ssh server rate-limit 60
snmp-server ifindex persist
!
snmp-server vrf MANAGEMENT
 snmp-server host 203.0.113.10 traps version 3 priv owlmon
!
```

Use SNMPv3 with auth+priv, not v2c. Remove any default `public` community. If
NETCONF/RESTCONF is not in use, turn it off; every management service is
another principal that must enforce the privilege model.

## 5. AAA, least privilege and command accounting

```
aaa authentication login default group tacacs+ local
aaa authorization exec default group tacacs+ local
aaa authorization commands default group tacacs+ local
aaa accounting commands default start-stop group tacacs+
!
tacacs-server host 203.0.113.20
 key 7 <encrypted-key>
!
```

- No shared accounts. One identity per engineer.
- Read-only roles must be read-only in TACACS+, not just in the local user
  class.
- MFA at the jump host for administrative sessions.
- Alert on a `read-only` role issuing a command in configuration mode — that is
  the CWE-284 signature described in Part 9 of the series.

## 6. Verification

```
show running-config aaa
show running-config control-plane
show access-lists MGMT-ACL
show control-plane
show ssh session details
show logging | include "AAA|Login|failed"
```

The control is working when: management is reachable only from the operations
network, unauthenticated protocols are refused, and every configuration command
has a named human behind it in the accounting log.