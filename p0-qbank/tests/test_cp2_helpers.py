"""Контрольна точка 2, юніт-тести допоміжних функцій."""
import pytest

from qbank.bank import matches_filters, relevance, tokenize
from qbank.models import Question

# model_construct — без валідації: тести CP2 не залежать від того, чи готова модель з CP1
Q = Question.model_construct(id="py-1", text="Що таке event loop?", topic="python", level=2, tags=["async"])


@pytest.mark.parametrize(("query", "words"), [
    ("  Event   LOOP ", ["event", "loop"]), ("", []), ("   ", []), ("async", ["async"]),
])
def test_tokenize(query, words):
    assert tokenize(query) == words


@pytest.mark.parametrize(("topic", "level", "expected"), [
    (None, None, True), ("python", None, True), ("Python", 2, True),
    ("angular", None, False), (None, 3, False), ("python", 3, False),
])
def test_matches_filters(topic, level, expected):
    assert matches_filters(Q, topic, level) is expected


@pytest.mark.parametrize(("words", "score"), [
    (["event", "loop"], 2), (["async", "kafka"], 1), (["kafka"], 0), ([], 0),
])
def test_relevance(words, score):
    assert relevance(Q, words) == score
