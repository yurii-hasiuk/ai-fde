"""Контрольна точка 4, юніт-тести допоміжних функцій циклу."""
import json

from fakes import Block

from agent.loop import (
    MAX_RESULT_CHARS,
    final_text,
    make_tool_result,
    run_tool,
    tool_use_blocks,
    trace_entry,
)

MIXED = [Block("text", text="Рахую. "), Block("tool_use", id="a", name="calculator", input={}),
         Block("text", text="Готово."), Block("tool_use", id="b", name="read_file", input={})]


def test_final_text():
    assert final_text(MIXED) == "Рахую. Готово."
    assert final_text([]) == ""


def test_tool_use_blocks():
    assert [b.id for b in tool_use_blocks(MIXED)] == ["a", "b"]


def test_make_tool_result():
    assert make_tool_result("a", "42", False) == {"type": "tool_result", "tool_use_id": "a",
                                                  "content": "42", "is_error": False}


def test_trace_entry_keeps_cyrillic_readable():
    entry = trace_entry(2, "read_file", {"path": "звіт.csv"}, True)
    assert entry == {"step": 2, "tool": "read_file", "input": '{"path": "звіт.csv"}', "is_error": True}
    assert json.loads(entry["input"]) == {"path": "звіт.csv"}


async def ok(x: str) -> str:
    return x * 2


async def boom() -> str:
    raise TimeoutError("сервіс не відповів")


async def huge() -> str:
    return "x" * 50_000


async def number() -> int:
    return 42


TOOLS = {"ok": ok, "boom": boom, "huge": huge, "number": number}


async def test_run_tool_success():
    assert await run_tool(TOOLS, "ok", {"x": "ab"}) == ("abab", False)


async def test_run_tool_exception_is_returned_not_raised():
    output, is_error = await run_tool(TOOLS, "boom", {})
    assert is_error and output == "TimeoutError: сервіс не відповів"


async def test_run_tool_unknown_lists_available():
    output, is_error = await run_tool(TOOLS, "send_email", {})
    assert is_error and "ok" in output and "boom" in output


async def test_run_tool_bad_arguments():
    output, is_error = await run_tool(TOOLS, "ok", {"y": 1})
    assert is_error and "TypeError" in output


async def test_run_tool_truncates():
    output, is_error = await run_tool(TOOLS, "huge", {})
    assert not is_error and len(output) == MAX_RESULT_CHARS


async def test_run_tool_converts_to_str():
    assert await run_tool(TOOLS, "number", {}) == ("42", False)
