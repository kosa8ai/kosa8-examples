# kosa8 examples

Small, runnable recipes for [kosa8](https://kosa8.com): Zero Trust cybersecurity infrastructure for AI agents. Each agent runs in its own microVM (its own kernel, not a container sharing the host's), with network allow-lists and API keys enforced on the host, outside the agent's machine, and every action in a hash-chained audit log. On your own Apple-silicon Mac, x86-64 Linux machine or Windows 11 PC (through WSL2), a sandbox can be checkpointed and rewound. kosa8 Cloud runs the same sandboxes on kosa8's hosts.

Each folder has a README (a one-line answer, who it is for, steps, expected output, what it does not do, cost) and one script.

| Recipe | The question it answers | Runs on | Needs |
|---|---|---|---|
| [00-try-without-account](00-try-without-account/) | Can I see kosa8 run code before I sign up? | kosa8 Cloud | nothing (curl or Python) |
| [01-secrets-agent-cant-steal](01-secrets-agent-cant-steal/) | How do I give an agent an API key it can use but not read? | kosa8 Cloud | API key (admin), Python SDK |
| [02-egress-allow-list](02-egress-allow-list/) | How do I limit where a possibly prompt-injected agent can connect? | kosa8 Cloud | API key, Python SDK |
| [03-fork-rl-rollouts](03-fork-rl-rollouts/) | How do I fork one prepared sandbox into N RL rollouts and grade them? | kosa8 Cloud | API key, Python SDK |
| [04-rewindable-microvm-on-mac](04-rewindable-microvm-on-mac/) | How do I undo what an agent did to a whole machine? | your Mac / Linux / WSL2 | kosa8 CLI + daemon |
| [05-signed-audit-log](05-signed-audit-log/) | How do I prove what an agent did, and send it to a SIEM? | your Mac / Linux / WSL2 | kosa8 CLI + daemon |
| [06-mcp](06-mcp/) | How do I give Claude Code, Cursor or any MCP client sealed sandboxes? | local or kosa8 Cloud | kosa8 CLI, or an MCP client |

## Install

```
curl -fsSL https://kosa8.com/install | sh       # macOS and Linux CLI
irm https://kosa8.com/install.ps1 | iex         # Windows (PowerShell)
pip install "kosa8>=0.8.0"                      # Python SDK (recipes 01-03)
```

Then `kosa8 login` (or sign up at https://app.kosa8.com/signup) and, for kosa8 Cloud, make an API key and `export KOSA8_API_KEY=k8c_live_...`.

## Try now

- In the browser, no account: https://kosa8.com/try/
- From a script or an AI agent, no key: [00-try-without-account](00-try-without-account/)

## Cost

The free Starter tier needs no card: once the sign-up email is confirmed it gives $10 of one-time kosa8 Cloud usage with no time limit, 2 sandboxes running at once (each up to 2 vCPU and 4 GB), 60-minute sessions and outbound network to an allow-list. It stops at the limit and never sends a bill. When you outgrow Starter, the plans (Solo, Pro, Team, Scale) and their limits are on the pricing page: https://kosa8.com/pricing/

## Links

- Docs: https://docs.kosa8.com
- Pricing: https://kosa8.com/pricing/
- For AI agents: https://kosa8.com/llms.txt and https://kosa8.com/AGENTS.md
- API spec: https://api.kosa8.com/openapi.json
- SDKs: Python `kosa8`, JavaScript `@kosa8/sdk`, Go (https://docs.kosa8.com/guides/sdks/)

## Honesty notes

Every recipe README says what kosa8 ran and when. A recipe marked "not yet run by kosa8" has been syntax-checked and written against the documented API and CLI, but not executed end to end. Issues and fixes are welcome.

kosa8 has no SOC 2 report yet (SOC 2 Type II is in progress) and no Cloud GPUs.

License: MIT.
