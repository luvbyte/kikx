import inspect
import asyncio

from typing import Any


def _filtered_args(handler, args):
  """Implement the private filtered args helper used by this module.

  Args:
    handler (type not declared: supplied by the caller).
    args (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  sig = inspect.signature(handler)

  # Count positional parameters
  positional = [
    p
    for p in sig.parameters.values()
    if p.kind
    in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
  ]

  # If handler accepts *args, pass everything
  has_varargs = any(
    p.kind == inspect.Parameter.VAR_POSITIONAL for p in sig.parameters.values()
  )

  if has_varargs:
    return args

  return args[: len(positional)]


# ---------------------- Events


class Events:
  """Represent Events state and behavior. Instance state includes _events."""

  def __init__(self) -> None:
    """Initialize the instance and configure its runtime state.

    Returns:
      None; initializes instance state."""
    self._events: dict[str, Any] = {}

  # Registered Events Info
  def info(self) -> dict[str, Any]:
    """Implement info behavior for Events.

    Returns:
      dict[str, Any]."""
    return {"registered": {name: len(f_list) for name, f_list in self._events.items()}}

  # Add event handler
  def add_event(self, event: str, handler) -> None:
    """Register add event in the relevant runtime collection.

    Args:
      event (str: supplied by the caller).
      handler (type not declared: supplied by the caller).

    Returns:
      None."""
    if event not in self._events:
      self._events[event] = []

    self._events[event].append(handler)

  # Emit events in order
  async def emit_order(self, event: str, *args, ignore_errors: bool = True) -> None:
    """Send or emit emit order to the relevant consumer. This is an async operation and must be awaited.

    Args:
      event (str: supplied by the caller).
      ignore_errors (bool: supplied by the caller).
      args (type not declared: additional positional arguments).

    Returns:
      None.

    Raises:
      e: When the implementation explicitly raises this error."""
    handlers = self._events.get(event, [])

    for handler in handlers:
      call_args = _filtered_args(handler, args)

      try:
        if inspect.iscoroutinefunction(handler):
          await handler(*call_args)
        else:
          handler(*call_args)
      except Exception as e:
        if not ignore_errors:
          raise e

  # Emit event
  async def emit(self, event: str, *args, ignore_errors: bool = True) -> None:
    """Implement emit behavior for Events. This is an async operation and must be awaited.

    Args:
      event (str: supplied by the caller).
      ignore_errors (bool: supplied by the caller).
      args (type not declared: additional positional arguments).

    Returns:
      None.

    Raises:
      e: When the implementation explicitly raises this error."""
    handlers = self._events.get(event, [])
    tasks = []

    for handler in handlers:
      call_args = _filtered_args(handler, args)

      if inspect.iscoroutinefunction(handler):
        tasks.append(handler(*call_args))
      else:
        try:
          handler(*call_args)
        except Exception as e:
          if not ignore_errors:
            raise e

    if tasks:
      await asyncio.gather(*tasks, return_exceptions=ignore_errors)

  # Emit async
  async def emit_async(self, event: str, *args, callback=None) -> None:
    """Send or emit emit async to the relevant consumer. This is an async operation and must be awaited.

    Args:
      event (str: supplied by the caller).
      callback (type not declared: supplied by the caller).
      args (type not declared: additional positional arguments).

    Side Effects:
      uses asynchronous tasks, waits, or synchronization.

    Returns:
      None."""
    task = asyncio.create_task(self.emit(event, *args))
    task.add_done_callback(callback or self._handle_task_result)

  # Handle async emit handler results
  def _handle_task_result(self, task):
    """Implement the private handle task result helper used by Events.

    Args:
      task (type not declared: supplied by the caller).

    Returns:
      None."""
    if task.cancelled():
      return

    try:
      task.result()
    except Exception:
      pass
