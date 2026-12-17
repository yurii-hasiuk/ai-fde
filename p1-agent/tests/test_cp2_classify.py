"""Контрольна точка 2 (дні 3–4): класифікатор через примусовий tool call і Pydantic."""
import pytest
from fakes import Block, FakeClient, Response

from agent.classify import Classification, ClassificationError, classify_question


def tool_answer(data, block_id="tu_1"):
    return Response([Block("tool_use", id=block_id, name="classify", input=data)], "tool_use")


VALID = {"topic": "python", "level": 2, "reasoning": "Питання про asyncio середньої складності"}


async def test_returns_validated_model():
    client = FakeClient([tool_answer(VALID)])
    result = await classify_question(client, "Що таке event loop?", model="m")
    assert result == Classification(**VALID)


async def test_forces_the_tool_and_sends_json_schema():
    client = FakeClient([tool_answer(VALID)])
    await classify_question(client, "Що таке event loop?", model="m")
    call = client.calls[0]
    assert call["tool_choice"] == {"type": "tool", "name": "classify"}
    schema = call["tools"][0]["input_schema"]
    assert schema["properties"]["level"]["maximum"] == 4
    assert "Що таке event loop?" in call["messages"][0]["content"]


async def test_retries_once_with_the_validation_error():
    bad = {"topic": "python", "level": 7, "reasoning": "..."}
    client = FakeClient([tool_answer(bad, "tu_bad"), tool_answer(VALID, "tu_ok")])
    result = await classify_question(client, "Питання", model="m")
    assert result.level == 2
    retry_msgs = client.calls[1]["messages"]
    last = retry_msgs[-1]["content"][0]
    assert last["type"] == "tool_result" and last["tool_use_id"] == "tu_bad"
    assert last["is_error"] is True
    assert "level" in last["content"]           # модель бачить, що саме не так


async def test_gives_up_after_max_attempts():
    bad = {"topic": "cooking", "level": 2, "reasoning": "..."}
    client = FakeClient([tool_answer(bad), tool_answer(bad)])
    with pytest.raises(ClassificationError):
        await classify_question(client, "Питання", model="m")
