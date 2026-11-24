"""Give an agent's sandbox an API key it can use but cannot read (kosa8 Cloud secrets broker).

    pip install "kosa8>=0.8.0"
    export KOSA8_API_KEY=k8c_live_...      # an admin key: storing a secret needs one
    export OPENAI_API_KEY=sk-...           # the real key, read here on your machine only
    python secrets_broker.py

What it does:
  1. stores OPENAI_API_KEY as the org secret "openai" (upstream https://api.openai.com);
     the value goes up in one request body and no route ever returns it
  2. creates a 2x4 sandbox holding that secret, with no other network
  3. inside the sandbox: prints OPENAI_API_KEY (a placeholder), calls the
     OpenAI models API through the broker (works), and sends the placeholder to
     another host (refused: the sandbox has no route there)
  4. deletes the sandbox (always) and, with --delete-secret, the secret

The script never prints the real key.
"""

import argparse
import os
import sys

import kosa8
from kosa8.errors import Kosa8ApiError

# Run inside the sandbox. Uses curl from the image; prints only what is safe to show.
INSIDE = r"""
set -u
echo "OPENAI_API_KEY in the sandbox: ${OPENAI_API_KEY:0:12}... (${#OPENAI_API_KEY} chars)"
echo "OPENAI_BASE_URL in the sandbox: $OPENAI_BASE_URL"
code=$(curl -s -o /tmp/models.json -w '%{http_code}' -H "Authorization: Bearer $OPENAI_API_KEY" "$OPENAI_BASE_URL/models")
echo "GET models through the broker: HTTP $code"
head -c 120 /tmp/models.json; echo
echo "Sending the placeholder to another host (should fail, no route):"
curl -s -m 10 -o /dev/null -w 'HTTP %{http_code}\n' -H "Authorization: Bearer $OPENAI_API_KEY" https://example.com/ || echo "refused (curl exit $?)"
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="openai", help="secret name (a-z, 0-9, -; at most 32)")
    ap.add_argument("--image", default="kosa8-template/universal-24.04-20261115.2")
    ap.add_argument("--delete-secret", action="store_true", help="delete the org secret afterwards")
    args = ap.parse_args()

    real = os.environ.get("OPENAI_API_KEY", "").strip()
    if not real:
        sys.exit("set OPENAI_API_KEY on this machine (it is stored as a kosa8 secret, never sent into the sandbox)")

    cloud = kosa8.Cloud()  # reads KOSA8_API_KEY
    stored = cloud.secrets.set(
        args.name, real,
        upstream="https://api.openai.com",
        paths=["/v1/"],                        # only the OpenAI API's /v1/ paths
        env={"OPENAI_API_KEY": "{{placeholder}}", "OPENAI_BASE_URL": "{{url}}/v1"},
    )
    print("stored secret:", stored["secret"].get("name"), "->", stored["secret"].get("upstream"),
          "(replaced)" if stored["replaced"] else "(new)")

    box = None
    try:
        # A sandbox with secrets must name a size or image and boots cold.
        # With no egress policy it reaches nothing but its secrets' upstreams, through the broker.
        box = cloud.sandboxes.create(size="2x4", image=args.image, secrets=[args.name], ttl_s=900)
        print("sandbox:", box.id, "holds secrets", box.secrets())
        r = box.exec(["bash", "-c", INSIDE], timeout_s=60)
        print(r.stdout, end="")
        if r.stderr:
            print(r.stderr, end="", file=sys.stderr)
    except Kosa8ApiError as e:
        # 402s (starter_limit, plan_required, spend_cap) carry a message to relay as it is.
        print("kosa8 refused:", e.agent_message or e, file=sys.stderr)
        if e.upgrade_url:
            print("see:", e.upgrade_url, file=sys.stderr)
        return 1
    finally:
        if box is not None:
            box.delete()
            print("deleted sandbox", box.id)
        if args.delete_secret:
            cloud.secrets.delete(args.name)
            print("deleted secret", args.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
