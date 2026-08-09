# Runbook

Order of operations. Nothing here is optional.

## Read this before you open anything

Two files in this repository contain ground truth, and opening either one
disqualifies you from executing runs for the tasks concerned, under hard rule 1
of CLAUDE.md:

- `tasks/*/ground_truth.json`, which is obvious.
- `scripts/make_data.py`, which is not. Every truth value is a literal in that
  file. It is the first command in Phase 1 and it looks like plumbing, so the
  ordinary reasons to open it are innocent ones. Run it, do not read it.

This is not hypothetical. The author of `paper/preregistration.md` opened
`make_data.py` to check the project's code style, saw all five values, and can
no longer execute a single run of this study.

Contamination travels downstream. An orchestrator that has seen the answers
must not spawn the agents that execute runs, even if it passes them nothing but
a directory path. Start Phase 2 in a session that has read neither file.

Safe to read at any point: `scripts/make_prompts.py`, `harness/schema.py`,
`harness/metrics.py`, `harness/runner.py`, and the analysis scripts
`scripts/compute_summary.py` and `scripts/bootstrap_wrs.py`. None contains or
prints a truth value.

If you do get contaminated, say so and stop, then hand execution to a fresh
session. A disclosed contamination costs one session. An undisclosed one costs
the study.

## Day 1, setup and preregistration

1. `git init && git add -A && git commit -m "harness v0.1.0"`
2. Push to GitHub under your own account, so that the commit history is
   authored by you. Authorship matters if this ever goes to JOSS.
3. Write `paper/preregistration.md` and commit it before any run executes.
4. `python3 -m pytest tests -q` must pass.

## Day 1, dry run

Run two runs of T1 only, one per arm, by hand. Check that `result.json`
validates and that you never needed the ground truth file. Delete those runs.
This catches prompt ambiguity before you spend 100 runs on it.

## Day 2, execution

`python3 -m harness.runner init --runs 10` then work through the 100 run
directories in interleaved order, fresh context each time. Expect this to be
the slow part. `python3 -m harness.runner status` tells you where you are.

If a run genuinely cannot produce a number, still write `result.json` with
your best value and `confidence: low`. Do not leave a hole, and do not retry
into a better answer.

## Day 3, scoring and figures

`validate`, `score`, `report`. Then produce the three figures listed in
`paper/outline.md`. Keep the plotting script in `scripts/` and commit it.

## Day 4, writing

Draft against `paper/outline.md`. Every number traceable to
`results/metrics.json`.

## Day 5, release

1. Tag `v0.1.0` and publish a GitHub release so Zenodo mints a DOI.
2. Add the DOI to `CITATION.cff` and the README, then commit.
3. Post the preprint to SSRN and TechRxiv. Request arXiv cs.SE endorsement
   using the submission generated code.
4. Submit the harness to the DOE Genesis open models initiative as a
   benchmark and evaluation contribution, separately from the paper.

## What would make this study worthless

- Runs sharing a context window.
- Seeing ground truth before execution, whether from
  `tasks/*/ground_truth.json` or from `scripts/make_data.py`.
- An orchestrator that has seen ground truth spawning the runs.
- Retrying a run that looked wrong.
- Reporting only the arm level averages and hiding a task where the effect
  reversed.
