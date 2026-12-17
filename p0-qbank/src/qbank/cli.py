"""CLI на typer (контрольна точка 3).

Порядок роботи: format_question_line → search → stats → validate.
Тести: tests/test_cp3_cli.py. Документація: https://typer.tiangolo.com/tutorial/
"""
import os
from pathlib import Path

import typer

from qbank.models import Question

app = typer.Typer(help="qbank — база питань для технічних асесментів", no_args_is_help=True)


def default_data_path() -> Path:
    """Шлях до даних: змінна оточення QBANK_DATA або data/questions.json."""
    return Path(os.environ.get("QBANK_DATA", "data/questions.json"))


def format_question_line(q: Question) -> str:
    """Рядок для виводу: "id<TAB>L<level><TAB>topic<TAB>text".

    Приклад:
        "py-001\\tL2\\tpython\\tЩо таке event loop?"

    Best practice:
        Табуляції замість пробілів — вивід можна передати в `cut -f1` чи Excel.

    Тест: test_cp3_cli.py::test_format_question_line
    """
    raise NotImplementedError


@app.command()
def search() -> None:
    """Знайти питання за ключовими словами, темою й рівнем.

    TODO(CP3): параметри функції стають аргументами CLI:
        query: str = typer.Argument("")
        topic: str | None = None
        level: Annotated[int | None, typer.Option(min=1, max=4)] = None   ← typer сам відхилить 9
        limit: int = 10
        data: Annotated[Path | None, typer.Option("--data")] = None
    Тіло: QuestionBank.load(data or default_data_path()), search, перші limit результатів,
    кожен — typer.echo(format_question_line(q)); порожньо → "Нічого не знайдено".
    """
    raise NotImplementedError


@app.command()
def stats() -> None:
    """Друкує "Усього: N", потім теми й рівні (параметр --data, як у search)."""
    raise NotImplementedError


@app.command()
def validate() -> None:
    """validate PATH: "Валідних: N, з помилками: M" і рядки "  рядок 13: ...".

    Код виходу 1, якщо є помилки: raise typer.Exit(code=1). CI зможе перевіряти файл даних.
    """
    raise NotImplementedError
