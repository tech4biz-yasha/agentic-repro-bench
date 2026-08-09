"""Paired bootstrap over tasks for the arm level differences.

    python3 scripts/bootstrap_wrs.py

Reads `results/metrics.json` and writes `results/bootstrap.json`. It does not
modify `results/metrics.json` or `results/tables.md`, and it recomputes no
score: every number it consumes was produced by `harness.runner score`.

The headline number of the study is the arm level WRS difference, spec minus
bare, which is a mean over five tasks. Five is small and one task can carry the
mean, so the difference is reported with an interval.

Procedure, fixed in `paper/preregistration.md` before any run executed:

  - the five tasks are the resampling unit; runs within a task are not resampled
  - each resample draws five tasks with replacement
  - the draw is paired: a drawn task brings both its bare and its spec figure,
    which is what makes this a within task comparison
  - 10000 resamples, seed 20260809
  - the interval is the 2.5th and 97.5th percentiles of the resample
    differences, a 95 percent percentile interval

Reading rule, also fixed in advance: an interval containing zero means the
study did not resolve the direction of the effect, whatever the sign of the
point estimate.

What this is not. Resampling five tasks with replacement gives at most a few
dozen distinct resample means, so the interval is coarse and its endpoints
should not be read to two decimal places. It describes how much the arm level
mean depends on which five tasks are in the suite. It says nothing about run to
run variance within a task, which is what robust_spread measures. No p value is
computed and none is reported.

Standard library only, so the result reproduces without numpy.
"""
import json
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(ROOT, "results")

SEED = 20260809
RESAMPLES = 10000
LOW_PCT, HIGH_PCT = 2.5, 97.5
ARMS = ("bare", "spec")

# WRS first: it is the interval quoted in the abstract. The four primitives
# follow, reported in an appendix table under the same procedure and seed.
KEYS = ("wrs", "correct_rate", "robust_spread", "method_divergence",
        "silent_failure_rate")


def percentile(xs, p):
    """Linear interpolation between order statistics, numpy's default method.

    Duplicated in scripts/compute_summary.py on purpose. The harness is frozen
    at the preregistration commit, so neither analysis script adds a shared
    module to it for the sake of fifteen lines.
    """
    s = sorted(xs)
    if not s:
        return None
    if len(s) == 1:
        return s[0]
    k = (len(s) - 1) * p / 100.0
    lo, hi = math.floor(k), math.ceil(k)
    if lo == hi:
        return s[int(k)]
    return s[lo] + (k - lo) * (s[hi] - s[lo])


def usable_tasks(data):
    """Tasks carrying a scored figure for both arms, sorted by name.

    Sorted so the draws depend on the seed alone and not on the key order of
    metrics.json. A task scored in only one arm cannot be paired and is
    excluded; the exclusion is recorded in the output rather than passed over.
    """
    good, skipped = [], []
    for task in sorted(data.get("tasks", {})):
        arms = data["tasks"][task].get("arms", {})
        if all(arm in arms for arm in ARMS):
            good.append(task)
        else:
            skipped.append({"task": task, "arms_present": sorted(arms)})
    return good, skipped


def draw_indices(n, rng):
    """One resample: n task positions drawn with replacement.

    Drawn once and reused across every key, so the WRS interval and the
    primitive intervals rest on the same resamples as well as the same seed.
    """
    return [[rng.randrange(n) for _ in range(n)] for _ in range(RESAMPLES)]


def bootstrap(values_by_arm, draws):
    """values_by_arm maps arm to a list of per task figures, task aligned."""
    bare, spec = values_by_arm["bare"], values_by_arm["spec"]
    n = len(bare)
    point = sum(spec) / n - sum(bare) / n
    diffs = []
    for idx in draws:
        b = sum(bare[i] for i in idx) / n
        s = sum(spec[i] for i in idx) / n
        diffs.append(s - b)
    lo = percentile(diffs, LOW_PCT)
    hi = percentile(diffs, HIGH_PCT)
    contains_zero = lo <= 0.0 <= hi
    return {
        "point_estimate": point,
        "ci_low": lo,
        "ci_high": hi,
        "contains_zero": contains_zero,
        "resample_mean": sum(diffs) / len(diffs),
        "distinct_resample_values": len(set(diffs)),
        "verdict": (
            "direction not resolved" if contains_zero
            else ("spec higher" if point > 0 else "bare higher")
        ),
    }


def main():
    path = os.path.join(RESULTS_DIR, "metrics.json")
    if not os.path.exists(path):
        sys.exit("no %s. Run harness.runner score first." % path)
    with open(path) as f:
        data = json.load(f)

    tasks, skipped = usable_tasks(data)
    if len(tasks) < 2:
        sys.exit("need at least two tasks scored in both arms, found %d" % len(tasks))

    rng = random.Random(SEED)
    draws = draw_indices(len(tasks), rng)

    out = {
        "seed": SEED,
        "resamples": RESAMPLES,
        "interval": "95 percent percentile, %.1f to %.1f" % (LOW_PCT, HIGH_PCT),
        "direction": "spec minus bare",
        "resampling_unit": "task, paired across arms",
        "n_tasks": len(tasks),
        "tasks": tasks,
        "tasks_skipped": skipped,
        "note": (
            "Coarse by construction: %d tasks resampled with replacement gives "
            "few distinct resample means, so endpoints should not be read to "
            "two decimal places. Not a hypothesis test; no p value is computed."
            % len(tasks)
        ),
        "keys": {},
    }
    if skipped:
        print("skipped %d task(s) not scored in both arms: %s"
              % (len(skipped), ", ".join(s["task"] for s in skipped)))

    for key in KEYS:
        values_by_arm = {}
        for arm in ARMS:
            values_by_arm[arm] = [
                data["tasks"][t]["arms"][arm][key] for t in tasks
            ]
        out["keys"][key] = bootstrap(values_by_arm, draws)
        out["keys"][key]["per_task"] = {
            t: {arm: values_by_arm[arm][i] for arm in ARMS}
            for i, t in enumerate(tasks)
        }

    os.makedirs(RESULTS_DIR, exist_ok=True)
    dest = os.path.join(RESULTS_DIR, "bootstrap.json")
    with open(dest, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print("wrote %s" % dest)
    print("  %d tasks, %d resamples, seed %d" % (len(tasks), RESAMPLES, SEED))
    for key in KEYS:
        r = out["keys"][key]
        print("  %-20s %+.4f  95%% CI [%+.4f, %+.4f]  %s"
              % (key, r["point_estimate"], r["ci_low"], r["ci_high"], r["verdict"]))


if __name__ == "__main__":
    main()
