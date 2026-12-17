"""Text-to-SQL інструмент (контрольна точка 2b, розділ 2.6 посібника).

Шари захисту, від головного: роль БД лише з SELECT (db/seed.sql) → транзакція readonly →
statement_timeout → вартість плану → LIMIT → один запит за раз.
Порядок роботи: single_statement → wrap_with_limit → plan_total_cost → query_financials_sql.
Тести: tests/test_cp2b_helpers.py (без БД), tests/test_cp4_sql.py (з PostgreSQL, -m integration).
"""
from typing import Any

import asyncpg

MAX_PLAN_COST = 50_000
ROW_LIMIT = 200


class QueryRejected(ValueError):
    pass


def single_statement(sql: str) -> str:
    """Очистити запит і переконатися, що він один.

    Що зробити:
        strip(), прибрати ";" в кінці (rstrip). Якщо всередині лишилася ";" → QueryRejected.

    Чесно:
        Це найслабший шар (";" буває в рядкових літералах). Він дає зрозумілу помилку моделі,
        а захищають дані права ролі.
    """
    raise NotImplementedError


def wrap_with_limit(sql: str, limit: int = ROW_LIMIT) -> str:
    """f"SELECT * FROM ({sql}) AS q LIMIT {limit}".

    Бонус:
        Обгортка робить DELETE/UPDATE синтаксично неможливими, а WITH ... DELETE — забороненими
        Postgres усередині підзапиту.
    """
    raise NotImplementedError


def plan_total_cost(explain_json: str) -> float:
    """Вартість плану з результату EXPLAIN (FORMAT JSON): json.loads(...)[0]["Plan"]["Total Cost"].

    Приклад:
        plan_total_cost('[{"Plan": {"Total Cost": 12.5}}]') == 12.5
    """
    raise NotImplementedError


async def query_financials_sql(pool: asyncpg.Pool, sql: str) -> list[dict[str, Any]]:
    """Виконати запит моделі з усіма шарами захисту.

    Що зробити:
        sql = single_statement(sql)
        async with pool.acquire() as conn, conn.transaction(readonly=True):
            await conn.execute("SET LOCAL statement_timeout = '5s'")
            cost = plan_total_cost(await conn.fetchval(f"EXPLAIN (FORMAT JSON) {sql}"))
            cost > MAX_PLAN_COST → QueryRejected("... додай фільтри")
            rows = await conn.fetch(wrap_with_limit(sql))
        повернути [dict(r) for r in rows]

    Пастка:
        SET без LOCAL змінить таймаут для всього з'єднання в пулі, а не лише цієї транзакції.
    """
    raise NotImplementedError
