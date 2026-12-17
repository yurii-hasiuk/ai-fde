"""Контрольна точка 2: оркестратор, три паралельні субагенти через Send, синтезатор."""
import asyncio
import time

from research.graph import Deps, build_graph
from research.models import DISCLAIMER, Note, Source, SubReport


def fake_agent(name, delay=0.2, cost=0.01, fail=None):
    async def run(company):
        await asyncio.sleep(delay)
        if fail:
            raise fail
        return SubReport(agent=name, summary=f"{name}: {company}", cost_usd=cost,
                         sources=[Source(id=name, url="https://x", excerpt="1")])
    return run


class Synth:
    def __init__(self):
        self.received = None

    async def __call__(self, company, reports):
        self.received = reports
        return Note(company=company, text=f"Записка. {DISCLAIMER}", cost_usd=0.02)


def deps(synth, **overrides):
    agents = {n: fake_agent(n) for n in ("filings", "news", "risks")}
    agents.update(overrides)
    return Deps(subagents=agents, synthesizer=synth, timeout_s=1.0)


async def test_subagents_run_in_parallel():
    synth = Synth()
    start = time.perf_counter()
    result = await build_graph(deps(synth)).ainvoke({"company": "ACME"})
    assert time.perf_counter() - start < 0.5, "три субагенти по 0,2 с мають іти паралельно"
    assert result["note"].company == "ACME"


async def test_synthesizer_gets_all_reports_in_stable_order():
    synth = Synth()
    await build_graph(deps(synth)).ainvoke({"company": "ACME"})
    assert [r.agent for r in synth.received] == ["filings", "news", "risks"]


async def test_failing_subagent_does_not_kill_the_note():
    synth = Synth()
    result = await build_graph(deps(synth, news=fake_agent("news", fail=ConnectionError("429"))))\
        .ainvoke({"company": "ACME"})
    news = next(r for r in synth.received if r.agent == "news")
    assert news.error and "429" in news.error
    assert result["note"] is not None


async def test_slow_subagent_times_out():
    synth = Synth()
    await build_graph(deps(synth, risks=fake_agent("risks", delay=5))).ainvoke({"company": "ACME"})
    risks = next(r for r in synth.received if r.agent == "risks")
    assert risks.error and "timeout" in risks.error


async def test_total_cost_includes_every_call():
    result = await build_graph(deps(Synth())).ainvoke({"company": "ACME"})
    assert round(result["total_cost_usd"], 4) == 0.05      # 3 × 0,01 + 0,02 синтез
