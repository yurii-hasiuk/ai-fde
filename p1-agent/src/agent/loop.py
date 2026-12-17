"""Агентний цикл без фреймворку (контрольна точка 4, розділ 1.5 посібника).

Порядок роботи: final_text → tool_use_blocks → make_tool_result → trace_entry → run_tool → run_agent.
Тести: tests/test_cp4_helpers.py, tests/test_cp4_loop.py.
"""
from collections.abc import Awaitable, Callable
from typing import Any, Literal, Protocol

import structlog
from pydantic import BaseModel

from agent.pricing import Price

log = structlog.get_logger()

ToolFn = Callable[..., Awaitable[str]]
MAX_RESULT_CHARS = 20_000


class MessagesAPI(Protocol):
    async def create(self, **kwargs: Any) -> Any: ...


class LLMClient(Protocol):
    """Підходить і AsyncAnthropic(), і FakeClient з тестів."""
    messages: MessagesAPI


class AgentResult(BaseModel):
    answer: str
    stop_reason: Literal["final", "max_steps", "budget"]
    steps: int
    cost_usd: float
    trace: list[dict[str, Any]]


def final_text(content: list[Any]) -> str:
    """Текст усіх блоків type == "text", склеєний без роздільників (tool_use пропускаються).

    Тест: test_cp4_helpers.py::test_final_text
    """
    raise NotImplementedError


def tool_use_blocks(content: list[Any]) -> list[Any]:
    """Усі блоки type == "tool_use" у порядку появи.

    Пастка:
        Модель може повернути КІЛЬКА викликів за раз. content[0] — баг з розбору збою станції 1.

    Тест: test_cp4_helpers.py::test_tool_use_blocks
    """
    raise NotImplementedError


def make_tool_result(tool_use_id: str, output: str, is_error: bool) -> dict[str, Any]:
    """{"type": "tool_result", "tool_use_id": ..., "content": output, "is_error": is_error}.

    Тест: test_cp4_helpers.py::test_make_tool_result
    """
    raise NotImplementedError


def trace_entry(step: int, tool: str, args: dict[str, Any], is_error: bool) -> dict[str, Any]:
    """Запис трасування: {"step", "tool", "input", "is_error"}.

    input — json.dumps(args, ensure_ascii=False): українські аргументи лишаються читабельними
    в логах, а не "\\u0456\\u043c'я".

    Тест: test_cp4_helpers.py::test_trace_entry
    """
    raise NotImplementedError


async def run_tool(tools: dict[str, ToolFn], name: str, args: dict[str, Any]) -> tuple[str, bool]:
    """Виконати один інструмент і НІКОЛИ не кинути виняток назовні.

    Що зробити:
        невідома назва → (f"... Доступні: calculator, read_file", True);
        виклик await tools[name](**args); результат → str, обрізаний до MAX_RESULT_CHARS → (текст, False);
        будь-який виняток → (f"{type(e).__name__}: {e}", True).

    Чому:
        Помилку бачить модель і може виправитись (інший аргумент, інший інструмент).
        Виняток назовні зупинив би весь агент і лишив tool_use без tool_result.

    Тест: test_cp4_helpers.py::test_run_tool*
    """
    raise NotImplementedError


async def run_agent(client: LLMClient, task: str, *, model: str, tools: dict[str, ToolFn],
                    tool_specs: list[dict[str, Any]], price: Price, max_steps: int = 8,
                    budget_usd: float = 0.10, system: str | None = None) -> AgentResult:
    """Агентний цикл з трьома умовами зупинки.

    Що зробити:
        messages = [{"role": "user", "content": task}]; spent = 0.0; trace = []
        for step in range(1, max_steps + 1):
            resp = await client.messages.create(model=model, max_tokens=2048, tools=tool_specs,
                                                messages=messages)   (+ system=system, якщо задано)
            spent += calc_cost(resp.usage, price)
            messages.append({"role": "assistant", "content": resp.content})
            resp.stop_reason != "tool_use" → AgentResult(final_text(...), "final", step, spent, trace)
            для КОЖНОГО блоку з tool_use_blocks: run_tool → make_tool_result, trace_entry, log.info
            messages.append({"role": "user", "content": [усі tool_result]})   ← одним повідомленням
            spent > budget_usd → AgentResult("Зупинено: бюджет ...", "budget", ...)
        після циклу → AgentResult("Зупинено: ліміт ... кроків", "max_steps", max_steps, ...)

    Пастка:
        Бюджет перевіряй ПІСЛЯ додавання tool_result. Інакше в історії лишиться tool_use без відповіді.

    Тест: test_cp4_loop.py
    """
    raise NotImplementedError
