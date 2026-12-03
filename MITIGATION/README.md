# MITIGATION — operator controls for Cisco IOS XR / NX-OS

**This is not a code patch.** IOS XR and NX-OS are closed source. There is no
OwlMan diff, no backport, and no vendor fix in this folder. Everything here is
an **operator control** — configuration you apply, own and review — written
against the September 2026 IOS XR hardening release (CVE-2026-20274, -20275,
-20276 and related identifiers; CWE-284 / CWE-664 / CWE-682) and the
field-reported CSC defects.

## Read this first

- **Templates, not turnkey config.** Interface names, AS numbers, prefix-sets,
  ACL source addresses and community values are placeholders. Replace every
  one and review the result against your own platform, release train and
  policy before applying.
- **Validate in a lab or on a spare.** IOS XR's commit model rejects invalid
  configuration, but a syntactically valid change can still break routing.
  Use `commit confirmed`-style rollback where your tooling supports it, or a
  scheduled rollback window.
- **No guarantee of completeness.** The corpus could not retrieve per-CVE
  descriptions or affected-version matrices: Cisco's Bug Search Tool is
  contract-gated. These controls reduce exposure; they do not replace the
  vendor's per-version fix.
- **No donation or commercial content.** This bundle is documentation.

## Contents

| File | Purpose |
|---|---|
| `01-management-plane-hardening.md` | Management ACLs, control-plane policing, out-of-band access, AAA/command accounting |
| `02-bgp-igp-stability.md` | Prefix limits, GTSM, graceful restart/NSR, BFD, fast reroute, policy guards |
| `03-watchdog-and-memory-monitoring.md` | Watchdog/parity telemetry, reload triage, memory trend baselines |
| `04-patch-tracking-matrix.md` | Per-train patch matrix template and review procedure |
| `05-detection-guidance.md` | What to alert on: reloads, kernel panics, leaks, silent policy change |
| `scripts/config-integrity.sh` | Hash the running config, compare to baseline, exit non-zero on drift |
| `scripts/log-triage.py` | Parse `show logging` text for watchdog/panic/parity/leak signatures |
| `scripts/mem-trend.py` | Parse `show processes memory` snapshots and flag monotonic growth |

## Order of application

1. **Inventory first** (`04-patch-tracking-matrix.md`). Without the version
   matrix you cannot tell whether a control is compensating for an open defect
   or wasting an engineer's afternoon.
2. **Shrink the management plane** (`01`). This is the control that removes the
   foothold the CWE-284 class needs.
3. **Config integrity** (`scripts/config-integrity.sh`). Policy change is the
   attack; you cannot detect what you do not hash.
4. **Protocol stability** (`02`). Bounds the blast radius when something
   reloads anyway.
5. **Telemetry and detection** (`03`, `05`). Reloads, panics and leaks are
   visible before they are fatal, if anyone is looking.

## Review checklist before you commit

- [ ] Every placeholder (`203.0.113.0/24`, `65000`, `192.0.2.1`, interface
      names) replaced and checked against the live device.
- [ ] ACL source addresses match the actual operations network, not a template.
- [ ] Control-plane policy rates sized to the platform's expected BGP/SSH/SNMP
      load — too tight drops sessions, too loose does nothing.
- [ ] AAA fallback (`local`) tested; a TACACS+ outage must not lock you out.
- [ ] Rollback method confirmed: committed config saved, or a console path
      available.
- [ ] Change recorded in the patch matrix and the change board.

## What this bundle does not do

- It does not fix CVE-2026-20274/75/76. Only Cisco's per-train fixed release or
  SMU does that.
- It does not verify whether your image is affected. That is the Bug Search
  Tool, with a contract.
- It does not detect a policy change made through a channel you do not log.
  If AAA command accounting is missing, rung 3 is missing.