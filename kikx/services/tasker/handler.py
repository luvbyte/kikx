from typing import Any


class Handler:
  """Handle task event messages and status updates."""

  def __init__(self, handler_id: str | None, send_event: Any) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      handler_id (str | None: supplied by the caller).
      send_event (Any: supplied by the caller).

    Returns:
      None; initializes instance state."""
    self.id = handler_id
    self.send_event = send_event

  # ---------------------- Send
  async def _send(self, data: Any) -> None:
    """Implement the private send helper used by Handler. This is an async operation and must be awaited.

    Args:
      data (Any: supplied by the caller).

    Returns:
      None."""
    if self.id is None:
      return

    try:
      await self.send_event("tasker-data", {"id": self.id, "data": data})
    except Exception:
      pass  # Handler errors should not affect the task.

  async def send(self, status: str, output: Any) -> None:
    """Implement send behavior for Handler. This is an async operation and must be awaited.

    Args:
      status (str: supplied by the caller).
      output (Any: supplied by the caller).

    Returns:
      None."""
    await self._send({"status": status, "output": output})

  # ---------------------- Status
  async def started(self, message: Any) -> None:
    """Implement started behavior for Handler. This is an async operation and must be awaited.

    Args:
      message (Any: supplied by the caller).

    Returns:
      None."""
    await self.send("started", message)

  async def info(self, message: Any) -> None:
    """Implement info behavior for Handler. This is an async operation and must be awaited.

    Args:
      message (Any: supplied by the caller).

    Returns:
      None."""
    await self.send("info", message)

  async def output(self, message: Any) -> None:
    """Implement output behavior for Handler. This is an async operation and must be awaited.

    Args:
      message (Any: supplied by the caller).

    Returns:
      None."""
    await self.send("output", message)

  async def error(self, message: Any) -> None:
    """Implement error behavior for Handler. This is an async operation and must be awaited.

    Args:
      message (Any: supplied by the caller).

    Returns:
      None."""
    await self.send("error", message)

  async def ended(self, message: Any) -> None:
    """Implement ended behavior for Handler. This is an async operation and must be awaited.

    Args:
      message (Any: supplied by the caller).

    Returns:
      None."""
    await self.send("ended", message)


# ---------------------- Factory
def create_handler(handler_id: str | None, send_event: Any) -> Handler:
  """Create or initialize create handler and return or expose the resulting state.

  Args:
    handler_id (str | None: supplied by the caller).
    send_event (Any: supplied by the caller).

  Returns:
    Handler."""
  return Handler(handler_id, send_event)
