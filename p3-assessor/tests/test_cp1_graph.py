"""Контрольна точка 1: граф без людини — parse_resume → draft_plan → finalize."""
import pytest
from conftest import RESUME
from pydantic import ValidationError

from assessor.graph import build_graph, run_config
from assessor.models import InterviewPlan, State


async def test_linear_graph_produces_plan(rec):
    graph = build_graph(rec.deps(), require_review=False)
    result = await graph.ainvoke({"resume": RESUME}, run_config("t1"))
    assert rec.parse_calls == [RESUME]
    assert rec.planner_calls == [[]]
    assert result["status"] == "approved"
    assert result["attempts"] == 1
    assert isinstance(result["plan"], InterviewPlan)


def test_state_has_defaults_for_every_field_except_resume():
    # Розділ 3.5, збій 3: нові поля без значень за замовчуванням ламають старі треди
    s = State(resume="x")
    assert (s.plan, s.comments, s.attempts, s.status) == (None, [], 0, "new")


@pytest.mark.parametrize("bad", [
    {"topics": [], "questions": []},
    {"topics": ["x"], "questions": [{"id": "1", "text": "t", "level": 9}] * 3},
    {"topics": ["x"], "questions": [{"id": "1", "text": "t", "level": 2}]},     # замало питань
])
def test_plan_validation(bad):
    with pytest.raises(ValidationError):
        InterviewPlan.model_validate(bad)


def test_run_config_sets_explicit_recursion_limit():
    cfg = run_config("abc")
    assert cfg["configurable"]["thread_id"] == "abc"
    assert cfg["recursion_limit"] <= 50      # не покладайся на дефолт 10 007
