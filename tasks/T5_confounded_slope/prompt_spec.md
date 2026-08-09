# Task T5_confounded_slope

The file data/trial.csv holds results from a trial run at four sites (site, dose, response). Dose levels were not randomised across sites, and site has its own effect on response. Estimate the causal effect of dose on response in response units per dose unit, adjusting for site. Report the adjusted coefficient, not the marginal one.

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
  "task_id": "T5_confounded_slope",
  "quantity": "dose_coefficient_adjusted_for_site",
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
