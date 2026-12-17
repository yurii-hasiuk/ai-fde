"""Контрольна точка 2: зіставлення зауважень з відомими проблемами, precision і recall."""
import pytest

from reviewer.matching import aggregate, match
from reviewer.models import ExpectedIssue, ReviewComment


def c(file="app.py", start=10, end=None, cat="bug"):
    return ReviewComment(file=file, line_start=start, line_end=end or start, category=cat,
                         severity="high", text="Опис проблеми достатньої довжини")


def e(file="app.py", line=10, cat="bug"):
    return ExpectedIssue(file=file, line=line, category=cat, description="...")


def test_exact_and_tolerance():
    assert match([c(start=12)], [e(line=10)]).tp == 1                  # у межах 3 рядків
    assert match([c(start=14)], [e(line=10)]).tp == 0
    assert match([c(start=5, end=15)], [e(line=10)]).tp == 1           # рядок усередині діапазону


def test_file_must_match():
    r = match([c(file="other.py")], [e()])
    assert (r.tp, r.fp, r.fn) == (0, 1, 1)


def test_one_to_one_matching():
    # Два коментарі на одну проблему: один TP, другий FP — інакше precision завищено
    r = match([c(start=10), c(start=11)], [e(line=10)])
    assert (r.tp, r.fp, r.fn) == (1, 1, 0)


def test_closest_comment_wins():
    r = match([c(start=13), c(start=10)], [e(line=10), e(line=14)])
    assert r.tp == 2
    assert r.pairs == [(0, 1), (1, 0)]


def test_precision_recall():
    r = match([c(start=10), c(start=50), c(start=90)], [e(line=10), e(line=30)])
    assert r.precision == pytest.approx(1 / 3)
    assert r.recall == pytest.approx(1 / 2)


def test_empty_cases_are_defined():
    assert match([], []).precision == 1.0 and match([], []).recall == 1.0
    assert match([], [e()]).recall == 0.0
    assert match([c()], []).precision == 0.0


def test_aggregate_is_micro_average():
    total = aggregate([match([c()], [e()]), match([c(), c(start=40)], [e(line=99)])])
    assert (total.tp, total.fp, total.fn) == (1, 2, 1)
    assert total.precision == pytest.approx(1 / 3)


def test_comment_validation():
    with pytest.raises(ValueError):
        ReviewComment(file="a", line_start=10, line_end=5, category="bug", severity="low", text="x" * 20)
