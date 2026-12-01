import logging

from typing import Any

from fastapi import Depends, HTTPException, Request
from pydantic import BaseModel, Field

from lib.service import create_service


logger = logging.getLogger(__name__)

srv = create_service(__file__)


# ---------------------- Permission
def check_permission(request: Request):
  """Return whether the check permission condition is satisfied.

  Args:
    request (Request: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  core = srv.get_core()

  client, app = srv.get_client_or_app(request)

  # Clients are allowed to access the service.
  if app is None:
    return core

  # Apps must have the OS service enabled.
  if not app.config.has_service("os"):
    srv.exception(403, "Service 'os' not found in config")

  return core


# ---------------------- Models
class OSCommandModel(BaseModel):
  """Represent OSCommandModel state and behavior. Base classes: BaseModel."""

  name: str
  args: list[Any] = Field(default_factory=list)
  options: dict[str, Any] = Field(default_factory=dict)


# ---------------------- OSC
class OSC:
  """Represent OSC state and behavior."""

  @property
  def os(self):
    """Implement os behavior for OSC.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return srv.get_core().os

  # ---------------------- Functions
  def ex_username(self) -> str:
    """Implement ex username behavior for OSC.

    Returns:
      str."""
    return self.os.get_username()

  def ex_getenv(self, key: str, default=None) -> Any:
    """Implement ex getenv behavior for OSC.

    Args:
      key (str: supplied by the caller).
      default (type not declared: supplied by the caller).

    Returns:
      Any."""
    return self.os.getenv(key, default)

  def ex_setenv(self, key, value) -> None:
    """Implement ex setenv behavior for OSC.

    Args:
      key (type not declared: supplied by the caller).
      value (type not declared: supplied by the caller).

    Returns:
      None."""
    return self.os.setenv(key, value)

  def ex_unsetenv(self, key) -> Any:
    """Implement ex unsetenv behavior for OSC.

    Args:
      key (type not declared: supplied by the caller).

    Returns:
      Any."""
    return self.os.unsetenv(key)

  def ex_environment(self) -> dict:
    """Implement ex environment behavior for OSC.

    Returns:
      dict."""
    return self.os.environment

  def ex_info(self) -> dict:
    """Implement ex info behavior for OSC.

    Returns:
      dict."""
    os = self.os

    return {
      "username": os.username,
      "path": {"home": os.home, "cwd": os.cwd},
      "info": os.info,
      "environment": os.environment,
    }

  # ---------------------- Execute
  def get_func(self, name: str):
    """Retrieve or resolve get func from the current state or supplied inputs.

    Args:
      name (str: supplied by the caller).

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    func = getattr(self, f"ex_{name}", None)

    if func is None:
      srv.exception(404, "Func not found")

    return func

  def _run(self, name: str, args: list[Any], options: dict[str, Any]) -> Any:
    """Implement the private run helper used by OSC.

    Args:
      name (str: supplied by the caller).
      args (list[Any]: supplied by the caller).
      options (dict[str, Any]: supplied by the caller).

    Returns:
      Any."""
    func = self.get_func(name)
    return func(*args, **options)

  def run_client(self, client: Any, payload: OSCommandModel) -> Any:
    """Start or execute run client and report its outcome.

    Args:
      client (Any: supplied by the caller).
      payload (OSCommandModel: supplied by the caller).

    Returns:
      Any."""
    return self._run(payload.name, payload.args, payload.options)

  def run_app(self, app: Any, payload: OSCommandModel) -> Any:
    """Start or execute run app and report its outcome.

    Args:
      app (Any: supplied by the caller).
      payload (OSCommandModel: supplied by the caller).

    Returns:
      Any."""
    return self._run(payload.name, payload.args, payload.options)


# ---------------------- Routes
osc = OSC()


@srv.router.post("/run")
def run(payload: OSCommandModel, request: Request, core=Depends(check_permission)):
  """Implement run behavior for this module.

  Args:
    payload (OSCommandModel: supplied by the caller).
    request (Request: supplied by the caller).
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  client, app = srv.get_client_or_app(request)

  try:
    return osc.run_app(app, payload) if app else osc.run_client(client, payload)
  except HTTPException:
    raise
  except Exception as e:
    srv.exception(500, e)
