"""Контрольна точка 5, юніт-тести допоміжних функцій автентифікації."""
import pytest

from qbank_mcp.auth import get_header, token_matches


def test_get_header():
    scope = {"type": "http", "headers": [(b"host", b"x"), (b"authorization", b"Bearer t")]}
    assert get_header(scope, b"authorization") == b"Bearer t"
    assert get_header(scope, b"x-missing") == b""


@pytest.mark.parametrize(("header", "ok"), [
    (b"Bearer abc123", True), (b"Bearer abc12", False), (b"bearer abc123", False),
    (b"abc123", False), (b"", False), (b"Bearer abc123 ", False),
])
def test_token_matches(header, ok):
    assert token_matches(header, "abc123") is ok
