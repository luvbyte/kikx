from typing import Any

from fastapi import APIRouter, Request


class ServiceRouter(APIRouter):
  """Represent ServiceRouter state and behavior. Base classes: APIRouter. Instance state includes _srv."""

  def __init__(self) -> None:
    """Initialize the instance and configure its runtime state.

    Returns:
      None; initializes instance state."""
    super().__init__()
    self._srv = None

  def get_srv(self) -> Any:
    """Retrieve or resolve get srv from the current state or supplied inputs.

    Returns:
      Any."""
    return self._srv


router = ServiceRouter()


def kikx_info(core):
  """Implement kikx info behavior for this module.

  Args:
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return {"version": core.version, "author": core.author, "dev_mode": core.is_dev_mode}


# ---------------------- Sessions
@router.get("/sessions")
def get_sessions(request: Request, full: bool = False):
  """Retrieve or resolve get sessions from the current state or supplied inputs.

  Args:
    request (Request: supplied by the caller).
    full (bool: supplied by the caller).

  Side Effects:
    touches authentication, credential, or privilege-sensitive state.

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  srv = router.get_srv()
  core = srv.get_core()

  client, app = srv.get_client_or_app(request)

  if app and (not app.config.system.check("sessions") or not app.config.sudo):
    srv.exception(403, "Require 'sessions' and 'sudo' permission")

  def session_details(client):
    """Implement session details behavior for this module.

    Args:
      client (type not declared: supplied by the caller).

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    if full:
      return client.info()

    return {
      "id": client.id,
      "name": client.name,
      "created_at": client.created_at,
      "apps_count": client.apps_count,
      "active": client.connection.is_connected,
    }

  sessions = [session_details(v) for k, v in core.clients.items() if k != client.id]

  return {"sessions": sessions, "sid": client.id}


@router.get("/session-close")
async def close_session(request: Request, session_id: str):
  """Remove, close, or stop close session and update lifecycle state. This is an async operation and must be awaited.

  Args:
    request (Request: supplied by the caller).
    session_id (str: supplied by the caller).

  Side Effects:
    touches authentication, credential, or privilege-sensitive state.

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  srv = router.get_srv()
  _, app = srv.get_client_or_app(request)

  if app and (not app.config.system.check("sessions") or not app.config.sudo):
    srv.exception(403, "Require 'sessions' and 'sudo' permission")

  core = srv.get_core()

  try:
    await core.close_client(session_id)
    return srv.ok()
  except Exception:
    srv.exception(404, "Session not found")


# ---------------------- Apps
@router.get("/apps-list")
def get_installed_apps(request: Request, meta: bool = False):
  """Retrieve or resolve get installed apps from the current state or supplied inputs.

  Args:
    request (Request: supplied by the caller).
    meta (bool: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  srv = router.get_srv()

  srv.get_client_or_app(request)
  core = srv.get_core()

  return [app["name"] if not meta else app for app in core.get_installed_apps()]


@router.get("/app")
def get_app_info(request: Request):
  """Retrieve or resolve get app info from the current state or supplied inputs.

  Args:
    request (Request: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  srv = router.get_srv()
  _, app = srv.get_client_app(request)

  return app.info()


# ---------------------- Client
@router.get("/client")
def get_client_info(request: Request):
  """Retrieve or resolve get client info from the current state or supplied inputs.

  Args:
    request (Request: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  srv = router.get_srv()
  client = srv.get_client(request)

  return client.info()


# ---------------------- Kikx
@router.get("/kikx")
def get_kikx_info(request: Request):
  """Retrieve or resolve get kikx info from the current state or supplied inputs.

  Args:
    request (Request: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  srv = router.get_srv()

  srv.get_client_or_app(request)

  core = srv.get_core()

  return kikx_info(core)


# ---------------------- Info app, kikx
@router.get("/kikx-app")
def get_kikx_app_info(request: Request):
  """Retrieve or resolve get kikx app info from the current state or supplied inputs.

  Args:
    request (Request: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  srv = router.get_srv()
  _, app = srv.get_client_app(request)

  core = srv.get_core()

  return {"app": app.info(), "kikx": kikx_info(core)}
