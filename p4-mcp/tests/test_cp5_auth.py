"""Контрольна точка 5: HTTP-транспорт з Bearer-токеном, fail-closed."""
import httpx
import pytest

from qbank_mcp.auth import BearerAuthMiddleware, build_http_app

TOKEN = "s3cr3t-token-for-tests"


async def ok_app(scope, receive, send):
    await send({"type": "http.response.start", "status": 200, "headers": []})
    await send({"type": "http.response.body", "body": b"ok"})


def client(app):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


@pytest.mark.parametrize("headers", [
    {}, {"Authorization": "Bearer wrong"}, {"Authorization": TOKEN}, {"Authorization": f"bearer  {TOKEN}"},
])
async def test_rejects_missing_or_wrong_token(headers):
    async with client(BearerAuthMiddleware(ok_app, TOKEN)) as c:
        r = await c.get("/mcp", headers=headers)
    assert r.status_code == 401
    assert r.headers["www-authenticate"].startswith("Bearer")


async def test_accepts_correct_token():
    async with client(BearerAuthMiddleware(ok_app, TOKEN)) as c:
        r = await c.get("/mcp", headers={"Authorization": f"Bearer {TOKEN}"})
    assert r.status_code == 200


@pytest.mark.parametrize("token", [None, ""])
def test_fails_closed_without_token(server, token):
    with pytest.raises(RuntimeError):
        build_http_app(server, token)


async def test_real_mcp_endpoint_is_protected(server):
    app = build_http_app(server, TOKEN)
    async with client(app) as c:
        r = await c.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert r.status_code == 401
