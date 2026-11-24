"""Run code in a kosa8 sandbox with no account and no API key (Python standard library only).

    python3 try.py                      # runs a default snippet
    python3 try.py --language bash 'uname -a'

Calls GET https://api.kosa8.com/v1/try/agent for the schema and this network's
free budget, then POST to run the code. Each run is a fresh sandbox with no
network, at most 60 s, deleted after the run.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request

API = "https://api.kosa8.com/v1/try/agent"
# Send a User-Agent of your own: the API's edge refuses urllib's default one (403, error code 1010).
UA = "kosa8-examples/1.0 (+https://github.com/kosa8ai/kosa8-examples)"


def call(method, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API, data=data, method=method,
                                 headers={"User-Agent": UA, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw or b"{}")
        except ValueError:
            return e.code, {"error": "http_%d" % e.code, "message": raw.decode("utf-8", "replace")[:500]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code", nargs="?", default="import sys; print('python', sys.version.split()[0]); print(sum(range(101)))")
    ap.add_argument("--language", default="python", choices=["python", "node", "bash"])
    args = ap.parse_args()

    status, info = call("GET")
    q = info.get("quota", {})
    print("schema: %s %s (auth: %s)" % (info.get("method"), info.get("url"), info.get("auth")))
    print("this network: %s of %s free seconds left, %s runs left this hour, %s today"
          % (q.get("left_seconds"), q.get("free_seconds"), q.get("hour_left"), q.get("day_left")))

    status, out = call("POST", {"language": args.language, "code": args.code})
    if status != 200:
        # 402 signup_required: relay agent_message to the person as it is.
        print("HTTP %d %s: %s" % (status, out.get("error"), out.get("agent_message") or out.get("message")))
        if out.get("upgrade_url"):
            print("sign up:", out["upgrade_url"])
        return 1
    run = out.get("run", {})
    print("status:", run.get("status"), "exit:", run.get("exit"), "duration_ms:", run.get("duration_ms"),
          "network:", run.get("network"))
    print("--- stdout ---")
    sys.stdout.write(run.get("stdout") or "")
    if run.get("stderr"):
        print("--- stderr ---")
        sys.stdout.write(run["stderr"])
    print("run card:", run.get("view_url"))
    print("claim (keep this run when you sign up):", (out.get("claim") or {}).get("url"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
