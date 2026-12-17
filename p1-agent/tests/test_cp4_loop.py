"""Контрольна точка 4 (тиждень 2): агентний цикл, три умови зупинки, помилки інструментів."""
import pytest
from fakes import FakeClient, Usage, text, tool_calls

from agent.loop import MAX_RESULT_CHARS, run_agent
from agent.pricing import Price

PRICE = Price(input_per_mtok=3.0, output_per_mtok=15.0)
SPECS = [{"name": n, "description": "d", "input_schema": {"type": "object"}}
         for n in ("calculator", "read_file", "boom")]


async def calculator(expression: str) -> str:
    return str(eval(expression, {"__builtins__": {}}))  # лише для тесту


async def read_file(path: str) -> str:
    return "x" * 50_000


async def boom(**_: object) -> str:
    raise RuntimeError("API недоступне")


TOOLS = {"calculator": calculator, "read_file": read_file, "boom": boom}


async def run(client, **kw):
    defaults = dict(model="m", tools=TOOLS, tool_specs=SPECS, price=PRICE)
    return await run_agent(client, "задача", **{**defaults, **kw})


async def test_final_answer_without_tools():
    result = await run(FakeClient([text("Відповідь: 42")]))
    assert result.answer == "Відповідь: 42"
    assert result.stop_reason == "final"
    assert result.steps == 1


async def test_tool_result_goes_back_to_model():
    client = FakeClient([tool_calls(("t1", "calculator", {"expression": "6*7"})), text("42")])
    result = await run(client)
    tool_msg = client.calls[1]["messages"][-1]
    assert tool_msg["role"] == "user"
    assert tool_msg["content"] == [{"type": "tool_result", "tool_use_id": "t1",
                                    "content": "42", "is_error": False}]
    assert result.answer == "42" and result.steps == 2


async def test_parallel_tool_calls_answered_in_one_message():
    # Розбір збою зі станції 1: модель викликала два інструменти в одній відповіді
    client = FakeClient([
        tool_calls(("t1", "calculator", {"expression": "1+1"}),
                   ("t2", "calculator", {"expression": "2+2"})),
        text("готово"),
    ])
    await run(client)
    results = client.calls[1]["messages"][-1]["content"]
    assert [r["tool_use_id"] for r in results] == ["t1", "t2"]
    assert [r["content"] for r in results] == ["2", "4"]


async def test_tool_exception_becomes_is_error_result():
    client = FakeClient([tool_calls(("t1", "boom", {})), text("Не вдалося, бо API недоступне")])
    result = await run(client)
    r = client.calls[1]["messages"][-1]["content"][0]
    assert r["is_error"] is True
    assert "API недоступне" in r["content"]
    assert result.stop_reason == "final"
    assert result.trace[0] == {"step": 1, "tool": "boom", "input": "{}", "is_error": True}


async def test_unknown_tool_is_error_listing_available_tools():
    client = FakeClient([tool_calls(("t1", "send_email", {"to": "x"})), text("ок")])
    await run(client)
    r = client.calls[1]["messages"][-1]["content"][0]
    assert r["is_error"] is True
    assert "calculator" in r["content"]


async def test_tool_output_is_truncated():
    client = FakeClient([tool_calls(("t1", "read_file", {"path": "big.txt"})), text("ок")])
    await run(client)
    assert len(client.calls[1]["messages"][-1]["content"][0]["content"]) == MAX_RESULT_CHARS


async def test_stops_at_max_steps():
    loop_forever = [tool_calls((f"t{i}", "calculator", {"expression": "1"})) for i in range(3)]
    result = await run(FakeClient(loop_forever), max_steps=3)
    assert result.stop_reason == "max_steps"
    assert result.steps == 3


async def test_stops_when_budget_exceeded():
    expensive = Usage(input_tokens=20_000, output_tokens=1_000)   # $0.075 за виклик
    client = FakeClient([tool_calls((f"t{i}", "calculator", {"expression": "1"}), usage=expensive)
                         for i in range(5)])
    result = await run(client, budget_usd=0.10, max_steps=10)
    assert result.stop_reason == "budget"
    assert result.steps == 2
    assert result.cost_usd == pytest.approx(0.15)


async def test_cost_is_summed_over_steps():
    client = FakeClient([tool_calls(("t1", "calculator", {"expression": "1"})), text("ок")])
    result = await run(client)
    assert result.cost_usd == pytest.approx(2 * (1000 * 3 + 200 * 15) / 1e6)
