"""Контрольна точка 1 (тиждень 1, дні 1–2): вартість і історія чату."""
import pytest
from fakes import Usage

from agent.pricing import Conversation, Price, calc_cost

PRICE = Price(input_per_mtok=3.0, output_per_mtok=15.0)


def test_calc_cost_uses_per_million_prices():
    assert calc_cost(Usage(1_000_000, 0), PRICE) == pytest.approx(3.0)
    assert calc_cost(Usage(2000, 500), PRICE) == pytest.approx(0.0135)


def test_conversation_accumulates_cost_and_turns():
    conv = Conversation(PRICE)
    conv.add_user("Привіт")
    first = conv.add_assistant("Вітаю!", Usage(2000, 500))
    conv.add_user("Ще питання")
    conv.add_assistant("Відповідь", Usage(4000, 100))
    assert first == pytest.approx(0.0135)
    assert conv.total_cost == pytest.approx(0.0135 + 0.0135)
    assert conv.turns == 2
    assert [m["role"] for m in conv.messages] == ["user", "assistant", "user", "assistant"]


def test_roles_must_alternate():
    conv = Conversation(PRICE)
    with pytest.raises(ValueError):
        conv.add_assistant("Без питання", Usage())
    conv.add_user("Раз")
    with pytest.raises(ValueError):
        conv.add_user("Два поспіль")
