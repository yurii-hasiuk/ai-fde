"""Вартість виклику й історія чату (контрольна точка 1).

Порядок роботи: calc_cost → format_cost_line → Conversation.add_user → Conversation.add_assistant.
Тести: tests/test_cp1_helpers.py, tests/test_cp1_conversation.py.
"""
from typing import Protocol

from pydantic import BaseModel


class UsageLike(Protocol):
    """Підходить і resp.usage з SDK, і Usage з tests/fakes.py."""
    input_tokens: int
    output_tokens: int


class Price(BaseModel):
    input_per_mtok: float
    output_per_mtok: float


def calc_cost(usage: UsageLike, price: Price) -> float:
    """Вартість одного виклику в доларах.

    Що зробити:
        (input_tokens × input_per_mtok + output_tokens × output_per_mtok) / 1 000 000

    Приклад:
        2000 вхідних і 500 вихідних при $3 / $15 за мільйон → 0.0135

    Пастка:
        Вихідні токени в 3–5 разів дорожчі за вхідні. Не плутай місцями.

    Тест: test_cp1_conversation.py::test_calc_cost_uses_per_million_prices
    """
    raise NotImplementedError


def format_cost_line(cost: float, total: float, usage: UsageLike) -> str:
    """Рядок під відповіддю в чаті.

    Формат:
        "[$0.0135 · всього $0.0270 · 2000 вх / 500 вих]" — долари з 4 знаками після крапки.

    Тест: test_cp1_helpers.py::test_format_cost_line
    """
    raise NotImplementedError


class Conversation:
    """Історія чату у форматі Messages API з підрахунком вартості."""

    def __init__(self, price: Price, system: str | None = None) -> None:
        self.price = price
        self.system = system
        self.messages: list[dict[str, str]] = []
        self.total_cost = 0.0
        self.turns = 0

    def add_user(self, text: str) -> None:
        """Додати {"role": "user", "content": text}.

        Якщо останнє повідомлення вже user — ValueError: API відхилить два user поспіль,
        краще впасти раніше і з зрозумілим текстом.
        """
        raise NotImplementedError

    def add_assistant(self, text: str, usage: UsageLike) -> float:
        """Додати відповідь асистента, оновити total_cost і turns, повернути вартість цього виклику.

        Відповідь без попереднього user (порожня історія або assistant поспіль) — ValueError.
        """
        raise NotImplementedError
