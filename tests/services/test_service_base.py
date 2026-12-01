"""Tests for the shared KikxService identity and exception helpers."""

import pytest
from fastapi import HTTPException, Request

from lib.service import KikxService


def make_request(headers=None):
  scope = {
    "type": "http",
    "method": "GET",
    "path": "/",
    "query_string": b"",
    "headers": [
      (key.lower().encode(), value.encode()) for key, value in (headers or {}).items()
    ],
  }
  return Request(scope)


def test_service_exception_preserves_http_exception():
  service = KikxService("/tmp/demo/main.py")
  original = HTTPException(status_code=418, detail="teapot")

  with pytest.raises(HTTPException) as caught:
    service.exception(500, original)

  assert caught.value is original


def test_service_exception_formats_detail():
  service = KikxService("/tmp/demo/main.py")

  with pytest.raises(HTTPException) as caught:
    service.exception(409, "Conflict")

  assert caught.value.status_code == 409
  assert caught.value.detail == "Conflict"


def test_service_missing_identity_headers():
  service = KikxService("/tmp/demo/main.py")

  with pytest.raises(HTTPException) as caught:
    service.get_client(make_request())

  assert caught.value.status_code == 401


def test_service_get_client_known_id():
  service = KikxService("/tmp/demo/main.py")
  client = object()
  core = type(
    "Core",
    (),
    {"get_client": lambda self, client_id: client if client_id == "client-1" else None},
  )()
  service._includes["core"] = core

  result = service.get_client(make_request({"kikx-client-id": "client-1"}))

  assert result is client


def test_service_get_client_unknown_id():
  service = KikxService("/tmp/demo/main.py")
  core = type("Core", (), {"get_client": lambda self, client_id: None})()
  service._includes["core"] = core

  with pytest.raises(HTTPException) as caught:
    service.get_client(make_request({"kikx-client-id": "missing"}))

  assert caught.value.status_code == 404


def test_service_get_client_app_and_app_missing():
  service = KikxService("/tmp/demo/main.py")
  core = type("Core", (), {"get_client_app_by_id": lambda self, app_id: (None, None)})()
  service._includes["core"] = core

  with pytest.raises(HTTPException) as caught:
    service.get_client_app(make_request({"kikx-app-id": "missing"}))

  assert caught.value.status_code == 404


def test_service_get_client_or_app_requires_identity_header():
  service = KikxService("/tmp/demo/main.py")

  with pytest.raises(HTTPException) as caught:
    service.get_client_or_app(make_request())

  assert caught.value.status_code == 401
