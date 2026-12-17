"""Критерії рішення пілота, зафіксовані до старту (розділи 7.3 і 7.8)."""
import pytest

from fde.pilot import Criterion, decision, evaluate, is_met, rate_criterion, wilson_lower

CRITERIA = [
    Criterion(name="recall відхилень", metric="recall", op=">=", threshold=0.95),
    Criterion(name="precision", metric="precision", op=">=", threshold=0.70),
    Criterion(name="медіанний час, хв", metric="median_minutes", op="<=", threshold=15),
    Criterion(name="активні юристи", metric="weekly_active", op=">=", threshold=4),
]


def test_all_met_means_scale():
    results = evaluate(CRITERIA, {"recall": 0.957, "precision": 0.72, "median_minutes": 14,
                                  "weekly_active": 4})
    assert all(r.met for r in results)
    assert decision(results) == "scale"


def test_one_miss_means_stop_or_rescope():
    results = evaluate(CRITERIA, {"recall": 0.957, "precision": 0.72, "median_minutes": 22,
                                  "weekly_active": 5})
    assert [r.name for r in results if not r.met] == ["медіанний час, хв"]
    assert decision(results) == "stop_or_rescope"


def test_missing_metric_is_an_error():
    with pytest.raises(KeyError):
        evaluate(CRITERIA, {"recall": 0.99})


def test_point_estimate_vs_lower_bound():
    # 134 зі 140: точкова оцінка проходить поріг 95%, нижня межа інтервалу — ні
    r = rate_criterion(134, 140, 0.95)
    assert r["point_met"] is True and r["lower_met"] is False
    assert r["lower"] == pytest.approx(0.91, abs=0.005)


@pytest.mark.parametrize(("op", "value", "threshold", "ok"), [
    (">=", 0.95, 0.95, True), (">=", 0.94, 0.95, False), ("<=", 15, 15, True), ("<=", 16, 15, False),
])
def test_is_met(op, value, threshold, ok):
    assert is_met(op, value, threshold) is ok


def test_is_met_unknown_operator():
    with pytest.raises(ValueError):
        is_met("==", 1, 1)


def test_wilson_lower():
    assert wilson_lower(134, 140) == pytest.approx(0.91, abs=0.005)
    assert wilson_lower(0, 10) == 0.0
