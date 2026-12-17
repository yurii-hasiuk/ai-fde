"""Контрольна точка 1: кожна цифра записки має бути в джерелах, дисклеймер обов'язковий."""
from research.models import DISCLAIMER, Source
from research.verify import has_disclaimer, unsupported_numbers

SOURCES = [
    Source(id="10k", url="https://sec.gov/x", excerpt="Revenue was 4,6 bn UAH, up 12% in 2025."),
    Source(id="news", url="https://news/x", excerpt="Компанія відкрила 3 нові склади."),
]


def test_all_numbers_supported():
    text = f"Виручка зросла на 12% до 4.6 млрд грн у 2025 році; відкрито 3 склади. {DISCLAIMER}"
    assert unsupported_numbers(text, SOURCES) == []


def test_invented_number_is_reported_once():
    text = "Маржа 23%, а виручка 4,6 млрд. Ще раз: маржа 23%."
    assert unsupported_numbers(text, SOURCES) == ["23"]


def test_years_are_not_treated_as_claims():
    assert unsupported_numbers("Прогноз на 2027 рік.", SOURCES) == []


def test_disclaimer():
    assert has_disclaimer(f"Текст. {DISCLAIMER}")
    assert not has_disclaimer("Купуйте акції.")
