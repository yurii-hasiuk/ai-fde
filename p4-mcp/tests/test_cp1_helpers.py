"""Контрольна точка 1, юніт-тести допоміжних функцій сервера."""
import pytest
from conftest import DATA
from mcp.server.mcpserver.exceptions import ToolError
from qbank import Question, QuestionBank

from qbank_mcp.server import check_topic, format_topics, pick_quiz, to_out


@pytest.fixture
def bank():
    return QuestionBank.load(DATA)


def pool(n):
    return [Question.model_construct(id=f"q{i}", text="Питання", topic="llm", level=2, tags=[])
            for i in range(n)]


def test_to_out_drops_tags():
    q = Question.model_construct(id="a", text="Текст питання", topic="sql", level=1, tags=["joins"])
    assert to_out(q).model_dump() == {"id": "a", "text": "Текст питання", "topic": "sql", "level": 1}


def test_check_topic_accepts_known_and_none(bank):
    assert check_topic(bank, "Python") is None
    assert check_topic(bank, None) is None


def test_check_topic_unknown_lists_topics(bank):
    with pytest.raises(ToolError) as exc:
        check_topic(bank, "kubernetes")
    msg = str(exc.value)
    assert "kubernetes" in msg and "angular" in msg and "sql" in msg


def test_pick_quiz_reproducible_and_unique():
    first = pick_quiz(pool(10), 4, seed=42, topic="llm", level=2)
    assert first == pick_quiz(pool(10), 4, seed=42, topic="llm", level=2)
    assert len({q.id for q in first}) == 4


def test_pick_quiz_shortage_explains_numbers():
    with pytest.raises(ToolError) as exc:
        pick_quiz(pool(2), 5, seed=None, topic="llm", level=2)
    assert "2" in str(exc.value) and "5" in str(exc.value)


def test_format_topics():
    assert format_topics({"llm": 4, "sql": 1}) == "llm: 4\nsql: 1"
    assert format_topics({}) == ""
