# Paper outline

Working title: *Run to Run Variance in Agentic Scientific Workflows: A
Reproducibility Benchmark*

Target length 8 to 10 pages. Target venues, in order: arXiv cs.SE or cs.AI
once endorsed, SSRN and TechRxiv immediately, Zenodo for the DOI, and JOSS
later for the harness itself as a separate software paper.

## 1. Introduction, about 1 page

The argument in four steps.

- AI agents are being placed inside scientific workflows at national scale.
  The DOE Genesis Mission selected roughly 300 projects in July 2026 and gives
  awardees agent frameworks on shared infrastructure.
- Agent output is not deterministic, and scientific results are expected to be
  reproducible. Those two facts have not been reconciled.
- Existing agent benchmarks score whether a task was completed. They do not
  score whether repeating the task gives the same answer, or the same method.
- This paper measures both, on tasks that have checkable numeric ground truth,
  and releases the harness so the measurement can be repeated on any agent.

State the contribution explicitly as three items: the metric set, the task
suite, the empirical result.

## 2. Related work, about 1 page

Cover, and say clearly what each one does not do:

- Agent coding benchmarks and their pass rate framing.
- Reproducibility in computational science, including the older literature on
  numerical reproducibility across compilers and hardware.
- Non-determinism in LLM inference at fixed temperature.
- Prompt sensitivity work, which is close but measures accuracy against
  phrasing rather than variance across identical repeats.
- Your own earlier finding on specification completeness, cited properly as
  prior work, not restated as new.

## 3. Method, about 2 pages

- Five tasks, one paragraph each: what it asks, why it is scientifically
  representative, and what the failure mode is. Say plainly that T5 is a
  confounding trap and T4 is a stiffness trap, since hiding that from readers
  helps nobody.
- Two arms, with the exact difference between them shown as a figure or an
  appendix listing.
- Ten runs, independence procedure, interleaving.
- The four metrics with their formulas. Justify the geometric mean in WRS in
  one sentence: a failure on any component should not be recoverable by
  strength elsewhere.
- Preregistration, and where it is committed.

## 4. Results, about 2 pages

- Table 1, per task and arm. Table 2, arm level.
- One figure showing the distribution of values per task, both arms, with the
  tolerance band drawn. This is the figure people will screenshot.
- One figure or table showing method signature counts. Correct answers reached
  by different routes are the finding worth naming.
- Silent failure rate called out separately with the actual failing runs
  described, not just counted.

## 5. Discussion, about 1 page

- What this means for a Genesis style workflow where an agent result feeds a
  downstream decision.
- The distinction between an agent that is wrong and an agent that is
  inconsistently right, and why the second is harder to catch in review.
- What a lab should require in a workflow report, expressed as three or four
  concrete items.

## 6. Limitations, about half a page

Written honestly and before the conclusion.

- One model, one time window. Model updates will move these numbers.
- Five tasks is a small suite, chosen for checkability rather than coverage.
- Synthetic data with known parameters is not the same as messy instrument
  data.
- Method tags are self reported by the agent.
- Tolerances were set by the authors and are defensible but not canonical.

## 7. Conclusion and availability

Short. Point at the repository, the Zenodo DOI, and the invitation to run the
harness on other agents and report back.

## Figures to produce

1. Value distribution per task, both arms, tolerance band shaded.
2. Method signature frequency, both arms.
3. WRS by task, paired bars.

## Things to avoid

- Do not claim the benchmark is comprehensive. Claim it is the first
  measurement and that the harness is the contribution.
- Do not name a vendor as better or worse on the basis of one model run.
- Do not put the company anywhere in the paper except the affiliation line.
