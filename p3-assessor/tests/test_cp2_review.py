"""Контрольна точка 2: людина в циклі — approve, edit, reject і побічні ефекти."""
from conftest import RESUME, make_plan
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from assessor.graph import MAX_ATTEMPTS, build_graph, run_config


async def start(rec, thread="t1"):
    graph = build_graph(rec.deps(), InMemorySaver())
    result = await graph.ainvoke({"resume": RESUME}, run_config(thread))
    return graph, result


async def test_pauses_for_review_with_plan_payload(rec):
    graph, result = await start(rec)
    payload = result["__interrupt__"][0].value
    assert payload["type"] == "approve_plan"
    assert payload["plan"]["questions"][0]["id"] == "v1-0"
    snapshot = await graph.aget_state(run_config("t1"))
    assert snapshot.next == ("human_review",)


async def test_approve(rec):
    graph, _ = await start(rec)
    result = await graph.ainvoke(Command(resume={"action": "approve"}), run_config("t1"))
    assert result["status"] == "approved"
    assert result["plan"].questions[0].id == "v1-0"


async def test_edit_replaces_plan(rec):
    graph, _ = await start(rec)
    edited = make_plan("edited").model_dump()
    result = await graph.ainvoke(Command(resume={"action": "edit", "plan": edited}), run_config("t1"))
    assert result["plan"].questions[0].id == "edited-0"
    assert result["status"] == "approved"


async def test_reject_comment_reaches_planner(rec):
    graph, _ = await start(rec)
    result = await graph.ainvoke(
        Command(resume={"action": "reject", "comment": "Більше Python, менше Angular"}), run_config("t1"))
    assert rec.planner_calls == [[], ["Більше Python, менше Angular"]]
    assert result["__interrupt__"][0].value["plan"]["questions"][0]["id"] == "v2-0"


async def test_escalates_after_max_attempts(rec):
    graph, _ = await start(rec)
    for i in range(MAX_ATTEMPTS):
        result = await graph.ainvoke(Command(resume={"action": "reject", "comment": f"ні {i}"}),
                                     run_config("t1"))
    assert result["status"] == "escalated"
    assert len(rec.planner_calls) == MAX_ATTEMPTS


async def test_notification_sent_once_per_draft_despite_resume(rec):
    # Розділ 3.5, збій 1: побічний ефект не може жити у вузлі з interrupt()
    graph, _ = await start(rec)
    await graph.ainvoke(Command(resume={"action": "reject", "comment": "ще раз"}), run_config("t1"))
    await graph.ainvoke(Command(resume={"action": "approve"}), run_config("t1"))
    assert rec.notifications == [("t1", "v1-0"), ("t1", "v2-0")]


async def test_threads_are_isolated(rec):
    graph = build_graph(rec.deps(), InMemorySaver())
    await graph.ainvoke({"resume": "Кандидат A"}, run_config("a"))
    await graph.ainvoke({"resume": "Кандидат B"}, run_config("b"))
    await graph.ainvoke(Command(resume={"action": "approve"}), run_config("a"))
    assert (await graph.aget_state(run_config("a"))).values["status"] == "approved"
    assert (await graph.aget_state(run_config("b"))).values["status"] == "awaiting_review"
