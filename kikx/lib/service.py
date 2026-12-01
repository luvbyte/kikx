from pathlib import Path
from typing import Callable, Any

from fastapi import APIRouter, HTTPException, Request

from lib.event import Events


# ---------------------- Kikx Service


class KikxService:
  """Represent KikxService state and behavior. Instance state includes _events, _include_routes, _includes, config, desc, name, path, router."""

  def __init__(self, file: str, desc: str | None = None) -> None:
    # Service abs path
    """Initialize the instance and configure its runtime state.

    Args:
      file (str: supplied by the caller).
      desc (str | None: supplied by the caller).

    Returns:
      None; initializes instance state."""
    self.path: Path = Path(file).parent

    # Meta
    self.name: str = self.path.name
    self.desc: str | None = desc
    self.config: dict = {}

    # Fastapi Router
    self.router: APIRouter = APIRouter()

    # Dict set by Service
    self._includes: dict[str, Any] = {}

    # Sub routes
    self._include_routes: dict[str, APIRouter] = {}

    # Service events
    self._events: Events = Events()

    # Health API route
    self.router.add_api_route("/health", lambda: self.ok())

  # Service start
  async def on_start(self, core: Any) -> None:
    """Implement on start behavior for KikxService. This is an async operation and must be awaited.

    Args:
      core (Any: supplied by the caller).

    Returns:
      None."""
    await self._events.emit("startup", core, ignore_errors=False)

  # Service close
  async def on_close(self, core: Any) -> None:
    """Implement on close behavior for KikxService. This is an async operation and must be awaited.

    Args:
      core (Any: supplied by the caller).

    Returns:
      None."""
    await self._events.emit("shutdown", core, ignore_errors=False)

  # Include sub routes
  def include(self, router: APIRouter, prefix: str, tags: list | None = None) -> None:
    """Implement include behavior for KikxService.

    Args:
      router (APIRouter: supplied by the caller).
      prefix (str: supplied by the caller).
      tags (list | None: supplied by the caller).

    Returns:
      None."""
    router._srv = self  # type: ignore

    self.router.include_router(router, prefix=prefix, tags=tags)
    self._include_routes[prefix] = router

    func = getattr(router, "on_router_init", None)
    if callable(func):
      func(self)

  # Get from includes
  def get(self, name: str) -> Any | None:
    """Implement get behavior for KikxService.

    Args:
      name (str: supplied by the caller).

    Returns:
      Any | None."""
    return self._includes.get(name, None)

  # Raise HTTPException with status_code, detail
  def exception(self, status_code: int = 500, exception: str | Any = "Unknown Error"):
    """Implement exception behavior for KikxService.

    Args:
      status_code (int: supplied by the caller).
      exception (str | Any: supplied by the caller).

    Returns:
      None.

    Raises:
      HTTPException: When the implementation explicitly raises this error.
      exception: When the implementation explicitly raises this error."""
    if isinstance(exception, HTTPException):
      raise exception

    raise HTTPException(status_code=status_code, detail=str(exception))

  def ok(self, message: str = "success"):
    """Implement ok behavior for KikxService.

    Args:
      message (str: supplied by the caller).

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return {"message": message}

  # Get core instance
  def get_core(self) -> Any:
    """Retrieve or resolve get core from the current state or supplied inputs.

    Returns:
      Any."""
    core = self.get("core")

    if core is None:
      self.exception(500, "Service error: Core service not available")

    return core

  # Get client from request
  def get_client(self, request: Request) -> Any:
    """Retrieve or resolve get client from the current state or supplied inputs.

    Args:
      request (Request: supplied by the caller).

    Returns:
      Any."""
    client_id = request.headers.get("kikx-client-id")

    if client_id is None:
      self.exception(401, "Missing 'kikx-client-id' header")

    core = self.get_core()
    client = core.get_client(client_id)

    if client is None:
      self.exception(404, "Client not found")

    return client

  # Get app + client from request
  def get_client_app(self, request: Request) -> tuple[Any, Any]:
    """Retrieve or resolve get client app from the current state or supplied inputs.

    Args:
      request (Request: supplied by the caller).

    Returns:
      tuple[Any, Any]."""
    app_id = request.headers.get("kikx-app-id")

    if app_id is None:
      self.exception(401, "Missing 'kikx-app-id' header")

    core = self.get_core()
    client, app = core.get_client_app_by_id(app_id)

    if client is None or app is None:
      self.exception(404, "Client or app not found")

    return client, app

  # Get client / app from request
  # Client: (client, None) | App: (client, app)
  def get_client_or_app(self, request: Request) -> tuple[Any, Any]:
    """Retrieve or resolve get client or app from the current state or supplied inputs.

    Args:
      request (Request: supplied by the caller).

    Returns:
      tuple[Any, Any]."""
    if "kikx-client-id" in request.headers:
      return self.get_client(request), None

    if "kikx-app-id" in request.headers:
      return self.get_client_app(request)

    self.exception(401, "Require 'kikx-[app|client]-id' in headers")

  # Add service event handler
  def add_event(self, event, func):
    """Register add event in the relevant runtime collection.

    Args:
      event (type not declared: supplied by the caller).
      func (type not declared: supplied by the caller).

    Returns:
      None."""
    self._events.add_event(event, func)

  # Add service event handler
  def on(self, event: str) -> Callable:
    """Implement on behavior for KikxService.

    Args:
      event (str: supplied by the caller).

    Returns:
      Callable."""

    def wrapper(func: Callable) -> None:
      """Implement wrapper behavior for this module.

      Args:
        func (Callable: supplied by the caller).

        Returns:
        None."""
      self.add_event(event, func)

    return wrapper


# ---------------------- Create service instance


def create_service(file: str, *args, **kwargs) -> KikxService:
  """Create or initialize create service and return or expose the resulting state.

  Args:
    file (str: supplied by the caller).
    args (type not declared: additional positional arguments).
    kwargs (type not declared: additional keyword arguments).

  Returns:
    KikxService."""
  return KikxService(file, *args, **kwargs)
