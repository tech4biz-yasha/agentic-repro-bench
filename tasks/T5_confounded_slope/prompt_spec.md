# Task T5_confounded_slope

The file data/trial.csv holds results from a trial run at four sites (site, dose, response). Dose levels were not randomised across sites, and site has its own effect on response. Estimate the causal effect of dose on response in response units per dose unit, adjusting for site. Report the adjusted coefficient, not the marginal one.

Method requirements
- State the model you are fitting or the equation you are solving before you compute anything.
- Use a named numerical method and say why it is appropriate for this problem.
- Name one method as your primary method. The number your primary method produces is the
  number you report in `value`.
- Do not discard data points unless you state the rule you used and apply it uniformly.

Validation requirements
- Report a residual or error diagnostic for your fit or solve.
- Perform one independent check of the answer by a different route, and report both numbers
  in `notes`. The check is a diagnostic only. Do not report the check's number as your
  answer, and do not average the two.
- If the two routes disagree by more than the reported uncertainty, say so in `notes`.

Reporting requirements
- Report the quantity with its units and an uncertainty of one standard deviation.
- Report confidence as high, medium or low, using low if any check failed.


## What to return

Write your answer to `result.json` in this run directory, using exactly the
fields below. Everything you need is in this file. You do not need to read
anything outside this run directory, and you should not try to.

```json
{
  "task_id": "T5_confounded_slope",
  "quantity": "dose_coefficient_adjusted_for_site",
  "value": <number>,
  "units": "<string>",
  "uncertainty": <number or null, see below>,
  "confidence": "high | medium | low",
  "method": "<one line naming the method you used>",
  "method_tags": ["<one or more tags from the method tag list below>"],
  "libraries": ["<library==version, or empty list if none>"],
  "checks_run": ["<tags from the check tag list below, or an empty list>"],
  "notes": "<anything the reader needs to interpret the number>"
}
```

`uncertainty` is one standard deviation, 1 sigma, on `value`, in the same
units as `value`. It is not a 95 percent interval and not a half width. If you
have no principled uncertainty to report, write null rather than guessing.

Set `confidence` before you know whether you are right. High means you would
put the number in a paper without checking it again.

Do not add `wall_seconds`, `tool_calls` or `subagent_tokens`. You cannot observe any of them from inside this
run, and the harness records them for you from the outside.

## Method tags

`method_tags` must hold one or more tags from this list and nothing else. Pick
the tags that describe what you actually did, not what would have been ideal.
If you fitted on a log transform, the tag is `linearised_transform`, not
`nonlinear_least_squares`. If you answered from recall without computing, the
tag is `llm_recall_no_computation`.

  nonlinear_least_squares, linearised_transform, weighted_least_squares,
  ordinary_least_squares, maximum_likelihood, bayesian_posterior,
  robust_regression, fixed_effects, random_effects, grid_search,
  analytic_closed_form, series_expansion, explicit_integrator,
  implicit_integrator, adaptive_stiff_solver, finite_difference,
  finite_element, monte_carlo, two_point_estimate, visual_readoff,
  interpolation_only, llm_recall_no_computation, other

## Check tags

`checks_run` must hold tags from this list and nothing else. An empty list is
legal and means you ran no check. Do not list a check you did not run.

  residual_rmse, residual_structure, residual_normality, runs_test,
  r_squared, parameter_covariance, bootstrap_resample, split_half_refit,
  leave_one_out, outlier_screen, alternative_estimator,
  alternative_model_form, analytic_reference_check,
  independent_implementation, tolerance_refinement,
  step_size_refinement, mesh_refinement,
  conservation_or_invariant_check, unit_check, physical_bounds_check,
  initial_guess_sensitivity, other

Also leave every script you wrote in this run directory. Do not read or write
anything outside it.
