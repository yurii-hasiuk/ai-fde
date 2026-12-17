"""Класифікатор питань через примусовий tool call (контрольна точка 2, розділ 1.3 посібника).

Порядок роботи: build_classify_tool → find_tool_use → retry_messages → classify_question.
Тести: tests/test_cp2_helpers.py, tests/test_cp2_classify.py.
"""
from typing import Any, Literal

from pydantic import BaseModel, Field

from agent.loop import LLMClient

Topic = Literal["python", "angular", "llm", "sql", "other"]


class Classification(BaseModel):
    topic: Topic
    level: int = Field(ge=1, le=4, description="1 Junior, 2 Middle, 3 Senior, 4 Expert")
    reasoning: str = Field(description="Одне речення: чому саме така тема й рівень")


TOOL_NAME = "classify"
PROMPT = "Визнач тему і рівень складності питання для технічної співбесіди.\n<question>{q}</question>"


class ClassificationError(RuntimeError):
    pass


def build_classify_tool() -> dict[str, Any]:
    """Опис інструмента для API.

    Що зробити:
        {"name": TOOL_NAME, "description": "...", "input_schema": Classification.model_json_schema()}

    Best practice:
        Схему генеруй з Pydantic-моделі, а не пиши руками: модель і схема ніколи не розійдуться.
        Опис у Field(description=...) потрапляє в схему — модель його бачить.

    Тест: test_cp2_helpers.py::test_build_classify_tool
    """
    raise NotImplementedError


def find_tool_use(content: list[Any]) -> Any:
    """Перший блок з type == "tool_use" у відповіді моделі.

    Немає такого блоку → ClassificationError: з примусовим tool_choice це означає збій API.

    Підказка:
        next((b for b in content if b.type == "tool_use"), None)

    Тест: test_cp2_helpers.py::test_find_tool_use*
    """
    raise NotImplementedError


def retry_messages(messages: list[dict[str, Any]], content: list[Any], block_id: str,
                   error: str) -> list[dict[str, Any]]:
    """Нова історія для повторної спроби після невалідної відповіді.

    Що зробити:
        Повернути НОВИЙ список (не змінюй messages на місці):
            [*messages,
             {"role": "assistant", "content": content},
             {"role": "user", "content": [{"type": "tool_result", "tool_use_id": block_id,
                                           "is_error": True, "content": "<пояснення + error>"}]}]

    Пастка:
        На кожен tool_use API вимагає tool_result у наступному повідомленні.
        Без нього повторний запит впаде з 400.

    Тест: test_cp2_helpers.py::test_retry_messages
    """
    raise NotImplementedError


async def classify_question(client: LLMClient, question: str, *, model: str,
                            max_attempts: int = 2) -> Classification:
    """Класифікувати питання, з повторною спробою при невалідній відповіді.

    Що зробити:
        messages = [{"role": "user", "content": PROMPT.format(q=question)}]
        до max_attempts разів:
            resp = await client.messages.create(model=..., max_tokens=512, tools=[build_classify_tool()],
                                                tool_choice={"type": "tool", "name": TOOL_NAME}, messages=...)
            block = find_tool_use(resp.content)
            Classification.model_validate(block.input) → повернути
            ValidationError → messages = retry_messages(..., str(e))
        після всіх спроб → ClassificationError з останньою помилкою

    Тест: test_cp2_classify.py
    """
    raise NotImplementedError
