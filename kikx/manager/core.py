from pathlib import Path
from fastapi import WebSocket

from core.storage import Storage

from .kikx import KikxServer

from lib.parser import ParseConfig

from core.models.kikx import KikxConfigModel
from core.models.manager import MANAGER_KIKX_SCHEMA


class KikxManagerConfig:
  """Represent KikxManagerConfig state and behavior. Instance state includes kikx_config, kikx_config_path, storage."""

  def __init__(self, storage: str):
    """Initialize the instance and configure its runtime state.

    Args:
      storage (str: supplied by the caller).

    Returns:
      None; initializes instance state."""
    self.storage = Storage(storage)

    self.kikx_config_path: Path = self.storage.join("config/kikx.json")
    self.kikx_config: ParseConfig = ParseConfig(
      self.kikx_config_path, KikxConfigModel, lorc=True
    )


class KikxManagerCore:
  """Represent KikxManagerCore state and behavior. Instance state includes clients, config, kikx_server."""

  def __init__(self, storage):
    """Initialize the instance and configure its runtime state.

    Args:
      storage (type not declared: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None; initializes instance state."""
    self.config = KikxManagerConfig(storage)
    self.kikx_server = KikxServer(self.config)

    self.clients: list[WebSocket] = []

    # Stdout
    self.kikx_server.events.add_event("stdout", self.on_kikx_stdout)

  async def broadcast(self, event: str, payload: dict) -> None:
    """Implement broadcast behavior for KikxManagerCore. This is an async operation and must be awaited.

    Args:
      event (str: supplied by the caller).
      payload (dict: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None."""
    for client in self.clients:
      await client.send_json({"event": event, "payload": payload})

  async def on_kikx_stdout(self, message: str) -> None:
    """Implement on kikx stdout behavior for KikxManagerCore. This is an async operation and must be awaited.

    Args:
      message (str: supplied by the caller).

    Returns:
      None."""
    await self.broadcast("kikx:stdout", {"message": message})

  def get_status(self) -> dict:
    """Retrieve or resolve get status from the current state or supplied inputs.

    Returns:
      dict."""
    return {"kikx": self.kikx_server.get_status()}

  def get_settings(self, reset: bool = False) -> dict:
    """Retrieve or resolve get settings from the current state or supplied inputs.

    Args:
      reset (bool: supplied by the caller).

    Returns:
      dict."""
    if reset:
      self.config.kikx_config.set_default_config()

    return {"schema": MANAGER_KIKX_SCHEMA, "config": self.config.kikx_config.data_obj}

  def update_settings(self, settings):
    """Apply or persist update settings changes.

    Args:
      settings (type not declared: supplied by the caller).

    Returns:
      None."""
    current = self.config.kikx_config.data

    for field in settings.model_fields_set:
      setattr(current, field, getattr(settings, field))

    self.config.kikx_config.save()

  async def start_kikx_server(self) -> None:
    """Start or execute start kikx server and report its outcome. This is an async operation and must be awaited.

    Returns:
      None."""
    await self.kikx_server.start()

  async def stop_kikx_server(self) -> None:
    """Remove, close, or stop stop kikx server and update lifecycle state. This is an async operation and must be awaited.

    Returns:
      None."""
    await self.kikx_server.stop()

  def get_kikx_stdout(self) -> list[str]:
    """Retrieve or resolve get kikx stdout from the current state or supplied inputs.

    Returns:
      list[str]."""
    return self.kikx_server.get_stdout()

  async def on_close(self) -> None:
    """Implement on close behavior for KikxManagerCore. This is an async operation and must be awaited.

    Returns:
      None."""
    await self.kikx_server.on_close()
