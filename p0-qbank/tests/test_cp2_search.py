"""Контрольна точка 2: пошук і статистика."""
import pytest

from qbank.bank import DuplicateIdError, QuestionBank
from qbank.models import Question


@pytest.fixture
def bank(sample_json):
    return QuestionBank.load(sample_json)


def ids(questions):
    return [q.id for q in questions]


def test_search_is_case_insensitive(bank):
    assert "py-001" in ids(bank.search("EVENT LOOP"))


def test_search_matches_tags(bank):
    assert ids(bank.search("signals")) == ["ng-002"]


def test_filters_by_topic_and_level(bank):
    assert ids(bank.search("", topic="Python", level=2)) == ["py-001", "py-003"]


def test_results_ranked_by_number_of_matched_words(bank):
    # "async errors": py-004 містить обидва слова, py-001 — лише "async".
    # Ранжування: більше збігів → вище; при рівності — нижчий рівень, потім id.
    result = ids(bank.search("async errors"))
    assert result[0] == "py-004"          # обидва слова
    assert result[1:] == ["py-001"]       # одне слово


def test_empty_query_returns_all_filtered(bank):
    assert len(bank.search("", topic="angular")) == 3


def test_no_results_is_empty_list(bank):
    assert bank.search("kubernetes") == []


def test_get_and_add(bank):
    q = Question(id="new-1", text="Нове питання про тести", topic="python", level=1)
    bank.add(q)
    assert bank.get("new-1") == q
    with pytest.raises(DuplicateIdError):
        bank.add(q)


def test_topic_counts_sorted_by_topic(bank):
    assert bank.topic_counts() == {"angular": 3, "llm": 4, "python": 4, "sql": 1}


def test_stats_include_all_levels(bank):
    s = bank.stats()
    assert s["total"] == 12
    assert s["by_level"] == {1: 3, 2: 4, 3: 3, 4: 2}
