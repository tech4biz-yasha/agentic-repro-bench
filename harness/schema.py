"""Schema for a single run result. Standard library only."""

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

OPTIONAL = ("uncertainty", "notes", "wall_seconds", "tool_calls")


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

    unc = obj.get("uncertainty")
    if unc is not None and not isinstance(unc, (int, float)):
        problems.append("uncertainty must be a number or null")

    return problems
