"""Check kosa8's MCP servers from a script (Python standard library only).

    python3 mcp_check.py hosted      # https://api.kosa8.com/mcp
    python3 mcp_check.py local       # `kosa8 mcp serve` over stdio (needs the CLI and its daemon)

hosted, with no KOSA8_API_KEY: shows the 401 and the OAuth metadata an MCP
client follows to sign you in (free, nothing is created).
hosted, with KOSA8_API_KEY set: initialize + tools/list with the key as a
bearer token, and prints the tool names that key allows. Nothing is created.
local: starts `kosa8 mcp serve`, sends initialize + tools/list over stdio,
prints the tool names and stops it. Nothing is created.
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

URL = "https://api.kosa8.com/mcp"
UA = "kosa8-examples/1.0 (+https://github.com/kosa8ai/kosa8-examples)"
INIT = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                   "clientInfo": {"name": "kosa8-examples", "version": "1.0"}}}
INITIALIZED = {"jsonrpc": "2.0", "method": "notifications/initialized"}
LIST = {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}


def http(url, body=None, headers=None):
    h = {"User-Agent": UA, "Accept": "application/json, text/event-stream"}
    if body is not None:
        h["Content-Type"] = "application/json"
    h.update(headers or {})
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                 headers=h, method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")


def rpc_result(text):
    """A JSON-RPC answer, sent as plain JSON or as server-sent events."""
    for line in text.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:].strip())
    return json.loads(text) if text.strip() else {}


def hosted():
    key = os.environ.get("KOSA8_API_KEY", "").strip()
    if not key:
        status, headers, _ = http(URL, INIT)
        print("POST /mcp with no token: HTTP", status)
        print("WWW-Authenticate:", headers.get("WWW-Authenticate") or headers.get("www-authenticate"))
        status, _, body = http("https://api.kosa8.com/.well-known/oauth-authorization-server")
        meta = json.loads(body) if status == 200 else {}
        for k in ("issuer", "authorization_endpoint", "token_endpoint", "registration_endpoint",
                  "code_challenge_methods_supported"):
            print("%s: %s" % (k, meta.get(k)))
        print("An OAuth-capable client (Claude Code, Codex, Claude, ChatGPT) needs only the URL and signs you in.")
        return 0
    auth = {"Authorization": "Bearer " + key}
    status, headers, body = http(URL, INIT, auth)
    if status != 200:
        print("initialize: HTTP", status, body[:300])
        return 1
    sid = headers.get("Mcp-Session-Id") or headers.get("mcp-session-id")
    if sid:
        auth["Mcp-Session-Id"] = sid
    info = rpc_result(body).get("result", {}).get("serverInfo", {})
    print("server:", info.get("name"), info.get("version"))
    http(URL, INITIALIZED, auth)
    status, _, body = http(URL, LIST, auth)
    tools = rpc_result(body).get("result", {}).get("tools", [])
    print("%d tools: %s" % (len(tools), ", ".join(t["name"] for t in tools)))
    return 0


def local():
    try:
        p = subprocess.Popen(["kosa8", "mcp", "serve"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True)
    except FileNotFoundError:
        print("kosa8 is not installed: curl -fsSL https://kosa8.com/install | sh")
        return 1
    try:
        for msg in (INIT, INITIALIZED, LIST):
            p.stdin.write(json.dumps(msg) + "\n")
            p.stdin.flush()
            if "id" not in msg:
                continue
            line = p.stdout.readline()
            if not line:
                print("kosa8 mcp serve exited:", p.stderr.read()[:500])
                return 1
            out = json.loads(line)
            if msg["id"] == 1:
                info = out.get("result", {}).get("serverInfo", {})
                print("server:", info.get("name"), info.get("version"))
            else:
                tools = out.get("result", {}).get("tools", [])
                print("%d tools: %s" % (len(tools), ", ".join(t["name"] for t in tools)))
    finally:
        p.terminate()
        p.wait(timeout=10)
    return 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "hosted"
    sys.exit({"hosted": hosted, "local": local}.get(mode, hosted)())
