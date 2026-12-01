import os
import logging

from typing import Any
from pathlib import Path

from core.models.kikx import ServicesConfigModel
from lib.utils import import_relative_module


logger = logging.getLogger(__name__)


class Service:
  """Represent Service state and behavior. Instance state includes module, name, path."""

  def __init__(self, name: str, service_path: Path, core: Any) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      name (str: supplied by the caller).
      service_path (Path: supplied by the caller).
      core (Any: supplied by the caller).

    Returns:
            None; initializes instance state."""
    self.name: str = name
    self.path: Path = service_path
    self.module = import_relative_module(
      f"services.{name}.main", f"kikx_service_{name}"
    )

  def info(self) -> dict[str, Any]:
    """Implement info behavior for Service.

    Returns:
      dict[str, Any]."""
    return {
      "name": self.name,
      "path": f"{self.path}/{self.name}",
      "abs_path": self.main.path if self.main else None,
    }

  async def on_start(self, core: Any) -> None:
    """Implement on start behavior for Service. This is an async operation and must be awaited.

    Args:
      core (Any: supplied by the caller).

    Returns:
      None."""
    self.main._includes["core"] = core
    await self.main.on_start(core)

  async def on_close(self, core: Any) -> None:
    """Implement on close behavior for Service. This is an async operation and must be awaited.

    Args:
      core (Any: supplied by the caller).

    Returns:
      None."""
    await self.main.on_close(core)

  @property
  def main(self) -> Any:
    """Implement main behavior for Service.

    Returns:
      Any."""
    return getattr(self.module, "srv", None)

  @property
  def router(self) -> Any:
    """Implement router behavior for Service.

    Returns:
      Any."""
    return self.main.router


class Services:
  """Represent Services state and behavior. Instance state includes active_services, kikx_config."""

  def __init__(self, kikx_config) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      kikx_config (type not declared: supplied by the caller).

    Returns:
      None; initializes instance state."""
    self.kikx_config = kikx_config
    self.active_services: dict[str, Service] = {}

  @property
  def config(self) -> ServicesConfigModel:
    """Implement config behavior for Services.

    Returns:
      ServicesConfigModel."""
    return self.kikx_config.services

  def get_enabled_services(self) -> list[str]:
    """Retrieve or resolve get enabled services from the current state or supplied inputs.

    Returns:
      list[str]."""
    return [
      name
      for name in os.listdir("services")
      if name not in self.config.disabled and not name.startswith("_")
    ]

  async def load(self, core: Any, app: Any) -> None:
    """Implement load behavior for Services. This is an async operation and must be awaited.

    Args:
      core (Any: supplied by the caller).
      app (Any: supplied by the caller).

    Returns:
      None."""
    for name in self.get_enabled_services():
      try:
        service_path = core.config.resolve_path("services")
        service = Service(name, service_path, core)

        app.include_router(
          service.router,
          prefix=f"/service/{name}",
          tags=[f"Service {name.capitalize()}"],
        )

        self.active_services[name] = service

        await service.on_start(core)

        core.scr.success(f"Service: {name}")

      except Exception as e:
        core.scr.error(f"Service: {name} -> {e}")

  async def on_close(self, core: Any) -> None:
    """Implement on close behavior for Services. This is an async operation and must be awaited.

    Args:
      core (Any: supplied by the caller).

    Returns:
      None."""
    for name, service in self.active_services.items():
      await service.on_close(core)

    logger.info("Services Closed.")
