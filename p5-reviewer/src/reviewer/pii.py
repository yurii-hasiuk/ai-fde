"""Маскування PII і секретів (контрольна точка 1, розділ 5.5 посібника).

Порядок роботи: PII_PATTERNS → is_phone → redact_pii → restore_pii.
Тести: tests/test_cp1_helpers.py, tests/test_cp1_pii.py.
"""
import re

# TODO(CP1): три скомпільовані регулярні вирази (re.compile):
#   "EMAIL"   — local@domain.tld
#   "API_KEY" — sk-<20+ символів>, ghp_<30+>, AKIA<16 великих літер/цифр>, з \b по краях
#   "PHONE"   — кандидат у телефони: можливий "+" або "(" на початку, цифри, пробіли, дужки, дефіси;
#               починається і закінчується цифрою; не всередині слова: (?<![\w(]) ... (?!\w)
# Порядок ключів важливий: API_KEY до PHONE, інакше цифри з ключа стануть «телефоном».
# Код посібника — стартова точка; тести тут суворіші.
PII_PATTERNS: dict[str, re.Pattern[str]] = {}

MIN_PHONE_DIGITS = 10


def is_phone(candidate: str) -> bool:
    """Чи справді кандидат від регулярки PHONE — телефон: у ньому щонайменше MIN_PHONE_DIGITS цифр.

    Навіщо окрема перевірка:
        Регулярка ловить і дату 2026-12-15 (8 цифр). Не все варто впихати в один вираз:
        знайти кандидатів регуляркою, а перевірити — простим кодом.

    Тест: test_cp1_helpers.py::test_is_phone
    """
    raise NotImplementedError


def redact_pii(text: str) -> tuple[str, dict[str, str]]:
    """Замінити PII токенами; повернути (новий текст, {токен: оригінал}).

    Що зробити:
        Для кожного (kind, pattern) у PII_PATTERNS: pattern.sub(функція_заміни, text), де функція:
            PHONE, що не is_phone → повернути збіг без змін;
            значення вже бачили → той самий токен;
            інакше новий токен f"[{kind}_{len(mapping) + 1}]", записати в mapping.

    Пастка:
        lambda m: _replace(kind, m) у циклі по kind — пізнє зв'язування (пастка 5, розділ 0.6):
        усі заміни отримають останній kind. functools.partial(_replace, kind) або kind=kind.

    Тест: test_cp1_pii.py
    """
    raise NotImplementedError


def restore_pii(text: str, mapping: dict[str, str]) -> str:
    """Повернути оригінальні значення замість токенів. Лише для показу людині — ніколи для LLM чи трас."""
    raise NotImplementedError
