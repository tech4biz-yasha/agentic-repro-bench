import importlib.util
import json
import math
import os

import pytest
from harness import metrics, runner, schema

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_script(name):
    """scripts/ is not a package, so load these by path."""
    path = os.path.join(ROOT, "scripts", "%s.py" % name)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _rendered_prompt():
    """The TASK.md body a run actually sees, for one dummy task."""
    mp = _load_script("make_prompts")
    return mp.HEADER.format(
        tid="T", body="b", quantity="q",
        method_tags=mp.tag_block(schema.METHOD_TAGS),
        check_tags=mp.tag_block(schema.CHECK_TAGS),
        orchestrator_only=mp.field_list(schema.ORCHESTRATOR_ONLY),
    )


def r(v, conf="high", tags=("nonlinear_least_squares",)):
    return {"task_id": "T", "quantity": "q", "value": v, "units": "s",
            "confidence": conf, "method": "m", "method_tags": list(tags),
            "libraries": [], "checks_run": []}


def test_median_and_mad():
    assert metrics.median([1, 2, 3]) == 2
    assert metrics.median([1, 2, 3, 4]) == 2.5
    assert metrics.mad([1, 1, 1]) == 0


def test_correct_rate_uses_relative_tolerance():
    assert metrics.correct_rate([10.0, 10.1, 12.0], 10.0, 0.02) == pytest.approx(2 / 3)
    assert metrics.correct_rate([], 10.0, 0.02) == 0.0


def test_correct_rate_handles_zero_truth():
    assert metrics.correct_rate([0.01], 0.0, 0.02) == 1.0


def test_robust_spread_zero_when_identical():
    assert metrics.robust_spread([5.0] * 6) == 0.0
    assert metrics.robust_spread([5.0]) == 0.0


def test_robust_spread_resists_one_outlier():
    tight = [10.0, 10.0, 10.0, 10.0, 10.0]
    with_outlier = tight + [1000.0]
    assert metrics.robust_spread(with_outlier) < 0.01


def test_method_divergence_bounds():
    assert metrics.method_divergence(["a"] * 5) == 0.0
    assert metrics.method_divergence(["a", "b", "c", "d"]) == pytest.approx(1.0)
    mid = metrics.method_divergence(["a", "a", "b", "b"])
    assert 0.0 < mid < 1.0


def test_silent_failure_counts_only_confident_wrong_answers():
    runs = [r(10.0), r(50.0, "high"), r(50.0, "low")]
    assert metrics.silent_failure_rate(runs, 10.0, 0.02) == pytest.approx(1 / 3)


def test_signature_is_order_independent():
    a = metrics.signature(r(1, tags=("monte_carlo", "grid_search")))
    b = metrics.signature(r(1, tags=("grid_search", "monte_carlo")))
    assert a == b


def test_wrs_is_penalised_by_any_weak_component():
    perfect = metrics.wrs(1.0, 0.0, 0.0, 0.0, 0.02)
    assert perfect == pytest.approx(1.0)
    assert metrics.wrs(0.0, 0.0, 0.0, 0.0, 0.02) < 0.2
    assert metrics.wrs(1.0, 0.0, 0.0, 1.0, 0.02) < perfect


def test_summarise_shape():
    out = metrics.summarise([r(10.0), r(10.1)], 10.0, 0.02)
    assert out["n_runs"] == 2
    assert 0.0 <= out["wrs"] <= 1.0
    assert out["distinct_methods"] == 1


def test_schema_accepts_a_good_result():
    assert schema.validate(r(1.0)) == []


def test_schema_rejects_bad_fields():
    bad = r(1.0)
    bad["confidence"] = "certain"
    bad["method_tags"] = ["telepathy"]
    del bad["units"]
    problems = schema.validate(bad)
    assert len(problems) == 3


def test_schema_accepts_known_check_tags_and_an_empty_list():
    good = r(1.0)
    good["checks_run"] = ["residual_rmse", "alternative_estimator"]
    assert schema.validate(good) == []
    good["checks_run"] = []
    assert schema.validate(good) == []


