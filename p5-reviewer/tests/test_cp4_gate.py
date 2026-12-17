"""Контрольна точка 4: CI падає, якщо precision або recall просіли більш ніж на 5 п.п."""
import json

from reviewer.gate import format_failure, main, regression_gate

BASE = {"precision": 0.80, "recall": 0.70}


def test_no_regression():
    assert regression_gate(BASE, {"precision": 0.76, "recall": 0.72}) == []


def test_exactly_five_points_is_allowed():
    assert regression_gate(BASE, {"precision": 0.75, "recall": 0.65}) == []


def test_regression_reports_metric_and_drop():
    failures = regression_gate(BASE, {"precision": 0.80, "recall": 0.60})
    assert len(failures) == 1 and "recall" in failures[0] and "10.0" in failures[0]


def test_cli_exit_codes(tmp_path, capsys):
    base, cur = tmp_path / "base.json", tmp_path / "cur.json"
    base.write_text(json.dumps(BASE))
    cur.write_text(json.dumps({"precision": 0.6, "recall": 0.7}))
    assert main([str(base), str(cur)]) == 1
    assert "РЕГРЕСІЯ" in capsys.readouterr().out
    cur.write_text(json.dumps(BASE))
    assert main([str(base), str(cur)]) == 0


def test_format_failure():
    assert format_failure("recall", 0.70, 0.60) == "recall: 70.0% → 60.0% (−10.0 п.п.)"
