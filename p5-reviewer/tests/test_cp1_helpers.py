"""Контрольна точка 1, юніт-тести допоміжних функцій і шаблонів."""
import pytest

from reviewer.pii import PII_PATTERNS, is_phone


@pytest.mark.parametrize(("candidate", "ok"), [
    ("+380 67 123 45 67", True), ("(044) 123-45-67", True), ("0671234567", True),
    ("2026-12-15", False), ("123 456 78", False),
])
def test_is_phone(candidate, ok):
    assert is_phone(candidate) is ok


def test_patterns_are_defined_in_safe_order():
    assert list(PII_PATTERNS) == ["EMAIL", "API_KEY", "PHONE"]


@pytest.mark.parametrize(("kind", "text"), [
    ("EMAIL", "olena.k@example.com"), ("API_KEY", "AKIAIOSFODNN7EXAMPLE"),
    ("PHONE", "+380 67 123 45 67"),
])
def test_each_pattern_matches_its_kind(kind, text):
    assert PII_PATTERNS[kind].search(text)


def test_api_key_pattern_needs_enough_characters():
    assert not PII_PATTERNS["API_KEY"].search("sk-short")
