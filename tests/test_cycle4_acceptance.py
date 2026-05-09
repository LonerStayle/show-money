"""Cycle 4 acceptance tests — maps 1:1 to cycles/4/spec.md AC-4.x."""
import asyncio
import pytest


# ---- AC-4.2 (1/3): _client.http_get_json 이중 timeout 가드 -----------------


@pytest.mark.asyncio
async def test_client_returns_empty_dict_on_outer_timeout(monkeypatch):
    """asyncio.wait_for 가 발화하면 {} 반환."""
    from app.sources import _client

    async def slow_inner():
        await asyncio.sleep(20)
        return {"never": True}

    monkeypatch.setattr(_client, "DEFAULT_TOTAL_TIMEOUT", 0.05)
    # _client.http_get_json 자체가 inner 를 wait_for 로 감싸므로,
    # 실제 호출 url 을 stub 한 transport 가 sleep 하도록 설정.
    import httpx

    async def slow_handler(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(20)
        return httpx.Response(200, json={"ok": True})

    transport = httpx.MockTransport(slow_handler)

    real_client_init = httpx.AsyncClient.__init__

    def fast_client_init(self, *args, **kwargs):
        kwargs["transport"] = transport
        return real_client_init(self, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "__init__", fast_client_init)

    result = await _client.http_get_json(
        "https://example.com/list", source_id="test", total_timeout=0.05
    )
    assert result == {}


@pytest.mark.asyncio
async def test_client_returns_empty_dict_on_http_error(monkeypatch):
    """4xx / 5xx 응답 시 {} 반환."""
    from app.sources import _client
    import httpx

    async def err_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"err": "boom"})

    transport = httpx.MockTransport(err_handler)
    real_init = httpx.AsyncClient.__init__

    def stub_init(self, *args, **kwargs):
        kwargs["transport"] = transport
        return real_init(self, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "__init__", stub_init)

    result = await _client.http_get_json("https://example.com/x", source_id="test")
    assert result == {}


@pytest.mark.asyncio
async def test_client_returns_dict_on_success(monkeypatch):
    """200 응답 + JSON dict 반환 → 그대로."""
    from app.sources import _client
    import httpx

    async def ok_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"status": "000", "list": [{"a": 1}]})

    transport = httpx.MockTransport(ok_handler)
    real_init = httpx.AsyncClient.__init__

    def stub_init(self, *args, **kwargs):
        kwargs["transport"] = transport
        return real_init(self, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "__init__", stub_init)

    result = await _client.http_get_json("https://example.com/x", source_id="test")
    assert result == {"status": "000", "list": [{"a": 1}]}
