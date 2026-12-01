"""Filesystem utility and exposed-path security tests."""

import time

import pytest
from fastapi import HTTPException

from services.fs.expose import ExposedPaths
from services.fs.utils import get_path_info, get_unique_path, to_list


class FakeService:
  def exception(self, status_code, message):
    raise HTTPException(status_code=status_code, detail=str(message))


def test_to_list_normalizes_scalar_and_list():
  assert to_list("file") == ["file"]
  assert to_list(["a", "b"]) == ["a", "b"]


def test_get_unique_path_returns_missing_path_unchanged(tmp_path):
  target = tmp_path / "new.txt"
  assert get_unique_path(target) == target


def test_get_unique_path_avoids_existing_file(tmp_path):
  target = tmp_path / "report.txt"
  target.write_text("existing", encoding="utf-8")

  unique = get_unique_path(target)

  assert unique == tmp_path / "report (1).txt"
  assert not unique.exists()


def test_get_path_info_reports_missing_path(tmp_path):
  missing = tmp_path / "missing.txt"

  info = get_path_info(missing, "home://missing.txt")

  assert info["exists"] is None
  assert info["absolute_path"] == str(missing.absolute())
  assert info["kikxpath"] == "home://missing.txt"


def test_get_path_info_reports_file_details(tmp_path):
  target = tmp_path / "notes.txt"
  target.write_text("hello", encoding="utf-8")

  info = get_path_info(target, "home://notes.txt")

  assert info["exists"] is True
  assert info["is_file"] is True
  assert info["directory"] is False
  assert info["size_bytes"] == 5


def test_exposed_paths_app_authorization_and_expiry(tmp_path, monkeypatch):
  exposed = ExposedPaths(FakeService())
  uid = exposed.add("root://public", tmp_path, "app-1", "app", 1)

  assert exposed.exists(uid)
  exposed.check_app(uid, "app-1")

  with pytest.raises(HTTPException) as forbidden:
    exposed.check_app(uid, "other-app")
  assert forbidden.value.status_code == 404

  real_time = time.time()
  monkeypatch.setattr(time, "time", lambda: real_time + 61)
  with pytest.raises(HTTPException) as expired:
    exposed.get_expose(uid)
  assert expired.value.status_code == 410
  assert not exposed.exists(uid)


def test_exposed_paths_clear_and_get_path(tmp_path):
  exposed = ExposedPaths(FakeService())
  uid = exposed.add("root://", tmp_path, "client-1", "client", None)

  exposed.check_client(uid, "client-1")
  kikxpath, path = exposed.get_path(uid, "notes.txt")

  assert kikxpath == "root://notes.txt"
  assert path == tmp_path / "notes.txt"
  assert exposed.clear_client("client-1") == 1
  assert not exposed.exists(uid)
