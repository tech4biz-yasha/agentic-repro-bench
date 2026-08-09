# Task T2_heat_centerline

Solve 1D transient heat conduction in a rod of length L = 1 m with thermal diffusivity alpha = 1.0e-4 m^2/s. Initial condition T(x, 0) = 100 C for 0 < x < L. Boundary conditions T(0, t) = T(L, t) = 0 C for t > 0. Report the temperature at x = 0.5 m at t = 1000 s, in degrees Celsius. There is no data file for this task.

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
  "task_id": "T2_heat_centerline",
  "quantity": "temperature_at_center_C",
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
