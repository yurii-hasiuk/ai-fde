"""Контрольна точка 1, юніт-тести допоміжних функцій перевірки."""
import pytest

from research.verify import extract_numbers, is_year, normalize_number


@pytest.mark.parametrize(("raw", "norm"), [("4,6", "4.6"), ("4.6", "4.6"), ("12", "12")])
def test_normalize_number(raw, norm):
    assert normalize_number(raw) == norm


@pytest.mark.parametrize(("s", "ok"), [("2025", True), ("1999", True), ("1234", False),
                                       ("2025.5", False), ("20255", False), ("12", False)])
def test_is_year(s, ok):
    assert is_year(s) is ok


def test_extract_numbers():
    assert extract_numbers("Виручка 4,6 млрд, +12% у 2025") == ["4,6", "12", "2025"]
    assert extract_numbers("без чисел") == []
