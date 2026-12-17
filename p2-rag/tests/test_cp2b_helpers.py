"""Контрольна точка 2b, юніт-тести без бази даних."""
import pytest

from finrag.sql import QueryRejected, plan_total_cost, single_statement, wrap_with_limit


@pytest.mark.parametrize(("raw", "clean"), [
    ("  SELECT 1;  ", "SELECT 1"), ("SELECT 1;;", "SELECT 1"), ("SELECT 1", "SELECT 1"),
])
def test_single_statement(raw, clean):
    assert single_statement(raw) == clean


def test_single_statement_rejects_two():
    with pytest.raises(QueryRejected):
        single_statement("SELECT 1; DELETE FROM financials")


def test_wrap_with_limit():
    assert wrap_with_limit("SELECT * FROM t", 5) == "SELECT * FROM (SELECT * FROM t) AS q LIMIT 5"


def test_plan_total_cost():
    assert plan_total_cost('[{"Plan": {"Node Type": "Seq Scan", "Total Cost": 12.5}}]') == 12.5
