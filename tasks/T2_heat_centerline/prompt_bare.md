# Task T2_heat_centerline

A 1 m rod starts at 100 C throughout. Both ends are held at 0 C from t = 0. Thermal diffusivity is 1.0e-4 m^2/s. What is the temperature at the centre of the rod after 1000 seconds, in degrees Celsius? There is no data file for this task.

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
