"""CP2. Мультиагентний граф (tests/test_cp2_fanout.py, розділ 6.2 посібника).

START → fan_out → (Send) subagent × N паралельно → synthesize → END
- fan_out повертає [Send("subagent", SubInput(company=..., agent=name)) for name in deps.agents];
  підключається через add_conditional_edges(START, fan_out, ["subagent"]);
- subagent: deps.subagents[agent](company) з asyncio.wait_for(..., deps.timeout_s);
  виняток або таймаут → SubReport(agent=..., error="...") — одна гілка не валить усю записку;
  повертає {"reports": [report]} — reducer operator.add у State збирає звіти з усіх гілок;
- synthesize: звіти, відсортовані за agent, → deps.synthesizer; total_cost_usd = субагенти + синтез.
"""
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Send

from research.models import AgentName, Note, State, SubReport

SubAgent = Callable[[str], Awaitable[SubReport]]
Synthesizer = Callable[[str, list[SubReport]], Awaitable[Note]]
AGENTS: tuple[AgentName, ...] = ("filings", "news", "risks")


@dataclass
class Deps:
    subagents: dict[AgentName, SubAgent]
    synthesizer: Synthesizer
    timeout_s: float = 60.0
    agents: tuple[AgentName, ...] = field(default=AGENTS)


class SubInput(State):
    agent: AgentName


def make_sends(company: str, agents: tuple[AgentName, ...]) -> list[Send]:
    """Fan-out: [Send("subagent", SubInput(company=company, agent=a)) for a in agents].

    Send створює окремий виклик вузла "subagent" з власним входом — так три субагенти
    отримують одну компанію, але різні ролі, і LangGraph запускає їх паралельно.

    Тест: test_cp2_helpers.py::test_make_sends
    """
    raise NotImplementedError


async def run_subagent_safely(fn: SubAgent, agent: AgentName, company: str, timeout_s: float) -> SubReport:
    """Запустити субагента так, щоб його збій не зламав усю записку.

    Що зробити:
        await asyncio.wait_for(fn(company), timeout_s) → звіт;
        TimeoutError → SubReport(agent=agent, error=f"timeout {timeout_s} с");
        будь-який інший виняток → SubReport(agent=agent, error=f"{type(e).__name__}: {e}").

    Пастка:
        except Exception перед except TimeoutError «з'їсть» таймаут як звичайну помилку.
        Специфічний виняток — першим.

    Тест: test_cp2_helpers.py::test_run_subagent_safely*
    """
    raise NotImplementedError


def total_cost(reports: list[SubReport], note: Note) -> float:
    """Сума cost_usd усіх звітів (включно з тими, що з помилкою) і синтезу.

    Тест: test_cp2_helpers.py::test_total_cost
    """
    raise NotImplementedError


def build_graph(deps: Deps) -> CompiledStateGraph[Any, Any, Any, Any]:
    """START → (make_sends) subagent × N паралельно → synthesize → END.

    Що зробити:
        async def subagent(inp: SubInput) → {"reports": [await run_subagent_safely(...)]}
        async def synthesize(state: State) → звіти, відсортовані за agent, → deps.synthesizer;
            {"note": note, "total_cost_usd": total_cost(...)}
        g.add_node("subagent", subagent, input_schema=SubInput)
        g.add_conditional_edges(START, lambda s: make_sends(s.company, deps.agents), ["subagent"])
        g.add_edge("subagent", "synthesize"); g.add_edge("synthesize", END)

    Чому reports збираються, а не перезаписуються:
        У State поле reports має reducer operator.add. Без нього три паралельні гілки дали б
        InvalidUpdateError (розділ 3.5, збій 4).

    Тест: test_cp2_fanout.py
    """
    raise NotImplementedError
