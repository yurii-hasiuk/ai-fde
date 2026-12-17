"""Контрольна точка 3, юніт-тести допоміжних функцій."""
import ast
from pathlib import Path

import pytest

from agent.tools import eval_node, resolve_inside, validate_public_url

WORKSPACE = Path(__file__).resolve().parents[1] / "data" / "workspace"


def ev(expr):
    return eval_node(ast.parse(expr, mode="eval").body)


@pytest.mark.parametrize(("expr", "value"), [("1 + 2", 3), ("-(3)", -3), ("2 ** 3", 8), ("7 / 2", 3.5)])
def test_eval_node(expr, value):
    assert ev(expr) == value


@pytest.mark.parametrize("expr", ["True + True", "x", "abs(-1)", "[1]", "(1).real", "2 ** 1000"])
def test_eval_node_rejects(expr):
    with pytest.raises(ValueError):
        ev(expr)


def test_resolve_inside_returns_absolute_path():
    p = resolve_inside(WORKSPACE, "salaries.csv")
    assert p.is_absolute() and p.name == "salaries.csv"


@pytest.mark.parametrize("path", ["../secret.txt", "/etc/passwd", "a/../../secret.txt"])
def test_resolve_inside_blocks_escape(path):
    with pytest.raises(PermissionError):
        resolve_inside(WORKSPACE, path)


def test_validate_public_url_ok():
    assert validate_public_url("https://example.com/page?q=1") is None


@pytest.mark.parametrize(("url", "error"), [
    ("file:///etc/passwd", ValueError), ("javascript:alert(1)", ValueError),
    ("http://localhost/admin", PermissionError), ("http://10.0.0.5/", PermissionError),
    ("http://192.168.1.1/", PermissionError), ("http://169.254.169.254/latest/meta-data", PermissionError),
])
def test_validate_public_url_rejects(url, error):
    with pytest.raises(error):
        validate_public_url(url)
