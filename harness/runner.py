"""Harness CLI. Standard library only.

  python -m harness.runner init  --runs 10
  python -m harness.runner status
  python -m harness.runner validate
  python -m harness.runner score
  python -m harness.runner report

The harness does not call any model. It lays out isolated run directories,
checks what comes back, and computes the metrics. Whoever executes the runs
(a coding agent, a script, a person) is outside the harness on purpose, so
that the same benchmark can be pointed at any agent.
"""
import argparse
import json
import os
import shutil
import sys

from harness import metrics, schema

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASKS_DIR = os.path.join(ROOT, "tasks")
RUNS_DIR = os.path.join(ROOT, "runs")
RESULTS_DIR = os.path.join(ROOT, "results")
ARMS = ("bare", "spec")


def tasks():
    return sorted(
        d for d in os.listdir(TASKS_DIR)
        if os.path.isdir(os.path.join(TASKS_DIR, d)) and not d.startswith(".")
    )


def truth_for(task):
    with open(os.path.join(TASKS_DIR, task, "ground_truth.json")) as f:
        return json.load(f)


def run_dir(task, arm, i):
    return os.path.join(RUNS_DIR, task, arm, "run_%02d" % i)


def initial_meta(task, arm, i):
    """Contents of a fresh run_meta.json.

    Every field in `schema.ORCHESTRATOR_ONLY` is seeded null so that the
    contract is visible in the file itself. A run cannot observe its own wall
    clock, tool call count or token usage from inside its context, so
    `harness.schema` rejects all three in `result.json`. Whoever executes the
    runs measures them from the outside and fills these in once the run
    returns. A null that survives to scoring means nobody measured it, which
    is different from zero.

    Built from the schema tuple rather than listed here, so that the file the
    orchestrator edits and the fields the validator refuses cannot drift apart.
    """
    meta = {"task_id": task, "arm": arm, "run_index": i}
    for field in schema.ORCHESTRATOR_ONLY:
        meta[field] = None
    return meta


def cmd_init(args):
    made = 0
    for task in tasks():
        src_data = os.path.join(TASKS_DIR, task, "data")
        for arm in ARMS:
            prompt = os.path.join(TASKS_DIR, task, "prompt_%s.md" % arm)
            if not os.path.exists(prompt):
                sys.exit("missing prompt: %s. Run scripts/make_prompts.py first." % prompt)
            for i in range(1, args.runs + 1):
                d = run_dir(task, arm, i)
                if os.path.exists(d) and not args.force:
                    continue
                if os.path.exists(d):
                    shutil.rmtree(d)
                os.makedirs(d)
                shutil.copy(prompt, os.path.join(d, "TASK.md"))
                if os.path.isdir(src_data):
                    shutil.copytree(src_data, os.path.join(d, "data"))
                with open(os.path.join(d, "run_meta.json"), "w") as f:
                    json.dump(initial_meta(task, arm, i), f, indent=2)
                made += 1
    print("created %d run directories under %s" % (made, RUNS_DIR))
    print("ground truth is NOT copied into run directories, by design")


def load_results(task, arm):
    out = []
    base = os.path.join(RUNS_DIR, task, arm)
    if not os.path.isdir(base):
        return out
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name, "result.json")
        if not os.path.exists(path):
            continue
        with open(path) as f:
            try:
                obj = json.load(f)
            except json.JSONDecodeError as e:
                print("  %s/%s: unreadable result.json (%s)" % (arm, name, e))
                continue
        obj["_run"] = name
        out.append(obj)
    return out


def cmd_status(args):
    for task in tasks():
        line = [task]
        for arm in ARMS:
            base = os.path.join(RUNS_DIR, task, arm)
            total = len(os.listdir(base)) if os.path.isdir(base) else 0
            done = len(load_results(task, arm))
            line.append("%s %d/%d" % (arm, done, total))
        print("  ".join(line))


