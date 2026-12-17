"""Контрольна точка 3: стан переживає «перезапуск» процесу."""
import os

import pytest
from conftest import RESUME
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from assessor.graph import build_graph, run_config


async def test_new_graph_instance_resumes_from_checkpoint(rec):
    saver = InMemorySaver()
    first = build_graph(rec.deps(), saver)
    await first.ainvoke({"resume": RESUME}, run_config("t1"))
    del first                                  # «сервер зупинився»
    second = build_graph(rec.deps(), saver)    # «сервер запустився знову»
    result = await second.ainvoke(Command(resume={"action": "approve"}), run_config("t1"))
    assert result["status"] == "approved"
    assert rec.parse_calls == [RESUME]         # резюме не розбиралося вдруге


async def test_history_shows_each_step(rec):
    graph = build_graph(rec.deps(), InMemorySaver())
    await graph.ainvoke({"resume": RESUME}, run_config("t1"))
    await graph.ainvoke(Command(resume={"action": "approve"}), run_config("t1"))
    nodes = [s.metadata.get("source") for s in [s async for s in graph.aget_state_history(run_config("t1"))]]
    assert len(nodes) >= 5


@pytest.mark.integration
@pytest.mark.skipif(not os.environ.get("DATABASE_URL"), reason="немає DATABASE_URL")
async def test_postgres_checkpointer_survives_restart(rec):
    from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

    url = os.environ["DATABASE_URL"]
    async with AsyncPostgresSaver.from_conn_string(url) as saver:
        await saver.setup()
        await build_graph(rec.deps(), saver).ainvoke({"resume": RESUME}, run_config("pg-1"))
    async with AsyncPostgresSaver.from_conn_string(url) as saver:     # нове з'єднання
        result = await build_graph(rec.deps(), saver).ainvoke(
            Command(resume={"action": "approve"}), run_config("pg-1"))
    assert result["status"] == "approved"
