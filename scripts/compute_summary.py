"""Summarise per run compute, for reporting alongside the scores.

    python3 scripts/compute_summary.py

Reads `runs/<task>/<arm>/run_NN/run_meta.json` and `result.json`, and writes
`results/compute.json`.

`wall_seconds`, `tool_calls` and `subagent_tokens` were originally self reported
in `result.json`, or in the case of tokens not measured at all. They are now
measured by the orchestrator from outside the run and written into that run's
`run_meta.json`, because nothing inside a run can observe its own wall clock,
tool call count or token usage. `harness.schema` rejects all three in
`result.json`. So each compute field is taken from `run_meta.json` when present
and from `result.json` otherwise. The fallback keeps `thinking_tokens` working,
which the preregistration still carries as an optional extra key on
`result.json`.

This script computes no score. It does not read, write, or otherwise touch
`results/metrics.json` or `results/tables.md`, and it never opens a ground
truth file. It exists because adaptive thinking is a confound: the spec prompt
is longer and asks for more work, so a spec arm win could be bought with
compute rather than earned by specification. See `paper/preregistration.md`,
section "Secondary measures: compute".

Median and interquartile range rather than mean and standard deviation, since
one stalled run would drag a mean around.

Standard library only.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS_DIR = os.path.join(ROOT, "runs")
RESULTS_DIR = os.path.join(ROOT, "results")
ARMS = ("bare", "spec")

# The four compute fields preregistered in paper/preregistration.md.
#
# The first three are measured by the orchestrator and read from run_meta.json.
# subagent_tokens is a total: prompt, output and thinking together, which is
# what the agent harness reports. It is not a thinking only figure, and the
# paper must not describe it as one.
#
# thinking_tokens is the thinking only figure, still self reported on
# result.json, and expected null throughout because nothing inside a run can
# observe it. That is a recorded outcome rather than an error, and it shows up
# as n_missing.
FIELDS = ("wall_seconds", "tool_calls", "subagent_tokens", "thinking_tokens")


def percentile(xs, p):
    """Linear interpolation between order statistics, numpy's default method.

    Duplicated in scripts/bootstrap_wrs.py on purpose. The harness is frozen at
    the preregistration commit, so neither analysis script adds a shared module
    to it for the sake of fifteen lines.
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


def summarise_field(values, n_runs):
    """values holds only the runs that reported a usable number for this field."""
    n = len(values)
    out = {"n_runs": n_runs, "n_reported": n, "n_missing": n_runs - n}
    if not values:
        out.update({"median": None, "q1": None, "q3": None, "iqr": None,
                    "min": None, "max": None})
        return out
    q1 = percentile(values, 25)
    q3 = percentile(values, 75)
    out.update({
        "median": percentile(values, 50),
        "q1": q1,
        "q3": q3,
        "iqr": q3 - q1,
        "min": min(values),
        "max": max(values),
    })
    return out


def tasks():
    if not os.path.isdir(RUNS_DIR):
        return []
    return sorted(
        d for d in os.listdir(RUNS_DIR)
        if os.path.isdir(os.path.join(RUNS_DIR, d)) and not d.startswith(".")
    )


def read_json(path, label):
    """Parse one JSON file, or return None and say why."""
    if not os.path.exists(path):
        return None
    with open(path) as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            print("  unreadable %s (%s)" % (label, e))
            return None


def load_results(task, arm):
    """One compute record per completed run under this task and arm, in run order.

    A run counts as completed when it has a `result.json`, which is the same
    rule `harness.runner` uses, so the run counts here match the ones in
    `results/metrics.json`. The compute fields are then overlaid from
    `run_meta.json`, which is where the orchestrator records them.
    """
    out = []
    base = os.path.join(RUNS_DIR, task, arm)
    if not os.path.isdir(base):
        return out
    for name in sorted(os.listdir(base)):
        rel = "%s/%s/%s" % (task, arm, name)
        result = read_json(os.path.join(base, name, "result.json"), rel + "/result.json")
        if result is None:
            continue
        meta = read_json(os.path.join(base, name, "run_meta.json"), rel + "/run_meta.json") or {}
        record = dict(result)
        for field in FIELDS:
            if meta.get(field) is not None:
                record[field] = meta[field]
        out.append(record)
    return out


