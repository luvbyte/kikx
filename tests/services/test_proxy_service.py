"""Tests for proxy forwarding, response shaping, and error mapping."""

import httpx
import pytest

from fastapi import HTTPException, Request, Response

from services.proxy.main import _forward_request, forward_request


class FakeAsyncClient:
  response = None
  error = None

  async def __aenter__(self):
    return self

  async def __aexit__(self, exc_type, exc, tb):
    return False

  async def request(self, method, url, **kwargs):
    if isinstance(self.error, Exception):
      raise self.error
    return self.response


def make_request(query="?x=1", headers=None, body=b""):
  scope = {
    "type": "http",
    "method": "POST",
    "path": "/",
    "query_string": query.lstrip("?").encode(),
    "headers": [
      (key.lower().encode(), value.encode()) for key, value in (headers or {}).items()
    ],
  }

  async def receive():
    return {"type": "http.request", "body": body, "more_body": False}

  return Request(scope, receive)


@pytest.mark.asyncio
async def test_forward_request_get_preserves_params_and_strips_proxy_headers(
  monkeypatch,
):
  response = httpx.Response(
    201,
    headers={"content-type": "application/json", "set-cookie": "value=ok"},
    content=b'{"ok":true}',
  )
  calls = {}

  class Client(FakeAsyncClient):
    async def request(self, method, url, **kwargs):
      calls.update(method=method, url=url, kwargs=kwargs)
      return response

  monkeypatch.setattr(
    "services.proxy.main.httpx.AsyncClient", lambda **kwargs: Client()
  )
  request = make_request(
    "?__proxy_target=https://example.test/api&x=1",
    {"host": "backend.test", "kikx-app-id": "app-1"},
  )

  result = await _forward_request("GET", request, {"kikx-app-id": "app-1"})

  assert isinstance(result, Response)
  assert result.status_code == 201
  assert calls["url"] == "https://example.test/api"
  assert calls["kwargs"]["params"] == {"x": "1"}
  assert result.headers["access-control-allow-origin"] == "null"


@pytest.mark.asyncio
async def test_forward_request_post_sends_body(monkeypatch):
  response = httpx.Response(200, content=b"ok")
  calls = {}

  class Client(FakeAsyncClient):
    async def request(self, method, url, **kwargs):
      calls.update(method=method, url=url, kwargs=kwargs)
      return response

  monkeypatch.setattr(
    "services.proxy.main.httpx.AsyncClient", lambda **kwargs: Client()
  )
  request = make_request("?__proxy_target=https://example.test", body=b"payload")

  result = await _forward_request("POST", request, {"authorization": "test"})

  assert result.status_code == 200
  assert calls["kwargs"]["content"] == b"payload"


@pytest.mark.asyncio
async def test_forward_request_missing_target_raises_bad_request(monkeypatch):
  monkeypatch.setattr(
    "services.proxy.main.httpx.AsyncClient", lambda **kwargs: FakeAsyncClient()
  )
  request = make_request("?x=1")

  with pytest.raises(HTTPException) as error:
    await _forward_request("GET", request, {})

  assert error.value.status_code == 400


@pytest.mark.asyncio
async def test_forward_request_timeout_maps_to_gateway_timeout(monkeypatch):
  class Client(FakeAsyncClient):
    async def request(self, method, url, **kwargs):
      raise httpx.TimeoutException("slow")

  monkeypatch.setattr(
    "services.proxy.main.httpx.AsyncClient", lambda **kwargs: Client()
  )
  request = make_request("?__proxy_target=https://example.test")

  with pytest.raises(HTTPException) as error:
    await _forward_request("GET", request, {})

  assert error.value.status_code == 504


@pytest.mark.asyncio
async def test_forward_request_permission_for_app(monkeypatch):
  app = type(
    "App",
    (),
    {
      "config": type(
        "Config", (), {"has_service": lambda self, name: name == "proxy"}
      )()
    },
  )()

  monkeypatch.setattr(
    "services.proxy.main.srv.get_client_or_app", lambda request: (object(), app)
  )
  monkeypatch.setattr(
    "services.proxy.main._forward_request", lambda *args: fake_response()
  )

  async def fake_response():
    return Response(status_code=204)

  request = make_request(headers={"kikx-app-id": "app-1", "host": "backend.test"})

  result = await forward_request("GET", request)

  assert result.status_code == 204
