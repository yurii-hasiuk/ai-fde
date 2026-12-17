"""Контрольна точка 1: завантаження JSON і CSV зі звітом про помилки."""
import json

import pytest

from qbank.loader import load_questions


def test_json_loads_valid_and_reports_invalid_rows(sample_json):
    report = load_questions(sample_json)
    assert len(report.valid) == 12
    assert [e.row for e in report.errors] == [13, 14]   # нумерація рядків з 1


def test_error_message_names_the_field(sample_json):
    report = load_questions(sample_json)
    by_row = {e.row: e.message for e in report.errors}
    assert "id" in by_row[13]
    assert "level" in by_row[14]


def test_csv_splits_tags_by_semicolon(sample_csv):
    report = load_questions(sample_csv)
    assert {q.id for q in report.valid} == {"csv-001", "csv-002", "csv-003"}
    assert report.valid[0].tags == ["tooling", "uv"]
    assert [e.row for e in report.errors] == [4]


def test_duplicate_id_is_an_error(tmp_path):
    rows = [{"id": "a", "text": "Перше питання", "topic": "x", "level": 1},
            {"id": "a", "text": "Друге питання", "topic": "x", "level": 1}]
    path = tmp_path / "dup.json"
    path.write_text(json.dumps(rows), encoding="utf-8")
    report = load_questions(path)
    assert len(report.valid) == 1
    assert report.errors[0].row == 2
    assert "дублікат" in report.errors[0].message


def test_unsupported_format_raises(tmp_path):
    path = tmp_path / "q.yaml"
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError):
        load_questions(path)
