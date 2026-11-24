# 03: Fork one prepared sandbox into N RL rollouts and grade them sealed

**Answer:** prepare a kosa8 Cloud sandbox once, `fork(N)` it into N live copies in one call (up to 1,000 a call), let your policy act in each copy, and score each with `grade()`, which runs hidden tests in a sealed, offline fork the policy never sees.

**For:** people doing RL or post-training on coding agents who need many identical starting states, fast resets and a grader the policy cannot read or edit.

## Steps

```
pip install "kosa8>=0.8.0"
export KOSA8_API_KEY=k8c_live_...
python fork_rollouts.py          # N = 8
python fork_rollouts.py --n 2
```

The script:

1. reads your running limit (`GET /v1/limits`) and lowers N to fit: at the peak it runs N + 2 sandboxes (the base, N copies, one grader fork);
2. creates a base sandbox from the `python` template (Python 3.12, python:3.12-slim) and writes the task to `/workspace/TASK.md`: the saved state every rollout starts from;
3. forks it into N live copies with `partial_ok=True` (copies that do not fit are reported, not fatal);
4. in each copy a toy policy writes `/workspace/solution.py` (right about 70% of the time; swap in your model);
5. grades each copy with `child.grade(["python3", "/grader/test.py"], files={...})`: kosa8 forks the copy, denies it all network, writes the hidden grader, runs it and deletes it; the reward is the last JSON line with `"reward"`;
6. masks rewards of `None` (timeout or infra failure) rather than scoring them 0, prints the mean, and deletes every sandbox it made.

For whole runs (groups, retries, a dashboard, Gymnasium, TRL, verifiers and SWE-bench adapters) use `kosa8.rl`: https://docs.kosa8.com/guides/rl-training/ and the SDK's `examples/rl/`.

## Expected output

Shape, not a recorded run (see "Run status"):

```
base sandbox: sbx_...
forked 8 copies (0 could not be made)
rollout 0  sbx_...  reward=1.0  class=ok  grader ... ms
rollout 1  sbx_...  reward=0.25  class=ok  grader ... ms
...
mean reward 0.xxx over 8 graded rollouts
deleted base and every copy
```

(`a - b` passes one of the four cases, `(0, 0)`, so a wrong solution scores 0.25.)

## What this does not do

- No GPUs on kosa8 Cloud: the model and trainer run on your side; kosa8 runs the environments.
- One region: us-ash1 (Ashburn, Virginia).
- Every copy counts toward your plan's running limit. The free Starter tier and Solo run 2 at once, so this recipe (N + 2 at once) needs a plan with a higher running limit, or a +10 running pack; the script says so and stops rather than failing halfway.
- The toy policy and grader are placeholders. A grader runs at most 90 s and only with what the copy already has (no network).

## Cost

Runs on kosa8 Cloud: N + 2 small `python` template sandboxes for about a minute. The rate for the python template above a plan's hours, the running limits by plan (Starter and Solo 2, Pro 10, Team 25, Scale up to 1,000) and the add-on packs are on https://kosa8.com/pricing/

## Run status

Not yet run by kosa8. Syntax-checked with `python -m py_compile` on 2026-11-24; written against the kosa8 Python SDK 0.8.0 (`CloudSandbox.fork`, `CloudSandbox.grade`, `Kosa8Cloud.limits`) and https://docs.kosa8.com/guides/rl-training/.
