#!/usr/bin/env bash
# config-integrity.sh — hash an IOS XR / NX-OS running config and compare it
# to a stored baseline. Operator control; not a vendor patch.
#
# Usage:
#   ./config-integrity.sh --host pe1.lax --baseline ./baselines/pe1.lax.sha256
#   ./config-integrity.sh --file ./snapshots/pe1.cfg --baseline ./baselines/pe1.sha256
#
# Exit codes:
#   0  match (or baseline created)
#   1  drift detected
#   2  usage / collection error
#   3  baseline missing (created if --create-baseline)
#
# The router command is read-only. SSH must be key-based and non-interactive;
# this script never stores or prompts for a password.

set -euo pipefail

HOST=""
FILE=""
BASELINE=""
CREATE=0
SSH_USER="${SSH_USER:-netops}"
SSH_OPTS=(-o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=accept-new)

usage() {
  sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --host) HOST="${2:-}"; shift 2 ;;
    --file) FILE="${2:-}"; shift 2 ;;
    --baseline) BASELINE="${2:-}"; shift 2 ;;
    --create-baseline) CREATE=1; shift ;;
    -h|--help) usage ;;
    *) echo "unknown argument: $1" >&2; usage ;;
  esac
done

[[ -n "$BASELINE" ]] || { echo "error: --baseline is required" >&2; exit 2; }
[[ -n "$HOST" || -n "$FILE" ]] || { echo "error: --host or --file is required" >&2; exit 2; }

TMP="$(mktemp)" || exit 2
trap 'rm -f "$TMP"' EXIT

if [[ -n "$FILE" ]]; then
  [[ -r "$FILE" ]] || { echo "error: cannot read $FILE" >&2; exit 2; }
  cp "$FILE" "$TMP"
else
  # IOS XR: "show running-config". NX-OS accepts the same command.
  if ! ssh "${SSH_OPTS[@]}" "${SSH_USER}@${HOST}" "show running-config" > "$TMP" 2>/dev/null; then
    echo "error: ssh collection failed for $HOST" >&2
    exit 2
  fi
fi

# Normalise: drop banners, timestamps and volatile lines that change without a
# configuration change. Keep everything that affects forwarding or access.
normalise() {
  sed -E \
    -e '/^Building configuration/d' \
    -e '/^!! Last configuration change/d' \
    -e '/^! Last configuration change/d' \
    -e '/^Current configuration :/d' \
    -e '/^ntp clock-period/d' \
    -e '/^ *! Time:/d' \
    -e '/^ *! No configuration change since last restart/d' \
    -e 's/[[:space:]]+$//' \
    "$1" | sed '/^$/d'
}

normalise "$TMP" > "${TMP}.norm"
ACTUAL="$(sha256sum "${TMP}.norm" | awk '{print $1}')"

if [[ ! -f "$BASELINE" ]]; then
  if [[ "$CREATE" -eq 1 ]]; then
    mkdir -p "$(dirname "$BASELINE")"
    printf '%s  %s\n' "$ACTUAL" "$(basename "$BASELINE")" > "$BASELINE"
    cp "${TMP}.norm" "${BASELINE}.config"
    echo "baseline created: $BASELINE ($ACTUAL)"
    exit 0
  fi
  echo "baseline missing: $BASELINE (re-run with --create-baseline)" >&2
  exit 3
fi

EXPECTED="$(awk '{print $1; exit}' "$BASELINE")"

if [[ "$ACTUAL" == "$EXPECTED" ]]; then
  echo "OK $ACTUAL"
  exit 0
fi

echo "DRIFT expected=$EXPECTED actual=$ACTUAL" >&2
if [[ -f "${BASELINE}.config" ]]; then
  echo "--- diff (baseline -> current) ---" >&2
  diff -u "${BASELINE}.config" "${TMP}.norm" >&2 || true
fi
exit 1