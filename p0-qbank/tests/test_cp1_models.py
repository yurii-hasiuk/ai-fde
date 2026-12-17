"""Контрольна точка 1: модель Question і завантаження даних."""
import pytest
from pydantic import ValidationError

from qbank.models import Question

VALID = {"id": "py-1", "text": "Що таке event loop?", "topic": "python", "level": 2}


def test_valid_question_with_default_tags():
    q = Question.model_validate(VALID)
    assert q.tags == []


def test_topic_is_normalized_to_lowercase():
    q = Question.model_validate({**VALID, "topic": "  Python "})
    assert q.topic == "python"


@pytest.mark.parametrize("level", [0, 5, -1])
def test_level_must_be_between_1_and_4(level):
    with pytest.raises(ValidationError):
        Question.model_validate({**VALID, "level": level})


def test_tags_are_lowercased_stripped_and_deduplicated():
    q = Question.model_validate({**VALID, "tags": ["Async", " async ", "", "Event Loop"]})
    assert q.tags == ["async", "event loop"]


@pytest.mark.parametrize("field", ["id", "text", "topic", "level"])
def test_required_fields(field):
    data = {k: v for k, v in VALID.items() if k != field}
    with pytest.raises(ValidationError):
        Question.model_validate(data)


def test_empty_id_is_invalid():
    with pytest.raises(ValidationError):
        Question.model_validate({**VALID, "id": "  "})


def test_unknown_fields_are_rejected():
    # Помилка в назві поля ("leve") має бути помилкою, а не тихо ігноруватися
    with pytest.raises(ValidationError):
        Question.model_validate({**VALID, "leve": 3})
