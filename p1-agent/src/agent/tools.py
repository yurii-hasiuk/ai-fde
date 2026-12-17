"""Інструменти агента (контрольна точка 3, розділ 1.5 посібника).

Безпека живе в коді інструмента, а не в промпті: модель може помилитися або піддатися
prompt injection, тож обмеження мають спрацювати незалежно від того, що вона попросить.

Порядок роботи: eval_node → safe_calculator → resolve_inside → read_file →
validate_public_url → fetch_url → TOOL_SPECS → build_toolset.
Тести: tests/test_cp3_helpers.py, tests/test_cp3_tools.py.
"""
import ast
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

MAX_EXPR_LEN = 200
MAX_EXPONENT = 100
MAX_BITS = 1_000


def eval_node(node: ast.AST) -> int | float:
    """Рекурсивно обчислити вузол AST, дозволяючи лише арифметику.

    Що зробити:
        ast.Constant з int/float (але НЕ bool) → значення;
        ast.BinOp з Add/Sub/Mult/Div/Mod/Pow → операція над eval_node(left), eval_node(right);
            для Pow: |показник| > MAX_EXPONENT → ValueError ДО обчислення;
            ціле з bit_length() > MAX_BITS → ValueError;
        ast.UnaryOp з UAdd/USub → +x / −x;
        будь-що інше (Name, Call, List, Attribute...) → ValueError.

    Підказка:
        Словник {ast.Add: operator.add, ...} замість ланцюжка if: type(node.op) — ключ.

    Пастка:
        isinstance(True, int) == True. Тому bool перевіряй окремо, інакше True + True == 2.

    Тест: test_cp3_helpers.py::test_eval_node*
    """
    raise NotImplementedError


def safe_calculator(expression: str) -> str:
    """Порахувати вираз без eval().

    Що зробити:
        довжина > MAX_EXPR_LEN → ValueError; ast.parse(expression, mode="eval"),
        SyntaxError → ValueError; результат eval_node(tree.body);
        float з цілим значенням → int (щоб було "8", а не "8.0"); повернути str.

    Тест: test_cp3_tools.py::test_calculator*
    """
    raise NotImplementedError


def resolve_inside(root: Path, path: str) -> Path:
    """Абсолютний шлях до файлу, гарантовано всередині root.

    Що зробити:
        candidate = (root / path).resolve(); якщо не candidate.is_relative_to(root.resolve())
        → PermissionError. Абсолютний path ("/etc/passwd") теж має впасти.

    Пастка:
        Перевірка `".." in path` не працює: є символічні посилання й "sub/../../x".
        Лише resolve() + is_relative_to().

    Тест: test_cp3_helpers.py::test_resolve_inside*
    """
    raise NotImplementedError


def read_file(path: str, root: Path) -> str:
    """Прочитати текстовий файл через resolve_inside; не файл → FileNotFoundError."""
    raise NotImplementedError


def validate_public_url(url: str) -> None:
    """Перевірити, що URL безпечно завантажувати.

    Що зробити:
        scheme не http/https → ValueError;
        hostname localhost, 127.0.0.1, 0.0.0.0, ::1 або починається з "10.", "192.168.",
        "169.254." → PermissionError. Нічого не повертає: або мовчить, або кидає.

    Чому:
        169.254.169.254 — сервіс метаданих хмари (AWS, GCP, Azure). Через нього SSRF-атака
        дістає облікові дані сервера.

    Тест: test_cp3_helpers.py::test_validate_public_url*
    """
    raise NotImplementedError


async def fetch_url(url: str, http: httpx.AsyncClient) -> str:
    """validate_public_url, потім await http.get(url, timeout=15, follow_redirects=True),
    raise_for_status(), повернути r.text.

    Best practice:
        httpx.AsyncClient передається ззовні: так тест підставляє MockTransport,
        а застосунок перевикористовує одне з'єднання.
    """
    raise NotImplementedError


TOOL_SPECS: list[dict[str, Any]] = [
    {"name": "calculator",
     "description": "Порахувати арифметичний вираз. Використовуй для будь-яких обчислень "
                    "замість рахування в голові. Дозволені числа, + - * / % ** і дужки.",
     "input_schema": {"type": "object", "properties": {"expression": {"type": "string"}},
                      "required": ["expression"]}},
    # TODO(CP3): read_file (параметр path) і fetch_url (параметр url).
    # Опис ≥ 40 символів: що робить інструмент, коли його брати, що він повертає.
]


def build_toolset(root: Path, http: httpx.AsyncClient) -> dict[str, Callable[..., Any]]:
    """Словник {назва: async-функція} для агентного циклу.

    Що зробити:
        Три вкладені async-функції-замикання з тими самими параметрами, що в TOOL_SPECS:
            async def _read_file(path: str) -> str: return read_file(path, root)
        Повернути {"read_file": ..., "fetch_url": ..., "calculator": ...}.

    Пастка:
        Назви параметрів мають збігатися зі схемою: цикл викликає fn(**block.input).

    Тест: test_cp3_tools.py::test_toolset*
    """
    raise NotImplementedError
