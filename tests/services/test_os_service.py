"""Tests for the OS service permission boundary and command dispatch."""

import pytest
from fastapi import HTTPException

from services.os.main import OSC, OSCommandModel, check_permission


class FakeHeaderRequest:
  def __init__(self, headers=None):
    self.headers = headers or {}


def test_os_command_model_defaults():
  payload = OSCommandModel(name="getenv")

  assert payload.args == []
  assert payload.options == {}


def test_os_service_dispatches_known_commands(monkeypatch):
  fake_os = type(
    "OS",
    (),
    {
      "get_username": lambda self: "test-user",
      "getenv": lambda self, key, default=None: "value" if key == "NAME" else default,
      "setenv": lambda self, key, value: (key, value),
      "unsetenv": lambda self, key: key,
      "environment": {"NAME": "value"},
    },
  )()
  fake_core = type("Core", (), {"os": fake_os})()

  monkeypatch.setattr("services.os.main.srv.get_core", lambda: fake_core)

  osc = OSC()

  assert osc.ex_username() == "test-user"
  assert osc.ex_getenv("NAME") == "value"
  assert osc.ex_setenv("NAME", "new") == ("NAME", "new")
  assert osc.ex_unsetenv("NAME") == "NAME"
  assert osc.ex_environment() == {"NAME": "value"}


def test_os_service_rejects_unknown_command(monkeypatch):
  fake_core = type("Core", (), {"os": object()})()
  monkeypatch.setattr("services.os.main.srv.get_core", lambda: fake_core)

  with pytest.raises(HTTPException) as error:
    OSC().get_func("does-not-exist")

  assert error.value.status_code == 404


def test_check_permission_allows_client(monkeypatch):
  core = object()
  monkeypatch.setattr("services.os.main.srv.get_core", lambda: core)
  monkeypatch.setattr(
    "services.os.main.srv.get_client_or_app", lambda request: (object(), None)
  )

  assert check_permission(FakeHeaderRequest()) is core


def test_check_permission_requires_app_permission(monkeypatch):
  core = object()
  app = type(
    "App",
    (),
    {"config": type("Config", (), {"has_service": lambda self, name: False})()},
  )()
  monkeypatch.setattr("services.os.main.srv.get_core", lambda: core)
  monkeypatch.setattr(
    "services.os.main.srv.get_client_or_app", lambda request: (object(), app)
  )

  with pytest.raises(HTTPException) as error:
    check_permission(FakeHeaderRequest())

  assert error.value.status_code == 403
