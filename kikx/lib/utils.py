import sys
import base64
import inspect

from uuid import uuid4
from pathlib import Path
from typing import Any
from importlib import import_module
from datetime import datetime, timezone
from importlib import util as importlib_util

from fastapi import WebSocket, HTTPException
from fastapi.responses import FileResponse

from starlette.websockets import WebSocketState

from packaging.version import Version, InvalidVersion
from packaging.specifiers import SpecifierSet, InvalidSpecifier


# ---------------------- Run coro / func


async def any_run(func, *args, **kwargs) -> Any:
  """Implement any run behavior for this module. This is an async operation and must be awaited.

  Args:
    func (type not declared: supplied by the caller).
    args (type not declared: additional positional arguments).
    kwargs (type not declared: additional keyword arguments).

  Returns:
    Any."""
  if inspect.iscoroutinefunction(func):
    return await func(*args, **kwargs)

  return func(*args, **kwargs)


# ---------------------- Timestamp


def get_timestamp() -> str:
  """Retrieve or resolve get timestamp from the current state or supplied inputs.

  Returns:
    str."""
  return datetime.now(timezone.utc).isoformat()


# ---------------------- UUID


def generate_uuid() -> str:
  """Implement generate uuid behavior for this module.

  Returns:
    str."""
  return uuid4().hex


# ---------------------- Version checking


def _convert_requirement(requirement: str) -> str:
  """Implement the private convert requirement helper used by this module.

  Args:
    requirement (str: supplied by the caller).

  Returns:
    str."""
  requirement = requirement.strip()

  # caret (^)
  if requirement.startswith("^"):
    v = Version(requirement[1:])

    if v.major > 0:
      upper = f"{v.major + 1}.0.0"
    elif v.minor > 0:
      upper = f"0.{v.minor + 1}.0"
    else:
      upper = f"0.0.{v.micro + 1}"

    return f">={v},<{upper}"

  # tilde (~)
  if requirement.startswith("~") and not requirement.startswith("~="):
    v = Version(requirement[1:])
    upper = f"{v.major}.{v.minor + 1}.0"
    return f">={v},<{upper}"

  # Bare version -> compatible release
  if not any(requirement.startswith(op) for op in ("<", ">", "!", "=", "~")):
    return f"~={requirement}"

  return requirement


def is_version_match(current_version: str, requirement: str) -> bool:
  """Return whether the is version match condition is satisfied.

  Args:
    current_version (str: supplied by the caller).
    requirement (str: supplied by the caller).

  Returns:
    bool."""
  try:
    version = Version(current_version)
    spec = SpecifierSet(_convert_requirement(requirement))
    return version in spec
  except (InvalidVersion, InvalidSpecifier):
    return False


def is_update_available(current_version: str, latest_version: str) -> bool:
  """Return whether the is update available condition is satisfied.

  Args:
    current_version (str: supplied by the caller).
    latest_version (str: supplied by the caller).

  Returns:
    bool."""
  try:
    return Version(latest_version) > Version(current_version)
  except InvalidVersion:
    return False


# ---------------------- Modules


def import_relative_module(path: str, name: str) -> Any:
  """
  Import a module relatively using standard import mechanisms.
  """
  return import_module(path, name)


def dynamic_import(module_name: str, file_path: str | Path, cache: bool = False) -> Any:
  """
  Dynamically import a Python module from a file path.

  Args:
    module_name: The name to assign to the module.
    file_path: The file path of the module.
    cache: Whether to store it in sys.modules.

  Returns:
    The imported module object.
  """
  if module_name in sys.modules:
    return sys.modules[module_name]

  file_path = Path(file_path).resolve()

  if not file_path.is_file():
    raise FileNotFoundError(f"File '{file_path}' not found.")

  spec = importlib_util.spec_from_file_location(module_name, str(file_path))

  if not spec or not spec.loader:
    raise ImportError(f"Could not load module from '{file_path}'")

  module = importlib_util.module_from_spec(spec)

  if cache:
    sys.modules[module_name] = module

  spec.loader.exec_module(module)
  return module


# ---------------------- Websocket


def is_websocket_connected(ws: WebSocket | None) -> bool:
  """Return whether the is websocket connected condition is satisfied.

  Args:
    ws (WebSocket | None: supplied by the caller).

  Side Effects:
    uses network or WebSocket communication.

  Returns:
    bool."""
  if not isinstance(ws, WebSocket):
    return False

  return (
    ws.client_state is WebSocketState.CONNECTED
    and ws.application_state is WebSocketState.CONNECTED
  )


async def send_event(websocket: WebSocket | None, event: str, payload: Any) -> None:
  """
  Send a JSON event to a WebSocket client.

  Args:
    websocket: WebSocket connection.
    event: Event name string.
    payload: Dict or callable returning a dict.
  """
  if websocket and is_websocket_connected(websocket):
    try:
      await websocket.send_json(
        {"event": event, "payload": payload() if callable(payload) else payload}
      )
    except Exception:
      pass


# ---------------------- Conversion


def convert_to_base64(data: bytes) -> str:
  """
  Convert bytes to a base64-encoded string.

  Args:
    data: Byte data to encode.

  Returns:
    UTF-8 base64-encoded string.
  """
  return base64.b64encode(data).decode("utf-8")


# ---------------------- Path


# Get project path
def get_root_path() -> Path:
  """Retrieve or resolve get root path from the current state or supplied inputs.

  Returns:
    Path."""
  return Path(__file__).resolve().parent.parent


def ensure_dir(path: str | Path) -> Path:
  """
  Ensure a directory exists; create it if missing.

  Args:
    path: Directory path.

  Returns:
    Same path.
  """
  path = Path(path)
  Path(path).mkdir(parents=True, exist_ok=True)
  return path


def file_response(base: str | Path, *paths) -> FileResponse:
  """
  Safely join base with one or more path components.
  Returns a file response for a path guaranteed to be inside base.
  """
  base = Path(base).resolve()
  full_path = base.joinpath(*paths).resolve()

  if not full_path.is_relative_to(base):
    raise HTTPException(403, "Forbidden path")

  if not full_path.is_file():
    raise HTTPException(404, "File not found")

  return FileResponse(full_path)


def joinpath(base: str | Path, *parts) -> Path:
  """Implement joinpath behavior for this module.

  Args:
    base (str | Path: supplied by the caller).
    parts (type not declared: additional positional arguments).

  Returns:
    Path.

  Raises:
    HTTPException: When the implementation explicitly raises this error."""
  base = Path(base).resolve()
  target = base.joinpath(*parts).resolve()

  if not target.is_relative_to(base):
    raise HTTPException(401, "Path traversal detected")

  return target


def is_safe_path(base: str | Path, *parts) -> bool:
  """Return whether the is safe path condition is satisfied.

  Args:
    base (str | Path: supplied by the caller).
    parts (type not declared: additional positional arguments).

  Returns:
    bool."""
  base = Path(base).resolve()
  target = base.joinpath(*parts).resolve()

  return target.is_relative_to(base)
