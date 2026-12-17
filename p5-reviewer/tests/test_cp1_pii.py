"""Контрольна точка 1: маскування PII перед LLM і трасуванням."""
import pytest

from reviewer.pii import redact_pii, restore_pii

KEY = "sk-ant-api03-" + "A" * 24
GH = "ghp_" + "b" * 36


@pytest.mark.parametrize(("raw", "kind"), [
    ("пиши на olena.k@example.com", "EMAIL"), (f"token = '{KEY}'", "API_KEY"),
    (f"GITHUB_TOKEN={GH}", "API_KEY"), ("aws AKIAIOSFODNN7EXAMPLE", "API_KEY"),
    ("тел. +380 67 123 45 67", "PHONE"), ("(044) 123-45-67", "PHONE"),
])
def test_detects(raw, kind):
    text, mapping = redact_pii(raw)
    assert f"[{kind}_1]" in text
    assert list(mapping.values())[0] not in text


@pytest.mark.parametrize("raw", [
    "for i in range(10_000):", "версія 1.2.3", "timeout=30000", "2026-12-15", "x = 123456789",
])
def test_leaves_ordinary_numbers(raw):
    assert redact_pii(raw) == (raw, {})


def test_phone_in_parentheses_is_masked_whole():
    assert redact_pii("дзвоніть (044) 123-45-67")[0] == "дзвоніть [PHONE_1]"


def test_same_value_gets_same_token():
    text, mapping = redact_pii("a@b.com і ще раз a@b.com")
    assert text == "[EMAIL_1] і ще раз [EMAIL_1]"
    assert mapping == {"[EMAIL_1]": "a@b.com"}


def test_restore_roundtrip():
    raw = f"Ключ {KEY}, контакт a@b.com"
    text, mapping = redact_pii(raw)
    assert restore_pii(text, mapping) == raw