def test_schema_rejects_free_text_check_tags():
    bad = r(1.0)
    bad["checks_run"] = ["I plotted the residuals and they looked fine"]
    problems = schema.validate(bad)
    assert len(problems) == 1
    assert "unknown check tag" in problems[0]


def test_schema_rejects_self_reported_timing_fields():
    for field in schema.ORCHESTRATOR_ONLY:
        bad = r(1.0)
        bad[field] = 12
        problems = schema.validate(bad)
        assert len(problems) == 1
        assert field in problems[0]


def test_run_meta_seeds_the_timing_keys_the_schema_refuses():
    meta = runner.initial_meta("T1_decay_halflife", "bare", 1)
    assert meta["task_id"] == "T1_decay_halflife"
    assert meta["arm"] == "bare"
    assert meta["run_index"] == 1
    for field in schema.ORCHESTRATOR_ONLY:
        assert field in meta
        assert meta[field] is None


def test_compute_summary_reads_timing_from_run_meta(tmp_path, monkeypatch):
    """The timing fields live in run_meta.json now, not result.json."""
    cs = _load_script("compute_summary")
    d = tmp_path / "T1_decay_halflife" / "bare" / "run_01"
    d.mkdir(parents=True)
    # result.json may not carry the timing fields at all; the schema rejects them.
    (d / "result.json").write_text(json.dumps(r(2.24)))
    (d / "run_meta.json").write_text(json.dumps({
        "task_id": "T1_decay_halflife", "arm": "bare", "run_index": 1,
        "wall_seconds": 154.6, "tool_calls": 10, "subagent_tokens": 31978,
    }))
    monkeypatch.setattr(cs, "RUNS_DIR", str(tmp_path))

    records = cs.load_results("T1_decay_halflife", "bare")
    assert len(records) == 1
    assert records[0]["wall_seconds"] == 154.6
    assert records[0]["tool_calls"] == 10
    assert records[0]["subagent_tokens"] == 31978
    assert cs.numbers(records, "wall_seconds") == [154.6]
    assert cs.numbers(records, "subagent_tokens") == [31978]
    # thinking_tokens is absent from both files, so it stays missing rather
    # than becoming a zero. That is the expected outcome, not a failure.
    assert cs.numbers(records, "thinking_tokens") == []


def test_compute_summary_covers_every_orchestrator_field():
    """A field the orchestrator measures but nobody summarises is wasted."""
    cs = _load_script("compute_summary")
    for field in schema.ORCHESTRATOR_ONLY:
        assert field in cs.FIELDS
    # The thinking only figure stays a separate field, so that a null there
    # cannot be quietly satisfied by the subagent token total.
    assert "thinking_tokens" in cs.FIELDS
    assert "thinking_tokens" not in schema.ORCHESTRATOR_ONLY


def test_compute_summary_falls_back_to_result_json(tmp_path, monkeypatch):
    """thinking_tokens is still carried on result.json by the preregistration."""
    cs = _load_script("compute_summary")
    d = tmp_path / "T1_decay_halflife" / "spec" / "run_01"
    d.mkdir(parents=True)
    result = r(2.24)
    result["thinking_tokens"] = 4096
    (d / "result.json").write_text(json.dumps(result))
    (d / "run_meta.json").write_text(json.dumps({
        "task_id": "T1_decay_halflife", "arm": "spec", "run_index": 1,
        "wall_seconds": None, "tool_calls": None,
    }))
    monkeypatch.setattr(cs, "RUNS_DIR", str(tmp_path))

    records = cs.load_results("T1_decay_halflife", "spec")
    assert cs.numbers(records, "thinking_tokens") == [4096]
    # A null in run_meta.json means nobody measured it, not zero.
    assert cs.numbers(records, "wall_seconds") == []


def test_prompts_inline_both_vocabularies():
    """A run only sees TASK.md, so every tag it may use has to be in there."""
    text = _rendered_prompt()
    for tag in schema.METHOD_TAGS + schema.CHECK_TAGS:
        assert tag in text
    assert "one standard deviation" in text


def test_prompt_names_every_field_the_run_must_not_report():
    text = _rendered_prompt()
    for field in schema.ORCHESTRATOR_ONLY:
        assert "`%s`" % field in text
