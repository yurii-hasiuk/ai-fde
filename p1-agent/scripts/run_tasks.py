"""Прогін агента на evals/tasks.jsonl з реальним API — три цифри для README.

    uv run python scripts/run_tasks.py --repeats 3

Потрібні ANTHROPIC_API_KEY і ANTHROPIC_MODEL у .env (див. .env.example у корені репозиторію).
Цей скрипт — готова обв'язка: він працює, щойно зелені тести CP3 і CP4.
"""
import argparse
import asyncio
import json
import os
import statistics
import time
from pathlib import Path

import httpx
from anthropic import AsyncAnthropic
from dotenv import load_dotenv

from agent.loop import run_agent
from agent.pricing import Price
from agent.tools import TOOL_SPECS, build_toolset

ROOT = Path(__file__).resolve().parents[1]


async def broken(**_: object) -> str:
    raise ConnectionError("Сервіс тимчасово недоступний")


async def main(repeats: int) -> None:
    load_dotenv(ROOT.parent / ".env")
    client = AsyncAnthropic()
    price = Price(input_per_mtok=float(os.environ.get("PRICE_IN_PER_MTOK", "3")),
                  output_per_mtok=float(os.environ.get("PRICE_OUT_PER_MTOK", "15")))
    tasks = [json.loads(line) for line in (ROOT / "evals/tasks.jsonl").read_text().splitlines()]
    rows = []
    async with httpx.AsyncClient() as http:
        for t in tasks:
            for attempt in range(repeats):
                tools = build_toolset(ROOT / "data/workspace", http)
                if t.get("break_tool"):
                    tools[t["break_tool"]] = broken
                start = time.perf_counter()
                res = await run_agent(client, t["task"], model=os.environ["ANTHROPIC_MODEL"],
                                      tools=tools, tool_specs=TOOL_SPECS, price=price)
                latency = time.perf_counter() - start
                ok = any(s.lower() in res.answer.lower() for s in t["expect_any"])
                rows.append({"id": t["id"], "attempt": attempt, "ok": ok, "steps": res.steps,
                             "stop": res.stop_reason, "cost": res.cost_usd, "latency": latency})
                print(f"{'✓' if ok else '✗'} {t['id']:<14} кроків {res.steps:<2} "
                      f"${res.cost_usd:.4f}  {latency:5.1f} с  {res.stop_reason}")
    (ROOT / "evals/results.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
    lat = sorted(r["latency"] for r in rows)
    p95 = lat[min(len(lat) - 1, int(0.95 * len(lat)))]
    by_task: dict[str, list[bool]] = {}
    for r in rows:
        by_task.setdefault(r["id"], []).append(r["ok"])
    print(f"\nУспішних запусків: {sum(r['ok'] for r in rows)}/{len(rows)}")
    print(f"Задач, розв'язаних в усіх {repeats} спробах (pass^{repeats}): "
          f"{sum(all(v) for v in by_task.values())}/{len(by_task)}")
    print(f"Середня вартість задачі: ${statistics.mean(r['cost'] for r in rows):.4f}")
    print(f"p95 затримки: {p95:.1f} с  (на {len(rows)} запусках — орієнтир, не точна цифра)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=3)
    asyncio.run(main(parser.parse_args().repeats))
