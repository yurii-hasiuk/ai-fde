"""MCP-сервер бази питань (розділи 4.2 і 4.4 посібника).

CP1 (tests/test_cp1_primitives.py) — build_server(bank) повертає MCPServer з:
- інструментами qbank_search(query, topic?, level?, limit=10),
  qbank_build_quiz(topic, level, n=5, seed?), qbank_add(id, text, topic, level, tags?);
- межами параметрів у схемі: Annotated[int | None, Field(ge=1, le=4)] — SDK сам відхилить level=9;
- помилками через ToolError: її текст доходить до моделі, будь-який інший виняток SDK
  замінює на безликий «Error executing tool» (перевірено на SDK 2.3);
  невідома тема → перелік доступних тем; замало питань для quiz → скільки є і скільки просили;
- ресурсами qbank://topics ("тема: кількість" рядками) і qbank://levels (опис L1–L4);
- промптом interview_plan(role, level), який просить брати питання лише з qbank.
CP2 (tests/test_cp2_tool_design.py): опис кожного інструмента ≥ 80 символів, кожен параметр
названо в описі, опис quiz пояснює відмінність від пошуку.

Логи — лише в stderr: у stdio-режимі stdout належить протоколу.
"""
import random  # noqa: F401 — знадобиться в pick_quiz
import sys
from pathlib import Path

import structlog
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError  # noqa: F401 — для помилок, які бачить модель
from pydantic import BaseModel
from qbank import Question, QuestionBank

structlog.configure(logger_factory=structlog.PrintLoggerFactory(file=sys.stderr))
log = structlog.get_logger()

DATA = Path(__file__).resolve().parents[2] / "data" / "questions.json"

LEVELS = {
    1: "L1 Junior — знає базові поняття, працює за прикладом",
    2: "L2 Middle — самостійно розв'язує типові задачі, пояснює компроміси",
    3: "L3 Senior — проєктує рішення, бачить ризики, навчає інших",
    4: "L4 Expert — задає стандарти для кількох команд, розв'язує нетипові задачі",
}


class QuestionOut(BaseModel):
    id: str
    text: str
    topic: str
    level: int


def to_out(q: Question) -> QuestionOut:
    """Question → QuestionOut (id, text, topic, level; без тегів).

    Best practice:
        Інструмент повертає лише те, що потрібно моделі. Кожне зайве поле — токени й шум у контексті.
    """
    return QuestionOut(id=q.id, text=q.text, topic=q.topic, level=q.level)


def check_topic(bank: QuestionBank, topic: str | None) -> None:
    """Перевірити тему; невідома → ToolError зі списком доступних тем.

    Що зробити:
        topic None — нічого не робити. Інакше topic.lower() має бути серед bank.topic_counts();
        якщо ні — ToolError("Невідома тема 'kubernetes'. Доступні теми: angular, llm, python, sql").

    Чому ToolError:
        У SDK 2.x лише текст ToolError доходить до моделі. Зі списком тем вона виправить виклик сама.

    Тест: test_cp1_helpers.py::test_check_topic*
    """
    raise NotImplementedError


def pick_quiz(pool: list[Question], n: int, seed: int | None, *, topic: str, level: int) -> list[Question]:
    """Вибрати n різних питань з pool.

    Що зробити:
        len(pool) < n → ToolError, де є і скільки питань є, і скільки просили, і що робити далі.
        Інакше random.Random(seed).sample(pool, n).

    Пастка:
        random.sample(...) з глобальним генератором робить seed марним, а тести — нестабільними.
        Окремий random.Random(seed) — відтворюваний вибір.

    Тест: test_cp1_helpers.py::test_pick_quiz*
    """
    raise NotImplementedError


def format_topics(counts: dict[str, int]) -> str:
    """Текст ресурсу qbank://topics: рядки "тема: кількість", з'єднані "\n".

    Тест: test_cp1_helpers.py::test_format_topics
    """
    raise NotImplementedError


def build_server(bank: QuestionBank) -> MCPServer:
    """MCP-сервер з трьома інструментами, двома ресурсами і промптом.

    Що зробити (усе — вкладені функції з декораторами, вони бачать bank через замикання):
        @mcp.tool() qbank_search(query: str, topic: str | None = None,
                                 level: Annotated[int | None, Field(ge=1, le=4)] = None,
                                 limit: Annotated[int, Field(ge=1, le=50)] = 10) -> list[QuestionOut]
            check_topic → bank.search → перші limit → to_out
        @mcp.tool() qbank_build_quiz(topic: str, level: Annotated[int, Field(ge=1, le=4)],
                                     n: Annotated[int, Field(ge=1, le=20)] = 5, seed: int | None = None)
            check_topic → pick_quiz(bank.search("", topic, level), ...) → to_out
        @mcp.tool() qbank_add(id, text, topic, level, tags: list[str] | None = None) -> str
            Question(...) + bank.add; ValidationError і DuplicateIdError → ToolError
        @mcp.resource("qbank://topics") → format_topics(bank.topic_counts())
        @mcp.resource("qbank://levels") → "\n".join(LEVELS.values())
        @mcp.prompt() interview_plan(role: str, level: str) → текст, що просить брати питання лише з qbank

    Docstring кожного інструмента — це опис для моделі (тест CP2): що робить, коли брати,
    що означає кожен параметр, чим quiz відрізняється від пошуку.

    Тести: test_cp1_primitives.py, test_cp2_tool_design.py
    """
    mcp = MCPServer("qbank")
    raise NotImplementedError


def main() -> None:
    build_server(QuestionBank.load(DATA)).run()
