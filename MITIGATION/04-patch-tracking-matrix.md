# 04 — Patch-tracking matrix (per train)

The September 2026 IOS XR hardening release has **no single fixed version**.
Patch state is per train, per platform, and sometimes per SMU. This file is the
template that turns the advisory into an answer.

**Operator control — not a vendor patch.** The matrix records decisions; it
does not make them.

## 1. The matrix

One row per device. Keep it in version control, not a spreadsheet on someone's
laptop.

| Field | Example (placeholder) | Source |
|---|---|---|
| `device` | `pe1.lax` | Inventory |
| `platform` | `ASR-9904` | `show version` |
| `train` | `7.11.x` | `show version` |
| `image` | `7.11.2` | `show version` |
| `active_packages` | `…, SMU-xyz` | `show install active` |
| `committed_packages` | `…` | `show install committed` |
| `advisory_status` | `affected` / `not affected` / `fixed` | Cisco advisory |
| `first_fixed` | *from Bug Search Tool* | Bug Search Tool |
| `smu_available` | `yes: <id>` / `no` | Bug Search Tool |
| `support_state` | `supported` / `EoL announced` / `EoS` | Cisco EoL matrix |
| `compensating` | `MGMT-ACL, CoPP, config hash` | This bundle |
| `decision` | `upgrade` / `SMU` / `compensate` / `accept` | Change board |
| `owner` | `network-security` | You |
| `reviewed` | `2026-12-04` | You |

A CSV header you can paste:

```csv
device,platform,train,image,active_packages,committed_packages,advisory_status,first_fixed,smu_available,support_state,compensating,decision,owner,reviewed
```

## 2. The four states

1. **Fixed in a release you can install.** Qualify, schedule, upgrade, verify
   the package list after reload.
2. **Fixed only by SMU on your train.** Record the SMU ID and install order.
   Re-check after every image change: an SMU that is not folded in is a
   regression waiting for a reload.
3. **Not fixed, no SMU.** Compensate with Parts 01–03 and 05, and record the
   residual risk with a name and a date.
4. **Unknown.** The honest state when the Bug Search Tool is unreachable. Treat
   unknown as affected until proven otherwise, and put the contract on the risk
   register.

## 3. Review procedure

On every Cisco advisory that names IOS XR or NX-OS:

1. Read the advisory's affected-products and fixed-releases sections.
2. For each train in the matrix, look up the first-fixed release and any SMU.
3. Mark every device: fixed / SMU / compensating / accepted.
4. For "compensating", attach the control that is actually deployed — not the
   one in the design document.
5. Re-review the EoL column: an unfixed train that is out of support is a
   different risk from an unfixed train that is still maintained.
6. Date and sign the review.

## 4. What "per-version" actually means

A single advisory can produce:

- a fixed release for the current train;
- a different fixed release for the previous train;
- an SMU for a long-lived carrier train;
- nothing for a train that is out of support.

So the question "are we patched?" has one answer per row, not one answer per
network. The matrix is the only artefact that can express that honestly.

## 5. Contract gate

Cisco's Bug Search Tool requires a service contract. If your organisation
cannot read it:

- the `first_fixed` and `smu_available` columns stay empty;
- the advisory's public page still tells you which releases Cisco lists as
  fixed;
- your account team can be asked for the per-CVE matrix in writing;
- the risk register should carry "patch visibility unavailable" as an explicit
  item, with the cost of the contract next to it.

That last point is the one the corpus makes: the evidence gap is commercial,
not technical. A matrix with empty columns is how you show it.