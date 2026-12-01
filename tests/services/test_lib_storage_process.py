"""Tests for shared storage and subprocess helpers."""

from lib.process import Process, ProcessBuilder, sh
from lib.storage import KVStorage


class FakePopen:
  def __init__(self, stdout=b"hello\n", returncode=0):
    self.stdout = type("Stdout", (), {"read": lambda self: stdout})()
    self.returncode = returncode

  def wait(self):
    return self.returncode


def test_kv_storage_normal_operations():
  storage = KVStorage()

  assert storage.get("missing") is None
  assert storage.get("missing", "fallback") == "fallback"
  assert not storage.has("key")

  storage.set("key", {"value": 1})

  assert storage.has("key")
  assert storage.get("key") == {"value": 1}
  assert storage.get_or_set("key", "replacement") == {"value": 1}
  assert storage.pop("key") == {"value": 1}
  assert not storage.has("key")


def test_kv_storage_pop_missing_is_optional():
  storage = KVStorage()

  assert storage.pop("missing", raise_error=False) is None


def test_kv_storage_reset():
  storage = KVStorage()
  storage.set("one", 1)
  storage.set("two", 2)

  storage.reset()

  assert storage.get("one") is None
  assert storage.get("two") is None


def test_process_output_waits_and_returns_exit_code():
  process = Process(FakePopen(b"  output  ", 7))  # type: ignore

  assert process.output() == "output"
  assert process.returncode == 7


def test_process_output_without_stdout():
  fake = FakePopen()
  fake.stdout = None  # type: ignore

  assert Process(fake).output() == ""  # type: ignore


def test_process_builder_run_delegates_to_popen(monkeypatch):
  fake = FakePopen(b"ok", 0)
  calls = {}

  def fake_popen(command, **kwargs):
    calls.update(command=command, kwargs=kwargs)
    return fake

  monkeypatch.setattr("lib.process.Popen", fake_popen)

  process = sh("example --flag").run()

  assert calls["command"] == "example --flag"
  assert process.output() == "ok"


def test_process_builder_capture_output_false_inherits_stdio(monkeypatch):
  calls = {}

  def fake_popen(command, **kwargs):
    calls.update(kwargs)
    return FakePopen()

  monkeypatch.setattr("lib.process.Popen", fake_popen)

  builder = ProcessBuilder("example")
  builder.run(capture_output=False)

  assert calls["stdin"] is not None
  assert calls["stdout"] is not None
  assert calls["stderr"] is not None
