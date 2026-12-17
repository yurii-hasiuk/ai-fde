"""CP5. Streamable HTTP з Bearer-токеном (tests/test_cp5_helpers.py, tests/test_cp5_auth.py, розділ 4.3).

BearerAuthMiddleware — «чистий» ASGI-middleware:
- запити не-HTTP (lifespan) пропускає далі;
- заголовок Authorization має дорівнювати "Bearer <token>" — порівняння hmac.compare_digest
  (сталий час, без витоку через таймінги);
- інакше 401, JSON {"error": "unauthorized"} і заголовок WWW-Authenticate: Bearer realm="qbank";
- порожній token у конструкторі → RuntimeError.
build_http_app(server, token): немає токена → RuntimeError (fail-closed);
інакше server.streamable_http_app() + add_middleware(BearerAuthMiddleware, token=token).

Запуск: MCP_API_TOKEN=... uv run uvicorn qbank_mcp.http:app --port 8000 — модуль http.py напиши сам.
"""
from mcp.server.mcpserver import MCPServer
from starlette.applications import Starlette
from starlette.types import ASGIApp, Receive, Scope, Send


def get_header(scope: Scope, name: bytes) -> bytes:
    """Значення HTTP-заголовка з ASGI scope або b"".

    ASGI зберігає заголовки як список пар байтів у нижньому регістрі:
        scope["headers"] == [(b"authorization", b"Bearer ..."), (b"host", b"...")]

    Тест: test_cp5_helpers.py::test_get_header
    """
    raise NotImplementedError


def token_matches(header: bytes, token: str) -> bool:
    """Чи дорівнює заголовок рівно b"Bearer <token>".

    Пастка:
        header == expected порівнює побайтово й зупиняється на першій відмінності: за часом відповіді
        можна вгадувати токен посимвольно. hmac.compare_digest працює за сталий час.

    Тест: test_cp5_helpers.py::test_token_matches
    """
    raise NotImplementedError


async def send_unauthorized(send: Send) -> None:
    """Відповідь 401 двома ASGI-повідомленнями.

    1. {"type": "http.response.start", "status": 401, "headers": [
           (b"content-type", b"application/json"), (b"www-authenticate", b'Bearer realm="qbank"')]}
    2. {"type": "http.response.body", "body": b'{"error": "unauthorized"}'}

    WWW-Authenticate підказує клієнту, яку схему автентифікації очікують (так вимагає RFC 6750).
    """
    raise NotImplementedError


class BearerAuthMiddleware:
    def __init__(self, app: ASGIApp, token: str) -> None:
        """Зберегти app і token; порожній token → RuntimeError (fail-closed)."""
        raise NotImplementedError

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Не-HTTP (lifespan) — пропустити далі. HTTP: token_matches(get_header(...)) або send_unauthorized."""
        raise NotImplementedError


def build_http_app(server: MCPServer, token: str | None) -> Starlette:
    """Немає токена → RuntimeError. Інакше server.streamable_http_app() + add_middleware(BearerAuthMiddleware, token=token)."""
    raise NotImplementedError
