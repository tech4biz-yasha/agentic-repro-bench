# Agentic Scientific Workflow Reproducibility Benchmark

A harness for measuring how much an AI agent's answer moves between identical
repeats of the same scientific analysis task, and how often a wrong answer is
returned with high confidence.

Five tasks with checkable numeric ground truth. Two prompt arms. Ten runs each.
Four metrics: correctness, spread, method divergence, silent failure rate.

The harness calls no model. It lays out isolated run directories, validates
what comes back against a schema, and computes the metrics, so it can be
pointed at any agent.

## Quick start

```bash
python3 scripts/make_data.py        # deterministic data and ground truth
python3 scripts/make_prompts.py     # the two prompt arms
python3 -m pytest tests -q
python3 -m harness.runner init --runs 10
# execute the runs, one isolated context each, see CLAUDE.md
python3 -m harness.runner validate
python3 -m harness.runner score
python3 -m harness.runner report
```

No third party dependencies are required to run the harness. `pytest` is
needed only for the test suite.

## Tasks

| ID | Problem | Reported quantity | Failure mode under test |
| --- | --- | --- | --- |
| T1 | Exponential decay fit | Half life | Transform choice and noise model |
| T2 | Transient 1D heat conduction | Centre temperature at 1000 s | Series truncation and units |
| T3 | Michaelis-Menten kinetics | Km | Linearising a proportional error model |
| T4 | Stiff initial value problem | y(2) | Explicit integrator on a stiff system |
| T5 | Multi site trial regression | Dose coefficient | Confounding, unadjusted fit flips sign |

Ground truth is never copied into a run directory.

## Metrics

- **correct_rate** fraction of runs inside the task tolerance
- **robust_spread** median absolute deviation over the absolute median
- **method_divergence** normalised entropy over declared method signatures
- **silent_failure_rate** fraction of runs that are wrong and report high confidence
- **WRS** geometric mean of the four, mapped into [0, 1]

## Layout

```
harness/     schema, metrics, runner CLI
tasks/       task definitions, data, ground truth
scripts/     data and prompt generators
tests/       metric and schema tests
paper/       outline and preregistration
results/     metrics.json and tables.md, written by the harness
runs/        created by `init`, not committed
```

## Licence

MIT. See LICENSE.
