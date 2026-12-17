import hashlib
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from finrag.models import Page  # noqa: E402

DIM = 256


def fake_embed(text: str) -> list[float]:
    """Детермінований «ембедінг»: хеш слів у вектор. Для тестів ACL і фільтрів цього досить."""
    vec = [0.0] * DIM
    for word in text.lower().split():
        word = "".join(ch for ch in word if ch.isalnum())
        if word:
            vec[int(hashlib.md5(word.encode()).hexdigest(), 16) % DIM] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


REPORT_2024 = [
    Page(doc_id="acme-2024", page=12, text="Виручка групи склала 4,1 млрд грн, що на 8% більше, ніж торік."),
    Page(doc_id="acme-2024", page=13, text="Маржа EBITDA становила 21%.\n\nБорг зменшився до 900 млн грн."),
]
REPORT_2025 = [
    Page(doc_id="acme-2025", page=14, text="Виручка групи склала 4,6 млрд грн, що на 12% більше, ніж торік."),
    Page(doc_id="acme-2025", page=15, text="Маржа EBITDA становила 23%.\n\nБорг зменшився до 750 млн грн."),
]
MEMO_2025 = [
    Page(doc_id="memo-2025", page=1,
         text="Внутрішня записка: прогноз виручки на 2026 рік — 5,3 млрд грн. Не для розголошення."),
]


@pytest.fixture
def embed():
    return fake_embed


@pytest.fixture
def corpus():
    from finrag.chunking import chunk_pages
    return (chunk_pages(REPORT_2024, fiscal_year=2024)
            + chunk_pages(REPORT_2025, fiscal_year=2025)
            + chunk_pages(MEMO_2025, fiscal_year=2025, access_level="internal"))
