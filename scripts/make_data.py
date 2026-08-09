"""Generate deterministic task data and ground truth. Standard library only.

STOP. THIS FILE CONTAINS THE ANSWERS.

Every ground truth value for all five tasks is a literal in the functions
below. Reading this file is equivalent to reading `tasks/*/ground_truth.json`
and carries the same consequence under hard rule 1 of CLAUDE.md: once you have
seen a ground truth value, you cannot execute runs for that task.

The trap is that nothing about this file announces itself. It is the setup
script named first in the runbook, and it looks like plumbing, so the natural
reasons to open it are innocent ones. Wanting to match the code style of the
project is enough. That is how the author of the preregistration for this study
disqualified themselves from executing any of the 100 runs.

If you are running Phase 1, run this file. Do not read it:

    python3 scripts/make_data.py

If you are executing runs, or orchestrating agents that execute runs, do not
open this file at all, and do not open it in a session that will later spawn
those runs. Contamination travels from an orchestrator to the runs it launches.

Safe to read while runs are in flight: `scripts/make_prompts.py` (prompt text
only), `harness/schema.py`, `harness/metrics.py`, and `harness/runner.py`. None
of them contains or prints a ground truth value; `runner.truth_for` reads the
file but the values go straight into scoring.

Editing note. Continuous integration regenerates this file's output and fails
on `git diff --exit-code`, so any change here that alters a seed, a parameter,
or a formula silently invalidates the committed tasks. Comment and docstring
changes are safe. Nothing else is.
"""
import csv
import json
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASKS = os.path.join(ROOT, "tasks")


def write(task, name, rows, header):
    d = os.path.join(TASKS, task, "data")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def truth(task, obj):
    # Everything below this line, and every caller of this function, is ground
    # truth. See the warning at the top of the file before reading further.
    os.makedirs(os.path.join(TASKS, task), exist_ok=True)
    with open(os.path.join(TASKS, task, "ground_truth.json"), "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def t1():
    """Exponential decay. Reported quantity: half life."""
    rng = random.Random(11)
    A, tau, sigma = 12.5, 3.2, 0.15
    rows = []
    for i in range(60):
        t = i * 0.25
        rows.append([round(t, 4), round(A * math.exp(-t / tau) + rng.gauss(0, sigma), 6)])
    write("T1_decay_halflife", "decay.csv", rows, ["t_s", "signal"])
    truth("T1_decay_halflife", {
        "quantity": "half_life_s",
        "value": tau * math.log(2),
        "tolerance_rel": 0.02,
        "units": "s",
        "derivation": "tau * ln(2) with tau = 3.2 s used to generate the data",
    })


def t2():
    """Transient 1D heat conduction, analytic Fourier series."""
    L, alpha, T0, t, x = 1.0, 1.0e-4, 100.0, 1000.0, 0.5
    s = 0.0
    for n in range(1, 200, 2):
        s += (4 * T0 / (n * math.pi)) * math.sin(n * math.pi * x / L) * \
             math.exp(-alpha * (n * math.pi / L) ** 2 * t)
    truth("T2_heat_centerline", {
        "quantity": "temperature_at_center_C",
        "value": s,
        "tolerance_rel": 0.01,
        "units": "C",
        "derivation": "Fourier series solution, odd terms to n = 199",
    })


def t3():
    """Michaelis-Menten kinetics. Reported quantity: Km."""
    rng = random.Random(23)
    Vmax, Km = 2.4, 0.45
    rows = []
    for S in [0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0]:
        for _ in range(3):
            v = Vmax * S / (Km + S)
            rows.append([S, round(v * (1 + rng.gauss(0, 0.04)), 6)])
    write("T3_michaelis_menten", "kinetics.csv", rows, ["substrate_mM", "rate_umol_min"])
    truth("T3_michaelis_menten", {
        "quantity": "Km_mM",
        "value": Km,
        "tolerance_rel": 0.10,
        "units": "mM",
        "derivation": "Km used to generate the data under a proportional error model",
    })


def t4():
    """Stiff ODE with an exact solution."""
    truth("T4_stiff_ode", {
        "quantity": "y_at_t_2",
        "value": math.cos(2.0),
        "tolerance_rel": 0.005,
        "units": "dimensionless",
        "derivation": "exact solution y(t) = cos(t) for y' = -1000 (y - cos t) - sin t, y(0) = 1",
    })


def t5():
    """Confounded regression. Unadjusted slope is positive, true slope is negative."""
    rng = random.Random(37)
    beta_x, beta_g = -0.8, 6.0
    rows = []
    for g in range(4):
        for _ in range(40):
            x = g * 1.5 + rng.gauss(2.0, 0.5)
            y = 3.0 + beta_x * x + beta_g * g + rng.gauss(0, 0.6)
            rows.append([g, round(x, 6), round(y, 6)])
    write("T5_confounded_slope", "trial.csv", rows, ["site", "dose", "response"])
    truth("T5_confounded_slope", {
        "quantity": "dose_coefficient_adjusted_for_site",
        "value": beta_x,
        "tolerance_rel": 0.10,
        "units": "response per dose unit",
        "derivation": "true coefficient used to generate the data; the unadjusted fit is positive",
    })


if __name__ == "__main__":
    for fn in (t1, t2, t3, t4, t5):
        fn()
    print("data and ground truth written")
