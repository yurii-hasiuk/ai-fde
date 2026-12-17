"""Завантаження питань з JSON або CSV (контрольна точка 1).

Порядок роботи: read_json_rows → read_csv_rows → read_rows → format_validation_error → load_questions.
Тести: tests/test_cp1_helpers.py (функції), tests/test_cp1_loader.py (load_questions цілком).
"""
from pathlib import Path
from typing import Any

import structlog
from pydantic import BaseModel, ValidationError

from qbank.models import Question

log = structlog.get_logger()


class RowError(BaseModel):
    row: int
    message: str


class LoadReport(BaseModel):
    valid: list[Question]
    errors: list[RowError]


def read_json_rows(path: Path) -> list[dict[str, Any]]:
    """Прочитати JSON-файл зі списком об'єктів.

    Що зробити:
        json.loads(path.read_text(encoding="utf-8")); якщо верхній рівень — не список,
        кинути ValueError з поясненням.

    Пастка:
        Без encoding="utf-8" на Windows українські тексти прочитаються як кракозябри.

    Тест: test_cp1_helpers.py::test_read_json_rows*
    """
    raise NotImplementedError


def read_csv_rows(path: Path) -> list[dict[str, Any]]:
    """Прочитати CSV з колонками id,text,topic,level,tags.

    Що зробити:
        csv.DictReader; колонку tags розбити по ";" у список (порожні елементи — геть).
        Решту значень лишити рядками: "2" → 2 Pydantic перетворить сам.

    Приклад:
        рядок `csv-001,Текст,python,1,tooling;uv` → {"id": "csv-001", ..., "level": "1", "tags": ["tooling", "uv"]}

    Пастка:
        Відкривай файл з newline="" — так радить документація csv, інакше ламаються рядки з переносами.

    Тест: test_cp1_helpers.py::test_read_csv_rows
    """
    raise NotImplementedError


def read_rows(path: Path) -> list[dict[str, Any]]:
    """Вибрати читача за розширенням файлу.

    Що зробити:
        .json → read_json_rows, .csv → read_csv_rows (регістр розширення не важливий),
        інше → ValueError("Непідтримуваний формат: .yaml").

    Тест: test_cp1_loader.py::test_unsupported_format_raises
    """
    raise NotImplementedError


def format_validation_error(error: ValidationError) -> str:
    """Перетворити помилку Pydantic на один рядок для людини.

    Що зробити:
        Для кожного елемента error.errors(): "<поле>: <повідомлення>", де поле — loc,
        з'єднаний крапками; елементи з'єднати "; ".

    Приклад:
        "level: Input should be less than or equal to 4"

    Best practice:
        Користувачу потрібна назва поля й причина, а не traceback на 30 рядків.

    Тест: test_cp1_helpers.py::test_format_validation_error
    """
    raise NotImplementedError


def load_questions(path: Path) -> LoadReport:
    """Завантажити файл і провалідувати кожен рядок окремо.

    Що зробити:
        1. rows = read_rows(path)
        2. Для кожного рядка (нумерація з 1 — enumerate(rows, start=1)):
           - Question.model_validate(raw) у try/except ValidationError;
             помилка → RowError(row=i, message=format_validation_error(e)) + log.warning(...)
           - повторний id → RowError з текстом "id: дублікат '<id>'"; перший запис лишається
        3. Повернути LoadReport(valid=..., errors=...)

    Best practice:
        Невалідний рядок не зупиняє завантаження: користувач хоче побачити ВСІ помилки
        файлу за один запуск, а не виправляти їх по одній.

    Пастка:
        Голий except: сховає справжні баги (наприклад, NameError у твоєму коді). Лови лише ValidationError.

    Тест: test_cp1_loader.py
    """
    raise NotImplementedError
