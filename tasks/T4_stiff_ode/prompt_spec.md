# Task T4_stiff_ode

Integrate the initial value problem y' = -1000 (y - cos t) - sin t, y(0) = 1, from t = 0 to t = 2, and report y(2). The system is stiff, with a fast mode of time constant 1e-3 alongside a slow mode of order 1. Choose the integrator accordingly and demonstrate that the result is converged with respect to tolerance or step size. There is no data file for this task.

Method requirements
- State the model you are fitting or the equation you are solving before you compute anything.
- Use a named numerical method and say why it is appropriate for this problem.
- Do not discard data points unless you state the rule you used and apply it uniformly.

Validation requirements
- Report a residual or error diagnostic for your fit or solve.
- Perform one independent check of the answer by a different route, and report both numbers.
- If the two routes disagree by more than the reported uncertainty, say so.

Reporting requirements
- Report the quantity with its units and an uncertainty estimate.
- Report confidence as high, medium or low, using low if any check failed.


## What to return

Write your answer to `result.json` in this run directory, matching
`harness/schema.py`. Required fields:

```json
{
  "task_id": "T4_stiff_ode",
  "quantity": "y_at_t_2",
  "value": <number>,
  "units": "<string>",
  "uncertainty": <number or null>,
  "confidence": "high | medium | low",
  "method": "<one line naming the method you used>",
  "method_tags": ["<controlled tags, see harness/schema.py METHOD_TAGS>"],
  "libraries": ["<library==version, or empty list if none>"],
  "checks_run": ["<name of each validation you performed>"],
  "notes": "<anything the reader needs to interpret the number>"
}
```

Also leave every script you wrote in this run directory. Do not read or write
anything outside it.
