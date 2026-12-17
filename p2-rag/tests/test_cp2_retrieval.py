"""Контрольна точка 2: RRF, гібридний пошук, ACL і фільтр за роком."""
import pytest
from conftest import DIM

from finrag.fusion import rrf
from finrag.models import User
from finrag.period import extract_year, resolve_year
from finrag.retrieval import Retriever

ANALYST = User(id="u1", clearance=["public"])
CFO = User(id="u2", clearance=["public", "internal"])


def test_rrf_formula():
    result = dict(rrf([["a", "b"], ["b", "c"]], k=60))
    assert result["b"] == pytest.approx(1 / 62 + 1 / 61)
    assert result["a"] == pytest.approx(1 / 61)


def test_rrf_rewards_agreement_and_is_deterministic():
    # b є в обох списках, тож обходить a і c, які були першими лише в одному
    assert [d for d, _ in rrf([["a", "b"], ["c", "b"]])][0] == "b"
    assert [d for d, _ in rrf([["x", "y"], ["y", "x"]])] == ["x", "y"]   # нічия → за id


@pytest.fixture
def retriever(corpus, embed):
    return Retriever(corpus, embed, DIM)


@pytest.mark.parametrize("method", ["dense", "sparse"])
def test_acl_applies_to_both_branches(retriever, method):
    # Запит майже дослівно збігається з внутрішньою запискою
    ids = getattr(retriever, method)("прогноз виручки на 2026 рік", ANALYST)
    assert not any(i.startswith("memo-") for i in ids)


def test_hybrid_never_leaks_internal(retriever):
    chunks = retriever.hybrid("прогноз виручки на 2026 рік", ANALYST)
    assert all(c.access_level == "public" for c in chunks)


def test_internal_visible_with_clearance(retriever):
    chunks = retriever.hybrid("прогноз виручки на 2026 рік", CFO)
    assert chunks[0].doc_id == "memo-2025"


def test_year_filter(retriever):
    chunks = retriever.hybrid("виручка групи", ANALYST, year=2025)
    assert chunks and all(c.fiscal_year == 2025 for c in chunks)
    assert chunks[0].page == 14


@pytest.mark.parametrize(("q", "year"), [
    ("Яка виручка за 2025 рік?", 2025), ("Маржа у FY2024", 2024), ("Порівняй 2024 і 2025", 2025),
    ("Яка маржа EBITDA?", None), ("Скільки коштує 12345 акцій?", None),
])
def test_extract_year(q, year):
    assert extract_year(q) == year


def test_resolve_year_defaults_to_latest_and_says_so():
    assert resolve_year("Яка маржа?", [2023, 2025, 2024]) == (2025, False)
    assert resolve_year("Маржа за 2024", [2024, 2025]) == (2024, True)
