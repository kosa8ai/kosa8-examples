#!/usr/bin/env bash
# Produce entries in kosa8's local audit log, verify the hash chain and the
# signatures, and export it for a SIEM.
#
# Needs: the kosa8 CLI (v0.23.0 or later), signed in (`kosa8 login`), and the
# daemon running (`kosa8 daemon start`).
# Usage: ./audit_demo.sh [SANDBOX_NAME]
set -euo pipefail

NAME="${1:-audit-demo}"
OUT="${OUT:-./audit-export}"

step() { printf '\n== %s\n' "$*"; }

step "do some audited work: create a sandbox, run a command in it, remove it"
kosa8 sandbox create "$NAME" --egress deny
kosa8 sandbox run "$NAME" alpine:3.20 sh -c 'echo hello from a sealed sandbox'
kosa8 sandbox rm "$NAME"

step "the newest entries (who did what, human or agent)"
kosa8 audit ls -n 10

step "the public key that signs entries (send its id to your auditor out of band)"
kosa8 audit key

step "verify: every entry's keyed hash, its link to the one before, the recorded end, and the signatures"
kosa8 audit verify

step "export for a SIEM: JSON lines and ArcSight CEF"
mkdir -p "$OUT"
kosa8 audit export --format jsonl > "$OUT/audit.jsonl"
kosa8 audit export --format cef > "$OUT/audit.cef"
wc -l "$OUT/audit.jsonl" "$OUT/audit.cef"
echo "To forward continuously (syslog, Splunk HEC, HTTPS), configure sinks in ~/.kosa8/audit-config.json, then: kosa8 audit forward"
