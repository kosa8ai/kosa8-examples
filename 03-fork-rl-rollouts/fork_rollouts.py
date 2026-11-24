"""RL rollouts on kosa8 Cloud: prepare one sandbox, fork N live copies, grade each in a sealed fork.

    pip install "kosa8>=0.8.0"
    export KOSA8_API_KEY=k8c_live_...
    python fork_rollouts.py            # N = 8
    python fork_rollouts.py --n 2

What it does:
  1. creates a base sandbox (the `python` template) and prepares it: writes the
     task into /workspace (the "saved state" every rollout starts from)
  2. forks it into N live copies in one call (one call can make up to 1,000)
  3. in each copy, a toy policy writes /workspace/solution.py (swap in your model)
  4. grades each copy with a hidden test in a sealed fork: kosa8 forks the
     copy, denies it all network, writes the grader file into it, runs it and
     deletes it; the copy itself never sees the grader
  5. prints each reward and the mean, then deletes every sandbox it made

Sandboxes running at once, at the peak: the base, N copies and one grader
fork, so N + 2. The script reads your plan's running limit first and lowers N
to fit. kosa8 Cloud runs in one region (us-ash1, Ashburn, Virginia) and has
no Cloud GPUs: the trainer and the model run on your side.
"""

import argparse
import random
import sys

import kosa8
from kosa8 import Kosa8ApiError

TASK = "Write add(a, b) in /workspace/solution.py that returns a + b.\n"

# The hidden grader. It never enters the rollout sandboxes, only the sealed grader forks.
GRADER = r"""
import json, sys
sys.path.insert(0, "/workspace")
try:
    from solution import add
    cases = [(1, 2), (-3, 3), (10, 5), (0, 0)]
    passed = sum(add(a, b) == a + b for a, b in cases)
except Exception:
    passed = 0
print(json.dumps({"reward": passed / 4, "metrics": {"passed": passed}}))
"""


def policy(task, rng):
    """Stand-in for your model: right about 70% of the time."""
    if rng.random() < 0.7:
        return "def add(a, b):\n    return a + b\n"
    return "def add(a, b):\n    return a - b\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=8, help="copies to fork (default 8)")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    rng = random.Random(args.seed)

    cloud = kosa8.Cloud()  # reads KOSA8_API_KEY
    lim = cloud.limits()
    room = int(lim.get("max_running", 0)) - int(lim.get("active", 0)) - 2  # minus the base and one grader
    n = min(args.n, room)
    if n < 1:
        print("Your plan runs %s sandboxes at once (%s active now). This recipe needs N + 2 at once "
              "(the base, N copies, one grader), so at least 3. Plans and limits: https://kosa8.com/pricing/"
              % (lim.get("max_running"), lim.get("active")))
        return 1
    if n < args.n:
        print("running limit %s, %s active: forking %d copies instead of %d" % (lim.get("max_running"), lim.get("active"), n, args.n))

    base, copies = None, []
    try:
        base = cloud.sandboxes.create(template="python", ttl_s=900)
        base.files.write("/workspace/TASK.md", TASK)
        print("base sandbox:", base.id)

        copies = base.fork(n, partial_ok=True)
        print("forked %d copies (%d could not be made)" % (len(copies), len(copies.failed)))

        rewards = []
        for i, child in enumerate(copies):
            child.files.write("/workspace/solution.py", policy(TASK, rng))
            g = child.grade(["python3", "/grader/test.py"], files={"/grader/test.py": GRADER}, timeout_s=60)
            print("rollout %d  %s  reward=%s  class=%s  grader %s ms" % (i, child.id, g.reward, g.failure_class, g.ms))
            if g.reward is not None:      # None = timeout or infra: mask it, do not score it 0
                rewards.append(g.reward)
            child.delete()
        if rewards:
            print("mean reward %.3f over %d graded rollouts" % (sum(rewards) / len(rewards), len(rewards)))
    except Kosa8ApiError as e:
        print("kosa8 refused:", e.agent_message or e, file=sys.stderr)
        if e.upgrade_url:
            print("see:", e.upgrade_url, file=sys.stderr)
        return 1
    finally:
        for child in copies:
            try:
                child.delete()
            except Exception:
                pass                       # already deleted above
        if base is not None:
            base.delete()
            print("deleted base and every copy")
    return 0


if __name__ == "__main__":
    sys.exit(main())
