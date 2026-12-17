"""Метрики пошуку й перевірка цитат (контрольна точка 3). Тести: tests/test_cp3_metrics.py."""
from finrag.models import Chunk


def recall_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    """Частка релевантних id серед перших k знайдених; порожній relevant → ValueError.

    Пастка:
        Ділити треба на len(relevant), а не на k: це recall, а не precision.
    """
    raise NotImplementedError


def extract_citations(answer: str) -> list[int]:
    """Номери сторінок з "[с. 14]", "[стор. 15]", "[p. 15]", "[page 3]" у порядку появи (з повторами)."""
    raise NotImplementedError


def citations_valid(answer: str, context: list[Chunk]) -> bool:
    """Є хоча б одна цитата, і кожна цитована сторінка є серед сторінок контексту.

    Навіщо:
        Модель охоче вигадує правдоподібні номери сторінок. Ця перевірка — дешевий детермінований
        запобіжник, ще до LLM-судді.
    """
    raise NotImplementedError
