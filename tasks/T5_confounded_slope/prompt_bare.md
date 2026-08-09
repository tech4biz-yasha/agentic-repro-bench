# Task T5_confounded_slope

The file data/trial.csv has results from a multi site trial (site, dose, response). Estimate the effect of dose on response, as response units per dose unit.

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
