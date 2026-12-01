import asyncio
import logging

from pathlib import Path
from typing import Any

from fastapi import WebSocket

from core.app import App
from core.connection import Connection
from core.models.app import AppManifestModel, AppModel, AppOptionsModel
from core.ui import ClientUI

from lib.utils import generate_uuid, get_timestamp, joinpath


logger = logging.getLogger(__name__)


# ---------------------- Client
class Client:
  """Represent Client state and behavior. Instance state includes access_token, apps_path, connection, created_at, id, running_apps, ui, user."""

  def __init__(self, user: Any, resolve_path, access_token: str, ui_name: str) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      user (Any: supplied by the caller).
      resolve_path (type not declared: supplied by the caller).
      access_token (str: supplied by the caller).
      ui_name (str: supplied by the caller).

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      None; initializes instance state."""
    super().__init__()

    self.id: str = generate_uuid()
    self.created_at: str = get_timestamp()
    self.user: Any = user
    self.access_token: str = access_token
    self.ui: ClientUI = ClientUI(ui_name, self.user.load_ui_config(ui_name))
    self.connection: Connection = Connection("Client")
    self.apps_path: Path = resolve_path("apps://")
    self.running_apps: dict[str, App] = {}

    logger.info(f"Client initialized (ID: {self.id}) with (UI: {self.ui.name})")

  @property
  def name(self) -> str:
    """Implement name behavior for Client.

    Returns:
      str."""
    return self.ui.name

  @property
  def apps_count(self) -> int:
    """Implement apps count behavior for Client.

    Returns:
      int."""
    return len(self.running_apps)

  # ---------------------- Apps
  def get_app(self, app_id: str) -> App:
    """Retrieve or resolve get app from the current state or supplied inputs.

    Args:
      app_id (str: supplied by the caller).

    Returns:
      App.

    Raises:
      Exception: When the implementation explicitly raises this error."""
    app = self.running_apps.get(app_id)

    if app is None:
      raise Exception("App not found")

    return app

  def info(self) -> dict[str, Any]:
    """Implement info behavior for Client.

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      dict[str, Any]."""
    return {
      "id": self.id,
      "name": self.name,
      "user": self.user.user_data,
      "created_at": self.created_at,
      "access_token": self.access_token,
      "connection": self.connection.info(),
      "apps_count": self.apps_count,
      "apps": [app.info() for app in self.running_apps.values()],
    }

  def open_app(
    self, name: str, manifest: AppManifestModel, options: AppOptionsModel | dict
  ) -> App:
    """Implement open app behavior for Client.

    Args:
      name (str: supplied by the caller).
      manifest (AppManifestModel: supplied by the caller).
      options (AppOptionsModel | dict: supplied by the caller).

    Returns:
      App."""
    logger.info(f"App Start ({name}) using (Options: {options})")

    app_path = joinpath(self.apps_path, name)
    app_config: AppModel = self.user.load_app_config(name)

    app = App(self.id, name, app_path, app_config, self.user, manifest, options)

    self.running_apps[app.id] = app
    return app

  async def close_app(self, app: App) -> None:
    """Remove, close, or stop close app and update lifecycle state. This is an async operation and must be awaited.

    Args:
      app (App: supplied by the caller).

    Returns:
      None."""
    await app.on_close()
    del self.running_apps[app.id]

    logger.info(f"App Closed ({app.name}) (ID: {app.id}) (Client: {app.client_id})")

  # ---------------------- WebSocket
  async def connect_websocket(self, websocket: WebSocket) -> None:
    """Implement connect websocket behavior for Client. This is an async operation and must be awaited.

    Args:
      websocket (WebSocket: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None."""
    await self.connection.connect(websocket)

  async def send_event(self, event: str, payload: Any) -> None:
    """Send or emit send event to the relevant consumer. This is an async operation and must be awaited.

    Args:
      event (str: supplied by the caller).
      payload (Any: supplied by the caller).

    Returns:
      None."""
    logger.info(f"Sending client event: {event}")
    await self.connection.send_event(event, payload)

  async def broadcast_to_apps(self, event: str, payload: dict) -> None:
    """Implement broadcast to apps behavior for Client. This is an async operation and must be awaited.

    Args:
      event (str: supplied by the caller).
      payload (dict: supplied by the caller).

    Returns:
      None."""
    await asyncio.gather(
      *(app.send_event(event, payload) for app in self.running_apps.values()),
      return_exceptions=True,
    )

  # ---------------------- Close
  async def on_close(self) -> None:
    """Implement on close behavior for Client. This is an async operation and must be awaited.

    Side Effects:
      uses asynchronous tasks, waits, or synchronization.

    Returns:
      None."""
    logger.info(f"Client Closing ({self.id})")

    await asyncio.gather(
      *(app.on_close() for app in self.running_apps.values()), return_exceptions=True
    )

    self.running_apps.clear()

    try:
      await asyncio.wait_for(self.connection.close(1008), timeout=2)
    except asyncio.TimeoutError:
      logger.warning(f"Client({self.id}) Timed out while closing connection.")

    logger.info(f"Client Closed ({self.id})")

  def __str__(self) -> str:
    """Implement Python special-method behavior for str.

    Returns:
      str."""
    return f"Client (ID: {self.id}) (UI: {self.ui.name}) (Apps: {self.apps_count})"
