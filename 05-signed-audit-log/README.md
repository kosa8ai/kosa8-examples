# 05: A signed, hash-chained audit log you can verify

**Answer:** every state-changing kosa8 action is appended to `~/.kosa8/audit.jsonl`, each entry HMAC-chained to the one before and signed with an ed25519 key on the machine; `kosa8 audit verify` checks the chain, the recorded end and the signatures, and `kosa8 audit export --format jsonl|cef` writes it out for a SIEM.

**For:** security and compliance teams who need a record of what each AI agent did that shows edits and deletions, and that an auditor can check with only a public key.

## Steps

```
curl -fsSL https://kosa8.com/install | sh
kosa8 login && kosa8 daemon start
./audit_demo.sh
```

The script:

1. creates a sandbox with `--egress deny`, runs `echo` in it, removes it (so the log has fresh entries);
2. `kosa8 audit ls -n 10`: the newest entries, with who did it (a person or an agent);
3. `kosa8 audit key`: the public key that signs entries; send its id to your auditor through a different channel;
4. `kosa8 audit verify`: walks the chain (add `--archive` to include segments retention sealed);
5. `kosa8 audit export --format jsonl` and `--format cef` into `./audit-export/`.

To forward continuously, configure sinks (syslog, Splunk HEC, HTTPS) in `~/.kosa8/audit-config.json` and run `kosa8 audit forward` (kosa8d also forwards on its own once configured). `kosa8 audit status` shows how far each sink has got.

## Expected output

Shape, not a recorded run (see "Run status"); the wording follows https://docs.kosa8.com/guides/audit/:

```
== verify: ...
audit chain intact: 17 entries verified
  17 signed, by SHA256:1e8488f24da196ef… (`kosa8 audit key` to pin)
```

If an entry was edited, `verify` exits non-zero and prints, for example, `audit chain BROKEN at entry N: entry hash mismatch: this entry's contents were altered`.

## What this does not do

- **Tamper-evident, not tamper-proof.** The log and its key are files on the same computer; someone with full control of it can rewrite and reseal the log. Forward the log off the machine and keep the public key elsewhere.
- Arguments, results and prompts are not kept, only their digests.
- Reads are not logged (who listed sandboxes or read a file).
- Attribution to an agent is verified only for agents with a token; any program running as you can claim to be you.
- Inside an encrypted tunnel the network broker records host and port only.

## Cost

Local, on your own hardware, with a signed-in account (free Starter, no card). The pricing page lists "Audit export and SIEM" as a Team and Scale feature: https://kosa8.com/pricing/

## Run status

Not yet run by kosa8. Syntax-checked with `bash -n` on 2026-11-24; every command was checked against the kosa8 CLI source (v0.23.0) and https://docs.kosa8.com/guides/audit/. `kosa8 audit verify` talks to the daemon, which was not running on the machine that prepared this repo.
