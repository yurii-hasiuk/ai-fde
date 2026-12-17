"""Граф асистента асесменту.

CP1 (tests/test_cp1_graph.py): parse_resume → draft_plan → finalize при require_review=False.
- залежності (LLM, сповіщення) приходять через Deps — так граф тестується без API;
- draft_plan викликає deps.planner(profile, comments), збільшує attempts, status="awaiting_review";
- finalize: status "approved", якщо він не "escalated";
- run_config(thread_id): {"configurable": {"thread_id": ...}, "recursion_limit": RECURSION_LIMIT}.

CP2 (tests/test_cp2_review.py): при require_review=True після draft_plan:
  notify_reviewer → human_review.
- notify_reviewer: deps.notifier(thread_id, plan); thread_id бери з config["configurable"];
  окремий вузол, бо вузол з interrupt() при відновленні виконується з початку;
- human_review: interrupt({"type": "approve_plan", "attempt": ..., "plan": plan.model_dump()}),
  потім Command(goto=..., update=...) за action:
    approve → finalize; edit → валідований новий plan → finalize;
    reject → comment у comments → draft_plan, або status="escalated" → finalize,
    якщо attempts >= MAX_ATTEMPTS.
  Для вузла з Command потрібно add_node(..., destinations=("finalize", "draft_plan")).

Посібник: розділи 3.2 і 3.5.
"""
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph

from assessor.models import CandidateProfile, InterviewPlan, State

MAX_ATTEMPTS = 3
RECURSION_LIMIT = 25


@dataclass
class Deps:
    parse_resume: Callable[[str], Awaitable[CandidateProfile]]
    planner: Callable[[CandidateProfile, list[str]], Awaitable[InterviewPlan]]
    notifier: Callable[[str, InterviewPlan], Awaitable[None]]


def run_config(thread_id: str) -> RunnableConfig:
    """Конфігурація виклику графа.

    Що зробити:
        {"configurable": {"thread_id": thread_id}, "recursion_limit": RECURSION_LIMIT}

    Чому явний ліміт:
        У LangGraph 1.2 за замовчуванням 10 007 кроків. Зациклений граф із LLM у кожному вузлі
        до цієї межі — тисячі платних запитів (розділ 3.5, збій 5).

    Тест: test_cp1_graph.py::test_run_config_sets_explicit_recursion_limit
    """
    raise NotImplementedError


def review_payload(state: State) -> dict[str, Any]:
    """Що побачить людина в interrupt().

    Що зробити:
        {"type": "approve_plan", "attempt": state.attempts, "plan": state.plan.model_dump()}

    Best practice:
        Payload — звичайний dict, що серіалізується в JSON: він піде в checkpoint і через SSE в браузер.
        Pydantic-об'єкт тут зламає серіалізацію.

    Тест: test_cp2_helpers.py::test_review_payload
    """
    raise NotImplementedError


def route_decision(decision: dict[str, Any], attempts: int,
                   max_attempts: int = MAX_ATTEMPTS) -> tuple[str, dict[str, Any]]:
    """Перетворити рішення людини на (наступний вузол, оновлення стану). Чиста функція — без LLM і графа.

    Що зробити:
        {"action": "approve"}             → ("finalize", {"status": "approved"})
        {"action": "edit", "plan": {...}} → ("finalize", {"plan": InterviewPlan.model_validate(...),
                                                         "status": "approved"})
        {"action": "reject", "comment": c}:
            attempts >= max_attempts      → ("finalize", {"comments": [c], "status": "escalated"})
            інакше                        → ("draft_plan", {"comments": [c]})
        інша дія                          → ValueError

    Best practice:
        Логіку рішень винесено з вузла: її легко протестувати всіма гілками без interrupt і checkpointer.
        Вузол human_review лишається тонким: interrupt() → route_decision → Command.

    Пастка:
        Невалідний відредагований план має впасти тут (ValidationError), а не зберегтися в стан.

    Тест: test_cp2_helpers.py::test_route_decision*
    """
    raise NotImplementedError


def build_graph(deps: Deps, checkpointer: BaseCheckpointSaver[Any] | None = None, *,
                require_review: bool = True) -> CompiledStateGraph[Any, Any, Any, Any]:
    """Зібрати граф.

    Вузли (async-замикання над deps усередині цієї функції):
        parse_resume(state)            → {"profile": await deps.parse_resume(state.resume)}
        draft_plan(state)              → {"plan": await deps.planner(profile, state.comments),
                                          "attempts": state.attempts + 1, "status": "awaiting_review"}
        notify_reviewer(state, config) → await deps.notifier(config["configurable"]["thread_id"], state.plan)
        human_review(state)            → decision = interrupt(review_payload(state));
                                          goto, update = route_decision(decision, state.attempts);
                                          return Command(goto=goto, update=update)
        finalize(state)                → status "approved", якщо він не "escalated"

    Ребра:
        START → parse_resume → draft_plan
        require_review=False: draft_plan → finalize
        require_review=True:  draft_plan → notify_reviewer → human_review → (Command) → finalize | draft_plan
        finalize → END
        Для human_review: add_node(..., destinations=("finalize", "draft_plan")).

    Пастка:
        notify_reviewer — окремий вузол. У вузлі з interrupt() він виконувався б при кожному
        відновленні (розділ 3.5, збій 1). Тест test_notification_sent_once_per_draft_despite_resume це ловить.

    Тести: test_cp1_graph.py, test_cp2_review.py, test_cp3_persistence.py
    """
    raise NotImplementedError
