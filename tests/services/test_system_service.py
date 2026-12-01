"""Tests for system service alerts, invocation, logout, and config boundaries."""

import pytest
from fastapi import HTTPException

from services.system import main as system_main
from services.system.models import AlertModel, InvokeModel


class FakeClient:
  def __init__(self, apps=None):
    self.id = "client-1"
    self.apps = apps or {}
    self.events = []

  def get_app(self, app_id):
    return self.apps.get(app_id)

  async def send_event(self, event, payload):
    self.events.append((event, payload))


class FakeApp:
  def __init__(self, alerts=True, invoke=True, sudo=False):
    self.id = "app-1"
    self.name = "demo"
    self.title = "Demo"
    self.is_sudo = sudo
    self.manifest = type("Manifest", (), {"icon": "icon.png"})()

    class System:
      def check(self, name):
        return alerts if name == "alerts" else invoke if name == "invoke" else False

    self.config = type("Config", (), {"system": System()})()


def test_alert_model_defaults():
  alert = AlertModel(message="Notice")

  assert alert.type == "info"
  assert alert.priority == "normal"
  assert alert.extra == {}


@pytest.mark.asyncio
async def test_alert_requires_permission(monkeypatch):
  app = FakeApp(alerts=False)
  client = FakeClient()
  monkeypatch.setattr(system_main.srv, "get_client_app", lambda request: (client, app))

  with pytest.raises(HTTPException) as error:
    await system_main.alert(object(), AlertModel(message="Blocked"))

  assert error.value.status_code == 403


@pytest.mark.asyncio
async def test_alert_sends_payload(monkeypatch):
  app = FakeApp(alerts=True)
  client = FakeClient()
  monkeypatch.setattr(system_main.srv, "get_client_app", lambda request: (client, app))

  result = await system_main.alert(
    object(), AlertModel(message="Ready", uid="fixed-id")
  )

  assert result == {"uid": "fixed-id"}
  assert client.events[0][0] == "app:alert"
  assert client.events[0][1]["message"] == "Ready"


@pytest.mark.asyncio
async def test_client_app_event_rejects_missing_app(monkeypatch):
  client = FakeClient()
  monkeypatch.setattr(system_main.srv, "get_client", lambda request: client)
  payload = system_main.ClientAppEventModel(app_id="missing", event="ping", payload={})

  with pytest.raises(HTTPException) as error:
    await system_main.client_app_event(object(), payload)

  assert error.value.status_code == 404


@pytest.mark.asyncio
async def test_invoke_rejects_sudo_request_from_non_sudo_app(monkeypatch):
  app = FakeApp(invoke=True, sudo=False)
  client = FakeClient()
  core = type("Core", (), {"is_app_installed": lambda self, name: True})()
  monkeypatch.setattr(system_main.srv, "get_client_app", lambda request: (client, app))
  monkeypatch.setattr(system_main.srv, "get_core", lambda: core)

  payload = InvokeModel(action="openApp", payload={"name": "other", "sudo": True})

  with pytest.raises(HTTPException) as error:
    await system_main.invoke(object(), payload)

  assert error.value.status_code == 403


@pytest.mark.asyncio
async def test_invoke_action_sends_event(monkeypatch):
  app = FakeApp(invoke=True, sudo=False)
  client = FakeClient()
  monkeypatch.setattr(system_main.srv, "get_client_app", lambda request: (client, app))
  monkeypatch.setattr(system_main.srv, "get_core", lambda: object())

  payload = InvokeModel(action="action", payload={"command": "ping"})
  result = await system_main.invoke(object(), payload)

  assert result == {"message": "success"}
  assert client.events[0][0] == "app:invoke"
  assert client.events[0][1]["payload"] == {"command": "ping"}
