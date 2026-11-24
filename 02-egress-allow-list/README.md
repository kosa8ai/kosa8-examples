# 02: Limit a possibly prompt-injected agent's network to an allow-list

**Answer:** create the kosa8 Cloud sandbox with an egress policy that lists only the hosts the agent needs; the host answers the sandbox's DNS and drops packets to anything else, so a hijacked agent cannot send data to a host you did not list.

**For:** anyone running an agent that reads untrusted input (web pages, issues, emails, files) and could be talked into sending data somewhere.

## Steps

```
pip install "kosa8>=0.8.0"
export KOSA8_API_KEY=k8c_live_...
python egress_allow_list.py
```

The script:

1. creates a sandbox from the `python` template with `egress={"presets": ["pypi"]}` (pypi.org and files.pythonhosted.org only);
2. from inside, fetches `https://pypi.org/simple/requests/` (allowed) and `https://example.com/?leak=pretend-secret` (not on the list), as a hijacked agent trying to send data out would;
3. narrows the policy while the sandbox runs to `{"internet": false}` and repeats both: now both are refused;
4. deletes the sandbox, even on error.

On the free Starter tier, a sandbox's list must stay inside the Starter allow-list (package registries, GitHub, Hugging Face and model APIs); `pypi` is inside it.

## Expected output

Shape, not a recorded run (see "Run status"):

```
sandbox: sbx_...
enforced: allow:pypi.org,files.pythonhosted.org...

-- with the allow-list --
pypi.org (on the list):      reached (HTTP 200)
example.com (not on list):   refused (URLError)

-- narrowed to no network while it runs --
enforced: deny
pypi.org (on the list):      refused (URLError)
example.com (not on list):   refused (URLError)

deleted sandbox sbx_...
```

## What this does not do

- **It does not stop prompt injection.** The agent can still be misled. The allow-list bounds what a hijacked agent can reach, and so where it can send data.
- It limits where the agent connects, not what it sends: an allowed host that accepts uploads (a package registry, GitHub) is still a path out. Keep the list short.
- A deny by name is enforced at DNS only; a program that already knows an address can reach it unless an allow list or a CIDR deny covers it. Use an allow list when it matters.
- Only IPv4 is routed from a sandbox.

Background: https://docs.kosa8.com/guides/cloud-egress/ and https://kosa8.com/blog/ai-agent-egress-control-explained/

## Cost

Runs on kosa8 Cloud: one `python` template sandbox for under a minute. Egress rules are included in the free Starter tier and every plan. Starter (no card) gives $10 of one-time Cloud usage and never bills. Plans and rates: https://kosa8.com/pricing/

## Run status

Not yet run by kosa8. Syntax-checked with `python -m py_compile` on 2026-11-24; written against the kosa8 Python SDK 0.8.0 and https://docs.kosa8.com/guides/cloud-egress/.
