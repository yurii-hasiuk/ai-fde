"""CP4. FastAPI + Server-Sent Events (tests/test_cp4_api.py).

- POST /plans/{thread_id} {"resume": ...} — запускає граф, стрімить події;
- POST /plans/{thread_id}/decision {"action", "comment"?, "plan"?} — Command(resume=...), стрімить події;
- GET  /plans/{thread_id} — {"status", "next": [...], "plan": dict | None} зі snapshot графа.
Події: для кожного chunk з graph.astream(..., stream_mode="updates"):
  вузол → sse("update", {"node": назва}); "__interrupt__" → sse("interrupt", interrupt.value);
  наприкінці → sse("done", {"thread_id": ...}).
"""
from typing import Any

from fastapi import FastAPI
from langgraph.graph.state import CompiledStateGraph
from pydantic import BaseModel


class StartRequest(BaseModel):
    resume: str


class Decision(BaseModel):
    action: str
    comment: str | None = None
    plan: dict[str, Any] | None = None


def sse(event: str, data: Any) -> str:
    """Одна подія Server-Sent Events: "event: <event>\ndata: <json>\n\n".

    JSON — json.dumps(data, ensure_ascii=False, default=str). Порожній рядок у кінці
    обов'язковий: саме він каже браузеру, що подія закінчилась.

    Тест: test_cp4_helpers.py::test_sse
    """
    raise NotImplementedError


def chunk_to_events(chunk: dict[str, Any]) -> list[str]:
    """Перетворити один chunk з graph.astream(..., stream_mode="updates") на SSE-події.

    Що зробити:
        Для кожної пари (вузол, оновлення) у chunk:
            "__interrupt__" → sse("interrupt", update[0].value)   (update — кортеж Interrupt)
            інший вузол     → sse("update", {"node": вузол})
        Повний стан у подію не клади: резюме кандидата не має йти в браузер.

    Тест: test_cp4_helpers.py::test_chunk_to_events*
    """
    raise NotImplementedError


def create_app(graph: CompiledStateGraph[Any, Any, Any, Any]) -> FastAPI:
    """FastAPI-застосунок з трьома ендпоінтами.

    POST /plans/{thread_id} {"resume": ...}
        StreamingResponse(генератор, media_type="text/event-stream"), де генератор проходить
        graph.astream({"resume": ...}, run_config(thread_id), stream_mode="updates"),
        віддає chunk_to_events(chunk), а наприкінці sse("done", {"thread_id": ...}).
    POST /plans/{thread_id}/decision {"action", "comment"?, "plan"?}
        те саме, але вхід — Command(resume=body.model_dump(exclude_none=True)).
    GET /plans/{thread_id}
        snapshot = await graph.aget_state(run_config(thread_id));
        {"status": ..., "next": list(snapshot.next), "plan": plan.model_dump() або None}.

    Тест: test_cp4_api.py
    """
    raise NotImplementedError
