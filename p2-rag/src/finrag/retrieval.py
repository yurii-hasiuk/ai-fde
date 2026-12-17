"""Гібридний пошук з ACL (контрольна точка 2).

Порядок роботи: tokenize → is_allowed → acl_filter → Retriever.__init__ → dense → sparse → hybrid.
Тести: tests/test_cp2_helpers.py, tests/test_cp2_retrieval.py.
Документація: https://qdrant.tech/documentation/search/filtering/
"""
from collections.abc import Callable

from qdrant_client import models

from finrag.models import Chunk, User

Embed = Callable[[str], list[float]]
COLLECTION = "chunks"


def tokenize(text: str) -> list[str]:
    """Токени для BM25: нижній регістр, усе, що не літера чи цифра, — роздільник.

    Приклад:
        tokenize("Виручка (FY2025): 4,6 млрд!") == ["виручка", "fy2025", "4", "6", "млрд"]

    Підказка:
        "".join(c if c.isalnum() else " " for c in text.lower()).split()
    """
    raise NotImplementedError


def is_allowed(chunk: Chunk, user: User, year: int | None) -> bool:
    """Чи може користувач бачити чанк: access_level у user.clearance і (year None або збігається).

    Навіщо окрема функція:
        BM25 нічого не знає про права. Цю перевірку викликає sparse() — без неї внутрішня
        записка потрапить у результати аналітика через ключові слова.
    """
    raise NotImplementedError


def acl_filter(user: User, year: int | None) -> models.Filter:
    """Той самий ACL, але як фільтр Qdrant для dense-пошуку.

    Що зробити:
        must = [FieldCondition(key="access_level", match=MatchAny(any=list(user.clearance)))]
        + FieldCondition(key="fiscal_year", match=MatchValue(value=year)), якщо year задано.

    Best practice:
        Фільтр застосовується ДО пошуку в базі, а не після: інакше top-8 може складатися
        з недоступних чанків, і користувач отримає порожню відповідь.
    """
    raise NotImplementedError


class Retriever:
    def __init__(self, chunks: list[Chunk], embed: Embed, dim: int) -> None:
        """Побудувати обидва індекси.

        Що зробити:
            self.chunks = {c.id: c}; QdrantClient(":memory:"), create_collection(COLLECTION,
            VectorParams(size=dim, distance=COSINE)); upsert PointStruct(id=i, vector=embed(text),
            payload=chunk.model_dump()); BM25Okapi([tokenize(c.text) for c in chunks]) і список id у тому ж порядку.

        Пастка:
            ID точки в Qdrant — ціле число або UUID. Рядковий chunk.id клади в payload.
        """
        raise NotImplementedError

    def dense(self, query: str, user: User, *, year: int | None = None, limit: int = 8) -> list[str]:
        """id чанків з векторного пошуку: query_points(..., query_filter=acl_filter(user, year))."""
        raise NotImplementedError

    def sparse(self, query: str, user: User, *, year: int | None = None, limit: int = 8) -> list[str]:
        """id чанків з BM25: score > 0, is_allowed(...) == True, за спаданням score, перші limit."""
        raise NotImplementedError

    def hybrid(self, query: str, user: User, *, year: int | None = None, limit: int = 8) -> list[Chunk]:
        """rrf([dense(limit*2), sparse(limit*2)]) → перші limit чанків."""
        raise NotImplementedError
