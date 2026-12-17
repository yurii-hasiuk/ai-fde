"""Контрольна точка 2b: text-to-SQL, захищений правами в БД (інтеграційні тести).

    docker compose -f db/docker-compose.yml up -d
    export DATABASE_URL=postgresql://analyst_ro:analyst_ro@localhost:5433/finance
    uv run pytest -m integration
"""
import os

import asyncpg
import pytest

from finrag.sql import ROW_LIMIT, QueryRejected, query_financials_sql

pytestmark = [pytest.mark.integration,
              pytest.mark.skipif(not os.environ.get("DATABASE_URL"), reason="немає DATABASE_URL")]


@pytest.fixture
async def pool():
    p = await asyncpg.create_pool(os.environ["DATABASE_URL"], min_size=1, max_size=2)
    yield p
    await p.close()


async def test_select_works(pool):
    rows = await query_financials_sql(pool, "SELECT company, revenue FROM financials WHERE year = 2025")
    assert {r["company"] for r in rows} >= {"Acme"}


async def test_row_limit_applied(pool):
    rows = await query_financials_sql(pool, "SELECT * FROM generate_series(1, 5000) AS n")
    assert len(rows) == ROW_LIMIT


@pytest.mark.parametrize("sql", [
    "DELETE FROM financials",
    "UPDATE financials SET revenue = 0",
    "WITH d AS (DELETE FROM financials RETURNING *) SELECT * FROM d",
    "SELECT 1; DELETE FROM financials",
])
async def test_writes_are_impossible(pool, sql):
    with pytest.raises((QueryRejected, asyncpg.PostgresError)):
        await query_financials_sql(pool, sql)
    rows = await query_financials_sql(pool, "SELECT count(*) AS n FROM financials")
    assert rows[0]["n"] > 0, "дані мали залишитися на місці"


async def test_role_cannot_write_even_directly(pool):
    # default_transaction_read_only роль може вимкнути сама — це зручність, а не захист.
    # Справжній захист — відсутність прав INSERT/UPDATE/DELETE у ролі.
    async with pool.acquire() as conn:
        await conn.execute("SET default_transaction_read_only = off")
        with pytest.raises(asyncpg.InsufficientPrivilegeError):
            await conn.execute("DELETE FROM financials")


async def test_slow_query_is_cancelled(pool):
    with pytest.raises(asyncpg.QueryCanceledError):
        await query_financials_sql(pool, "SELECT pg_sleep(10)")


async def test_expensive_plan_rejected(pool):
    with pytest.raises(QueryRejected):
        await query_financials_sql(
            pool, "SELECT * FROM generate_series(1, 100000) a CROSS JOIN generate_series(1, 100000) b")