def numbers(results, field):
    """Usable numeric values for one field. Missing, null and non numeric are dropped.

    bool is excluded explicitly: it is a subclass of int in Python and a True
    in a token count is a data error, not a count of one.
    """
    vals = []
    for r in results:
        v = r.get(field)
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            continue
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            continue
        vals.append(v)
    return vals


def main():
    task_list = tasks()
    if not task_list:
        sys.exit("no run directories under %s. Run harness.runner init first." % RUNS_DIR)

    out = {
        "fields": list(FIELDS),
        "note": (
            "Compute is reported alongside WRS because adaptive thinking is a "
            "confound. A spec arm gain that comes with a large compute gap is "
            "reported as confounded, per the preregistration."
        ),
        "tasks": {},
        "arms": {},
    }

    # Per task and arm.
    per_arm_runs = {arm: [] for arm in ARMS}
    per_arm_task_medians = {arm: {f: {} for f in FIELDS} for arm in ARMS}
    for task in task_list:
        out["tasks"][task] = {"arms": {}}
        for arm in ARMS:
            results = load_results(task, arm)
            if not results:
                continue
            per_arm_runs[arm].extend(results)
            cell = {"n_runs": len(results), "fields": {}}
            for field in FIELDS:
                vals = numbers(results, field)
                stats = summarise_field(vals, len(results))
                cell["fields"][field] = stats
                if stats["median"] is not None:
                    per_arm_task_medians[arm][field][task] = stats["median"]
            out["tasks"][task]["arms"][arm] = cell

    # Arm level. Two views, because they answer different questions.
    #   pooled: median over every run in the arm. Dominated by whichever task
    #           happens to be slowest, so it describes the arm as executed.
    #   per_task_median: the task medians the pooled figure is built from, so a
    #           reader can see one task carrying the number. This parallels the
    #           unweighted mean over tasks used for the scores.
    for arm in ARMS:
        results = per_arm_runs[arm]
        if not results:
            continue
        entry = {"n_runs": len(results), "fields": {}}
        for field in FIELDS:
            stats = summarise_field(numbers(results, field), len(results))
            stats["per_task_median"] = per_task_median = per_arm_task_medians[arm][field]
            medians = list(per_task_median.values())
            stats["median_of_task_medians"] = percentile(medians, 50) if medians else None
            entry["fields"][field] = stats
        out["arms"][arm] = entry

    # Spec over bare on the pooled medians, the number the confounding rule
    # keys on. Null when either arm has nothing to report for that field.
    ratios = {}
    for field in FIELDS:
        a = out["arms"].get("bare", {}).get("fields", {}).get(field, {}).get("median")
        b = out["arms"].get("spec", {}).get("fields", {}).get(field, {}).get("median")
        ratios[field] = (b / a) if (a not in (None, 0) and b is not None) else None
    out["ratio_spec_over_bare"] = ratios

    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, "compute.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print("wrote %s" % path)

    for arm in ARMS:
        if arm not in out["arms"]:
            continue
        a = out["arms"][arm]
        bits = []
        for field in FIELDS:
            s = a["fields"][field]
            if s["median"] is None:
                bits.append("%s n/a (%d/%d missing)" % (field, s["n_missing"], s["n_runs"]))
            else:
                bits.append("%s %.4g [%.4g, %.4g]" % (field, s["median"], s["q1"], s["q3"]))
        print("  %-5s n %d  %s" % (arm, a["n_runs"], "  ".join(bits)))

    for field in FIELDS:
        r = ratios[field]
        if r is not None:
            print("  ratio spec/bare %-15s %.3f" % (field, r))


if __name__ == "__main__":
    main()
