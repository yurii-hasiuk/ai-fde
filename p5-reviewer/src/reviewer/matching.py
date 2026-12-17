"""Зіставлення зауважень агента з відомими проблемами (контрольна точка 2).

Порядок роботи: MatchResult.precision/recall → line_distance → candidate_pairs → greedy_pairs → match → aggregate.
Тести: tests/test_cp2_helpers.py, tests/test_cp2_metrics.py.
"""
from pydantic import BaseModel

from reviewer.models import ExpectedIssue, ReviewComment


class MatchResult(BaseModel):
    tp: int
    fp: int
    fn: int
    pairs: list[tuple[int, int]]     # (індекс коментаря, індекс очікуваної проблеми), відсортовані

    @property
    def precision(self) -> float:
        """tp / (tp + fp); якщо коментарів немає (знаменник 0) — 1.0."""
        raise NotImplementedError

    @property
    def recall(self) -> float:
        """tp / (tp + fn); якщо очікуваних проблем немає — 1.0."""
        raise NotImplementedError


def line_distance(comment: ReviewComment, issue: ExpectedIssue) -> int:
    """Відстань у рядках від проблеми до діапазону коментаря.

    0, якщо line_start <= issue.line <= line_end; інакше мінімум з |line − line_start| і |line − line_end|.

    Приклад:
        коментар 5–15, проблема в рядку 10 → 0; коментар 13–13, проблема в 10 → 3

    Тест: test_cp2_helpers.py::test_line_distance
    """
    raise NotImplementedError


def candidate_pairs(predicted: list[ReviewComment], expected: list[ExpectedIssue],
                    line_tolerance: int) -> list[tuple[int, int, int]]:
    """Усі допустимі пари (відстань, індекс коментаря, індекс проблеми), відсортовані за зростанням.

    Допустима пара: той самий file і line_distance <= line_tolerance.

    Тест: test_cp2_helpers.py::test_candidate_pairs
    """
    raise NotImplementedError


def greedy_pairs(candidates: list[tuple[int, int, int]]) -> list[tuple[int, int]]:
    """Жадібне зіставлення один-до-одного: йти по кандидатах від найближчих і брати пару,
    якщо ні коментар, ні проблема ще не використані. Повернути [(ci, ei)], відсортовані.

    Навіщо один-до-одного:
        Два коментарі на одну проблему — це один TP і один FP. Інакше агент, що повторює
        те саме зауваження тричі, отримає завищену precision.

    Тест: test_cp2_helpers.py::test_greedy_pairs*
    """
    raise NotImplementedError


def match(predicted: list[ReviewComment], expected: list[ExpectedIssue],
          line_tolerance: int = 3) -> MatchResult:
    """pairs = greedy_pairs(candidate_pairs(...)); tp = len(pairs); fp = коментарі − tp; fn = проблеми − tp."""
    raise NotImplementedError


def aggregate(results: list[MatchResult]) -> MatchResult:
    """Мікроусереднення: суми tp, fp, fn по всіх PR, pairs=[].

    Чому мікро:
        Макро (середнє precision по PR) дає PR з одним коментарем ту саму вагу, що й PR з двадцятьма.
    """
    raise NotImplementedError
