"""Модель питання (контрольна точка 1).

Порядок роботи: normalize_topic → normalize_tags → обмеження полів Question.
Тести: tests/test_cp1_helpers.py (функції), tests/test_cp1_models.py (модель).
"""
from pydantic import BaseModel, ConfigDict, Field, field_validator


def normalize_topic(value: str) -> str:
    """Привести тему до канонічного вигляду.

    Що зробити:
        Обрізати пробіли на краях і перевести в нижній регістр.

    Приклад:
        normalize_topic("  Python ") == "python"

    Best practice:
        Нормалізуй дані на вході в систему один раз. Тоді пошук і статистика
        не мусять щоразу пам'ятати про регістр.

    Тест: test_cp1_helpers.py::test_normalize_topic
    """
    raise NotImplementedError


def normalize_tags(values: list[str]) -> list[str]:
    """Нормалізувати теги: нижній регістр, без пробілів, без порожніх і дублікатів.

    Що зробити:
        Для кожного тегу — strip() і lower(); порожні пропустити;
        дублікати прибрати, ЗБЕРІГШИ порядок першої появи.

    Приклад:
        normalize_tags(["Async", " async ", "", "Event Loop"]) == ["async", "event loop"]

    Пастка:
        list(set(tags)) прибирає дублікати, але губить порядок — тест це помітить.
        Порядок без set: dict.fromkeys(...) або перевірка «чи вже є в результаті».

    Тест: test_cp1_helpers.py::test_normalize_tags
    """
    raise NotImplementedError


class Question(BaseModel):
    """Одне питання бази.

    TODO(CP1): додай обмеження полів через Field(...) і model_config:
        - id: непорожній (min_length=1)
        - text: щонайменше 5 символів
        - topic: непорожній
        - level: ціле від 1 до 4 (ge, le)
        - tags: за замовчуванням порожній список (default_factory=list, НЕ tags=[])
        - model_config: extra="forbid" (одрук у назві поля — помилка),
          str_strip_whitespace=True (пробіли на краях обрізаються до перевірок довжини)

    Валідатори нижче вже підключені й викликають твої функції normalize_*.
    Тест: test_cp1_models.py
    """

    model_config = ConfigDict()   # TODO(CP1)

    id: str
    text: str
    topic: str
    level: int
    tags: list[str] = Field(default_factory=list)

    @field_validator("topic")
    @classmethod
    def _topic(cls, v: str) -> str:
        return normalize_topic(v)

    @field_validator("tags")
    @classmethod
    def _tags(cls, v: list[str]) -> list[str]:
        return normalize_tags(v)
