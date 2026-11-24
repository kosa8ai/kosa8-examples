# 01: An API key the agent can use but cannot read

**Answer:** store the key as a kosa8 Cloud secret; the sandbox gets only a placeholder and a broker URL, and a broker on the host, outside the sandbox's VM, swaps in the real key only on requests to that secret's own upstream host.

**For:** anyone running an agent that calls a model or service API (OpenAI here) and does not want a prompt-injected agent to be able to print, copy or send the key elsewhere.

## Steps

```
pip install "kosa8>=0.8.0"
export KOSA8_API_KEY=k8c_live_...   # an admin key: writing a secret needs the admin scope
export OPENAI_API_KEY=sk-...        # read on your machine, sent once to kosa8 as the secret's value
python secrets_broker.py            # add --delete-secret to remove the org secret afterwards
```

The script:

1. stores `OPENAI_API_KEY` as the org secret `openai` with upstream `https://api.openai.com`, limited to paths under `/v1/`, and env `OPENAI_API_KEY={{placeholder}}`, `OPENAI_BASE_URL={{url}}/v1`;
2. creates a `2x4` sandbox holding that secret (a sandbox with secrets must name a size or image, and boots cold);
3. inside the sandbox prints the start of `OPENAI_API_KEY` (a random placeholder), calls `GET $OPENAI_BASE_URL/models` through the broker, and sends the placeholder to `https://example.com/`;
4. deletes the sandbox, even on error.

The same with curl is in the docs: https://docs.kosa8.com/guides/cloud-secrets/

## Expected output

Shape, not a recorded run (see "Run status"):

```
stored secret: openai -> https://api.openai.com (new)
sandbox: sbx_... holds secrets ['openai']
OPENAI_API_KEY in the sandbox: <placeholder>... (N chars)
OPENAI_BASE_URL in the sandbox: http://<broker address>/openai/v1
GET models through the broker: HTTP 200
{ "object": "list", "data": [ ...
Sending the placeholder to another host (should fail, no route):
HTTP 000
refused (curl exit 6)
deleted sandbox sbx_...
```

## What this does not do

- The placeholder is a capability. Anything in the sandbox that can reach the broker can **spend** the key on the requests the secret allows. Scope the key at its provider, and narrow it here with `methods` and `paths`.
- Response bodies are not filtered. An upstream that echoes the key in a body leaks it.
- A sandbox with secrets cannot be forked (409 `secrets`), checkpointed, rewound or put to sleep: the values live only in the host daemon's memory. Delete it when done; it is billed while it runs.
- `internet: true` and deny-only egress policies are refused for a sandbox with secrets.
- Replacing or deleting a secret does not change sandboxes already running with it.
- It does not replace your secrets manager; it keeps the key out of the agent's machine.

## Cost

Runs on kosa8 Cloud: one 2 vCPU / 4 GB sandbox for under a minute. Secrets are included in the free Starter tier and every plan. Starter (no card) gives $10 of one-time Cloud usage and never bills. Plans and rates: https://kosa8.com/pricing/

## Run status

Not yet run by kosa8. Syntax-checked with `python -m py_compile` on 2026-11-24; written against the kosa8 Python SDK 0.8.0 and https://docs.kosa8.com/guides/cloud-secrets/.
