"""Контрольна точка 2, юніт-тести допоміжних функцій графа — без самого графа."""
import asyncio

import pytest

from research.graph import SubInput, make_sends, run_subagent_safely, total_cost
from research.models import Note, SubReport


def test_make_sends():
    sends = make_sends("ACME", ("filings", "news"))
    assert [s.node for s in sends] == ["subagent", "subagent"]
    assert [s.arg for s in sends] == [SubInput(company="ACME", agent="filings"),
                                      SubInput(company="ACME", agent="news")]


async def ok(company):
    return SubReport(agent="news", summary=company, cost_usd=0.01)


async def slow(company):
    await asyncio.sleep(5)


async def broken(company):
    raise ConnectionError("429 Too Many Requests")


async def test_run_subagent_safely_passes_result():
    report = await run_subagent_safely(ok, "news", "ACME", 1.0)
    assert report.summary == "ACME" and report.error is None


async def test_run_subagent_safely_timeout():
    report = await run_subagent_safely(slow, "risks", "ACME", 0.05)
    assert report.agent == "risks" and report.error.startswith("timeout")


async def test_run_subagent_safely_exception():
    report = await run_subagent_safely(broken, "news", "ACME", 1.0)
    assert report.error == "ConnectionError: 429 Too Many Requests"


def test_total_cost():
    reports = [SubReport(agent="news", cost_usd=0.01), SubReport(agent="risks", cost_usd=0.02, error="x")]
    assert total_cost(reports, Note(company="A", text="t", cost_usd=0.03)) == pytest.approx(0.06)
