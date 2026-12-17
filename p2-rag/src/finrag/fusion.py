"""Reciprocal Rank Fusion (контрольна точка 2, розділ 2.4 посібника).

Тести: tests/test_cp2_helpers.py::test_rrf_score, tests/test_cp2_retrieval.py::test_rrf*.
"""


def rrf_score(rank: int, k: int = 60) -> float:
    """Внесок одного списку: 1 / (k + rank), rank рахується з 1.

    Чому k = 60:
        Згладжує різницю між першими місцями: 1-ше і 2-ге місця дають майже однаковий внесок,
        тож документ, що є в обох списках, обходить «переможця» лише одного.
    """
    raise NotImplementedError


def rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Злити кілька ранжувань в одне.

    Що зробити:
        score(d) = сума rrf_score(rank, k) по всіх списках, де є d.
        Повернути [(id, score)], відсортовані за score спаданням, при рівності — за id.

    Best practice:
        Детерміноване сортування при нічиїй — інакше тести й дебаг дають різний результат між запусками.
    """
    raise NotImplementedError
