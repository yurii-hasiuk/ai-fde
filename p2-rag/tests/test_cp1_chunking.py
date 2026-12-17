"""Контрольна точка 1: нарізка сторінок на чанки зі збереженням номерів сторінок."""
import pytest

from finrag.chunking import chunk_pages
from finrag.models import Page

LONG = "\n\n".join(f"Абзац {i}. " + "Фінансові показники компанії. " * 12 for i in range(8))


def test_page_number_and_metadata_are_preserved():
    chunks = chunk_pages([Page(doc_id="d", page=7, text="Короткий текст сторінки.")],
                         fiscal_year=2025, access_level="internal")
    assert len(chunks) == 1
    c = chunks[0]
    assert (c.page, c.fiscal_year, c.access_level, c.id) == (7, 2025, "internal", "d:p7:0")


def test_chunks_never_cross_page_boundary():
    pages = [Page(doc_id="d", page=1, text="Перша сторінка."), Page(doc_id="d", page=2, text="Друга.")]
    chunks = chunk_pages(pages, fiscal_year=2025)
    assert [(c.page, c.text) for c in chunks] == [(1, "Перша сторінка."), (2, "Друга.")]


def test_respects_max_chars():
    chunks = chunk_pages([Page(doc_id="d", page=1, text=LONG)], fiscal_year=2025, max_chars=500, overlap=100)
    assert len(chunks) > 1
    assert all(len(c.text) <= 500 for c in chunks)


def test_neighbouring_chunks_overlap():
    chunks = chunk_pages([Page(doc_id="d", page=1, text=LONG)], fiscal_year=2025, max_chars=500, overlap=100)
    for a, b in zip(chunks, chunks[1:], strict=False):
        assert a.text[-50:] in b.text, "кінець попереднього чанка має повторюватися на початку наступного"


def test_ids_unique_and_deterministic():
    pages = [Page(doc_id="d", page=1, text=LONG)]
    first = [c.id for c in chunk_pages(pages, fiscal_year=2025, max_chars=500)]
    second = [c.id for c in chunk_pages(pages, fiscal_year=2025, max_chars=500)]
    assert first == second and len(set(first)) == len(first)


def test_no_empty_chunks():
    chunks = chunk_pages([Page(doc_id="d", page=1, text="\n\n\nТекст\n\n\n\n")], fiscal_year=2025)
    assert [c.text for c in chunks] == ["Текст"]


def test_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_pages([], fiscal_year=2025, max_chars=100, overlap=100)
