"""Контрольна точка 3 (тиждень 2): інструменти з обмеженнями на боці коду."""
from pathlib import Path

import httpx
import pytest

from agent.tools import TOOL_SPECS, build_toolset, fetch_url, read_file, safe_calculator

DATA = Path(__file__).resolve().parents[1] / "data"
WORKSPACE = DATA / "workspace"


@pytest.mark.parametrize(("expr", "expected"), [
    ("2 + 2 * 3", "8"), ("7 / 2", "3.5"), ("(52000 + 61000 + 47000) / 3", "53333.333333333336"),
    ("-3 ** 2", "-9"), ("10 % 3", "1"), ("2 ** 10", "1024"),
])
def test_calculator(expr, expected):
    assert safe_calculator(expr) == expected


@pytest.mark.parametrize("expr", [
    "__import__('os').system('ls')", "9 ** 9 ** 9 ** 9", "a + 1", "2 +", "1" * 300, "[1, 2]",
])
def test_calculator_rejects(expr):
    with pytest.raises(ValueError):
        safe_calculator(expr)


def test_read_file_inside_workspace():
    assert "Olena" in read_file("salaries.csv", WORKSPACE)


@pytest.mark.parametrize("path", ["../secret.txt", "/etc/passwd", "sub/../../secret.txt"])
def test_read_file_blocks_escape(path):
    with pytest.raises(PermissionError):
        read_file(path, WORKSPACE)


def test_read_file_missing():
    with pytest.raises(FileNotFoundError):
        read_file("nope.csv", WORKSPACE)


def _http(text="<h1>ok</h1>", status=200):
    return httpx.AsyncClient(transport=httpx.MockTransport(
        lambda request: httpx.Response(status, text=text)))


async def test_fetch_url_returns_text():
    async with _http("Курс: 41.2") as http:
        assert await fetch_url("https://example.com/rate", http) == "Курс: 41.2"


@pytest.mark.parametrize("url", ["file:///etc/passwd", "ftp://example.com/x",
                                 "http://localhost:8000/admin", "http://169.254.169.254/latest"])
async def test_fetch_url_blocks_unsafe_urls(url):
    async with _http() as http:
        with pytest.raises((ValueError, PermissionError)):
            await fetch_url(url, http)


async def test_fetch_url_raises_on_http_error():
    async with _http(status=404) as http:
        with pytest.raises(httpx.HTTPStatusError):
            await fetch_url("https://example.com/missing", http)


async def test_toolset_matches_specs():
    async with _http() as http:
        tools = build_toolset(WORKSPACE, http)
    assert set(tools) == {s["name"] for s in TOOL_SPECS}
    for spec in TOOL_SPECS:
        assert len(spec["description"]) >= 40, f"{spec['name']}: опис закороткий для моделі"
        assert spec["input_schema"]["required"]


async def test_toolset_functions_are_async_and_work():
    async with _http() as http:
        tools = build_toolset(WORKSPACE, http)
        assert await tools["calculator"](expression="6 * 7") == "42"
        assert "Taras" in await tools["read_file"](path="salaries.csv")