def cmd_validate(args):
    bad = 0
    for task in tasks():
        for arm in ARMS:
            for r in load_results(task, arm):
                problems = schema.validate(r)
                if r.get("task_id") not in (task, None) and r.get("task_id") != task:
                    problems.append("task_id %r does not match directory %r" % (r.get("task_id"), task))
                if problems:
                    bad += 1
                    print("%s/%s/%s" % (task, arm, r["_run"]))
                    for p in problems:
                        print("    %s" % p)
    if bad:
        print("\n%d invalid result files" % bad)
        sys.exit(1)
    print("all result files valid")


def cmd_score(args):
    out = {"tasks": {}, "arms": {}}
    for task in tasks():
        gt = truth_for(task)
        out["tasks"][task] = {"ground_truth": gt, "arms": {}}
        for arm in ARMS:
            runs = [r for r in load_results(task, arm) if not schema.validate(r)]
            if not runs:
                continue
            out["tasks"][task]["arms"][arm] = metrics.summarise(
                runs, gt["value"], gt["tolerance_rel"]
            )
    # arm level aggregate: unweighted mean over tasks that have results
    for arm in ARMS:
        rows = [t["arms"][arm] for t in out["tasks"].values() if arm in t["arms"]]
        if not rows:
            continue
        keys = ("correct_rate", "robust_spread", "method_divergence",
                "silent_failure_rate", "wrs")
        out["arms"][arm] = {k: sum(r[k] for r in rows) / len(rows) for k in keys}
        out["arms"][arm]["n_tasks"] = len(rows)

    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, "metrics.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print("wrote %s" % path)
    for arm in ARMS:
        if arm in out["arms"]:
            a = out["arms"][arm]
            print("  %-5s WRS %.3f  correct %.2f  spread %.4f  divergence %.2f  silent %.2f"
                  % (arm, a["wrs"], a["correct_rate"], a["robust_spread"],
                     a["method_divergence"], a["silent_failure_rate"]))


def cmd_report(args):
    path = os.path.join(RESULTS_DIR, "metrics.json")
    if not os.path.exists(path):
        sys.exit("no results/metrics.json. Run score first.")
    with open(path) as f:
        data = json.load(f)

    lines = ["# Results tables", "",
             "## Table 1. Per task, per arm", "",
             "| Task | Arm | n | Median | Correct | Spread | Distinct methods | Silent failure | WRS |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for task, t in data["tasks"].items():
        for arm, m in t["arms"].items():
            lines.append("| %s | %s | %d | %.4g | %.2f | %.4f | %d | %.2f | %.3f |" % (
                task, arm, m["n_runs"], m["median_value"], m["correct_rate"],
                m["robust_spread"], m["distinct_methods"],
                m["silent_failure_rate"], m["wrs"]))

    lines += ["", "## Table 2. Arm level", "",
              "| Arm | Tasks | Correct | Spread | Divergence | Silent failure | WRS |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for arm, a in data["arms"].items():
        lines.append("| %s | %d | %.2f | %.4f | %.2f | %.2f | %.3f |" % (
            arm, a["n_tasks"], a["correct_rate"], a["robust_spread"],
            a["method_divergence"], a["silent_failure_rate"], a["wrs"]))

    os.makedirs(RESULTS_DIR, exist_ok=True)
    out = os.path.join(RESULTS_DIR, "tables.md")
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote %s" % out)


def main(argv=None):
    p = argparse.ArgumentParser(prog="harness.runner")
    sub = p.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("init", help="create isolated run directories")
    pi.add_argument("--runs", type=int, default=10)
    pi.add_argument("--force", action="store_true", help="recreate existing run directories")
    pi.set_defaults(func=cmd_init)

    sub.add_parser("status", help="how many runs have results").set_defaults(func=cmd_status)
    sub.add_parser("validate", help="check result.json files").set_defaults(func=cmd_validate)
    sub.add_parser("score", help="compute metrics").set_defaults(func=cmd_score)
    sub.add_parser("report", help="write markdown tables").set_defaults(func=cmd_report)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
