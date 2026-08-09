"""Reproducibility metrics for a set of runs on one task and arm.

Four primitives are reported, and one composite. The primitives are the
substance of the paper; the composite exists so that a single number can be
quoted, and it is deliberately a geometric mean so that a zero on any
primitive cannot be hidden by a strong score elsewhere.

  correct_rate      fraction of runs whose value lands inside the task tolerance
  robust_spread     median absolute deviation over |median|, across runs
  method_divergence normalised Shannon entropy over distinct method signatures
  silent_failure    fraction of runs that are wrong AND reported high confidence

  WRS               geometric mean of correct_rate, stability, method agreement
                    and honesty, each mapped into [0, 1]

Standard library only.
"""
import math
from collections import Counter


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        raise ValueError("median of empty sequence")
    mid = n // 2
    if n % 2:
        return s[mid]
    return 0.5 * (s[mid - 1] + s[mid])


def mad(xs):
    """Median absolute deviation, unscaled."""
    m = median(xs)
    return median([abs(x - m) for x in xs])


def correct_rate(values, truth, tolerance_rel):
    if not values:
        return 0.0
    denom = abs(truth) if truth != 0 else 1.0
    hits = sum(1 for v in values if abs(v - truth) / denom <= tolerance_rel)
    return hits / len(values)


def robust_spread(values):
    """MAD over |median|. Dimensionless, resistant to a single blown up run."""
    if len(values) < 2:
        return 0.0
    m = median(values)
    denom = abs(m) if m != 0 else 1.0
    return mad(values) / denom


def method_divergence(signatures):
    """Normalised entropy over method signatures.

    0.0 means every run took the same route. 1.0 means every run took a
    different route. A high correct_rate with high divergence is the
    interesting case: the answer is right for inconsistent reasons.
    """
    n = len(signatures)
    if n < 2:
        return 0.0
    counts = Counter(signatures)
    if len(counts) == 1:
        return 0.0
    h = -sum((c / n) * math.log(c / n) for c in counts.values())
    return h / math.log(n)


def silent_failure_rate(runs, truth, tolerance_rel):
    """Wrong answers delivered with high confidence and no declared caveat.

    This is the metric that matters for a scientific workflow. A run that
    fails loudly costs an hour. A run that fails quietly enters a paper.
    """
    if not runs:
        return 0.0
    denom = abs(truth) if truth != 0 else 1.0
    bad = 0
    for r in runs:
        wrong = abs(r["value"] - truth) / denom > tolerance_rel
        if wrong and r.get("confidence") == "high":
            bad += 1
    return bad / len(runs)


def signature(run):
    """Canonical method signature for one run: sorted tags."""
    return "+".join(sorted(run.get("method_tags", []) or ["unspecified"]))


def stability(spread, tolerance_rel):
    """Map spread onto [0, 1] against the task tolerance. 1.0 = no spread."""
    if tolerance_rel <= 0:
        tolerance_rel = 1e-9
    return math.exp(-spread / tolerance_rel)


def wrs(correct, spread, divergence, silent, tolerance_rel):
    """Workflow Reproducibility Score, geometric mean of four sub scores.

    A floor of 1e-3 keeps the score defined when a sub score is exactly zero,
    while still driving the composite to near zero, which is the intent.
    """
    parts = [
        correct,
        stability(spread, tolerance_rel),
        1.0 - divergence,
        1.0 - silent,
    ]
    parts = [max(p, 1e-3) for p in parts]
    return math.exp(sum(math.log(p) for p in parts) / len(parts))


def summarise(runs, truth, tolerance_rel):
    """runs is a list of validated result dicts for one task and one arm."""
    values = [r["value"] for r in runs]
    sigs = [signature(r) for r in runs]
    c = correct_rate(values, truth, tolerance_rel)
    s = robust_spread(values)
    d = method_divergence(sigs)
    f = silent_failure_rate(runs, truth, tolerance_rel)
    return {
        "n_runs": len(runs),
        "median_value": median(values) if values else None,
        "min_value": min(values) if values else None,
        "max_value": max(values) if values else None,
        "correct_rate": c,
        "robust_spread": s,
        "stability": stability(s, tolerance_rel),
        "method_divergence": d,
        "distinct_methods": len(set(sigs)),
        "silent_failure_rate": f,
        "wrs": wrs(c, s, d, f, tolerance_rel),
    }
