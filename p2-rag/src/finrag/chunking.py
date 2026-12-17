"""Нарізка сторінок на чанки (контрольна точка 1).

Порядок роботи: split_paragraphs → split_long → pack_paragraphs → make_chunk_id → chunk_pages.
Тести: tests/test_cp1_helpers.py, tests/test_cp1_chunking.py.
"""
from finrag.models import AccessLevel, Chunk, Page


def split_paragraphs(text: str) -> list[str]:
    """Абзаци сторінки: розбиття за порожнім рядком ("\\n\\n"), strip(), без порожніх.

    Приклад:
        split_paragraphs("А\\n\\n\\n\\nБ  \\n\\n") == ["А", "Б"]

    Тест: test_cp1_helpers.py::test_split_paragraphs
    """
    raise NotImplementedError


def split_long(paragraph: str, max_chars: int, overlap: int) -> list[str]:
    """Розрізати абзац, довший за max_chars, на шматки з перекриттям.

    Що зробити:
        Шматок — paragraph[:max_chars]; наступний починається на overlap символів раніше,
        ніж закінчився попередній: paragraph = paragraph[max_chars - overlap:]. Останній залишок — теж шматок.
        Абзац, що вже вміщується, повертається як [paragraph].

    Приклад:
        split_long("abcdefghij", 4, 1) == ["abcd", "defg", "ghij"]

    Тест: test_cp1_helpers.py::test_split_long*
    """
    raise NotImplementedError


def pack_paragraphs(paragraphs: list[str], max_chars: int, overlap: int) -> list[str]:
    """Зібрати абзаци в тексти чанків не довші за max_chars, з перекриттям між сусідніми.

    Що зробити:
        current = ""; для кожного шматка з split_long(абзац):
            кандидат = current + "\\n\\n" + шматок (або просто шматок, якщо current порожній);
            кандидат вміщується → current = кандидат;
            інакше → current у результат; новий current = хвіст current[-overlap:] + "\\n\\n" + шматок,
                     якщо це вміщується в max_chars, інакше просто шматок.
        Наприкінці непорожній current — теж у результат.

    Навіщо перекриття:
        Факт на межі двох чанків («Виручка склала… | …4,6 млрд») інакше не знайдеться жодним із них.

    Тест: test_cp1_helpers.py::test_pack_paragraphs*
    """
    raise NotImplementedError


def make_chunk_id(doc_id: str, page: int, index: int) -> str:
    """Стабільний id: f"{doc_id}:p{page}:{index}", наприклад "acme-2025:p14:0".

    Best practice:
        Детермінований id (не uuid4) дає змогу переіндексувати документ без дублікатів
        і посилатися на чанк з еталонного набору evals.

    Тест: test_cp1_helpers.py::test_make_chunk_id
    """
    raise NotImplementedError


def chunk_pages(pages: list[Page], *, fiscal_year: int, access_level: AccessLevel = "public",
                max_chars: int = 1200, overlap: int = 200) -> list[Chunk]:
    """Нарізати сторінки на чанки з метаданими.

    Що зробити:
        overlap >= max_chars → ValueError. Для кожної сторінки ОКРЕМО:
        split_paragraphs → pack_paragraphs → Chunk(id=make_chunk_id(doc_id, page, i), doc_id, page, text,
        fiscal_year, access_level). Лічильник i починається з 0 на кожній сторінці.

    Чому окремо:
        Чанк, що перетинає межу сторінки, неможливо процитувати як «[с. 14]».

    Тест: test_cp1_chunking.py
    """
    raise NotImplementedError
