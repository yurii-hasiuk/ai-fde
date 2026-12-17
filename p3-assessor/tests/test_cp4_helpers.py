"""Контрольна точка 4, юніт-тести SSE-функцій."""
import json

from langgraph.types import Interrupt

from assessor.api import chunk_to_events, sse


def test_sse_format():
    assert sse("update", {"node": "резюме"}) == 'event: update\ndata: {"node": "резюме"}\n\n'


def test_sse_serializes_unknown_types_as_str():
    from datetime import date
    assert json.loads(sse("x", {"d": date(2026, 12, 17)}).split("data: ")[1]) == {"d": "2026-12-17"}


def test_chunk_to_events_for_node_update_hides_state():
    events = chunk_to_events({"parse_resume": {"profile": {"skills": ["секрет"]}}})
    assert events == ['event: update\ndata: {"node": "parse_resume"}\n\n']


def test_chunk_to_events_for_interrupt():
    events = chunk_to_events({"__interrupt__": (Interrupt(value={"type": "approve_plan"}),)})
    assert events == ['event: interrupt\ndata: {"type": "approve_plan"}\n\n']
