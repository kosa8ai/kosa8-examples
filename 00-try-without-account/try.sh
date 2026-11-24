#!/usr/bin/env bash
# Run one Python snippet in a kosa8 sandbox with no account and no API key.
# Needs only curl. Usage: ./try.sh            (runs a default snippet)
#                         ./try.sh 'print(2**10)'
set -euo pipefail

API="https://api.kosa8.com/v1/try/agent"
CODE="${1:-import platform; print('hello from', platform.machine(), platform.system())}"

# 1. Ask the endpoint how to call it and how much free time this network has left.
echo "== GET $API"
curl -fsS "$API"
echo

# 2. Run the snippet. The JSON body is built with python3 so any quotes in CODE are escaped.
BODY=$(python3 -c 'import json,sys; print(json.dumps({"language": "python", "code": sys.argv[1]}))' "$CODE")
echo "== POST $API"
curl -sS "$API" -H 'Content-Type: application/json' -d "$BODY" -w '\nHTTP %{http_code}\n'
