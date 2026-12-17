"""Рік звіту з питання (контрольна точка 2; розбір збою «правильна цифра з неправильного року»).

Тести: tests/test_cp2_retrieval.py::test_extract_year, ::test_resolve_year*.
"""


def extract_year(question: str) -> int | None:
    """Рік 1900–2099 з питання: "2025", "FY2024", "FY 2024". Кілька років → найпізніший.

    Пастка:
        "12345 акцій" — не рік 2345 і не 1234. Регулярний вираз має перевіряти, що до і після
        чотирьох цифр немає інших цифр: (?<!\\d) і (?!\\d).
    """
    raise NotImplementedError


def resolve_year(question: str, available: list[int]) -> tuple[int, bool]:
    """(рік з питання, True) або (найпізніший із available, False); порожній available → ValueError.

    Друге значення потрібне відповіді: «Дані за 2025 рік (у питанні рік не вказано)».
    """
    raise NotImplementedError
