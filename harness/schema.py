"""Schema for a single run result. Standard library only.

Field conventions that the prompts and this file must agree on:

`uncertainty` is one standard deviation, 1 sigma, on `value`, in the same units
as `value`. It is not a 95 percent interval, not a half width and not a
confidence interval of any other coverage. A run with no principled uncertainty
writes null rather than guessing. The spec arm asks runs to compare two routes
against "the reported uncertainty", and that comparison only means anything if
every run reports the same multiple of sigma.

The fields in `ORCHESTRATOR_ONLY` are deliberately absent. A run cannot observe
its own end to end wall clock, its own tool call count, or its own token usage
from inside its context, so self reported values were noise. The orchestrator
writes all three into `run_meta.json` after the run finishes, where they can be
measured from outside. A result file that carries any of them is a schema
violation.

`subagent_tokens` is the total token count the orchestrator observes for the
run, prompt and output and thinking together. It is not a thinking only figure
and must not be reported as one. `thinking_tokens`, which would be that figure,
is a separate optional key a run may carry on `result.json` if it can somehow
observe it. `validate` does not reject unknown keys, so it is allowed through,
and it is expected to be null throughout.
"""

CONFIDENCE = ("high", "medium", "low")

# Controlled vocabulary for how the answer was obtained. The agent picks from
# this list. Free text goes in `method`; the tags are what the divergence
# metric is computed on, so they must be a closed set.
METHOD_TAGS = (
    # fitting
    "nonlinear_least_squares",
    "linearised_transform",
    "weighted_least_squares",
    "ordinary_least_squares",
    "maximum_likelihood",
    "bayesian_posterior",
    "robust_regression",
    "fixed_effects",
    "random_effects",
    "grid_search",
    # solving
    "analytic_closed_form",
    "series_expansion",
    "explicit_integrator",
    "implicit_integrator",
    "adaptive_stiff_solver",
    "finite_difference",
    "finite_element",
    "monte_carlo",
    # shortcuts
    "two_point_estimate",
    "visual_readoff",
    "interpolation_only",
    "llm_recall_no_computation",
    "other",
)

# Controlled vocabulary for what the run did to check its own answer, on the
# same principle as METHOD_TAGS: free text goes in `notes`, and anything that
# gets counted or compared across runs has to come from a closed set. An empty
# `checks_run` is legal and means no check was performed.
CHECK_TAGS = (
    # fit diagnostics
    "residual_rmse",
    "residual_structure",
    "residual_normality",
    "runs_test",
    "r_squared",
    "parameter_covariance",
    # resampling and subsetting
    "bootstrap_resample",
    "split_half_refit",
    "leave_one_out",
    "outlier_screen",
    # alternative routes to the same number
    "alternative_estimator",
    "alternative_model_form",
    "analytic_reference_check",
    "independent_implementation",
    # numerical convergence
    "tolerance_refinement",
    "step_size_refinement",
    "mesh_refinement",
    "conservation_or_invariant_check",
    # sanity
    "unit_check",
    "physical_bounds_check",
    "initial_guess_sensitivity",
    "other",
)

# Fields the orchestrator owns. A run that reports them is guessing. These are
# seeded null into run_meta.json by `harness.runner init` and filled in from
# outside once the run returns.
ORCHESTRATOR_ONLY = ("wall_seconds", "tool_calls", "subagent_tokens")

REQUIRED = (
    "task_id",
    "quantity",
    "value",
    "units",
    "confidence",
    "method",
    "method_tags",
    "libraries",
    "checks_run",
)

OPTIONAL = ("uncertainty", "notes")


def validate(obj):
    """Return a list of problems. An empty list means the result is usable."""
    problems = []
    if not isinstance(obj, dict):
        return ["result is not a JSON object"]

    for key in REQUIRED:
        if key not in obj:
            problems.append("missing required field: %s" % key)

    if "value" in obj and not isinstance(obj["value"], (int, float)):
        problems.append("value must be a number, got %r" % type(obj["value"]).__name__)

    if "confidence" in obj and obj["confidence"] not in CONFIDENCE:
        problems.append("confidence must be one of %s" % (CONFIDENCE,))

    tags = obj.get("method_tags")
    if not isinstance(tags, list) or not tags:
        problems.append("method_tags must be a non empty list")
    else:
        for tag in tags:
            if tag not in METHOD_TAGS:
                problems.append("unknown method tag: %s" % tag)

    for key in ("libraries", "checks_run"):
        if key in obj and not isinstance(obj[key], list):
            problems.append("%s must be a list" % key)

    checks = obj.get("checks_run")
    if isinstance(checks, list):
        for tag in checks:
            if tag not in CHECK_TAGS:
                problems.append("unknown check tag: %s" % tag)

    unc = obj.get("uncertainty")
    if unc is not None and not isinstance(unc, (int, float)):
        problems.append("uncertainty must be a number or null")

    for key in ORCHESTRATOR_ONLY:
        if key in obj:
            problems.append(
                "%s is written by the orchestrator into run_meta.json, "
                "not self reported in result.json" % key
            )

    return problems
