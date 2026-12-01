from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, WebSocket
from contextlib import asynccontextmanager

from .core import KikxManagerCore


class KikxManager:
  """Represent KikxManager state and behavior. Instance state includes core, router."""

  def __init__(self) -> None:
    """Initialize the instance and configure its runtime state.

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      None; initializes instance state."""
    self.core = KikxManagerCore("../volumes/kikxfs")
    self.router = FastAPI(lifespan=self.lifespan)

    # Setting core state
    self.router.state.core = self.core
    self.router.add_middleware(
      CORSMiddleware,
      allow_origins=["http://localhost:5173"],
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
    )

  @asynccontextmanager
  async def lifespan(self, app: FastAPI):
    """Implement lifespan behavior for KikxManager. This is an async operation and must be awaited.

    Args:
      app (FastAPI: supplied by the caller).

    Returns:
      None."""
    await self.on_start()
    yield
    await self.on_close()

  async def on_start(self) -> None:
    """Implement on start behavior for KikxManager. This is an async operation and must be awaited.

    Returns:
      None."""
    pass

  def on_connect(self, websocket: WebSocket) -> None:
    """Implement on connect behavior for KikxManager.

    Args:
      websocket (WebSocket: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None."""
    self.core.clients.append(websocket)

  async def on_data(self, websocket: WebSocket, data: dict) -> None:
    """Implement on data behavior for KikxManager. This is an async operation and must be awaited.

    Args:
      websocket (WebSocket: supplied by the caller).
      data (dict: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None."""
    pass

  def on_disconnect(self, websocket: WebSocket) -> None:
    """Implement on disconnect behavior for KikxManager.

    Args:
      websocket (WebSocket: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None."""
    self.core.clients.remove(websocket)

  async def on_close(self) -> None:
    """Implement on close behavior for KikxManager. This is an async operation and must be awaited.

    Returns:
      None."""
    await self.core.on_close()

  async def __call__(self, scope, receive, send):
    """Implement Python special-method behavior for call. This is an async operation and must be awaited.

    Args:
      scope (type not declared: supplied by the caller).
      receive (type not declared: supplied by the caller).
      send (type not declared: supplied by the caller).

    Returns:
      None."""
    await self.router(scope, receive, send)
