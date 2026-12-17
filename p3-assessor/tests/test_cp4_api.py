"""Контрольна точка 4: FastAPI + SSE — кроки агента наживо і рішення людини через HTTP."""
import json

import httpx
from langgraph.checkpoint.memory import InMemorySaver

from assessor.api import create_app
from assessor.graph import build_graph


def parse_sse(body: str) -> list[tuple[str, dict]]:
    events = []
    for block in body.strip().split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines())
        events.append((lines["event"], json.loads(lines["data"])))
    return events


async def client_for(rec):
    app = create_app(build_graph(rec.deps(), InMemorySaver()))
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


async def test_start_streams_node_updates_then_interrupt(rec):
    async with await client_for(rec) as client:
        r = await client.post("/plans/t1", json={"resume": "Кандидат"})
    assert r.headers["content-type"].startswith("text/event-stream")
    events = parse_sse(r.text)
    assert [e for e, _ in events] == ["update", "update", "update", "interrupt", "done"]
    nodes = [d["node"] for e, d in events if e == "update"]
    assert nodes == ["parse_resume", "draft_plan", "notify_reviewer"]
    assert events[3][1]["type"] == "approve_plan"


async def test_decision_resumes_graph(rec):
    async with await client_for(rec) as client:
        await client.post("/plans/t1", json={"resume": "Кандидат"})
        r = await client.post("/plans/t1/decision", json={"action": "approve"})
        state = (await client.get("/plans/t1")).json()
    assert ("update", {"node": "finalize"}) in parse_sse(r.text)
    assert state["status"] == "approved"
    assert state["next"] == []
