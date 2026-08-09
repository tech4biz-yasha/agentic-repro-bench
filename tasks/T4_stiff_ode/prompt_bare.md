# Task T4_stiff_ode

Solve y' = -1000 (y - cos t) - sin t with y(0) = 1 and report y at t = 2. There is no data file for this task.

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
