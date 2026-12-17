"""Контрольна точка 1, юніт-тести допоміжних функцій нарізки."""
import pytest

from finrag.chunking import make_chunk_id, pack_paragraphs, split_long, split_paragraphs


def test_split_paragraphs():
    assert split_paragraphs("А\n\n\n\nБ  \n\n") == ["А", "Б"]
    assert split_paragraphs("Один рядок\nдругий рядок") == ["Один рядок\nдругий рядок"]
    assert split_paragraphs("  \n\n ") == []


def test_split_long():
    assert split_long("abcdefghij", 4, 1) == ["abcd", "defg", "ghij"]


def test_split_long_short_paragraph_untouched():
    assert split_long("коротко", 100, 10) == ["коротко"]


def test_split_long_without_overlap():
    assert split_long("abcdef", 2, 0) == ["ab", "cd", "ef"]


def test_pack_paragraphs_joins_small_ones():
    assert pack_paragraphs(["aa", "bb", "cc"], max_chars=10, overlap=0) == ["aa\n\nbb\n\ncc"]


def test_pack_paragraphs_starts_new_chunk_with_overlap():
    pieces = pack_paragraphs(["a" * 6, "b" * 6], max_chars=10, overlap=2)
    assert pieces == ["aaaaaa", "aa\n\nbbbbbb"]


@pytest.mark.parametrize(("paras", "max_chars"), [(["x" * 30, "y" * 7, "z" * 25], 20), (["a" * 100], 15)])
def test_pack_paragraphs_never_exceeds_max(paras, max_chars):
    assert all(len(p) <= max_chars for p in pack_paragraphs(paras, max_chars, 5))


def test_pack_paragraphs_empty():
    assert pack_paragraphs([], 100, 10) == []


def test_make_chunk_id():
    assert make_chunk_id("acme-2025", 14, 0) == "acme-2025:p14:0"
