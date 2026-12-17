"""Контрольна точка 3: CLI через typer."""
from typer.testing import CliRunner

from qbank.cli import app

runner = CliRunner()


def test_search_prints_matching_ids(sample_json):
    result = runner.invoke(app, ["search", "event loop", "--data", str(sample_json)])
    assert result.exit_code == 0
    assert "py-001" in result.output


def test_search_level_filter(sample_json):
    result = runner.invoke(app, ["search", "", "--topic", "llm", "--level", "4",
                                 "--data", str(sample_json)])
    assert result.exit_code == 0
    assert "llm-004" in result.output
    assert "llm-001" not in result.output


def test_search_rejects_level_out_of_range(sample_json):
    result = runner.invoke(app, ["search", "x", "--level", "9", "--data", str(sample_json)])
    assert result.exit_code != 0


def test_search_without_results_says_so(sample_json):
    result = runner.invoke(app, ["search", "kubernetes", "--data", str(sample_json)])
    assert result.exit_code == 0
    assert "Нічого не знайдено" in result.output


def test_stats(sample_json):
    result = runner.invoke(app, ["stats", "--data", str(sample_json)])
    assert result.exit_code == 0
    assert "12" in result.output


def test_validate_exit_code(sample_json, tmp_path):
    bad = runner.invoke(app, ["validate", str(sample_json)])
    assert bad.exit_code == 1
    assert "рядок 13" in bad.output
    good = tmp_path / "ok.json"
    good.write_text('[{"id": "a", "text": "Питання про щось", "topic": "x", "level": 1}]',
                    encoding="utf-8")
    assert runner.invoke(app, ["validate", str(good)]).exit_code == 0


def test_format_question_line():
    from qbank.cli import format_question_line
    from qbank.models import Question

    q = Question.model_construct(id="py-001", text="Що таке event loop?", topic="python", level=2, tags=[])
    assert format_question_line(q) == "py-001\tL2\tpython\tЩо таке event loop?"
