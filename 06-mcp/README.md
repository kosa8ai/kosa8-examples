# 06: kosa8 in Claude Code, Cursor or any MCP client

**Answer:** run `kosa8 mcp install` to give every MCP client on your machine kosa8's local sandbox tools (served by `kosa8 mcp serve` over stdio), or add the hosted server `https://api.kosa8.com/mcp` for kosa8 Cloud sandboxes, signing in with OAuth or a bearer API key.

**For:** people using Claude Code, Cursor, Codex, Claude, ChatGPT, VS Code, Gemini CLI or another MCP client who want the agent's code to run in a sealed microVM instead of on their machine.

## Local: sandboxes on your own machine

```
curl -fsSL https://kosa8.com/install | sh
kosa8 login && kosa8 daemon start
kosa8 mcp install            # every client it finds; or name some: kosa8 mcp install cursor windsurf
kosa8 mcp install --print    # show what would be added, change nothing
kosa8 skill install          # a short guide the agent reads: when and how to use the tools
```

Each client's entry starts `kosa8 mcp serve`. Restart the client, then ask it something like "clone this repo into a kosa8 sandbox and run its tests". Tools include `sandbox_create`, `sandbox_shell`, `sandbox_code_run`, the `sandbox_file_*` tools, `sandbox_git`, `sandbox_checkpoint`, `sandbox_rewind`, `sandbox_fork`, `sandbox_preview` and `sandbox_delete`.

`kosa8 mcp serve --http 127.0.0.1:7433` serves the same tools over streamable HTTP (bearer token required, loopback only unless `--insecure-listen`). Host folders can be shared into sandboxes only below an `--allow-mount DIR` (read-only unless `DIR:rw`).

## Hosted: kosa8 Cloud at https://api.kosa8.com/mcp

With OAuth (no key; you sign in at app.kosa8.com and choose the permissions):

```
claude mcp add --transport http kosa8-cloud https://api.kosa8.com/mcp     # then /mcp and Authenticate
```

Codex: add `url = "https://api.kosa8.com/mcp"` under `[mcp_servers.kosa8-cloud]` in `~/.codex/config.toml`, then `codex mcp login kosa8-cloud`. Claude and ChatGPT: add a custom connector with the URL.

With an API key (give the agent its own key with the `sandboxes:write` scope, so you can revoke it alone):

```
claude mcp add --transport http --scope user kosa8-cloud https://api.kosa8.com/mcp --header "Authorization: Bearer $KOSA8_API_KEY"
```

Cursor, in `~/.cursor/mcp.json` (Cursor fills in the variable from its environment):

```json
{
  "mcpServers": {
    "kosa8-cloud": {
      "url": "https://api.kosa8.com/mcp",
      "headers": { "Authorization": "Bearer ${env:KOSA8_API_KEY}" }
    }
  }
}
```

Full guide: https://docs.kosa8.com/guides/cloud-mcp/

## Check it from a script

```
python3 mcp_check.py hosted   # no key: the 401 and OAuth metadata; with KOSA8_API_KEY: tools/list
python3 mcp_check.py local    # starts `kosa8 mcp serve`, sends initialize + tools/list over stdio
```

Neither creates a sandbox.

## Expected output

Recorded on 2026-11-24 (see "Run status"):

```
$ python3 mcp_check.py hosted
POST /mcp with no token: HTTP 401
WWW-Authenticate: Bearer resource_metadata="https://api.kosa8.com/.well-known/oauth-protected-resource/mcp", scope="sandboxes:read sandboxes:write"
issuer: https://api.kosa8.com
authorization_endpoint: https://app.kosa8.com/oauth/authorize
token_endpoint: https://api.kosa8.com/oauth/token
registration_endpoint: https://api.kosa8.com/oauth/register
code_challenge_methods_supported: ['S256']
An OAuth-capable client (Claude Code, Codex, Claude, ChatGPT) needs only the URL and signs you in.

$ python3 mcp_check.py local
server: kosa8 0.19.1
39 tools: container_exec, container_list, container_logs, container_run, container_stats, container_stop, image_build, image_list, image_pull, kosa8_status, network_create, network_list, sandbox_checkpoint, sandbox_checkpoint_list, sandbox_code_run, sandbox_create, sandbox_delete, sandbox_explore, sandbox_file_delete, sandbox_file_list, sandbox_file_read, sandbox_file_write, sandbox_fork, sandbox_git, sandbox_list, sandbox_preview, sandbox_pull, sandbox_rewind, sandbox_run, sandbox_session_delete, sandbox_shell, sandbox_snapshot, sandbox_start, sandbox_stop, snapshot_list, snapshot_restore, snapshot_rm, volume_create, volume_list
```

The local list comes from an older CLI (0.19.1); the current release (v0.23.0) may list more.

## What this does not do

- MCP gives the agent sandboxes to work in. It does not make the agent's own process (the client on your machine) sandboxed; for Claude Code and Cursor, `kosa8 hooks install claude-code` (or `cursor`) checks each of its tool calls on your machine before it runs. Once installed, checked calls are refused while kosa8d is not running, so decide before installing it.
- The local tools need the kosa8 daemon running (`kosa8 daemon start`) to create sandboxes.
- Hosted OAuth access tokens last an hour and work only at `/mcp`; a client can do at most what your role allows.

## Cost

Local: your own hardware, with a signed-in account (free Starter, no card). Hosted: sandboxes the agent creates use kosa8 Cloud usage; Starter (no card) gives $10 of one-time Cloud usage and never bills. Plans and rates: https://kosa8.com/pricing/

## Run status

Run by kosa8 on 2026-11-24 at 07:50 UTC: `mcp_check.py hosted` against production with no key (output above), and `mcp_check.py local` with the installed kosa8 CLI 0.19.1 (initialize and tools/list only; the daemon was not running, and no sandbox was created). The hosted check with an API key (tools/list) is not yet run by kosa8.
