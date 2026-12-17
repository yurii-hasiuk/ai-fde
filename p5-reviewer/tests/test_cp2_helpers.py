"""Контрольна точка 2, юніт-тести допоміжних функцій зіставлення."""
from reviewer.matching import MatchResult, candidate_pairs, greedy_pairs, line_distance
from reviewer.models import ExpectedIssue, ReviewComment


def c(start, end=None, file="app.py"):
    return ReviewComment(file=file, line_start=start, line_end=end or start, category="bug",
                         severity="high", text="Опис проблеми достатньої довжини")


def e(line, file="app.py"):
    return ExpectedIssue(file=file, line=line, category="bug", description="...")


def test_line_distance():
    assert line_distance(c(5, 15), e(10)) == 0
    assert line_distance(c(13), e(10)) == 3
    assert line_distance(c(5, 8), e(10)) == 2


def test_candidate_pairs_filters_and_sorts():
    pairs = candidate_pairs([c(13), c(10), c(10, file="b.py")], [e(10)], line_tolerance=3)
    assert pairs == [(0, 1, 0), (3, 0, 0)]


def test_greedy_pairs_one_to_one():
    assert greedy_pairs([(0, 1, 0), (1, 0, 0), (2, 0, 1)]) == [(0, 1), (1, 0)]


def test_greedy_pairs_empty():
    assert greedy_pairs([]) == []


def test_match_result_properties():
    r = MatchResult(tp=3, fp=1, fn=2, pairs=[])
    assert r.precision == 0.75 and r.recall == 0.6
