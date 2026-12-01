"""Tests for persistent KV collections and app-name sharing."""

import json

import pytest

from services.kv.main import Collection, KVM


def test_collection_load_missing_and_invalid_data(tmp_path):
  missing = Collection("demo", "app-1", tmp_path / "missing.json")
  assert missing.dump() == {}
  missing.close()

  invalid = tmp_path / "invalid.json"
  invalid.write_text("not json", encoding="utf-8")
  loaded = Collection("demo", "app-2", invalid)
  assert loaded.dump() == {}
  loaded.close()


def test_collection_set_get_reset_and_persistence(tmp_path):
  data_file = tmp_path / "services" / "kv" / "data.json"
  collection = Collection("demo", "app-1", data_file)

  assert collection.set("count", 3)
  assert collection.has("count")
  assert collection.get("count") == 3
  assert collection.dump() == {"count": 3}
  assert json.loads(data_file.read_text(encoding="utf-8")) == {"count": 3}

  assert collection.reset()
  assert collection.dump() == {}
  assert json.loads(data_file.read_text(encoding="utf-8")) == {}


def test_collection_get_or_set_and_pop(tmp_path):
  collection = Collection("demo", "app-1", tmp_path / "data.json")

  assert collection.get_or_set("name", "first") == "first"
  assert collection.get_or_set("name", "second") == "first"
  assert collection.pop("name") == "first"

  with pytest.raises(KeyError):
    collection.pop("missing")


def test_collection_save_failure_rolls_back_set_reset_and_pop(tmp_path, monkeypatch):
  collection = Collection("demo", "app-1", tmp_path / "data.json")
  assert collection.set("existing", 1)

  monkeypatch.setattr(collection, "_save_locked", lambda: False)

  assert not collection.set("existing", 2)
  assert collection.get("existing") == 1
  assert not collection.set("new", 3)
  assert not collection.has("new")
  assert not collection.reset()
  assert collection.dump() == {"existing": 1}


def test_collection_close_blocks_mutation_and_save(tmp_path):
  collection = Collection("demo", "app-1", tmp_path / "data.json")
  collection.close()

  with pytest.raises(RuntimeError, match="Collection is closed"):
    collection.set("key", "value")
  with pytest.raises(RuntimeError, match="Collection is closed"):
    collection.dump()


def test_collection_get_or_set_save_failure_rolls_back(tmp_path, monkeypatch):
  collection = Collection("demo", "app-1", tmp_path / "data.json")
  monkeypatch.setattr(collection, "_save_locked", lambda: False)

  with pytest.raises(OSError, match="Failed to persist"):
    collection.get_or_set("key", "value")

  assert not collection.has("key")


def test_kvm_reuses_collection_by_app_name(tmp_path):
  kvm = KVM()

  app1 = type(
    "App",
    (),
    {
      "name": "demo",
      "id": "runtime-1",
      "get_app_data_local_path": lambda self: tmp_path,
    },
  )()
  app2 = type(
    "App",
    (),
    {
      "name": "demo",
      "id": "runtime-2",
      "get_app_data_local_path": lambda self: tmp_path,
    },
  )()

  first = kvm.get_collection(None, app1)
  second = kvm.get_collection(None, app2)

  assert first is second
  assert first.created_app_id == "runtime-1"


def test_kvm_separates_collections_by_app_name(tmp_path):
  kvm = KVM()

  def app(name, app_id):
    return type(
      "App",
      (),
      {"name": name, "id": app_id, "get_app_data_local_path": lambda self: tmp_path},
    )()

  first = kvm.get_collection(None, app("demo-a", "1"))
  second = kvm.get_collection(None, app("demo-b", "2"))

  assert first is not second
