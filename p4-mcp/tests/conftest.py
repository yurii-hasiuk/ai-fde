from pathlib import Path

import pytest
from mcp import Client
from qbank import QuestionBank

from qbank_mcp.server import build_server

DATA = Path(__file__).resolve().parents[1] / "data" / "questions.json"


@pytest.fixture
def server():
    return build_server(QuestionBank.load(DATA))


def connect(server):
    """In-process клієнт: справжній протокол MCP без stdio і HTTP.

    Відкривай його в тілі тесту (`async with connect(server) as client:`), а не в async-фікстурі:
    anyio не дозволяє закрити з'єднання в іншій задачі, ніж відкрили.
    """
    return Client(server)


def payload(result):
    """Структурований результат інструмента: список питань або рядок."""
    assert not result.is_error, result.content[0].text
    return result.structured_content["result"]


def error_text(result):
    assert result.is_error, "очікувалась помилка"
    return result.content[0].text
