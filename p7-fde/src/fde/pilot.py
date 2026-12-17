"""Критерії рішення пілота (tests/test_cp2_pilot.py).

- evaluate: для кожного критерію значення метрики і met за op (">=" або "<="); немає метрики → KeyError;
- decision: "scale", якщо виконано всі критерії, інакше "stop_or_rescope";
- rate_criterion(k, n, threshold): точкова оцінка k/n і нижня межа інтервалу Вільсона (95%),
  а також чи проходить поріг кожна з них. Клієнту кажеш обидві цифри (розділ 7.8, тижні 3–4).
"""
from typing import Literal

from pydantic import BaseModel


class Criterion(BaseModel):
    name: str
    metric: str
    op: Literal[">=", "<="]
    threshold: float


class CriterionResult(BaseModel):
    name: str
    value: float
    threshold: float
    met: bool


def is_met(op: str, value: float, threshold: float) -> bool:
    """">=" → value >= threshold; "<=" → value <= threshold; інший op → ValueError."""
    raise NotImplementedError


def evaluate(criteria: list[Criterion], metrics: dict[str, float]) -> list[CriterionResult]:
    """CriterionResult для кожного критерію через is_met; метрики немає → KeyError з назвою критерію.

    Best practice:
        Критерії фіксуються ДО пілота. Тоді рішення — це арифметика, а не переговори.
    """
    raise NotImplementedError


def decision(results: list[CriterionResult]) -> Literal["scale", "stop_or_rescope"]:
    """"scale", якщо виконано всі критерії, інакше "stop_or_rescope"."""
    raise NotImplementedError


def wilson_lower(k: int, n: int, z: float = 1.96) -> float:
    """Нижня межа 95% інтервалу Вільсона (формула — у reviewer.stats.wilson з p5), не менше 0.

    Перевірка: wilson_lower(134, 140) ≈ 0.91
    """
    raise NotImplementedError


def rate_criterion(k: int, n: int, threshold: float) -> dict[str, float | bool]:
    """{"point": k/n, "lower": wilson_lower(k, n), "point_met": ..., "lower_met": ...}.

    Навіщо обидві:
        «95,7% на 140 випадках» і «гарантовано не менше 91%» — різні обіцянки. Клієнту кажеш обидві.
    """
    raise NotImplementedError
