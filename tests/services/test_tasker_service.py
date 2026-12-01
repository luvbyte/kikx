"""Tests for task parsing, task registry lifecycle, and sudo boundaries."""

import pytest

from core.models.services import TaskerConfigModel
from services.tasker.tasks import Tasks


def make_app(tmp_path, sudo=False, config=None):
  config = config or TaskerConfigModel(main="{python} -u {app}/tasks/{name}.py {args}")

  app = type("App", (), {})()
  app.id = "app-1"
  app.name = "demo"
  app.app_path = tmp_path / "app"
  app.app_path.mkdir()
  app.is_sudo = sudo
  app.send_event = lambda *args: None
  app.get_app_data_path = lambda: tmp_path / "data"
  app.get_app_path = lambda: app.app_path
  app.get_app_cache_path = lambda: tmp_path / "cache"
  app.get_home_path = lambda: tmp_path / "home"
  app.user = type(
    "User",
    (),
    {"storage_path": tmp_path, "get_path_env": lambda self: str(tmp_path / "bin")},
  )()
  app.config = type("Config", (), {"get_service_config": lambda self, name: config})()
  return app


def test_parse_task_command_empty_input(tmp_path):
  tasks = Tasks(make_app(tmp_path))

  with pytest.raises(ValueError, match="Command not found"):
    tasks._parse_task_cmd("   ")


def test_parse_task_command_preserves_arguments(tmp_path):
  tasks = Tasks(make_app(tmp_path))

  command = tasks._parse_task_cmd('demo "hello world"')

  assert "demo" in command
  assert "hello world" in command


@pytest.mark.asyncio
async def test_create_task_records_sudo_only_for_sudo_app(tmp_path):
  tasks = Tasks(make_app(tmp_path, sudo=True))

  normal = await tasks.create_task("demo")
  privileged = await tasks.create_task("demo", can_sudo=True)

  normal_task = tasks.get_task(normal["id"])
  privileged_task = tasks.get_task(privileged["id"])

  assert not normal_task.sudo
  assert privileged_task.sudo


def test_get_task_unknown_raises(tmp_path):
  tasks = Tasks(make_app(tmp_path))

  with pytest.raises(RuntimeError, match="Task not found"):
    tasks.get_task("missing")


def test_remove_task_is_idempotent(tmp_path):
  tasks = Tasks(make_app(tmp_path))
  tasks.active_tasks["task-1"] = object()

  tasks.remove_task("task-1")
  tasks.remove_task("task-1")

  assert tasks.active_tasks == {}


@pytest.mark.asyncio
async def test_on_close_cleans_all_registered_tasks(tmp_path):
  tasks = Tasks(make_app(tmp_path))

  class FakeTask:
    async def clean(self):
      self.cleaned = True

  fake = FakeTask()
  tasks.active_tasks["task-1"] = fake

  await tasks.on_close()

  assert fake.cleaned
  assert tasks.active_tasks == {}
