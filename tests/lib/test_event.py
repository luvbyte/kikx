import pytest
import asyncio
from lib.event import Events


# ----------------------------------
# Test: add_event registers handlers
# ----------------------------------


def test_add_event_registers_handler():
  """Verify add event registers handler behavior with an isolated pytest case.

  Returns:
    None."""
  events = Events()

  def handler():
    """Implement handler behavior for this module.

    Returns:
      None."""
    pass

  events.add_event("test", handler)

  assert "test" in events._events
  assert handler in events._events["test"]


# ----------------------------------
# Test: emit_order executes sync handler
# ----------------------------------


@pytest.mark.asyncio
async def test_emit_order_sync():
  """Verify emit order sync behavior with an isolated pytest case. This is an async operation and must be awaited.

  Returns:
    None."""
  events = Events()
  result = []

  def handler(value):
    """Implement handler behavior for this module.

    Args:
      value (type not declared: supplied by the caller).

    Returns:
      None."""
    result.append(value)

  events.add_event("sync_event", handler)

  await events.emit_order("sync_event", 10)

  assert result == [10]


# ----------------------------------
# Test: emit_order executes async handler
# ----------------------------------


@pytest.mark.asyncio
async def test_emit_order_async():
  """Verify emit order async behavior with an isolated pytest case. This is an async operation and must be awaited.

  Side Effects:
    uses asynchronous tasks, waits, or synchronization.

  Returns:
    None."""
  events = Events()
  result = []

  async def handler(value):
    """Implement handler behavior for this module. This is an async operation and must be awaited.

    Args:
      value (type not declared: supplied by the caller).

    Side Effects:
      uses asynchronous tasks, waits, or synchronization.

    Returns:
      None."""
    await asyncio.sleep(0.01)
    result.append(value)

  events.add_event("async_event", handler)

  await events.emit_order("async_event", 20)

  assert result == [20]


# ----------------------------------
# Test: emit runs async handlers concurrently
# ----------------------------------


@pytest.mark.asyncio
async def test_emit_parallel():
  """Verify emit parallel behavior with an isolated pytest case. This is an async operation and must be awaited.

  Side Effects:
    uses asynchronous tasks, waits, or synchronization.

  Returns:
    None."""
  events = Events()
  result = []

  async def handler1():
    """Implement handler1 behavior for this module. This is an async operation and must be awaited.

    Side Effects:
      uses asynchronous tasks, waits, or synchronization.

    Returns:
      None."""
    await asyncio.sleep(0.01)
    result.append("a")

  async def handler2():
    """Implement handler2 behavior for this module. This is an async operation and must be awaited.

    Side Effects:
      uses asynchronous tasks, waits, or synchronization.

    Returns:
      None."""
    await asyncio.sleep(0.01)
    result.append("b")

  events.add_event("parallel", handler1)
  events.add_event("parallel", handler2)

  await events.emit("parallel")

  assert sorted(result) == ["a", "b"]


# ----------------------------------
# Test: emit_async runs in background
# ----------------------------------


@pytest.mark.asyncio
async def test_emit_async_background():
  """Verify emit async background behavior with an isolated pytest case. This is an async operation and must be awaited.

  Side Effects:
    uses asynchronous tasks, waits, or synchronization.

  Returns:
    None."""
  events = Events()
  result = []

  async def handler():
    """Implement handler behavior for this module. This is an async operation and must be awaited.

    Side Effects:
      uses asynchronous tasks, waits, or synchronization.

    Returns:
      None."""
    await asyncio.sleep(0.01)
    result.append("done")

  events.add_event("bg", handler)

  await events.emit_async("bg")

  # Give background task time to run
  await asyncio.sleep(0.05)

  assert result == ["done"]
