"""Контрольна точка 2, юніт-тести чистих функцій — без графа, interrupt і checkpointer."""
import pytest
from conftest import make_plan
from pydantic import ValidationError

from assessor.graph import MAX_ATTEMPTS, review_payload, route_decision
from assessor.models import State


def test_review_payload_is_plain_json_data():
    state = State(resume="x", plan=make_plan("v3"), attempts=2)
    payload = review_payload(state)
    assert payload["type"] == "approve_plan" and payload["attempt"] == 2
    assert isinstance(payload["plan"], dict)
    assert payload["plan"]["questions"][0]["id"] == "v3-0"


def test_route_approve():
    assert route_decision({"action": "approve"}, attempts=1) == ("finalize", {"status": "approved"})


def test_route_edit_validates_plan():
    goto, update = route_decision({"action": "edit", "plan": make_plan("e").model_dump()}, attempts=1)
    assert goto == "finalize" and update["status"] == "approved"
    assert update["plan"].questions[0].id == "e-0"


def test_route_edit_rejects_invalid_plan():
    with pytest.raises(ValidationError):
        route_decision({"action": "edit", "plan": {"topics": [], "questions": []}}, attempts=1)


def test_route_reject_goes_back_with_comment():
    assert route_decision({"action": "reject", "comment": "Більше Python"}, attempts=1) == \
        ("draft_plan", {"comments": ["Більше Python"]})


def test_route_reject_escalates_at_limit():
    goto, update = route_decision({"action": "reject", "comment": "ні"}, attempts=MAX_ATTEMPTS)
    assert goto == "finalize" and update == {"comments": ["ні"], "status": "escalated"}


def test_route_unknown_action():
    with pytest.raises(ValueError):
        route_decision({"action": "maybe"}, attempts=1)
