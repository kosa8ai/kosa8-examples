# 04: A rewindable microVM on your Mac

**Answer:** `kosa8 checkpoint NAME` saves a local sandbox's memory, running processes and disk; after an agent breaks something, `kosa8 rewind NAME` puts the same machine back, processes still running, under the same name.

**For:** developers letting a coding agent run unattended on an Apple-silicon Mac (or x86-64 Linux, or Windows 11 through WSL2) who want an undo for the whole machine, not just the files git tracks.

## Steps

```
curl -fsSL https://kosa8.com/install | sh
kosa8 login              # free Starter, no card
kosa8 daemon start
kosa8 doctor             # confirms the machine, the sign-in and the daemon
./rewind_demo.sh         # or: ./rewind_demo.sh my-sandbox-name
```

The script:

1. `kosa8 sandbox create rewind-demo`, then `kosa8 sandbox pull rewind-demo alpine:3.20`;
2. `kosa8 sandbox start` a long-running container and writes `/data/db.txt` in it with `kosa8 sandbox exec`;
3. `kosa8 checkpoint rewind-demo --label "before the agent's risky step"`;
4. deletes `/data` (the "agent's mistake");
5. `kosa8 rewind rewind-demo -y`;
6. reads `/data/db.txt` again from the same, still-running container, and lists the checkpoints;
7. removes the sandbox (and its checkpoints) on exit.

## Expected output

Shape, not a recorded run (see "Run status"); the wording follows https://docs.kosa8.com/guides/undo/:

```
== checkpoint: memory, running processes and disk
checkpoint rewind-demo-ckpt-1 (before the agent's risky step) saved in ...ms
  rewind with `kosa8 rewind rewind-demo`

== the agent does something destructive
deleted /data
ls: /data: No such file or directory

== rewind to the checkpoint (-y skips the confirmation)
rewind-demo is back at rewind-demo-ckpt-1 (...ms)

== the same container, still running, with the data back
customer records: 3 rows
```

## What this does not do

- Rewinding discards the current state; checkpoints taken after the one you rewind to are dropped.
- Ten checkpoints are kept per sandbox; the oldest is dropped past that.
- It undoes what happened inside the sandbox. It cannot recall what already left it (a request sent, a push made); use an egress allow-list (recipe 02) and approvals for that.
- Network connections open at checkpoint time may drop after a rewind.
- Rewind is local (your own machine). On kosa8 Cloud, checkpoint and rewind can answer 501 `not_supported` on some hosts.

## Cost

Local sandboxes run on your own hardware. A signed-in account is needed: the free Starter tier (no card) includes Save & undo, as does every plan. Plans: https://kosa8.com/pricing/

## Run status

Not yet run by kosa8. Syntax-checked with `bash -n` on 2026-11-24; every command was checked against the kosa8 CLI source (v0.23.0) and https://docs.kosa8.com/guides/undo/. It was not run because the kosa8 daemon was not running on the machine that prepared this repo.
