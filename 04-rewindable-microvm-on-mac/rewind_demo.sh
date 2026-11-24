#!/usr/bin/env bash
# Create a local microVM, checkpoint it, break it, rewind it. Apple-silicon Mac
# (x86-64 Linux and Windows 11 through WSL2 work the same way).
#
# Needs: the kosa8 CLI (v0.23.0 or later), signed in (`kosa8 login`), and the
# daemon running (`kosa8 daemon start`). `kosa8 doctor` checks all three.
# Usage: ./rewind_demo.sh [SANDBOX_NAME]
set -euo pipefail

NAME="${1:-rewind-demo}"
IMAGE="alpine:3.20"

cleanup() { kosa8 sandbox rm "$NAME" >/dev/null 2>&1 && echo "removed sandbox $NAME" || true; }
trap cleanup EXIT

step() { printf '\n== %s\n' "$*"; }

step "create a sandbox (its own kernel, its own container engine)"
kosa8 sandbox create "$NAME"
kosa8 sandbox pull "$NAME" "$IMAGE"

step "start a long-running container in it and write some state"
CID=$(kosa8 sandbox start "$NAME" "$IMAGE" sleep 3600)
kosa8 sandbox exec "$NAME" "$CID" sh -c 'mkdir -p /data && echo "customer records: 3 rows" > /data/db.txt && cat /data/db.txt'

step "checkpoint: memory, running processes and disk"
kosa8 checkpoint "$NAME" --label "before the agent's risky step"

step "the agent does something destructive"
kosa8 sandbox exec "$NAME" "$CID" sh -c 'rm -rf /data && echo "deleted /data"; ls /data 2>&1 || true'

step "rewind to the checkpoint (-y skips the confirmation)"
kosa8 rewind "$NAME" -y

step "the same container, still running, with the data back"
kosa8 sandbox exec "$NAME" "$CID" cat /data/db.txt
kosa8 checkpoint ls "$NAME"
