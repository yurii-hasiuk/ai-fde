"""Контрольна точка 1, юніт-тести допоміжних функцій. Починай з цього файлу."""
import json

import pytest
from pydantic import BaseModel, Field, ValidationError

from qbank.loader import format_validation_error, read_csv_rows, read_json_rows
from qbank.models import normalize_tags, normalize_topic


@pytest.mark.parametrize(("raw", "expected"), [("  Python ", "python"), ("LLM", "llm"), ("sql", "sql")])
def test_normalize_topic(raw, expected):
    assert normalize_topic(raw) == expected


@pytest.mark.parametrize(("raw", "expected"), [
    (["Async", " async ", "", "Event Loop"], ["async", "event loop"]),
    (["b", "a", "B"], ["b", "a"]),                     # порядок першої появи
    ([], []),
    (["  ", ""], []),
])
def test_normalize_tags(raw, expected):
    assert normalize_tags(raw) == expected


def test_read_json_rows(tmp_path):
    path = tmp_path / "q.json"
    path.write_text(json.dumps([{"id": "a", "text": "Питання"}], ensure_ascii=False), encoding="utf-8")
    assert read_json_rows(path) == [{"id": "a", "text": "Питання"}]


def test_read_json_rows_rejects_non_list(tmp_path):
    path = tmp_path / "q.json"
    path.write_text('{"id": "a"}', encoding="utf-8")
    with pytest.raises(ValueError):
        read_json_rows(path)


def test_read_csv_rows(sample_csv):
    rows = read_csv_rows(sample_csv)
    assert rows[0]["id"] == "csv-001"
    assert rows[0]["tags"] == ["tooling", "uv"]
    assert rows[0]["level"] == "1"          # рядком: перетворення — справа Pydantic
    assert len(rows) == 4


def test_format_validation_error():
    class M(BaseModel):
        level: int = Field(le=4)
        name: str

    with pytest.raises(ValidationError) as exc:
        M.model_validate({"level": 9})
    msg = format_validation_error(exc.value)
    assert msg.startswith("level: ")
    assert "; name: " in msg
