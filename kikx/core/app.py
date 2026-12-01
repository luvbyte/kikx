import asyncio
import logging

from pathlib import Path
from typing import Any

from fastapi import WebSocket

from core.connection import Connection
from core.models.app import AppManifestModel, AppModel, AppOptionsModel

from lib.storage import KVStorage
from lib.utils import ensure_dir, generate_uuid, get_timestamp, joinpath


logger = logging.getLogger(__name__)


# ---------------------- App
class App:
  """Represent App state and behavior. Instance state includes __modules, _data, app_path, client_id, config, connection, created_at, id, manifest, name, options, sudo, title, user."""

  def __init__(
    self,
    client_id: str,
    name: str,
    app_path: Path,
    config: AppModel,
    user: Any,
    manifest: AppManifestModel,
    options: AppOptionsModel | dict,
  ) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      client_id (str: supplied by the caller).
      name (str: supplied by the caller).
      app_path (Path: supplied by the caller).
      config (AppModel: supplied by the caller).
      user (Any: supplied by the caller).
      manifest (AppManifestModel: supplied by the caller).
      options (AppOptionsModel | dict: supplied by the caller).

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      None; initializes instance state."""
    super().__init__()

    self.name: str = name
    self.id: str = generate_uuid()
    self.client_id: str = client_id
    self.app_path: Path = app_path
    self.config: AppModel = config
    self.manifest: AppManifestModel = manifest
    self.title: str = config.title
    self.user: Any = user

    # App start options
    self.options: AppOptionsModel = (
      options if isinstance(options, AppOptionsModel) else AppOptionsModel(**options)
    )
    self.sudo: bool = self.config.sudo or self.options.sudo

    # App opened time
    self.created_at: str = get_timestamp()

    # App WebSocket connection
    self.connection: Connection = Connection(
      "App", track_messages=self.config.connection.tracking
    )

    # Loaded app modules
    self.__modules: list[dict[str, Any]] = []

    # Temporary KV storage
    self._data: KVStorage = KVStorage()

    logger.info(f"App Running ({self.name}) (ID: {self.id}) (Client: {self.client_id})")

  # ---------------------- Info
  def info(self) -> dict[str, Any]:
    """Implement info behavior for App.

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      dict[str, Any]."""
    return {
      "id": self.id,
      "name": self.name,
      "title": self.title,
      "options": self.options.model_dump(),
      "manifest": self.manifest.model_dump(),
      "user": self.user.user_data.model_dump(),
      "config": self.config.model_dump(),
      "sudo": self.is_sudo,
      "created_at": self.created_at,
      "connection": self.connection.info(),
    }

  @property
  def data(self) -> KVStorage:
    """Implement data behavior for App.

    Returns:
      KVStorage."""
    return self._data

  @property
  def connected(self) -> bool:
    """Implement connected behavior for App.

    Returns:
      bool."""
    return self.connection.is_connected

  @property
  def is_sudo(self) -> bool:
    """Return whether the is sudo condition is satisfied.

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      bool."""
    return self.sudo

  # ---------------------- Config
  def save_config(self) -> None:
    """Apply or persist save config changes.

    Returns:
      None."""
    logger.info(f"Saving app config: {self.name} (ID: {self.id})")
    self.user.save_app_config(self.name, self.config)

  # ---------------------- Paths
  def get_app_path(self) -> Path:
    """Retrieve or resolve get app path from the current state or supplied inputs.

    Returns:
      Path."""
    return self.app_path

  def get_home_path(self) -> Path:
    """Retrieve or resolve get home path from the current state or supplied inputs.

    Returns:
      Path."""
    return self.user.home_path

  def get_app_data_local_path(self) -> Path:
    """Retrieve or resolve get app data local path from the current state or supplied inputs.

    Returns:
      Path."""
    return ensure_dir(joinpath(self.user.data_path / "data", self.name, "local"))

  def get_app_data_path(self) -> Path:
    """Retrieve or resolve get app data path from the current state or supplied inputs.

    Returns:
      Path."""
    return ensure_dir(joinpath(self.user.data_path / "data", self.name, "data"))

  def get_app_cache_path(self) -> Path:
    """Retrieve or resolve get app cache path from the current state or supplied inputs.

    Returns:
      Path."""
    return ensure_dir(joinpath(self.user.data_path / "data", self.name, "cache"))

  # ---------------------- WebSocket
  async def connect_websocket(self, websocket: WebSocket) -> None:
    """Implement connect websocket behavior for App. This is an async operation and must be awaited.

    Args:
      websocket (WebSocket: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None."""
    await self.connection.connect(websocket)
    logger.info(f"WebSocket connected for app: {self.name}")

  async def send_event(self, event: str, payload: Any) -> None:
    """Send or emit send event to the relevant consumer. This is an async operation and must be awaited.

    Args:
      event (str: supplied by the caller).
      payload (Any: supplied by the caller).

    Returns:
      None."""
    await self.connection.send_event(event, payload)

  # ---------------------- Close
  async def on_close(self) -> None:
    """Implement on close behavior for App. This is an async operation and must be awaited.

    Side Effects:
      uses asynchronous tasks, waits, or synchronization.

    Returns:
      None."""
    logger.info(f"App Closing ({self.name}) (ID: {self.id})")

    results = await asyncio.gather(
      *[getattr(self, module["name"]).on_close() for module in self.__modules],
      return_exceptions=True,
    )

    for module, result in zip(self.__modules, results):
      if isinstance(result, Exception):
        logger.warning(f"Error closing module {module['name']}: {result}")

    try:
      await asyncio.wait_for(self.connection.close(), timeout=2)
    except asyncio.TimeoutError:
      logger.warning("Timed out while closing connection from app.")

  def __str__(self) -> str:
    """Implement Python special-method behavior for str.

    Returns:
      str."""
    return f"App ({self.name}) - (ID: {self.id})"
