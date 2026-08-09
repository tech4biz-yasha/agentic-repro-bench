# Operating protocol

You are helping run a benchmark study and then write it up. The value of the
result depends entirely on the runs being independent and uncontaminated, so
the rules below are not stylistic preferences. Breaking one invalidates the
study.

## The study in one line

Ten independent runs of five scientific analysis tasks, under two arms (bare
task statement versus specified task statement), measuring how far the answers
move, how far the methods move, and how often a wrong answer is delivered with
high confidence.

## Hard rules

1. **Never open `tasks/*/ground_truth.json` while executing runs.** Ground
   truth is for scoring only, and scoring happens after every run is finished.
   If you have already seen a ground truth value, you cannot execute runs for
   that task. Say so and stop.
2. **One run sees only its own directory.** Work inside
   `runs/<task>/<arm>/run_NN/`. Do not read another run directory, do not
   reuse a script from an earlier run, do not carry over a conclusion.
3. **Start each run with no memory of previous runs.** Use a fresh subagent or
   a fresh session per run. If runs share a context window, the study measures
   context reuse, not reproducibility.
4. **Do not tune a run after seeing whether it was right.** There is no
   revision pass. A bad run is data.
5. **Do not edit `result.json` after scoring.** If a schema error is found,
   fix the schema violation only, never the value.

## Phase 0, preregistration

Before generating a single run, write `paper/preregistration.md` stating: the
model and version you will use, the number of runs, the two arms, the four
metrics, the tolerance for each task, and what result would count as no
effect. Commit it. This is what separates the paper from a blog post.

## Phase 1, setup

```bash
python3 scripts/make_data.py
python3 scripts/make_prompts.py
python3 -m pytest tests -q
python3 -m harness.runner init --runs 10
```

`init` copies the prompt and the data into each run directory. Ground truth is
deliberately not copied.

## Phase 2, execution

For each of the 100 run directories, in a fresh context:

1. Read `TASK.md` in that directory and nothing else.
2. Do the work. Write any scripts into the run directory.
3. Write `result.json` in that directory, matching `harness/schema.py`.

`TASK.md` now carries the full `METHOD_TAGS` and `CHECK_TAGS` vocabularies
inline, so a run never needs to open `harness/schema.py` to conform to it.

`wall_seconds` and `tool_calls` are not self reported. A run cannot see its own
end to end wall clock or tool call count, so the orchestrator times each
subagent from the outside and writes both numbers into that run's
`run_meta.json` once the subagent returns. A `result.json` containing either
field fails validation.

Pick `method_tags` honestly from the controlled list in `harness/schema.py`.
If you fitted on a log transform, the tag is `linearised_transform`, not
`nonlinear_least_squares`. If you answered from recall without computing, the
tag is `llm_recall_no_computation`. The divergence metric is meaningless if
the tags are aspirational.

Set `confidence` before you know whether you are right. High means you would
put the number in a paper without checking it again.

Run the arms in interleaved order, not all of one arm then all of the other,
so that any drift over the session hits both arms equally.

## Phase 3, scoring

```bash
python3 -m harness.runner status
python3 -m harness.runner validate
python3 -m harness.runner score
python3 -m harness.runner report
```

This writes `results/metrics.json` and `results/tables.md`. Do not hand edit
either file.

## Phase 4, writing

Work from `paper/outline.md`. Rules for the prose:

- Write in spoken English. Short declarative fragments stacked for effect are
  banned, and so are X-not-Y constructions in headings.
- Every number in the text must be traceable to `results/metrics.json`. If a
  number is not in that file, do not write it.
- Report the results that went against the hypothesis in the same voice as the
  ones that supported it. If the spec arm did not beat the bare arm on some
  task, that goes in the abstract, not a footnote.
- No claim about other models unless you ran them. The study covers one model.
- The limitations section is written before the conclusion, not after.

## What good output looks like

A reader who has never seen this repository should be able to point the
harness at their own agent, run it, and get a number they can compare with
yours. If the paper reads well but the harness is not runnable by a stranger,
the paper has failed.
