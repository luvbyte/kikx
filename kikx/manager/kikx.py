import sys
import asyncio

from lib.event import Events


class KikxServer:
  """Represent KikxServer state and behavior. Instance state includes config, events, process, stdout."""

  def __init__(self, config):
    """Initialize the instance and configure its runtime state.

    Args:
      config (type not declared: supplied by the caller).

    Side Effects:
      creates or controls a process.

    Returns:
      None; initializes instance state."""
    self.config = config
    self.events = Events()

    self.process: asyncio.subprocess.Process | None = None

    self.stdout: list[str] = []

  @property
  def is_running(self) -> bool:
    """Return whether the is running condition is satisfied.

    Returns:
      bool."""
    return self.process is not None and self.process.returncode is None

  async def _stdout(self, message):
    """Implement the private stdout helper used by KikxServer. This is an async operation and must be awaited.

    Args:
      message (type not declared: supplied by the caller).

    Returns:
      None."""
    self.stdout.append(message)
    await self.events.emit("stdout", message)

  async def _start(self):
    """Implement the private start helper used by KikxServer. This is an async operation and must be awaited.

    Side Effects:
      reads or modifies filesystem data; creates or controls a process.

    Returns:
      None.

    Raises:
      RuntimeError: When the implementation explicitly raises this error."""
    if self.is_running:
      raise RuntimeError("Kikx server is already running")

    self.process = await asyncio.create_subprocess_exec(
      sys.executable,
      "-u",
      "main.py",
      stdin=asyncio.subprocess.PIPE,
      stdout=asyncio.subprocess.PIPE,
      stderr=asyncio.subprocess.STDOUT,
    )

    while True:
      if not self.process.stdout:
        break

      line = await self.process.stdout.readline()

      if not line:
        break

      await self._stdout(line.decode(errors="replace"))

  async def start(self):
    """Implement start behavior for KikxServer. This is an async operation and must be awaited.

    Side Effects:
      uses asynchronous tasks, waits, or synchronization.

    Returns:
      None."""
    asyncio.create_task(self._start())

  async def stop(self):
    """Implement stop behavior for KikxServer. This is an async operation and must be awaited.

    Side Effects:
      uses asynchronous tasks, waits, or synchronization.

    Returns:
      None."""
    process = self.process

    if process is None:
      return

    if process.returncode is None:
      process.terminate()

      try:
        await asyncio.wait_for(process.wait(), timeout=10)
      except asyncio.TimeoutError:
        process.kill()
        await process.wait()

    self.process = None

  def get_stdout(self):
    """Retrieve or resolve get stdout from the current state or supplied inputs.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return self.stdout

  def get_status(self):
    """Retrieve or resolve get status from the current state or supplied inputs.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return {
      "running": self.is_running,
      "pid": self.process.pid if self.process else None,
    }

  async def on_close(self):
    """Implement on close behavior for KikxServer. This is an async operation and must be awaited.

    Returns:
      None."""
    await self.stop()
