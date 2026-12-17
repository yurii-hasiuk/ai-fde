"""Контрольна точка 1, юніт-тести допоміжних функцій."""
from fakes import Usage

from agent.pricing import format_cost_line


def test_format_cost_line():
    assert format_cost_line(0.0135, 0.027, Usage(2000, 500)) == \
        "[$0.0135 · всього $0.0270 · 2000 вх / 500 вих]"
