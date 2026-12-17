"""Перевірки записки без LLM (контрольна точка 1).

Порядок роботи: normalize_number → is_year → extract_numbers → unsupported_numbers → has_disclaimer.
Тести: tests/test_cp1_helpers.py, tests/test_cp1_verify.py.
"""
from research.models import DISCLAIMER, Source  # noqa: F401 — знадобляться


def normalize_number(raw: str) -> str:
    """Кома як десятковий роздільник → крапка: "4,6" → "4.6", "12" → "12".

    Чому:
        Українська записка пише "4,6 млрд", а англомовний звіт 10-K — "4.6 bn". Це те саме число.
    """
    raise NotImplementedError


def is_year(number: str) -> bool:
    """Рівно чотири цифри від 1900 до 2099: "2025" → True, "2025.5" → False, "1234" → False."""
    raise NotImplementedError


def extract_numbers(text: str) -> list[str]:
    """Усі числа з тексту як рядки, у порядку появи: цілі й дробові з крапкою або комою.

    Приклад:
        extract_numbers("Виручка 4,6 млрд, +12% у 2025") == ["4,6", "12", "2025"]

    Підказка:
        re.findall(r"\\d+(?:[.,]\\d+)?", text)
    """
    raise NotImplementedError


def unsupported_numbers(text: str, sources: list[Source]) -> list[str]:
    """Числа записки, яких немає в жодному джерелі.

    Що зробити:
        available = нормалізовані числа з усіх source.excerpt;
        для чисел з text (без DISCLAIMER): роки пропустити; нормалізоване число не в available →
        додати СИРИЙ рядок у результат один раз, у порядку появи.

    Навіщо:
        Найнебезпечніша вигадка у фінансах — правдоподібна цифра. Ця перевірка коштує нуль токенів.
    """
    raise NotImplementedError


def has_disclaimer(text: str) -> bool:
    """DISCLAIMER присутній у тексті дослівно."""
    raise NotImplementedError
