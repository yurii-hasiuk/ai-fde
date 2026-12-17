"""Контрольна точка 2, юніт-тести допоміжних функцій пошуку."""
import pytest

from finrag.fusion import rrf_score
from finrag.models import Chunk, User
from finrag.retrieval import acl_filter, is_allowed, tokenize

ANALYST = User(id="u1", clearance=["public"])
CFO = User(id="u2", clearance=["public", "internal"])
MEMO = Chunk(id="m:p1:0", doc_id="m", page=1, text="t", fiscal_year=2025, access_level="internal")
REPORT = Chunk(id="r:p1:0", doc_id="r", page=1, text="t", fiscal_year=2024)


def test_rrf_score():
    assert rrf_score(1) == pytest.approx(1 / 61)
    assert rrf_score(3, k=10) == pytest.approx(1 / 13)


def test_tokenize():
    assert tokenize("Виручка (FY2025): 4,6 млрд!") == ["виручка", "fy2025", "4", "6", "млрд"]


@pytest.mark.parametrize(("chunk", "user", "year", "expected"), [
    (MEMO, ANALYST, None, False), (MEMO, CFO, None, True), (MEMO, CFO, 2024, False),
    (REPORT, ANALYST, 2024, True), (REPORT, ANALYST, 2025, False),
])
def test_is_allowed(chunk, user, year, expected):
    assert is_allowed(chunk, user, year) is expected


def test_acl_filter_without_year():
    f = acl_filter(ANALYST, None)
    assert len(f.must) == 1
    cond = f.must[0]
    assert cond.key == "access_level" and cond.match.any == ["public"]


def test_acl_filter_with_year():
    f = acl_filter(CFO, 2025)
    keys = {c.key: c for c in f.must}
    assert set(keys) == {"access_level", "fiscal_year"}
    assert keys["fiscal_year"].match.value == 2025
