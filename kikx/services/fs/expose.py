import time

from pathlib import Path
from typing import Any

from lib.utils import generate_uuid


class ExposedPaths:
  """Represent ExposedPaths state and behavior. Instance state includes _exposed, srv."""

  def __init__(self, srv):
    """Initialize the instance and configure its runtime state.

    Args:
      srv (type not declared: supplied by the caller).

    Returns:
      None; initializes instance state."""
    self.srv = srv
    # ID: { id: str, root: Path, type: str, expires: float | None }
    self._exposed: dict = {}

  def exists(self, uid: str) -> bool:
    """Implement exists behavior for ExposedPaths.

    Args:
      uid (str: supplied by the caller).

    Returns:
      bool."""
    return uid in self._exposed

  # ---------------------- Checks
  def check_uid(self, uid: str) -> None:
    """Return whether the check uid condition is satisfied.

    Args:
      uid (str: supplied by the caller).

    Returns:
      None."""
    if not self.exists(uid):
      self.srv.exception(404, "uid not found")

  def get_expose(self, uid: str) -> dict[str, Any]:
    """Retrieve or resolve get expose from the current state or supplied inputs.

    Args:
      uid (str: supplied by the caller).

    Returns:
      dict[str, Any]."""
    self.check_uid(uid)

    ex = self._exposed[uid]

    if ex["expires"] is not None and time.time() >= ex["expires"]:
      del self._exposed[uid]
      self.srv.exception(410, "uid expired")

    return ex

  def check(self, uid: str, _id: str, _type: str) -> None:
    """Implement check behavior for ExposedPaths.

    Args:
      uid (str: supplied by the caller).
      _id (str: supplied by the caller).
      _type (str: supplied by the caller).

    Returns:
      None."""
    ex = self.get_expose(uid)

    if ex["type"] != _type or ex["id"] != _id:
      self.srv.exception(404, "Forbidden")

  def check_app(self, uid: str, app_id: str) -> None:
    """Return whether the check app condition is satisfied.

    Args:
      uid (str: supplied by the caller).
      app_id (str: supplied by the caller).

    Returns:
      None."""
    self.check(uid, app_id, "app")

  def check_client(self, uid: str, client_id: str) -> None:
    """Return whether the check client condition is satisfied.

    Args:
      uid (str: supplied by the caller).
      client_id (str: supplied by the caller).

    Returns:
      None."""
    self.check(uid, client_id, "client")

  # ---------------------- Add
  def add(
    self, kikxpath: str, path: Path, _id: str, _type: str, expires: float | None
  ) -> str:
    """Implement add behavior for ExposedPaths.

    Args:
      kikxpath (str: supplied by the caller).
      path (Path: supplied by the caller).
      _id (str: supplied by the caller).
      _type (str: supplied by the caller).
      expires (float | None: supplied by the caller).

    Returns:
      str."""
    uid = generate_uuid()

    self._exposed[uid] = {
      "id": _id,
      "root": path,
      "kikxpath": kikxpath,
      "type": _type,
      "expires": time.time() + expires * 60 if expires is not None else None,
    }

    return uid

  # ---------------------- Remove
  def remove_app(self, uid: str, app_id: str) -> None:
    """Remove, close, or stop remove app and update lifecycle state.

    Args:
      uid (str: supplied by the caller).
      app_id (str: supplied by the caller).

    Returns:
      None."""
    self.check_app(uid, app_id)
    del self._exposed[uid]

  def remove_client(self, uid: str, client_id: str) -> None:
    """Remove, close, or stop remove client and update lifecycle state.

    Args:
      uid (str: supplied by the caller).
      client_id (str: supplied by the caller).

    Returns:
      None."""
    self.check_client(uid, client_id)
    del self._exposed[uid]

  # ---------------------- Clear
  def clear(self, _id: str, _type: str) -> int:
    """Implement clear behavior for ExposedPaths.

    Args:
      _id (str: supplied by the caller).
      _type (str: supplied by the caller).

    Returns:
      int."""
    exposed = [
      uid
      for uid, value in self._exposed.items()
      if value["type"] == _type and value["id"] == _id
    ]

    for uid in exposed:
      self._exposed.pop(uid, None)

    return len(exposed)

  def clear_app(self, app_id: str) -> int:
    """Remove, close, or stop clear app and update lifecycle state.

    Args:
      app_id (str: supplied by the caller).

    Returns:
      int."""
    return self.clear(app_id, "app")

  def clear_client(self, client_id: str) -> int:
    """Remove, close, or stop clear client and update lifecycle state.

    Args:
      client_id (str: supplied by the caller).

    Returns:
      int."""
    return self.clear(client_id, "client")

  # ---------------------- Serve
  def get_path(self, uid: str, path: str | None = None) -> tuple[str, Path]:
    """Retrieve or resolve get path from the current state or supplied inputs.

    Args:
      uid (str: supplied by the caller).
      path (str | None: supplied by the caller).

    Returns:
      tuple[str, Path]."""
    ex = self.get_expose(uid)
    root = ex["root"]

    kikxpath = ex["kikxpath"]

    if path:
      if kikxpath.endswith("://"):
        kikxpath = f"{kikxpath}{path.lstrip('/')}"
      else:
        kikxpath = f"{kikxpath.rstrip('/')}/{path.lstrip('/')}"

    return kikxpath, root / path if path else root
