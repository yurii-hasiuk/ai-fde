"""Контрольна точка 3: метрики пошуку й перевірка цитат."""
import pytest

from finrag.metrics import citations_valid, extract_citations, recall_at_k
from finrag.models import Chunk


def chunk(page):
    return Chunk(id=f"d:p{page}:0", doc_id="d", page=page, text="t", fiscal_year=2025)


def test_recall_at_k():
    assert recall_at_k(["a", "b", "c", "d"], {"b", "x"}, k=3) == 0.5
    assert recall_at_k(["a", "b"], {"b"}, k=1) == 0.0


def test_recall_requires_relevant():
    with pytest.raises(ValueError):
        recall_at_k(["a"], set(), k=1)


@pytest.mark.parametrize(("answer", "pages"), [
    ("Виручка 4,6 млрд грн [с. 14].", [14]),
    ("Маржа 23% [стор. 15], борг 750 млн [p. 15].", [15, 15]),
    ("Без посилань.", []),
])
def test_extract_citations(answer, pages):
    assert extract_citations(answer) == pages


def test_citations_must_exist_in_context():
    ctx = [chunk(14), chunk(15)]
    assert citations_valid("Виручка 4,6 млрд грн [с. 14].", ctx)
    assert not citations_valid("Виручка 4,6 млрд грн [с. 99].", ctx)    # вигадана сторінка
    assert not citations_valid("Виручка 4,6 млрд грн.", ctx)            # без цитати
