"""Tests for microservice registry state and lifecycle cleanup."""

import pytest

from services.micro import main as micro_main
from services.micro.main import MicroServices


class FakeService:
  def __init__(self, persistent=False):
    self.is_persistent = persistent
    self.cleaned = False

  async def clean(self):
    self.cleaned = True


@pytest.mark.asyncio
async def test_micro_stop_removes_only_named_service():
  manager = MicroServices()
  one = FakeService()
  two = FakeService()
  manager._active["demo"] = {"one": one, "two": two}

  await manager.stop_service("demo", "one")

  assert one.cleaned
  assert "one" not in manager._active["demo"]
  assert manager._active["demo"]["two"] is two


@pytest.mark.asyncio
async def test_micro_stop_missing_service_raises():
  manager = MicroServices()

  with pytest.raises(RuntimeError, match="not running"):
    await manager.stop_service("demo", "missing")


@pytest.mark.asyncio
async def test_micro_stop_all_cleans_and_removes_app():
  manager = MicroServices()
  service = FakeService()
  manager._active["demo"] = {"one": service}

  await manager.stop_all("demo")

  assert service.cleaned
  assert "demo" not in manager._active


@pytest.mark.asyncio
async def test_micro_app_close_preserves_persistent_services(monkeypatch):
  core = type("Core", (), {"get_apps_by_name": lambda self, name: []})()
  monkeypatch.setattr(micro_main.srv, "get_core", lambda: core)
  manager = MicroServices()
  persistent = FakeService(persistent=True)
  transient = FakeService(persistent=False)
  manager._active["demo"] = {"persistent": persistent, "transient": transient}

  await manager.remove_app_services("demo")

  assert persistent in manager._active["demo"].values()
  assert not persistent.cleaned
  assert transient.cleaned
  assert "transient" not in manager._active["demo"]


@pytest.mark.asyncio
async def test_micro_app_close_force_removes_persistent_services(monkeypatch):
  core = type("Core", (), {"get_apps_by_name": lambda self, name: []})()
  monkeypatch.setattr(micro_main.srv, "get_core", lambda: core)
  manager = MicroServices()
  persistent = FakeService(persistent=True)
  manager._active["demo"] = {"persistent": persistent}

  await manager.remove_app_services("demo", force=True)

  assert persistent.cleaned
  assert "demo" not in manager._active


@pytest.mark.asyncio
async def test_micro_shutdown_cleans_all_services_once():
  manager = MicroServices()
  first = FakeService()
  second = FakeService()
  manager._active = {"one": {"a": first}, "two": {"b": second}}

  await manager.on_close()

  assert first.cleaned
  assert second.cleaned
  assert manager._active == {}
