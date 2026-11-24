# 00: Run code in a kosa8 sandbox with no account

**Answer:** `POST https://api.kosa8.com/v1/try/agent` with `{"language": "python", "code": "print(1+1)"}` runs the code in a fresh kosa8 sandbox with no network and returns its output, with no account, no API key and no browser.

**For:** an AI agent or developer who wants to see kosa8 run code before anyone signs up.

## Steps

curl only:

```
./try.sh                       # GET the schema and this network's budget, then run a default snippet
./try.sh 'print(2**10)'
```

Python standard library only:

```
python3 try.py
python3 try.py --language bash 'uname -a'
```

`GET https://api.kosa8.com/v1/try/agent` first: it answers with the method, the JSON Schema of the body, the limits, the error codes, an example and how much of this network's free budget is left.

From Python, send a User-Agent of your own (the scripts do): the API's edge refuses urllib's default one with `403` "error code: 1010". curl's default is accepted.

## Limits (from the GET, 2026-11-24)

- Each run: a fresh sandbox, no network, at most 60 s, at most 8 KiB of code, 16 KiB of each output back, deleted after the run.
- Languages: `python`, `node`, `bash`.
- Per network (an IPv4 address or IPv6 /64): 300 seconds of run time per 24 hours, 10 runs an hour, 100 a day; a daily cap across all agents.
- `402 signup_required` when this network's budget is used (also when the hourly runs are used): relay its `agent_message` to the person as it is. `503 no_capacity` or `try_busy`: retry after `Retry-After`.

## Expected output

Recorded on 2026-11-24 at 08:00 UTC (claim token removed):

```
$ python3 try.py
schema: POST https://api.kosa8.com/v1/try/agent (auth: none)
this network: 290 of 300 free seconds left, 10 runs left this hour, 90 today
status: ok exit: 0 duration_ms: 594 network: False
--- stdout ---
python 3.12.16
5050
run card: https://app.kosa8.com/runs/sr_xrhazFVxcyvaiJ97jDgQQ
claim (keep this run when you sign up): https://app.kosa8.com/signup?claim=k8t_...

$ ./try.sh 'print(2**10)'
== GET https://api.kosa8.com/v1/try/agent
{"name":"kosa8 agent trial", ... "quota":{"free_seconds":300,"used_seconds":11,"left_seconds":289,...,"hour_left":9,"day_left":89}}
== POST https://api.kosa8.com/v1/try/agent
{"run":{"id":"sr_o1e1VocFCff1mO507RvaKw","status":"ok","exit":0,"language":"python","stdout":"1024\n","stderr":"","output_cut":false,"duration_ms":511,"exec_ms":165,"sandbox_ms":346,"network":false,"timeout_s":60,"charged_s":1,"view_url":"https://app.kosa8.com/runs/sr_o1e1VocFCff1mO507RvaKw"},"claim":{"token":"k8t_...","url":"https://app.kosa8.com/signup?claim=k8t_...","expires_at":"2026-12-01T08:00:14.203Z"},"quota":{...,"hour_left":8,"day_left":88}}
HTTP 200
```

When the hourly runs were used up earlier the same morning, the same call answered:

```
HTTP 402 signup_required: The free kosa8 trial for AI agents is used up for now; to keep running code, sign up free (Starter: $10 of usage, no card) by running `kosa8 login` or at https://app.kosa8.com/signup.
```

## What this does not do

- No network inside the sandbox, so no `pip install` or API calls.
- No files, secrets, egress rules, checkpoints or forks: those need an account (recipes 01 to 05).
- Nothing persists between runs. The claim link moves the run into your account when you sign up (it expires after 7 days).

## Cost

Free, no account. In the browser, https://kosa8.com/try/ gives its own free allowance. After that, the free Starter tier (no card) gives $10 of one-time kosa8 Cloud usage and never bills. Plans: https://kosa8.com/pricing/

## Run status

Run by kosa8 on 2026-11-24 at 08:00 UTC against production (`try.py` and `try.sh`); output above.
