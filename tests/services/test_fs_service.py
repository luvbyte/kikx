"""Security and boundary tests for filesystem path resolution and helpers."""

import pytest
from fastapi import HTTPException

from services.fs.main import (
  _safe_archive_member,
  check_storage,
  ensure_filename,
  ensure_not_inside,
  resolve_app_path,
)


def test_ensure_filename_accepts_name_only():
  assert ensure_filename("report.txt") is None


@pytest.mark.parametrize("filename", ["", ".", "..", "nested/file.txt"])
def test_ensure_filename_rejects_invalid_names(filename):
  with pytest.raises(HTTPException) as error:
    ensure_filename(filename)
  assert error.value.status_code == 400


def test_safe_archive_member_contains_traversal(tmp_path):
  base = tmp_path / "base"
  base.mkdir()

  assert _safe_archive_member(base, "folder/file.txt")
  assert not _safe_archive_member(base, "../outside.txt")


def test_check_storage_permission_levels():
  class FS:
    root = "read"
    home = "read-write"
    os = "none"

  fs = FS()
  assert check_storage(fs, "root", "read")
  assert not check_storage(fs, "root", "write")
  assert check_storage(fs, "home", "write")
  assert not check_storage(fs, "os", "read")
  assert not check_storage(None, "root", "read")


def test_ensure_not_inside_rejects_directory_into_itself(tmp_path):
  source = tmp_path / "source"
  source.mkdir()

  with pytest.raises(HTTPException) as error:
    ensure_not_inside(source, source / "child")

  assert error.value.status_code == 400


def test_ensure_not_inside_allows_unrelated_destination(tmp_path):
  source = tmp_path / "source"
  source.mkdir()
  destination = tmp_path / "destination"

  assert ensure_not_inside(source, destination) is None


def test_resolve_app_path_rejects_read_only_app_protocol(monkeypatch, tmp_path):
  from services.fs import main as fs_main

  app = type(
    "App",
    (),
    {
      "config": type("Config", (), {"has_service": lambda self, name: True})(),
      "get_app_path": lambda self: tmp_path,
    },
  )()
  monkeypatch.setattr(fs_main.srv, "get_core", lambda: object())

  with pytest.raises(HTTPException) as error:
    resolve_app_path(app, "app://config.json", read=False)

  assert error.value.status_code == 400


def test_resolve_app_path_rejects_missing_service(monkeypatch):
  from services.fs import main as fs_main

  app = type(
    "App",
    (),
    {"config": type("Config", (), {"has_service": lambda self, name: False})()},
  )()
  monkeypatch.setattr(fs_main.srv, "get_core", lambda: object())

  with pytest.raises(HTTPException) as error:
    resolve_app_path(app, "data://notes.txt", read=True)

  assert error.value.status_code == 403
