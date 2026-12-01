import logging
from typing import Any

from fastapi import WebSocket

from lib.utils import is_websocket_connected, send_event


logger = logging.getLogger(__name__)


# ---------------------- Message
class MessageEvent:
  """Represent MessageEvent state and behavior. Instance state includes event, payload."""

  def __init__(self, event: str, payload: dict) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      event (str: supplied by the caller).
      payload (dict: supplied by the caller).

    Returns:
      None; initializes instance state."""
    self.event: str = event
    self.payload: dict = payload


# ---------------------- Connection
class Connection:
  """Represent Connection state and behavior. Instance state includes name, new_connection, track_messages, tracking, websocket."""

  def __init__(self, name: str = "", track_messages: bool = True) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      name (str: supplied by the caller).
      track_messages (bool: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None; initializes instance state."""
    self.name: str = name
    self.new_connection: bool = True
    self.track_messages: bool = track_messages

    self.websocket: WebSocket | None = None
    self.tracking: list[MessageEvent] = []

  @property
  def is_connected(self) -> bool:
    """Return whether the is connected condition is satisfied.

    Returns:
      bool."""
    return is_websocket_connected(self.websocket)

  def info(self) -> dict:
    """Implement info behavior for Connection.

    Returns:
      dict."""
    return {"connected": self.is_connected}

  async def connect(self, websocket: WebSocket) -> None:
    """Implement connect behavior for Connection. This is an async operation and must be awaited.

    Args:
      websocket (WebSocket: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None.

    Raises:
      TypeError: When the implementation explicitly raises this error."""
    if not isinstance(websocket, WebSocket):
      raise TypeError(f"{self.name}: Internal Error: Invalid websocket type")

    # Close old connection before connecting
    await self.close()

    self.new_connection = False
    self.websocket = websocket

    if not self.track_messages:
      return

    pending = self.tracking.copy()

    if pending:
      logger.info(f"{self.name}: Sending tracked messages.")

      for message in pending:
        await self._send_message(message)

    self.tracking.clear()

  async def _send_message(self, message: MessageEvent) -> None:
    """Implement the private send message helper used by Connection. This is an async operation and must be awaited.

    Args:
      message (MessageEvent: supplied by the caller).

    Returns:
      None."""
    await send_event(self.websocket, message.event, message.payload)

  async def send_event(self, event: str, payload: Any) -> None:
    """Send or emit send event to the relevant consumer. This is an async operation and must be awaited.

    Args:
      event (str: supplied by the caller).
      payload (Any: supplied by the caller).

    Side Effects:
      uses network or WebSocket communication.

    Returns:
      None."""
    message = MessageEvent(event, payload)

    if not self.is_connected and self.track_messages:
      logger.debug(f"{self.name}: WebSocket not connected. Tracking message: {event}")
      self.tracking.append(message)
    else:
      await self._send_message(message)

  async def close(self, code=1000, reason=None) -> None:
    """Implement close behavior for Connection. This is an async operation and must be awaited.

    Args:
      code (type not declared: supplied by the caller).
      reason (type not declared: supplied by the caller).

    Returns:
      None."""
    if not self.websocket:
      return

    try:
      if self.is_connected:
        await self.websocket.close(code=code, reason=reason)
        logger.info(f"Connection({self.name}) closed.")
      else:
        logger.info(f"Connection({self.name}) already closed.")
    except RuntimeError as e:
      logger.info(f"Connection({self.name}) already closed: {e}")
    except Exception as e:
      logger.exception(f"Connection({self.name}): Error closing websocket: {e}")
    finally:
      self.websocket = None
