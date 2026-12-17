"""Сховище питань з пошуком і статистикою (контрольна точка 2).

Порядок роботи: tokenize → matches_filters → relevance → QuestionBank (add, get, search, stats).
Тести: tests/test_cp2_helpers.py (функції), tests/test_cp2_search.py (клас).
"""
from pathlib import Path

from qbank.models import Question


class DuplicateIdError(ValueError):
    pass


def tokenize(query: str) -> list[str]:
    """Розбити пошуковий запит на слова.

    Що зробити:
        Нижній регістр, розбиття за будь-якими пробілами, без порожніх елементів.

    Приклад:
        tokenize("  Event   LOOP ") == ["event", "loop"];  tokenize("") == []

    Підказка:
        str.split() без аргументів уже прибирає зайві пробіли.

    Тест: test_cp2_helpers.py::test_tokenize
    """
    raise NotImplementedError


def matches_filters(question: Question, topic: str | None, level: int | None) -> bool:
    """Чи проходить питання фільтри теми й рівня.

    Що зробити:
        topic=None або level=None — фільтр не застосовується.
        Тему порівнюй без урахування регістру (у питанні вона вже нормалізована).

    Пастка:
        `if level:` замість `if level is not None:` — класична помилка (пастка 6, розділ 0.6).
        Тут рівень 0 неможливий, але звичка важлива.

    Тест: test_cp2_helpers.py::test_matches_filters
    """
    raise NotImplementedError


def relevance(question: Question, words: list[str]) -> int:
    """Скільки слів запиту знайдено в тексті й тегах питання.

    Що зробити:
        Склей text і всі tags в один рядок у нижньому регістрі; порахуй, скільки слів
        з words є в ньому як підрядок.

    Приклад:
        питання "Що таке event loop?" з тегом "async": relevance(q, ["async", "kafka"]) == 1

    Тест: test_cp2_helpers.py::test_relevance
    """
    raise NotImplementedError


class QuestionBank:
    def __init__(self, questions: list[Question]) -> None:
        """Зберегти питання в dict[str, Question] за id, додаючи кожне через self.add().

        Best practice:
            Словник за id дає get() за O(1) і природну перевірку дублікатів.
        """
        raise NotImplementedError

    @classmethod
    def load(cls, path: Path | str) -> "QuestionBank":
        """load_questions(Path(path)) і банк лише з валідних питань."""
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def get(self, qid: str) -> Question | None:
        """Питання за id або None (не KeyError)."""
        raise NotImplementedError

    def add(self, question: Question) -> None:
        """Додати питання; повторний id → DuplicateIdError з цим id у тексті."""
        raise NotImplementedError

    def search(self, query: str = "", topic: str | None = None,
               level: int | None = None) -> list[Question]:
        """Знайти питання.

        Що зробити:
            words = tokenize(query); для кожного питання, що проходить matches_filters,
            порахуй relevance. Якщо запит не порожній, питання з нулем збігів не повертай.
            Сортування: relevance за спаданням, потім level за зростанням, потім id.

        Підказка:
            Кілька критеріїв сортування — кортеж у key: key=lambda p: (-score, q.level, q.id).

        Тест: test_cp2_search.py
        """
        raise NotImplementedError

    def topic_counts(self) -> dict[str, int]:
        """{тема: кількість}, відсортовано за назвою теми. Підказка: collections.Counter."""
        raise NotImplementedError

    def stats(self) -> dict[str, object]:
        """{"total": n, "by_topic": topic_counts(), "by_level": {1: n, 2: n, 3: n, 4: n}}.

        Пастка:
            Рівень без жодного питання має бути в by_level з нулем, а не відсутнім ключем.
        """
        raise NotImplementedError
