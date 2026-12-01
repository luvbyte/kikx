"""Tests for task event handlers and safe task formatting."""

import pytest

from services.tasker.handler import Handler, create_handler
from services.tasker.tasks import SafeDict, Task


def test_safe_dict_preserves_missing_template_fields():
  values = SafeDict({"name": "demo"})

  assert values["name"] == "demo"
  assert values["missing"] == "{missing}"


@pytest.mark.asyncio
async def test_handler_sends_structured_status_events():
  sent = []

  async def send_event(event, payload):
    sent.append((event, payload))

  handler = create_handler("handler-1", send_event)

  await handler.started("running")
  await handler.output({"index": 0, "message": "line"})
  await handler.ended("done")

  assert sent == [
    (
      "tasker-data",
      {"id": "handler-1", "data": {"status": "started", "output": "running"}},
    ),
    (
      "tasker-data",
      {
        "id": "handler-1",
        "data": {"status": "output", "output": {"index": 0, "message": "line"}},
      },
    ),
    ("tasker-data", {"id": "handler-1", "data": {"status": "ended", "output": "done"}}),
  ]


@pytest.mark.asyncio
async def test_handler_without_id_does_not_call_app():
  called = False

  async def send_event(*args):
    nonlocal called
    called = True

  handler = Handler(None, send_event)
  await handler.error("failure")

  assert not called


@pytest.mark.asyncio
async def test_handler_ignores_delivery_failure():
  async def send_event(*args):
    raise RuntimeError("delivery failed")

  handler = Handler("handler-1", send_event)
  await handler.started("running")


def test_task_output_modes_and_info():
  task = Task("echo test", {}, False, "/tmp", False, "*")

  assert task.is_output_both
  assert task.is_output_save
  assert task.is_output_send

  info = task.info()
  assert info["started"] is False
  assert info["completed"] is False
  assert info["output_count"] == 0
  assert info["running"] is False


def test_task_output_save_and_clear():
  task = Task("echo test", {}, False, "/tmp", False, "save")

  assert not task.is_output_send
  assert task.is_output_save

  task.task_output["i_0"] = {"index": 0, "message": "first"}

  assert task.get_task_output() == [{"index": 0, "message": "first"}]
  assert task.get_task_output(0) == [{"index": 0, "message": "first"}]

  task.clear_output()
  assert task.get_task_output() == []


@pytest.mark.asyncio
async def test_task_send_requires_running_process():
  task = Task("echo test", {}, False, "/tmp", False, "send")

  with pytest.raises(RuntimeError, match="Task not running"):
    await task.send("input")
