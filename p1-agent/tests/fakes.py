"""Заглушка клієнта Anthropic: повертає заздалегідь задані відповіді й записує запити.

Об'єкти мають ті самі атрибути, що й відповіді SDK (content, stop_reason, usage),
тому твій код працює однаково і з ними, і з AsyncAnthropic().
"""
import copy
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Block:
    type: str
    text: str | None = None
    id: str | None = None
    name: str | None = None
    input: dict[str, Any] | None = None


@dataclass
class Usage:
    input_tokens: int = 1000
    output_tokens: int = 200


@dataclass
class Response:
    content: list[Block]
    stop_reason: str
    usage: Usage = field(default_factory=Usage)


def text(t: str, usage: Usage | None = None) -> Response:
    return Response([Block("text", text=t)], "end_turn", usage or Usage())


def tool_calls(*calls: tuple[str, str, dict[str, Any]], usage: Usage | None = None) -> Response:
    blocks = [Block("tool_use", id=i, name=n, input=a) for i, n, a in calls]
    return Response(blocks, "tool_use", usage or Usage())


class FakeClient:
    def __init__(self, responses: list[Response]) -> None:
        self._responses = list(responses)
        self.calls: list[dict[str, Any]] = []
        self.messages = self

    async def create(self, **kwargs: Any) -> Response:
        self.calls.append(copy.deepcopy(kwargs))
        if not self._responses:
            raise AssertionError("Агент зробив більше викликів, ніж передбачено тестом")
        return self._responses.pop(0)
